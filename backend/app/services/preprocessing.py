import re


def preprocess_text(text: str):
    """
    Basic text preprocessing.
    """

    # Remove extra spaces
    text = text.strip()

    # Replace multiple spaces with one
    text = re.sub(r"\s+", " ", text)

    return text