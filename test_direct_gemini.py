import os
import sys
import traceback
import importlib.metadata

try:
    from backend.app.config.settings import settings
except ImportError:
    print("Failed to import settings")
    sys.exit(1)

def check_env():
    print("--- 2. VERIFY GEMINI_API_KEY ---")
    key = settings.GEMINI_API_KEY
    if not key or key == "YOUR_ACTUAL_GEMINI_API_KEY":
        print("configured: NO")
    else:
        print("configured: YES")
        print(f"key length: {len(key)}")
        if len(key) > 4:
            print(f"masked: {key[:2]}...{key[-2:]}")

def check_sdk():
    print("\n--- 3. VERIFY GEMINI SDK ---")
    packages = ["google-genai", "google-generativeai"]
    for pkg in packages:
        try:
            version = importlib.metadata.version(pkg)
            print(f"{pkg} installed version: {version}")
        except importlib.metadata.PackageNotFoundError:
            print(f"{pkg} NOT installed")

def test_direct_gemini():
    print("\n--- 4. TEST GEMINI DIRECTLY ---")
    try:
        # Check which SDK is used in ai_service
        from backend.app.services.ai_service import ai_service
        from google import genai
        
        print("Initializing genai.Client directly...")
        client = genai.Client(api_key=settings.GEMINI_API_KEY)
        
        model_name = 'gemini-3.5-flash'
        print(f"Testing model: {model_name}")
        
        response = client.models.generate_content(
            model=model_name,
            contents="Write one short flood warning."
        )
        print(f"Response success! Text: {response.text[:50]}...")
    except Exception as e:
        print("GEMINI DIRECT TEST FAILED:")
        traceback.print_exc()

if __name__ == "__main__":
    check_env()
    check_sdk()
    test_direct_gemini()
