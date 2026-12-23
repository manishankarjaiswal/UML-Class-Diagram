from symbol import Symbol

LINES = (
    (1, 2, 3), (4, 5, 6), (7, 8, 9),  # Rows
    (1, 4, 7), (2, 5, 8), (3, 6, 9),  # Columns
    (1, 5, 9), (3, 5, 7),  # Diagonals
)


class Board:
    def __init__(self) -> None:
        self.cells: list[Symbol | None] = [None] * 9

    def empty_cells(self) -> list[int]:
        return [n for n, symbol in enumerate(self.cells, start=1) if symbol is None]

    def place(self, cell: int, symbol: Symbol) -> None:
        if cell not in self.empty_cells():
            raise ValueError("This cell is not free")
        self.cells[cell - 1] = symbol

    def has_won(self, symbol: Symbol) -> bool:
        return any(self.count(line, symbol) == 3 for line in LINES)

    def count(self, line: tuple[int, ...], symbol: Symbol) -> int:
        return sum(self.cells[cell - 1] == symbol for cell in line)

    def show(self) -> str:
        texts = [s.value if s else str(n) for n, s in enumerate(self.cells, start=1)]
        rows = [f" {' | '.join(texts[i:i + 3])}" for i in (0, 3, 6)]
        return "\n---+---+---\n".join(rows)
