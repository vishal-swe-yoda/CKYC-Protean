def is_verified(otp_ref: str | None) -> bool:
    return bool(otp_ref and otp_ref.strip())
