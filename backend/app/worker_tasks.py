from celery.utils.log import get_task_logger

logger = get_task_logger(__name__)

import asyncio
from datetime import datetime, timezone
from sqlalchemy import select
from uuid import uuid4

from backend.app.utils.celery_app import celery_app
from backend.app.services.channel_service import EmailChannelService
from backend.app.services.sms_service import SMSChannelService
from backend.app.services.whatsapp_service import whatsapp_service
from backend.app.services.push_service import push_service
from backend.app.services.web_service import web_service

CHANNEL_SERVICES = {
    "EMAIL": EmailChannelService(),
    "SMS": SMSChannelService(),
    "WHATSAPP": whatsapp_service,
    "PUSH": push_service,
    "PUSH NOTIFICATION": push_service,
    "WEB": web_service,
    "WEB BROADCAST": web_service
}


async def _check_scheduled_campaigns_async():
    now = datetime.utcnow()
    from backend.app.database.session import AsyncSessionLocal
    from backend.app.models.campaign import Campaign, CampaignStatus

    async with AsyncSessionLocal() as db:
        stmt = select(Campaign).where(
            Campaign.status == CampaignStatus.SCHEDULED,
            Campaign.scheduled_at <= now
        )
        res = await db.execute(stmt)
        campaigns = res.scalars().all()

        for campaign in campaigns:
            logger.info(f"Campaign {campaign.id} is due for execution.")
            campaign.status = CampaignStatus.RUNNING
            await db.commit()
            asyncio.create_task(_process_campaign_delivery_async(None, str(campaign.id)))

@celery_app.task(name="tasks.check_scheduled_campaigns")
def check_scheduled_campaigns():
    logger.info("Checking for scheduled campaigns...")
    asyncio.run(_check_scheduled_campaigns_async())

