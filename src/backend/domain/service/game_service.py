from abc import ABC, abstractmethod
from uuid import UUID

from ..model.game import Cell, Game, GameBoard
from ..model.leaderboard_entry import LeaderboardEntry


class GameService(ABC):
    @abstractmethod
    def make_computer_move(self, game: Game) -> Game:
        pass

    @abstractmethod
    def validate_board(self, game: Game) -> None:
        pass

    @abstractmethod
    def is_game_over(self, game: Game) -> bool:
        pass

    @abstractmethod
    def update_game_state(self, game: Game) -> None:
        pass

    @abstractmethod
    def create_game(self, user_id: UUID, sign: Cell, mode: str = "computer") -> Game:
        pass

    @abstractmethod
    def join_game(self, game_id: UUID, user_id: UUID) -> Game:
        pass

    @abstractmethod
    def make_move(self, game_id: UUID, user_id: UUID, board: GameBoard) -> Game:
        pass

    @abstractmethod
    def resign_game(self, game_id: UUID, user_id: UUID) -> Game:
        pass

    @abstractmethod
    def get_game(self, game_id: UUID, user_id: UUID) -> Game:
        pass

    @abstractmethod
    def get_available_games(self, user_id: UUID) -> list[Game]:
        pass

    @abstractmethod
    def get_active_games(self, user_id: UUID) -> list[Game]:
        pass

    @abstractmethod
    def get_finished_games(self, user_id: UUID) -> list[Game]:
        pass

    @abstractmethod
    def get_leaderboard(self, limit: int) -> list[LeaderboardEntry]:
        pass

    @abstractmethod
    def delete_waiting_games(self, user_id: UUID) -> None:
        pass

    @abstractmethod
    def delete_game_by_id(self, game_id: UUID, user_id: UUID) -> None:
        pass
