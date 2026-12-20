from backend.domain.model.game_board import Cell, GameBoard

from .exceptions import InvalidBoardError
from .minimax import minimax
from .winner import get_winner


def find_best_move(board: GameBoard) -> tuple[int, int] | None:
    if board.empty_left() == board.size**2:
        return (0, 0)

    return minimax(board)


def validate_move(previous: GameBoard, current: GameBoard, player_cell: Cell) -> None:

    size = previous.size

    # Board validation
    if not isinstance(current.field, list) or len(current.field) != size:
        raise InvalidBoardError(f"Invalid board size: expected {size} rows")

    for i, row in enumerate(current.field):
        if not isinstance(row, list) or len(row) != size:
            raise InvalidBoardError(f"Invalid board size: row {i} must contain {size} cells")

    for i, row in enumerate(current.field):
        for j, cell in enumerate(row):
            if (
                not isinstance(cell, int)
                or isinstance(cell, bool)
                or cell not in (Cell.EMPTY, Cell.X, Cell.O)
            ):
                raise InvalidBoardError(f"Invalid value at ({i}, {j}): a cell must be 0, 1 or 2")

    if get_winner(previous) is not None:
        raise InvalidBoardError("Game is over")

    new_cells = []
    for i in range(size):
        for j in range(size):
            p_cell = previous.field[i][j]
            c_cell = current.field[i][j]

            if p_cell != Cell.EMPTY and c_cell != p_cell:
                raise InvalidBoardError(f"Cell ({i}, {j}) is already taken and cannot be changed")
            if p_cell == Cell.EMPTY and c_cell != Cell.EMPTY:
                new_cells.append((i, j))

    if not new_cells:
        raise InvalidBoardError("No move made: place exactly one mark")
    if len(new_cells) > 1:
        raise InvalidBoardError(
            f"Too many moves: {len(new_cells)} marks added, only one is allowed"
        )

    i, j = new_cells[0]
    if current.field[i][j] != player_cell:
        raise InvalidBoardError(f"Wrong mark at ({i}, {j}): you play {Cell(player_cell)!s}")
