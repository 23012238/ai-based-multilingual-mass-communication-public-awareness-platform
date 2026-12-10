import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Integer
from sqlalchemy.orm import relationship
from backend.app.database.session import Base
from backend.app.database.guid import GUID

class CommunicationDelivery(Base):
    __tablename__ = "communication_deliveries"

    id = Column(GUID, primary_key=True, default=uuid.uuid4, index=True)
    campaign_id = Column(GUID, ForeignKey("campaigns.id", ondelete="CASCADE"), nullable=False, index=True)
    channel = Column(String(50), nullable=False, index=True) # e.g. EMAIL, SMS, WHATSAPP, PUSH, WEB
    recipient = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    status = Column(String(50), default="PENDING", nullable=False, index=True) # PENDING, SENT, FAILED
    error_message = Column(Text, nullable=True)
    retry_count = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    sent_at = Column(DateTime, nullable=True)

    campaign = relationship("Campaign")
