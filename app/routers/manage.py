
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from app import models
from app.db import get_db
from typing import List

router = APIRouter()

# 上游管理
@router.get("/upstreams", response_model=List[dict])
async def list_upstreams(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(models.Upstream))
    return [
        {"id": u.id, "name": u.name, "api_url": u.api_url, "status": u.status}
        for u in result.scalars().all()
    ]

# 客户管理
@router.get("/customers", response_model=List[dict])
async def list_customers(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(models.Customer))
    return [
        {"id": c.id, "name": c.name, "callback_url": c.callback_url, "status": c.status}
        for c in result.scalars().all()
    ]

# 定价规则管理
@router.get("/pricing", response_model=List[dict])
async def list_pricing(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(models.PricingRule))
    return [
        {"id": p.id, "customer_id": p.customer_id, "data_type": p.data_type, "price": p.price, "status": p.status}
        for p in result.scalars().all()
    ]


# 结算单管理
@router.get("/settlements", response_model=List[dict])
async def list_settlements(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(models.Settlement))
    return [
        {"id": s.id, "customer_id": s.customer_id, "period_start": s.period_start, "period_end": s.period_end, "total_count": s.total_count, "total_amount": s.total_amount, "status": s.status}
        for s in result.scalars().all()
    ]

# 结算单自动生成
@router.post("/settlements/generate")
async def generate_settlement(customer_id: int, period_start: str, period_end: str, db: AsyncSession = Depends(get_db)):
    try:
        result = await db.execute(
            select(models.DistributeLog).filter(
                and_(
                    models.DistributeLog.customer_id == customer_id,
                    models.DistributeLog.distribute_time >= period_start,
                    models.DistributeLog.distribute_time <= period_end
                )
            )
        )
        logs = result.scalars().all()
        total_count = len(logs)
        total_amount = sum([log.price or 0 for log in logs])
        settlement = models.Settlement(
            customer_id=customer_id,
            period_start=period_start,
            period_end=period_end,
            total_count=total_count,
            total_amount=total_amount,
            status='pending'
        )
        db.add(settlement)
        await db.commit()
        await db.refresh(settlement)
        return {"msg": "settlement generated", "settlement_id": settlement.id}
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error generating settlement: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")
