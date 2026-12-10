from typing import List, Optional
from uuid import UUID
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from fastapi import HTTPException, status

from backend.app.models.campaign import Campaign, BroadcastMessage, TranslationRecord, AuditLog, CampaignStatus, ContentReviewStatus
from backend.app.models.analytics import CampaignAnalytics
from backend.app.schemas.campaign import CampaignCreate, CampaignUpdate, CampaignCloneRequest, CampaignStateTransitionRequest
from backend.app.services.ai_stubs import ai_multilingual_manager
from backend.app.models.user import User, UserRole

class CampaignService:
    @staticmethod
    def _apply_role_filter(stmt, user: User, campaign_model=Campaign):
        from sqlalchemy import or_
        if not user or user.role == UserRole.ADMIN:
            return stmt
        if user.role == UserRole.MANAGER:
            if user.organization_id:
                return stmt.where(campaign_model.organization_id == user.organization_id)
            else:
                return stmt.where(campaign_model.organization_id.is_(None))
        if user.role == UserRole.CAMPAIGN_PERSON:
            return stmt.where(or_(campaign_model.created_by_id == user.id, campaign_model.assigned_to_id == user.id))
        return stmt
    @staticmethod
    async def create_campaign(
        db: AsyncSession, campaign_in: CampaignCreate, user: User
    ) -> Campaign:
        init_status = CampaignStatus.DRAFT

        # Create Campaign Entity
        new_campaign = Campaign(
            name=campaign_in.title,
            title=campaign_in.title,
            category=campaign_in.category,
            description=campaign_in.description,
            template_id=campaign_in.template_id,
            source_language=campaign_in.source_language,
            target_languages=campaign_in.target_languages,
            target_channels=campaign_in.target_channels,
            priority=campaign_in.priority,
            status=init_status,
            created_by_id=user.id,
            organization_id=user.organization_id,
            scheduled_at=campaign_in.scheduled_at,
            total_audience_count=0,
            ai_generated_text=campaign_in.ai_generated_text,
            original_text=campaign_in.original_text,
            review_status="PENDING_REVIEW" if campaign_in.ai_generated_text else "AI_DRAFT"
        )
        db.add(new_campaign)
        await db.flush()

        # Create AuditLog for campaign creation
        audit = AuditLog(
            campaign_id=new_campaign.id,
            actor_id=user.id,
            action="CREATE",
            from_status=None,
            to_status=init_status.value,
            notes=f"Campaign created. Content requires review."
        )
        db.add(audit)

        # Initialize Analytics Entity (Real metrics will be aggregated later)
        analytics = CampaignAnalytics(
            campaign_id=new_campaign.id,
            total_reach=0,
            deliverability_rate=0.0,
            engagement_rate=0.0,
            language_breakdown={},
            region_breakdown={}
        )
        db.add(analytics)

        await db.commit()
        
        # Eager load relationships for Pydantic serialization
        stmt = select(Campaign).where(Campaign.id == new_campaign.id).options(
            selectinload(Campaign.translations)
        )
        result = await db.execute(stmt)
        return result.scalars().first()

    @staticmethod
    async def get_campaigns(
        db: AsyncSession, user: User, skip: int = 0, limit: int = 50
    ) -> List[Campaign]:
        stmt = select(Campaign).options(
            selectinload(Campaign.translations)
        )
        stmt = CampaignService._apply_role_filter(stmt, user)
        stmt = stmt.offset(skip).limit(limit).order_by(Campaign.created_at.desc())
        
        result = await db.execute(stmt)
        return result.scalars().all()

    @staticmethod
    async def get_campaign_by_id(db: AsyncSession, campaign_id: UUID, user: User = None) -> Campaign:
        stmt = select(Campaign).where(Campaign.id == campaign_id).options(
            selectinload(Campaign.messages),
            selectinload(Campaign.translations),
            selectinload(Campaign.analytics),
            selectinload(Campaign.audit_logs)
        )
        if user:
            stmt = CampaignService._apply_role_filter(stmt, user)
            
        result = await db.execute(stmt)
        campaign = result.scalars().first()
        if not campaign:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campaign not found or access denied")
        return campaign

    @staticmethod
    async def update_campaign(
        db: AsyncSession, campaign_id: UUID, campaign_in: CampaignUpdate
    ) -> Campaign:
        campaign = await CampaignService.get_campaign_by_id(db, campaign_id)
        update_data = campaign_in.model_dump(exclude_unset=True) if hasattr(campaign_in, "model_dump") else campaign_in.dict(exclude_unset=True)
        
        for field, value in update_data.items():
            if value is not None and hasattr(campaign, field):
                if field == "title":
                    setattr(campaign, "name", value)
                setattr(campaign, field, value)
        
        campaign.updated_at = datetime.utcnow()
        await db.commit()
        
        # Eager load relationships for Pydantic serialization
        stmt = select(Campaign).where(Campaign.id == campaign.id).options(
            selectinload(Campaign.translations)
        )
        result = await db.execute(stmt)
        return result.scalars().first()

    @staticmethod
    async def delete_campaign(db: AsyncSession, campaign_id: UUID) -> dict:
        campaign = await CampaignService.get_campaign_by_id(db, campaign_id)
        await db.delete(campaign)
        await db.commit()
        return {"message": f"Campaign {campaign_id} successfully deleted"}

    @staticmethod
    async def clone_campaign(db: AsyncSession, campaign_id: UUID, user_id: UUID, clone_in: CampaignCloneRequest) -> Campaign:
        source = await CampaignService.get_campaign_by_id(db, campaign_id)
        new_title = clone_in.new_title or f"Copy of {source.name or source.title}"

        cloned = Campaign(
            name=new_title,
            title=new_title,
            category=source.category,
            description=source.description,
            campaign_type=source.campaign_type,
            template_id=source.template_id,
            source_language=source.source_language,
            target_languages=source.target_languages,
            target_channels=source.target_channels,
            priority=source.priority,
            status=CampaignStatus.DRAFT,
            created_by_id=user_id,
            total_audience_count=source.total_audience_count
        )
        db.add(cloned)
        await db.flush()

        audit = AuditLog(
            campaign_id=cloned.id,
            actor_id=user_id,
            action="CLONE",
            from_status=source.status.value if hasattr(source.status, "value") else str(source.status),
            to_status=CampaignStatus.DRAFT.value,
            notes=f"Cloned from campaign ID {source.id}"
        )
        db.add(audit)

        await db.commit()
        
        stmt = select(Campaign).where(Campaign.id == cloned.id).options(
            selectinload(Campaign.translations)
        )
        result = await db.execute(stmt)
        return result.scalars().first()

    @staticmethod
    async def transition_campaign_status(
        db: AsyncSession, campaign_id: UUID, target_status: CampaignStatus, user_id: UUID, notes: Optional[str] = None
    ) -> Campaign:
        campaign = await CampaignService.get_campaign_by_id(db, campaign_id)
        from_st = campaign.status.value if hasattr(campaign.status, "value") else str(campaign.status)
        to_st = target_status.value if hasattr(target_status, "value") else str(target_status)

        campaign.status = target_status
        campaign.updated_at = datetime.utcnow()

        if target_status in (CampaignStatus.RUNNING, CampaignStatus.ACTIVE):
            from backend.app.models.audience import Audience
            from backend.app.services.email_service import EmailService
            from backend.app.services.sms_service import SMSChannelService
            import logging
            
            sms_service = SMSChannelService()

            aud_stmt = select(Audience)
            aud_result = await db.execute(aud_stmt)
            audiences = aud_result.scalars().all()

            for msg in campaign.messages:
                matching_audiences = [a for a in audiences if a.preferred_language == msg.language_code]
                actual_sent_count = 0
                
                if msg.channel == "Email":
                    for a in matching_audiences:
                        if a.email:
                            success = EmailService.send_campaign_alert_email(
                                recipient_email=a.email,
                                subject=campaign.title or campaign.name,
                                content=msg.translated_text
                            )
                            if success:
                                actual_sent_count += 1
                                
                elif msg.channel == "SMS":
                    for a in matching_audiences:
                        if a.phone_number:
                            try:
                                success = await sms_service.send(
                                    recipient=a.phone_number,
                                    subject=campaign.title or campaign.name,
                                    content=msg.translated_text
                                )
                                if success:
                                    actual_sent_count += 1
                            except Exception as e:
                                logging.error(f"Failed to send SMS to {a.phone_number}: {e}")

                msg.delivery_status = "DISPATCHED" if actual_sent_count > 0 else "FAILED"
                msg.sent_count = actual_sent_count

        audit = AuditLog(
            campaign_id=campaign.id,
            actor_id=user_id,
            action=f"TRANSITION_{to_st}",
            from_status=from_st,
            to_status=to_st,
            notes=notes or f"Status transitioned from {from_st} to {to_st}."
        )
        db.add(audit)

        await db.commit()
        
        stmt = select(Campaign).where(Campaign.id == campaign.id).options(
            selectinload(Campaign.translations)
        )
        result = await db.execute(stmt)
        return result.scalars().first()

    @staticmethod
    async def approve_content(
        db: AsyncSession, campaign_id: UUID, user_id: UUID, edited_text: str
    ) -> Campaign:
        campaign = await CampaignService.get_campaign_by_id(db, campaign_id)
        if campaign.review_status == ContentReviewStatus.APPROVED:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Content already approved")

        # Invalidate old translations if text changed significantly
        if campaign.original_text != edited_text:
            for trans in campaign.translations:
                db.delete(trans)
            for msg in campaign.messages:
                db.delete(msg)
                
        campaign.original_text = edited_text
        campaign.review_status = ContentReviewStatus.APPROVED
        campaign.reviewed_by_id = user_id
        campaign.reviewed_at = datetime.utcnow()
        campaign.updated_at = datetime.utcnow()

        audit = AuditLog(
            campaign_id=campaign.id,
            actor_id=user_id,
            action="CONTENT_APPROVED",
            notes="AI content draft was approved by Communication Team."
        )
        db.add(audit)

        await db.commit()
        
        stmt = select(Campaign).where(Campaign.id == campaign.id).options(
            selectinload(Campaign.translations)
        )
        result = await db.execute(stmt)
        return result.scalars().first()

    @staticmethod
    async def reject_content(
        db: AsyncSession, campaign_id: UUID, user_id: UUID, reason: str
    ) -> Campaign:
        campaign = await CampaignService.get_campaign_by_id(db, campaign_id)
        if not reason:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Rejection reason is required")

        campaign.review_status = ContentReviewStatus.REJECTED
        campaign.rejection_reason = reason
        campaign.reviewed_by_id = user_id
        campaign.reviewed_at = datetime.utcnow()
        campaign.updated_at = datetime.utcnow()

        audit = AuditLog(
            campaign_id=campaign.id,
            actor_id=user_id,
            action="CONTENT_REJECTED",
            notes=f"AI content draft was rejected. Reason: {reason}"
        )
        db.add(audit)

        await db.commit()
        
        stmt = select(Campaign).where(Campaign.id == campaign.id).options(
            selectinload(Campaign.translations)
        )
        result = await db.execute(stmt)
        return result.scalars().first()

    @staticmethod
    async def get_audit_logs(db: AsyncSession, campaign_id: UUID) -> List[AuditLog]:
        stmt = select(AuditLog).where(AuditLog.campaign_id == campaign_id).order_by(AuditLog.created_at.desc())
        res = await db.execute(stmt)
        return res.scalars().all()
