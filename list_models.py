import os
import sys

from backend.app.config.settings import settings
from google import genai

client = genai.Client(api_key=settings.GEMINI_API_KEY)
print("Listing models...")
try:
    for model in client.models.list():
        print(model.name)
except Exception as e:
    print(f"Error listing models: {e}")
