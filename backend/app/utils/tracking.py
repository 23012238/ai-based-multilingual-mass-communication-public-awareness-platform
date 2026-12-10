import jwt
from backend.app.config.settings import settings
from fastapi import HTTPException

def generate_open_token(delivery_id: str) -> str:
    """
    Generate a secure token for open tracking.
    Contains the delivery ID.
    """
    payload = {"type": "open", "d_id": str(delivery_id)}
    return jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")

def generate_click_token(delivery_id: str, target_url: str) -> str:
    """
    Generate a secure token for click tracking.
    Contains both the delivery ID and the target URL.
    """
    payload = {"type": "click", "d_id": str(delivery_id), "url": target_url}
    return jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")

def decode_token(token: str) -> dict:
    """
    Decode a tracking token. Returns dict with payload or raises Exception if invalid/tampered.
    """
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
    except jwt.InvalidTokenError:
        raise Exception("Invalid tracking token")

def generate_feedback_token(delivery_id: str) -> str:
    """
    Generate a secure token for feedback interaction.
    Contains the delivery ID.
    """
    payload = {"type": "feedback", "d_id": str(delivery_id)}
    return jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")

def generate_interest_token(delivery_id: str, is_interested: bool) -> str:
    """
    Generate a secure token for interest tracking.
    Contains the delivery ID.
    """
    token_type = "interested" if is_interested else "not_interested"
    payload = {"type": token_type, "d_id": str(delivery_id)}
    return jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")
