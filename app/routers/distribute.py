
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, timedelta
import logging
import aiohttp
from typing import Optional, List, Dict, Any

from app import models, schemas, crud
from app.db import get_db
from app.config import settings
from app.utils.feishu_notify import send_feishu_message

# 配置日志
logger = logging.getLogger(__name__)

router = APIRouter()


# 分发日志查询
@router.get("/logs", response_model=List[Dict[str, Any]])
async def get_distribute_logs(
    customer_id: Optional[int] = Query(None),
    data_id: Optional[int] = Query(None),
    start: Optional[str] = Query(None),
    end: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, le=500),
    db: AsyncSession = Depends(get_db)
):
    """
    查询分发日志
    - 支持按客户ID、数据ID、时间范围、状态筛选
    - 支持分页
    """
    try:
        logger.info(f"Querying distribute logs with filters: customer_id={customer_id}, data_id={data_id}, status={status}")
        
        # 构建查询条件
        query = select(models.DistributeLog)
        
        if customer_id:
            query = query.filter(models.DistributeLog.customer_id == customer_id)
        if data_id:
            query = query.filter(models.DistributeLog.data_id == data_id)
        if status:
            query = query.filter(models.DistributeLog.status == status)
        if start:
            start_date = datetime.strptime(start, "%Y-%m-%d")
            query = query.filter(models.DistributeLog.distribute_time >= start_date)
        if end:
            end_date = datetime.strptime(end, "%Y-%m-%d") + timedelta(days=1) - timedelta(seconds=1)
            query = query.filter(models.DistributeLog.distribute_time <= end_date)
        
        # 添加分页和排序
        query = query.offset(skip).limit(limit).order_by(models.DistributeLog.distribute_time.desc())
        
        # 执行查询
        result = await db.execute(query)
        logs = result.scalars().all()
        
        # 格式化响应
        formatted_logs = [{
            "id": log.id,
            "data_id": log.data_id,
            "customer_id": log.customer_id,
            "distribute_time": log.distribute_time,
            "status": log.status,
            "response": log.response,
            "price": log.price,
            "remark": log.remark
        } for log in logs]
        
        logger.info(f"Found {len(formatted_logs)} distribute logs")
        return formatted_logs
        
    except ValueError as e:
        logger.error(f"Invalid date format: {str(e)}", exc_info=True)
        raise HTTPException(status_code=400, detail=f"Invalid date format: {str(e)}")
    except Exception as e:
        logger.error(f"Error querying distribute logs: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


# 数据分发接口 - 实现完整的分发逻辑
@router.post("/data", response_model=schemas.DistributeLogOut)
async def distribute_data(
    data_id: int,
    customer_id: int,
    price: Optional[float] = None,
    db: AsyncSession = Depends(get_db)
):
    """
    分发数据到指定客户
    - 验证数据和客户存在性
    - 确定价格（从定价表或手动指定）
    - 调用客户接口（如果配置了回调URL）
    - 记录分发日志
    - 更新数据状态
    - 发送通知（可选）
    """
    try:
        logger.info(f"Distributing data {data_id} to customer {customer_id}")
        
        async with db.begin():
            # 1. 查询数据和客户
            result = await db.execute(
                select(models.DataRecord).filter(models.DataRecord.id == data_id)
            )
            data_record = result.scalars().first()
            
            result = await db.execute(
                select(models.Customer).filter(models.Customer.id == customer_id)
            )
            customer = result.scalars().first()
            
            if not data_record:
                raise HTTPException(status_code=404, detail=f"Data record {data_id} not found")
            if not customer:
                raise HTTPException(status_code=404, detail=f"Customer {customer_id} not found")
            
            # 2. 检查数据是否已分发
            if data_record.status == "distributed":
                raise HTTPException(status_code=400, detail=f"Data record {data_id} has already been distributed")
            
            # 3. 确定价格
            if price is None:
                result = await db.execute(
                    select(models.PricingRule).filter(models.PricingRule.customer_id == customer_id)
                )
                pricing_rule = result.scalars().first()
                price = pricing_rule.price if pricing_rule else 0.0
            
            # 4. 准备分发数据
            distribute_payload = {
                "id": data_record.id,
                "name": data_record.name,
                "mobile": data_record.mobile,
                "plate_no": data_record.plate_no,
                "province": data_record.province,
                "city": data_record.city,
                "request_id": data_record.request_id,
                "data_json": data_record.data_json,
                "distribute_time": datetime.now().isoformat()
            }
            
            # 5. 调用客户回调接口（如果配置了）
            response_data = None
            if customer.callback_url:
                try:
                    async with aiohttp.ClientSession() as session:
                        async with session.post(
                            customer.callback_url,
                            json=distribute_payload,
                            headers={"Content-Type": "application/json"},
                            timeout=settings.DISTRIBUTE_TIMEOUT
                        ) as response:
                            response_status = "success" if response.status == 200 else "failed"
                            response_data = await response.text()
                            
                            logger.info(f"Callback to {customer.callback_url} returned status: {response_status}")
                except Exception as e:
                    logger.error(f"Error calling customer callback URL: {str(e)}")
                    response_status = "failed"
                    response_data = str(e)
            else:
                # 如果没有回调URL，默认为成功
                response_status = "success"
                logger.info(f"No callback URL configured for customer {customer_id}")
            
            # 6. 创建分发日志
            distribute_log = await crud.create_distribute_log(
                db,
                data_id=data_id,
                customer_id=customer_id,
                status=response_status,
                response=response_data,
                price=price,
                remark=f"Distributed to {customer.name}"
            )
            
            # 7. 更新数据记录状态
            await crud.update_data_record_status(db, data_id, "distributed")
            
        # 8. 发送飞书通知
        if settings.FEISHU_WEBHOOK and response_status == "success":
            notify_data = {
                "title": "数据分发成功",
                "text": f"数据ID: {data_id}\n客户ID: {customer_id}\n客户名称: {customer.name}\n价格: {price}\n分发时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            }
            await send_feishu_message(notify_data)
        
        logger.info(f"Successfully distributed data {data_id} to customer {customer_id}")
        return distribute_log
        
    except HTTPException:
        # 重新抛出HTTP异常
        raise
    except Exception as e:
        logger.error(f"Error distributing data {data_id} to customer {customer_id}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


# 批量分发接口
@router.post("/batch", response_model=Dict[str, Any])
async def batch_distribute_data(
    data_ids: List[int],
    customer_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    批量分发数据到指定客户
    """
    results = []
    success_count = 0
    failed_count = 0
    
    try:
        logger.info(f"Batch distributing {len(data_ids)} records to customer {customer_id}")
        
        for data_id in data_ids:
            try:
                # 调用单个分发接口
                distribute_result = await distribute_data(data_id, customer_id, None, db)
                results.append({
                    "data_id": data_id,
                    "status": "success",
                    "log_id": distribute_result.id
                })
                success_count += 1
            except Exception as e:
                results.append({
                    "data_id": data_id,
                    "status": "failed",
                    "error": str(e)
                })
                failed_count += 1
                logger.error(f"Failed to distribute data {data_id}: {str(e)}")
        
        # 发送批量分发结果通知
        if settings.FEISHU_WEBHOOK:
            notify_data = {
                "title": "批量分发结果",
                "text": f"总数量: {len(data_ids)}\n成功: {success_count}\n失败: {failed_count}\n客户ID: {customer_id}\n完成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            }
            await send_feishu_message(notify_data)
        
        return {
            "total": len(data_ids),
            "success": success_count,
            "failed": failed_count,
            "results": results
        }
        
    except Exception as e:
        logger.error(f"Error in batch distribute: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")
