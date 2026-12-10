import re
import httpx
import logging
from backend.app.config.settings import settings
from backend.app.services.channel_service import ChannelService

logger = logging.getLogger(__name__)

class SMSChannelService(ChannelService):
    """
    SMS channel implementation. 
    Connects to a generic REST-based SMS provider (simulated Twilio-like API).
    """

    def validate_and_normalize_phone(self, phone: str) -> str:
        """
        Normalize and validate Indian phone number format.
        Accepts 10 digits or +91 followed by 10 digits.
        """
        phone = phone.strip()
        # Remove any spaces or dashes
        phone = re.sub(r'[\s\-]', '', phone)
        
        # If it's just 10 digits, prepend +91
        if re.match(r'^\d{10}$', phone):
            phone = f"+91{phone}"
            
        pattern = r"^\+91\d{10}$"
        if not re.match(pattern, phone):
            raise ValueError(f"Recipient phone number must use +91 format or be a valid 10-digit Indian number.")
            
        return phone

    async def send(self, recipient: str, subject: str, content: str) -> bool:
        """
        Sends an SMS message. Note: SMS ignores subject.
        """
        logger.info(f"Preparing to send SMS to {recipient}")

        recipient = self.validate_and_normalize_phone(recipient)
        
        if not content or not content.strip():
            raise ValueError("Message content cannot be empty.")
            
        if len(content) > 1600:
            raise ValueError(f"Message content exceeds maximum allowed length (1600 characters). Current length: {len(content)}")

        if not settings.is_sms_configured():
            raise ValueError("TextBee SMS provider credentials (TEXTBEE_API_KEY, TEXTBEE_DEVICE_ID) are missing.")

        api_key = settings.TEXTBEE_API_KEY
        device_id = settings.TEXTBEE_DEVICE_ID
        
        provider_url = "https://api.textbee.dev/api/v1/gateway/send-sms"

        headers = {
            "x-api-key": api_key,
            "Content-Type": "application/json"
        }
        
        payload = {
            "recipients": [recipient],
            "message": content,
            "deviceId": device_id
        }

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    provider_url,
                    headers=headers,
                    json=payload,
                    timeout=15.0
                )
            
            if response.status_code not in (200, 201):
                # Don't log the raw response to avoid exposing secrets if the API returns the request back
                logger.error(f"TextBee Provider Error: Status {response.status_code}")
                raise Exception(f"Provider Error: {response.status_code}")
                
            logger.info(f"SMS sent successfully to {recipient} via TextBee")
            return True
            
        except httpx.RequestError as e:
            logger.error(f"Network error while sending SMS via TextBee: {str(e)}")
            raise Exception("Network failure: Failed to connect to SMS provider.")
