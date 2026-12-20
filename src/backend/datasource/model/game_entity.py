import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import ARRAY, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..database import Base
from .user_entity import UserEntity


class GameEntity(Base):
    __tablename__ = "games"

    id: Mapped[uuid.UUID] = mapped_column(UUID, primary_key=True)
    board: Mapped[list[list[int]]] = mapped_column(ARRAY(Integer))
    state: Mapped[str] = mapped_column(String)
    created_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    player_x_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=True
    )
    player_o_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=True
    )

    player_x: Mapped[UserEntity] = relationship(
        foreign_keys=[player_x_id],
        lazy="joined",
    )
    player_o: Mapped[UserEntity] = relationship(
        foreign_keys=[player_o_id],
        lazy="joined",
    )
