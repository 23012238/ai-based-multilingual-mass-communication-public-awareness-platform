import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
from uuid import uuid4
from sqlalchemy.orm import Session

from backend.app.main import app
from backend.app.models.user import UserRole
from backend.app.models.campaign import Campaign, CampaignStatus
from backend.app.database.session import get_db
from backend.app.auth.deps import get_current_user
from backend.app.services.push_service import PushChannelService
from backend.app.services.web_service import WebChannelService

mock_campaign_id = uuid4()
mock_user_id = uuid4()

def mock_get_current_admin_user():
    user = MagicMock()
    user.id = mock_user_id
    user.role = UserRole.ADMIN
    return user

@pytest.fixture
def mock_db_session():
    db = MagicMock(spec=Session)
    return db

@pytest.fixture
def client(mock_db_session):
    app.dependency_overrides[get_db] = lambda: mock_db_session
    app.dependency_overrides[get_current_user] = mock_get_current_admin_user
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()

# --- PUSH TESTS ---

def test_send_push_unauthenticated(client):
    app.dependency_overrides.pop(get_current_user, None)
    response = client.post("/api/v1/channels/push/send", json={
        "campaign_id": str(mock_campaign_id),
        "recipient": "device_token_123",
        "title": "Push Title",
        "content": "Push Content"
    })
    assert response.status_code == 401

@patch("backend.app.api.v1.channels.push_service.send")
def test_send_push_not_ready(mock_send, client, mock_db_session):
    mock_campaign = Campaign(id=mock_campaign_id, status=CampaignStatus.DRAFT)
    mock_db_session.query.return_value.filter.return_value.first.return_value = mock_campaign
    
    payload = {
        "campaign_id": str(mock_campaign_id),
        "recipient": "device_token_123",
        "title": "Push Title",
        "content": "Push Content"
    }
    response = client.post("/api/v1/channels/push/send", json=payload)
    
    assert response.status_code == 400
    assert "not ready to send" in response.json()["detail"]
    mock_send.assert_not_called()

@patch("backend.app.api.v1.channels.push_service.send")
def test_send_push_success(mock_send, client, mock_db_session):
    mock_campaign = Campaign(id=mock_campaign_id, status=CampaignStatus.READY_TO_SEND, messages_sent=0)
    mock_db_session.query.return_value.filter.return_value.first.return_value = mock_campaign
    mock_send.return_value = True

    payload = {
        "campaign_id": str(mock_campaign_id),
        "recipient": "device_token_123",
        "title": "Push Title",
        "content": "Push Content"
    }
    
    response = client.post("/api/v1/channels/push/send", json=payload)
    
    assert response.status_code == 200
    assert response.json()["status"] == "SENT"
    mock_send.assert_called_once_with(
        recipient="device_token_123", 
        subject="Push Title", 
        content="Push Content"
    )

@patch("backend.app.api.v1.channels.push_service.send")
def test_send_push_failure(mock_send, client, mock_db_session):
    mock_campaign = Campaign(id=mock_campaign_id, status=CampaignStatus.READY_TO_SEND, messages_sent=0)
    mock_db_session.query.return_value.filter.return_value.first.return_value = mock_campaign
    
    mock_send.side_effect = Exception("Provider Error")

    payload = {
        "campaign_id": str(mock_campaign_id),
        "recipient": "device_token_123",
        "title": "Push Title",
        "content": "Push Content"
    }
    
    response = client.post("/api/v1/channels/push/send", json=payload)
    
    assert response.status_code == 500
    assert "Provider Error" in response.json()["detail"]

# Push Service unit tests

@patch("backend.app.services.push_service.settings")
def test_push_service_missing_config(mock_settings):
    mock_settings.is_push_configured.return_value = False
    service = PushChannelService()
    
    import pytest
    with pytest.raises(ValueError, match="Push provider not configured"):
        service.send("token", "title", "body")


# --- WEB TESTS ---

def test_send_web_unauthenticated(client):
    app.dependency_overrides.pop(get_current_user, None)
    response = client.post("/api/v1/channels/web/send", json={
        "campaign_id": str(mock_campaign_id),
        "recipient": "user-123",
        "title": "Web Title",
        "content": "Web Content"
    })
    assert response.status_code == 401

@patch("backend.app.api.v1.channels.web_service.send")
def test_send_web_success(mock_send, client, mock_db_session):
    mock_campaign = Campaign(id=mock_campaign_id, status=CampaignStatus.READY_TO_SEND, messages_sent=0)
    mock_db_session.query.return_value.filter.return_value.first.return_value = mock_campaign
    mock_send.return_value = True

    payload = {
        "campaign_id": str(mock_campaign_id),
        "recipient": "user-123",
        "title": "Web Title",
        "content": "Web Content"
    }
    
    response = client.post("/api/v1/channels/web/send", json=payload)
    
    assert response.status_code == 200
    assert response.json()["status"] == "SENT"
    mock_send.assert_called_once_with(
        recipient="user-123", 
        subject="Web Title", 
        content="Web Content"
    )

def test_web_service_logs_success():
    service = WebChannelService()
    result = service.send("user-123", "Title", "Body")
    assert result is True
