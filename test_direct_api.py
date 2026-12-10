import httpx
import asyncio

async def test_api():
    url = "http://localhost:8000/api/v1/ai/generate-content"
    headers = {
        "Authorization": "Bearer demo-jwt-token-infosys-mass-comm-admin-12345",
        "Content-Type": "application/json"
    }
    payload = {
      "campaign_type": "emergency_alert",
      "topic": "Flood warning",
      "audience": "Professionals",
      "tone": "formal",
      "language": "English"
    }
    
    print("Sending POST request to", url)
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(url, headers=headers, json=payload, timeout=30.0)
            
            print(f"HTTP Status: {response.status_code}")
            try:
                print(f"Response JSON: {response.json()}")
            except:
                print(f"Response Text: {response.text}")
    except Exception as e:
        print(f"Request failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_api())
