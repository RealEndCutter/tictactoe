import pytest

from backend.domain.model.game_board import Cell, GameBoard
from backend.domain.service.exceptions import InvalidBoardError
from backend.domain.service.game_rules import find_best_move, validate_move
from backend.domain.service.winner import Winner, get_winner


@pytest.mark.parametrize(("field", "result"), [
    ([[1, 1, 1], [2, 0, 2], [0, 0, 0]], Winner.PLAYER_X),
    ([[2, 1, 1], [2, 1, 0], [2, 0, 0]], Winner.PLAYER_O),
    ([[1, 2, 0], [0, 1, 2], [0, 0, 1]], Winner.PLAYER_X),
    ([[1, 1, 2], [0, 2, 1], [2, 0, 0]], Winner.PLAYER_O),
    ([[1, 2, 1], [1, 2, 2], [2, 1, 1]], Winner.DRAW),
    ([[1, 0, 0], [0, 2, 0], [0, 0, 0]], None),
])
def test_result(field, result):
    assert get_winner(GameBoard(field=field)) is result


@pytest.mark.parametrize("row", [
    [1, 0, 0], [1, 2, 2], [2, 0, 0], [1, 1, 0], [1, True, 0], [1, 3, 0], [1, 2],
])
def test_reject_invalid_move(row):
    previous = GameBoard(3)
    previous.put_cell_at(0, 0, Cell.X)
    current = GameBoard(3)
    current.field[0] = row
    with pytest.raises(InvalidBoardError):
        validate_move(previous, current, Cell.O)


def test_computer_blocks_win_without_changing_board():
    board = GameBoard(field=[[1, 1, 0], [0, 2, 0], [0, 0, 0]])
    assert find_best_move(board) == (0, 2)
    assert board.field == [[1, 1, 0], [0, 2, 0], [0, 0, 0]]
