import asyncio
import sys
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.auth.deps import get_current_user
from backend.app.models.user import User, UserRole
from uuid import uuid4

def mock_get_current_admin_user():
    user = User(
        id=uuid4(),
        email="admin@example.com",
        full_name="Admin User",
        role=UserRole.ADMIN,
        is_active=True
    )
    return user

app.dependency_overrides[get_current_user] = mock_get_current_admin_user

def test_api():
    client = TestClient(app)
    payload = {
        "campaign_type": "Emergency Alert",
        "topic": "Flood Warning",
        "audience": "General Public",
        "language": "English",
        "tone": "Urgent"
    }
    print(f"Testing POST /api/v1/ai/generate-content with payload: {payload}")
    response = client.post("/api/v1/ai/generate-content", json=payload)
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        print("Success! Generated Content:")
        print(response.json())
        sys.exit(0)
    else:
        print("Failed! Response:")
        print(response.text)
        sys.exit(1)

if __name__ == "__main__":
    test_api()
