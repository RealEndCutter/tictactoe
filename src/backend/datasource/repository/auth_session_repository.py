from datetime import datetime
from uuid import UUID

from sqlalchemy import delete, func, select, update
from sqlalchemy.orm import Session, sessionmaker

from backend.datasource.model.auth_session_entity import AuthSessionEntity


class AuthSessionRepository:
    def __init__(self, sessions: sessionmaker[Session]):
        self._sessions = sessions

    def create(self, session_id: UUID, refresh_id: UUID, expires_at: datetime) -> None:
        with self._sessions.begin() as session:
            session.execute(
                delete(AuthSessionEntity).where(AuthSessionEntity.expires_at <= func.now())
            )
            session.add(
                AuthSessionEntity(id=session_id, refresh_id=refresh_id, expires_at=expires_at)
            )

    def is_active(self, session_id: UUID) -> bool:
        with self._sessions() as session:
            return (
                session.scalar(
                    select(AuthSessionEntity.id).where(
                        AuthSessionEntity.id == session_id,
                        AuthSessionEntity.expires_at > func.now(),
                    )
                )
                is not None
            )

    def rotate(
        self, session_id: UUID, old_refresh_id: UUID, refresh_id: UUID, expires_at: datetime
    ) -> bool:
        with self._sessions.begin() as session:
            statement = (
                update(AuthSessionEntity)
                .where(
                    AuthSessionEntity.id == session_id,
                    AuthSessionEntity.refresh_id == old_refresh_id,
                    AuthSessionEntity.expires_at > func.now(),
                )
                .values(refresh_id=refresh_id, expires_at=expires_at)
                .returning(AuthSessionEntity.id)
            )
            return session.scalar(statement) is not None

    def revoke(self, session_id: UUID) -> None:
        with self._sessions.begin() as session:
            session.execute(delete(AuthSessionEntity).where(AuthSessionEntity.id == session_id))
