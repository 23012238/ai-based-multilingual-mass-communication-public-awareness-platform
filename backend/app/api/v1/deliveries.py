from typing import Optional
from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc

from backend.app.database.session import get_db
from backend.app.auth.deps import get_current_user
from backend.app.models.user import User
from backend.app.models.communication import CommunicationDelivery
from backend.app.schemas.delivery import DeliveryListResponse, DeliverySummary, DeliveryResponse

router = APIRouter()

@router.get("", response_model=DeliveryListResponse)
async def get_deliveries(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    campaign_id: Optional[str] = Query(None),
    channel: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    size: int = Query(50, ge=1, le=100)
):
    """Get a list of deliveries with optional filtering."""
    stmt = select(CommunicationDelivery)
    
    if campaign_id:
        stmt = stmt.where(CommunicationDelivery.campaign_id == campaign_id)
    if channel:
        stmt = stmt.where(CommunicationDelivery.channel == channel.upper())
    if status:
        stmt = stmt.where(CommunicationDelivery.status == status.upper())
        
    # Count total
    count_stmt = select(func.count()).select_from(stmt.subquery())
    count_res = await db.execute(count_stmt)
    total = count_res.scalar_one_or_none() or 0
    
    # Apply pagination and sorting
    stmt = stmt.order_by(desc(CommunicationDelivery.updated_at))
    stmt = stmt.offset((page - 1) * size).limit(size)
    
    res = await db.execute(stmt)
    items = res.scalars().all()
    
    return DeliveryListResponse(
        items=items,
        total=total,
        page=page,
        size=size
    )

@router.get("/summary", response_model=DeliverySummary)
async def get_deliveries_summary(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    campaign_id: Optional[str] = Query(None)
):
    """Get delivery summary counts."""
    stmt = select(CommunicationDelivery.status, func.count(CommunicationDelivery.id)).group_by(CommunicationDelivery.status)
    
    if campaign_id:
        stmt = stmt.where(CommunicationDelivery.campaign_id == campaign_id)
        
    res = await db.execute(stmt)
    counts = dict(res.all())
    
    total = sum(counts.values())
    delivered = counts.get("SENT", 0) + counts.get("DELIVERED", 0)
    failed = counts.get("FAILED", 0)
    pending = counts.get("PENDING", 0)
    retrying = counts.get("RETRYING", 0)
    
    return DeliverySummary(
        total=total,
        delivered=delivered,
        failed=failed,
        pending=pending,
        retrying=retrying
    )

@router.get("/campaigns/{campaign_id}/deliveries", response_model=DeliveryListResponse)
async def get_campaign_deliveries(
    campaign_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    page: int = Query(1, ge=1),
    size: int = Query(50, ge=1, le=100)
):
    """Get deliveries for a specific campaign."""
    return await get_deliveries(db, current_user, campaign_id, None, None, page, size)
