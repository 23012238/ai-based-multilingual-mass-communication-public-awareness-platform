from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from datetime import datetime
from typing import Optional
from uuid import uuid4

from backend.app.database.session import get_db
from backend.app.auth.deps import get_current_user
from backend.app.models.user import User
from backend.app.models.push_subscription import PushSubscription
from backend.app.schemas.push import (
    PushSubscriptionCreate,
    PushSubscriptionResponse,
    PushSubscriptionStatusResponse,
    PushTestRequest,
    PushTestResponse
)
from backend.app.services.push_service import push_service
from backend.app.config.settings import settings

router = APIRouter()

@router.get("/vapid-public-key")
async def get_vapid_public_key(current_user: User = Depends(get_current_user)):
    """
    Get the VAPID public key required for browser Web Push subscription registration.
    """
    return {
        "publicKey": settings.VAPID_PUBLIC_KEY,
        "isConfigured": push_service.is_configured()
    }

@router.get("/status", response_model=PushSubscriptionStatusResponse)
async def get_push_status(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Check the current authenticated user's push notification subscription status.
    """
    stmt = select(PushSubscription).where(
        PushSubscription.user_id == current_user.id,
        PushSubscription.is_active == True
    )
    result = await db.execute(stmt)
    active_subs = result.scalars().all()

    return PushSubscriptionStatusResponse(
        is_subscribed=len(active_subs) > 0,
        active_subscriptions=len(active_subs),
        vapid_public_key=settings.VAPID_PUBLIC_KEY,
        is_configured=push_service.is_configured()
    )

@router.post("/subscribe", response_model=PushSubscriptionResponse)
async def subscribe_push(
    sub_data: PushSubscriptionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Register or renew a browser Web Push subscription for the authenticated user.
    """
    if not sub_data.endpoint or not sub_data.endpoint.startswith("http"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Valid push subscription endpoint URL is required."
        )

    if not sub_data.keys.p256dh or not sub_data.keys.auth:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Subscription keys (p256dh and auth) are required."
        )

    # Check for existing subscription by endpoint
    stmt = select(PushSubscription).where(PushSubscription.endpoint == sub_data.endpoint)
    res = await db.execute(stmt)
    subscription = res.scalar_one_or_none()

    now = datetime.utcnow()
    if subscription:
        # Update and re-activate existing subscription for current user
        subscription.user_id = current_user.id
        subscription.p256dh = sub_data.keys.p256dh
        subscription.auth = sub_data.keys.auth
        subscription.user_agent = sub_data.user_agent
        subscription.is_active = True
        subscription.updated_at = now
    else:
        # Create new subscription
        subscription = PushSubscription(
            id=uuid4(),
            user_id=current_user.id,
            endpoint=sub_data.endpoint,
            p256dh=sub_data.keys.p256dh,
            auth=sub_data.keys.auth,
            user_agent=sub_data.user_agent,
            is_active=True,
            created_at=now,
            updated_at=now
        )
        db.add(subscription)

    await db.commit()
    await db.refresh(subscription)

    return subscription

@router.post("/unsubscribe")
async def unsubscribe_push(
    endpoint: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Deactivate current user's push subscriptions.
    """
    stmt = select(PushSubscription).where(
        PushSubscription.user_id == current_user.id,
        PushSubscription.is_active == True
    )
    if endpoint:
        stmt = stmt.where(PushSubscription.endpoint == endpoint)

    res = await db.execute(stmt)
    subscriptions = res.scalars().all()

    now = datetime.utcnow()
    for sub in subscriptions:
        sub.is_active = False
        sub.updated_at = now

    await db.commit()

    return {
        "status": "UNSUBSCRIBED",
        "message": f"Successfully deactivated {len(subscriptions)} push subscription(s)."
    }

@router.post("/test", response_model=PushTestResponse)
async def send_test_push_notification(
    test_req: PushTestRequest = PushTestRequest(),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Send a real Web Push test notification to all active devices of the current user.
    """
    if not push_service.is_configured():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Web Push notifications are not configured on this server (missing VAPID keys)."
        )

    # Sanitize URL to ensure only relative safe paths or matching origin
    safe_url = test_req.url or "/dashboards"
    if safe_url.startswith("http://") or safe_url.startswith("https://"):
        # Prevent open redirect to untrusted third-party domains
        if settings.FRONTEND_URL not in safe_url and "localhost" not in safe_url and "127.0.0.1" not in safe_url:
            safe_url = "/dashboards"

    result = await push_service.send_to_user_async(
        db=db,
        user_id=current_user.id,
        title=test_req.title or "Test Notification",
        body=test_req.body or "Real browser push notification verified.",
        url=safe_url
    )

    if result["total"] == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No active push subscription found for your account. Please enable browser notifications first."
        )

    if result["sent"] == 0 and result["failed"] > 0:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Failed to deliver push notification to device. The subscription may be expired or rejected by provider."
        )

    return PushTestResponse(
        status="SENT",
        message=f"Test notification dispatched: {result['sent']} delivered, {result['failed']} failed.",
        sent_count=result["sent"],
        failed_count=result["failed"]
    )
