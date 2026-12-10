import pytest
from unittest.mock import patch, MagicMock, AsyncMock
from fastapi.testclient import TestClient
from uuid import uuid4
from sqlalchemy.ext.asyncio import AsyncSession
import requests

from backend.app.main import app
from backend.app.models.user import UserRole
from backend.app.models.campaign import Campaign, CampaignStatus
from backend.app.database.session import get_db
from backend.app.auth.deps import get_current_user
from backend.app.services.sms_service import SMSChannelService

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
    db = AsyncMock(spec=AsyncSession)
    return db

@pytest.fixture
def client(mock_db_session):
    app.dependency_overrides[get_db] = lambda: mock_db_session
    app.dependency_overrides[get_current_user] = mock_get_current_admin_user
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()

def test_send_sms_unauthenticated(client):
    app.dependency_overrides.pop(get_current_user, None)
    response = client.post("/api/v1/channels/sms/send", json={
        "campaign_id": str(mock_campaign_id),
        "recipient": "+919876543210",
        "content": "Test SMS Content"
    })
    assert response.status_code == 401

def test_send_sms_unauthorized(client):
    app.dependency_overrides[get_current_user] = mock_get_current_viewer_user
    response = client.post("/api/v1/channels/sms/send", json={
        "campaign_id": str(mock_campaign_id),
        "recipient": "+919876543210",
        "content": "Test SMS Content"
    })
    assert response.status_code == 403
    assert "Not enough permissions" in response.json()["detail"]

@patch("backend.app.api.v1.channels.sms_service.send")
def test_send_sms_not_ready(mock_send, client, mock_db_session):
    mock_campaign = Campaign(id=mock_campaign_id, status=CampaignStatus.DRAFT)
    
    mock_result = MagicMock()
    mock_result.scalars.return_value.first.return_value = mock_campaign
    mock_db_session.execute.return_value = mock_result
    
    payload = {
        "campaign_id": str(mock_campaign_id),
        "recipient": "+919876543210",
        "content": "Test SMS Content"
    }
    
    response = client.post("/api/v1/channels/sms/send", json=payload)
    
    assert response.status_code == 400
    assert "not ready to send" in response.json()["detail"]
    mock_send.assert_not_called()

@patch("backend.app.api.v1.channels.sms_service.send")
def test_send_sms_invalid_phone(mock_send, client, mock_db_session):
    mock_campaign = Campaign(id=mock_campaign_id, status=CampaignStatus.READY_TO_SEND)
    
    mock_result = MagicMock()
    mock_result.scalars.return_value.first.return_value = mock_campaign
    mock_db_session.execute.return_value = mock_result
    
    mock_send.side_effect = ValueError("Invalid phone number format")

    payload = {
        "campaign_id": str(mock_campaign_id),
        "recipient": "123",
        "content": "Test SMS Content"
    }
    
    response = client.post("/api/v1/channels/sms/send", json=payload)
    
    assert response.status_code == 400
    assert "Invalid phone number format" in response.json()["detail"]

@patch("backend.app.api.v1.channels.sms_service.send")
def test_send_sms_missing_config(mock_send, client, mock_db_session):
    mock_campaign = Campaign(id=mock_campaign_id, status=CampaignStatus.READY_TO_SEND)
    
    mock_result = MagicMock()
    mock_result.scalars.return_value.first.return_value = mock_campaign
    mock_db_session.execute.return_value = mock_result
    
    mock_send.side_effect = ValueError("SMS service is not configured.")

    payload = {
        "campaign_id": str(mock_campaign_id),
        "recipient": "+919876543210",
        "content": "Test SMS Content"
    }
    
    response = client.post("/api/v1/channels/sms/send", json=payload)
    
    assert response.status_code == 400
    assert "SMS service is not configured." in response.json()["detail"]

@patch("backend.app.api.v1.channels.sms_service.send")
def test_send_sms_success(mock_send, client, mock_db_session):
    mock_campaign = Campaign(id=mock_campaign_id, status=CampaignStatus.READY_TO_SEND, messages_sent=0)
    
    mock_result = MagicMock()
    mock_result.scalars.return_value.first.return_value = mock_campaign
    mock_db_session.execute.return_value = mock_result
    
    mock_send.return_value = True

    payload = {
        "campaign_id": str(mock_campaign_id),
        "recipient": "+919876543210",
        "content": "Test SMS Content"
    }
    
    response = client.post("/api/v1/channels/sms/send", json=payload)
    
    assert response.status_code == 200
    assert response.json()["status"] == "SENT"
    mock_send.assert_called_once_with(
        recipient="+919876543210", 
        subject="", 
        content="Test SMS Content"
    )

