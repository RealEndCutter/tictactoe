from contextlib import contextmanager
from uuid import UUID

from sqlalchemy import Float, Numeric, and_, cast, delete, func, or_, select, union_all
from sqlalchemy.orm import Session, sessionmaker

from backend.datasource.mapper.game_mapper import to_domain, to_entity
from backend.datasource.model.game_entity import GameEntity
from backend.datasource.model.user_entity import UserEntity
from backend.domain.model.game import FINISHED_GAME_STATES, Game
from backend.domain.model.leaderboard_entry import LeaderboardEntry
from backend.domain.service.exceptions import GameError, GameNotFoundError, InvalidPlayer


class GameRepository:
    def __init__(self, session_factory: sessionmaker[Session]):
        self._session_factory = session_factory

    def save(self, game: Game):
        with self._session_factory() as session:
            session.merge(to_entity(game))
            session.commit()

    def get(self, game_id: UUID):
        with self._session_factory() as session:
            entity = session.get(GameEntity, game_id)
            if entity is None:
                return None
            return to_domain(entity)

    def get_available(self, user_id: UUID) -> list[Game]:
        with self._session_factory() as session:
            statement = select(GameEntity).where(
                GameEntity.state == "waiting",
                or_(
                    GameEntity.player_x_id.is_(None),
                    GameEntity.player_x_id != user_id,
                ),
                or_(
                    GameEntity.player_o_id.is_(None),
                    GameEntity.player_o_id != user_id,
                ),
            )

            entities = session.scalars(statement).all()
            return [to_domain(entity) for entity in entities]

    def get_active(self, user_id: UUID) -> list[Game]:
        return self._get_player_games(user_id, ("waiting", "x_step", "o_step"))

    def get_finished(self, user_id: UUID) -> list[Game]:
        return self._get_player_games(user_id, FINISHED_GAME_STATES)

    def get_leaderboard(self, limit: int) -> list[LeaderboardEntry]:
        finished = GameEntity.state.in_(FINISHED_GAME_STATES)
        participants = union_all(
            select(
                GameEntity.player_x_id.label("user_id"),
                (GameEntity.state == "x_won").label("won"),
            ).where(finished),
            select(
                GameEntity.player_o_id.label("user_id"),
                (GameEntity.state == "o_won").label("won"),
            ).where(finished),
        ).subquery()

        wins = func.count().filter(participants.c.won)
        ratio = cast(wins, Numeric) / func.count()
        win_ratio = cast(func.round(ratio, 2), Float).label("win_ratio")
        statement = (
            select(UserEntity.id, UserEntity.login, win_ratio)
            .join(participants, participants.c.user_id == UserEntity.id)
            .group_by(UserEntity.id, UserEntity.login)
            .order_by(ratio.desc(), UserEntity.id)
            .limit(limit)
        )
        with self._session_factory() as session:
            return [
                LeaderboardEntry(user_id, login, ratio)
                for user_id, login, ratio in session.execute(statement)
            ]

    def _get_player_games(self, user_id: UUID, states: tuple[str, ...]) -> list[Game]:
        with self._session_factory() as session:
            statement = select(GameEntity).where(
                GameEntity.state.in_(states),
                or_(
                    GameEntity.player_x_id == user_id,
                    GameEntity.player_o_id == user_id,
                ),
            )
            return [to_domain(entity) for entity in session.scalars(statement)]

    @contextmanager
    def locked_game(self, game_id: UUID):
        with self._session_factory.begin() as session:
            statement = (
                select(GameEntity).where(GameEntity.id == game_id).with_for_update(of=GameEntity)
            )

            entity = session.scalar(statement)
            game = to_domain(entity) if entity is not None else None

            yield game

            if game is not None:
                session.merge(to_entity(game))

    def delete_waiting_games(self, user_id: UUID) -> None:
        with self._session_factory.begin() as session:
            session.execute(
                delete(GameEntity).where(
                    GameEntity.state == "waiting",
                    or_(
                        and_(GameEntity.player_x_id == user_id, GameEntity.player_o_id.is_(None)),
                        and_(GameEntity.player_o_id == user_id, GameEntity.player_x_id.is_(None)),
                    ),
                )
            )

    def delete_by_id(self, game_id: UUID, user_id: UUID) -> None:
        with self._session_factory.begin() as session:
            statement = (
                select(GameEntity).where(GameEntity.id == game_id).with_for_update(of=GameEntity)
            )
            entity = session.scalar(statement)
            if entity is None:
                raise GameNotFoundError()
            if user_id not in (entity.player_x_id, entity.player_o_id):
                raise InvalidPlayer("You are not in this game")
            opponent_id = (
                entity.player_o_id if entity.player_x_id == user_id else entity.player_x_id
            )
            if entity.state != "waiting" or opponent_id is not None:
                raise GameError("Only a room without an opponent can be deleted")

            session.delete(entity)
