from abc import ABC, abstractmethod
from uuid import UUID

from ..model.user import User


class UserService(ABC):
    @abstractmethod
    def create(self, user: User) -> bool:
        pass

    @abstractmethod
    def get_by_id(self, id: UUID) -> User | None:
        pass

    @abstractmethod
    def get_by_login(self, login: str) -> User | None:
        pass
