from enum import IntEnum


class Cell(IntEnum):
    EMPTY = 0
    X = 1
    O = 2  # noqa: E741 - the O mark in tic-tac-toe

    def __str__(self) -> str:
        return {Cell.EMPTY: "_", Cell.X: "X", Cell.O: "O"}[self]


class GameBoard:
    def __init__(self, size: int = 0, field=None):
        if field is None:
            self.size = size
            self.field = [[Cell.EMPTY for _ in range(self.size)] for _ in range(self.size)]
        else:
            self.size = len(field)
            self.field = field

    def __str__(self):
        result = []
        for row in self.field:
            str_row = " ".join(str(n) for n in row)
            result.append(str_row)

        return "\n".join(result)

    def put_cell_at(self, row: int, col: int, cell: Cell):
        if row >= self.size or col >= self.size:
            return
        if row < 0 or col < 0:
            return
        if self.field[row][col] != Cell.EMPTY:
            return

        self.field[row][col] = cell

    def empty_left(self):
        return [el for row in self.field for el in row].count(Cell.EMPTY)

    def clear(self):
        self.field = [[Cell.EMPTY for _ in range(self.size)] for _ in range(self.size)]
