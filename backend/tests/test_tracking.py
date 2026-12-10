import pytest
from unittest.mock import patch, MagicMock, AsyncMock
from fastapi.testclient import TestClient
from uuid import uuid4

from backend.app.main import app
from backend.app.database.session import get_db
from backend.app.utils.tracking import generate_open_token, generate_click_token

@pytest.fixture
def mock_db_session():
    db = AsyncMock()
    
    mock_result = MagicMock()
    # When tracking click/open, it fetches the delivery
    # Instead of side_effect array which breaks when test order changes,
    # let's just make it return mock_delivery always or None if we want.
    # For now, returning mock_delivery is fine because existing_event being mock_delivery
    # would skip insertion, but wait...
    mock_delivery = MagicMock()
    mock_delivery.id = uuid4()
    mock_delivery.campaign_id = uuid4()
    mock_delivery.recipient = "test@example.com"
    mock_delivery.channel = "EMAIL"
    
    def mock_first():
        # A simple hack: return None if it's looking for existing event (this is hard without checking stmt)
        # We can just reset the mock before each test if we need to.
        return mock_delivery
    
    # We will use a side_effect function on execute instead
    def mock_execute(stmt):
        mock_res = MagicMock()
        mock_scalars = MagicMock()
        stmt_str = str(stmt).lower()
        if "communication_engagements" in stmt_str and "event_type =" in stmt_str:
            mock_scalars.first.return_value = None
        else:
            mock_scalars.first.return_value = mock_delivery
        mock_res.scalars.return_value = mock_scalars
        return mock_res

    db.execute.side_effect = mock_execute
    
    return db

@pytest.fixture
def client(mock_db_session):
    app.dependency_overrides[get_db] = lambda: mock_db_session
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()

def test_track_open_success(client, mock_db_session):
    delivery_id = str(uuid4())
    token = generate_open_token(delivery_id)
    
    response = client.get(f"/api/v1/tracking/open/{token}")
    
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/gif"
    
    # Verify add and commit were called on the db session
    # (Since it found the mock delivery, it should have added an engagement)
    assert mock_db_session.add.called
    assert mock_db_session.commit.called

def test_track_click_success(client, mock_db_session):
    delivery_id = str(uuid4())
    target_url = "https://example.com"
    token = generate_click_token(delivery_id, target_url)
    
    response = client.get(f"/api/v1/tracking/click/{token}", follow_redirects=False)
    
    print("Response status:", response.status_code)
    print("Response headers:", response.headers)
    print("DB add mock calls:", mock_db_session.add.mock_calls)
    
    assert response.status_code in (307, 302)
    assert response.headers["location"] == target_url
    
    assert mock_db_session.add.called
    assert mock_db_session.commit.called

def test_invalid_token(client):
    response_open = client.get("/api/v1/tracking/open/invalid_token")
    response_click = client.get("/api/v1/tracking/click/invalid_token")
    
    # Open returns 200 pixel anyway
    assert response_open.status_code == 200
    assert response_open.headers["content-type"] == "image/gif"
    
    # Click returns 400
    assert response_click.status_code == 400
