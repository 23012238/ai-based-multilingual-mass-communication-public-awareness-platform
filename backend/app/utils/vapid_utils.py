import logging
from typing import Dict
from py_vapid import Vapid
from py_vapid.utils import b64urlencode
from cryptography.hazmat.primitives import serialization

logger = logging.getLogger(__name__)

def generate_vapid_key_pair() -> Dict[str, str]:
    """
    Generate a new VAPID key pair suitable for Web Push.
    Returns:
        dict with:
          - 'public_key': 65-byte uncompressed EC P-256 public key (base64url encoded)
          - 'private_key': 32-byte raw EC private key (base64url encoded)
    """
    vapid = Vapid()
    vapid.generate_keys()

    # 32-byte raw private key
    raw_priv = vapid.private_key.private_numbers().private_value.to_bytes(32, byteorder="big")
    private_key_b64 = b64urlencode(raw_priv)

    # 65-byte uncompressed point public key
    raw_pub = vapid.public_key.public_bytes(
        serialization.Encoding.X962,
        serialization.PublicFormat.UncompressedPoint
    )
    public_key_b64 = b64urlencode(raw_pub)

    return {
        "public_key": public_key_b64,
        "private_key": private_key_b64
    }
