import pytest
from unittest.mock import patch, MagicMock, AsyncMock
from fastapi.testclient import TestClient
from uuid import uuid4
import json

from backend.app.main import app
from backend.app.models.user import UserRole
from backend.app.models.campaign import Campaign, CampaignStatus
from backend.app.models.feedback import Feedback
from backend.app.database.session import get_db
from backend.app.auth.deps import get_current_user

mock_campaign_id = uuid4()
mock_user_id = uuid4()

def mock_get_current_admin_user():
    user = MagicMock()
    user.id = mock_user_id
    user.role = UserRole.ADMIN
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

@pytest.fixture
def mock_ai_sentiment():
    with patch("backend.app.api.v1.feedback.ai_service.analyze_sentiment", new_callable=AsyncMock) as mock_analyze:
        mock_analyze.return_value = {"sentiment": "Positive", "score": 0.95}
        yield mock_analyze

def test_submit_feedback_success(client, mock_db_session, mock_ai_sentiment):
    mock_campaign = Campaign(id=mock_campaign_id, status=CampaignStatus.ACTIVE)
    
    # Mock for async execute() for Campaign
    mock_result = MagicMock()
    mock_result.scalars.return_value.first.return_value = mock_campaign
    mock_db_session.execute.return_value = mock_result
    
    # Mock db.refresh to simulate auto-generated fields
    async def mock_refresh(obj):
        from datetime import datetime
        import uuid
        if hasattr(obj, 'id') and obj.id is None:
            obj.id = uuid.uuid4()
        if hasattr(obj, 'created_at') and obj.created_at is None:
            obj.created_at = datetime.utcnow()
        if hasattr(obj, 'updated_at') and obj.updated_at is None:
            obj.updated_at = datetime.utcnow()
    mock_db_session.refresh.side_effect = mock_refresh

    payload = {
        "campaign_id": str(mock_campaign_id),
        "feedback_text": "Great message!",
        "channel": "EMAIL",
        "language": "en"
    }

    response = client.post("/api/v1/feedback/", json=payload)
    
    assert response.status_code == 201
    data = response.json()
    assert data["feedback_text"] == "Great message!"
    assert data["channel"] == "EMAIL"
    
def test_get_overview(client, mock_db_session):
    # Mock total count
    mock_result_total = MagicMock()
    mock_result_total.scalar.return_value = 100
    
    # Mock sentiment counts
    mock_result_pos = MagicMock()
    mock_result_pos.scalar.return_value = 50
    
    mock_result_neu = MagicMock()
    mock_result_neu.scalar.return_value = 30
    
    mock_result_neg = MagicMock()
    mock_result_neg.scalar.return_value = 20
    
    # Configure execute to return different mock results based on call order
    mock_db_session.execute.side_effect = [mock_result_total, mock_result_pos, mock_result_neu, mock_result_neg]
    
    response = client.get("/api/v1/feedback/overview")
    
    assert response.status_code == 200
    data = response.json()
    assert data["total_feedback"] == 100
    assert data["positive_count"] == 50
    assert data["negative_count"] == 20

def test_get_trend(client, mock_db_session):
    mock_result = MagicMock()
    mock_result.scalars.return_value.all.return_value = []
    mock_db_session.execute.return_value = mock_result
    
    response = client.get("/api/v1/feedback/trend?days=7")
    
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 8  # 7 days + today

def test_get_feedback_list(client, mock_db_session):
    mock_result_total = MagicMock()
    mock_result_total.scalar.return_value = 0
    
    mock_result_items = MagicMock()
    mock_result_items.scalars.return_value.all.return_value = []
    
    mock_db_session.execute.side_effect = [mock_result_total, mock_result_items]
    
    response = client.get("/api/v1/feedback/")
    
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data

def test_export_feedback(client, mock_db_session):
    mock_result = MagicMock()
    mock_result.scalars.return_value.all.return_value = []
    mock_db_session.execute.return_value = mock_result
    
    response = client.get("/api/v1/feedback/export")
    
    assert response.status_code == 200
    assert response.headers["content-type"] == "text/csv; charset=utf-8"
