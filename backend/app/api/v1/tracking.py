import base64
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response, RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from datetime import datetime

from backend.app.database.session import get_db
from backend.app.utils.tracking import decode_token
from backend.app.models.communication import CommunicationDelivery
from backend.app.models.communication import CommunicationDelivery
from backend.app.models.communication_engagement import CommunicationEngagement

router = APIRouter()

# 1x1 transparent GIF base64 encoded
TRANSPARENT_PIXEL = base64.b64decode(
    "R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7"
)

@router.get("/open/{token}")
async def track_open(token: str, db: AsyncSession = Depends(get_db)):
    """
    Track an email open event and return a 1x1 transparent GIF.
    """
    try:
        payload = decode_token(token)
        if payload.get("type") != "open":
            raise Exception("Invalid token type")
            
        delivery_id = payload.get("d_id")
        
        # Check if we already recorded an open for this delivery
        # To avoid duplicate events inflating unique opens
        existing_event = await db.execute(
            select(CommunicationEngagement).where(
                CommunicationEngagement.delivery_id == delivery_id,
                CommunicationEngagement.event_type == "OPEN"
            )
        )
        if not existing_event.scalars().first():
            # Get delivery to get campaign and recipient info
            result = await db.execute(select(CommunicationDelivery).where(CommunicationDelivery.id == delivery_id))
            delivery = result.scalars().first()
            if delivery:
                engagement = CommunicationEngagement(
                    campaign_id=delivery.campaign_id,
                    delivery_id=delivery.id,
                    event_type="OPEN",
                    recipient=delivery.recipient,
                    channel=delivery.channel,
                    created_at=datetime.utcnow()
                )
                db.add(engagement)
                await db.commit()
    except Exception:
        # Fail silently for invalid tokens to avoid exposing anything
        # and always return the pixel so the email doesn't show a broken image icon.
        pass

    return Response(content=TRANSPARENT_PIXEL, media_type="image/gif")

@router.get("/click/{token}")
async def track_click(token: str, db: AsyncSession = Depends(get_db)):
    """
    Track a click event and redirect to the target URL.
    """
    try:
        payload = decode_token(token)
        if payload.get("type") != "click":
            raise HTTPException(status_code=400, detail="Invalid token type")
            
        delivery_id = payload.get("d_id")
        target_url = payload.get("url")
        
        if not target_url:
            raise HTTPException(status_code=400, detail="Missing target URL")

        # Record click
        result = await db.execute(select(CommunicationDelivery).where(CommunicationDelivery.id == delivery_id))
        delivery = result.scalars().first()
        if delivery:
            engagement = CommunicationEngagement(
                campaign_id=delivery.campaign_id,
                delivery_id=delivery.id,
                event_type="CLICK",
                recipient=delivery.recipient,
                channel=delivery.channel,
                target_url=target_url,
                created_at=datetime.utcnow()
            )
            db.add(engagement)
            await db.commit()
            
        return RedirectResponse(url=target_url)
    except Exception as e:
        if isinstance(e, HTTPException):
            raise e
        raise HTTPException(status_code=400, detail="Invalid tracking token")
