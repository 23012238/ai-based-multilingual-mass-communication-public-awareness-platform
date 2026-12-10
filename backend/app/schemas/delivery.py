from typing import Optional, List
from pydantic import BaseModel, ConfigDict
from datetime import datetime
from uuid import UUID

class DeliverySummary(BaseModel):
    total: int
    delivered: int
    failed: int
    pending: int
    retrying: int

class DeliveryResponse(BaseModel):
    id: UUID
    campaign_id: UUID
    channel: str
    recipient: str
    status: str
    error_message: Optional[str] = None
    retry_count: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    sent_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)

class DeliveryListResponse(BaseModel):
    items: List[DeliveryResponse]
    total: int
    page: int
    size: int
