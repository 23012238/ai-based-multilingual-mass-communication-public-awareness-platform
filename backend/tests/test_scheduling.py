import pytest
from datetime import datetime, timedelta, timezone
from uuid import uuid4
from unittest.mock import patch, MagicMock, AsyncMock

from sqlalchemy.orm import Session
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.models.user import UserRole
from backend.app.models.campaign import Campaign, CampaignStatus
from backend.app.models.communication import CommunicationDelivery
from backend.app.database.session import get_db
from backend.app.auth.deps import get_current_user
from backend.app.worker_tasks import check_scheduled_campaigns, process_campaign_delivery, _check_scheduled_campaigns_async, _process_campaign_delivery_async

mock_campaign_id = uuid4()
mock_user_id = uuid4()

def mock_get_current_admin_user():
    user = MagicMock()
    user.id = mock_user_id
    user.role = UserRole.ADMIN
    return user

@pytest.fixture
def mock_db_session():
    db = AsyncMock(spec=AsyncSession)
    mock_res = MagicMock()
    mock_res.scalars.return_value.first.return_value = None
    db.execute.return_value = mock_res
    return db

@pytest.fixture
def client(mock_db_session):
    app.dependency_overrides[get_db] = lambda: mock_db_session
    app.dependency_overrides[get_current_user] = mock_get_current_admin_user
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()

# --- API TESTS ---

def get_full_mock_campaign(status: CampaignStatus, **kwargs):
    campaign = Campaign(
        id=mock_campaign_id,
        name="Test",
        title="Test Title",
        category="General",
        source_language="en",
        target_languages=["es", "fr"],
        target_channels=["EMAIL", "SMS"],
        priority="LOW",
        review_status="APPROVED",
        total_audience_count=100,
        messages_sent=0,
        messages_delivered=0,
        created_by_id=mock_user_id,
        created_at=datetime.now(timezone.utc),
        status=status,
    )
    for k, v in kwargs.items():
        setattr(campaign, k, v)
    return campaign

def test_schedule_campaign_invalid_status(client, mock_db_session):
    mock_campaign = get_full_mock_campaign(CampaignStatus.DRAFT)
    mock_db_session.execute.return_value.scalars.return_value.first.return_value = mock_campaign
    
    future_date = datetime.now(timezone.utc) + timedelta(days=1)
    
    response = client.post(f"/api/v1/campaigns/{mock_campaign_id}/schedule", json={
        "scheduled_at": future_date.isoformat()
    })
    
    assert response.status_code == 400
    assert "Only READY_TO_SEND" in response.json()["detail"]

def test_schedule_campaign_past_date(client, mock_db_session):
    past_date = datetime.now(timezone.utc) - timedelta(days=1)
    
    response = client.post(f"/api/v1/campaigns/{mock_campaign_id}/schedule", json={
        "scheduled_at": past_date.isoformat()
    })
    
    assert response.status_code == 400
    assert "must be in the future" in response.json()["detail"]

def test_schedule_campaign_success(client, mock_db_session):
    mock_campaign = get_full_mock_campaign(CampaignStatus.READY_TO_SEND)
    mock_db_session.execute.return_value.scalars.return_value.first.return_value = mock_campaign
    
    future_date = datetime.now(timezone.utc) + timedelta(days=1)
    
    response = client.post(f"/api/v1/campaigns/{mock_campaign_id}/schedule", json={
        "scheduled_at": future_date.isoformat(),
        "timezone": "UTC",
        "frequency": "One Time",
        "target_channels": ["EMAIL"]
    })
    
    assert response.status_code == 200
    assert mock_campaign.status == CampaignStatus.SCHEDULED
    assert mock_campaign.scheduled_at is not None

def test_schedule_campaign_invalid_timezone(client, mock_db_session):
    mock_campaign = get_full_mock_campaign(CampaignStatus.READY_TO_SEND)
    mock_db_session.execute.return_value.scalars.return_value.first.return_value = mock_campaign
    
    future_date = datetime.now(timezone.utc) + timedelta(days=1)
    
    response = client.post(f"/api/v1/campaigns/{mock_campaign_id}/schedule", json={
        "scheduled_at": future_date.isoformat(),
        "timezone": "Invalid/Timezone",
        "target_channels": ["EMAIL"]
    })
    
    assert response.status_code == 400
    assert "Invalid timezone" in response.json()["detail"]

def test_schedule_campaign_missing_channels(client, mock_db_session):
    mock_campaign = get_full_mock_campaign(CampaignStatus.READY_TO_SEND)
    mock_db_session.execute.return_value.scalars.return_value.first.return_value = mock_campaign
    
    future_date = datetime.now(timezone.utc) + timedelta(days=1)
    
    response = client.post(f"/api/v1/campaigns/{mock_campaign_id}/schedule", json={
        "scheduled_at": future_date.isoformat(),
        "target_channels": []
    })
    
    assert response.status_code == 400
    assert "At least one channel" in response.json()["detail"]

def test_cancel_schedule_invalid_status(client, mock_db_session):
    mock_campaign = get_full_mock_campaign(CampaignStatus.READY_TO_SEND)
    mock_db_session.execute.return_value.scalars.return_value.first.return_value = mock_campaign
    
    response = client.post(f"/api/v1/campaigns/{mock_campaign_id}/cancel-schedule")
    
    assert response.status_code == 400
    assert "Only SCHEDULED" in response.json()["detail"]

