import base64
import json
import os
from typing import Any

from jose import jwe, jws


def wrap_payload(payload: dict[str, Any], encryption_key: bytes, signing_secret: str) -> str:
    plaintext = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    encrypted = jwe.encrypt(plaintext, encryption_key, algorithm="dir", encryption="A256GCM")
    if isinstance(encrypted, bytes):
        encrypted = encrypted.decode("utf-8")
    return jws.sign({"jwe": encrypted}, signing_secret, algorithm="HS256")


def unwrap_payload(token: str, encryption_key: bytes, signing_secret: str) -> dict[str, Any]:
    verified = jws.verify(token, signing_secret, algorithms=["HS256"])
    if isinstance(verified, bytes):
        verified = verified.decode("utf-8")
    envelope = json.loads(verified)
    plaintext = jwe.decrypt(envelope["jwe"], encryption_key)
    if isinstance(plaintext, bytes):
        plaintext = plaintext.decode("utf-8")
    return json.loads(plaintext)


def load_encryption_key(value: str | None) -> bytes:
    if value:
        return base64.urlsafe_b64decode(value)
    return os.urandom(32)
