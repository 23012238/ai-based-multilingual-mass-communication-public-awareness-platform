from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from uuid import UUID
from datetime import datetime

class PushSubscriptionKeys(BaseModel):
    p256dh: str = Field(..., description="P-256 public key from browser")
    auth: str = Field(..., description="Authentication secret from browser")

class PushSubscriptionCreate(BaseModel):
    endpoint: str = Field(..., description="Unique push service subscription endpoint URL")
    keys: PushSubscriptionKeys = Field(..., description="Subscription keys (p256dh and auth)")
    user_agent: Optional[str] = Field(None, description="Optional browser user agent string")

class PushSubscriptionResponse(BaseModel):
    id: UUID
    user_id: Optional[UUID] = None
    endpoint: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class PushSubscriptionStatusResponse(BaseModel):
    is_subscribed: bool
    active_subscriptions: int
    vapid_public_key: Optional[str] = None
    is_configured: bool

class PushTestRequest(BaseModel):
    title: Optional[str] = Field("MassComm Platform Test", description="Notification title")
    body: Optional[str] = Field("Real browser push notification delivery test verified.", description="Notification body")
    url: Optional[str] = Field("/dashboards", description="Destination URL when clicked")

class PushTestResponse(BaseModel):
    status: str
    message: str
    sent_count: int
    failed_count: int
