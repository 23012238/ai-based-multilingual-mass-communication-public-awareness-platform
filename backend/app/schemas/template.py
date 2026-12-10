from uuid import UUID
from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, ConfigDict

class TemplateBase(BaseModel):
    name: str
    category: Optional[str] = "Public Awareness"
    channel: str = "Email"  # Email, SMS, WhatsApp, Voice
    content: str
    variables: Optional[List[str]] = []
    language: Optional[str] = "en"
    is_active: Optional[bool] = True

class TemplateCreate(TemplateBase):
    organization_id: Optional[UUID] = None

class TemplateUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    channel: Optional[str] = None
    content: Optional[str] = None
    variables: Optional[List[str]] = None
    language: Optional[str] = None
    is_active: Optional[bool] = None

class TemplateResponse(TemplateBase):
    id: UUID
    organization_id: Optional[UUID] = None
    created_by_id: Optional[UUID] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class TemplatePreviewRequest(BaseModel):
    sample_data: Dict[str, Any] = {}

class TemplatePreviewResponse(BaseModel):
    template_id: UUID
    channel: str
    original_content: str
    rendered_content: str
    missing_variables: List[str] = []
