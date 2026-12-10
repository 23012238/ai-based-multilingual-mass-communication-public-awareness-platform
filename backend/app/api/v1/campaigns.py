from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.database.session import get_db
from backend.app.models.user import User
from backend.app.models.campaign import CampaignStatus
from backend.app.schemas.campaign import (
    CampaignCreate,
    CampaignResponse,
    CampaignUpdate,
    CampaignCloneRequest,
    CampaignStateTransitionRequest,
    CampaignScheduleRequest,
    ContentReviewRequest,
    AuditLogResponse,
    CampaignAssignRequest
)
from backend.app.schemas.engagement import (
    CampaignEngagementResponse,
    ResponseHistoryItem,
    ParticipationHistoryItem
)
from backend.app.services.campaign_service import CampaignService
from backend.app.auth.deps import get_current_user
from backend.app.auth.rbac import require_permissions, Permission

from backend.app.schemas.user import UserResponse
from backend.app.models.user import UserRole
import random
from sqlalchemy.future import select

router = APIRouter()

@router.get("/assignable-officers", response_model=List[UserResponse])
async def get_assignable_officers(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.UPDATE_CAMPAIGN))
):
    """Get list of users with CAMPAIGN_PERSON role who can be assigned campaigns."""
    # Removed is_active filter so offline officers can also be listed
    stmt = select(User).where(User.role == UserRole.CAMPAIGN_PERSON)
    result = await db.execute(stmt)
    return result.scalars().all()

@router.post("/{campaign_id}/assign", response_model=CampaignResponse)
async def assign_campaign(
    campaign_id: UUID,
    body: CampaignAssignRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.UPDATE_CAMPAIGN))
):
    """Assign a campaign to a specific campaign member or auto-assign."""
    campaign = await CampaignService.get_campaign_by_id(db, campaign_id)
    
    if body.assigned_to_id:
        user_stmt = select(User).where(User.id == body.assigned_to_id, User.role == UserRole.CAMPAIGN_PERSON)
        user_res = await db.execute(user_stmt)
        officer = user_res.scalars().first()
        if not officer:
            raise HTTPException(status_code=400, detail="Provided user is not a valid campaign member.")
        assigned_user = officer
    else:
        # Auto-assign (random selection of campaign persons, including offline)
        stmt = select(User).where(User.role == UserRole.CAMPAIGN_PERSON)
        result = await db.execute(stmt)
        officers = result.scalars().all()
        if not officers:
            raise HTTPException(status_code=400, detail="No campaign members found for auto-assignment. Please create a user with the CAMPAIGN_PERSON role.")
        assigned_user = random.choice(officers)
        
    campaign.assigned_to_id = assigned_user.id
    db.add(campaign)
    await db.commit()
    await db.refresh(campaign)
    
    # Log the action
    from backend.app.models.campaign import AuditLog
    audit = AuditLog(
        campaign_id=campaign.id,
        actor_id=current_user.id,
        action="ASSIGNED",
        from_status=campaign.status,
        to_status=campaign.status,
        notes=f"Assigned campaign to {assigned_user.full_name} ({assigned_user.email})."
    )
    db.add(audit)
    await db.commit()
    
    # Send Email Notification to the assigned officer
    try:
        from backend.app.services.email_service import EmailService
        EmailService.send_campaign_assignment_email(
            recipient_email=assigned_user.email,
            recipient_name=assigned_user.full_name,
            campaign_title=campaign.title
        )
    except Exception as e:
        import logging
        logging.error(f"Failed to send assignment email: {e}")
    
    return campaign

@router.post("", response_model=CampaignResponse, status_code=status.HTTP_201_CREATED)
async def create_campaign(
    campaign_in: CampaignCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.CREATE_CAMPAIGN))
):
    try:
        return await CampaignService.create_campaign(db, campaign_in, current_user)
    except Exception as e:
        import traceback
        tb = traceback.format_exc()
        raise HTTPException(status_code=500, detail=tb)