def test_cancel_schedule_success(client, mock_db_session):
    mock_campaign = get_full_mock_campaign(CampaignStatus.SCHEDULED, scheduled_at=datetime.now(timezone.utc))
    mock_db_session.execute.return_value.scalars.return_value.first.return_value = mock_campaign
    
    response = client.post(f"/api/v1/campaigns/{mock_campaign_id}/cancel-schedule")
    
    assert response.status_code == 200
    assert mock_campaign.status == CampaignStatus.READY_TO_SEND
    assert mock_campaign.scheduled_at is None


# --- WORKER TESTS ---

@pytest.mark.anyio
@patch("backend.app.database.session.AsyncSessionLocal")
@patch("backend.app.worker_tasks.process_campaign_delivery")
async def test_check_scheduled_campaigns(mock_process, mock_session_local):
    mock_db = AsyncMock()
    mock_session_local.return_value.__aenter__.return_value = mock_db
    
    mock_campaign = Campaign(id=mock_campaign_id, status=CampaignStatus.SCHEDULED)
    mock_res = MagicMock()
    mock_res.scalars.return_value.all.return_value = [mock_campaign]
    mock_db.execute.return_value = mock_res
    
    await _check_scheduled_campaigns_async()
    
    assert mock_campaign.status == CampaignStatus.RUNNING
    mock_process.delay.assert_called_once_with(str(mock_campaign_id))
    mock_db.commit.assert_called()


@pytest.mark.anyio
@patch("backend.app.database.session.AsyncSessionLocal")
@patch("backend.app.worker_tasks.CHANNEL_SERVICES")
async def test_process_campaign_delivery_success(mock_services, mock_session_local):
    mock_db = AsyncMock()
    mock_session_local.return_value.__aenter__.return_value = mock_db
    
    mock_campaign = Campaign(
        id=mock_campaign_id, 
        status=CampaignStatus.RUNNING,
        target_channels=["EMAIL"],
        messages_sent=0,
        name="Test",
        original_text="Test Body"
    )
    mock_res = MagicMock()
    mock_res.scalars.return_value.first.side_effect = [mock_campaign, None]
    mock_db.execute.return_value = mock_res
    
    mock_email_service = MagicMock()
    mock_services.get.return_value = mock_email_service
    
    class DummyTask:
        max_retries = 3
    
    await _process_campaign_delivery_async(DummyTask(), str(mock_campaign_id))
    
    assert mock_email_service.send.called
    assert mock_campaign.status == CampaignStatus.COMPLETED
    assert mock_campaign.messages_sent == 1


@pytest.mark.anyio
@patch("backend.app.database.session.AsyncSessionLocal")
@patch("backend.app.worker_tasks.CHANNEL_SERVICES")
async def test_process_campaign_delivery_recurring(mock_services, mock_session_local):
    mock_db = AsyncMock()
    mock_session_local.return_value.__aenter__.return_value = mock_db
    
    mock_campaign = Campaign(
        id=mock_campaign_id, 
        status=CampaignStatus.RUNNING,
        target_channels=["EMAIL"],
        messages_sent=0,
        name="Test",
        original_text="Test Body",
        frequency="Daily",
        timezone="UTC",
        scheduled_at=datetime.utcnow()
    )
    mock_res = MagicMock()
    mock_res.scalars.return_value.first.side_effect = [mock_campaign, None]
    mock_db.execute.return_value = mock_res
    
    mock_email_service = MagicMock()
    mock_services.get.return_value = mock_email_service
    
    class DummyTask:
        max_retries = 3
    
    await _process_campaign_delivery_async(DummyTask(), str(mock_campaign_id))
    
    assert mock_email_service.send.called
    # For recurring, status should go back to SCHEDULED
    assert mock_campaign.status == CampaignStatus.SCHEDULED
    assert mock_campaign.messages_sent == 1
    # Check if scheduled_at was shifted to tomorrow
    assert mock_campaign.scheduled_at > datetime.utcnow()


@pytest.mark.anyio
@patch("backend.app.database.session.AsyncSessionLocal")
@patch("backend.app.worker_tasks.CHANNEL_SERVICES")
async def test_process_campaign_delivery_retry_flow(mock_services, mock_session_local):
    mock_db = AsyncMock()
    mock_session_local.return_value.__aenter__.return_value = mock_db
    
    mock_campaign = Campaign(
        id=mock_campaign_id, 
        status=CampaignStatus.RUNNING,
        target_channels=["SMS"],
        messages_sent=0,
        name="Test",
        original_text="Test Body"
    )
    
    mock_delivery = CommunicationDelivery(
        id=uuid4(),
        campaign_id=mock_campaign_id,
        channel="SMS",
        recipient="+919876543210",
        content="Test Body",
        status="PENDING",
        retry_count=0
    )
    mock_res = MagicMock()
    mock_res.scalars.return_value.first.side_effect = [mock_campaign, mock_delivery]
    mock_db.execute.return_value = mock_res
    
    mock_sms_service = MagicMock()
    mock_sms_service.send.side_effect = Exception("Network timeout")
    mock_services.get.return_value = mock_sms_service
    
    class DummyTask:
        max_retries = 3
        def retry(self, exc, countdown):
            return Exception("RETRY_THROWN")
            
    try:
        await _process_campaign_delivery_async(DummyTask(), str(mock_campaign_id))
    except Exception as e:
        assert str(e) == "RETRY_THROWN"
