import uuid

from backend.domain.model.user import User
from backend.domain.service.user_service import UserService

from ..repository.user_repository import UserRepository


class UserServiceImpl(UserService):
    def __init__(self, repository: UserRepository):
        self._repository = repository

    def create(self, user: User) -> bool:
        return self._repository.create(user)

    def get_by_id(self, id: uuid.UUID) -> User | None:
        return self._repository.get_by_id(id)

    def get_by_login(self, login: str) -> User | None:
        return self._repository.get_by_login(login)
