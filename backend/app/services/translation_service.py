import logging
import httpx
from typing import List, Dict, Any, Tuple
import asyncio
from backend.app.config.settings import settings
from google import genai
from google.genai import types

logger = logging.getLogger(__name__)

class TranslationService:
    def __init__(self):
        self.provider = getattr(settings, "TRANSLATION_PROVIDER", "indictrans2")
        self.service_url = getattr(settings, "TRANSLATION_SERVICE_URL", "")
        self.api_key = getattr(settings, "TRANSLATION_API_KEY", "")
        
        # Supported languages mapping (Language name to language code)
        self.supported_languages = {
            "English": "en",
            "Telugu": "te",
            "Hindi": "hi",
            "Tamil": "ta",
            "Kannada": "kn",
            "Malayalam": "ml",
            "Bengali": "bn",
            "Marathi": "mr"
        }
        
    def get_supported_codes(self) -> List[str]:
        return list(self.supported_languages.values())

    async def translate(self, text: str, source_lang: str, target_langs: List[str]) -> Tuple[Dict[str, str], List[str]]:
        """
        Translates text to multiple target languages using the configured external translation API.
        Returns:
            - Dict of {lang_code: translated_text}
            - List of fallback_languages (lang codes where translation failed/unsupported)
        """
        translations = {}
        fallback_languages = []

        if not text:
            return {}, target_langs

        if not self.service_url or not self.service_url.startswith("http"):
            logger.warning("Real translation service URL not configured. Falling back to Gemini for real translation.")
            return await self._translate_with_gemini(text, source_lang, target_langs)

        # Call real external translation service (AI4Bharat / Bhashini compatible API)
        async with httpx.AsyncClient() as client:
            headers = {"Content-Type": "application/json"}
            if self.api_key:
                headers["Authorization"] = f"Bearer {self.api_key}"

            for lang in target_langs:
                if lang not in self.get_supported_codes() or lang == source_lang:
                    # Unsupported language or same as source -> fallback to English
                    translations[lang] = text
                    fallback_languages.append(lang)
                    continue

                try:
                    payload = {
                        "text": text,
                        "source_language": source_lang,
                        "target_language": lang
                    }
                    
                    response = await client.post(
                        self.service_url,
                        json=payload,
                        headers=headers,
                        timeout=30.0
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        translated = data.get("translated_text")
                        if translated:
                            translations[lang] = translated
                        else:
                            translations[lang] = text
                            fallback_languages.append(lang)
                    else:
                        logger.error(f"Translation API returned {response.status_code} for {lang}.")
                        raise RuntimeError(f"Translation API returned {response.status_code}: {response.text}")
                        
                except httpx.RequestError as e:
                    logger.error(f"Translation API exception for {lang}: {e}.")
                    raise RuntimeError(f"Translation service connection failed: {str(e)}")

        return translations, fallback_languages

    async def _translate_with_gemini(self, text: str, source_lang: str, target_langs: List[str]) -> Tuple[Dict[str, str], List[str]]:
        translations = {}
        fallback_languages = []
        
        # Reverse mapping for language codes to names
        code_to_name = {v: k for k, v in self.supported_languages.items()}
        
        gemini_api_key = getattr(settings, "GEMINI_API_KEY", None)
        if not gemini_api_key or gemini_api_key == "YOUR_ACTUAL_GEMINI_API_KEY":
            logger.error("Gemini API key is not configured.")
            raise ValueError("Translation provider is missing configuration. Please configure GEMINI_API_KEY or TRANSLATION_SERVICE_URL.")

        client = genai.Client(api_key=gemini_api_key)
        
        async def _translate_single(lang: str) -> Tuple[str, str]:
            if lang not in self.get_supported_codes() or lang == source_lang:
                return lang, text
                
            target_lang_name = code_to_name.get(lang, lang)
            prompt = f"""You are a professional multilingual translator.
Translate the following English text into {target_lang_name}.
Return ONLY the translated text.
Do not return English.
Do not explain the translation.
Do not include the original text.
Preserve the meaning, urgency, names, numbers, dates, and instructions.

Text to translate:
\"\"\"{text}\"\"\""""
            
            logger.info(f"Translation request: source={source_lang} target={lang} provider=Gemini")
            
            for attempt in range(3):
                try:
                    response = await client.aio.models.generate_content(
                        model=settings.GEMINI_MODEL,
                        contents=prompt,
                        config=types.GenerateContentConfig(
                            temperature=0.1,
                        )
                    )
                    
                    if response.text:
                        return lang, response.text.strip()
                    else:
                        return lang, ""
                except Exception as e:
                    if "429" in str(e) and attempt < 2:
                        wait_time = (attempt + 1) * 2
                        logger.warning(f"Rate limit 429 hit for {lang}. Retrying in {wait_time}s...")
                        await asyncio.sleep(wait_time)
                    else:
                        logger.error(f"Gemini translation failed for {lang}: {e}")
                        raise e

        # Run translations sequentially to avoid free tier burst rate limits
        results = []
        for lang in target_langs:
            try:
                res = await _translate_single(lang)
                results.append(res)
                # Small delay between requests to be safe
                if lang != target_langs[-1]:
                    await asyncio.sleep(1)
            except Exception as e:
                results.append(e)
        
        for lang, result in zip(target_langs, results):
            if isinstance(result, Exception):
                logger.error(f"Translation task exception for {lang}: {result}")
                logger.info("Falling back to MyMemory API...")
                return await self._translate_with_mymemory(text, source_lang, target_langs)
            else:
                lang_code, translated_text = result
                if translated_text and translated_text != text and translated_text != "":
                    translations[lang_code] = translated_text
                else:
                    translations[lang_code] = text
                    fallback_languages.append(lang_code)
                    
        self.provider = "gemini" # Update provider label for records
        return translations, fallback_languages

    async def _translate_with_mymemory(self, text: str, source_lang: str, target_langs: List[str]) -> Tuple[Dict[str, str], List[str]]:
        translations = {}
        fallback_languages = []
        import re
        
        # Split into chunks of approx 450 chars at word boundaries to preserve spaces and newlines
        chunks = []
        current_chunk = ""
        tokens = re.split(r'(\s+)', text)
        for token in tokens:
            if len(current_chunk) + len(token) <= 450:
                current_chunk += token
            else:
                if current_chunk:
                    chunks.append(current_chunk)
                current_chunk = token
                while len(current_chunk) > 450:
                    chunks.append(current_chunk[:450])
                    current_chunk = current_chunk[450:]
        if current_chunk:
            chunks.append(current_chunk)
            
        async with httpx.AsyncClient() as client:
            for lang in target_langs:
                try:
                    url = "https://api.mymemory.translated.net/get"
                    translated_chunks = []
                    lang_failed = False
                    
                    for chunk in chunks:
                        if not chunk.strip():
                            translated_chunks.append(chunk)
                            continue
                            
                        params = {
                            "q": chunk,
                            "langpair": f"{source_lang}|{lang}"
                        }
                        response = await client.get(url, params=params, timeout=10.0)
                        data = response.json()
                        
                        chunk_translated = data.get("responseData", {}).get("translatedText")
                        
                        if chunk_translated and "PLEASE SELECT TWO DISTINCT LANGUAGES" not in chunk_translated and "INVALID TARGET LANGUAGE" not in chunk_translated and "QUERY LENGTH LIMIT EXCEEDED" not in chunk_translated:
                            translated_chunks.append(chunk_translated)
                        else:
                            translated_chunks.append(chunk)
                            lang_failed = True
                            
                    translated_text = "".join(translated_chunks)
                    translations[lang] = translated_text
                    
                    if lang_failed:
                        fallback_languages.append(lang)
                        
                except Exception as e:
                    logger.error(f"MyMemory fallback failed for {lang}: {e}")
                    translations[lang] = text
                    if lang not in fallback_languages:
                        fallback_languages.append(lang)
                    
        self.provider = "mymemory_fallback"
        return translations, fallback_languages

translation_service = TranslationService()
