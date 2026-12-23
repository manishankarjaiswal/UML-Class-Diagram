from board import Board
from player import Player


class HumanPlayer(Player):  # Inheritance: HumanPlayer is a Player
    def choose_cell(self, board: Board) -> int:
        print(board.show())
        while True:
            text = input(f"{self.name} ({self.symbol.value}), choose a cell: ")
            if text.isdecimal() and int(text) in board.empty_cells():
                return int(text)
            print("Please choose the number of a free cell")
