import whisper
import os

# Load model only once
model = whisper.load_model("base")


def transcribe_audio(audio_path: str):
    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    result = model.transcribe(audio_path)

    return result["text"].strip()