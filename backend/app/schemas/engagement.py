from typing import Optional, Any
from datetime import datetime
from pydantic import BaseModel

class ResponseRequest(BaseModel):
    tracking_token: str
    response_content: str
    channel: str

class ParticipationRequest(BaseModel):
    tracking_token: str
    participation_type: str
    metadata_info: Optional[Any] = None

class EngagementSummaryResponse(BaseModel):
    total_delivered: int
    total_opened: int
    unique_opened: int
    total_clicks: int
    unique_clickers: int
    open_rate: float
    click_through_rate: float
    total_responses: int
    unique_respondents: int
    response_rate: float
    total_participation: int
    unique_participants: int
    participation_rate: float
    total_interested: int = 0
    unique_interested: int = 0
    total_not_interested: int = 0
    unique_not_interested: int = 0
    no_response: int = 0

class CampaignEngagementResponse(EngagementSummaryResponse):
    pass

class ResponseHistoryItem(BaseModel):
    channel: str
    recipient: Optional[str]
    response_content: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

class ParticipationHistoryItem(BaseModel):
    channel: str
    recipient: Optional[str]
    participation_type: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True
