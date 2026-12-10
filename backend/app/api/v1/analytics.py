from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.database.session import get_db
from backend.app.schemas.analytics import (
    AnalyticsSummaryResponse, ChannelPerformanceItem, LanguageReachItem
)
from backend.app.services.analytics_service import AnalyticsService
from backend.app.auth.deps import get_current_user
from backend.app.auth.rbac import require_permissions, Permission
from backend.app.models.user import User

router = APIRouter()

@router.get("/summary", response_model=AnalyticsSummaryResponse)
async def get_dashboard_summary(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.VIEW_ANALYTICS))
):
    """
    Get system-wide campaign & deliverability summary.
    Allowed Roles: Admin, Campaign Manager
    """
    return await AnalyticsService.get_dashboard_summary(db, current_user)


@router.get("/channels", response_model=List[ChannelPerformanceItem])
async def get_channel_metrics(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.VIEW_ANALYTICS))
):
    """
    Get performance metrics across target channels (WhatsApp, Voice, SMS, Social).
    Allowed Roles: Admin, Campaign Manager
    """
    return await AnalyticsService.get_channel_metrics(db, current_user)


@router.get("/languages", response_model=List[LanguageReachItem])
async def get_language_metrics(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.VIEW_ANALYTICS))
):
    """
    Get reach & engagement breakdown across 22+ regional Indic languages.
    Allowed Roles: Admin, Campaign Manager
    """
    return await AnalyticsService.get_language_metrics(db, current_user)
