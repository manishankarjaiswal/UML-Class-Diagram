from enum import Enum

from board import Board
from player import Player


class GameStatus(Enum):
    PLAYING = "playing"
    WON = "won"
    DRAW = "draw"


class Game:
    def __init__(self, first: Player, second: Player) -> None:
        if first.symbol == second.symbol:
            raise ValueError("The players need different symbols")
        self.players = [first, second]  # Aggregation: created outside
        self.board = Board()  # Composition: created inside
        self.turn = 0
        self.status = GameStatus.PLAYING
        self.winner: Player | None = None

    def current_player(self) -> Player:
        return self.players[self.turn % 2]

    def play_turn(self) -> int:
        if self.status != GameStatus.PLAYING:
            raise ValueError("The game is over")
        player = self.current_player()
        cell = player.choose_cell(self.board)
        self.board.place(cell, player.symbol)
        if self.board.has_won(player.symbol):
            self.status = GameStatus.WON
            self.winner = player
        elif not self.board.empty_cells():
            self.status = GameStatus.DRAW
        else:
            self.turn += 1
        return cell
