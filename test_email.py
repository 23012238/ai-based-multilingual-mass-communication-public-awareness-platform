import asyncio
from backend.app.services.email_service import EmailService
from backend.app.config.settings import settings

def test_send_email():
    try:
        success = EmailService.send_verification_code_email(
            recipient_email="narasimhareddy110705@gmail.com",
            verification_code="123456",
            recipient_name="Test Admin"
        )
        print(f"Email sent successfully: {success}")
    except Exception as e:
        print(f"Failed to send email. Exception: {type(e).__name__}: {str(e)}")

if __name__ == "__main__":
    test_send_email()
