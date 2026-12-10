import pytest
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.auth.deps import get_current_user
from backend.app.models.user import User, UserRole

client = TestClient(app)

def test_authorized_user():
    # Admin is authorized
    headers = {"Authorization": "Bearer demo-jwt-token-infosys-mass-comm-admin-123"}
    response = client.post("/api/v1/ai/generate-content", headers=headers, json={"campaign_type":"awareness", "topic":"test", "audience":"General", "language":"en"})
    print("Admin response:", response.json())
    assert response.status_code != 403, "Admin should not get 403"
