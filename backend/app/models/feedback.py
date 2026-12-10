from sqlalchemy import Column, String, Float, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime
from backend.app.database.session import Base

class Feedback(Base):
    __tablename__ = "feedback"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    campaign_id = Column(UUID(as_uuid=True), ForeignKey("campaigns.id", ondelete="CASCADE"), nullable=False, index=True)
    delivery_id = Column(UUID(as_uuid=True), ForeignKey("communication_deliveries.id", ondelete="SET NULL"), nullable=True, index=True)
    feedback_text = Column(String, nullable=False)
    channel = Column(String, nullable=False, index=True)
    language = Column(String, nullable=False)
    recipient = Column(String, nullable=True)
    
    # AI Sentiment Analysis
    sentiment = Column(String, nullable=True, index=True) # Positive, Neutral, Negative
    sentiment_score = Column(Float, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    campaign = relationship("Campaign", backref="feedbacks")
    delivery = relationship("CommunicationDelivery")
