import pytest
from unittest.mock import patch, MagicMock, AsyncMock
from fastapi.testclient import TestClient
from uuid import uuid4
from sqlalchemy.orm import Session

from backend.app.main import app
from backend.app.models.user import UserRole
from backend.app.models.campaign import Campaign, CampaignStatus
from backend.app.models.communication import CommunicationDelivery
from backend.app.database.session import get_db
from backend.app.auth.deps import get_current_user

# Mock data
mock_campaign_id = uuid4()
mock_user_id = uuid4()

def mock_get_current_admin_user():
    user = MagicMock()
    user.id = mock_user_id
    user.role = UserRole.ADMIN
    return user

def mock_get_current_viewer_user():
    user = MagicMock()
    user.id = mock_user_id
    user.role = UserRole.ANALYST
    return user

@pytest.fixture
def mock_db_session():
    db = AsyncMock()
    db.query.return_value.filter.return_value.first.return_value = None
    return db

@pytest.fixture
def client(mock_db_session):
    app.dependency_overrides[get_db] = lambda: mock_db_session
    app.dependency_overrides[get_current_user] = mock_get_current_admin_user
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()

def test_send_email_unauthenticated(client):
    app.dependency_overrides.pop(get_current_user, None)
    response = client.post("/api/v1/channels/email/send", json={
        "campaign_id": str(mock_campaign_id),
        "recipient": "test@example.com",
        "subject": "Test",
        "content": "Content"
    })
    assert response.status_code == 401

def test_send_email_unauthorized(client):
    app.dependency_overrides[get_current_user] = mock_get_current_viewer_user
    response = client.post("/api/v1/channels/email/send", json={
        "campaign_id": str(mock_campaign_id),
        "recipient": "test@example.com",
        "subject": "Test",
        "content": "Content"
    })
    assert response.status_code == 403
    assert "Not enough permissions" in response.json()["detail"]

@patch("backend.app.api.v1.channels.email_service.send")
def test_send_email_success(mock_send, client, mock_db_session):
    mock_campaign = Campaign(id=mock_campaign_id, status=CampaignStatus.READY_TO_SEND, messages_sent=0)
    
    # Mock for async execute()
    mock_result = MagicMock()
    mock_result.scalars.return_value.first.return_value = mock_campaign
    mock_db_session.execute.return_value = mock_result
    
    # Mock for run_in_threadpool
    mock_send.return_value = True

    payload = {
        "campaign_id": str(mock_campaign_id),
        "recipient": "test@example.com",
        "subject": "Test Subject",
        "content": "Test Content"
    }
    
    response = client.post("/api/v1/channels/email/send", json=payload)
    
    assert response.status_code == 200
    assert response.json()["status"] == "SENT"
    from unittest.mock import ANY
    mock_send.assert_called_once_with(
        "test@example.com",
        "Test Subject",
        ANY,
        ANY
    )

@patch("backend.app.api.v1.channels.email_service.send")
def test_send_email_not_ready(mock_send, client, mock_db_session):
    mock_campaign = Campaign(id=mock_campaign_id, status=CampaignStatus.DRAFT)
    
    mock_result = MagicMock()
    mock_result.scalars.return_value.first.return_value = mock_campaign
    mock_db_session.execute.return_value = mock_result
    
    payload = {
        "campaign_id": str(mock_campaign_id),
        "recipient": "test@example.com",
        "subject": "Test Subject",
        "content": "Test Content"
    }
    
    response = client.post("/api/v1/channels/email/send", json=payload)
    
    assert response.status_code == 400
    assert "not ready to send" in response.json()["detail"]
    mock_send.assert_not_called()

@patch("backend.app.api.v1.channels.email_service.send")
def test_send_email_smtp_failure(mock_send, client, mock_db_session):
    mock_campaign = Campaign(id=mock_campaign_id, status=CampaignStatus.READY_TO_SEND)
    
    mock_result = MagicMock()
    mock_result.scalars.return_value.first.return_value = mock_campaign
    mock_db_session.execute.return_value = mock_result
    mock_send.side_effect = ValueError("SMTP Auth Error")

    payload = {
        "campaign_id": str(mock_campaign_id),
        "recipient": "test@example.com",
        "subject": "Test Subject",
        "content": "Test Content"
    }
    
    response = client.post("/api/v1/channels/email/send", json=payload)
    
    assert response.status_code == 400
    assert "SMTP Auth Error" in response.json()["detail"]
