import uuid

from backend.datasource.repository.game_repository import GameRepository
from backend.datasource.repository.user_repository import UserRepository
from backend.domain.model.game import BOARD_SIZE, Cell, Game, GameBoard
from backend.domain.model.leaderboard_entry import LeaderboardEntry
from backend.domain.model.user import COMPUTER_ID
from backend.domain.service.exceptions import (
    GameError,
    GameNotFoundError,
    InvalidBoardError,
    InvalidPlayer,
    NotYourTurnError,
    PlayerNotFoundError,
)
from backend.domain.service.game_rules import find_best_move, validate_move
from backend.domain.service.game_service import GameService
from backend.domain.service.winner import Winner, get_winner


class GameServiceImpl(GameService):
    def __init__(self, repository: GameRepository, users: UserRepository):
        self._repository = repository
        self._users = users

    def make_computer_move(self, game: Game) -> Game:

        move = find_best_move(game.board)
        computer_cell = Cell.X if game.player_x.id == COMPUTER_ID else Cell.O
        game.board.put_cell_at(*move, computer_cell)

        if computer_cell == Cell.X:
            game.set_state_step_o()
        else:
            game.set_state_step_x()

        self.update_game_state(game)

        return game

    def validate_board(self, game: Game) -> None:
        prev_game = self._repository.get(game.id)

        if prev_game is None:
            if game.player_o is not None and game.player_o.id != COMPUTER_ID:
                if game.board.empty_left() != BOARD_SIZE**2:
                    raise InvalidBoardError(
                        "Playing O: the first request must contain an empty board"
                    )
                return

            validate_move(GameBoard(BOARD_SIZE), game.board, Cell.X)
            return

        if prev_game.state not in ("x_step", "o_step"):
            raise GameError("Game is not accepting moves")
        player_cell = Cell.X if prev_game.state == "x_step" else Cell.O
        validate_move(prev_game.board, game.board, player_cell)

    def is_game_over(self, game: Game) -> bool:
        return get_winner(game.board) is not None

    def update_game_state(self, game: Game) -> None:
        winner = get_winner(game.board)

        if winner == Winner.DRAW:
            game.set_state_draw()
        elif winner == Winner.PLAYER_X:
            game.set_state_x_won()
        elif winner == Winner.PLAYER_O:
            game.set_state_o_won()

    def create_game(self, user_id: uuid.UUID, sign: Cell, mode: str = "computer") -> Game:
        if mode not in ("human", "computer"):
            raise ValueError("Unknown game mode")

        user = self._users.get_by_id(user_id)

        if user is None or user.id == COMPUTER_ID:
            raise InvalidPlayer(f"Forbidden player with id: {user_id}")

        opponent = None

        if mode == "computer":
            opponent = self._users.get_by_id(COMPUTER_ID)

            if opponent is None:
                raise RuntimeError("Computer user not found")

        game = Game(
            player_x=user if sign == Cell.X else opponent,
            player_o=user if sign == Cell.O else opponent,
        )

        if mode == "human":
            game.set_state_waiting()
        else:
            game.set_state_step_x()

            if sign == Cell.O:
                self.make_computer_move(game)

        self._repository.save(game)
        return game

    def join_game(self, game_id: uuid.UUID, user_id: uuid.UUID) -> Game:
        with self._repository.locked_game(game_id) as game:
            if game is None:
                raise GameNotFoundError(f"Cannot find game with id: {game_id}")

            if not game.is_available():
                raise GameError(f"Game with id {game_id} has status {game.state}")

            user = self._users.get_by_id(user_id)

            if user is None:
                raise PlayerNotFoundError(f"Cannot find player with id: {user_id}")

            if user_id == COMPUTER_ID:
                raise InvalidPlayer("Computer cannot join this way")

            if game.has_player(user_id):
                raise GameError("You are already in this game")

            if game.player_x is None:
                game.player_x = user
            elif game.player_o is None:
                game.player_o = user
            else:
                raise GameError(f"Game with id {game_id} is full")

            game.set_state_step_x()
        return game

    def make_move(self, game_id: uuid.UUID, user_id: uuid.UUID, board: GameBoard) -> Game:
        with self._repository.locked_game(game_id) as game:
            if game is None:
                raise GameNotFoundError(f"Game {game_id} not found")

            if not game.has_player(user_id):
                raise InvalidPlayer("You are not in this game")

            if game.state not in ("x_step", "o_step"):
                raise GameError("Game is not accepting moves")

            if game.player_x is None or game.player_o is None:
                raise GameError("Game is missing a player")

            player_cell = Cell.X if game.player_x.id == user_id else Cell.O
            expected_state = "x_step" if player_cell == Cell.X else "o_step"
            if game.state != expected_state:
                raise NotYourTurnError()

            validate_move(game.board, board, player_cell)
            game.board = board

            if self.is_game_over(game):
                self.update_game_state(game)
            elif game.has_computer():
                self.make_computer_move(game)
            elif player_cell == Cell.X:
                game.set_state_step_o()
            else:
                game.set_state_step_x()

        return game

    def get_game(self, game_id: uuid.UUID, user_id: uuid.UUID) -> Game:
        game = self._repository.get(game_id)

        if game is None:
            raise GameNotFoundError(f"Game {game_id} not found")

        if not game.has_player(user_id):
            raise InvalidPlayer("You are not in this game")

        return game

    def resign_game(self, game_id: uuid.UUID, user_id: uuid.UUID) -> Game:
        with self._repository.locked_game(game_id) as game:
            if game is None:
                raise GameNotFoundError(f"Game {game_id} not found")
            if not game.has_player(user_id):
                raise InvalidPlayer("You are not in this game")
            if (
                game.state not in ("x_step", "o_step")
                or game.player_x is None
                or game.player_o is None
            ):
                raise GameError("Only a started game can be resigned")

            if game.player_x.id == user_id:
                game.set_state_o_won()
            else:
                game.set_state_x_won()

        return game

    def get_available_games(self, user_id: uuid.UUID) -> list[Game]:
        return self._repository.get_available(user_id)

    def get_active_games(self, user_id: uuid.UUID) -> list[Game]:
        return self._repository.get_active(user_id)

    def get_finished_games(self, user_id: uuid.UUID) -> list[Game]:
        return self._repository.get_finished(user_id)

    def get_leaderboard(self, limit: int) -> list[LeaderboardEntry]:
        return self._repository.get_leaderboard(limit)

    def delete_waiting_games(self, user_id: uuid.UUID) -> None:
        self._repository.delete_waiting_games(user_id)

    def delete_game_by_id(self, game_id: uuid.UUID, user_id: uuid.UUID) -> None:
        self._repository.delete_by_id(game_id, user_id)
