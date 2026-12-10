import pytest
from unittest.mock import patch, MagicMock, AsyncMock
from fastapi.testclient import TestClient
from uuid import uuid4
import json

from backend.app.main import app
from backend.app.database.session import get_db
from backend.app.utils.tracking import generate_open_token

@pytest.fixture
def mock_db_session():
    db = AsyncMock()
    
    mock_result = MagicMock()
    mock_scalars = MagicMock()
    
    # Setup mock for first()
    mock_delivery = MagicMock()
    mock_delivery.id = uuid4()
    mock_delivery.campaign_id = uuid4()
    mock_delivery.recipient = "test@example.com"
    mock_delivery.channel = "EMAIL"
    
    mock_scalars.first.return_value = mock_delivery
    mock_result.scalars.return_value = mock_scalars
    
    db.execute.return_value = mock_result
    return db

@pytest.fixture
def client(mock_db_session):
    # Mocking get_db
    app.dependency_overrides[get_db] = lambda: mock_db_session
    # Mocking auth
    from backend.app.auth.deps import get_current_user
    from backend.app.models.user import User
    
    mock_user = User(id=uuid4(), email="admin@example.com", role="ADMIN", is_active=True)
    app.dependency_overrides[get_current_user] = lambda: mock_user
    
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()

def test_track_response_success(client, mock_db_session):
    delivery_id = str(uuid4())
    token = generate_open_token(delivery_id)
    
    payload = {
        "tracking_token": token,
        "response_content": "I am interested",
        "channel": "EMAIL"
    }
    
    response = client.post("/api/v1/engagement/response", json=payload)
    
    assert response.status_code == 200
    assert response.json()["status"] == "success"
    
    assert mock_db_session.add.called
    assert mock_db_session.commit.called
    
    # Check what was added
    args, _ = mock_db_session.add.call_args
    engagement = args[0]
    assert engagement.event_type == "RESPONSE"
    assert engagement.response_content == "I am interested"

def test_track_participation_success(client, mock_db_session):
    delivery_id = str(uuid4())
    token = generate_open_token(delivery_id)
    
    payload = {
        "tracking_token": token,
        "participation_type": "SURVEY_SUBMIT",
        "metadata_info": {"score": 5}
    }
    
    response = client.post("/api/v1/engagement/participation", json=payload)
    
    assert response.status_code == 200
    assert response.json()["status"] == "success"
    
    assert mock_db_session.add.called
    assert mock_db_session.commit.called
    
    args, _ = mock_db_session.add.call_args
    engagement = args[0]
    assert engagement.event_type == "PARTICIPATION"
    assert engagement.participation_type == "SURVEY_SUBMIT"
    assert "score" in engagement.metadata_info

def test_track_invalid_token(client):
    payload = {
        "tracking_token": "invalid_token_xyz",
        "response_content": "Hello",
        "channel": "EMAIL"
    }
    
    response = client.post("/api/v1/engagement/response", json=payload)
    assert response.status_code == 400

def test_track_participation_invalid_token(client):
    payload = {
        "tracking_token": "invalid_token_xyz",
        "participation_type": "SUBMIT",
    }
    
    response = client.post("/api/v1/engagement/participation", json=payload)
    assert response.status_code == 400

def test_track_interest_success(client, mock_db_session):
    delivery_id = str(uuid4())
    from backend.app.utils.tracking import generate_interest_token
    token = generate_interest_token(delivery_id, True)
    
    response = client.get(f"/api/v1/engagement/interest?token={token}", follow_redirects=False)
    
    assert response.status_code == 307
    assert "status=success" in response.headers["location"]
    assert "type=interested" in response.headers["location"]
    
    assert mock_db_session.add.called
    assert mock_db_session.commit.called
    
    args, _ = mock_db_session.add.call_args
    engagement = args[0]
    assert engagement.event_type == "INTERESTED"

def test_track_not_interested_success(client, mock_db_session):
    delivery_id = str(uuid4())
    from backend.app.utils.tracking import generate_interest_token
    token = generate_interest_token(delivery_id, False)
    
    response = client.get(f"/api/v1/engagement/not-interested?token={token}", follow_redirects=False)
    
    assert response.status_code == 307
    assert "status=success" in response.headers["location"]
    assert "type=not_interested" in response.headers["location"]
    
    assert mock_db_session.add.called
    assert mock_db_session.commit.called
    
    args, _ = mock_db_session.add.call_args
    engagement = args[0]
    assert engagement.event_type == "NOT_INTERESTED"

def test_track_interest_invalid_token(client):
    response = client.get("/api/v1/engagement/interest?token=invalid_token", follow_redirects=False)
    assert response.status_code == 307
    assert "status=invalid" in response.headers["location"]

