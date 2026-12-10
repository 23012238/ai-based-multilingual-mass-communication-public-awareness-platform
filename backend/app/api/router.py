from fastapi import APIRouter
from backend.app.api.v1 import auth, campaigns, analytics, ai, audience, templates, system, channels, deliveries, engagement, feedback, tracking, users, roles, organizations, notifications, push

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(users.router, prefix="/users", tags=["Users"])
api_router.include_router(roles.router, prefix="/roles", tags=["Roles & Permissions"])
api_router.include_router(organizations.router, prefix="/organizations", tags=["Organizations"])
api_router.include_router(campaigns.router, prefix="/campaigns", tags=["Campaigns"])
api_router.include_router(templates.router, prefix="/templates", tags=["Template Library"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["Analytics"])
api_router.include_router(audience.router, prefix="/audience", tags=["Audience Directory"])
api_router.include_router(ai.router, prefix="/ai", tags=["AI Services Stubs"])
api_router.include_router(system.router, prefix="/system", tags=["System Diagnostics"])
api_router.include_router(channels.router, prefix="/channels", tags=["Channels"])
api_router.include_router(push.router, prefix="/push", tags=["Web Push Notifications"])
api_router.include_router(deliveries.router, prefix="/deliveries", tags=["Deliveries"])
api_router.include_router(engagement.router, prefix="/engagement", tags=["Engagement"])
api_router.include_router(feedback.router, prefix="/feedback", tags=["Feedback"])
api_router.include_router(tracking.router, prefix="/tracking", tags=["Tracking"])
api_router.include_router(notifications.router, prefix="/notifications", tags=["Notifications"])
