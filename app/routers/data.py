from fastapi import APIRouter, Body, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Dict, Any, Optional
import os
from datetime import datetime
import logging

from app import schemas, crud, models
from app.db import get_db
from app.utils import crypto
from app.utils.feishu_notify import send_feishu_message
from app.config import settings

# 配置日志
logger = logging.getLogger(__name__)

router = APIRouter()


# 数据接收接口 - 实现缺失的核心功能
@router.post("/receive", response_model=schemas.DataRecordOut)
async def receive_data(
    data: schemas.DataRecordIn,
    db: AsyncSession = Depends(get_db)
):
    """
    接收上游推送的数据线索
    - 支持数据验证
    - 支持重复校验
    - 支持异步处理
    - 支持通知
    """
    try:
        logger.info(f"Receiving data with request_id: {data.request_id}")
        
        # 1. 检查必填字段
        required_fields = ['request_id', 'name', 'mobile', 'plate_no']
        for field in required_fields:
            if not getattr(data, field):
                raise HTTPException(status_code=400, detail=f"Field '{field}' is required")

        # 2. 加密方式校验
        if data.encrypt not in ("0", "1"):
            raise HTTPException(status_code=400, detail="encrypt 字段仅允许 '0'（明文）或 '1'（AES）")

        # 3. 密钥长度校验（仅加密时）
        if data.encrypt == "1":
            if not data.secret_key or not isinstance(data.secret_key, str):
                raise HTTPException(status_code=400, detail="加密模式下 secret_key 必须提供")
            # base64 编码后长度应为 24 (16字节) 或 44 (32字节)
            if len(data.secret_key) not in (24, 44):
                raise HTTPException(status_code=400, detail="secret_key 长度不合法，需为16或32字节的base64编码")

        # 4. 签名算法校验
        if data.sign_type != "SHA256WithRSA":
            raise HTTPException(status_code=400, detail="仅支持 SHA256WithRSA 签名算法")

        # 5. data 字段校验
        if not data.data or not isinstance(data.data, str):
            raise HTTPException(status_code=400, detail="data 字段不能为空且必须为字符串")
        
        # 2. 检查是否为重复记录
        is_duplicate = await crud.check_duplicate_record(
            db,
            mobile=data.mobile,
            name=data.name
        )
        if is_duplicate:
            logger.warning(f"Duplicate record detected for request_id: {data.request_id}")
            # 创建重复记录并返回适当状态（记录所有字段）
            await crud.create_duplicate_record(
                db,
                mobile=data.mobile,
                name=data.name,
                plate_no=data.plate_no,
                province=data.province,
                city=data.city,
                upstream_id=data.upstream_id,
                request_id=data.request_id,
                remark=None
            )
            # 发送飞书通知（可选）
            if settings.FEISHU_WEBHOOK:
                upstream_name = None
                try:
                    from sqlalchemy import select
                    result = await db.execute(select(models.Upstream).filter(models.Upstream.id == data.upstream_id))
                    upstream = result.scalars().first()
                    upstream_name = upstream.name if upstream else f"ID:{data.upstream_id}"
                except Exception:
                    upstream_name = f"ID:{data.upstream_id}"
                notify_text = (
                    f"-----------------------\n"
                    f"渠道：{upstream_name}\n"
                    f"-----------------------\n"
                    f"姓   名：{data.name}\n"
                    f"手机号：{data.mobile}\n"
                    f"车   牌：{data.plate_no}\n"
                    f"所在省份：{data.province}\n"
                    f"所在城市：{data.city}\n"
                    f"入库状态：撞库"
                )
                try:
                    send_feishu_message(notify_text)
                except Exception as e:
                    logger.warning(f"飞书通知失败: {str(e)}")
            # 直接返回，不入data_records
            raise HTTPException(status_code=400, detail="Duplicate record detected")
        
        # 3. 创建数据记录
        data_record = await crud.create_data_record(db, data)
        
        # 4. 发送飞书通知
        if settings.FEISHU_WEBHOOK:
            # 获取渠道名称
            upstream_name = None
            try:
                from sqlalchemy import select
                result = await db.execute(select(models.Upstream).filter(models.Upstream.id == data.upstream_id))
                upstream = result.scalars().first()
                upstream_name = upstream.name if upstream else f"ID:{data.upstream_id}"
            except Exception:
                upstream_name = f"ID:{data.upstream_id}"
            notify_text = (
                f"-----------------------\n"
                f"渠道：{upstream_name}\n"
                f"-----------------------\n"
                f"姓名：{data.name}\n"
                f"手机号：{data.mobile}\n"
                f"车牌：{data.plate_no}\n"
                f"所在省份：{data.province}\n"
                f"所在城市：{data.city}\n"
                f"入库状态：新入库"
            )
            try:
                send_feishu_message(notify_text)
            except Exception as e:
                logger.warning(f"飞书通知失败: {str(e)}")
        
        logger.info(f"Successfully received data with id: {data_record.id}")
        return data_record
        
    except HTTPException:
        # 重新抛出HTTP异常
        raise
    except Exception as e:
        logger.error(f"Error receiving data: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


# 获取推送数据列表接口
@router.get("/list", response_model=List[schemas.DataRecordOut])
async def get_data_list(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, le=500),
    status: str = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """
    获取数据记录列表
    - 支持分页
    - 支持按状态筛选
    """
    try:
        if status:
            records = await crud.get_data_records_by_status(db, status, skip, limit)
        else:
            # 实现获取所有记录的功能（需要在crud.py中添加）
            from sqlalchemy import select
            result = await db.execute(
                select(models.DataRecord)
                .offset(skip)
                .limit(limit)
                .order_by(models.DataRecord.id.desc())
            )
            records = result.scalars().all()
            
        logger.info(f"Retrieved {len(records)} data records")
        return records
        
    except Exception as e:
        logger.error(f"Error getting data list: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


# 线索信息查询接口
@router.post("/status_query")
async def clue_status_query(
    api_code: str = Body(..., alias="apiCode"),
    order_id: str = Body(..., alias="orderId"),
    load_id: str = Body(None, alias="loadId"),
    db: AsyncSession = Depends(get_db)
):
    """
    按 orderId 查询线索状态，返回文档要求的字段
    """
    try:
        logger.info(f"Querying status for order_id: {order_id}, api_code: {api_code}")
        
        # 查找数据记录
        record = None
        async with db.begin():  # 使用事务确保一致性
            # 优先按request_id查找
            from sqlalchemy import select
            result = await db.execute(
                select(models.DataRecord).filter(models.DataRecord.request_id == order_id)
            )
            record = result.scalars().first()
            
        if not record:
            logger.warning(f"Record not found for order_id: {order_id}")
            return {
                "thirdPartyId": load_id or "",
                "orderId": order_id,
                "status": "2002",  # 线索接收其他失败
                "statusTime": "",
                "statusDesc": "未找到该线索",
            }
        
        # 业务字段优先从 data_json 取值
        data_json = record.data_json or {}
        
        # 根据记录状态映射到文档要求的状态码
        status_mapping = {
            "received": "1001",  # 线索接收成功
            "distributed": "1002",  # 线索已分发
            "success": "1003",  # 线索处理成功
            "duplicate": "2001",  # 线索重复
            "failed": "2002"  # 线索处理失败
        }
        
        status_code = status_mapping.get(record.status, "1001")
        status_desc = data_json.get("statusDesc") or ("有效线索" if record.status == "received" else record.status)
        
        response = {
            "thirdPartyId": load_id or "",
            "orderId": order_id,
            "status": status_code,
            "statusTime": str(record.received_at) if record.received_at else "",
            "statusDesc": status_desc,
            "contractAmount": data_json.get("contractAmount"),
            "custInterestRate": data_json.get("custInterestRate"),
            "termsLoanNum": data_json.get("termsLoanNum"),
            "productName": data_json.get("productName"),
        }
        
        logger.info(f"Successfully queried status for order_id: {order_id}")
        return response
        
    except Exception as e:
        logger.error(f"Error querying clue status: {str(e)}", exc_info=True)
        # 即使出现异常，也要返回符合接口规范的响应
        return {
            "thirdPartyId": load_id or "",
            "orderId": order_id,
            "status": "2002",
            "statusTime": str(datetime.now()),
            "statusDesc": f"查询失败: {str(e)}",
        }

