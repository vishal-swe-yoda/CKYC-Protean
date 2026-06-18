import re
from typing import Any

SENSITIVE_KEYS = {
    "aadhaar",
    "aadhaarNo",
    "accessToken",
    "authorization",
    "base64",
    "certificate",
    "clientSecret",
    "clientSecretHash",
    "dateOfBirth",
    "dob",
    "email",
    "fullName",
    "mobile",
    "name",
    "otp",
    "pan",
    "password",
    "photo",
    "privateKey",
    "secret",
    "signature",
    "token",
}

TOKEN_PATTERNS = [
    re.compile(r"Bearer\s+[A-Za-z0-9._~+/=-]+", re.IGNORECASE),
    re.compile(r"-----BEGIN [^-]+-----.*?-----END [^-]+-----", re.DOTALL),
]


def redact(value: Any) -> Any:
    if isinstance(value, dict):
        return {
            key: "[REDACTED]" if _is_sensitive_key(key) else redact(item)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [redact(item) for item in value]
    if isinstance(value, str):
        return _redact_string(value)
    return value


def _is_sensitive_key(key: str) -> bool:
    normalized = key.replace("_", "").replace("-", "").lower()
    return any(sensitive.lower() in normalized for sensitive in SENSITIVE_KEYS)


def _redact_string(value: str) -> str:
    redacted = value
    for pattern in TOKEN_PATTERNS:
        redacted = pattern.sub("[REDACTED]", redacted)
    if _looks_like_base64_blob(redacted):
        return "[REDACTED_BASE64]"
    return redacted


def _looks_like_base64_blob(value: str) -> bool:
    if len(value) < 256:
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9+/=\s]+", value))
