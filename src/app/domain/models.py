from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone


@dataclass(frozen=True)
class TokenRecord:
    access_token: str
    token_type: str
    scope: str | None
    expires_at: datetime  # timezone-aware

    @staticmethod
    def from_oauth_response(data: dict, *, skew_seconds: int = 30) -> "TokenRecord":
        # TrueConf возвращает expires_in (секунды)
        expires_in = int(data.get("expires_in", 3600))
        now = datetime.now(timezone.utc)

        # skew: чтобы не словить гонку “истёк прямо сейчас”
        expires_at = now + timedelta(seconds=max(0, expires_in - skew_seconds))

        return TokenRecord(
            access_token=data["access_token"],
            token_type=data.get("token_type", "bearer"),
            scope=data.get("scope"),
            expires_at=expires_at,
        )

    def is_expired(self) -> bool:
        return datetime.now(timezone.utc) >= self.expires_at

    def is_expiring_soon(self, *, threshold_seconds: int = 60) -> bool:
        return datetime.now(timezone.utc) >= (self.expires_at - timedelta(seconds=threshold_seconds))
