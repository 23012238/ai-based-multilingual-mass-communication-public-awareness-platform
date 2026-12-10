from sqlalchemy import Column, String, DateTime, Boolean, ForeignKey, Text
from datetime import datetime
import uuid
from backend.app.database.session import Base
from backend.app.database.guid import GUID

class Notification(Base):
    __tablename__ = "notifications"

    id = Column(GUID, primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(GUID, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    type = Column(String(100), nullable=False) # e.g. CAMPAIGN_REVIEW, CAMPAIGN_APPROVED, CAMPAIGN_REJECTED
    is_read = Column(Boolean, default=False, nullable=False)
    related_entity_id = Column(GUID, nullable=True) # e.g. campaign_id
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
