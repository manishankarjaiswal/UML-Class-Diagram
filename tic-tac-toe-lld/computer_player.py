from board import LINES, Board
from player import Player
from symbol import Symbol

BEST_CELLS = (5, 1, 3, 7, 9, 2, 4, 6, 8)  # Middle, then corners, then sides


class ComputerPlayer(Player):  # Inheritance: ComputerPlayer is a Player
    def choose_cell(self, board: Board) -> int:
        for symbol in (self.symbol, self.symbol.rival()):  # First win, then block
            cell = self.find_last_cell(board, symbol)
            if cell is not None:
                return cell
        return next(cell for cell in BEST_CELLS if cell in board.empty_cells())

    def find_last_cell(self, board: Board, symbol: Symbol) -> int | None:
        for line in LINES:
            free = [cell for cell in line if cell in board.empty_cells()]
            if len(free) == 1 and board.count(line, symbol) == 2:
                return free[0]
        return None
