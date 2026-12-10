import logging
import re
import requests
from backend.app.config.settings import settings
from backend.app.services.channel_service import ChannelService

logger = logging.getLogger(__name__)

class WhatsAppChannelService(ChannelService):
    """
    WhatsApp Business Cloud API channel service.
    """
    
    def _validate_phone_number(self, phone: str) -> str:
        """
        Validates and formats the phone number.
        Requires Indian format starting with +91 followed by 10 digits.
        """
        phone = phone.strip()
        phone = re.sub(r'[\s\-]', '', phone)
        
        if re.match(r'^\d{10}$', phone):
            phone = f"+91{phone}"
            
        pattern = r"^\+91\d{10}$"
        if not re.match(pattern, phone):
            raise ValueError(f"Recipient phone number must use +91 format or be a valid 10-digit Indian number.")
        # WhatsApp API usually requires number without the '+' sign
        return phone.replace("+", "")

    def send(self, recipient: str, subject: str, content: str) -> bool:
        """
        Send a WhatsApp message via WhatsApp Business Cloud API.
        Subject is ignored as WhatsApp messages are just text or templates.
        """
        if not settings.is_whatsapp_configured():
            logger.error("WhatsApp provider credentials not configured in settings.")
            raise ValueError("WhatsApp provider credentials are missing")

        # Validate and format number
        formatted_recipient = self._validate_phone_number(recipient)

        # WhatsApp Graph API endpoint
        url = f"https://graph.facebook.com/v17.0/{settings.WHATSAPP_PHONE_NUMBER_ID}/messages"
        
        headers = {
            "Authorization": f"Bearer {settings.WHATSAPP_ACCESS_TOKEN}",
            "Content-Type": "application/json"
        }

        # Payload for sending a text message
        payload = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": formatted_recipient,
            "type": "text",
            "text": {
                "preview_url": False,
                "body": content
            }
        }

        try:
            logger.info(f"Dispatching WhatsApp message to {recipient}")
            response = requests.post(url, json=payload, headers=headers, timeout=15)
            
            if response.status_code in (200, 201):
                logger.info(f"Successfully sent WhatsApp message to {recipient}")
                return True
            else:
                try:
                    error_data = response.json()
                    err_msg = error_data.get("error", {}).get("message", response.text)
                except Exception:
                    err_msg = response.text
                
                # Ensure access token is never leaked in the error message
                if settings.WHATSAPP_ACCESS_TOKEN and settings.WHATSAPP_ACCESS_TOKEN in err_msg:
                    err_msg = err_msg.replace(settings.WHATSAPP_ACCESS_TOKEN, "***MASKED_TOKEN***")
                    
                error_msg = f"Provider Error: {response.status_code} {err_msg}"
                logger.error(f"Failed to send WhatsApp message: {error_msg}")
                raise Exception(error_msg)
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Network error while calling WhatsApp API: {str(e)}")
            raise Exception(f"WhatsApp network error: {str(e)}")

# Singleton instance
whatsapp_service = WhatsAppChannelService()
