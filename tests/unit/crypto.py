from api.services import crypto


def test_sign_and_verify_payload() -> None:
    payload = b'{"event":"ckyc.search.completed"}'
    secret = b"secret"

    signature = crypto.sign(payload, secret)

    assert crypto.verify(payload, secret, signature)
    assert not crypto.verify(payload + b"changed", secret, signature)
