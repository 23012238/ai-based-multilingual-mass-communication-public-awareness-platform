import json
import logging
from typing import Optional, Dict, Any, List
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from pywebpush import webpush, WebPushException

from backend.app.config.settings import settings
from backend.app.services.channel_service import ChannelService
from backend.app.models.push_subscription import PushSubscription

logger = logging.getLogger(__name__)

class PushChannelService(ChannelService):
    """
    Standard Web Push notification service using VAPID authentication.
    Complies with Web Push Protocol (RFC 8030 / RFC 8292).
    """

    def is_configured(self) -> bool:
        return settings.is_push_configured()

    def send_to_subscription_info(
        self,
        subscription_info: Dict[str, Any],
        title: str,
        body: str,
        url: Optional[str] = None,
        data: Optional[Dict[str, Any]] = None,
        ttl: int = 86400
    ) -> bool:
        """
        Send a real Web Push notification using subscription dictionary and VAPID keys.
        """
        if not self.is_configured():
            logger.error("Web Push VAPID keys not configured in backend settings.")
            raise ValueError("Push notifications are not configured on this server (missing VAPID keys).")

        payload = {
            "title": title,
            "body": body,
            "icon": "/vite.svg",
            "url": url or "/dashboards",
            "data": data or {}
        }
        json_data = json.dumps(payload)

        claims = {
            "sub": f"mailto:{settings.VAPID_CLAIM_EMAIL}"
        }

        try:
            logger.info(f"Dispatching Web Push notification to endpoint: {subscription_info.get('endpoint', '')[:50]}...")
            response = webpush(
                subscription_info=subscription_info,
                data=json_data,
                vapid_private_key=settings.VAPID_PRIVATE_KEY,
                vapid_claims=claims,
                ttl=ttl
            )

            # pywebpush raises WebPushException on HTTP > 202
            logger.info(f"Web Push successfully accepted by push service.")
            return True

        except WebPushException as e:
            status_code = e.response.status_code if e.response is not None else None
            response_text = e.response.text if e.response is not None else str(e)
            logger.error(f"Web Push delivery rejected by provider. HTTP {status_code}: {response_text}")

            if status_code in (404, 410):
                # 404 Not Found or 410 Gone indicates expired / unsubscribed push subscription
                raise ValueError(f"Push subscription has expired or unsubscribed (HTTP {status_code}).")

            raise Exception(f"Push service error (HTTP {status_code}): {response_text}")

        except Exception as e:
            logger.error(f"Unexpected error while sending Web Push: {e}")
            raise Exception(f"Web Push delivery error: {str(e)}")

    def send(self, recipient: str, subject: str, content: str) -> bool:
        """
        Implementation of generic ChannelService interface.
        Recipient may be:
          1. JSON string containing {endpoint, keys: {p256dh, auth}}
          2. Direct endpoint URL (if keys supplied in extra contexts)
          3. Or looked up from database if synchronous session available
        """
        if not settings.is_push_configured():
            logger.error("Push provider credentials not configured in settings.")
            raise ValueError("Push provider not configured.")

        # Check if recipient is a serialized JSON subscription
        if recipient.startswith("{") and "endpoint" in recipient:
            try:
                sub_dict = json.loads(recipient)
                return self.send_to_subscription_info(
                    subscription_info=sub_dict,
                    title=subject,
                    body=content
                )
            except json.JSONDecodeError:
                pass

        # If recipient is a direct URL or token without full keys
        if recipient.startswith("http"):
            sub_dict = {
                "endpoint": recipient,
                "keys": {
                    "p256dh": "",
                    "auth": ""
                }
            }
            return self.send_to_subscription_info(
                subscription_info=sub_dict,
                title=subject,
                body=content
            )

        raise ValueError(f"Invalid push recipient specification: {recipient}. Valid subscription endpoint required.")

    async def send_to_user_async(
        self,
        db: AsyncSession,
        user_id,
        title: str,
        body: str,
        url: Optional[str] = None
    ) -> Dict[str, int]:
        """
        Send Web Push notification to all active subscriptions of a given user.
        Deactivates any expired subscriptions (HTTP 404/410).
        """
        stmt = select(PushSubscription).where(
            PushSubscription.user_id == user_id,
            PushSubscription.is_active == True
        )
        res = await db.execute(stmt)
        subscriptions = res.scalars().all()

        if not subscriptions:
            return {"sent": 0, "failed": 0, "total": 0}

        sent = 0
        failed = 0

        for sub in subscriptions:
            sub_dict = {
                "endpoint": sub.endpoint,
                "keys": {
                    "p256dh": sub.p256dh,
                    "auth": sub.auth
                }
            }
            try:
                self.send_to_subscription_info(
                    subscription_info=sub_dict,
                    title=title,
                    body=body,
                    url=url
                )
                sent += 1
            except ValueError as ve:
                # Expired or unsubscribed
                if "expired" in str(ve).lower() or "410" in str(ve) or "404" in str(ve):
                    sub.is_active = False
                    await db.commit()
                failed += 1
            except Exception as ex:
                failed += 1

        return {"sent": sent, "failed": failed, "total": len(subscriptions)}

push_service = PushChannelService()
