import enum
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, Enum, ForeignKey, Integer, JSON, Table
from sqlalchemy.orm import relationship
from backend.app.database.session import Base
from backend.app.database.guid import GUID

class CampaignStatus(str, enum.Enum):
    DRAFT = "DRAFT"
    SUBMITTED_FOR_REVIEW = "SUBMITTED_FOR_REVIEW"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    NEEDS_REVISION = "NEEDS_REVISION"
    COMPLIANCE_FAILED = "COMPLIANCE_FAILED"
    READY_TO_SEND = "READY_TO_SEND"
    SCHEDULED = "SCHEDULED"
    RUNNING = "RUNNING"
    ACTIVE = "ACTIVE"
    PAUSED = "PAUSED"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"

class ContentReviewStatus(str, enum.Enum):
    AI_DRAFT = "AI_DRAFT"
    PENDING_REVIEW = "PENDING_REVIEW"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"

class PriorityLevel(str, enum.Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    EMERGENCY = "EMERGENCY"

# Junction table for Campaigns <-> Audience Segments (Many-to-Many)
campaign_segments = Table(
    "campaign_segments",
    Base.metadata,
    Column("campaign_id", GUID, ForeignKey("campaigns.id", ondelete="CASCADE"), primary_key=True),
    Column("segment_id", GUID, ForeignKey("audience_segments.id", ondelete="CASCADE"), primary_key=True),
    Column("created_at", DateTime, default=datetime.utcnow, nullable=False)
)

class Campaign(Base):
    __tablename__ = "campaigns"

    id = Column(GUID, primary_key=True, default=uuid.uuid4, index=True)
    name = Column(String(255), nullable=False, index=True)               # Campaign Name
    title = Column(String(255), nullable=True)                          # Title (compatibility alias)
    campaign_type = Column(String(100), nullable=False, default="BROADCAST") # Campaign Type (SMS, EMAIL, WHATSAPP, etc.)
    status = Column(Enum(CampaignStatus), default=CampaignStatus.DRAFT, nullable=False, index=True) # Status
    description = Column(Text, nullable=True)                           # Description
    
    organization_id = Column(GUID, ForeignKey("organizations.id", ondelete="SET NULL"), nullable=True, index=True)
    template_id = Column(GUID, ForeignKey("templates.id", ondelete="SET NULL"), nullable=True, index=True)
    created_by_id = Column(GUID, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True) # Created By
    assigned_to_id = Column(GUID, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True) # Assigned To
    
    category = Column(String(100), nullable=False, default="Health & Safety")
    source_language = Column(String(10), default="en", nullable=False)
    target_languages = Column(JSON, nullable=False, default=list)  # e.g., ["hi", "ta", "te"]
    target_channels = Column(JSON, nullable=False, default=list)   # e.g., ["SMS", "WhatsApp", "IVR"]
    target_audiences = Column(JSON, nullable=True, default=list)   # e.g., ["General Public", "Students"]
    priority = Column(Enum(PriorityLevel), default=PriorityLevel.MEDIUM, nullable=False)
    
    timezone = Column(String(50), nullable=True, default="UTC")
    frequency = Column(String(50), nullable=True, default="One Time")
    
    total_audience_count = Column(Integer, default=0)
    messages_sent = Column(Integer, default=0)
    messages_delivered = Column(Integer, default=0)
    
    # Content Review & Generation Fields
    ai_generated_text = Column(Text, nullable=True)                     # Raw AI Output
    original_text = Column(Text, nullable=True)                         # Master English Text (Edited/Approved)
    review_status = Column(Enum(ContentReviewStatus), default=ContentReviewStatus.AI_DRAFT, nullable=False, index=True)
    reviewed_by_id = Column(GUID, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    reviewed_at = Column(DateTime, nullable=True)
    rejection_reason = Column(Text, nullable=True)

    # Compliance Fields
    compliance_status = Column(String(50), nullable=True) # PASS, FAIL, PENDING
    compliance_score = Column(Integer, nullable=True)
    compliance_issues = Column(JSON, nullable=True)
    compliance_suggestions = Column(JSON, nullable=True)
    compliance_checked_at = Column(DateTime, nullable=True)
    compliance_checked_by = Column(GUID, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)  # Created Date
    scheduled_at = Column(DateTime, nullable=True, index=True)             # Scheduled Date
    scheduled_language = Column(String(50), nullable=True)                 # Scheduled Language
    scheduled_region = Column(String(100), nullable=True)                  # Scheduled Region
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    organization = relationship("Organization", back_populates="campaigns")
    template = relationship("Template", back_populates="campaigns")
    creator = relationship("User", back_populates="campaigns", foreign_keys=[created_by_id])
    assignee = relationship("User", foreign_keys=[assigned_to_id])
    reviewer = relationship("User", foreign_keys=[reviewed_by_id])
    segments = relationship("AudienceSegment", secondary=campaign_segments, back_populates="campaigns")
    messages = relationship("BroadcastMessage", back_populates="campaign", cascade="all, delete-orphan")
    translations = relationship("TranslationRecord", back_populates="campaign", cascade="all, delete-orphan")
    analytics = relationship("CampaignAnalytics", back_populates="campaign", uselist=False, cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="campaign", cascade="all, delete-orphan")

    @property
    def campaign_name(self) -> str:
        return self.name

    @property
    def created_date(self) -> datetime:
        return self.created_at

    @property
    def scheduled_date(self) -> datetime | None:
        return self.scheduled_at


class BroadcastMessage(Base):
    __tablename__ = "broadcast_messages"

    id = Column(GUID, primary_key=True, default=uuid.uuid4, index=True)
    campaign_id = Column(GUID, ForeignKey("campaigns.id"), nullable=False)
    language_code = Column(String(10), nullable=False)
    original_text = Column(Text, nullable=False)
    translated_text = Column(Text, nullable=False)
    channel = Column(String(50), nullable=False)
    
    delivery_status = Column(String(50), default="PENDING")
    sent_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    campaign = relationship("Campaign", back_populates="messages")


class TranslationRecord(Base):
    __tablename__ = "translation_records"

    id = Column(GUID, primary_key=True, default=uuid.uuid4, index=True)
    campaign_id = Column(GUID, ForeignKey("campaigns.id"), nullable=False)
    source_language = Column(String(10), nullable=False)
    target_language = Column(String(10), nullable=False)
    source_text = Column(Text, nullable=False)
    translated_text = Column(Text, nullable=False)
    ai_provider = Column(String(50), default="STUB_SERVICE")
    confidence_score = Column(String(10), default="0.98")
    created_at = Column(DateTime, default=datetime.utcnow)

    campaign = relationship("Campaign", back_populates="translations")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(GUID, primary_key=True, default=uuid.uuid4, index=True)
    campaign_id = Column(GUID, ForeignKey("campaigns.id", ondelete="CASCADE"), nullable=True, index=True)
    actor_id = Column(GUID, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    action = Column(String(100), nullable=False, index=True)
    from_status = Column(String(50), nullable=True)
    to_status = Column(String(50), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    campaign = relationship("Campaign", back_populates="audit_logs")
    actor = relationship("User")
