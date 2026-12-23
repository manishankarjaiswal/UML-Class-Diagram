from abc import ABC, abstractmethod

from board import Board
from symbol import Symbol


class Player(ABC):
    def __init__(self, name: str, symbol: Symbol) -> None:
        self.name = name
        self.symbol = symbol

    @abstractmethod
    def choose_cell(self, board: Board) -> int:  # Dependency: used, not saved
        """Every kind of player must provide this."""
