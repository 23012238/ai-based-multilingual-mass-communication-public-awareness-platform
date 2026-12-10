import smtplib
import socket
from datetime import datetime, timezone
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
from backend.app.config.settings import settings
from backend.app.utils.logger import logger

class EmailService:
    @staticmethod
    def verify_smtp_config() -> None:
        """
        Verify that all required SMTP parameters are present in configuration.
        Raises ValueError if any required parameter is missing or set to placeholder.
        """
        missing_vars = []
        if not settings.SMTP_HOST:
            missing_vars.append("SMTP_HOST")
        if not settings.SMTP_PORT:
            missing_vars.append("SMTP_PORT")
        if not settings.SMTP_USERNAME:
            missing_vars.append("SMTP_USERNAME")
        if not settings.SMTP_PASSWORD:
            missing_vars.append("SMTP_PASSWORD")
        if not (settings.SMTP_FROM_EMAIL or settings.EMAIL_FROM):
            missing_vars.append("SMTP_FROM_EMAIL / EMAIL_FROM")

        if missing_vars:
            err_msg = f"SMTP configuration is incomplete. Missing environment variables: {', '.join(missing_vars)}"
            logger.error(err_msg)
            raise ValueError(err_msg)

        if settings.is_placeholder_password():
            err_msg = (
                "SMTP_PASSWORD is currently set to a template placeholder ('your_16_character_app_password_here'). "
                "Please generate a 16-character Gmail App Password (Google Account -> Security -> 2-Step Verification -> App passwords) "
                "and paste it into your .env file."
            )
            logger.error(err_msg)
            raise ValueError(err_msg)

    @classmethod
    def send_verification_code_email(cls, recipient_email: str, verification_code: str, recipient_name: Optional[str] = None) -> bool:
        """
        Sends 6-digit OTP verification code via Gmail SMTP for password reset.
        """
        start_time = datetime.now(timezone.utc)
        logger.info(f"[EMAIL DELIVERY ATTEMPT] Type=OTP_CODE, Recipient={recipient_email}, Timestamp={start_time.isoformat()}")

        try:
            cls.verify_smtp_config()
        except ValueError as ve:
            logger.error(f"[EMAIL DELIVERY FAILURE] Recipient={recipient_email}, Reason={str(ve)}")
            raise ve

        clean_pwd = settings.clean_smtp_password()
        sender_email = settings.effective_email_from
        sender_name = settings.SMTP_FROM_NAME or "MassComm AI Team"

        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
          <meta charset="utf-8">
          <style>
            body {{
              font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
              background-color: #090d16;
              color: #f1f5f9;
              margin: 0;
              padding: 20px;
            }}
            .container {{
              max-width: 560px;
              margin: 0 auto;
              background: #0f172a;
              border: 1px solid #1e293b;
              border-radius: 16px;
              padding: 32px;
            }}
            .header {{
              font-size: 20px;
              font-weight: 700;
              color: #38bdf8;
              margin-bottom: 16px;
            }}
            .otp-box {{
              font-size: 32px;
              font-weight: 800;
              letter-spacing: 8px;
              color: #38bdf8;
              background: #020617;
              border: 1px solid #1e293b;
              border-radius: 12px;
              padding: 16px;
              text-align: center;
              margin: 24px 0;
            }}
            .footer {{
              margin-top: 32px;
              font-size: 12px;
              color: #64748b;
              border-top: 1px solid #1e293b;
              padding-top: 16px;
            }}
          </style>
        </head>
        <body>
          <div class="container">
            <div class="header">Password Reset Verification Code</div>
            <div style="font-size: 14px; color: #94a3b8; line-height: 1.6;">
              <p>Hello,</p>
              <p>We received a request to reset your MassComm AI account password.</p>
              <p>Your verification code is:</p>
              <div class="otp-box">{verification_code}</div>
              <p>This code is valid for only <strong>2 minutes</strong>.</p>
              <p>If you did not request this password reset, please ignore this email.</p>
              <p>Regards,<br><strong>MassComm AI Team</strong></p>
            </div>
            <div class="footer">
              <p>Infosys Mass Communication Infrastructure • Encrypted Command Protocol</p>
            </div>
          </div>
        </body>
        </html>
        """

        import email.utils
        msg = MIMEMultipart("alternative")
        msg["Subject"] = "Password Reset Verification Code"
        msg["From"] = f"{sender_name} <{sender_email}>"
        msg["To"] = recipient_email
        msg["Date"] = email.utils.formatdate(localtime=False)
        msg["Message-ID"] = email.utils.make_msgid(domain="gmail.com")
        msg["Reply-To"] = sender_email
        msg.attach(MIMEText(html_content, "html"))

        server = None
        try:
            if settings.SMTP_TLS:
                server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=12)
                server.ehlo()
                server.starttls()
                server.ehlo()
            else:
                server = smtplib.SMTP_SSL(settings.SMTP_HOST, settings.SMTP_PORT, timeout=12)
                server.ehlo()

            server.login(settings.SMTP_USERNAME, clean_pwd)
            smtp_response = server.sendmail(sender_email, [recipient_email], msg.as_string())
            server.quit()
            server = None

            logger.info(f"[EMAIL DELIVERY SUCCESS] Recipient={recipient_email}, SMTP_Response={smtp_response}")
            return True

        except Exception as err:
            logger.error(f"[EMAIL DELIVERY FAILURE] Recipient={recipient_email}, Reason={str(err)}")
            raise err
        finally:
            if server:
                try:
                    server.quit()
                except Exception:
                    pass

    @classmethod
    def send_registration_otp_email(
        cls,
        recipient_email: str,
        verification_code: str,
        recipient_name: str,
        department: str,
        role: str
    ) -> bool:
        """
        Sends 6-digit OTP verification code for new user registration.
        Subject: Account Verification Code - MassComm AI
        Includes Full Name, Department, Role, Expiry (2 mins), Support Email.
        """
        start_time = datetime.now(timezone.utc)
        logger.info(f"[EMAIL DELIVERY ATTEMPT] Type=REGISTRATION_OTP, Recipient={recipient_email}, Timestamp={start_time.isoformat()}")

        try:
            cls.verify_smtp_config()
        except ValueError as ve:
            logger.error(f"[REGISTRATION OTP EMAIL FAILURE] Recipient={recipient_email}, Reason={str(ve)}")
            raise ve

        clean_pwd = settings.clean_smtp_password()
        sender_email = settings.effective_email_from
        sender_name = settings.SMTP_FROM_NAME or "MassComm AI Security"

        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
          <meta charset="utf-8">
          <style>
            body {{
              font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
              background-color: #090d16;
              color: #f1f5f9;
              margin: 0;
              padding: 20px;
            }}
            .container {{
              max-width: 580px;
              margin: 0 auto;
              background: #0f172a;
              border: 1px solid #1e293b;
              border-radius: 16px;
              padding: 32px;
            }}
            .logo {{
              font-size: 18px;
              font-weight: 800;
              color: #38bdf8;
              letter-spacing: 1px;
              margin-bottom: 20px;
            }}
            .header {{
              font-size: 20px;
              font-weight: 700;
              color: #f8fafc;
              margin-bottom: 16px;
            }}
            .meta-box {{
              background: #020617;
              border: 1px solid #1e293b;
              border-radius: 12px;
              padding: 16px;
              font-size: 13px;
              color: #94a3b8;
              margin-bottom: 20px;
            }}
            .meta-row {{
              display: flex;
              justify-content: space-between;
              padding: 4px 0;
              border-bottom: 1px solid #0f172a;
            }}
            .meta-row:last-child {{
              border-bottom: none;
            }}
            .otp-box {{
              font-size: 36px;
              font-weight: 900;
              letter-spacing: 10px;
              color: #38bdf8;
              background: #020617;
              border: 1px solid #38bdf8/40;
              border-radius: 14px;
              padding: 18px;
              text-align: center;
              margin: 24px 0;
            }}
            .footer {{
              margin-top: 32px;
              font-size: 11px;
              color: #64748b;
              border-top: 1px solid #1e293b;
              padding-top: 16px;
              line-height: 1.5;
            }}
          </style>
        </head>
        <body>
          <div class="container">
            <div class="logo">⚡ MASSCOMM AI</div>
            <div class="header">Account Registration Verification</div>
            <div style="font-size: 14px; color: #94a3b8; line-height: 1.6;">
              <p>Hello <strong>{recipient_name}</strong>,</p>
              <p>Thank you for initiating account creation on the <strong>AI Multilingual Mass Communication Platform</strong>.</p>
              
              <div class="meta-box">
                <div className="meta-row"><strong>Registered Officer:</strong> {recipient_name}</div>
                <div className="meta-row"><strong>Department:</strong> {department}</div>
                <div className="meta-row"><strong>Assigned Role:</strong> {role}</div>
              </div>

              <p>Your 6-digit email verification code is:</p>
              <div class="otp-box">{verification_code}</div>

              <p>This verification code is strictly valid for <strong>2 minutes</strong>.</p>
              <p>If you need assistance, contact platform support at <a href="mailto:support@masscomm.ai" style="color: #38bdf8;">support@masscomm.ai</a>.</p>
              <p>Regards,<br><strong>MassComm AI Security Team</strong></p>
            </div>
            <div class="footer">
              <p>Infosys Mass Communication Infrastructure • Encrypted Command Protocol</p>
              <p>Security & Privacy Notice: Do not share this verification code with anyone.</p>
            </div>
          </div>
        </body>
        </html>
        """

        import email.utils
        msg = MIMEMultipart("alternative")
        msg["Subject"] = "Account Verification Code - MassComm AI"
        msg["From"] = f"{sender_name} <{sender_email}>"
        msg["To"] = recipient_email
        msg["Date"] = email.utils.formatdate(localtime=False)
        msg["Message-ID"] = email.utils.make_msgid(domain="gmail.com")
        msg["Reply-To"] = sender_email
        msg.attach(MIMEText(html_content, "html"))

        server = None
        try:
            if settings.SMTP_TLS:
                server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=12)
                server.ehlo()
                server.starttls()
                server.ehlo()
            else:
                server = smtplib.SMTP_SSL(settings.SMTP_HOST, settings.SMTP_PORT, timeout=12)
                server.ehlo()

            server.login(settings.SMTP_USERNAME, clean_pwd)
            smtp_response = server.sendmail(sender_email, [recipient_email], msg.as_string())
            server.quit()
            server = None

            logger.info(f"[REGISTRATION OTP SUCCESS] Recipient={recipient_email}, SMTP_Response={smtp_response}")
            return True
        except Exception as err:
            logger.error(f"[REGISTRATION OTP FAILURE] Recipient={recipient_email}, Reason={str(err)}")
            raise err
        finally:
            if server:
                try:
                    server.quit()
                except Exception:
                    pass

    @classmethod
    def send_welcome_email(
        cls,
        recipient_email: str,
        recipient_name: str,
        department: str,
        role: str
    ) -> bool:
        """
        Sends Welcome Email after account creation completes.
        Subject: Welcome to MassComm AI
        Non-blocking: Catches exceptions and logs errors without throwing.
        """
        start_time = datetime.now(timezone.utc)
        creation_time_str = start_time.strftime("%Y-%m-%d %H:%M:%S UTC")
        logger.info(f"[EMAIL DELIVERY ATTEMPT] Type=WELCOME_EMAIL, Recipient={recipient_email}, Timestamp={start_time.isoformat()}")

        try:
            cls.verify_smtp_config()
        except Exception as ve:
            logger.error(f"[WELCOME EMAIL SKIPPED] Recipient={recipient_email}, Reason={str(ve)}")
            return False

        clean_pwd = settings.clean_smtp_password()
        sender_email = settings.effective_email_from
        sender_name = settings.SMTP_FROM_NAME or "MassComm AI Team"
        login_url = f"{settings.FRONTEND_URL.rstrip('/')}/login"

        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
          <meta charset="utf-8">
          <style>
            body {{
              font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
              background-color: #090d16;
              color: #f1f5f9;
              margin: 0;
              padding: 20px;
            }}
            .container {{
              max-width: 580px;
              margin: 0 auto;
              background: #0f172a;
              border: 1px solid #1e293b;
              border-radius: 16px;
              padding: 32px;
            }}
            .logo {{
              font-size: 18px;
              font-weight: 800;
              color: #10b981;
              letter-spacing: 1px;
              margin-bottom: 20px;
            }}
            .header {{
              font-size: 22px;
              font-weight: 700;
              color: #f8fafc;
              margin-bottom: 16px;
            }}
            .detail-card {{
              background: #020617;
              border: 1px solid #1e293b;
              border-radius: 12px;
              padding: 16px;
              font-size: 13px;
              color: #94a3b8;
              margin: 20px 0;
            }}
            .btn {{
              display: inline-block;
              background: linear-gradient(135deg, #059669, #0284c7);
              color: #ffffff;
              text-decoration: none;
              font-weight: 700;
              padding: 12px 28px;
              border-radius: 10px;
              font-size: 14px;
              margin: 16px 0;
            }}
            .footer {{
              margin-top: 32px;
              font-size: 11px;
              color: #64748b;
              border-top: 1px solid #1e293b;
              padding-top: 16px;
              line-height: 1.5;
            }}
          </style>
        </head>
        <body>
          <div class="container">
            <div class="logo">✔ MASSCOMM AI</div>
            <div class="header">Welcome to MassComm AI</div>
            <div style="font-size: 14px; color: #94a3b8; line-height: 1.6;">
              <p>Hello <strong>{recipient_name}</strong>,</p>
              <p>Your account has been successfully created and verified on the <strong>AI Multilingual Mass Communication Platform</strong>.</p>
              
              <div class="detail-card">
                <p><strong>Account Name:</strong> {recipient_name}</p>
                <p><strong>Email Address:</strong> {recipient_email}</p>
                <p><strong>Department:</strong> {department}</p>
                <p><strong>Platform Role:</strong> {role}</p>
                <p><strong>Created At:</strong> {creation_time_str}</p>
              </div>

              <p>You can now sign in using your registered email and password:</p>
              <p style="text-align: center;">
                <a href="{login_url}" class="btn" target="_blank">Sign In to Command Center</a>
              </p>

              <p>Regards,<br><strong>MassComm AI Team</strong></p>
            </div>
            <div class="footer">
              <p>Infosys Mass Communication Infrastructure • Encrypted Command Protocol</p>
            </div>
          </div>
        </body>
        </html>
        """

        import email.utils
        msg = MIMEMultipart("alternative")
        msg["Subject"] = "Welcome to MassComm AI"
        msg["From"] = f"{sender_name} <{sender_email}>"
        msg["To"] = recipient_email
        msg["Date"] = email.utils.formatdate(localtime=False)
        msg["Message-ID"] = email.utils.make_msgid(domain="gmail.com")
        msg["Reply-To"] = sender_email
        msg.attach(MIMEText(html_content, "html"))

        server = None
        try:
            if settings.SMTP_TLS:
                server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=12)
                server.ehlo()
                server.starttls()
                server.ehlo()
            else:
                server = smtplib.SMTP_SSL(settings.SMTP_HOST, settings.SMTP_PORT, timeout=12)
                server.ehlo()

            server.login(settings.SMTP_USERNAME, clean_pwd)
            smtp_resp = server.sendmail(sender_email, [recipient_email], msg.as_string())
            server.quit()
            server = None

            logger.info(f"[WELCOME EMAIL SUCCESS] Recipient={recipient_email}, SMTP_Response={smtp_resp}")
            return True
        except Exception as err:
            logger.error(f"[WELCOME EMAIL FAILED] Recipient={recipient_email}, Reason={str(err)}")
            return False
        finally:
            if server:
                try:
                    server.quit()
                except Exception:
                    pass

    @classmethod
    def send_password_changed_email(cls, recipient_email: str, recipient_name: Optional[str] = None) -> bool:
        """
        Sends confirmation email after password reset completes successfully.
        """
        start_time = datetime.now(timezone.utc)
        current_time_str = start_time.strftime("%Y-%m-%d %H:%M:%S UTC")
        logger.info(f"[EMAIL DELIVERY ATTEMPT] Type=PASSWORD_CHANGED, Recipient={recipient_email}, Timestamp={start_time.isoformat()}")

        try:
            cls.verify_smtp_config()
        except Exception as ve:
            logger.error(f"[PASSWORD CHANGED EMAIL SKIPPED] Recipient={recipient_email}, Reason={str(ve)}")
            return False

        clean_pwd = settings.clean_smtp_password()
        sender_email = settings.effective_email_from
        sender_name = settings.SMTP_FROM_NAME or "MassComm AI Security Team"
        greeting = recipient_name if recipient_name else "User"

        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
          <meta charset="utf-8">
          <style>
            body {{
              font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
              background-color: #090d16;
              color: #f1f5f9;
              margin: 0;
              padding: 20px;
            }}
            .container {{
              max-width: 560px;
              margin: 0 auto;
              background: #0f172a;
              border: 1px solid #1e293b;
              border-radius: 16px;
              padding: 32px;
            }}
            .header {{
              font-size: 20px;
              font-weight: 700;
              color: #10b981;
              margin-bottom: 16px;
            }}
            .time-box {{
              font-size: 14px;
              font-weight: 600;
              color: #38bdf8;
              background: #020617;
              border: 1px solid #1e293b;
              border-radius: 8px;
              padding: 12px;
              margin: 16px 0;
            }}
            .footer {{
              margin-top: 32px;
              font-size: 12px;
              color: #64748b;
              border-top: 1px solid #1e293b;
              padding-top: 16px;
            }}
          </style>
        </head>
        <body>
          <div class="container">
            <div class="header">Your Password Has Been Changed Successfully</div>
            <div style="font-size: 14px; color: #94a3b8; line-height: 1.6;">
              <p>Hello <strong>{greeting}</strong>,</p>
              <p>Your MassComm AI account password was successfully updated.</p>
              <div class="time-box">Time: {current_time_str}</div>
              <p>If you made this change, no further action is required.</p>
              <p>If you did <strong>NOT</strong> change your password, please contact your administrator immediately.</p>
              <p>Regards,<br><strong>MassComm AI Security Team</strong></p>
            </div>
            <div class="footer">
              <p>Infosys Mass Communication Infrastructure • Security Operations Command</p>
            </div>
          </div>
        </body>
        </html>
        """

        import email.utils
        msg = MIMEMultipart("alternative")
        msg["Subject"] = "Your Password Has Been Changed Successfully"
        msg["From"] = f"{sender_name} <{sender_email}>"
        msg["To"] = recipient_email
        msg["Date"] = email.utils.formatdate(localtime=False)
        msg["Message-ID"] = email.utils.make_msgid(domain="gmail.com")
        msg["Reply-To"] = sender_email
        msg.attach(MIMEText(html_content, "html"))

        server = None
        try:
            if settings.SMTP_TLS:
                server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=12)
                server.ehlo()
                server.starttls()
                server.ehlo()
            else:
                server = smtplib.SMTP_SSL(settings.SMTP_HOST, settings.SMTP_PORT, timeout=12)
                server.ehlo()

            server.login(settings.SMTP_USERNAME, clean_pwd)
            smtp_resp = server.sendmail(sender_email, [recipient_email], msg.as_string())
            server.quit()
            server = None

            logger.info(f"[EMAIL DELIVERY SUCCESS] Type=PASSWORD_CHANGED, Recipient={recipient_email}, SMTP_Response={smtp_resp}")
            return True
        except Exception as err:
            logger.error(f"[PASSWORD CHANGED EMAIL FAILED] Recipient={recipient_email}, Reason={str(err)}")
            return False
        finally:
            if server:
                try:
                    server.quit()
                except Exception:
                    pass

    @classmethod
    def send_campaign_assignment_email(cls, recipient_email: str, recipient_name: str, campaign_title: str) -> bool:
        """
        Sends an email notification to a Campaign Member when they are assigned a campaign.
        """
        start_time = datetime.now(timezone.utc)
        logger.info(f"[EMAIL DELIVERY ATTEMPT] Type=CAMPAIGN_ASSIGNMENT, Recipient={recipient_email}, Timestamp={start_time.isoformat()}")

        try:
            cls.verify_smtp_config()
        except ValueError as ve:
            logger.error(f"[EMAIL DELIVERY FAILURE] Recipient={recipient_email}, Reason={str(ve)}")
            return False # Fail gracefully for notifications if SMTP is not configured

        clean_pwd = settings.clean_smtp_password()
        sender_email = settings.effective_email_from
        sender_name = settings.SMTP_FROM_NAME or "MassComm AI System"

        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
          <meta charset="utf-8">
          <style>
            body {{ font-family: sans-serif; background-color: #f8fafc; color: #0f172a; padding: 20px; }}
            .container {{ max-width: 600px; margin: 0 auto; background: #ffffff; border-radius: 8px; padding: 32px; border: 1px solid #e2e8f0; }}
            .header {{ font-size: 20px; font-weight: bold; color: #2563eb; margin-bottom: 16px; }}
          </style>
        </head>
        <body>
          <div class="container">
            <div class="header">New Campaign Assigned</div>
            <p>Hello {{recipient_name}},</p>
            <p>You have been automatically or manually assigned as the Campaign Member for a new campaign:</p>
            <p><strong>Campaign Title:</strong> {{campaign_title}}</p>
            <p>Please log in to the MassComm AI platform to review and deploy this campaign.</p>
            <p>Regards,<br><strong>MassComm AI System</strong></p>
          </div>
        </body>
        </html>
        """

        import email.utils
        from email.mime.multipart import MIMEMultipart
        from email.mime.text import MIMEText
        
        msg = MIMEMultipart("alternative")
        msg["Subject"] = "New Campaign Assigned"
        msg["From"] = f"{sender_name} <{sender_email}>"
        msg["To"] = recipient_email
        msg["Date"] = email.utils.formatdate(localtime=False)
        msg["Message-ID"] = email.utils.make_msgid(domain="gmail.com")
        msg["Reply-To"] = sender_email
        msg.attach(MIMEText(html_content, "html"))

        server = None
        try:
            import smtplib
            if settings.SMTP_TLS:
                server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=12)
                server.ehlo()
                server.starttls()
                server.ehlo()
            else:
                server = smtplib.SMTP_SSL(settings.SMTP_HOST, settings.SMTP_PORT, timeout=12)
                server.ehlo()

            server.login(settings.SMTP_USERNAME, clean_pwd)
            server.sendmail(sender_email, [recipient_email], msg.as_string())
            server.quit()
            server = None
            logger.info(f"[EMAIL DELIVERY SUCCESS] Type=CAMPAIGN_ASSIGNMENT, Recipient={recipient_email}")
            return True
        except Exception as err:
            logger.error(f"[EMAIL DELIVERY FAILURE] Recipient={recipient_email}, Reason={str(err)}")
            return False
        finally:
            if server:
                try:
                    server.quit()
                except Exception:
                    pass

    @classmethod
    def send_campaign_alert_email(cls, recipient_email: str, subject: str, content: str) -> bool:
        """
        Sends an actual campaign broadcast email to a citizen/audience member.
        """
        start_time = datetime.now(timezone.utc)
        logger.info(f"[EMAIL DELIVERY ATTEMPT] Type=CAMPAIGN_ALERT, Recipient={recipient_email}, Timestamp={start_time.isoformat()}")

        try:
            cls.verify_smtp_config()
        except ValueError as ve:
            logger.error(f"[EMAIL DELIVERY FAILURE] Recipient={recipient_email}, Reason={str(ve)}")
            return False 

        clean_pwd = settings.clean_smtp_password()
        sender_email = settings.effective_email_from
        sender_name = settings.SMTP_FROM_NAME or "MassComm AI Alerts"

        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
          <meta charset="utf-8">
          <style>
            body {{ font-family: sans-serif; background-color: #f8fafc; color: #0f172a; padding: 20px; }}
            .container {{ max-width: 600px; margin: 0 auto; background: #ffffff; border-radius: 8px; padding: 32px; border: 1px solid #e2e8f0; }}
            .header {{ font-size: 20px; font-weight: bold; color: #2563eb; margin-bottom: 16px; border-bottom: 1px solid #e2e8f0; padding-bottom: 10px; }}
            .content {{ font-size: 16px; line-height: 1.5; white-space: pre-wrap; }}
          </style>
        </head>
        <body>
          <div class="container">
            <div class="header">{subject}</div>
            <div class="content">{content}</div>
          </div>
        </body>
        </html>
        """

        import email.utils
        from email.mime.multipart import MIMEMultipart
        from email.mime.text import MIMEText
        
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = f"{sender_name} <{sender_email}>"
        msg["To"] = recipient_email
        msg["Date"] = email.utils.formatdate(localtime=False)
        msg["Message-ID"] = email.utils.make_msgid(domain="gmail.com")
        msg["Reply-To"] = sender_email
        msg.attach(MIMEText(html_content, "html"))

        server = None
        try:
            import smtplib
            if settings.SMTP_TLS:
                server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=12)
                server.ehlo()
                server.starttls()
                server.ehlo()
            else:
                server = smtplib.SMTP_SSL(settings.SMTP_HOST, settings.SMTP_PORT, timeout=12)
                server.ehlo()

            server.login(settings.SMTP_USERNAME, clean_pwd)
            server.sendmail(sender_email, [recipient_email], msg.as_string())
            server.quit()
            server = None
            logger.info(f"[EMAIL DELIVERY SUCCESS] Type=CAMPAIGN_ALERT, Recipient={recipient_email}")
            return True
        except Exception as err:
            logger.error(f"[EMAIL DELIVERY FAILURE] Recipient={recipient_email}, Reason={str(err)}")
            return False
        finally:
            if server:
                try:
                    server.quit()
                except Exception:
                    pass
