from hashlib import sha256
from typing import Any

from fastapi import HTTPException, status
from pydantic import BaseModel

records: dict[tuple[str, str], dict[str, Any]] = {}


def _hash_payload(payload: BaseModel) -> str:
    return sha256(payload.model_dump_json().encode("utf-8")).hexdigest()


def replay(re_id: str, idempotency_key: str, payload: BaseModel) -> dict[str, Any] | None:
    key = (re_id, idempotency_key)
    request_hash = _hash_payload(payload)
    existing = records.get(key)
    if not existing:
        return None
    if existing["requestHash"] != request_hash:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Idempotency key was reused with a different payload",
        )
    return existing["response"]


def store(
    re_id: str, idempotency_key: str, payload: BaseModel, response: dict[str, Any]
) -> None:
    records[(re_id, idempotency_key)] = {
        "requestHash": _hash_payload(payload),
        "response": response,
    }
