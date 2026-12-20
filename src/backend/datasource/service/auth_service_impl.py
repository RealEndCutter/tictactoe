import base64
import binascii
import re
from uuid import UUID, uuid4

from werkzeug.security import check_password_hash, generate_password_hash

from backend.datasource.repository.auth_session_repository import AuthSessionRepository
from backend.domain.model.jwt_models import (
    JwtClaims,
    JwtRequest,
    JwtResponse,
    RefreshJwtRequest,
)
from backend.domain.model.sign_up_request import SignUpRequest
from backend.domain.model.user import COMPUTER_ID, COMPUTER_LOGIN, User
from backend.domain.service import auth_exceptions as auth_ex
from backend.domain.service.auth_service import AuthService
from backend.domain.service.jwt_provider import JwtProvider
from backend.domain.service.user_service import UserService


class AuthServiceImpl(AuthService):
    def __init__(
        self,
        user_service: UserService,
        jwt_provider: JwtProvider,
        sessions: AuthSessionRepository,
    ):
        self._users = user_service
        self._jwt_provider = jwt_provider
        self._sessions = sessions

    def check_login(self, login: str) -> bool:
        return re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", login) is not None

    def check_password(self, password: str) -> bool:
        return (
            re.fullmatch(
                r"(?=\S*[A-Z])(?=\S*[a-z])(?=\S*[0-9])\S{8,}",
                password,
            )
            is not None
        )

    def sign_up(self, request: SignUpRequest) -> JwtResponse:
        if not self.check_login(request.login):
            raise auth_ex.BadLogin()

        if not self.check_password(request.password):
            raise auth_ex.BadPassword()

        if request.login.casefold() == COMPUTER_LOGIN:
            raise auth_ex.LoginAlreadyExists()

        user = User(login=request.login, password=generate_password_hash(request.password))

        if not self._users.create(user):
            raise auth_ex.LoginAlreadyExists()

        return self._start_session(user.id)

    def sign_in(self, request: JwtRequest) -> JwtResponse:
        user = self._users.get_by_login(request.login)
        if user is None:
            raise auth_ex.InvalidLogin()
        if user.id == COMPUTER_ID:
            raise auth_ex.AuthFail("Cannot enter to the system account")
        if not check_password_hash(user.password, request.password):
            raise auth_ex.InvalidPassword()

        return self._start_session(user.id)

    def _start_session(self, user_id: UUID) -> JwtResponse:
        session_id = uuid4()
        access_token = self._jwt_provider.generate_access_token(user_id, session_id)
        refresh_token, refresh_id, expires_at = self._jwt_provider.generate_refresh_token(
            user_id, session_id
        )
        self._sessions.create(session_id, refresh_id, expires_at)

        return JwtResponse(access_token=access_token, refresh_token=refresh_token)

    def refresh(self, request: RefreshJwtRequest) -> JwtResponse:
        if not request.refresh_token:
            raise auth_ex.AuthFail("Invalid refresh token")

        claims = self._jwt_provider.validate_refresh_token(request.refresh_token)

        if claims is None:
            raise auth_ex.AuthFail("Invalid refresh token")

        access_token = self._jwt_provider.generate_access_token(claims.user_id, claims.session_id)
        refresh_token, refresh_id, expires_at = self._jwt_provider.generate_refresh_token(
            claims.user_id,
            claims.session_id,
        )

        if not self._sessions.rotate(claims.session_id, claims.token_id, refresh_id, expires_at):
            raise auth_ex.AuthFail("Invalid refresh token")

        return JwtResponse(access_token=access_token, refresh_token=refresh_token)

    def auth_token(self, token: str) -> JwtClaims:
        claims = self._jwt_provider.validate_access_token(token)

        if claims is None or not self._sessions.is_active(claims.session_id):
            raise auth_ex.AuthFail("Invalid access token")

        return claims

    def sign_out(self, session_id: UUID) -> None:
        self._sessions.revoke(session_id)

    # deprecated
    def register(self, req: SignUpRequest):
        if not self.check_login(req.login):
            raise auth_ex.BadLogin()

        if not self.check_password(req.password):
            raise auth_ex.BadPassword()

        if req.login.casefold() == COMPUTER_LOGIN:
            raise auth_ex.LoginAlreadyExists()

        user = User(login=req.login, password=generate_password_hash(req.password))

        if not self._users.create(user):
            raise auth_ex.LoginAlreadyExists()

    # deprecated
    def authorize(self, credentials: str | None):
        if not credentials:
            raise auth_ex.AuthFail()

        scheme, separator, token = credentials.partition(" ")

        if not separator or scheme.lower() != "basic":
            raise auth_ex.AuthFail("Invalid credentials")

        try:
            decoded = base64.b64decode(token, validate=True).decode("utf-8")
        except (binascii.Error, UnicodeDecodeError, ValueError):
            raise auth_ex.AuthFail("Invalid credentials")

        login, separator, password = decoded.partition(":")
        if not separator or not login or not password:
            raise auth_ex.AuthFail("Invalid credentials")

        user = self._users.get_by_login(login)
        if user is None:
            raise auth_ex.InvalidLogin()

        if user.id == COMPUTER_ID:
            raise auth_ex.AuthFail("Cannot enter to the system account")

        if not check_password_hash(user.password, password):
            raise auth_ex.InvalidPassword()

        return user.id