@patch("backend.app.api.v1.channels.sms_service.send")
def test_send_sms_provider_failure(mock_send, client, mock_db_session):
    mock_campaign = Campaign(id=mock_campaign_id, status=CampaignStatus.READY_TO_SEND, messages_sent=0)
    
    mock_result = MagicMock()
    mock_result.scalars.return_value.first.return_value = mock_campaign
    mock_db_session.execute.return_value = mock_result
    
    mock_send.side_effect = Exception("Provider Error: 401 Unauthorized")

    payload = {
        "campaign_id": str(mock_campaign_id),
        "recipient": "+919876543210",
        "content": "Test SMS Content"
    }
    
    response = client.post("/api/v1/channels/sms/send", json=payload)
    
    assert response.status_code == 500
    assert "Provider Error: 401" in response.json()["detail"]


# Service-level tests

@pytest.mark.anyio
async def test_service_invalid_phone():
    service = SMSChannelService()
    with pytest.raises(ValueError, match="Recipient phone number must use \+91 format or be a valid 10-digit Indian number."):
        await service.send("invalid-phone", "Subject", "Content")

@pytest.mark.anyio
@patch("backend.app.services.sms_service.settings")
async def test_service_missing_config(mock_settings):
    service = SMSChannelService()
    mock_settings.is_sms_configured.return_value = False
    
    with pytest.raises(ValueError, match="TextBee SMS provider credentials"):
        await service.send("+919876543210", "Subject", "Content")

@pytest.mark.anyio
@patch("backend.app.services.sms_service.httpx.AsyncClient.post")
@patch("backend.app.services.sms_service.settings")
async def test_service_success(mock_settings, mock_post):
    mock_settings.is_sms_configured.return_value = True
    mock_settings.TEXTBEE_API_KEY = "test_key"
    mock_settings.TEXTBEE_DEVICE_ID = "test_device"
    
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_post.return_value = mock_response

    service = SMSChannelService()
    result = await service.send("9876543210", "", "Hello")
    assert result is True
    
    # Verify the normalization
    mock_post.assert_called_once()
    called_args, called_kwargs = mock_post.call_args
    assert called_kwargs["json"]["recipients"] == ["+919876543210"]
    assert called_kwargs["json"]["deviceId"] == "test_device"
    assert called_kwargs["headers"]["x-api-key"] == "test_key"

@pytest.mark.anyio
async def test_service_empty_message():
    service = SMSChannelService()
    with pytest.raises(ValueError, match="Message content cannot be empty."):
        await service.send("+919876543210", "Subject", "   ")

@pytest.mark.anyio
async def test_service_too_long_message():
    service = SMSChannelService()
    with pytest.raises(ValueError, match="Message content exceeds maximum allowed length"):
        await service.send("+919876543210", "Subject", "A" * 1601)

@pytest.mark.anyio
@patch("backend.app.services.sms_service.httpx.AsyncClient.post")
@patch("backend.app.services.sms_service.settings")
async def test_service_provider_error(mock_settings, mock_post):
    mock_settings.is_sms_configured.return_value = True
    mock_settings.TEXTBEE_API_KEY = "test_key"
    mock_settings.TEXTBEE_DEVICE_ID = "test_device"
    
    mock_response = MagicMock()
    mock_response.status_code = 401
    mock_post.return_value = mock_response

    service = SMSChannelService()
    with pytest.raises(Exception, match="Provider Error: 401"):
        await service.send("+919876543210", "", "Hello")

@pytest.mark.anyio
@patch("backend.app.services.sms_service.httpx.AsyncClient.post")
@patch("backend.app.services.sms_service.settings")
async def test_service_network_error(mock_settings, mock_post):
    import httpx
    mock_settings.is_sms_configured.return_value = True
    mock_settings.TEXTBEE_API_KEY = "test_key"
    mock_settings.TEXTBEE_DEVICE_ID = "test_device"
    
    # Mock timeout
    mock_post.side_effect = httpx.RequestError("Timeout")

    service = SMSChannelService()
    with pytest.raises(Exception, match="Network failure: Failed to connect to SMS provider."):
        await service.send("+919876543210", "", "Hello")

