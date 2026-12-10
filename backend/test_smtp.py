import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.config.settings import settings
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

def test_smtp():
    print("Testing SMTP connection...")
    print(f"SMTP_HOST: {settings.SMTP_HOST}")
    print(f"SMTP_PORT: {settings.SMTP_PORT}")
    print(f"SMTP_USERNAME: {settings.SMTP_USERNAME}")
    print(f"SMTP_TLS: {settings.SMTP_TLS}")
    print(f"Password length: {len(settings.clean_smtp_password())}")
    
    try:
        if settings.SMTP_TLS:
            server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=12)
            server.ehlo()
            server.starttls()
            server.ehlo()
        else:
            server = smtplib.SMTP_SSL(settings.SMTP_HOST, settings.SMTP_PORT, timeout=12)
            server.ehlo()
            
        server.login(settings.SMTP_USERNAME, settings.clean_smtp_password())
        print("Login successful!")
        
        recipient = "narasimhareddy110705@gmail.com"
        message = MIMEMultipart("alternative")
        message["From"] = f"{settings.SMTP_FROM_NAME} <{settings.effective_email_from}>"
        message["To"] = recipient
        message["Subject"] = "Test SMTP"
        message.attach(MIMEText("This is a test email.", "plain"))
        
        server.sendmail(settings.effective_email_from, [recipient], message.as_string())
        print("Email sent successfully!")
        server.quit()
    except Exception as e:
        print(f"SMTP Error: {type(e).__name__}: {str(e)}")

if __name__ == "__main__":
    test_smtp()
