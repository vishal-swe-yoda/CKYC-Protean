import os

from api.services.payloadSecurity import unwrap_payload, wrap_payload


def test_wrap_and_unwrap_payload() -> None:
    key = os.urandom(32)
    secret = "signing-secret"
    payload = {"reId": "RE001", "fullName": "Sensitive User"}

    token = wrap_payload(payload, key, secret)

    assert token.count(".") == 2
    assert unwrap_payload(token, key, secret) == payload
