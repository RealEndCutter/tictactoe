from enum import IntEnum

from backend.domain.model.game_board import Cell, GameBoard


class Winner(IntEnum):
    PLAYER_X = 1
    PLAYER_O = -1
    DRAW = 0


def check_row(row: set) -> Winner | None:
    if len(row) == 1 and (el := row.pop()) != Cell.EMPTY:
        return Winner.PLAYER_X if el == Cell.X else Winner.PLAYER_O
    return None


def get_winner(board: GameBoard) -> Winner | None:
    field = board.field
    size = board.size

    for row in field:
        res = check_row(set(row))
        if res:
            return res

    for column in range(size):
        res = check_row({row[column] for row in field})
        if res:
            return res

    res = check_row({field[k][k] for k in range(size)})
    if res:
        return res

    res = check_row({field[k][size - k - 1] for k in range(size)})
    if res:
        return res

    return Winner.DRAW if board.empty_left() == 0 else None
