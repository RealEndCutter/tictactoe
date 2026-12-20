from backend.domain.model.user import User

from ..model.user_entity import UserEntity


def to_domain(entity: UserEntity) -> User:
    return User(id=entity.id, login=entity.login, password=entity.password)
