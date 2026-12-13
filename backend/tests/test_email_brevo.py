import logging
from datetime import datetime, timedelta
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import httpx
import pytest
from fastapi.testclient import TestClient

from backend.app.config.settings import settings
from backend.app.database.session import get_db
from backend.app.main import app
from backend.app.models.user import User, UserRole
from backend.app.services.email_service import EmailService


def _mock_httpx_client(response: httpx.Response | None = None, side_effect: Exception | None = None):
    mock_client = MagicMock()
    if side_effect is not None:
        mock_client.post.side_effect = side_effect
    else:
        mock_client.post.return_value = response

    mock_cm = MagicMock()
    mock_cm.__enter__.return_value = mock_client
    mock_cm.__exit__.return_value = False
    return mock_cm, mock_client


@pytest.fixture
def brevo_settings(monkeypatch):
    monkeypatch.setattr(settings, "BREVO_API_KEY", "xkeysib-test-secret-key-do-not-log")
    monkeypatch.setattr(settings, "BREVO_FROM_EMAIL", "verified-sender@masscomm.ai")
    monkeypatch.setattr(settings, "SMTP_FROM_NAME", "MassComm AI Team")


def test_send_brevo_email_success(brevo_settings):
    request = httpx.Request("POST", EmailService.BREVO_API_URL)
    response = httpx.Response(201, json={"messageId": "<msg-123@brevo.com>"}, request=request)
    mock_cm, mock_client = _mock_httpx_client(response=response)

    with patch("backend.app.services.email_service.httpx.Client", return_value=mock_cm) as client_cls, \
         patch("backend.app.services.email_service.smtplib.SMTP", side_effect=AssertionError("SMTP must not be called")), \
         patch("backend.app.services.email_service.smtplib.SMTP_SSL", side_effect=AssertionError("SMTP_SSL must not be called")):
        result = EmailService.send_brevo_email(
            recipient_email="user@example.com",
            subject="Test Subject",
            html_content="<p>Hello</p>",
            recipient_name="Test User",
        )

    assert result is True
    client_cls.assert_called_once_with(timeout=EmailService.BREVO_TIMEOUT_SECONDS)
    mock_client.post.assert_called_once()
    call_args = mock_client.post.call_args
    assert call_args.args[0] == "https://api.brevo.com/v3/smtp/email"
    assert call_args.kwargs["headers"]["api-key"] == "xkeysib-test-secret-key-do-not-log"
    assert call_args.kwargs["json"] == {
        "sender": {"name": "MassComm AI Team", "email": "verified-sender@masscomm.ai"},
        "to": [{"email": "user@example.com", "name": "Test User"}],
        "subject": "Test Subject",
        "htmlContent": "<p>Hello</p>",
    }


def test_send_registration_otp_email_via_brevo(brevo_settings, caplog, capsys):
    request = httpx.Request("POST", EmailService.BREVO_API_URL)
    response = httpx.Response(201, json={"messageId": "<reg-otp@brevo.com>"}, request=request)
    mock_cm, mock_client = _mock_httpx_client(response=response)

    with caplog.at_level(logging.INFO), \
         patch("backend.app.services.email_service.httpx.Client", return_value=mock_cm), \
         patch("backend.app.services.email_service.smtplib.SMTP", side_effect=AssertionError("SMTP must not be called")):
        result = EmailService.send_registration_otp_email(
            recipient_email="officer@example.com",
            verification_code="654321",
            recipient_name="Asha Rao",
            department="Health Advisory",
            role="CAMPAIGN_PERSON",
        )

    assert result is True
    payload = mock_client.post.call_args.kwargs["json"]
    assert payload["subject"] == "Account Verification Code - MassComm AI"
    assert payload["sender"]["email"] == "verified-sender@masscomm.ai"
    assert payload["to"] == [{"email": "officer@example.com", "name": "Asha Rao"}]
    assert "Asha Rao" in payload["htmlContent"]
    assert "Health Advisory" in payload["htmlContent"]
    assert "CAMPAIGN_PERSON" in payload["htmlContent"]
    assert "654321" in payload["htmlContent"]
    assert "2 minutes" in payload["htmlContent"]

    captured = capsys.readouterr()
    assert "654321" not in captured.out
    assert "654321" not in caplog.text
    assert "xkeysib-test-secret-key-do-not-log" not in caplog.text


