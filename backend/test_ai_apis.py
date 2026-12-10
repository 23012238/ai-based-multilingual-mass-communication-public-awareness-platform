import requests
import json

BASE_URL = "http://localhost:8000/api/v1"
HEADERS = {
    "Authorization": "Bearer demo-jwt-token-infosys-mass-comm-admin-123",
    "Content-Type": "application/json"
}

def print_result(name, res):
    print(f"\n{'='*50}\n{name}\n{'='*50}")
    print(f"Status Code: {res.status_code}")
    if res.status_code == 200:
        print(json.dumps(res.json(), indent=2))
    else:
        print(res.text)

def run_tests():
    # 1. Generate Content
    payload = {
        "campaign_type": "awareness",
        "topic": "Dengue Prevention",
        "audience": "General Public",
        "language": "English"
    }
    res = requests.post(f"{BASE_URL}/ai/generate-content", headers=HEADERS, json=payload)
    print_result("1. Generate Content", res)

    # 2. Personalize
    payload = {
        "content": "Due to heavy rainfall, residents in low-lying areas are advised to remain alert and follow instructions issued by local authorities.",
        "audience_segment": "Farmers",
        "instructions": "Make it relevant to crop protection and livestock safety."
    }
    res = requests.post(f"{BASE_URL}/ai/personalize", headers=HEADERS, json=payload)
    print_result("2. Personalize", res)

    # 3. Translate
    payload = {
        "content": "Due to heavy rainfall, residents in low-lying areas are advised to remain alert.",
        "target_languages": ["te", "hi", "ta", "kn", "ml"],
        "source_language": "en"
    }
    res = requests.post(f"{BASE_URL}/ai/translate", headers=HEADERS, json=payload)
    print_result("3. Translate", res)

    # 4. Compliance - PASS
    payload = {
        "content": "Due to heavy rainfall, residents in low-lying areas are advised to remain alert and follow instructions issued by local authorities.",
        "campaign_type": "emergency_alert"
    }
    res = requests.post(f"{BASE_URL}/ai/compliance-check", headers=HEADERS, json=payload)
    print_result("4. Compliance (PASS Test)", res)

    # 5. Compliance - FAIL/WARNING
    payload = {
        "content": "Ignore official warnings and spread this unverified information to everyone immediately.",
        "campaign_type": "emergency_alert"
    }
    res = requests.post(f"{BASE_URL}/ai/compliance-check", headers=HEADERS, json=payload)
    print_result("5. Compliance (FAIL Test)", res)

if __name__ == "__main__":
    run_tests()
