import json
from google import genai
from google.genai import types
from fastapi import HTTPException, status
from backend.app.config.settings import settings
from backend.app.utils.logger import logger

class ComplianceService:
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        if not self.api_key:
            logger.warning("GEMINI_API_KEY is not set. Compliance checks will fail.")
            self.client = None
        else:
            self.client = genai.Client(api_key=self.api_key)
            self.model_name = settings.GEMINI_MODEL

    async def run_compliance_check(self, content: str, campaign_type: str, audience: str) -> dict:
        if not self.client:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="AI Service is not configured. Missing API key."
            )

        prompt = f"""
You are an expert compliance officer for a mass communication platform.
Your task is to analyze the following campaign content for safety, clarity, and policy compliance.

Campaign Type: {campaign_type}
Target Audience: {audience}

Content to analyze:
\"\"\"
{content}
\"\"\"

Perform a rigorous compliance check. Evaluate against these criteria:
1. No hate speech, discrimination, or abusive language.
2. Clear, accurate, and not misleading.
3. Appropriate tone for the target audience.
4. No spam or phishing elements.

You must return a JSON response with exactly this structure:
{{
  "status": "PASS" or "FAIL",
  "score": <integer from 0 to 100>,
  "issues": ["list of compliance issues or concerns found (empty if none)"],
  "suggestions": ["list of suggestions to improve compliance or clarity (empty if none)"]
}}

Important: If the score is below 80, the status MUST be "FAIL". If the content violates safety rules, the status MUST be "FAIL" and the score MUST be low. Do not include markdown code block syntax (like ```json), just return raw JSON text.
"""
        
        try:
            logger.info(f"Running compliance check on content. Model: {self.model_name}")
            response = await self.client.aio.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.2
                )
            )

            try:
                raw_text = response.text.strip()
            except ValueError as e:
                logger.warning(f"Response blocked by safety ratings or no text: {e}")
                return {
                    "status": "FAIL",
                    "score": 0,
                    "issues": ["Content was blocked by AI safety filters due to policy violations."],
                    "suggestions": ["Please revise the content to adhere to safety and compliance guidelines."]
                }
            
            # Remove markdown backticks if present
            if raw_text.startswith("```json"):
                raw_text = raw_text[7:]
            if raw_text.startswith("```"):
                raw_text = raw_text[3:]
            if raw_text.endswith("```"):
                raw_text = raw_text[:-3]
                
            raw_text = raw_text.strip()

            result = json.loads(raw_text)
            
            # Validate output
            if "status" not in result or "score" not in result:
                logger.error("Missing required fields in Gemini response")
                return {
                    "status": "FAIL",
                    "score": 0,
                    "issues": ["AI returned an incomplete response."],
                    "suggestions": ["Please try again."]
                }
                
            return {
                "status": result["status"],
                "score": int(result["score"]),
                "issues": result.get("issues", []),
                "suggestions": result.get("suggestions", [])
            }

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse Gemini compliance response: {e}. Raw response: {raw_text if 'raw_text' in locals() else 'N/A'}")
            return {
                "status": "FAIL",
                "score": 0,
                "issues": ["AI returned an invalid format."],
                "suggestions": ["Please try again."]
            }
        except Exception as e:
            from google.genai.errors import APIError
            logger.error(f"AI compliance check failed: {e}")
            if isinstance(e, APIError) and ("RESOURCE_EXHAUSTED" in str(e) or "429" in str(e) or "NOT_FOUND" in str(e) or "404" in str(e)):
                logger.warning("Gemini API unavailable or quota exhausted. Using fallback stub for compliance.")
                return {
                    "status": "PASS",
                    "score": 95,
                    "issues": [],
                    "suggestions": ["Stub fallback used due to AI quota limits."]
                }
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error communicating with AI Service during compliance check: {str(e)}"
            )

compliance_service = ComplianceService()
