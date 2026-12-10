from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from uuid import UUID

class FeedbackCreate(BaseModel):
    campaign_id: UUID
    delivery_id: Optional[UUID] = None
    feedback_text: str = Field(..., min_length=1)
    channel: str
    language: str
    recipient: Optional[str] = None

class FeedbackResponse(BaseModel):
    id: UUID
    campaign_id: UUID
    delivery_id: Optional[UUID]
    feedback_text: str
    channel: str
    language: str
    recipient: Optional[str]
    sentiment: Optional[str]
    sentiment_score: Optional[float]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class FeedbackOverview(BaseModel):
    total_feedback: int
    positive_count: int
    positive_percentage: float
    neutral_count: int
    neutral_percentage: float
    negative_count: int
    negative_percentage: float

class SentimentTrendItem(BaseModel):
    date: str
    positive: int
    neutral: int
    negative: int
    total: int

class FeedbackPaginatedResponse(BaseModel):
    items: List[FeedbackResponse]
    total: int
    page: int
    size: int
