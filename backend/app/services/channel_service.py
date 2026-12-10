from abc import ABC, abstractmethod

class ChannelService(ABC):
    """
    Base class for all communication channel services.
    """
    
    @abstractmethod
    def send(self, recipient: str, subject: str, content: str) -> bool:
        """
        Send a message via the channel.
        Should return True if successful, or raise an Exception if failed.
        """
        pass

import smtplib
import socket
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from backend.app.config.settings import settings
import logging

logger = logging.getLogger(__name__)

class EmailChannelService(ChannelService):
    def send(self, recipient: str, subject: str, content: str, plain_text: str = None) -> bool:
        """
        Sends an email using the SMTP settings configured in .env
        """
        try:
            logger.info(f"[EmailChannelService] Starting email delivery to {recipient}")
            import email.utils
            
            message = MIMEMultipart("alternative")
            message["From"] = f"{settings.SMTP_FROM_NAME} <{settings.effective_email_from}>"
            message["To"] = recipient
            message["Subject"] = subject
            
            # Anti-spam headers
            message["Date"] = email.utils.formatdate(localtime=False)
            message["Message-ID"] = email.utils.make_msgid(domain="gmail.com")
            message["Reply-To"] = settings.effective_email_from

            if plain_text:
                message.attach(MIMEText(plain_text, "plain"))
            else:
                import re
                fallback = re.sub(r'<[^>]+>', '', content).strip()
                message.attach(MIMEText(fallback, "plain"))

            message.attach(MIMEText(content, "html"))

            clean_pwd = settings.clean_smtp_password()
            
            logger.info(f"[EmailChannelService] Connecting to SMTP server {settings.SMTP_HOST}:{settings.SMTP_PORT}")
            if settings.SMTP_TLS:
                server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=12)
                server.ehlo()
                server.starttls()
                server.ehlo()
            else:
                server = smtplib.SMTP_SSL(settings.SMTP_HOST, settings.SMTP_PORT, timeout=12)
                server.ehlo()

            logger.info(f"[EmailChannelService] Authenticating with user {settings.SMTP_USERNAME}")
            server.login(settings.SMTP_USERNAME, clean_pwd)
            
            logger.info(f"[EmailChannelService] Sending email to {recipient}")
            server.sendmail(settings.effective_email_from, [recipient], message.as_string())
            
            server.quit()
            logger.info(f"[EmailChannelService] Email successfully delivered to {recipient}")
            return True
        except TimeoutError as e:
            logger.error(f"[EmailChannelService] Connection timed out to {settings.SMTP_HOST}:{settings.SMTP_PORT}: {str(e)}")
            raise ValueError(f"SMTP connection failed: TimeoutError - Connection to SMTP server timed out")
        except smtplib.SMTPAuthenticationError as e:
            logger.error(f"[EmailChannelService] Authentication failed for user {settings.SMTP_USERNAME}: {str(e)}")
            raise ValueError("SMTP connection failed: Authentication failed. Please check your SMTP credentials.")
        except (smtplib.SMTPConnectError, smtplib.SMTPServerDisconnected, socket.error) as e:
            err_msg = str(e)
            logger.error(f"[EmailChannelService] Connection failed to {settings.SMTP_HOST}:{settings.SMTP_PORT}: {err_msg}")
            raise ValueError(f"SMTP connection failed: Network connection error ({type(e).__name__}: {err_msg})")
        except smtplib.SMTPException as e:
            logger.error(f"[EmailChannelService] SMTP error during delivery to {recipient}: {str(e)}")
            raise ValueError(f"SMTP connection failed: SMTP error occurred ({type(e).__name__})")
        except Exception as e:
            logger.error(f"[EmailChannelService] Unexpected error during email delivery to {recipient}: {str(e)}")
            raise ValueError(f"SMTP connection failed: An unexpected error occurred ({type(e).__name__})")
