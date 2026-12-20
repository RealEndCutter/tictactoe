from abc import ABC, abstractmethod
from uuid import UUID

from ..model.jwt_models import (
    JwtClaims,
    JwtRequest,
    JwtResponse,
    RefreshJwtRequest,
)
from ..model.sign_up_request import SignUpRequest


class AuthService(ABC):
    @abstractmethod
    def sign_up(self, request: SignUpRequest) -> JwtResponse:
        pass

    @abstractmethod
    def sign_in(self, request: JwtRequest) -> JwtResponse:
        pass

    @abstractmethod
    def refresh(self, request: RefreshJwtRequest) -> JwtResponse:
        pass

    @abstractmethod
    def auth_token(self, token: str) -> JwtClaims:
        pass

    @abstractmethod
    def sign_out(self, session_id: UUID) -> None:
        pass

    @abstractmethod
    def register(self, req: SignUpRequest) -> None:
        pass

    @abstractmethod
    def authorize(self, credentials: str | None) -> UUID | None:
        pass
