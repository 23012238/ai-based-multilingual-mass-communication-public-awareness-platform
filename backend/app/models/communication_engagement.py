import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from backend.app.database.session import Base
from backend.app.database.guid import GUID

class CommunicationEngagement(Base):
    __tablename__ = "communication_engagements"

    id = Column(GUID, primary_key=True, default=uuid.uuid4, index=True)
    campaign_id = Column(GUID, ForeignKey("campaigns.id", ondelete="CASCADE"), nullable=False, index=True)
    delivery_id = Column(GUID, ForeignKey("communication_deliveries.id", ondelete="CASCADE"), nullable=True, index=True)
    event_type = Column(String(50), nullable=False, index=True) # OPEN, CLICK, RESPONSE, PARTICIPATION
    recipient = Column(String(255), nullable=True)
    channel = Column(String(50), nullable=False)
    target_url = Column(Text, nullable=True) # URL for click events
    response_content = Column(Text, nullable=True) # Content for response events
    participation_type = Column(String(100), nullable=True) # Type for participation events
    metadata_info = Column(Text, nullable=True) # Optional JSON
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    campaign = relationship("Campaign")
    delivery = relationship("CommunicationDelivery")
