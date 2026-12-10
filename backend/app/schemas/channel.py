from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from uuid import UUID

class EmailSendRequest(BaseModel):
    campaign_id: UUID = Field(..., description="ID of the campaign to send")
    recipient: str = Field(..., description="Recipient email address")
    subject: str = Field(..., description="Email subject")
    content: str = Field(..., description="Email text content")

class SMSSendRequest(BaseModel):
    campaign_id: UUID = Field(..., description="ID of the campaign to send")
    recipient: str = Field(..., description="Recipient phone number")
    content: str = Field(..., description="SMS text content")

class WhatsAppSendRequest(BaseModel):
    campaign_id: UUID = Field(..., description="ID of the campaign to send")
    recipient: str = Field(..., description="Recipient WhatsApp number")
    content: str = Field(..., description="WhatsApp text content")

class PushSendRequest(BaseModel):
    campaign_id: UUID = Field(..., description="ID of the campaign to send")
    recipient: str = Field(..., description="Device Token or Topic")
    title: str = Field(..., description="Notification Title")
    content: str = Field(..., description="Notification Body")

class WebSendRequest(BaseModel):
    campaign_id: UUID = Field(..., description="ID of the campaign to send")
    recipient: str = Field(..., description="User ID or Topic")
    title: str = Field(..., description="Broadcast Title")
    content: str = Field(..., description="Broadcast Body")

class ChannelSendResponse(BaseModel):
    status: str = Field(..., description="Status of the delivery (SENT or FAILED)")
    message: str = Field(..., description="A readable message describing the result")
    delivery_id: UUID = Field(..., description="ID of the CommunicationDelivery record")