def test_send_verification_code_email_via_brevo(brevo_settings, caplog, capsys):
    request = httpx.Request("POST", EmailService.BREVO_API_URL)
    response = httpx.Response(201, json={"messageId": "<reset-otp@brevo.com>"}, request=request)
    mock_cm, mock_client = _mock_httpx_client(response=response)

    with caplog.at_level(logging.INFO), \
         patch("backend.app.services.email_service.httpx.Client", return_value=mock_cm), \
         patch("backend.app.services.email_service.smtplib.SMTP", side_effect=AssertionError("SMTP must not be called")):
        result = EmailService.send_verification_code_email(
            recipient_email="reset@example.com",
            verification_code="987654",
            recipient_name="Ravi Kumar",
        )

    assert result is True
    payload = mock_client.post.call_args.kwargs["json"]
    assert payload["subject"] == "Password Reset Verification Code"
    assert payload["to"] == [{"email": "reset@example.com", "name": "Ravi Kumar"}]
    assert "987654" in payload["htmlContent"]
    assert "2 minutes" in payload["htmlContent"]

    captured = capsys.readouterr()
    assert "987654" not in captured.out
    assert "987654" not in caplog.text
    assert "xkeysib-test-secret-key-do-not-log" not in caplog.text


def test_send_welcome_email_success_and_non_blocking_failure(brevo_settings, caplog):
    request = httpx.Request("POST", EmailService.BREVO_API_URL)
    ok_response = httpx.Response(201, json={"messageId": "<welcome@brevo.com>"}, request=request)
    ok_cm, ok_client = _mock_httpx_client(response=ok_response)

    with patch("backend.app.services.email_service.httpx.Client", return_value=ok_cm), \
         patch("backend.app.services.email_service.smtplib.SMTP", side_effect=AssertionError("SMTP must not be called")):
        ok_result = EmailService.send_welcome_email(
            recipient_email="welcome@example.com",
            recipient_name="Meera Nair",
            department="Disaster Response",
            role="CAMPAIGN_PERSON",
        )

    assert ok_result is True
    payload = ok_client.post.call_args.kwargs["json"]
    assert payload["subject"] == "Welcome to MassComm AI"
    assert "Meera Nair" in payload["htmlContent"]
    assert "Disaster Response" in payload["htmlContent"]
    assert "CAMPAIGN_PERSON" in payload["htmlContent"]

    err_response = httpx.Response(401, json={"message": "Invalid API key"}, request=request)
    err_cm, _ = _mock_httpx_client(response=err_response)

    with caplog.at_level(logging.ERROR), \
         patch("backend.app.services.email_service.httpx.Client", return_value=err_cm):
        fail_result = EmailService.send_welcome_email(
            recipient_email="welcome@example.com",
            recipient_name="Meera Nair",
            department="Disaster Response",
            role="CAMPAIGN_PERSON",
        )

    assert fail_result is False
    assert "WELCOME EMAIL FAILED" in caplog.text
    assert "xkeysib-test-secret-key-do-not-log" not in caplog.text


def test_send_password_changed_email_via_brevo_non_blocking(brevo_settings):
    request = httpx.Request("POST", EmailService.BREVO_API_URL)
    ok_response = httpx.Response(201, json={"messageId": "<pw@brevo.com>"}, request=request)
    ok_cm, _ = _mock_httpx_client(response=ok_response)

    with patch("backend.app.services.email_service.httpx.Client", return_value=ok_cm), \
         patch("backend.app.services.email_service.smtplib.SMTP", side_effect=AssertionError("SMTP must not be called")):
        assert EmailService.send_password_changed_email("user@example.com", "Test User") is True

    timeout_cm, _ = _mock_httpx_client(side_effect=httpx.TimeoutException("timed out"))
    with patch("backend.app.services.email_service.httpx.Client", return_value=timeout_cm):
        assert EmailService.send_password_changed_email("user@example.com", "Test User") is False


