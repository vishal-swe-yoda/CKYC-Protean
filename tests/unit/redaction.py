from api.services.redaction import redact


def test_redacts_sensitive_keys_and_tokens() -> None:
    value = {
        "fullName": "Sensitive User",
        "pan": "ABCDE1234F",
        "authorization": "Bearer token-value",
        "nested": {"clientSecret": "secret"},
    }

    redacted = redact(value)

    assert redacted["fullName"] == "[REDACTED]"
    assert redacted["pan"] == "[REDACTED]"
    assert redacted["authorization"] == "[REDACTED]"
    assert redacted["nested"]["clientSecret"] == "[REDACTED]"


def test_redacts_large_base64_blob() -> None:
    blob = "A" * 300

    assert redact({"photoPayload": blob})["photoPayload"] == "[REDACTED]"
    assert redact({"document": blob})["document"] == "[REDACTED_BASE64]"
