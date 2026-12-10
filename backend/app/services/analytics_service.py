from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func, case

from backend.app.models.campaign import Campaign, CampaignStatus
from backend.app.models.communication import CommunicationDelivery
from backend.app.schemas.analytics import (
    AnalyticsSummaryResponse, ChannelPerformanceItem, LanguageReachItem
)
from backend.app.models.audience import Audience
from backend.app.models.user import User, UserRole

class AnalyticsService:
    @staticmethod
    def _apply_role_filter(stmt, user: User, campaign_model=Campaign):
        from sqlalchemy import or_
        if not user or user.role == UserRole.ADMIN:
            return stmt
        if user.role == UserRole.MANAGER:
            return stmt.where(campaign_model.organization_id == user.organization_id)
        if user.role == UserRole.CAMPAIGN_PERSON:
            return stmt.where(or_(campaign_model.created_by_id == user.id, campaign_model.assigned_to_id == user.id))
        return stmt

    @staticmethod
    async def get_dashboard_summary(db: AsyncSession, user: User) -> AnalyticsSummaryResponse:
        stmt_count = AnalyticsService._apply_role_filter(select(func.count(Campaign.id)), user)
        res_count = await db.execute(stmt_count)
        total_campaigns = res_count.scalar() or 0

        stmt_active = AnalyticsService._apply_role_filter(select(func.count(Campaign.id)), user).where(Campaign.status == CampaignStatus.ACTIVE)
        res_active = await db.execute(stmt_active)
        active_broadcasts = res_active.scalar() or 0

        # Calculate actual total reach
        stmt_reach = AnalyticsService._apply_role_filter(select(func.sum(Campaign.total_audience_count)), user)
        res_reach = await db.execute(stmt_reach)
        total_reach = res_reach.scalar() or 0

        # Calculate deliverability rate based on actual deliveries
        stmt_deliveries = select(
            func.count(CommunicationDelivery.id),
            func.sum(case((CommunicationDelivery.status == 'SENT', 1), else_=0))
        ).select_from(CommunicationDelivery).join(Campaign, CommunicationDelivery.campaign_id == Campaign.id)
        
        stmt_deliveries = AnalyticsService._apply_role_filter(stmt_deliveries, user)
        res_deliveries = await db.execute(stmt_deliveries)
        total_msgs, sent_msgs = res_deliveries.one()
        total_msgs = total_msgs or 0
        sent_msgs = sent_msgs or 0
        deliverability_rate = (sent_msgs / total_msgs * 100) if total_msgs > 0 else 0.0

        # Unique languages supported (from audience records)
        stmt_langs = select(func.count(func.distinct(Audience.preferred_language)))
        # For simplicity, audience languages are kept platform-wide or can be tied to orgs.
        # But if we want it perfect, we'd join with campaigns, but audiences are independent.
        res_langs = await db.execute(stmt_langs)
        supported_langs = res_langs.scalar() or 0

        return AnalyticsSummaryResponse(
            total_campaigns=total_campaigns,
            active_broadcasts=active_broadcasts,
            total_reach=total_reach,
            avg_deliverability_rate=round(deliverability_rate, 2),
            avg_engagement_rate=0.0,
            supported_languages_count=supported_langs
        )

    @staticmethod
    async def get_channel_metrics(db: AsyncSession, user: User) -> List[ChannelPerformanceItem]:
        if not db:
            return []
        
        stmt = select(
            CommunicationDelivery.channel,
            func.count(CommunicationDelivery.id).label("total"),
            func.sum(case((CommunicationDelivery.status == 'SENT', 1), else_=0)).label("sent"),
            func.sum(case((CommunicationDelivery.status == 'FAILED', 1), else_=0)).label("failed")
        ).select_from(CommunicationDelivery).join(Campaign, CommunicationDelivery.campaign_id == Campaign.id)
        
        stmt = AnalyticsService._apply_role_filter(stmt, user).group_by(CommunicationDelivery.channel)
        
        res = await db.execute(stmt)
        rows = res.all()
        
        items = []
        for row in rows:
            channel, total, sent, failed = row
            total = total or 0
            sent = sent or 0
            failed = failed or 0
            rate = (sent / total * 100) if total > 0 else 0
            
            # Map DB channel code to nice name if necessary
            channel_name_map = {
                "SMS": "SMS Broadcast",
                "WHATSAPP": "WhatsApp Official Business",
                "EMAIL": "Email Alerts",
                "VOICE": "IVR Voice Alert",
                "PUSH": "Push Notification"
            }
            c_name = channel_name_map.get(channel.upper(), channel)
            
            items.append(ChannelPerformanceItem(
                channel_name=c_name,
                messages_dispatched=total,
                successful_deliveries=sent,
                failed_deliveries=failed,
                delivery_rate=round(rate, 2)
            ))
            
        return items

    @staticmethod
    async def get_language_metrics(db: AsyncSession, user: User) -> List[LanguageReachItem]:
        if not db:
            return []
            
        import json
        from collections import defaultdict
        
        stmt = AnalyticsService._apply_role_filter(select(Campaign.target_languages), user)
        res = await db.execute(stmt)
        campaign_languages = res.scalars().all()
        
        lang_counts = defaultdict(int)
        for lang_json in campaign_languages:
            if not lang_json:
                continue
            try:
                # SQLAlchemy might return string or list depending on JSON type config
                langs = json.loads(lang_json) if isinstance(lang_json, str) else lang_json
                if isinstance(langs, list):
                    for lang in langs:
                        lang_counts[lang.lower()] += 1
            except Exception:
                pass
                
        total_audiences = sum(lang_counts.values())
        
        # Simple map for common Indic codes
        lang_map = {
            "hi": "Hindi (हिंदी)",
            "te": "Telugu (తెలుగు)",
            "ta": "Tamil (தமிழ்)",
            "bn": "Bengali (বাংলা)",
            "ml": "Malayalam (മലയാളം)",
            "mr": "Marathi (मराठी)",
            "gu": "Gujarati (ગુજરાતી)",
            "kn": "Kannada (ಕನ್ನಡ)",
            "en": "English",
            "or": "Odia (ଓଡ଼ିଆ)",
            "pa": "Punjabi (ਪੰਜਾਬੀ)",
            "as": "Assamese (অসমীয়া)",
            "ur": "Urdu (اردو)"
        }
        
        items = []
        for lang_code, count in lang_counts.items():
            pct = (count / total_audiences * 100) if total_audiences > 0 else 0
            name = lang_map.get(lang_code, lang_code)
            
            items.append(LanguageReachItem(
                language=name,
                code=lang_code,
                messages_count=count,
                percentage=round(pct, 2)
            ))
            
        # Sort by count desc
        items.sort(key=lambda x: x.messages_count, reverse=True)
        return items
