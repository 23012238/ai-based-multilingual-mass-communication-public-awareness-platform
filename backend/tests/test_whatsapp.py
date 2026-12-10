import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
from uuid import uuid4
from sqlalchemy.orm import Session
import requests

from backend.app.main import app
from backend.app.models.user import UserRole
from backend.app.models.campaign import Campaign, CampaignStatus
from backend.app.database.session import get_db
from backend.app.auth.deps import get_current_user
from backend.app.services.whatsapp_service import WhatsAppChannelService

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
    db = MagicMock(spec=Session)
    return db

@pytest.fixture
def client(mock_db_session):
    app.dependency_overrides[get_db] = lambda: mock_db_session
    app.dependency_overrides[get_current_user] = mock_get_current_admin_user
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()

def test_send_whatsapp_unauthenticated(client):
    app.dependency_overrides.pop(get_current_user, None)
    response = client.post("/api/v1/channels/whatsapp/send", json={
        "campaign_id": str(mock_campaign_id),
        "recipient": "+919876543210",
        "content": "Test WhatsApp Content"
    })
    assert response.status_code == 401

def test_send_whatsapp_unauthorized(client):
    app.dependency_overrides[get_current_user] = mock_get_current_viewer_user
    response = client.post("/api/v1/channels/whatsapp/send", json={
        "campaign_id": str(mock_campaign_id),
        "recipient": "+919876543210",
        "content": "Test WhatsApp Content"
    })
    assert response.status_code == 403
    assert "Not enough permissions" in response.json()["detail"]

@patch("backend.app.api.v1.channels.whatsapp_service.send")
def test_send_whatsapp_not_ready(mock_send, client, mock_db_session):
    mock_campaign = Campaign(id=mock_campaign_id, status=CampaignStatus.DRAFT)
    mock_db_session.query.return_value.filter.return_value.first.return_value = mock_campaign
    
    payload = {
        "campaign_id": str(mock_campaign_id),
        "recipient": "+919876543210",
        "content": "Test WhatsApp Content"
    }
    
    response = client.post("/api/v1/channels/whatsapp/send", json=payload)
    
    assert response.status_code == 400
    assert "not ready to send" in response.json()["detail"]
    mock_send.assert_not_called()

@patch("backend.app.api.v1.channels.whatsapp_service.send")
def test_send_whatsapp_invalid_phone(mock_send, client, mock_db_session):
    mock_campaign = Campaign(id=mock_campaign_id, status=CampaignStatus.READY_TO_SEND)
    mock_db_session.query.return_value.filter.return_value.first.return_value = mock_campaign
    
    mock_send.side_effect = ValueError("Invalid phone number format")

    payload = {
        "campaign_id": str(mock_campaign_id),
        "recipient": "123",
        "content": "Test WhatsApp Content"
    }
    
    response = client.post("/api/v1/channels/whatsapp/send", json=payload)
    
    assert response.status_code == 400
    assert "Invalid phone number format" in response.json()["detail"]

@patch("backend.app.api.v1.channels.whatsapp_service.send")
def test_send_whatsapp_missing_config(mock_send, client, mock_db_session):
    mock_campaign = Campaign(id=mock_campaign_id, status=CampaignStatus.READY_TO_SEND)
    mock_db_session.query.return_value.filter.return_value.first.return_value = mock_campaign
    
    mock_send.side_effect = ValueError("WhatsApp provider not configured.")

    payload = {
        "campaign_id": str(mock_campaign_id),
        "recipient": "+919876543210",
        "content": "Test WhatsApp Content"
    }
    
    response = client.post("/api/v1/channels/whatsapp/send", json=payload)
    
    assert response.status_code == 400
    assert "WhatsApp provider not configured" in response.json()["detail"]

@patch("backend.app.api.v1.channels.whatsapp_service.send")
def test_send_whatsapp_success(mock_send, client, mock_db_session):
    mock_campaign = Campaign(id=mock_campaign_id, status=CampaignStatus.READY_TO_SEND, messages_sent=0)
    mock_db_session.query.return_value.filter.return_value.first.return_value = mock_campaign
    mock_send.return_value = True

    payload = {
        "campaign_id": str(mock_campaign_id),
        "recipient": "+919876543210",
        "content": "Test WhatsApp Content"
    }
    
    response = client.post("/api/v1/channels/whatsapp/send", json=payload)
    
    assert response.status_code == 200
    assert response.json()["status"] == "SENT"
    mock_send.assert_called_once_with(
        recipient="+919876543210", 
        subject="", 
        content="Test WhatsApp Content"
    )

@patch("backend.app.api.v1.channels.whatsapp_service.send")
def test_send_whatsapp_provider_failure(mock_send, client, mock_db_session):
    mock_campaign = Campaign(id=mock_campaign_id, status=CampaignStatus.READY_TO_SEND, messages_sent=0)
    mock_db_session.query.return_value.filter.return_value.first.return_value = mock_campaign
    
    mock_send.side_effect = Exception("Provider Error: 400 Bad Request")

    payload = {
        "campaign_id": str(mock_campaign_id),
        "recipient": "+919876543210",
        "content": "Test WhatsApp Content"
    }
    
    response = client.post("/api/v1/channels/whatsapp/send", json=payload)
    
    assert response.status_code == 500
    assert "Provider Error: 400" in response.json()["detail"]


# Service-level tests

@patch("backend.app.services.whatsapp_service.settings")
def test_service_invalid_phone(mock_settings):
    mock_settings.is_whatsapp_configured.return_value = True
    service = WhatsAppChannelService()
    with pytest.raises(ValueError, match="Recipient phone number must use \+91 format or be a valid 10-digit Indian number."):
        service.send("invalid-phone", "Subject", "Content")

@patch("backend.app.services.whatsapp_service.settings")
def test_service_missing_config(mock_settings):
    service = WhatsAppChannelService()
    mock_settings.is_whatsapp_configured.return_value = False
    
    with pytest.raises(ValueError, match="WhatsApp provider credentials are missing"):
        service.send("+919876543210", "Subject", "Content")

@patch("backend.app.services.whatsapp_service.requests.post")
@patch("backend.app.services.whatsapp_service.settings")
def test_service_success(mock_settings, mock_post):
    mock_settings.is_whatsapp_configured.return_value = True
    mock_settings.WHATSAPP_ACCESS_TOKEN = "test_token"
    mock_settings.WHATSAPP_PHONE_NUMBER_ID = "test_phone_id"
    mock_settings.WHATSAPP_BUSINESS_ACCOUNT_ID = "test_business_id"
    
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_post.return_value = mock_response

    service = WhatsAppChannelService()
    result = service.send("+919876543210", "", "Hello WhatsApp")
    assert result is True
    mock_post.assert_called_once()
