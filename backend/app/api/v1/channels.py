from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime
import re

from fastapi.concurrency import run_in_threadpool
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from backend.app.database.session import get_db
from backend.app.auth.deps import get_current_user
from backend.app.models.user import User, UserRole
from backend.app.models.campaign import Campaign, CampaignStatus
from backend.app.models.communication import CommunicationDelivery
from backend.app.schemas.channel import EmailSendRequest, SMSSendRequest, WhatsAppSendRequest, PushSendRequest, WebSendRequest, ChannelSendResponse
from backend.app.services.channel_service import EmailChannelService
from backend.app.services.sms_service import SMSChannelService
from backend.app.services.whatsapp_service import whatsapp_service
from backend.app.services.push_service import push_service
from backend.app.services.web_service import web_service
from backend.app.utils.tracking import generate_open_token, generate_click_token
from backend.app.config.settings import settings

router = APIRouter()
email_service = EmailChannelService()
sms_service = SMSChannelService()

@router.post("/email/send", response_model=ChannelSendResponse)
async def send_email(
    request: EmailSendRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Send an email for a campaign.
    Requires ADMIN or EDITOR role.
    """
    if current_user.role not in [UserRole.ADMIN, UserRole.MANAGER]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to send campaigns"
        )
        
    result = await db.execute(select(Campaign).filter(Campaign.id == request.campaign_id))
    campaign = result.scalars().first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
        
    if campaign.status not in [CampaignStatus.READY_TO_SEND, CampaignStatus.APPROVED, CampaignStatus.ACTIVE]:
        raise HTTPException(
            status_code=400,
            detail=f"Campaign is not ready to send. Current status: {campaign.status}"
        )
        
    from uuid import uuid4
    # Create PENDING delivery record
    delivery = CommunicationDelivery(
        id=uuid4(),
        campaign_id=request.campaign_id,
        channel="EMAIL",
        recipient=request.recipient,
        content=request.content,
        status="PENDING"
    )
    db.add(delivery)
    await db.commit()
    await db.refresh(delivery)
    from backend.app.utils.email_builder import build_html_email, build_text_email, generate_subject
    
    # We ignore request.subject if campaign name is better, but since it's manual we'll use generate_subject if missing
    subject = request.subject or generate_subject(campaign.name)
    
    tracked_content = build_html_email(campaign.name, request.content, str(delivery.id))
    plain_text = build_text_email(campaign.name, request.content, str(delivery.id))

    try:
        await run_in_threadpool(
            email_service.send,
            request.recipient,
            subject,
            tracked_content,
            plain_text
        )
        # Success
        delivery.status = "SENT"
        delivery.sent_at = datetime.utcnow()
        await db.commit()
        
        # Optional: increment messages_sent on campaign
        campaign.messages_sent += 1
        await db.commit()
        
        return ChannelSendResponse(
            status="SENT",
            message="Email sent successfully",
            delivery_id=delivery.id
        )
    except Exception as e:
        # Failure
        delivery.status = "FAILED"
        delivery.error_message = str(e)
        await db.commit()
        
        if isinstance(e, ValueError):
            raise HTTPException(status_code=400, detail=str(e))
            
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/sms/send", response_model=ChannelSendResponse)
async def send_sms(
    request: SMSSendRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Send an SMS for a campaign.
    Requires ADMIN, ORG_ADMIN, SUPER_ADMIN or CAMPAIGN_MANAGER role.
    """
    if current_user.role not in [UserRole.ADMIN, UserRole.MANAGER]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to send campaigns"
        )
        
    result = await db.execute(select(Campaign).filter(Campaign.id == request.campaign_id))
    campaign = result.scalars().first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
        
    if campaign.status not in [CampaignStatus.READY_TO_SEND, CampaignStatus.APPROVED, CampaignStatus.ACTIVE]:
        raise HTTPException(
            status_code=400,
            detail=f"Campaign is not ready to send. Current status: {campaign.status}"
        )
        
    from uuid import uuid4
    # Create PENDING delivery record
    delivery = CommunicationDelivery(
        id=uuid4(),
        campaign_id=request.campaign_id,
        channel="SMS",
        recipient=request.recipient,
        content=request.content,
        status="PENDING"
    )
    db.add(delivery)
    await db.commit()
    await db.refresh(delivery)
    
    try:
        await sms_service.send(
            recipient=request.recipient,
            subject="",
            content=request.content
        )
        # Success
        delivery.status = "SENT"
        delivery.sent_at = datetime.utcnow()
        await db.commit()
        
        # Optional: increment messages_sent on campaign
        campaign.messages_sent += 1
        await db.commit()
        
        return ChannelSendResponse(
            status="SENT",
            message="SMS sent successfully",
            delivery_id=delivery.id
        )
    except Exception as e:
        # Failure
        delivery.status = "FAILED"
        delivery.error_message = str(e)
        await db.commit()
        
        # Ensure we return a 400 for bad requests (validation failures)
        if isinstance(e, ValueError):
            raise HTTPException(status_code=400, detail=str(e))
            
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/whatsapp/send", response_model=ChannelSendResponse)
def send_whatsapp(
    request: WhatsAppSendRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Send a WhatsApp message for a campaign.
    Requires ADMIN, ORG_ADMIN, SUPER_ADMIN or CAMPAIGN_MANAGER role.
    """
    if current_user.role not in [UserRole.ADMIN, UserRole.MANAGER]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to send campaigns"
        )
        
    campaign = db.query(Campaign).filter(Campaign.id == request.campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
        
    if campaign.status not in [CampaignStatus.READY_TO_SEND, CampaignStatus.APPROVED, CampaignStatus.ACTIVE]:
        raise HTTPException(
            status_code=400,
            detail=f"Campaign is not ready to send. Current status: {campaign.status}"
        )
        
    from uuid import uuid4
    # Create PENDING delivery record
    delivery = CommunicationDelivery(
        id=uuid4(),
        campaign_id=request.campaign_id,
        channel="WHATSAPP",
        recipient=request.recipient,
        content=request.content,
        status="PENDING"
    )
    db.add(delivery)
    db.commit()
    db.refresh(delivery)
    
    try:
        whatsapp_service.send(
            recipient=request.recipient,
            subject="",
            content=request.content
        )
        # Success
        delivery.status = "SENT"
        delivery.sent_at = datetime.utcnow()
        db.commit()
        
        campaign.messages_sent += 1
        db.commit()
        
        return ChannelSendResponse(
            status="SENT",
            message="WhatsApp message sent successfully",
            delivery_id=delivery.id
        )
    except Exception as e:
        # Failure
        delivery.status = "FAILED"
        delivery.error_message = str(e)
        db.commit()
        
        # Ensure we return a 400 for bad requests (validation failures)
        if isinstance(e, ValueError):
            raise HTTPException(status_code=400, detail=str(e))
            
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/push/send", response_model=ChannelSendResponse)
def send_push(
    request: PushSendRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Send a Push Notification for a campaign.
    """
    if current_user.role not in [UserRole.ADMIN, UserRole.MANAGER]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to send campaigns"
        )
        
    campaign = db.query(Campaign).filter(Campaign.id == request.campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
        
    if campaign.status not in [CampaignStatus.READY_TO_SEND, CampaignStatus.APPROVED, CampaignStatus.ACTIVE]:
        raise HTTPException(
            status_code=400,
            detail=f"Campaign is not ready to send. Current status: {campaign.status}"
        )
        
    from uuid import uuid4
    delivery = CommunicationDelivery(
        id=uuid4(),
        campaign_id=request.campaign_id,
        channel="PUSH",
        recipient=request.recipient,
        content=request.content,
        status="PENDING"
    )
    db.add(delivery)
    db.commit()
    db.refresh(delivery)
    
    try:
        push_service.send(
            recipient=request.recipient,
            subject=request.title,
            content=request.content
        )
        delivery.status = "SENT"
        delivery.sent_at = datetime.utcnow()
        db.commit()
        
        campaign.messages_sent += 1
        db.commit()
        
        return ChannelSendResponse(
            status="SENT",
            message="Push Notification sent successfully",
            delivery_id=delivery.id
        )
    except Exception as e:
        delivery.status = "FAILED"
        delivery.error_message = str(e)
        db.commit()
        
        if isinstance(e, ValueError):
            raise HTTPException(status_code=400, detail=str(e))
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/web/send", response_model=ChannelSendResponse)
def send_web(
    request: WebSendRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Send a Web Broadcast for a campaign.
    """
    if current_user.role not in [UserRole.ADMIN, UserRole.MANAGER]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to send campaigns"
        )
        
    campaign = db.query(Campaign).filter(Campaign.id == request.campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
        
    if campaign.status not in [CampaignStatus.READY_TO_SEND, CampaignStatus.APPROVED, CampaignStatus.ACTIVE]:
        raise HTTPException(
            status_code=400,
            detail=f"Campaign is not ready to send. Current status: {campaign.status}"
        )
        
    from uuid import uuid4
    delivery = CommunicationDelivery(
        id=uuid4(),
        campaign_id=request.campaign_id,
        channel="WEB",
        recipient=request.recipient,
        content=request.content,
        status="PENDING"
    )
    db.add(delivery)
    db.commit()
    db.refresh(delivery)
    
    try:
        web_service.send(
            recipient=request.recipient,
            subject=request.title,
            content=request.content
        )
        delivery.status = "SENT"
        delivery.sent_at = datetime.utcnow()
        db.commit()
        
        campaign.messages_sent += 1
        db.commit()
        
        return ChannelSendResponse(
            status="SENT",
            message="Web Broadcast sent successfully",
            delivery_id=delivery.id
        )
    except Exception as e:
        delivery.status = "FAILED"
        delivery.error_message = str(e)
        db.commit()
        
        if isinstance(e, ValueError):
            raise HTTPException(status_code=400, detail=str(e))
        raise HTTPException(status_code=500, detail=str(e))
