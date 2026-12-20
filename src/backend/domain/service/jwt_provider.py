from abc import ABC, abstractmethod
from datetime import datetime
from uuid import UUID

from ..model.jwt_models import JwtClaims


class JwtProvider(ABC):
    @abstractmethod
    def generate_access_token(self, user_id: UUID, session_id: UUID) -> str:
        pass

    @abstractmethod
    def generate_refresh_token(self, user_id: UUID, session_id: UUID) -> tuple[str, UUID, datetime]:
        pass

    @abstractmethod
    def validate_access_token(self, token: str) -> JwtClaims | None:
        pass

    @abstractmethod
    def validate_refresh_token(self, token: str) -> JwtClaims | None:
        pass
