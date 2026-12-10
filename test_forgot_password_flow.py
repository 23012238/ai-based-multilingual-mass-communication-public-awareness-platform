import asyncio
import os
import sys
from datetime import datetime, timezone, timedelta
from unittest.mock import patch

# Ensure python path includes project root
sys.path.insert(0, os.path.abspath("."))

from backend.app.config.settings import settings
from backend.app.auth.jwt import (
    create_password_reset_token,
    decode_token,
    get_password_hash,
    verify_password
)
from backend.app.services.email_service import EmailService
from backend.app.models.user import User, UserRole

async def run_tests():
    print("==========================================")
    print("Starting Password Reset Flow Verification")
    print("==========================================")

    # Test 1: Secure Token Generation & Validation
    print("\n[Test 1] Testing Password Reset Token Generation & Claims...")
    dummy_user_id = "11111111-2222-3333-4444-555555555555"
    dummy_email = "officer.test@infosys.com"

    token = create_password_reset_token(subject=dummy_user_id, email=dummy_email)
    assert token is not None, "Token generation failed"
    print(f"[OK] Generated Token: {token[:30]}...")

    payload = decode_token(token)
    assert payload.get("sub") == dummy_user_id, "Subject mismatch"
    assert payload.get("email") == dummy_email, "Email claim mismatch"
    assert payload.get("type") == "reset_password", "Token type mismatch"
    print("[OK] Token decoding & claim verification passed!")

    # Test 2: SMTP Missing Configuration Check
    print("\n[Test 2] Testing SMTP Missing Configuration Validation...")
    original_host = settings.SMTP_HOST
    settings.SMTP_HOST = None  # Intentionally unconfigure
    try:
        EmailService.verify_smtp_config()
        print("x Failed: Expected ValueError on missing SMTP config")
        assert False
    except ValueError as ve:
        print(f"[OK] Correctly raised ValueError on missing SMTP config: {ve}")
    finally:
        settings.SMTP_HOST = original_host

    # Test 3: SMTP Email Sending with Mocked SMTP Server
    print("\n[Test 3] Testing EmailService.send_password_reset_email with Mocked SMTP...")
    settings.SMTP_HOST = "smtp.test-server.com"
    settings.SMTP_PORT = 587
    settings.SMTP_USERNAME = "test_user"
    settings.SMTP_PASSWORD = "test_password"
    settings.EMAIL_FROM = "noreply@infosys.com"

    with patch("smtplib.SMTP") as MockSMTP:
        mock_instance = MockSMTP.return_value
        mock_instance.ehlo.return_value = (250, b"ok")
        mock_instance.starttls.return_value = (220, b"ready")

        sent = EmailService.send_password_reset_email(
            recipient_email="test.officer@infosys.com",
            reset_token=token,
            recipient_name="Test Officer"
        )
        assert sent is True, "Email dispatch returned False"
        mock_instance.sendmail.assert_called_once()
        print("[OK] EmailService successfully assembled HTML template & dispatched via SMTP!")

    # Test 4: Password Hashing & Updating
    print("\n[Test 4] Testing Password Hashing & Verification...")
    old_pass = "OldSecret123!"
    new_pass = "NewSuperSecret456!"

    hashed_old = get_password_hash(old_pass)
    assert verify_password(old_pass, hashed_old), "Old password verification failed"
    assert not verify_password(new_pass, hashed_old), "New password should not match old hash"

    hashed_new = get_password_hash(new_pass)
    assert verify_password(new_pass, hashed_new), "New password verification failed"
    print("[OK] Password hashing & verification functioning properly!")

    print("\n==========================================")
    print("ALL TESTS PASSED SUCCESSFULLY!")
    print("==========================================")

if __name__ == "__main__":
    asyncio.run(run_tests())
