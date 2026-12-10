from langdetect import detect

def detect_language(text: str):
    try:
        # Telugu
        for ch in text:
            if '\u0C00' <= ch <= '\u0C7F':
                return "te"

        # Hindi (Devanagari)
        for ch in text:
            if '\u0900' <= ch <= '\u097F':
                return "hi"

        # Tamil
        for ch in text:
            if '\u0B80' <= ch <= '\u0BFF':
                return "ta"

        # Kannada
        for ch in text:
            if '\u0C80' <= ch <= '\u0CFF':
                return "kn"

        # Bengali
        for ch in text:
            if '\u0980' <= ch <= '\u09FF':
                return "bn"

        # Fallback for English and others
        lang = detect(text)

        if lang.startswith("en"):
            return "en"
        elif lang.startswith("te"):
            return "te"
        elif lang.startswith("hi"):
            return "hi"
        elif lang.startswith("ta"):
            return "ta"
        elif lang.startswith("kn"):
            return "kn"
        elif lang.startswith("bn"):
            return "bn"
        else:
            return "en"

    except Exception:
        return "en"