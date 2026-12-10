import asyncio
from backend.app.config.settings import settings
from backend.app.services.email_service import EmailService
import smtplib
from backend.app.utils.logger import logger

def test_smtp():
    print(f"SMTP HOST: {settings.SMTP_HOST}")
    print(f"SMTP PORT: {settings.SMTP_PORT}")
    print(f"SMTP USER: {settings.SMTP_USERNAME}")
    print(f"SMTP PASS LEN: {len(settings.clean_smtp_password())}")
    print(f"EMAIL FROM: {settings.EMAIL_FROM}")
    
    try:
        clean_pwd = settings.clean_smtp_password()
        server = None
        if settings.SMTP_TLS:
            server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=12)
            server.ehlo()
            server.starttls()
            server.ehlo()
        else:
            server = smtplib.SMTP_SSL(settings.SMTP_HOST, settings.SMTP_PORT, timeout=12)
            server.ehlo()
            
        print("Logging in...")
        server.login(settings.SMTP_USERNAME, clean_pwd)
        print("Login successful!")
        server.quit()
    except Exception as e:
        print(f"Error during SMTP test: {e}")

if __name__ == "__main__":
    test_smtp()
