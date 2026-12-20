import uuid
from datetime import datetime, timezone

from .game_board import Cell, GameBoard
from .user import COMPUTER_ID, User

BOARD_SIZE = 3
FINISHED_GAME_STATES = ("draw", "x_won", "o_won")


class Game:
    def __init__(
        self,
        player_x: User | None,
        player_o: User | None,
        id: uuid.UUID | None = None,
        board: GameBoard | None = None,
    ):

        self.id = uuid.uuid4() if id is None else id
        self.created_at: datetime | None = datetime.now(timezone.utc)
        self.player_x = player_x
        self.player_o = player_o
        self.board = GameBoard(BOARD_SIZE) if board is None else board
        self.set_state_waiting()

    def has_player(self, user_id: uuid.UUID) -> bool:
        return any(
            player is not None and player.id == user_id for player in (self.player_x, self.player_o)
        )

    def has_computer(self) -> bool:
        return self.has_player(COMPUTER_ID)

    def player_x_move(self, row, col):
        self.board.put_cell_at(row, col, Cell.X)

    def player_o_move(self, row, col):
        self.board.put_cell_at(row, col, Cell.O)

    def set_state_o_won(self):
        self.state = "o_won"

    def set_state_x_won(self):
        self.state = "x_won"

    def set_state_draw(self):
        self.state = "draw"

    def set_state_waiting(self):
        self.state = "waiting"

    def set_state_step_x(self):
        self.state = "x_step"

    def set_state_step_o(self):
        self.state = "o_step"

    def is_available(self) -> bool:
        return self.state == "waiting"

    def is_finished(self):
        return self.state in FINISHED_GAME_STATES
