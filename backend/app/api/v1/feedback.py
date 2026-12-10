from fastapi import APIRouter, Depends, HTTPException, Query, status
from typing import List, Optional
from datetime import datetime, timedelta
from sqlalchemy import func, desc
from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.database.session import get_db
from backend.app.models.feedback import Feedback
from backend.app.models.campaign import Campaign
from backend.app.schemas.feedback import FeedbackCreate, FeedbackResponse, FeedbackOverview, FeedbackPaginatedResponse, SentimentTrendItem
from backend.app.services.ai_service import ai_service
from backend.app.auth.deps import get_current_user
from backend.app.models.user import User, UserRole
import csv
from io import StringIO
from fastapi.responses import StreamingResponse

router = APIRouter()

@router.post("/", response_model=FeedbackResponse, status_code=status.HTTP_201_CREATED)
async def submit_feedback(
    request: FeedbackCreate,
    db: AsyncSession = Depends(get_db)
):
    """Submit audience feedback and perform AI sentiment analysis."""
    result = await db.execute(select(Campaign).filter(Campaign.id == request.campaign_id))
    campaign = result.scalars().first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")

    # Analyze sentiment
    sentiment_result = await ai_service.analyze_sentiment(request.feedback_text)

    db_feedback = Feedback(
        campaign_id=request.campaign_id,
        delivery_id=request.delivery_id,
        feedback_text=request.feedback_text,
        channel=request.channel,
        language=request.language,
        recipient=request.recipient,
        sentiment=sentiment_result["sentiment"],
        sentiment_score=sentiment_result["score"]
    )
    db.add(db_feedback)
    await db.commit()
    await db.refresh(db_feedback)
    return db_feedback

@router.get("/overview", response_model=FeedbackOverview)
async def get_feedback_overview(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role not in [UserRole.ADMIN, UserRole.MANAGER]:
        raise HTTPException(status_code=403, detail="Not authorized")

    total_result = await db.execute(select(func.count(Feedback.id)))
    total = total_result.scalar() or 0
    
    if total == 0:
        return FeedbackOverview(
            total_feedback=0, positive_count=0, positive_percentage=0.0,
            neutral_count=0, neutral_percentage=0.0, negative_count=0, negative_percentage=0.0
        )
        
    pos_result = await db.execute(select(func.count(Feedback.id)).filter(Feedback.sentiment == "Positive"))
    pos = pos_result.scalar() or 0
    
    neu_result = await db.execute(select(func.count(Feedback.id)).filter(Feedback.sentiment == "Neutral"))
    neu = neu_result.scalar() or 0
    
    neg_result = await db.execute(select(func.count(Feedback.id)).filter(Feedback.sentiment == "Negative"))
    neg = neg_result.scalar() or 0

    return FeedbackOverview(
        total_feedback=total,
        positive_count=pos,
        positive_percentage=(pos / total) * 100,
        neutral_count=neu,
        neutral_percentage=(neu / total) * 100,
        negative_count=neg,
        negative_percentage=(neg / total) * 100
    )

@router.get("/trend", response_model=List[SentimentTrendItem])
async def get_feedback_trend(
    days: int = Query(30, ge=7, le=90),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role not in [UserRole.ADMIN, UserRole.MANAGER]:
        raise HTTPException(status_code=403, detail="Not authorized")
        
    start_date = datetime.utcnow() - timedelta(days=days)
    
    result = await db.execute(select(Feedback).filter(Feedback.created_at >= start_date))
    feedbacks = result.scalars().all()
    
    trend_dict = {}
    for i in range(days + 1):
        d_str = (datetime.utcnow() - timedelta(days=i)).strftime("%Y-%m-%d")
        trend_dict[d_str] = {"positive": 0, "neutral": 0, "negative": 0, "total": 0}
        
    for f in feedbacks:
        d_str = f.created_at.strftime("%Y-%m-%d")
        if d_str in trend_dict:
            trend_dict[d_str]["total"] += 1
            if f.sentiment == "Positive":
                trend_dict[d_str]["positive"] += 1
            elif f.sentiment == "Neutral":
                trend_dict[d_str]["neutral"] += 1
            elif f.sentiment == "Negative":
                trend_dict[d_str]["negative"] += 1
                
    response_list = []
    for d in sorted(trend_dict.keys()):
        response_list.append(SentimentTrendItem(
            date=d,
            positive=trend_dict[d]["positive"],
            neutral=trend_dict[d]["neutral"],
            negative=trend_dict[d]["negative"],
            total=trend_dict[d]["total"]
        ))
    return response_list

@router.get("/", response_model=FeedbackPaginatedResponse)
async def get_feedback_list(
    page: int = Query(1, ge=1),
    size: int = Query(50, ge=1, le=100),
    campaign_id: Optional[str] = None,
    channel: Optional[str] = None,
    language: Optional[str] = None,
    sentiment: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role not in [UserRole.ADMIN, UserRole.MANAGER]:
        raise HTTPException(status_code=403, detail="Not authorized")
        
    query = select(Feedback)
    
    if campaign_id:
        query = query.filter(Feedback.campaign_id == campaign_id)
    if channel:
        query = query.filter(Feedback.channel == channel)
    if language:
        query = query.filter(Feedback.language == language)
    if sentiment:
        query = query.filter(Feedback.sentiment == sentiment)
        
    total_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(total_query)
    total = total_result.scalar() or 0
    
    items_query = query.order_by(desc(Feedback.created_at)).offset((page - 1) * size).limit(size)
    items_result = await db.execute(items_query)
    items = items_result.scalars().all()
    
    return FeedbackPaginatedResponse(
        items=items,
        total=total,
        page=page,
        size=size
    )

@router.get("/export")
async def export_feedback_csv(
    campaign_id: Optional[str] = None,
    channel: Optional[str] = None,
    sentiment: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role not in [UserRole.ADMIN, UserRole.MANAGER]:
        raise HTTPException(status_code=403, detail="Not authorized")

    query = select(Feedback).order_by(desc(Feedback.created_at))
    if campaign_id:
        query = query.filter(Feedback.campaign_id == campaign_id)
    if channel:
        query = query.filter(Feedback.channel == channel)
    if sentiment:
        query = query.filter(Feedback.sentiment == sentiment)
        
    result = await db.execute(query)
    feedbacks = result.scalars().all()
    
    f = StringIO()
    writer = csv.writer(f)
    writer.writerow(["ID", "Campaign ID", "Delivery ID", "Feedback", "Channel", "Language", "Recipient", "Sentiment", "Sentiment Score", "Date"])
    
    for fb in feedbacks:
        writer.writerow([
            str(fb.id),
            str(fb.campaign_id),
            str(fb.delivery_id) if fb.delivery_id else "",
            fb.feedback_text,
            fb.channel,
            fb.language,
            fb.recipient or "",
            fb.sentiment or "",
            str(fb.sentiment_score) if fb.sentiment_score is not None else "",
            fb.created_at.isoformat()
        ])
        
    f.seek(0)
    return StreamingResponse(
        iter([f.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=feedback_export.csv"}
    )
