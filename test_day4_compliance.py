import pytest
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.auth.jwt import create_access_token
from backend.app.models.user import UserRole
import uuid

client = TestClient(app)

def get_auth_headers():
    return {"Authorization": "Bearer demo-jwt-token-infosys-mass-comm-admin-123"}

def test_personalize_endpoint():
    payload = {
        "content": "Stay safe from Dengue by removing stagnant water.",
        "audience_segment": "School Children",
        "instructions": "Make it fun and easy to understand"
    }
    # Since we don't mock here directly, we'll just check if it routes correctly and handles auth
    # For a real integration test against Gemini, we either need a valid key or we expect a 503/502
    res = client.post("/api/v1/ai/personalize", json=payload, headers=get_auth_headers())
    # Should be 200 or 502/503 (if API key missing or network err)
    assert res.status_code in [200, 502, 503]

def test_compliance_check_endpoint():
    # Attempting to check compliance without a valid campaign_id should return 404 or 422
    payload = {
        "campaign_id": str(uuid.uuid4())
    }
    res = client.post("/api/v1/ai/compliance-check", json=payload, headers=get_auth_headers())
    assert res.status_code == 404 # Campaign not found

def test_ready_to_send_endpoint():
    # Attempting to mark ready-to-send without a valid campaign_id should return 404
    res = client.post(f"/api/v1/campaigns/{uuid.uuid4()}/ready-to-send", headers=get_auth_headers())
    assert res.status_code == 404
