from datetime import datetime, timedelta, timezone


class TokenCache:
    def __init__(self) -> None:
        self.token: str | None = None
        self.expires_at = datetime.min.replace(tzinfo=timezone.utc)

    def get(self) -> str | None:
        if datetime.now(timezone.utc) >= self.expires_at:
            return None
        return self.token

    def set(self, token: str, ttl_seconds: int) -> None:
        self.token = token
        self.expires_at = datetime.now(timezone.utc) + timedelta(seconds=ttl_seconds)
