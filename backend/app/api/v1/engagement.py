from typing import Optional
from datetime import datetime
from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
import json

from backend.app.database.session import get_db
from backend.app.auth.deps import get_current_user
from backend.app.models.user import User
from backend.app.models.communication import CommunicationDelivery
from backend.app.models.communication_engagement import CommunicationEngagement
from backend.app.models.feedback import Feedback
from backend.app.services.ai_service import ai_service
from backend.app.schemas.engagement import (
    ResponseRequest, ParticipationRequest, EngagementSummaryResponse
)
from pydantic import BaseModel
from fastapi.responses import HTMLResponse, RedirectResponse
from backend.app.utils.tracking import decode_token
from backend.app.config.settings import settings
class FeedbackSubmitRequest(BaseModel):
    token: str
    sentiment: str
    feedback_text: Optional[str] = None


router = APIRouter()

@router.get("/summary", response_model=EngagementSummaryResponse)
async def get_engagement_summary(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    campaign_id: Optional[str] = Query(None)
):
    """
    Get engagement summary metrics.
    """
    # Base query for delivered items (SENT or DELIVERED)
    delivery_stmt = select(func.count(CommunicationDelivery.id)).where(
        CommunicationDelivery.status.in_(["SENT", "DELIVERED"])
    )
    if campaign_id:
        delivery_stmt = delivery_stmt.where(CommunicationDelivery.campaign_id == campaign_id)
        
    delivery_res = await db.execute(delivery_stmt)
    total_delivered = delivery_res.scalar_one_or_none() or 0

    # Base query for engagements
    engagement_stmt = select(CommunicationEngagement.event_type, func.count(CommunicationEngagement.id)).group_by(CommunicationEngagement.event_type)
    if campaign_id:
        engagement_stmt = engagement_stmt.where(CommunicationEngagement.campaign_id == campaign_id)
        
    engagement_res = await db.execute(engagement_stmt)
    engagements = dict(engagement_res.all())
    
    total_opened = engagements.get("OPEN", 0)
    total_clicks = engagements.get("CLICK", 0)
    total_responses = engagements.get("RESPONSE", 0)
    total_participation = engagements.get("PARTICIPATION", 0)
    total_interested = engagements.get("INTERESTED", 0)
    total_not_interested = engagements.get("NOT_INTERESTED", 0)
    
    # Calculate unique opens/clicks/responses/participation by delivery_id
    unique_stmt = select(CommunicationEngagement.event_type, func.count(func.distinct(CommunicationEngagement.delivery_id))).group_by(CommunicationEngagement.event_type)
    if campaign_id:
        unique_stmt = unique_stmt.where(CommunicationEngagement.campaign_id == campaign_id)
        
    unique_res = await db.execute(unique_stmt)
    unique_metrics = dict(unique_res.all())
    
    unique_opened = unique_metrics.get("OPEN", 0)
    unique_clickers = unique_metrics.get("CLICK", 0)
    unique_respondents = unique_metrics.get("RESPONSE", 0)
    unique_participants = unique_metrics.get("PARTICIPATION", 0)
    unique_interested = unique_metrics.get("INTERESTED", 0)
    unique_not_interested = unique_metrics.get("NOT_INTERESTED", 0)
    
    unique_responded_overall = unique_interested + unique_not_interested
    no_response = max(0, total_delivered - unique_responded_overall)
    
    open_rate = round((unique_opened / total_delivered * 100), 2) if total_delivered > 0 else 0.0
    ctr = round((unique_clickers / total_delivered * 100), 2) if total_delivered > 0 else 0.0
    response_rate = round((unique_respondents / total_delivered * 100), 2) if total_delivered > 0 else 0.0
    participation_rate = round((unique_participants / total_delivered * 100), 2) if total_delivered > 0 else 0.0

    return {
        "total_delivered": total_delivered,
        "total_opened": total_opened,
        "unique_opened": unique_opened,
        "total_clicks": total_clicks,
        "unique_clickers": unique_clickers,
        "open_rate": open_rate,
        "click_through_rate": ctr,
        "total_responses": total_responses,
        "unique_respondents": unique_respondents,
        "response_rate": response_rate,
        "total_participation": total_participation,
        "unique_participants": unique_participants,
        "participation_rate": participation_rate,
        "total_interested": total_interested,
        "unique_interested": unique_interested,
        "total_not_interested": total_not_interested,
        "unique_not_interested": unique_not_interested,
        "no_response": no_response
    }


