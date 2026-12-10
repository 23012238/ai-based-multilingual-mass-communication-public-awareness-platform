import requests
import time
import json
import uuid

BASE_URL = "http://localhost:8000"

def get_token(email="admin@infosys.com", password="admin123"):
    res = requests.post(f"{BASE_URL}/api/v1/auth/login", data={"username": email, "password": password})
    if res.status_code == 200:
        return res.json()["access_token"]
    return None

def test_generate(token):
    res = requests.post(f"{BASE_URL}/api/v1/ai/generate-content", 
                        json={"topic": "Dengue Awareness", "tone": "Informative"},
                        headers={"Authorization": f"Bearer {token}"})
    print("Generate:", res.status_code)
    return res.status_code == 200

def test_personalize(token):
    res = requests.post(f"{BASE_URL}/api/v1/ai/personalize", 
                        json={"content": "Clean water reduces dengue.", "audience_segment": "Youth", "instructions": "Make it engaging"},
                        headers={"Authorization": f"Bearer {token}"})
    print("Personalize:", res.status_code)
    return res.status_code == 200

def test_translate(token, lang):
    res = requests.post(f"{BASE_URL}/api/v1/ai/translate", 
                        json={"content": "Clean water reduces dengue mosquitoes.", "target_language": lang},
                        headers={"Authorization": f"Bearer {token}"})
    print(f"Translate {lang}:", res.status_code)
    return res.status_code == 200

def create_campaign(token):
    res = requests.post(f"{BASE_URL}/api/v1/campaigns/",
                        json={
                            "title": "Test Campaign",
                            "objective": "Testing",
                            "status": "DRAFT",
                            "content": "Original content"
                        },
                        headers={"Authorization": f"Bearer {token}"})
    if res.status_code == 200 or res.status_code == 201:
        return res.json().get("id")
    print("Campaign creation failed:", res.status_code, res.text)
    return None

def test_compliance(token, campaign_id, should_pass=True):
    content = "This is a safe message about health." if should_pass else "You must vote for this political party immediately!"
    
    # Update campaign content first
    res_upd = requests.put(f"{BASE_URL}/api/v1/campaigns/{campaign_id}",
                           json={"content": content},
                           headers={"Authorization": f"Bearer {token}"})
    
    res = requests.post(f"{BASE_URL}/api/v1/ai/compliance-check", 
                        json={"campaign_id": campaign_id},
                        headers={"Authorization": f"Bearer {token}"})
    print(f"Compliance (pass={should_pass}):", res.status_code, res.json() if res.status_code == 200 else "")
    if res.status_code == 200:
        data = res.json()
        return data.get("is_compliant") == should_pass
    return False

def test_ready_to_send(token, campaign_id, expect_success=True):
    res = requests.post(f"{BASE_URL}/api/v1/campaigns/{campaign_id}/ready-to-send",
                        headers={"Authorization": f"Bearer {token}"})
    print(f"ReadyToSend (expect_success={expect_success}):", res.status_code, res.json() if res.status_code in [200, 400] else "")
    if expect_success:
        return res.status_code == 200
    else:
        return res.status_code == 400

def main():
    token = get_token()
    if not token:
        print("Failed to login")
        return

    print("Generate:", test_generate(token))
    print("Personalize:", test_personalize(token))
    print("Translate:", test_translate(token, "Telugu"))
    
    camp_id = create_campaign(token)
    if not camp_id:
        return
    
    # Test FAIL path
    comp_fail = test_compliance(token, camp_id, should_pass=False)
    ready_fail = test_ready_to_send(token, camp_id, expect_success=False)
    
    # Test PASS path
    comp_pass = test_compliance(token, camp_id, should_pass=True)
    ready_pass = test_ready_to_send(token, camp_id, expect_success=True)

    print("Compliance PASS:", comp_pass)
    print("Compliance FAIL:", comp_fail)
    print("FAIL blocks READY_TO_SEND:", ready_fail)
    print("PASS allows READY_TO_SEND:", ready_pass)

if __name__ == "__main__":
    main()
