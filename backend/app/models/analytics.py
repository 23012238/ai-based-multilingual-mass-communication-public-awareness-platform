import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from backend.app.database.session import Base
from backend.app.database.guid import GUID

class CampaignAnalytics(Base):
    __tablename__ = "campaign_analytics"

    id = Column(GUID, primary_key=True, default=uuid.uuid4, index=True)
    campaign_id = Column(GUID, ForeignKey("campaigns.id"), nullable=False, unique=True)
    
    total_reach = Column(Integer, default=0)
    deliverability_rate = Column(Float, default=0.0)  # Percentage e.g. 98.5
    engagement_rate = Column(Float, default=0.0)      # Percentage e.g. 42.1
    feedback_positive_count = Column(Integer, default=0)
    feedback_neutral_count = Column(Integer, default=0)
    feedback_negative_count = Column(Integer, default=0)
    
    language_breakdown = Column(JSON, default=dict)   # {"hi": 5000, "ta": 3000}
    region_breakdown = Column(JSON, default=dict)     # {"North": 4000, "South": 4000}

    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    campaign = relationship("Campaign", back_populates="analytics")


class ChannelPerformance(Base):
    __tablename__ = "channel_performance"

    id = Column(GUID, primary_key=True, default=uuid.uuid4, index=True)
    channel_name = Column(String(100), nullable=False) # SMS, WhatsApp, Web, IVR
    messages_dispatched = Column(Integer, default=0)
    successful_deliveries = Column(Integer, default=0)
    failed_deliveries = Column(Integer, default=0)
    avg_latency_seconds = Column(Float, default=0.5)
    recorded_at = Column(DateTime, default=datetime.utcnow)