@router.get("", response_model=List[CampaignResponse])
async def list_campaigns(
    skip: int = 0,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.VIEW_CAMPAIGN))
):
    """List all active, scheduled, and draft campaigns."""
    return await CampaignService.get_campaigns(db, user=current_user, skip=skip, limit=limit)

@router.get("/{campaign_id}", response_model=CampaignResponse)
async def get_campaign(
    campaign_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.VIEW_CAMPAIGN))
):
    """Get detailed campaign view with message delivery breakdown and translation records."""
    return await CampaignService.get_campaign_by_id(db, campaign_id, user=current_user)

@router.put("/{campaign_id}", response_model=CampaignResponse)
async def update_campaign(
    campaign_id: UUID,
    campaign_in: CampaignUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.UPDATE_CAMPAIGN))
):
    """Update campaign metadata, channels, or priority."""
    return await CampaignService.update_campaign(db, campaign_id, campaign_in)

@router.delete("/{campaign_id}", status_code=status.HTTP_200_OK)
async def delete_campaign(
    campaign_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.DELETE_CAMPAIGN))
):
    """Delete a campaign and associated message logs."""
    return await CampaignService.delete_campaign(db, campaign_id)

@router.post("/{campaign_id}/send", response_model=CampaignResponse)
async def send_campaign(
    campaign_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.SEND_CAMPAIGN))
):
    """Trigger real-time multi-channel broadcast dissemination."""
    return await CampaignService.transition_campaign_status(
        db, campaign_id, CampaignStatus.RUNNING, current_user.id, "Campaign broadcast dispatched."
    )

@router.post("/{campaign_id}/clone", response_model=CampaignResponse, status_code=status.HTTP_201_CREATED)
async def clone_campaign(
    campaign_id: UUID,
    body: CampaignCloneRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.CREATE_CAMPAIGN))
):
    """Clone an existing campaign into DRAFT status."""
    return await CampaignService.clone_campaign(db, campaign_id, current_user.id, body)

@router.post("/{campaign_id}/submit-review", response_model=CampaignResponse)
async def submit_campaign_for_review(
    campaign_id: UUID,
    body: CampaignStateTransitionRequest = CampaignStateTransitionRequest(),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.UPDATE_CAMPAIGN))
):
    """Submit a draft campaign for administrative review."""
    campaign = await CampaignService.transition_campaign_status(
        db, campaign_id, CampaignStatus.SUBMITTED_FOR_REVIEW, current_user.id, body.notes or "Submitted for administrative review."
    )
    
    from backend.app.models.user import User, UserRole
    from backend.app.models.notification import Notification
    from sqlalchemy import select
    
    manager_stmt = select(User).where(User.role == UserRole.MANAGER)
    manager_res = await db.execute(manager_stmt)
    managers = manager_res.scalars().all()
    
    for mgr in managers:
        notif = Notification(
            user_id=mgr.id,
            title="Campaign Submitted for Review",
            message=f"{current_user.full_name} submitted campaign '{campaign.name}' for review.",
            type="CAMPAIGN_REVIEW",
            related_entity_id=campaign.id
        )
        db.add(notif)
    await db.commit()
    
    return campaign

@router.post("/{campaign_id}/approve", response_model=CampaignResponse)
async def approve_campaign(
    campaign_id: UUID,
    body: CampaignStateTransitionRequest = CampaignStateTransitionRequest(),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.APPROVE_CAMPAIGN))
):
    """Approve a campaign submitted for review."""
    campaign = await CampaignService.transition_campaign_status(
        db, campaign_id, CampaignStatus.APPROVED, current_user.id, body.notes or "Campaign approved for execution."
    )
    
    from backend.app.models.notification import Notification
    notif = Notification(
        user_id=campaign.created_by_id,
        title="Campaign Approved",
        message=f"Your campaign '{campaign.name}' was approved by {current_user.full_name}. Comments: {body.notes}",
        type="CAMPAIGN_APPROVED",
        related_entity_id=campaign.id
    )
    db.add(notif)
    await db.commit()
    
    return campaign

