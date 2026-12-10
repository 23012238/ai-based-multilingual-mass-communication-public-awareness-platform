import pytest
from unittest.mock import patch, MagicMock, AsyncMock
from fastapi.testclient import TestClient
from uuid import uuid4
from datetime import datetime

from backend.app.main import app
from backend.app.models.user import User, UserRole
from backend.app.models.push_subscription import PushSubscription
from backend.app.database.session import get_db
from backend.app.auth.deps import get_current_user

mock_user_id = uuid4()

def mock_get_current_user():
    user = MagicMock(spec=User)
    user.id = mock_user_id
    user.email = "testuser@masscomm.ai"
    user.full_name = "Test Officer"
    user.role = UserRole.CAMPAIGN_PERSON
    user.organization_id = None
    return user

@pytest.fixture
def mock_db_session():
    db = AsyncMock()
    db.execute = AsyncMock()
    db.commit = AsyncMock()
    db.refresh = AsyncMock()

    mock_result = MagicMock()
    mock_scalars = MagicMock()
    mock_scalars.all.return_value = []
    mock_result.scalars.return_value = mock_scalars
    mock_result.scalar_one_or_none.return_value = None

    db.execute.return_value = mock_result
    return db

@pytest.fixture
def client(mock_db_session):
    app.dependency_overrides[get_db] = lambda: mock_db_session
    app.dependency_overrides[get_current_user] = mock_get_current_user
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()

# --- VAPID PUBLIC KEY TESTS ---

def test_vapid_public_key_unauthenticated(client):
    app.dependency_overrides.pop(get_current_user, None)
    response = client.get("/api/v1/push/vapid-public-key")
    assert response.status_code == 401

def test_vapid_public_key_authenticated(client):
    response = client.get("/api/v1/push/vapid-public-key")
    assert response.status_code == 200
    data = response.json()
    assert "publicKey" in data
    assert "isConfigured" in data

# --- SUBSCRIPTION ENDPOINT TESTS ---

def test_subscribe_unauthenticated(client):
    app.dependency_overrides.pop(get_current_user, None)
    response = client.post("/api/v1/push/subscribe", json={
        "endpoint": "https://fcm.googleapis.com/fcm/send/test1234",
        "keys": {
            "p256dh": "dummy-p256dh-key",
            "auth": "dummy-auth-secret"
        }
    })
    assert response.status_code == 401

def test_subscribe_invalid_endpoint(client):
    response = client.post("/api/v1/push/subscribe", json={
        "endpoint": "invalid-not-a-url",
        "keys": {
            "p256dh": "dummy-p256dh-key",
            "auth": "dummy-auth-secret"
        }
    })
    assert response.status_code == 400
    assert "Valid push subscription endpoint" in response.json()["detail"]

def test_subscribe_missing_keys(client):
    response = client.post("/api/v1/push/subscribe", json={
        "endpoint": "https://fcm.googleapis.com/fcm/send/test1234"
    })
    assert response.status_code == 422

def test_subscribe_success(client, mock_db_session):
    payload = {
        "endpoint": "https://fcm.googleapis.com/fcm/send/new-endpoint-test",
        "keys": {
            "p256dh": "dummy-p256dh-key",
            "auth": "dummy-auth-secret"
        },
        "user_agent": "Mozilla/5.0"
    }

    # Mock return for created subscription
    mock_db_session.execute.return_value.scalar_one_or_none.return_value = None

    # Refresh sets fields on object
    def mock_refresh_side_effect(obj):
        obj.id = uuid4()
        obj.user_id = mock_user_id
        obj.endpoint = payload["endpoint"]
        obj.is_active = True
        obj.created_at = datetime.utcnow()
        obj.updated_at = datetime.utcnow()
    mock_db_session.refresh.side_effect = mock_refresh_side_effect

    response = client.post("/api/v1/push/subscribe", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["endpoint"] == payload["endpoint"]
    assert data["is_active"] is True
    assert "auth" not in data  # Never leak auth secrets in public response

# --- STATUS ENDPOINT TESTS ---

def test_status_authenticated(client, mock_db_session):
    response = client.get("/api/v1/push/status")
    assert response.status_code == 200
    data = response.json()
    assert "is_subscribed" in data
    assert "active_subscriptions" in data
    assert "is_configured" in data

# --- TEST PUSH NOTIFICATION TESTS ---

@patch("backend.app.services.push_service.push_service.is_configured", return_value=False)
def test_send_test_push_missing_config(mock_is_conf, client):
    response = client.post("/api/v1/push/test", json={
        "title": "Test Alert",
        "body": "Test Body"
    })
    assert response.status_code == 400
    assert "not configured" in response.json()["detail"]

@patch("backend.app.services.push_service.push_service.is_configured", return_value=True)
@patch("backend.app.services.push_service.push_service.send_to_user_async")
def test_send_test_push_no_subscriptions(mock_send, mock_is_conf, client):
    mock_send.return_value = {"sent": 0, "failed": 0, "total": 0}
    response = client.post("/api/v1/push/test", json={
        "title": "Test Alert",
        "body": "Test Body"
    })
    assert response.status_code == 400
    assert "No active push subscription found" in response.json()["detail"]

@patch("backend.app.services.push_service.push_service.is_configured", return_value=True)
@patch("backend.app.services.push_service.push_service.send_to_user_async")
def test_send_test_push_success(mock_send, mock_is_conf, client):
    mock_send.return_value = {"sent": 1, "failed": 0, "total": 1}
    response = client.post("/api/v1/push/test", json={
        "title": "Important Safety Alert",
        "body": "Please stay indoors.",
        "url": "/dashboards"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "SENT"
    assert data["sent_count"] == 1
    assert data["failed_count"] == 0

@patch("backend.app.services.push_service.push_service.is_configured", return_value=True)
@patch("backend.app.services.push_service.push_service.send_to_user_async")
def test_send_test_push_all_failed(mock_send, mock_is_conf, client):
    mock_send.return_value = {"sent": 0, "failed": 1, "total": 1}
    response = client.post("/api/v1/push/test", json={
        "title": "Test Alert",
        "body": "Test Body"
    })
    assert response.status_code == 502
    assert "Failed to deliver push notification" in response.json()["detail"]

# --- UNSUBSCRIBE ENDPOINT TESTS ---

def test_unsubscribe_success(client, mock_db_session):
    response = client.post("/api/v1/push/unsubscribe")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "UNSUBSCRIBED"
