from datetime import datetime, timezone
from uuid import UUID

from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    decode_token,
)
from flask_jwt_extended.exceptions import JWTExtendedException
from jwt.exceptions import InvalidTokenError

from backend.domain.model.jwt_models import JwtClaims
from backend.domain.service.jwt_provider import JwtProvider


class FlaskJwtProvider(JwtProvider):
    def generate_access_token(self, user_id: UUID, session_id: UUID) -> str:
        return create_access_token(
            identity=str(user_id), additional_claims={"sid": str(session_id)}
        )

    def generate_refresh_token(self, user_id: UUID, session_id: UUID) -> tuple[str, UUID, datetime]:
        token = create_refresh_token(
            identity=str(user_id), additional_claims={"sid": str(session_id)}
        )
        claims = decode_token(token)
        return token, UUID(claims["jti"]), datetime.fromtimestamp(claims["exp"], timezone.utc)

    def validate_access_token(self, token: str) -> JwtClaims | None:
        return self._validate_token(token, "access")

    def validate_refresh_token(self, token: str) -> JwtClaims | None:
        return self._validate_token(token, "refresh")

    def _validate_token(self, token: str, expected_type: str) -> JwtClaims | None:
        try:
            claims = decode_token(token)
            if claims.get("type") != expected_type:
                return None
            return JwtClaims(
                user_id=UUID(claims["sub"]),
                session_id=UUID(claims["sid"]),
                token_id=UUID(claims["jti"]),
                expires_at=int(claims["exp"]),
            )
        except (
            InvalidTokenError,
            JWTExtendedException,
            KeyError,
            ValueError,
            TypeError,
            AttributeError,
        ):
            return None
