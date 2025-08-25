
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from app import models
from app.db import get_db
from datetime import datetime

router = APIRouter()


@router.get("/dashboard/summary")
async def dashboard_summary(customer_id: int = None, start: str = None, end: str = None, db: AsyncSession = Depends(get_db)):
    # 构建异步查询条件
    filters = []
    if customer_id:
        filters.append(models.DistributeLog.customer_id == customer_id)
    if start:
        filters.append(models.DistributeLog.distribute_time >= start)
    if end:
        filters.append(models.DistributeLog.distribute_time <= end)
    stmt = select(
        func.count(models.DistributeLog.id),
        func.coalesce(func.sum(models.DistributeLog.price), 0)
    )
    if filters:
        stmt = stmt.filter(and_(*filters))
    result = await db.execute(stmt)
    total_count, total_amount = result.one()
    return {
        "total_count": total_count,
        "total_amount": float(total_amount)
    }
