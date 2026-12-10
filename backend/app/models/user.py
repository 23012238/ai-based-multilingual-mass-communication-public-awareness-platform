import enum
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, Enum, ForeignKey
from sqlalchemy.orm import relationship
from backend.app.database.session import Base
from backend.app.database.guid import GUID

class UserRole(str, enum.Enum):
    ADMIN = "ADMIN"
    MANAGER = "MANAGER"
    CAMPAIGN_PERSON = "CAMPAIGN_PERSON"

class User(Base):
    __tablename__ = "users"

    id = Column(GUID, primary_key=True, default=uuid.uuid4, index=True)
    full_name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role_id = Column(GUID, ForeignKey("roles.id", ondelete="SET NULL"), nullable=True, index=True)
    role = Column(Enum(UserRole), default=UserRole.CAMPAIGN_PERSON, nullable=False)
    organization_id = Column(GUID, ForeignKey("organizations.id", ondelete="SET NULL"), nullable=True, index=True)
    department = Column(String(255), nullable=True, default="Public Awareness")
    is_active = Column(Boolean, default=True, nullable=False)
    is_superuser = Column(Boolean, default=False, nullable=False)
    reset_token = Column(String(512), nullable=True)
    reset_token_expires_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    organization = relationship("Organization", back_populates="users")
    role_rel = relationship("Role", back_populates="users")
    campaigns = relationship("Campaign", back_populates="creator", foreign_keys="[Campaign.created_by_id]", cascade="all, delete-orphan")
    created_templates = relationship("Template", back_populates="creator")
    created_audience_segments = relationship("AudienceSegment", back_populates="creator")
