from uuid import UUID
from datetime import datetime, date
from typing import Optional, List, Any, Dict
from pydantic import BaseModel, ConfigDict, EmailStr

class AudienceBase(BaseModel):
    full_name: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone_number: Optional[str] = None
    gender: Optional[str] = None
    age: Optional[int] = None
    date_of_birth: Optional[date] = None
    occupation: Optional[str] = None
    education: Optional[str] = None
    country: Optional[str] = "India"
    state: Optional[str] = None
    district: Optional[str] = None
    city: Optional[str] = None
    pincode: Optional[str] = None
    preferred_language: Optional[str] = "en"
    department: Optional[str] = "Public Awareness"
    team: Optional[str] = None
    preferred_channel: Optional[str] = "SMS"
    engagement_score: Optional[float] = 0.0

class AudienceCreate(AudienceBase):
    organization_id: Optional[UUID] = None

class AudienceUpdate(BaseModel):
    full_name: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone_number: Optional[str] = None
    gender: Optional[str] = None
    age: Optional[int] = None
    date_of_birth: Optional[date] = None
    occupation: Optional[str] = None
    education: Optional[str] = None
    country: Optional[str] = None
    state: Optional[str] = None
    district: Optional[str] = None
    city: Optional[str] = None
    pincode: Optional[str] = None
    preferred_language: Optional[str] = None
    department: Optional[str] = None
    team: Optional[str] = None
    preferred_channel: Optional[str] = None
    engagement_score: Optional[float] = None
    last_contact_date: Optional[datetime] = None

class AudienceResponse(AudienceBase):
    id: UUID
    organization_id: Optional[UUID] = None
    last_contact_date: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class AudienceImportSummary(BaseModel):
    total_processed: int
    imported_count: int
    updated_count: int
    duplicate_count: int
    failed_count: int
    errors: List[str] = []

# Segmentation Engine Schemas
class SegmentCriteriaFilter(BaseModel):
    min_age: Optional[int] = None
    max_age: Optional[int] = None
    genders: Optional[List[str]] = None
    occupations: Optional[List[str]] = None
    educations: Optional[List[str]] = None
    countries: Optional[List[str]] = None
    states: Optional[List[str]] = None
    districts: Optional[List[str]] = None
    cities: Optional[List[str]] = None
    languages: Optional[List[str]] = None
    departments: Optional[List[str]] = None
    channels: Optional[List[str]] = None
    min_engagement_score: Optional[float] = None
    max_engagement_score: Optional[float] = None
    search_query: Optional[str] = None
    logic_operator: Optional[str] = "AND" # "AND" | "OR"

class SegmentPreviewRequest(BaseModel):
    criteria: SegmentCriteriaFilter

class SegmentPreviewResponse(BaseModel):
    matching_count: int
    estimated_reach_percentage: float
    sample_audiences: List[AudienceResponse] = []

class SegmentCreate(BaseModel):
    name: str
    description: Optional[str] = None
    criteria: Dict[str, Any] = {}
    organization_id: Optional[UUID] = None

class SegmentUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    criteria: Optional[Dict[str, Any]] = None

class SegmentResponse(BaseModel):
    id: UUID
    name: str
    description: Optional[str] = None
    criteria: Dict[str, Any] = {}
    estimated_reach: Optional[int] = 0
    organization_id: Optional[UUID] = None
    created_by_id: Optional[UUID] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
