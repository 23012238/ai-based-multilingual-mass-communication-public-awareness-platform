import pytest
from unittest.mock import MagicMock, AsyncMock, patch
from fastapi.testclient import TestClient
from backend.app.main import app

# We need a client to test routes. We assume auth can be bypassed or mocked, or we can use the test client directly if we mock dependencies.
# Wait, the auth dependency require_permissions requires a valid user. We should override it.
from backend.app.auth.rbac import Permission
from backend.app.auth.deps import get_current_user

# We will use the admin token for all ai logic tests to bypass RBAC securely
auth_headers = {"Authorization": "Bearer demo-jwt-token-infosys-mass-comm-admin-123"}

# Clear any lingering overrides from other tests
app.dependency_overrides.clear()

client = TestClient(app)

@pytest.fixture
def mock_genai_client():
    with patch("backend.app.services.ai_service.ai_service.client") as mock_client:
        yield mock_client

def test_generate_content_success(mock_genai_client):
    # Setup mock for first call (generation) and second call (review)
    mock_response = MagicMock()
    mock_response.text = '{"generated_content": "This is a mock generated awareness campaign about Dengue.", "review": {"sentiment": "Positive", "tone": "Educational", "tone_score": 0.95, "issues": [], "suggestions": [], "status": "PASS"}}'
    
    mock_genai_client.aio.models.generate_content = AsyncMock(return_value=mock_response)

    payload = {
        "campaign_type": "awareness",
        "topic": "Dengue Prevention",
        "audience": "General Public",
        "language": "English"
    }

    response = client.post("/api/v1/ai/generate-content", headers=auth_headers, json=payload)
    
    assert response.status_code == 200
    data = response.json()
    assert data["campaign_type"] == "awareness"
    assert data["audience"] == "General Public"
    assert data["tone"] == "Friendly, educational, and engaging" # the default tone
    assert data["generated_content"] == "This is a mock generated awareness campaign about Dengue."
    assert "review" in data
    
    review = data["review"]
    assert review["sentiment"] == "Positive"
    assert review["tone"] == "Educational"
    assert review["status"] == "PASS"

def test_generate_content_invalid_review_json(mock_genai_client):
    mock_response = MagicMock()
    mock_response.text = 'Invalid JSON response from Gemini'
    mock_genai_client.aio.models.generate_content = AsyncMock(return_value=mock_response)

    payload = {
        "campaign_type": "emergency_alert",
        "topic": "Cyclone",
        "audience": "General Public",
        "tone": "Urgent",
        "language": "English"
    }

    response = client.post("/api/v1/ai/generate-content", headers=auth_headers, json=payload)
    assert response.status_code == 200
    data = response.json()
    
    # Check fallback review data
    review = data["review"]
    assert review["sentiment"] == "Unknown"
    assert review["status"] == "WARNING"

def test_generate_content_empty_topic():
    # pydantic validation should fail if topic is empty or missing
    payload = {
        "campaign_type": "awareness",
        "audience": "General Public"
    }
    response = client.post("/api/v1/ai/generate-content", headers=auth_headers, json=payload)
    assert response.status_code == 422 # Unprocessable Entity

def test_preview_translation_success():
    with patch("backend.app.services.translation_service.TranslationService.translate", new_callable=AsyncMock) as mock_translate:
        # Mock successful translation
        mock_translate.return_value = ({"hi": "हिंदी अनुवाद", "te": "తెలుగు అనువాదం"}, [])
        
        payload = {
            "text": "Hello",
            "source_language": "en",
            "target_languages": ["hi", "te"]
        }
        
        response = client.post("/api/v1/ai/preview-translation", headers=auth_headers, json=payload)
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["translations"]) == 2
        assert data["translations"][0]["language"] == "hi"
        assert data["translations"][0]["translated_text"] == "हिंदी अनुवाद"
        assert data["translations"][0]["provider"] == "Gemini (Real)"
        assert data["translations"][1]["language"] == "te"
        assert data["translations"][1]["translated_text"] == "తెలుగు అనువాదం"

def test_preview_translation_api_failure():
    with patch("backend.app.services.translation_service.TranslationService.translate", new_callable=AsyncMock) as mock_translate:
        # Mock API failure
        mock_translate.side_effect = RuntimeError("Translation API returned 429: Quota Exceeded")
        
        payload = {
            "text": "Hello",
            "source_language": "en",
            "target_languages": ["hi", "te"]
        }
        
        response = client.post("/api/v1/ai/preview-translation", headers=auth_headers, json=payload)
        
        assert response.status_code == 400
        assert "Quota Exceeded" in response.json()["detail"]

def test_preview_translation_missing_key():
    with patch("backend.app.services.translation_service.TranslationService.translate", new_callable=AsyncMock) as mock_translate:
        # Mock Missing Key failure
        mock_translate.side_effect = ValueError("Translation provider is missing configuration.")
        
        payload = {
            "text": "Hello",
            "source_language": "en",
            "target_languages": ["hi", "te"]
        }
        
        response = client.post("/api/v1/ai/preview-translation", headers=auth_headers, json=payload)
        
        assert response.status_code == 400
        assert "missing configuration" in response.json()["detail"]

def test_preview_translation_fallback():
    with patch("backend.app.services.translation_service.TranslationService.translate", new_callable=AsyncMock) as mock_translate:
        # Mock Fallback due to unsupported language or logic failure but not catastrophic
        mock_translate.return_value = ({"xyz": "Hello"}, ["xyz"])
        
        payload = {
            "text": "Hello",
            "source_language": "en",
            "target_languages": ["xyz"]
        }
        
        response = client.post("/api/v1/ai/preview-translation", headers=auth_headers, json=payload)
        
        assert response.status_code == 200
        data = response.json()
        assert data["translations"][0]["provider"] == "Fallback"
        assert data["translations"][0]["translated_text"] == "Hello"