@router.get("/interest")
async def track_interest(
    token: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Track an 'Interested' click and redirect to confirmation page.
    """
    frontend_url = settings.FRONTEND_URL.rstrip('/')
    try:
        payload = decode_token(token)
        if payload.get("type") != "interested":
            return RedirectResponse(url=f"{frontend_url}/engagement/confirmation?status=invalid")
            
        delivery_id = payload.get("d_id")
        if not delivery_id:
            return RedirectResponse(url=f"{frontend_url}/engagement/confirmation?status=invalid")

        result = await db.execute(select(CommunicationDelivery).where(CommunicationDelivery.id == delivery_id))
        delivery = result.scalars().first()
        if not delivery:
            return RedirectResponse(url=f"{frontend_url}/engagement/confirmation?status=invalid")

        engagement = CommunicationEngagement(
            campaign_id=delivery.campaign_id,
            delivery_id=delivery.id,
            event_type="INTERESTED",
            recipient=delivery.recipient,
            channel=delivery.channel,
            created_at=datetime.utcnow()
        )
        db.add(engagement)
        await db.commit()
        return RedirectResponse(url=f"{frontend_url}/engagement/confirmation?status=success&type=interested")

    except Exception:
        return RedirectResponse(url=f"{frontend_url}/engagement/confirmation?status=invalid")


@router.get("/not-interested")
async def track_not_interested(
    token: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Track a 'Not Interested' click and redirect to confirmation page.
    """
    frontend_url = settings.FRONTEND_URL.rstrip('/')
    try:
        payload = decode_token(token)
        if payload.get("type") != "not_interested":
            return RedirectResponse(url=f"{frontend_url}/engagement/confirmation?status=invalid")
            
        delivery_id = payload.get("d_id")
        if not delivery_id:
            return RedirectResponse(url=f"{frontend_url}/engagement/confirmation?status=invalid")

        result = await db.execute(select(CommunicationDelivery).where(CommunicationDelivery.id == delivery_id))
        delivery = result.scalars().first()
        if not delivery:
            return RedirectResponse(url=f"{frontend_url}/engagement/confirmation?status=invalid")

        engagement = CommunicationEngagement(
            campaign_id=delivery.campaign_id,
            delivery_id=delivery.id,
            event_type="NOT_INTERESTED",
            recipient=delivery.recipient,
            channel=delivery.channel,
            created_at=datetime.utcnow()
        )
        db.add(engagement)
        await db.commit()
        return RedirectResponse(url=f"{frontend_url}/engagement/confirmation?status=success&type=not_interested")

    except Exception:
        return RedirectResponse(url=f"{frontend_url}/engagement/confirmation?status=invalid")



@router.post("/response")
async def track_response(
    request: ResponseRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Secure endpoint to track responses.
    """
    try:
        payload = decode_token(request.tracking_token)
        delivery_id = payload.get("d_id")
        
        # We allow "open" or "click" or any valid token type for now as long as it has a valid delivery id.
        if not delivery_id:
             raise HTTPException(status_code=400, detail="Invalid token payload")

        result = await db.execute(select(CommunicationDelivery).where(CommunicationDelivery.id == delivery_id))
        delivery = result.scalars().first()
        if not delivery:
            raise HTTPException(status_code=404, detail="Delivery not found")

        engagement = CommunicationEngagement(
            campaign_id=delivery.campaign_id,
            delivery_id=delivery.id,
            event_type="RESPONSE",
            recipient=delivery.recipient,
            channel=request.channel,
            response_content=request.response_content,
            created_at=datetime.utcnow()
        )
        db.add(engagement)
        await db.commit()
        return {"status": "success"}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail="Invalid tracking token")


@router.post("/participation")
async def track_participation(
    request: ParticipationRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Secure endpoint to track participation events.
    """
    try:
        payload = decode_token(request.tracking_token)
        delivery_id = payload.get("d_id")
        
        if not delivery_id:
             raise HTTPException(status_code=400, detail="Invalid token payload")

        result = await db.execute(select(CommunicationDelivery).where(CommunicationDelivery.id == delivery_id))
        delivery = result.scalars().first()
        if not delivery:
            raise HTTPException(status_code=404, detail="Delivery not found")

        engagement = CommunicationEngagement(
            campaign_id=delivery.campaign_id,
            delivery_id=delivery.id,
            event_type="PARTICIPATION",
            recipient=delivery.recipient,
            channel=delivery.channel,
            participation_type=request.participation_type,
            metadata_info=json.dumps(request.metadata_info) if request.metadata_info else None,
            created_at=datetime.utcnow()
        )
        db.add(engagement)
        await db.commit()
        return {"status": "success"}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail="Invalid tracking token")


@router.get("/feedback/{token}", response_class=HTMLResponse)
async def quick_feedback(
    token: str,
    sentiment: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Handle quick feedback link clicks from email.
    """
    try:
        payload = decode_token(token)
        if payload.get("type") != "feedback":
            raise HTTPException(status_code=400, detail="Invalid token type")
            
        delivery_id = payload.get("d_id")
        if not delivery_id:
            raise HTTPException(status_code=400, detail="Invalid token payload")

        result = await db.execute(select(CommunicationDelivery).where(CommunicationDelivery.id == delivery_id))
        delivery = result.scalars().first()
        if not delivery:
            raise HTTPException(status_code=404, detail="Delivery not found")

        # Check if feedback already exists for this delivery
        fb_result = await db.execute(select(Feedback).where(Feedback.delivery_id == delivery.id))
        existing_fb = fb_result.scalars().first()
        if existing_fb:
            return HTMLResponse(content="""
            <html>
                <body style="font-family: sans-serif; text-align: center; padding: 50px; background-color: #f1f5f9;">
                    <div style="background: white; padding: 40px; border-radius: 10px; max-width: 500px; margin: auto; box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1);">
                        <h2 style="color: #3b82f6;">Feedback Already Received</h2>
                        <p style="color: #64748b;">You have already submitted feedback for this message. Thank you!</p>
                    </div>
                </body>
            </html>
            """)

        # Determine sentiment standard
        sentiment_std = sentiment.capitalize()
        if sentiment_std not in ["Positive", "Neutral", "Negative"]:
            sentiment_std = "Neutral"

        db_feedback = Feedback(
            campaign_id=delivery.campaign_id,
            delivery_id=delivery.id,
            feedback_text="",
            channel=delivery.channel,
            language="en", # Defaulting
            recipient=delivery.recipient,
            sentiment=sentiment_std,
            sentiment_score=1.0 if sentiment_std == "Positive" else (0.5 if sentiment_std == "Neutral" else 0.0)
        )
        db.add(db_feedback)
        await db.commit()
        
        return HTMLResponse(content=f"""
        <html>
            <body style="font-family: sans-serif; text-align: center; padding: 50px; background-color: #f1f5f9;">
                <div style="background: white; padding: 40px; border-radius: 10px; max-width: 500px; margin: auto; box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1);">
                    <h2 style="color: #10b981;">Thank you for your feedback!</h2>
                    <p style="color: #64748b;">Your response ({sentiment_std}) has been recorded.</p>
                </div>
            </body>
        </html>
        """)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail="Invalid tracking token")


@router.post("/feedback")
async def submit_written_feedback(
    request: FeedbackSubmitRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Handle written feedback submission from the public page.
    """
    try:
        payload = decode_token(request.token)
        if payload.get("type") != "feedback":
            raise HTTPException(status_code=400, detail="Invalid token type")
            
        delivery_id = payload.get("d_id")
        if not delivery_id:
            raise HTTPException(status_code=400, detail="Invalid token payload")

        result = await db.execute(select(CommunicationDelivery).where(CommunicationDelivery.id == delivery_id))
        delivery = result.scalars().first()
        if not delivery:
            raise HTTPException(status_code=404, detail="Delivery not found")

        # Check if feedback already exists
        fb_result = await db.execute(select(Feedback).where(Feedback.delivery_id == delivery.id))
        existing_fb = fb_result.scalars().first()
        
        if existing_fb:
            if existing_fb.feedback_text:
                raise HTTPException(status_code=400, detail="Written feedback already submitted.")
            else:
                # Update existing quick feedback with written text
                existing_fb.feedback_text = request.feedback_text or ""
                if request.feedback_text:
                    try:
                        sentiment_result = await ai_service.analyze_sentiment(request.feedback_text)
                        existing_fb.sentiment = sentiment_result.get("sentiment", request.sentiment.capitalize())
                        existing_fb.sentiment_score = sentiment_result.get("score")
                    except Exception:
                        pass
                await db.commit()
                return {"status": "success", "message": "Feedback updated"}

        # Determine sentiment
        final_sentiment = request.sentiment.capitalize()
        final_score = 1.0 if final_sentiment == "Positive" else (0.5 if final_sentiment == "Neutral" else 0.0)
        
        if request.feedback_text:
            try:
                sentiment_result = await ai_service.analyze_sentiment(request.feedback_text)
                final_sentiment = sentiment_result.get("sentiment", final_sentiment)
                final_score = sentiment_result.get("score", final_score)
            except Exception:
                pass

        db_feedback = Feedback(
            campaign_id=delivery.campaign_id,
            delivery_id=delivery.id,
            feedback_text=request.feedback_text or "",
            channel=delivery.channel,
            language="en",
            recipient=delivery.recipient,
            sentiment=final_sentiment,
            sentiment_score=final_score
        )
        db.add(db_feedback)
        await db.commit()
        
        return {"status": "success"}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail="Invalid tracking token")
