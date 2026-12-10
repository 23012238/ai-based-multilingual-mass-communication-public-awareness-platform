from fastapi import APIRouter, UploadFile, File
from fastapi.responses import FileResponse
from pydantic import BaseModel
import os

from app.services.language_detection import detect_language
from app.services.translator import translate_text
from app.services.text_to_speech import generate_speech
from app.services.speech_to_text import transcribe_audio

router = APIRouter()

class UserQuery(BaseModel):
    text: str

# Health check
@router.get("/health")
def health():
    return {"status": "Backend is running"}

# Main multilingual query endpoint
@router.post("/query")
def query_assistant(data: UserQuery):

    # Detect input language
    detected_lang = detect_language(data.text)

    # Translate Telugu or Hindi to English
    translated_text = data.text

    if detected_lang in ["te", "hi"]:
        translated_text = translate_text(
            data.text,
            detected_lang,
            "en"
        )

    # Dummy AI response (Milestone 1)
    ai_response = f"I received: {translated_text}"

    return {
        "original_text": data.text,
        "detected_language": detected_lang,
        "translated_to_english": translated_text,
        "ai_response": ai_response
    }

# Text-to-speech endpoint
@router.post("/speak")
def speak(data: UserQuery):

    detected_lang = detect_language(data.text)

    audio_file = generate_speech(data.text, detected_lang)

    return FileResponse(
        path=audio_file,
        media_type="audio/mpeg",
        filename="response.mp3"
    )

# Speech-to-text endpoint (Whisper)
@router.post("/transcribe")
async def transcribe(file: UploadFile = File(...)):

    # Save uploaded audio temporarily
    temp_file = f"temp_{file.filename}"

    with open(temp_file, "wb") as buffer:
        buffer.write(await file.read())

    # Convert speech to text
    text = transcribe_audio(temp_file)

    # Remove temporary file after processing
    if os.path.exists(temp_file):
        os.remove(temp_file)

    return {
        "transcribed_text": text
    }