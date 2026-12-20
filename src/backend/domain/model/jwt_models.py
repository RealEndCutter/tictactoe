from dataclasses import dataclass, field
from uuid import UUID


@dataclass(frozen=True)
class JwtRequest:
    login: str
    password: str


@dataclass(frozen=True)
class JwtResponse:
    access_token: str = field(repr=False)
    refresh_token: str = field(repr=False)


@dataclass(frozen=True)
class RefreshJwtRequest:
    refresh_token: str | None = field(repr=False)


@dataclass(frozen=True)
class JwtClaims:
    user_id: UUID
    session_id: UUID
    token_id: UUID
    expires_at: int
