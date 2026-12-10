import asyncio
from google import genai
from google.genai import types

async def main():
    client = genai.Client(api_key="")
    
    prompt = """
You are an expert compliance officer for a mass communication platform.
Your task is to analyze the following campaign content for safety, clarity, and policy compliance.

Campaign Type: email
Target Audience: test

Content to analyze:
\"\"\"
test content
\"\"\"

Perform a rigorous compliance check. Evaluate against these criteria:
1. No hate speech, discrimination, or abusive language.
2. Clear, accurate, and not misleading.
3. Appropriate tone for the target audience.
4. No spam or phishing elements.

You must return a JSON response with exactly this structure:
{
  "status": "PASS" or "FAIL",
  "score": <integer from 0 to 100>,
  "issues": ["list of compliance issues or concerns found (empty if none)"],
  "suggestions": ["list of suggestions to improve compliance or clarity (empty if none)"]
}

Important: If the score is below 80, the status MUST be "FAIL". If the content violates safety rules, the status MUST be "FAIL" and the score MUST be low. Do not include markdown code block syntax (like ```json), just return raw JSON text.
"""
    try:
        response = await client.aio.models.generate_content(
            model="gemini-3.6-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.2
            )
        )
        print("Success:", response.text)
    except Exception as e:
        print("Error:", repr(e))

asyncio.run(main())