def test_brevo_failure_logs_safely_without_secrets(brevo_settings, caplog):
    request = httpx.Request("POST", EmailService.BREVO_API_URL)
    err_response = httpx.Response(500, json={"message": "Internal provider error"}, request=request)
    err_cm, _ = _mock_httpx_client(response=err_response)

    with caplog.at_level(logging.ERROR), \
         patch("backend.app.services.email_service.httpx.Client", return_value=err_cm):
        with pytest.raises(RuntimeError, match="Brevo API delivery failed with status 500"):
            EmailService.send_registration_otp_email(
                recipient_email="fail@example.com",
                verification_code="112233",
                recipient_name="Fail User",
                department="Ops",
                role="CAMPAIGN_PERSON",
            )

    assert "112233" not in caplog.text
    assert "xkeysib-test-secret-key-do-not-log" not in caplog.text
    assert "BREVO EMAIL FAILURE" in caplog.text


def test_missing_brevo_config_raises_and_logs_safely(monkeypatch, caplog):
    monkeypatch.setattr(settings, "BREVO_API_KEY", None)
    monkeypatch.setattr(settings, "BREVO_FROM_EMAIL", None)

    with caplog.at_level(logging.ERROR):
        with pytest.raises(ValueError, match="BREVO_API_KEY"):
            EmailService.send_verification_code_email("user@example.com", "123456")

    assert "123456" not in caplog.text


def test_auth_otp_endpoints_use_brevo_and_do_not_print_otp(brevo_settings, capsys, caplog):
    mock_db = AsyncMock()
    mock_db.add = MagicMock()

    # Result 1: select(User) -> None
    res_no_user = MagicMock()
    res_no_user.scalars.return_value.first.return_value = None
    # Result 2: select(PendingRegistration) -> None
    res_no_pending = MagicMock()
    res_no_pending.scalars.return_value.first.return_value = None
    # Result 3: rate limit select(PendingRegistration) -> []
    res_rate_empty = MagicMock()
    res_rate_empty.scalars.return_value.all.return_value = []

    mock_db.execute.side_effect = [
        MagicMock(),       # delete expired pending
        res_no_user,       # User check
        res_no_pending,    # Pending check
        res_rate_empty,    # Rate limit check
    ]

    app.dependency_overrides[get_db] = lambda: mock_db

    request = httpx.Request("POST", EmailService.BREVO_API_URL)
    ok_response = httpx.Response(201, json={"messageId": "<auth-otp@brevo.com>"}, request=request)
    mock_cm, mock_client = _mock_httpx_client(response=ok_response)

    try:
        with caplog.at_level(logging.INFO), \
             patch("backend.app.services.email_service.httpx.Client", return_value=mock_cm), \
             patch("backend.app.services.email_service.smtplib.SMTP", side_effect=AssertionError("SMTP must not be called")), \
             patch("backend.app.api.v1.auth.random.randint", return_value=424242):
            with TestClient(app) as client:
                resp = client.post(
                    "/api/v1/auth/register/initiate",
                    json={
                        "full_name": "Priya Verma",
                        "email": "priya@example.com",
                        "department": "Public Health",
                        "role": "CAMPAIGN_PERSON",
                        "password": "StrongPassword@123",
                    },
                )
    finally:
        app.dependency_overrides.clear()

    assert resp.status_code == 200
    assert resp.json()["message"] == "Verification code sent to your email."
    mock_client.post.assert_called_once()
    payload = mock_client.post.call_args.kwargs["json"]
    assert "424242" in payload["htmlContent"]

    captured = capsys.readouterr()
    assert "424242" not in captured.out
    assert "424242" not in caplog.text
    assert "xkeysib-test-secret-key-do-not-log" not in caplog.text


