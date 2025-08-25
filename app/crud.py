from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app import models, schemas
from typing import Optional, List, Dict, Any
import logging

# 配置日志
logger = logging.getLogger(__name__)


async def create_data_record(db: AsyncSession, record: schemas.DataRecordIn) -> models.DataRecord:
    """创建数据记录"""
    try:
        record_dict = record.dict()
        # 保证 data_json 字段为 dict 类型
        if record_dict.get("data_json") is None:
            record_dict["data_json"] = {}
        elif not isinstance(record_dict["data_json"], dict):
            import json
            try:
                record_dict["data_json"] = json.loads(record_dict["data_json"])
            except Exception:
                record_dict["data_json"] = {}
        db_record = models.DataRecord(**record_dict)
        db.add(db_record)
        await db.commit()
        await db.refresh(db_record)
        logger.info(f"Created data record with id: {db_record.id}")
        return db_record
    except Exception as e:
        await db.rollback()
        logger.error(f"Error creating data record: {str(e)}")
        raise


async def get_data_record(db: AsyncSession, record_id: int) -> Optional[models.DataRecord]:
    """获取指定ID的数据记录"""
    try:
        result = await db.execute(
            select(models.DataRecord).filter(models.DataRecord.id == record_id)
        )
        return result.scalars().first()
    except Exception as e:
        logger.error(f"Error getting data record {record_id}: {str(e)}")
        raise


async def create_distribute_log(db: AsyncSession, data_id: int, customer_id: int, status: str, 
                               response: Optional[str], price: float, remark: Optional[str] = None) -> models.DistributeLog:
    """创建分发日志"""
    try:
        log = models.DistributeLog(
            data_id=data_id,
            customer_id=customer_id,
            status=status,
            response=response,
            price=price,
            remark=remark
        )
        db.add(log)
        await db.commit()
        await db.refresh(log)
        logger.info(f"Created distribute log for data {data_id} and customer {customer_id}")
        return log
    except Exception as e:
        await db.rollback()
        logger.error(f"Error creating distribute log: {str(e)}")
        raise


async def get_data_records_by_status(db: AsyncSession, status: str, skip: int = 0, limit: int = 100) -> List[models.DataRecord]:
    """获取指定状态的数据记录列表"""
    try:
        result = await db.execute(
            select(models.DataRecord)
            .filter(models.DataRecord.status == status)
            .offset(skip)
            .limit(limit)
            .order_by(models.DataRecord.created_at.desc())
        )
        return result.scalars().all()
    except Exception as e:
        logger.error(f"Error getting data records by status {status}: {str(e)}")
        raise


async def update_data_record_status(db: AsyncSession, record_id: int, status: str) -> Optional[models.DataRecord]:
    """更新数据记录的状态"""
    try:
        record = await get_data_record(db, record_id)
        if record:
            record.status = status
            await db.commit()
            await db.refresh(record)
            logger.info(f"Updated data record {record_id} status to {status}")
        return record
    except Exception as e:
        await db.rollback()
        logger.error(f"Error updating data record {record_id} status: {str(e)}")
        raise


async def check_duplicate_record(db: AsyncSession, mobile: str, name: str) -> bool:
    """检查 data_records 表中是否存在重复记录（mobile+name）"""
    try:
        result = await db.execute(
            select(models.DataRecord)
            .filter(
                models.DataRecord.mobile == mobile,
                models.DataRecord.name == name
            )
        )
        return result.scalars().first() is not None
    except Exception as e:
        logger.error(f"Error checking duplicate record: {str(e)}")
        raise


async def create_duplicate_record(db: AsyncSession, mobile: str, name: str, plate_no: str, province: str = None, city: str = None, upstream_id: int = None, request_id: str = None, remark: str = None) -> models.DuplicateRecord:
    """创建重复记录，记录所有关键字段"""
    try:
        duplicate = models.DuplicateRecord(
            mobile=mobile,
            name=name,
            plate_no=plate_no,
            province=province,
            city=city,
            upstream_id=upstream_id,
            request_id=request_id,
            remark=remark
        )
        db.add(duplicate)
        await db.commit()
        await db.refresh(duplicate)
        logger.info(f"Created duplicate record for mobile {mobile}, name {name}, plate_no {plate_no}")
        return duplicate
    except Exception as e:
        await db.rollback()
        logger.error(f"Error creating duplicate record: {str(e)}")
        raise
