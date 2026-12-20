from backend.domain.model.game_board import Cell, GameBoard

from .winner import get_winner


def _player(board: GameBoard):
    xo_count = {Cell.X: 0, Cell.O: 0}

    for row in board.field:
        for n in row:
            if n in xo_count:
                xo_count[n] += 1

    return Cell.O if xo_count[Cell.X] > xo_count[Cell.O] else Cell.X


def _actions(board: GameBoard):
    actions = []
    for i in range(board.size):
        for j in range(board.size):
            if board.field[i][j] == Cell.EMPTY:
                actions.append((i, j))

    return actions


def _evaluate(board: GameBoard, alpha: float = float("-inf"), beta: float = float("inf")):
    if (value := get_winner(board)) is not None:
        return int(value)

    p = _player(board)
    best = float("-inf") if p == Cell.X else float("inf")

    for i, j in _actions(board):
        board.field[i][j] = p
        score = _evaluate(board, alpha, beta)
        board.field[i][j] = Cell.EMPTY

        if p == Cell.X:
            best = max(best, score)
            alpha = max(alpha, best)
        else:
            best = min(best, score)
            beta = min(beta, best)

        if alpha >= beta:
            break
    return best


def minimax(board: GameBoard) -> tuple[int, int] | None:
    work = GameBoard(field=[row[:] for row in board.field])
    p = _player(work)

    best_score = float("-inf") if p == Cell.X else float("inf")
    best_move = None

    for i, j in _actions(work):
        work.field[i][j] = p

        if p == Cell.X:
            score = _evaluate(work, alpha=best_score)
            if score > best_score:
                best_score, best_move = score, (i, j)
        else:
            score = _evaluate(work, beta=best_score)
            if score < best_score:
                best_score, best_move = score, (i, j)

        work.field[i][j] = Cell.EMPTY

    return best_move
