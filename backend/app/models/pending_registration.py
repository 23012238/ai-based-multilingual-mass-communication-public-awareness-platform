import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, DateTime
from backend.app.database.session import Base
from backend.app.database.guid import GUID

class PendingRegistration(Base):
    __tablename__ = "pending_registrations"

    id = Column(GUID, primary_key=True, default=uuid.uuid4, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    full_name = Column(String(255), nullable=False)
    department = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False)
    password_hash = Column(String(255), nullable=False)
    otp_hash = Column(String(255), nullable=False)
    attempt_count = Column(Integer, default=0, nullable=False)
    request_count = Column(Integer, default=1, nullable=False)
    blocked_until = Column(DateTime, nullable=True)
    expires_at = Column(DateTime, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