@router.post("/{campaign_id}/reject", response_model=CampaignResponse)
async def reject_campaign(
    campaign_id: UUID,
    body: CampaignStateTransitionRequest = CampaignStateTransitionRequest(),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.APPROVE_CAMPAIGN))
):
    """Reject a campaign submitted for review."""
    campaign = await CampaignService.transition_campaign_status(
        db, campaign_id, CampaignStatus.REJECTED, current_user.id, body.notes or "Campaign rejected during review."
    )
    
    from backend.app.models.notification import Notification
    notif = Notification(
        user_id=campaign.created_by_id,
        title="Campaign Rejected",
        message=f"Your campaign '{campaign.name}' was rejected by {current_user.full_name}. Reason: {body.notes}",
        type="CAMPAIGN_REJECTED",
        related_entity_id=campaign.id
    )
    db.add(notif)
    await db.commit()
    
    return campaign

@router.post("/{campaign_id}/content-review/approve", response_model=CampaignResponse)
async def approve_campaign_content(
    campaign_id: UUID,
    body: ContentReviewRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.APPROVE_CAMPAIGN))
):
    """Approve the AI drafted content."""
    return await CampaignService.approve_content(db, campaign_id, current_user.id, body.edited_text)

@router.post("/{campaign_id}/content-review/reject", response_model=CampaignResponse)
async def reject_campaign_content(
    campaign_id: UUID,
    body: ContentReviewRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.APPROVE_CAMPAIGN))
):
    """Reject the AI drafted content."""
    return await CampaignService.reject_content(db, campaign_id, current_user.id, body.rejection_reason)

@router.post("/{campaign_id}/pause", response_model=CampaignResponse)
async def pause_campaign(
    campaign_id: UUID,
    body: CampaignStateTransitionRequest = CampaignStateTransitionRequest(),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.UPDATE_CAMPAIGN))
):
    """Pause an active or running broadcast campaign."""
    return await CampaignService.transition_campaign_status(
        db, campaign_id, CampaignStatus.PAUSED, current_user.id, body.notes or "Campaign paused by operator."
    )

@router.post("/{campaign_id}/resume", response_model=CampaignResponse)
async def resume_campaign(
    campaign_id: UUID,
    body: CampaignStateTransitionRequest = CampaignStateTransitionRequest(),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.SEND_CAMPAIGN))
):
    """Resume a paused campaign broadcast."""
    return await CampaignService.transition_campaign_status(
        db, campaign_id, CampaignStatus.RUNNING, current_user.id, body.notes or "Campaign resumed by operator."
    )

@router.post("/{campaign_id}/cancel", response_model=CampaignResponse)
async def cancel_campaign(
    campaign_id: UUID,
    body: CampaignStateTransitionRequest = CampaignStateTransitionRequest(),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.DELETE_CAMPAIGN))
):
    """Cancel a campaign and halt execution."""
    return await CampaignService.transition_campaign_status(
        db, campaign_id, CampaignStatus.CANCELLED, current_user.id, body.notes or "Campaign cancelled."
    )

@router.post("/{campaign_id}/ready-to-send", response_model=CampaignResponse)
async def mark_ready_to_send(
    campaign_id: UUID,
    body: CampaignStateTransitionRequest = CampaignStateTransitionRequest(),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.UPDATE_CAMPAIGN))
):
    """Mark a campaign as READY_TO_SEND, ensuring compliance checks passed."""
    campaign = await CampaignService.get_campaign_by_id(db, campaign_id)
    
    if campaign.compliance_status != "PASS":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Campaign must pass the AI compliance check before it can be marked ready to send."
        )
        
    return await CampaignService.transition_campaign_status(
        db, campaign_id, CampaignStatus.READY_TO_SEND, current_user.id, body.notes or "Campaign marked ready to send."
    )

@router.get("/{campaign_id}/audit-logs", response_model=List[AuditLogResponse])
async def list_campaign_audit_logs(
    campaign_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.VIEW_CAMPAIGN))
):
    """Get complete lifecycle state transition audit logs for a campaign."""
    return await CampaignService.get_audit_logs(db, campaign_id)

