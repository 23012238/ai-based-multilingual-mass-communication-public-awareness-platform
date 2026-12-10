import os
import sys
from unittest.mock import patch
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.abspath("."))

from backend.app.main import app
from backend.app.config.settings import settings
from backend.app.services.email_service import EmailService

client = TestClient(app)

import time

def test_full_e2e_flow():
    print("==================================================")
    print("Starting Full End-to-End Password Reset Audit Flow")
    print("==================================================")

    test_email = f"officer.e2e.{int(time.time())}@infosys.com"
    old_password = "OriginalPassword123!"
    new_password = "UpdatedPassword456!"


    # 1. Register test user
    print("\n[Step 1] Registering test officer user...")
    reg_res = client.post("/api/v1/auth/register", json={
        "full_name": "Officer E2E Test",
        "email": test_email,
        "password": old_password,
        "department": "Emergency Response",
        "role": "CAMPAIGN_MANAGER"
    })
    if reg_res.status_code == 400 and "already registered" in reg_res.text:
        print("[Info] User already registered, proceeding...")
    else:
        assert reg_res.status_code == 201, f"Registration failed: {reg_res.text}"
        print(f"[OK] User registered successfully: {test_email}")

    # 2. Login with old password
    print("\n[Step 2] Verifying login with original password...")
    login_res = client.post("/api/v1/auth/login", json={
        "email": test_email,
        "password": old_password
    })
    assert login_res.status_code == 200, f"Login failed: {login_res.text}"
    print("[OK] Login successful with original password!")

    # 3. Request Password Reset with Mocked SMTP
    print("\n[Step 3] Requesting Password Reset (with active SMTP config)...")
    settings.SMTP_HOST = "smtp.mailtrap.io"
    settings.SMTP_PORT = 587
    settings.SMTP_USERNAME = "mock_user"
    settings.SMTP_PASSWORD = "mock_password"
    settings.EMAIL_FROM = "no-reply@infosys.com"

    captured_token = None

    with patch("smtplib.SMTP") as MockSMTP:
        mock_instance = MockSMTP.return_value
        mock_instance.ehlo.return_value = (250, b"ok")
        mock_instance.starttls.return_value = (220, b"ready")

        forgot_res = client.post("/api/v1/auth/forgot-password", json={"email": test_email})
        assert forgot_res.status_code == 200, f"Forgot password failed: {forgot_res.text}"
        print(f"[OK] Forgot password response: {forgot_res.json()['message']}")

        mock_instance.sendmail.assert_called_once()
        import re, base64
        sent_body = str(mock_instance.sendmail.call_args[0][2])

        # Extract base64 block if encoded as base64
        b64_match = re.search(r'Content-Transfer-Encoding: base64\s+([A-Za-z0-9+/=\s]+)\s+--', sent_body)
        if b64_match:
            decoded_html = base64.b64decode(b64_match.group(1).replace('\n', '').replace('\r', '')).decode('utf-8')
        else:
            decoded_html = sent_body.replace("=3D", "=").replace("=\n", "").replace("=\r\n", "")

        match = re.search(r'token=([A-Za-z0-9_\-\.]+)', decoded_html)
        assert match is not None, f"Reset token not found in dispatched email body: {decoded_html}"
        captured_token = match.group(1)
        print(f"[OK] Extracted reset token from email body: {captured_token[:25]}...")




    # 4. Reset Password using captured token
    print("\n[Step 4] Submitting new password with reset token...")
    reset_res = client.post("/api/v1/auth/reset-password", json={
        "token": captured_token,
        "new_password": new_password
    })
    assert reset_res.status_code == 200, f"Password reset failed: {reset_res.text}"
    print(f"[OK] Reset password response: {reset_res.json()['message']}")

    # 5. Attempt login with OLD password (should FAIL)
    print("\n[Step 5] Attempting login with OLD password (expecting HTTP 401)...")
    fail_login = client.post("/api/v1/auth/login", json={
        "email": test_email,
        "password": old_password
    })
    assert fail_login.status_code == 401, f"Expected 401, got {fail_login.status_code}"
    print("[OK] Old password rejected correctly with 401 Unauthorized.")

    # 6. Attempt login with NEW password (should SUCCEED)
    print("\n[Step 6] Attempting login with NEW password (expecting HTTP 200)...")
    success_login = client.post("/api/v1/auth/login", json={
        "email": test_email,
        "password": new_password
    })
    assert success_login.status_code == 200, f"Login with new password failed: {success_login.text}"
    token_data = success_login.json()
    assert "access_token" in token_data, "No access token in response"
    print("[OK] Login with new password succeeded! Received JWT Access Token.")

    # 7. Attempt to RE-USE the same reset token (should FAIL)
    print("\n[Step 7] Attempting to re-use token (expecting HTTP 400)...")
    reuse_res = client.post("/api/v1/auth/reset-password", json={
        "token": captured_token,
        "new_password": "YetAnotherPassword123!"
    })
    assert reuse_res.status_code == 400, f"Expected 400 for reused token, got {reuse_res.status_code}"
    print(f"[OK] Re-use prevented correctly: {reuse_res.json()['detail']}")

    print("\n==================================================")
    print("ALL 7 END-TO-END VERIFICATION STEPS PASSED PERFECTLY!")
    print("==================================================")

if __name__ == "__main__":
    test_full_e2e_flow()
