from uuid import UUID
from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, ConfigDict
from backend.app.models.campaign import CampaignStatus, PriorityLevel

class CampaignBase(BaseModel):
    title: str
    category: str = "Public Awareness"
    description: Optional[str] = None
    source_language: str = "en"
    target_languages: List[str] = ["hi", "ta", "te"]
    target_channels: List[str] = ["SMS", "WhatsApp", "Public Display"]
    priority: PriorityLevel = PriorityLevel.MEDIUM

class CampaignCreate(CampaignBase):
    ai_generated_text: Optional[str] = None
    original_text: Optional[str] = None
    template_id: Optional[UUID] = None
    segment_ids: Optional[List[UUID]] = []
    scheduled_at: Optional[datetime] = None
    assigned_to_id: Optional[UUID] = None

class CampaignUpdate(BaseModel):
    title: Optional[str] = None
    category: Optional[str] = None
    description: Optional[str] = None
    status: Optional[CampaignStatus] = None
    priority: Optional[PriorityLevel] = None
    scheduled_at: Optional[datetime] = None
    ai_generated_text: Optional[str] = None
    original_text: Optional[str] = None
    review_status: Optional[str] = None
    target_languages: Optional[List[str]] = None
    target_channels: Optional[List[str]] = None
    assigned_to_id: Optional[UUID] = None

class CampaignCloneRequest(BaseModel):
    new_title: Optional[str] = None

class CampaignStateTransitionRequest(BaseModel):
    notes: Optional[str] = None

class CampaignAssignRequest(BaseModel):
    assigned_to_id: Optional[UUID] = None

class ContentReviewRequest(BaseModel):
    edited_text: Optional[str] = None
    rejection_reason: Optional[str] = None

class CampaignScheduleRequest(BaseModel):
    scheduled_at: datetime
    timezone: Optional[str] = "UTC"
    frequency: Optional[str] = "One Time"
    target_channels: Optional[List[str]] = None
    target_audiences: Optional[List[str]] = None
    priority: Optional[PriorityLevel] = None
    scheduled_language: Optional[str] = None
    scheduled_region: Optional[str] = None

class TranslationRequest(BaseModel):
    target_languages: List[str]

class AuditLogResponse(BaseModel):
    id: UUID
    campaign_id: Optional[UUID] = None
    actor_id: Optional[UUID] = None
    action: str
    from_status: Optional[str] = None
    to_status: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class TranslationPreviewRequest(BaseModel):
    text: str
    source_language: str = "en"
    target_languages: List[str]
    ai_provider: Optional[str] = "STUB_SERVICE" # OpenAI, IndicTrans2, HuggingFace

class TranslationPreviewItem(BaseModel):
    language: str
    language_name: str
    translated_text: str
    confidence_score: float
    provider: str

class TranslationPreviewResponse(BaseModel):
    source_text: str
    translations: List[TranslationPreviewItem]

class TranslationRecordResponse(BaseModel):
    id: UUID
    source_language: str
    target_language: str
    source_text: str
    translated_text: str
    ai_provider: Optional[str] = None
    confidence_score: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class CampaignResponse(CampaignBase):
    id: UUID
    status: CampaignStatus
    review_status: str
    ai_generated_text: Optional[str] = None
    original_text: Optional[str] = None
    rejection_reason: Optional[str] = None
    reviewed_by_id: Optional[UUID] = None
    reviewed_at: Optional[datetime] = None
    total_audience_count: int
    messages_sent: int
    messages_delivered: int
    template_id: Optional[UUID] = None
    created_by_id: UUID
    assigned_to_id: Optional[UUID] = None
    created_at: datetime
    scheduled_at: Optional[datetime] = None
    timezone: Optional[str] = "UTC"
    frequency: Optional[str] = "One Time"
    scheduled_language: Optional[str] = None
    scheduled_region: Optional[str] = None
    translations: List[TranslationRecordResponse] = []

    model_config = ConfigDict(from_attributes=True)