@router.post("/{campaign_id}/schedule", response_model=CampaignResponse)
async def schedule_campaign(
    campaign_id: UUID,
    body: CampaignScheduleRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.SEND_CAMPAIGN))
):
    """Schedule a READY_TO_SEND campaign for future automated delivery."""
    from datetime import datetime, timezone
    import pytz
    
    target_time = body.scheduled_at
    try:
        user_tz = pytz.timezone(body.timezone or "UTC")
    except pytz.UnknownTimeZoneError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid timezone provided."
        )
        
    if target_time.tzinfo is None:
        target_time = user_tz.localize(target_time)
            
    # Convert to UTC for unified scheduling logic
    target_time_utc = target_time.astimezone(timezone.utc)
    
    # Allow immediate dispatch if time is in the past or now
    now = datetime.now(timezone.utc)
    is_immediate = False
    if target_time_utc <= now:
        is_immediate = True
        
    if body.target_channels is not None and len(body.target_channels) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="At least one channel must be selected."
        )

    campaign = await CampaignService.get_campaign_by_id(db, campaign_id)
    if campaign.status not in (CampaignStatus.READY_TO_SEND, CampaignStatus.APPROVED):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Only READY_TO_SEND or APPROVED campaigns can be scheduled. Current status: {campaign.status}"
        )
        
    # Check audience existence
    if campaign.total_audience_count == 0 and not body.target_audiences:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Target audience must be specified."
        )
        
    # Verify recurrence frequency
    valid_freq = ["One Time", "Daily", "Weekly", "Monthly"]
    if body.frequency not in valid_freq:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid recurring frequency."
        )
        
    campaign.scheduled_at = target_time_utc.replace(tzinfo=None)
    campaign.timezone = body.timezone
    campaign.frequency = body.frequency
    
    if body.target_channels:
        campaign.target_channels = body.target_channels
        
    if body.target_audiences:
        campaign.target_audiences = body.target_audiences
        
    if body.priority:
        campaign.priority = body.priority
        
    if body.scheduled_language is not None:
        campaign.scheduled_language = body.scheduled_language
        
    if body.scheduled_region is not None:
        campaign.scheduled_region = body.scheduled_region
        
    target_status = CampaignStatus.RUNNING if is_immediate else CampaignStatus.SCHEDULED
    
    updated_campaign = await CampaignService.transition_campaign_status(
        db=db, 
        campaign_id=campaign_id, 
        target_status=target_status, 
        user_id=current_user.id, 
        notes=f"Campaign scheduled for {body.scheduled_at} ({body.timezone}). Frequency: {body.frequency}"
    )
    
    if is_immediate:
        import asyncio
        from backend.app.worker_tasks import _process_campaign_delivery_async
        asyncio.create_task(_process_campaign_delivery_async(None, str(campaign_id)))
        
    return updated_campaign

@router.post("/{campaign_id}/cancel-schedule", response_model=CampaignResponse)
async def cancel_campaign_schedule(
    campaign_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.SEND_CAMPAIGN))
):
    """Cancel an active schedule and revert the campaign to READY_TO_SEND."""
    campaign = await CampaignService.get_campaign_by_id(db, campaign_id)
    if campaign.status != CampaignStatus.SCHEDULED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Only SCHEDULED campaigns can be un-scheduled. Current status: {campaign.status}"
        )
        
    campaign.scheduled_at = None
    return await CampaignService.transition_campaign_status(
        db=db, 
        campaign_id=campaign_id, 
        target_status=CampaignStatus.READY_TO_SEND, 
        user_id=current_user.id, 
        notes="Campaign schedule cancelled."
    )