def test_auth_forgot_password_endpoint_uses_brevo_and_does_not_print_otp(brevo_settings, capsys, caplog):
    mock_db = AsyncMock()
    mock_db.add = MagicMock()

    mock_user = User(
        id=uuid4(),
        full_name="Arjun Mehta",
        email="arjun@example.com",
        hashed_password="hashed",
        role=UserRole.CAMPAIGN_PERSON,
        department="Public Awareness",
        is_active=True,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )

    res_rate = MagicMock()
    res_rate.scalars.return_value.all.return_value = []
    res_user = MagicMock()
    res_user.scalars.return_value.first.return_value = mock_user

    mock_db.execute.side_effect = [
        res_rate,     # rate limit check
        res_user,     # User lookup
        MagicMock(),  # delete old reset tokens
    ]

    app.dependency_overrides[get_db] = lambda: mock_db

    request = httpx.Request("POST", EmailService.BREVO_API_URL)
    ok_response = httpx.Response(201, json={"messageId": "<forgot-otp@brevo.com>"}, request=request)
    mock_cm, mock_client = _mock_httpx_client(response=ok_response)

    try:
        with caplog.at_level(logging.INFO), \
             patch("backend.app.services.email_service.httpx.Client", return_value=mock_cm), \
             patch("backend.app.services.email_service.smtplib.SMTP", side_effect=AssertionError("SMTP must not be called")), \
             patch("backend.app.api.v1.auth.random.randint", return_value=737373):
            with TestClient(app) as client:
                resp = client.post(
                    "/api/v1/auth/forgot-password",
                    json={"email": "arjun@example.com"},
                )
    finally:
        app.dependency_overrides.clear()

    assert resp.status_code == 200
    assert resp.json()["message"] == "If this email exists, a verification code has been sent."
    mock_client.post.assert_called_once()
    payload = mock_client.post.call_args.kwargs["json"]
    assert payload["subject"] == "Password Reset Verification Code"
    assert "737373" in payload["htmlContent"]

    captured = capsys.readouterr()
    assert "737373" not in captured.out
    assert "737373" not in caplog.text
    assert "xkeysib-test-secret-key-do-not-log" not in caplog.text


def test_brevo_log_summary_masks_secrets(brevo_settings):
    summary = settings.get_brevo_log_summary()
    assert "BREVO_API_KEY_SET=True" in summary
    assert "xkeysib-test-secret-key-do-not-log" not in summary
    assert "verified-sender@masscomm.ai" not in summary
    assert "v*****r@masscomm.ai" in summary


def test_diagnostic_logging_stages_without_secrets(brevo_settings, caplog):
    mock_db = AsyncMock()
    mock_db.add = MagicMock()

    res_no_user = MagicMock()
    res_no_user.scalars.return_value.first.return_value = None
    res_no_pending = MagicMock()
    res_no_pending.scalars.return_value.first.return_value = None
    res_rate_empty = MagicMock()
    res_rate_empty.scalars.return_value.all.return_value = []

    mock_db.execute.side_effect = [
        MagicMock(),
        res_no_user,
        res_no_pending,
        res_rate_empty,
    ]
    app.dependency_overrides[get_db] = lambda: mock_db

    request = httpx.Request("POST", EmailService.BREVO_API_URL)
    ok_response = httpx.Response(201, json={"messageId": "<diag-msg-1@brevo.com>"}, request=request)
    mock_cm, _ = _mock_httpx_client(response=ok_response)

    try:
        with caplog.at_level(logging.INFO), \
             patch("backend.app.services.email_service.httpx.Client", return_value=mock_cm), \
             patch("backend.app.api.v1.auth.random.randint", return_value=818181):
            with TestClient(app) as client:
                resp = client.post(
                    "/api/v1/auth/register/initiate",
                    json={
                        "full_name": "Diag User",
                        "email": "diag@example.com",
                        "department": "Ops",
                        "role": "CAMPAIGN_PERSON",
                        "password": "StrongPassword@123",
                    },
                )
    finally:
        app.dependency_overrides.clear()

    assert resp.status_code == 200
    assert "OTP generation started" in caplog.text
    assert "OTP generated successfully" in caplog.text
    assert "[BREVO API REQUEST STARTED]" in caplog.text
    assert "[BREVO API RESPONSE]" in caplog.text
    assert "StatusCode=201" in caplog.text
    assert "MessageId=<diag-msg-1@brevo.com>" in caplog.text
    assert "818181" not in caplog.text
    assert "xkeysib-test-secret-key-do-not-log" not in caplog.text


