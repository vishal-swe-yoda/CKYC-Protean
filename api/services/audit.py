from datetime import datetime, timezone
from hashlib import sha256
from hmac import new
from typing import Any
from uuid import uuid4

from api.models.audit import AuditEvent
from api.services.redaction import redact

events: list[AuditEvent] = []
secure_events: list[dict[str, Any]] = []
_last_hash = "0" * 64


def record(re_id: str, request_id: str, correlation_id: str, endpoint: str, status: str) -> None:
    events.append(
        AuditEvent(
            reId=re_id,
            requestId=request_id,
            correlationId=correlation_id,
            endpoint=endpoint,
            status=status,
        )
    )


def record_secure(
    *,
    re_id: str | None,
    request_id: str | None,
    correlation_id: str | None,
    method: str,
    endpoint: str,
    status: str,
    http_status: int,
    metadata: dict[str, Any] | None = None,
    secret: str = "",
) -> dict[str, Any]:
    global _last_hash

    safe_metadata = redact(metadata or {})
    event = {
        "eventId": f"audit_{uuid4().hex}",
        "reId": re_id or "UNKNOWN",
        "requestId": request_id or f"req_{uuid4().hex[:24]}",
        "correlationId": correlation_id or "MISSING",
        "method": method,
        "endpoint": endpoint,
        "status": status,
        "httpStatus": http_status,
        "metadata": safe_metadata,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "previousHash": _last_hash,
    }
    event["eventHash"] = _hash_event(event, secret)
    _last_hash = event["eventHash"]
    secure_events.append(event)
    return event


def _hash_event(event: dict[str, Any], secret: str) -> str:
    payload = repr(sorted(event.items())).encode("utf-8")
    if secret:
        return new(secret.encode("utf-8"), payload, sha256).hexdigest()
    return sha256(payload).hexdigest()


def reset_secure_events() -> None:
    global _last_hash

    secure_events.clear()
    _last_hash = "0" * 64
