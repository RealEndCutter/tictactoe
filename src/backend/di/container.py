from backend.datasource.database import SessionLocal
from backend.datasource.repository.auth_session_repository import AuthSessionRepository
from backend.datasource.repository.game_repository import GameRepository
from backend.datasource.repository.user_repository import UserRepository
from backend.datasource.service.auth_service_impl import AuthServiceImpl
from backend.datasource.service.game_service_impl import GameServiceImpl
from backend.datasource.service.user_service_impl import UserServiceImpl
from backend.domain.service.auth_service import AuthService
from backend.domain.service.game_service import GameService
from backend.web.module.app import create_app
from backend.web.service.jwt_provider_flask_impl import FlaskJwtProvider


class Container:
    def __init__(self):
        user_repository = UserRepository(SessionLocal)

        self._repository = GameRepository(SessionLocal)
        self._user_service = UserServiceImpl(user_repository)
        self._game_service = GameServiceImpl(self._repository, user_repository)
        self._auth_service = AuthServiceImpl(
            self._user_service,
            FlaskJwtProvider(),
            AuthSessionRepository(SessionLocal),
        )

        self._app = create_app(self._game_service, self._auth_service, self._user_service)

    def repository(self) -> GameRepository:
        return self._repository

    def game_service(self) -> GameService:
        return self._game_service

    def auth_service(self) -> AuthService:
        return self._auth_service

    def app(self):
        return self._app