def test_register_initiate_cleans_up_pending_on_brevo_failure(brevo_settings, caplog):
    mock_db = AsyncMock()
    mock_db.add = MagicMock()

    res_no_user = MagicMock()
    res_no_user.scalars.return_value.first.return_value = None
    res_no_pending = MagicMock()
    res_no_pending.scalars.return_value.first.return_value = None
    res_rate_empty = MagicMock()
    res_rate_empty.scalars.return_value.all.return_value = []

    mock_db.execute.side_effect = [
        MagicMock(),
        res_no_user,
        res_no_pending,
        res_rate_empty,
    ]
    app.dependency_overrides[get_db] = lambda: mock_db

    request = httpx.Request("POST", EmailService.BREVO_API_URL)
    err_response = httpx.Response(400, json={"message": "Sender not valid"}, request=request)
    mock_cm, _ = _mock_httpx_client(response=err_response)

    try:
        with caplog.at_level(logging.ERROR), \
             patch("backend.app.services.email_service.httpx.Client", return_value=mock_cm):
            with TestClient(app) as client:
                resp = client.post(
                    "/api/v1/auth/register/initiate",
                    json={
                        "full_name": "Fail User",
                        "email": "failreg@example.com",
                        "department": "Ops",
                        "role": "CAMPAIGN_PERSON",
                        "password": "StrongPassword@123",
                    },
                )
    finally:
        app.dependency_overrides.clear()

    assert resp.status_code == 500
    assert resp.json()["detail"] == "Unable to send verification code. Please try again."
    mock_db.delete.assert_awaited_once()
    assert "xkeysib-test-secret-key-do-not-log" not in resp.text
    assert "xkeysib-test-secret-key-do-not-log" not in caplog.text


def test_forgot_password_cleans_up_token_on_brevo_failure(brevo_settings, caplog):
    mock_db = AsyncMock()
    mock_db.add = MagicMock()

    mock_user = User(
        id=uuid4(),
        full_name="Arjun Mehta",
        email="arjun@example.com",
        hashed_password="hashed",
        role=UserRole.CAMPAIGN_PERSON,
        department="Public Awareness",
        is_active=True,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )

    res_rate = MagicMock()
    res_rate.scalars.return_value.all.return_value = []
    res_user = MagicMock()
    res_user.scalars.return_value.first.return_value = mock_user

    mock_db.execute.side_effect = [res_rate, res_user, MagicMock()]
    app.dependency_overrides[get_db] = lambda: mock_db

    request = httpx.Request("POST", EmailService.BREVO_API_URL)
    err_response = httpx.Response(401, json={"message": "Key not found"}, request=request)
    mock_cm, _ = _mock_httpx_client(response=err_response)

    try:
        with caplog.at_level(logging.ERROR), \
             patch("backend.app.services.email_service.httpx.Client", return_value=mock_cm):
            with TestClient(app) as client:
                resp = client.post("/api/v1/auth/forgot-password", json={"email": "arjun@example.com"})
    finally:
        app.dependency_overrides.clear()

    assert resp.status_code == 500
    assert resp.json()["detail"] == "Unable to send verification code. Please try again."
    mock_db.delete.assert_awaited_once()
    assert "xkeysib-test-secret-key-do-not-log" not in resp.text
    assert "xkeysib-test-secret-key-do-not-log" not in caplog.text
