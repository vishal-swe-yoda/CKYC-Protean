import pytest
from fastapi import HTTPException
from pydantic import BaseModel

from api.services import idempotency


class Payload(BaseModel):
    value: str


def test_replays_exact_duplicate() -> None:
    idempotency.records.clear()
    payload = Payload(value="a")
    response = {"status": "SUBMITTED"}

    idempotency.store("RE001", "key-1", payload, response)

    assert idempotency.replay("RE001", "key-1", payload) == response


def test_rejects_same_key_with_different_payload() -> None:
    idempotency.records.clear()
    idempotency.store("RE001", "key-1", Payload(value="a"), {"status": "SUBMITTED"})

    with pytest.raises(HTTPException) as error:
        idempotency.replay("RE001", "key-1", Payload(value="b"))

    assert error.value.status_code == 409
