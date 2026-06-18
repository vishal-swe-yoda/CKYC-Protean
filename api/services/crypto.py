from hmac import compare_digest, new
from hashlib import sha256


def sign(payload: bytes, secret: bytes) -> str:
    return new(secret, payload, sha256).hexdigest()


def verify(payload: bytes, secret: bytes, signature: str) -> bool:
    return compare_digest(sign(payload, secret), signature)
