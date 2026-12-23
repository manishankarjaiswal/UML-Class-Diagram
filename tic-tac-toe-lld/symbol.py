from enum import Enum


class Symbol(Enum):
    X = "X"
    O = "O"

    def rival(self) -> "Symbol":
        return Symbol.O if self == Symbol.X else Symbol.X
