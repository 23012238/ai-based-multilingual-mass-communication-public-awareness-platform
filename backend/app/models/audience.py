import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, Float, Integer, Date, DateTime, ForeignKey, Table, JSON
from sqlalchemy.orm import relationship
from backend.app.database.session import Base
from backend.app.database.guid import GUID

# Junction table for Audience Segments <-> Audiences (Many-to-Many)
segment_audiences = Table(
    "segment_audiences",
    Base.metadata,
    Column("segment_id", GUID, ForeignKey("audience_segments.id", ondelete="CASCADE"), primary_key=True),
    Column("audience_id", GUID, ForeignKey("audiences.id", ondelete="CASCADE"), primary_key=True),
    Column("created_at", DateTime, default=datetime.utcnow, nullable=False)
)

class Audience(Base):
    __tablename__ = "audiences"

    id = Column(GUID, primary_key=True, default=uuid.uuid4, index=True)
    full_name = Column(String(255), nullable=False, index=True)
    first_name = Column(String(100), nullable=True)
    last_name = Column(String(100), nullable=True)
    email = Column(String(255), nullable=True, index=True)
    phone_number = Column(String(50), nullable=True, index=True)
    gender = Column(String(50), nullable=True)
    age = Column(Integer, nullable=True, index=True)
    date_of_birth = Column(Date, nullable=True)
    occupation = Column(String(255), nullable=True)
    education = Column(String(100), nullable=True)
    country = Column(String(100), nullable=True, index=True)
    state = Column(String(100), nullable=True, index=True)
    district = Column(String(100), nullable=True, index=True)
    city = Column(String(100), nullable=True, index=True)
    pincode = Column(String(20), nullable=True, index=True)
    preferred_language = Column(String(50), nullable=True, index=True, default="en")
    organization_id = Column(GUID, ForeignKey("organizations.id", ondelete="SET NULL"), nullable=True, index=True)
    department = Column(String(255), nullable=True)
    team = Column(String(255), nullable=True)
    preferred_channel = Column(String(50), nullable=True, default="SMS")
    engagement_score = Column(Float, default=0.0, nullable=False, index=True)
    last_contact_date = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    organization = relationship("Organization", back_populates="audiences")
    segments = relationship("AudienceSegment", secondary=segment_audiences, back_populates="audiences")


class AudienceSegment(Base):
    __tablename__ = "audience_segments"

    id = Column(GUID, primary_key=True, default=uuid.uuid4, index=True)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    criteria = Column(JSON, nullable=True, default=dict)
    organization_id = Column(GUID, ForeignKey("organizations.id", ondelete="CASCADE"), nullable=True, index=True)
    created_by_id = Column(GUID, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    organization = relationship("Organization", back_populates="audience_segments")
    creator = relationship("User", back_populates="created_audience_segments")
    audiences = relationship("Audience", secondary=segment_audiences, back_populates="segments")
    campaigns = relationship("Campaign", secondary="campaign_segments", back_populates="segments")
