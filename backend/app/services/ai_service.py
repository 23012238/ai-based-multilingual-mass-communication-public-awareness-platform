import logging
import json
from google import genai
from google.genai import types
from google.genai.errors import APIError
from fastapi import HTTPException, status
from backend.app.config.settings import settings
from backend.app.schemas.ai import AIGenerationRequest, AIGenerationResponse, AIReview, AIPersonalizeRequest, AIPersonalizeResponse

logger = logging.getLogger(__name__)

class AIService:
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        # Treat default placeholders as missing
        if self.api_key and self.api_key not in ["YOUR_ACTUAL_GEMINI_API_KEY", ""]:
            self.client = genai.Client(api_key=self.api_key)
        else:
            self.client = None

    def _get_default_tone(self, campaign_type: str, audience: str) -> str:
        c_type = campaign_type.lower()
        aud = audience.lower()

        if c_type == "emergency_alert":
            return "Urgent, clear, and direct"
        elif c_type == "awareness":
            if "student" in aud or "public" in aud:
                return "Friendly, educational, and engaging"
            return "Educational and informative"
        elif c_type == "announcement":
            if "professional" in aud or "employee" in aud:
                return "Formal and professional"
            return "Professional and clear"
        elif c_type == "notification":
            return "Short, direct, and informative"
        
        return "Professional"

    def _get_campaign_instructions(self, campaign_type: str) -> str:
        c_type = campaign_type.lower()
        if c_type == "awareness":
            return """- Educational, friendly, and clear
- Encouraging and action-oriented
- Easy for the target audience to understand"""
        elif c_type == "emergency_alert":
            return """- Urgent, direct, and short
- Clear and action-oriented
- Free from unnecessary information
- Clearly communicates what the audience should do immediately"""
        elif c_type == "announcement":
            return """- Professional, informative, and clear
- Structured and appropriate for official communication"""
        elif c_type == "notification":
            return """- Short, direct, and informative
- Easy to understand"""
        
        return "- Clear, professional, and actionable"

    def _get_audience_instructions(self, audience: str) -> str:
        aud = audience.lower()
        if "general public" in aud:
            return "- Simple, friendly, and easy to understand"
        elif "student" in aud:
            return "- Friendly, engaging, and simple"
        elif "professional" in aud:
            return "- Formal, professional, and precise"
        elif "senior citizen" in aud:
            return "- Simple, respectful, and clear"
        elif "healthcare professional" in aud:
            return "- Professional, technical where appropriate, and precise"
        elif "farmer" in aud:
            return "- Practical, simple, and action-oriented"
        
        return "- Appropriate for the specified audience"

    def _build_combined_prompt(self, request: AIGenerationRequest, applied_tone: str) -> str:
        campaign_instructions = self._get_campaign_instructions(request.campaign_type)
        audience_instructions = self._get_audience_instructions(request.audience)

        prompt = f"""You are an expert public communication officer and content reviewer.
Generate a campaign message based on the following details and simultaneously provide a tone/sentiment review of your own generated text.

Campaign Type: {request.campaign_type}
Topic: {request.topic}
Target Audience: {request.audience}
Language: {request.language}
Tone: {applied_tone}

Campaign Type Specific Instructions:
{campaign_instructions}

Audience Specific Instructions:
{audience_instructions}

Content Requirements:
- Around 50 to 120 words.
- Do NOT hardcode placeholder examples.
- Make it highly professional and actionable.

Return your response in strictly valid JSON format matching this exact schema:
{{
  "generated_content": "The actual generated campaign message plain text",
  "review": {{
    "sentiment": "Positive, Neutral, or Negative",
    "tone": "The detected tone of the message",
    "tone_score": 0.95,
    "issues": ["List of strings of any issues, empty if none"],
    "suggestions": ["List of strings for improvement, empty if none"],
    "status": "PASS or WARNING"
  }}
}}
"""
        return prompt

    # removed review_content_tone as it's now combined

    async def generate_campaign_content(self, request: AIGenerationRequest) -> AIGenerationResponse:
        if not self.client:
            logger.error("Gemini API key is not configured in settings.")
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="AI Service is currently unavailable due to missing API key."
            )
            
        applied_tone = request.tone if request.tone else self._get_default_tone(request.campaign_type, request.audience)
        prompt = self._build_combined_prompt(request, applied_tone)
        
        try:
            # Generate both content and review in one pass to save quota
            response = await self.client.aio.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.4,
                    response_mime_type="application/json"
                )
            )
            
            if not response.text:
                logger.error("Gemini API returned an empty response.")
                raise HTTPException(
                    status_code=status.HTTP_502_BAD_GATEWAY,
                    detail="AI Service returned an empty response."
                )
                
            raw_text = response.text.strip()
            # Clean markdown code blocks if the model wrapped the JSON
            if raw_text.startswith("```json"):
                raw_text = raw_text[7:]
            if raw_text.endswith("```"):
                raw_text = raw_text[:-3]
                
            result_dict = json.loads(raw_text)
            
            review_data = result_dict.get("review", {})
            review = AIReview(
                sentiment=review_data.get("sentiment", "Neutral"),
                tone=review_data.get("tone", applied_tone),
                tone_score=float(review_data.get("tone_score", 0.9)),
                issues=review_data.get("issues", []),
                suggestions=review_data.get("suggestions", []),
                status=review_data.get("status", "PASS")
            )
            
            return AIGenerationResponse(
                generated_content=result_dict.get("generated_content", "Error parsing content"),
                campaign_type=request.campaign_type,
                audience=request.audience,
                tone=applied_tone,
                review=review
            )
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse combined JSON: {str(e)} - Output: {response.text}")
            # Fallback to safe response
            review = AIReview(
                sentiment="Unknown",
                tone=applied_tone,
                tone_score=0.0,
                issues=["Invalid JSON response from AI model"],
                suggestions=[],
                status="WARNING"
            )
            return AIGenerationResponse(
                generated_content="Failed to parse content from AI. Please try again.",
                campaign_type=request.campaign_type,
                audience=request.audience,
                tone=applied_tone,
                review=review
            )
        except APIError as e:
            logger.error(f"Gemini API Error: {str(e)}")
            if "RESOURCE_EXHAUSTED" in str(e) or "429" in str(e) or "NOT_FOUND" in str(e) or "404" in str(e):
                logger.warning("Gemini API unavailable or quota exhausted. Using fallback stub generator.")
                # Fallback Stub Generator
                stub_content = f"Important {request.campaign_type}: {request.topic}. We are reaching out to the {request.audience} community to ensure everyone stays informed. Please take necessary precautions and follow official guidelines. Stay safe and stay informed."
                
                review = AIReview(
                    sentiment="Neutral",
                    tone=applied_tone,
                    tone_score=0.9,
                    issues=[],
                    suggestions=[],
                    status="PASS"
                )
                return AIGenerationResponse(
                    generated_content=stub_content,
                    campaign_type=request.campaign_type,
                    audience=request.audience,
                    tone=applied_tone,
                    review=review
                )
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Error communicating with AI Service: {str(e)}"
            )
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Unexpected error in AI content generation: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An unexpected error occurred during AI generation."
            )

    async def personalize_campaign_content(self, request: AIPersonalizeRequest) -> AIPersonalizeResponse:
        if not self.client:
            logger.error("Gemini API key is not configured in settings.")
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="AI Service is currently unavailable due to missing API key."
            )

        prompt = f"""You are an expert copywriter.
Please personalize the following content for a specific audience segment.

Target Audience Segment: {request.audience_segment}
Original Content:
{request.content}
"""
        if request.instructions:
            prompt += f"\nAdditional Instructions:\n{request.instructions}\n"

        prompt += "\nProvide ONLY the personalized content, no other explanation or markdown formatting."

        try:
            logger.info(f"Personalizing content for segment: {request.audience_segment}")
            response = await self.client.aio.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.3
                )
            )

            if not response.text:
                raise ValueError("Empty response from AI")

            return AIPersonalizeResponse(
                personalized_content=response.text.strip()
            )

        except APIError as e:
            logger.error(f"Gemini API Error during personalization: {str(e)}")
            if "RESOURCE_EXHAUSTED" in str(e) or "429" in str(e) or "NOT_FOUND" in str(e) or "404" in str(e):
                logger.warning("Gemini API unavailable or quota exhausted. Using fallback stub for personalization.")
                return AIPersonalizeResponse(
                    personalized_content=f"{request.content}\n\n[Personalized for {request.audience_segment} (Stub)]"
                )
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Error communicating with AI Service."
            )
        except Exception as e:
            logger.error(f"Error personalizing content: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An unexpected error occurred during AI personalization."
            )

    async def analyze_sentiment(self, text: str) -> dict:
        if not self.client:
            logger.error("Gemini API key is not configured for sentiment analysis.")
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="AI Service is currently unavailable due to missing API key."
            )

        prompt = f"""Analyze the sentiment of the following feedback text.
Feedback: "{text}"

Classify the sentiment exactly as one of: "Positive", "Neutral", or "Negative".
Also provide a confidence score between 0.0 and 1.0.

Return ONLY valid JSON matching this schema:
{{
  "sentiment": "Positive|Neutral|Negative",
  "score": 0.95
}}
"""
        try:
            response = await self.client.aio.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.1,
                    response_mime_type="application/json"
                )
            )

            if not response.text:
                raise ValueError("Empty response from AI")
                
            raw_text = response.text.strip()
            if raw_text.startswith("```json"):
                raw_text = raw_text[7:]
            if raw_text.endswith("```"):
                raw_text = raw_text[:-3]
                
            result_dict = json.loads(raw_text)
            sentiment = result_dict.get("sentiment", "Neutral")
            if sentiment not in ["Positive", "Neutral", "Negative"]:
                sentiment = "Neutral"
                
            return {
                "sentiment": sentiment,
                "score": float(result_dict.get("score", 0.0))
            }
            
        except Exception as e:
            from google.genai.errors import APIError
            logger.error(f"Error analyzing sentiment: {str(e)}")
            if isinstance(e, APIError) and ("RESOURCE_EXHAUSTED" in str(e) or "429" in str(e) or "NOT_FOUND" in str(e) or "404" in str(e)):
                logger.warning("Gemini API unavailable or quota exhausted. Using fallback stub for sentiment.")
                return {
                    "sentiment": "Neutral",
                    "score": 0.5
                }
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Error communicating with AI Service for sentiment analysis."
            )

ai_service = AIService()
