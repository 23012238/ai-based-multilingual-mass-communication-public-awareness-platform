from gtts import gTTS

def generate_speech(text: str, language: str = "en"):

    supported_languages = ["en", "te", "hi", "ta", "kn", "bn"]

    if language not in supported_languages:
        language = "en"

    output_file = "response.mp3"

    tts = gTTS(text=text, lang=language)
    tts.save(output_file)

    return output_file