async def _process_campaign_delivery_async(self, campaign_id: str):
    from backend.app.database.session import AsyncSessionLocal
    from backend.app.models.campaign import Campaign, CampaignStatus
    from backend.app.models.communication import CommunicationDelivery
    import datetime as dt
    from dateutil.relativedelta import relativedelta
    import pytz

    from sqlalchemy.orm import selectinload
    import json

    async with AsyncSessionLocal() as db:
        res = await db.execute(
            select(Campaign).where(Campaign.id == campaign_id).options(selectinload(Campaign.translations))
        )
        campaign = res.scalars().first()
        if not campaign:
            logger.error(f"Campaign {campaign_id} not found.")
            return

        from backend.app.models.audience import Audience
        from backend.app.models.user import User
        from backend.app.models.push_subscription import PushSubscription

        channels = campaign.target_channels or []
        pending_deliveries = []

        current_run_time = campaign.scheduled_at or datetime.utcnow()
        if current_run_time.tzinfo is not None:
            current_run_time = current_run_time.replace(tzinfo=None)

        # Get real audiences
        stmt = select(Audience)

        if getattr(campaign, "scheduled_language", None):
            stmt = stmt.where(Audience.preferred_language == campaign.scheduled_language)
        elif campaign.target_languages:
            stmt = stmt.where(Audience.preferred_language.in_(campaign.target_languages))

        if getattr(campaign, "scheduled_region", None):
            stmt = stmt.where(Audience.state == campaign.scheduled_region)

        res_aud = await db.execute(stmt)
        audiences = res_aud.scalars().all()

        active_channels = [ch.upper() for ch in channels]

        for aud in audiences:
            # Multilingual support: resolve translated text for audience preferred language
            delivery_content = campaign.original_text or "Automated Delivery Content"
            if aud.preferred_language and campaign.translations:
                for trans in campaign.translations:
                    if trans.target_language.lower() == aud.preferred_language.lower():
                        delivery_content = trans.translated_text
                        break

            for ch_raw in active_channels:
                norm_channel = "PUSH" if ch_raw in ("PUSH", "PUSH NOTIFICATION", "PUSH_NOTIFICATION") else ch_raw
                if norm_channel in ("WEB", "WEB BROADCAST", "WEB_BROADCAST"):
                    norm_channel = "WEB"

                recipient = ""
                push_sub = None

                if norm_channel == "EMAIL":
                    recipient = aud.email
                elif norm_channel in ("SMS", "WHATSAPP"):
                    recipient = aud.phone_number
                elif norm_channel == "PUSH":
                    # Look up active PushSubscription for matching user by email
                    if aud.email:
                        u_res = await db.execute(select(User).where(User.email == aud.email))
                        matched_user = u_res.scalars().first()
                        if matched_user:
                            sub_res = await db.execute(select(PushSubscription).where(
                                PushSubscription.user_id == matched_user.id,
                                PushSubscription.is_active == True
                            ))
                            push_sub = sub_res.scalars().first()

                    if push_sub:
                        recipient = json.dumps({
                            "endpoint": push_sub.endpoint,
                            "keys": {
                                "p256dh": push_sub.p256dh,
                                "auth": push_sub.auth
                            }
                        })
                    else:
                        # Explicitly track recipients without active push subscription as failed
                        missing_recipient = aud.email or aud.full_name or "Unknown Citizen"
                        res_ext = await db.execute(select(CommunicationDelivery).where(
                            CommunicationDelivery.campaign_id == campaign.id,
                            CommunicationDelivery.channel == norm_channel,
                            CommunicationDelivery.recipient == missing_recipient,
                            CommunicationDelivery.created_at >= current_run_time
                        ))
                        existing_failed = res_ext.scalars().first()
                        if not existing_failed:
                            failed_delivery = CommunicationDelivery(
                                id=uuid4(),
                                campaign_id=campaign.id,
                                channel=norm_channel,
                                recipient=missing_recipient,
                                content=delivery_content,
                                status="FAILED",
                                error_message="No active browser push subscription registered for recipient",
                                retry_count=0
                            )
                            db.add(failed_delivery)
                        continue

                if not recipient:
                    continue

                res_ext = await db.execute(select(CommunicationDelivery).where(
                    CommunicationDelivery.campaign_id == campaign.id,
                    CommunicationDelivery.channel == norm_channel,
                    CommunicationDelivery.recipient == recipient,
                    CommunicationDelivery.created_at >= current_run_time
                ))
                existing = res_ext.scalars().first()

                if not existing:
                    delivery = CommunicationDelivery(
                        id=uuid4(),
                        campaign_id=campaign.id,
                        channel=norm_channel,
                        recipient=recipient,
                        content=delivery_content,
                        status="PENDING",
                        retry_count=0
                    )
                    db.add(delivery)
                    pending_deliveries.append(delivery)
                elif existing.status in ("PENDING", "FAILED") and existing.retry_count < 3:
                    pending_deliveries.append(existing)

        await db.commit()


        all_success = True
        for delivery in pending_deliveries:
            service = CHANNEL_SERVICES.get(delivery.channel)
            if not service:
                delivery.status = "FAILED"
                delivery.error_message = "Channel service not found"
                delivery.updated_at = datetime.utcnow()
                all_success = False
                continue

            content = delivery.content
            subject = campaign.name  # default for non-email channels
            plain_text = None

            if delivery.channel == "EMAIL":
                from backend.app.utils.email_builder import build_html_email, build_text_email, generate_subject

                subject = generate_subject(campaign.name)
                html_content = build_html_email(campaign.name, content, str(delivery.id))
                plain_text = build_text_email(campaign.name, content, str(delivery.id))
                content = html_content

            try:
                if delivery.channel == "EMAIL":
                    res = service.send(
                        recipient=delivery.recipient,
                        subject=subject,
                        content=content,
                        plain_text=plain_text
                    )
                else:
                    res = service.send(
                        recipient=delivery.recipient,
                        subject=subject,
                        content=content
                    )
                if asyncio.iscoroutine(res):
                    await res

                delivery.status = "SENT"
                delivery.sent_at = datetime.utcnow()
                delivery.updated_at = datetime.utcnow()
                campaign.messages_sent += 1
            except Exception as e:
                # Sanitize error message to avoid exposing secrets
                error_str = str(e)
                safe_error = error_str if "api_key" not in error_str.lower() and "token" not in error_str.lower() else "Integration error"
                logger.error(f"Delivery failed for {delivery.channel}: {safe_error}")
                delivery.error_message = safe_error

                max_retries_allowed = getattr(self, "max_retries", 3)
                delivery.retry_count += 1
                if delivery.retry_count <= max_retries_allowed:
                    delivery.status = "RETRYING"
                    delivery.updated_at = datetime.utcnow()
                    await db.commit()
                    if hasattr(self, "retry"):
                        raise self.retry(exc=e, countdown=60)
                    else:
                        logger.info(f"Inline async retry scheduled for later (no celery)")
                else:
                    delivery.status = "FAILED"
                    delivery.updated_at = datetime.utcnow()
                    all_success = False

        await db.commit()

        if all(d.status in ("SENT", "FAILED") for d in pending_deliveries):
            if hasattr(campaign, "frequency") and campaign.frequency and campaign.frequency != "One Time":
                # Recalculate next scheduled_at
                try:
                    user_tz = pytz.timezone(campaign.timezone or "UTC")
                except pytz.UnknownTimeZoneError:
                    user_tz = pytz.UTC

                local_time = user_tz.fromutc(campaign.scheduled_at)
                if campaign.frequency == "Daily":
                    local_time += dt.timedelta(days=1)
                elif campaign.frequency == "Weekly":
                    local_time += dt.timedelta(weeks=1)
                elif campaign.frequency == "Monthly":
                    local_time += relativedelta(months=1)

                next_utc = local_time.astimezone(pytz.UTC).replace(tzinfo=None)
                campaign.scheduled_at = next_utc
                campaign.status = CampaignStatus.SCHEDULED
                logger.info(f"Campaign {campaign_id} (recurring) rescheduled to {next_utc}")
            else:
                campaign.status = CampaignStatus.COMPLETED
                logger.info(f"Campaign {campaign_id} delivery completed.")

            await db.commit()

@celery_app.task(name="tasks.process_campaign_delivery", bind=True, max_retries=3)
def process_campaign_delivery(self, campaign_id: str):
    logger.info(f"Processing delivery for campaign: {campaign_id}")
    asyncio.run(_process_campaign_delivery_async(self, campaign_id))
