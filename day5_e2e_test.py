import requests
import json
import uuid
import sys
import os

BASE_URL = "http://127.0.0.1:8001/api/v1"
HEADERS = {
    "Authorization": "Bearer demo-jwt-token-infosys-mass-comm-admin-123",
    "Content-Type": "application/json"
}

def print_result(step_name, response):
    print(f"\n{'='*60}")
    print(f"STEP: {step_name}")
    print(f"{'='*60}")
    print(f"Status Code: {response.status_code}")
    try:
        data = response.json()
        print(json.dumps(data, indent=2))
        return data
    except:
        print(response.text)
        return None

def login():
    response = requests.post(f"{BASE_URL}/auth/login", data={"username": "admin@infosys.com", "password": "Password123!"}, timeout=600)
    if response.status_code == 200:
        token = response.json()["access_token"]
        HEADERS["Authorization"] = f"Bearer {token}"
        print("Logged in successfully.")
    else:
        print("Login failed, will use bypass token.")

def run_pipeline():
    print("STARTING FULL END-TO-END VERIFICATION PIPELINE (DAY 5)")
    login()

    # 1. Create a Campaign
    campaign_payload = {
        "title": "Flood Warning End-to-End Test",
        "category": "Emergency Alert",
        "description": "Flood warning for general public",
        "source_language": "en",
        "target_languages": ["te", "hi"],
        "target_channels": ["SMS", "WhatsApp"]
    }
    res = requests.post(f"{BASE_URL}/campaigns/", headers=HEADERS, json=campaign_payload, timeout=600)
    campaign_data = print_result("CREATE CAMPAIGN", res)
    if not campaign_data or res.status_code != 201:
        print("FAILED TO CREATE CAMPAIGN. ABORTING.")
        sys.exit(1)
        
    campaign_id = campaign_data["id"]

    # 2. Generate Content
    gen_payload = {
        "campaign_type": "Emergency Alert",
        "topic": "Heavy rainfall and flooding",
        "audience": "General Public",
        "tone": "Formal/Urgent",
        "language": "English"
    }
    res = requests.post(f"{BASE_URL}/ai/generate-content", headers=HEADERS, json=gen_payload, timeout=600)
    gen_data = print_result("AI CONTENT GENERATION & REVIEW", res)
    
    if not gen_data or res.status_code != 200:
        print("FAILED TO GENERATE CONTENT. ABORTING.")
        sys.exit(1)

    generated_text = gen_data["generated_content"]

    # 3. Personalize Content
    pers_payload = {
        "content": generated_text,
        "audience_segment": "Farmers in low-lying areas",
        "instructions": "Add specific instructions to protect livestock and harvest."
    }
    res = requests.post(f"{BASE_URL}/ai/personalize", headers=HEADERS, json=pers_payload, timeout=600)
    pers_data = print_result("AUDIENCE PERSONALIZATION", res)

    final_english_text = pers_data["personalized_content"] if pers_data and res.status_code == 200 else generated_text

    # 4. Human Review - Reject Case (Simulate)
    reject_payload = {
        "edited_text": final_english_text,
        "rejection_reason": "Tone not urgent enough in the first draft."
    }
    res = requests.post(f"{BASE_URL}/campaigns/{campaign_id}/content-review/reject", headers=HEADERS, json=reject_payload, timeout=600)
    print_result("HUMAN REVIEW - REJECT", res)

    # 5. Human Review - Approve Case
    approve_payload = {
        "edited_text": final_english_text
    }
    res = requests.post(f"{BASE_URL}/campaigns/{campaign_id}/content-review/approve", headers=HEADERS, json=approve_payload, timeout=600)
    approve_data = print_result("HUMAN REVIEW - APPROVE", res)
    
    if res.status_code != 200:
        print("FAILED TO APPROVE CAMPAIGN. ABORTING.")
        sys.exit(1)

    # 6. Multilingual Translation
    trans_payload = {
        "campaign_id": campaign_id,
        "content": final_english_text,
        "source_language": "en",
        "target_languages": ["te", "hi"] 
    }
    res = requests.post(f"{BASE_URL}/ai/translate", headers=HEADERS, json=trans_payload, timeout=600)
    trans_data = print_result("MULTILINGUAL TRANSLATION (5 Languages + Fallback)", res)

    if not trans_data or res.status_code != 200:
        print("FAILED TO TRANSLATE. ABORTING.")
        sys.exit(1)
        
    translations = trans_data.get("translations", {})
    fallbacks = trans_data.get("fallback_languages", [])
    
    print("\n--- Translation Verification ---")
    for lang, text in translations.items():
        is_different = (text != final_english_text)
        print(f"Language: {lang} | Translated: {is_different} | Fallback: {lang in fallbacks}")
        
    # 7. Compliance Check - FAIL Case
    comp_payload = {
        "campaign_id": campaign_id
    }
    res = requests.post(f"{BASE_URL}/ai/compliance-check", headers=HEADERS, json=comp_payload, timeout=600)
    comp_data = print_result("AI COMPLIANCE CHECK", res)

    # 8. Ready to Send
    res = requests.post(f"{BASE_URL}/campaigns/{campaign_id}/ready-to-send", headers=HEADERS, json={}, timeout=600)
    print_result("READY TO SEND ENFORCEMENT", res)

if __name__ == "__main__":
    run_pipeline()
