import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from backend.app.database.session import Base
from backend.app.database.guid import GUID

class Template(Base):
    __tablename__ = "templates"

    id = Column(GUID, primary_key=True, default=uuid.uuid4, index=True)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    category = Column(String(100), nullable=True, index=True, default="General Awareness")
    channel = Column(String(50), nullable=True, index=True, default="SMS")
    source_language = Column(String(10), default="en", nullable=False)
    body_content = Column(Text, nullable=False)
    variables = Column(JSON, nullable=True, default=list)
    organization_id = Column(GUID, ForeignKey("organizations.id", ondelete="SET NULL"), nullable=True, index=True)
    created_by_id = Column(GUID, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    organization = relationship("Organization", back_populates="templates")
    creator = relationship("User", back_populates="created_templates")
    campaigns = relationship("Campaign", back_populates="template")

    @property
    def content(self) -> str:
        return self.body_content

    @content.setter
    def content(self, value: str):
        self.body_content = value
