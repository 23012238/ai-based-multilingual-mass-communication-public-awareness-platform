import requests
import json
import sys

def test_real_server():
    url = "http://localhost:8000/api/v1/ai/generate-content"
    payload = {
        "campaign_type": "Emergency Alert",
        "topic": "Flood Warning",
        "audience": "General Public",
        "language": "English",
        "tone": "Urgent"
    }
    # To bypass auth, we might get a 401. Let's see. 
    # The endpoint has: current_user: User = Depends(require_permissions(Permission.GENERATE_AI_CONTENT))
    # We can't bypass auth easily from the outside. We would need to login first.
    
    # Login
    login_url = "http://localhost:8000/api/v1/auth/login"
    login_payload = {
        "username": "admin@infosys.com",
        "password": "admin123"
    }
    
    print("Logging in...")
    try:
        response = requests.post(login_url, data=login_payload)
        response.raise_for_status()
        token = response.json().get("access_token")
    except Exception as e:
        print(f"Login failed: {e}")
        if 'response' in locals():
            print(response.text)
        sys.exit(1)
        
    print(f"Got token, calling {url}...")
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    try:
        res = requests.post(url, json=payload, headers=headers)
        print(f"Status Code: {res.status_code}")
        print("Response Text:")
        print(res.text)
    except Exception as e:
        print(f"Request failed: {e}")

if __name__ == "__main__":
    test_real_server()
