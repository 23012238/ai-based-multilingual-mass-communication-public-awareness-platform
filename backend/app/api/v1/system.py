import socket
import smtplib
from fastapi import APIRouter, status
from backend.app.config.settings import settings
from backend.app.utils.logger import logger

router = APIRouter()

@router.get("/smtp-test", summary="Automated SMTP Diagnostic Test")
@router.post("/smtp-test", summary="Automated SMTP Diagnostic Test")
async def run_smtp_diagnostic():
    """
    Automated SMTP Diagnostic Endpoint.
    Performs step-by-step audit: DNS resolution, TCP socket connection, TLS handshake, and Gmail login authentication.
    Returns detailed JSON diagnostic report with status and actionable recommendations.
    """
    clean_pwd = settings.clean_smtp_password()
    pwd_len = len(clean_pwd)
    is_placeholder = settings.is_placeholder_password()

    report = {
        "status": "PENDING",
        "config": {
            "smtp_host": settings.SMTP_HOST,
            "smtp_port": settings.SMTP_PORT,
            "smtp_username": settings.mask_email_user(settings.SMTP_USERNAME),
            "email_from": settings.mask_email_user(settings.EMAIL_FROM),
            "smtp_tls": settings.SMTP_TLS,
            "password_length": pwd_len,
            "is_placeholder_password": is_placeholder
        },
        "tests": {},
        "recommendations": []
    }

    if is_placeholder:
        report["status"] = "FAILED"
        report["tests"]["config_check"] = {
            "status": "FAILED",
            "error": "SMTP_PASSWORD is set to template placeholder ('your_16_character_app_password_here')."
        }
        report["recommendations"].append(
            "Replace 'your_16_character_app_password_here' in .env with your actual 16-character Gmail App Password."
        )
        return report

    # 1. DNS Resolution Test
    try:
        ip_info = socket.getaddrinfo(settings.SMTP_HOST, settings.SMTP_PORT, socket.AF_INET)
        resolved_ip = ip_info[0][4][0] if ip_info else "Unknown"
        report["tests"]["dns_resolution"] = {
            "status": "PASSED",
            "resolved_ip": resolved_ip
        }
    except Exception as dns_err:
        report["status"] = "FAILED"
        report["tests"]["dns_resolution"] = {
            "status": "FAILED",
            "error": str(dns_err)
        }
        report["recommendations"].append(
            "DNS resolution failed. Verify system network connection and DNS configuration."
        )
        return report

    # 2. TCP & TLS Handshake Test
    server = None
    try:
        if settings.SMTP_TLS:
            server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=10)
            report["tests"]["tcp_connection"] = {"status": "PASSED", "port": settings.SMTP_PORT}
            server.ehlo()
            server.starttls()
            server.ehlo()
            report["tests"]["tls_handshake"] = {"status": "PASSED", "mode": "STARTTLS"}
        else:
            server = smtplib.SMTP_SSL(settings.SMTP_HOST, settings.SMTP_PORT, timeout=10)
            report["tests"]["tcp_connection"] = {"status": "PASSED", "port": settings.SMTP_PORT}
            server.ehlo()
            report["tests"]["tls_handshake"] = {"status": "PASSED", "mode": "SSL"}
    except Exception as conn_err:
        report["status"] = "FAILED"
        report["tests"]["tcp_connection"] = {"status": "FAILED", "error": str(conn_err)}
        report["recommendations"].append(
            f"TCP socket connection to {settings.SMTP_HOST}:{settings.SMTP_PORT} failed. Local firewall or ISP may be blocking port {settings.SMTP_PORT}."
        )
        return report

    # 3. Authentication Test
    try:
        server.login(settings.SMTP_USERNAME, clean_pwd)
        report["tests"]["authentication"] = {"status": "PASSED", "message": "Gmail SMTP Login Successful!"}
        report["status"] = "SUCCESS"
        report["recommendations"].append("SMTP authentication is fully functional. Password reset emails can be delivered.")
        server.quit()
        return report
    except smtplib.SMTPAuthenticationError as auth_err:
        report["status"] = "FAILED"
        report["tests"]["authentication"] = {
            "status": "FAILED",
            "error": str(auth_err)
        }
        report["recommendations"].extend([
            "Gmail rejected credentials (535 Bad Credentials).",
            "Verify 2-Step Verification is enabled on your Google Account.",
            "Generate a new 16-character App Password at Google Account -> Security -> 2-Step Verification -> App passwords.",
            "Copy the 16-character code into .env as SMTP_PASSWORD=xxxx xxxx xxxx xxxx."
        ])
        return report
    except Exception as exc:
        report["status"] = "FAILED"
        report["tests"]["authentication"] = {"status": "FAILED", "error": str(exc)}
        return report
    finally:
        if server:
            try:
                server.quit()
            except Exception:
                pass
