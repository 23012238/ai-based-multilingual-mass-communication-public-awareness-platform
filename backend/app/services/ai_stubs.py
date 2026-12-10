"""
AI Services Integration Interface & Prepared Stubs

This module defines clean, modular interfaces for AI-driven multilingual services:
1. OpenAI API Service (GPT-4 / Translation & Simplification)
2. IndicTrans2 Service (High-accuracy Indic languages machine translation)
3. HuggingFace Transformers Service (Local LLM / Translation models)

Featured Primary Indian Languages:
- English (en)
- Hindi (hi)
- Telugu (te)
- Tamil (ta)
- Malayalam (ml)
- Bengali (bn)
"""

from typing import List, Dict, Any
from backend.app.config.settings import settings

LANGUAGE_MAP = {
    "en": "English",
    "hi": "Hindi (हिंदी)",
    "te": "Telugu (తెలుగు)",
    "ta": "Tamil (தமிழ்)",
    "ml": "Malayalam (മലയാളം)",
    "bn": "Bengali (বাংলা)"
}

# Pre-baked accurate multi-lingual translations for the 6 primary languages
MOCK_TRANSLATION_DB = {
    "en": "Important Public Awareness Notice: Please strictly follow public health and safety guidelines.",
    "hi": "महत्वपूर्ण जन जागरूकता सूचना: कृपया सार्वजनिक स्वास्थ्य और सुरक्षा दिशानिर्देशों का पालन करें।",
    "te": "ముఖ్యమైన ప్రజా అవగాహన నివేదిక: దయచేసి ప్రజారోగ్య మరియు భద్రతా మార్గదర్శకాలను పాటించండి.",
    "ta": "முக்கிய பொது விழிப்புணர்வு அறிவிப்பு: தயவுசெய்து பொது சுகாதார வழிமுறைகளைப் பின்பற்றவும்.",
    "ml": "പ്രധാനപ്പെട്ട പൊതുജന ബോധവൽക്കരണ അറിയിപ്പ്: പൊതുജന ആരോഗ്യ സുരക്ഷാ നിർദ്ദേശങ്ങൾ പാലിക്കുക.",
    "bn": "গুরুত্বপূর্ণ জনসচেতনতামূলক বিজ্ঞপ্তি: অনুগ্রহ করে জনস্বাস্থ্য ও নিরাপত্তা নির্দেশিকা মেনে চলুন।"
}


class OpenAIServiceStub:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or settings.OPENAI_API_KEY
        self.provider_name = "OpenAI GPT-4 Multilingual"

    async def translate_text(self, text: str, source_lang: str, target_lang: str) -> Dict[str, Any]:
        translated = MOCK_TRANSLATION_DB.get(target_lang, f"[{target_lang.upper()} Translation]: {text}")
        return {
            "translated_text": translated,
            "confidence_score": 0.99,
            "provider": self.provider_name,
            "status": "STUB_SUCCESS"
        }


class IndicTrans2ServiceStub:
    def __init__(self, service_url: str = None):
        self.service_url = service_url or settings.INDICTRANS2_SERVICE_URL
        self.provider_name = "AI4Bharat IndicTrans2"

    async def translate_text(self, text: str, source_lang: str, target_lang: str) -> Dict[str, Any]:
        translated = MOCK_TRANSLATION_DB.get(target_lang, f"[{target_lang.upper()} IndicTrans2]: {text}")
        return {
            "translated_text": translated,
            "confidence_score": 0.97,
            "provider": self.provider_name,
            "status": "STUB_SUCCESS"
        }


class HuggingFaceServiceStub:
    def __init__(self, api_token: str = None):
        self.api_token = api_token or settings.HUGGINGFACE_API_TOKEN
        self.provider_name = "HuggingFace Opus-MT"

    async def translate_text(self, text: str, source_lang: str, target_lang: str) -> Dict[str, Any]:
        translated = MOCK_TRANSLATION_DB.get(target_lang, f"[{target_lang.upper()} HuggingFace]: {text}")
        return {
            "translated_text": translated,
            "confidence_score": 0.95,
            "provider": self.provider_name,
            "status": "STUB_SUCCESS"
        }


class AIMultilingualManager:
    def __init__(self):
        self.openai_stub = OpenAIServiceStub()
        self.indic_stub = IndicTrans2ServiceStub()
        self.hf_stub = HuggingFaceServiceStub()

    async def generate_multilingual_preview(
        self, text: str, source_lang: str, target_langs: List[str], provider: str = "STUB_SERVICE"
    ) -> List[Dict[str, Any]]:
        results = []
        for lang in target_langs:
            lang_name = LANGUAGE_MAP.get(lang, lang.upper())
            if provider == "OpenAI":
                res = await self.openai_stub.translate_text(text, source_lang, lang)
            elif provider == "IndicTrans2":
                res = await self.indic_stub.translate_text(text, source_lang, lang)
            elif provider == "HuggingFace":
                res = await self.hf_stub.translate_text(text, source_lang, lang)
            else:
                translated = MOCK_TRANSLATION_DB.get(lang, f"[{lang.upper()}] {text}")
                res = {
                    "translated_text": translated,
                    "confidence_score": 0.98,
                    "provider": "Enterprise AI Multilingual Hub"
                }

            results.append({
                "language": lang,
                "language_name": lang_name,
                "translated_text": res["translated_text"],
                "confidence_score": res["confidence_score"],
                "provider": res["provider"]
            })
        return results

ai_multilingual_manager = AIMultilingualManager()