@router.get("/{campaign_id}/engagement", response_model=CampaignEngagementResponse)
async def get_campaign_engagement(
    campaign_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.VIEW_CAMPAIGN))
):
    """Get detailed engagement metrics for a specific campaign."""
    from backend.app.models.communication import CommunicationDelivery
    from backend.app.models.communication_engagement import CommunicationEngagement
    from sqlalchemy import select, func
    
    delivery_stmt = select(func.count(CommunicationDelivery.id)).where(
        CommunicationDelivery.campaign_id == campaign_id,
        CommunicationDelivery.status.in_(["SENT", "DELIVERED"])
    )
    delivery_res = await db.execute(delivery_stmt)
    total_delivered = delivery_res.scalar_one_or_none() or 0

    engagement_stmt = select(CommunicationEngagement.event_type, func.count(CommunicationEngagement.id)).where(
        CommunicationEngagement.campaign_id == campaign_id
    ).group_by(CommunicationEngagement.event_type)
    engagement_res = await db.execute(engagement_stmt)
    engagements = dict(engagement_res.all())
    
    total_opened = engagements.get("OPEN", 0)
    total_clicks = engagements.get("CLICK", 0)
    total_responses = engagements.get("RESPONSE", 0)
    total_participation = engagements.get("PARTICIPATION", 0)
    
    unique_stmt = select(CommunicationEngagement.event_type, func.count(func.distinct(CommunicationEngagement.delivery_id))).where(
        CommunicationEngagement.campaign_id == campaign_id
    ).group_by(CommunicationEngagement.event_type)
    unique_res = await db.execute(unique_stmt)
    unique_metrics = dict(unique_res.all())
    
    unique_opened = unique_metrics.get("OPEN", 0)
    unique_clickers = unique_metrics.get("CLICK", 0)
    unique_respondents = unique_metrics.get("RESPONSE", 0)
    unique_participants = unique_metrics.get("PARTICIPATION", 0)
    
    open_rate = round((unique_opened / total_delivered * 100), 2) if total_delivered > 0 else 0.0
    ctr = round((unique_clickers / total_delivered * 100), 2) if total_delivered > 0 else 0.0
    response_rate = round((unique_respondents / total_delivered * 100), 2) if total_delivered > 0 else 0.0
    participation_rate = round((unique_participants / total_delivered * 100), 2) if total_delivered > 0 else 0.0

    return {
        "total_delivered": total_delivered,
        "total_opened": total_opened,
        "unique_opened": unique_opened,
        "total_clicks": total_clicks,
        "unique_clickers": unique_clickers,
        "open_rate": open_rate,
        "click_through_rate": ctr,
        "total_responses": total_responses,
        "unique_respondents": unique_respondents,
        "response_rate": response_rate,
        "total_participation": total_participation,
        "unique_participants": unique_participants,
        "participation_rate": participation_rate
    }

@router.get("/{campaign_id}/responses", response_model=List[ResponseHistoryItem])
async def list_campaign_responses(
    campaign_id: UUID,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.VIEW_CAMPAIGN))
):
    """Get response history for a specific campaign."""
    from backend.app.models.communication_engagement import CommunicationEngagement
    from sqlalchemy import select
    
    stmt = select(CommunicationEngagement).where(
        CommunicationEngagement.campaign_id == campaign_id,
        CommunicationEngagement.event_type == "RESPONSE"
    ).order_by(CommunicationEngagement.created_at.desc()).offset(skip).limit(limit)
    
    result = await db.execute(stmt)
    engagements = result.scalars().all()
    
    # Mask recipient slightly if needed, for now we return as is since they have VIEW_CAMPAIGN permission
    return engagements

@router.get("/{campaign_id}/participation", response_model=List[ParticipationHistoryItem])
async def list_campaign_participation(
    campaign_id: UUID,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.VIEW_CAMPAIGN))
):
    """Get participation history for a specific campaign."""
    from backend.app.models.communication_engagement import CommunicationEngagement
    from sqlalchemy import select
    
    stmt = select(CommunicationEngagement).where(
        CommunicationEngagement.campaign_id == campaign_id,
        CommunicationEngagement.event_type == "PARTICIPATION"
    ).order_by(CommunicationEngagement.created_at.desc()).offset(skip).limit(limit)
    
    result = await db.execute(stmt)
    engagements = result.scalars().all()
    
    return engagements
