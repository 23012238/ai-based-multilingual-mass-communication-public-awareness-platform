import pytest
from unittest.mock import patch, MagicMock, AsyncMock
from fastapi.testclient import TestClient
from uuid import uuid4
from sqlalchemy.orm import Session

from backend.app.main import app
from backend.app.models.user import UserRole
from backend.app.database.session import get_db
from backend.app.auth.deps import get_current_user
from backend.app.models.communication import CommunicationDelivery

mock_user_id = uuid4()

def mock_get_current_admin_user():
    user = MagicMock()
    user.id = mock_user_id
    user.role = UserRole.ADMIN
    return user

@pytest.fixture
def mock_db_session():
    db = AsyncMock()
    db.execute = AsyncMock()
    
    mock_result = MagicMock()
    mock_scalars = MagicMock()
    mock_scalars.all.return_value = []
    mock_result.scalars.return_value = mock_scalars
    
    # Mock scalar_one_or_none for count
    mock_result.scalar_one_or_none.return_value = 0
    
    # Mock all for summary
    mock_result.all.return_value = [("SENT", 5), ("FAILED", 2), ("PENDING", 1), ("RETRYING", 1)]
    
    db.execute.return_value = mock_result
    return db

@pytest.fixture
def client(mock_db_session):
    app.dependency_overrides[get_db] = lambda: mock_db_session
    app.dependency_overrides[get_current_user] = mock_get_current_admin_user
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()

def test_get_deliveries_unauthorized(client):
    app.dependency_overrides.pop(get_current_user, None)
    response = client.get("/api/v1/deliveries")
    assert response.status_code == 401

def test_get_deliveries_authorized(client, mock_db_session):
    response = client.get("/api/v1/deliveries")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data

def test_get_deliveries_summary(client, mock_db_session):
    response = client.get("/api/v1/deliveries/summary")
    assert response.status_code == 200
    data = response.json()
    assert "total" in data
    assert data["total"] == 9
    assert data["delivered"] == 5
    assert data["failed"] == 2
    assert data["pending"] == 1
    assert data["retrying"] == 1

def test_get_campaign_deliveries(client, mock_db_session):
    campaign_id = str(uuid4())
    response = client.get(f"/api/v1/deliveries/campaigns/{campaign_id}/deliveries")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data
