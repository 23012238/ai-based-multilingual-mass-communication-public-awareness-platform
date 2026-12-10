import pytest
from unittest.mock import patch, MagicMock, AsyncMock
from fastapi.testclient import TestClient
from uuid import uuid4

from backend.app.main import app
from backend.app.database.session import get_db
from backend.app.models.campaign import Campaign
from backend.app.models.communication import CommunicationDelivery
from backend.app.models.feedback import Feedback
from backend.app.utils.tracking import generate_feedback_token

@pytest.fixture
def mock_db_session():
    db = AsyncMock()
    # default mock setup
    return db

@pytest.fixture
def client(mock_db_session):
    app.dependency_overrides[get_db] = lambda: mock_db_session
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()

def test_quick_feedback_positive(client, mock_db_session):
    delivery_id = uuid4()
    token = generate_feedback_token(str(delivery_id))
    
    # Mock finding the delivery
    mock_delivery = CommunicationDelivery(id=delivery_id, campaign_id=uuid4(), channel="EMAIL", recipient="test@infosys.com")
    
    # First execute for delivery, second for checking existing feedback
    mock_result_del = MagicMock()
    mock_result_del.scalars.return_value.first.return_value = mock_delivery
    
    mock_result_fb = MagicMock()
    mock_result_fb.scalars.return_value.first.return_value = None
    
    mock_db_session.execute.side_effect = [mock_result_del, mock_result_fb]
    
    response = client.get(f"/api/v1/engagement/feedback/{token}?sentiment=positive")
    
    assert response.status_code == 200
    assert "Thank you for your feedback!" in response.text
    
    # Ensure feedback was added
    assert mock_db_session.add.called
    added_fb = mock_db_session.add.call_args[0][0]
    assert added_fb.sentiment == "Positive"
    assert added_fb.sentiment_score == 1.0

def test_quick_feedback_invalid_token(client):
    response = client.get("/api/v1/engagement/feedback/invalid-token?sentiment=positive")
    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid tracking token"

def test_quick_feedback_duplicate(client, mock_db_session):
    delivery_id = uuid4()
    token = generate_feedback_token(str(delivery_id))
    
    mock_delivery = CommunicationDelivery(id=delivery_id, campaign_id=uuid4(), channel="EMAIL", recipient="test@infosys.com")
    mock_existing_fb = Feedback(id=uuid4(), delivery_id=delivery_id, sentiment="Positive")
    
    mock_result_del = MagicMock()
    mock_result_del.scalars.return_value.first.return_value = mock_delivery
    
    mock_result_fb = MagicMock()
    mock_result_fb.scalars.return_value.first.return_value = mock_existing_fb
    
    mock_db_session.execute.side_effect = [mock_result_del, mock_result_fb]
    
    response = client.get(f"/api/v1/engagement/feedback/{token}?sentiment=positive")
    
    assert response.status_code == 200
    assert "Feedback Already Received" in response.text

@patch("backend.app.api.v1.engagement.ai_service.analyze_sentiment", new_callable=AsyncMock)
def test_written_feedback(mock_analyze, client, mock_db_session):
    mock_analyze.return_value = {"sentiment": "Negative", "score": 0.1, "language": "en"}
    
    delivery_id = uuid4()
    token = generate_feedback_token(str(delivery_id))
    
    mock_delivery = CommunicationDelivery(id=delivery_id, campaign_id=uuid4(), channel="EMAIL", recipient="test@infosys.com")
    
    mock_result_del = MagicMock()
    mock_result_del.scalars.return_value.first.return_value = mock_delivery
    
    mock_result_fb = MagicMock()
    mock_result_fb.scalars.return_value.first.return_value = None
    
    mock_db_session.execute.side_effect = [mock_result_del, mock_result_fb]
    
    response = client.post("/api/v1/engagement/feedback", json={
        "token": token,
        "sentiment": "Neutral",
        "feedback_text": "I really hated this email!"
    })
    
    assert response.status_code == 200
    assert response.json()["status"] == "success"
    
    assert mock_db_session.add.called
    added_fb = mock_db_session.add.call_args[0][0]
    assert added_fb.sentiment == "Negative"
    assert added_fb.feedback_text == "I really hated this email!"

@patch("backend.app.api.v1.engagement.ai_service.analyze_sentiment", new_callable=AsyncMock)
def test_written_feedback_on_top_of_quick(mock_analyze, client, mock_db_session):
    mock_analyze.return_value = {"sentiment": "Positive", "score": 0.9, "language": "en"}
    
    delivery_id = uuid4()
    token = generate_feedback_token(str(delivery_id))
    
    mock_delivery = CommunicationDelivery(id=delivery_id, campaign_id=uuid4(), channel="EMAIL", recipient="test@infosys.com")
    mock_existing_fb = Feedback(id=uuid4(), delivery_id=delivery_id, sentiment="Neutral", feedback_text="")
    
    mock_result_del = MagicMock()
    mock_result_del.scalars.return_value.first.return_value = mock_delivery
    
    mock_result_fb = MagicMock()
    mock_result_fb.scalars.return_value.first.return_value = mock_existing_fb
    
    mock_db_session.execute.side_effect = [mock_result_del, mock_result_fb]
    
    response = client.post("/api/v1/engagement/feedback", json={
        "token": token,
        "sentiment": "Positive",
        "feedback_text": "Great stuff"
    })
    
    assert response.status_code == 200
    assert mock_existing_fb.feedback_text == "Great stuff"
    assert mock_existing_fb.sentiment == "Positive"
