from uuid import UUID

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session, sessionmaker

from backend.datasource.mapper.user_mapper import User, UserEntity, to_domain
from backend.domain.model.user import COMPUTER_ID, COMPUTER_LOGIN


class UserRepository:
    def __init__(self, session_factory: sessionmaker[Session]):
        self._session_factory = session_factory

    def create(self, user: User) -> bool:
        with self._session_factory.begin() as session:
            statement = (
                insert(UserEntity)
                .values(id=user.id, login=user.login, password=user.password)
                .on_conflict_do_nothing(index_elements=[UserEntity.login])
                .returning(UserEntity.id)
            )
            return session.scalar(statement) is not None

    def get_by_id(self, user_id: UUID) -> User | None:
        with self._session_factory() as session:
            entity = session.get(UserEntity, user_id)
            if entity is None:
                return None
            return to_domain(entity)

    def get_by_login(self, login: str) -> User | None:
        with self._session_factory() as session:
            entity = session.scalar(select(UserEntity).where(UserEntity.login == login))
            return to_domain(entity) if entity is not None else None

    def ensure_computer(self) -> None:
        with self._session_factory.begin() as session:
            session.execute(
                insert(UserEntity)
                .values(
                    id=COMPUTER_ID,
                    login=COMPUTER_LOGIN,
                    password="_",
                )
                .on_conflict_do_nothing()
            )
            computer = session.get(UserEntity, COMPUTER_ID)
            if computer is None or computer.login != COMPUTER_LOGIN:
                raise RuntimeError(
                    "Could not initialize the computer account: ID or login is occupied"
                )
