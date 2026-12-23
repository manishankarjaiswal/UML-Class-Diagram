"""Run with: python3 -m unittest"""

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from board import LINES, Board
from computer_player import ComputerPlayer
from game import Game, GameStatus
from human_player import HumanPlayer
from main import main
from player import Player
from symbol import Symbol

X, O = Symbol.X, Symbol.O


class ListPlayer(Player):
    """Plays the cells from a list, so that tests need no typing."""

    def __init__(self, name, symbol, cells):
        super().__init__(name, symbol)
        self.cells = iter(cells)

    def choose_cell(self, board):
        return next(self.cells)


def make_board(x_cells=(), o_cells=()):
    board = Board()
    for symbol, cells in ((X, x_cells), (O, o_cells)):
        for cell in cells:
            board.place(cell, symbol)
    return board


def make_game(x_cells, o_cells):
    return Game(ListPlayer("Asha", X, x_cells), ListPlayer("Ravi", O, o_cells))


def play(game):
    while game.status == GameStatus.PLAYING:
        game.play_turn()
    return game


class BoardTests(unittest.TestCase):
    def test_all_eight_lines_win(self):
        self.assertEqual(len(set(LINES)), 8)
        for line in LINES:
            with self.subTest(line=line):
                board = make_board(x_cells=line)
                self.assertTrue(board.has_won(X))
                self.assertFalse(board.has_won(O))

    def test_mixed_line_does_not_win(self):
        board = make_board(x_cells=(1, 2), o_cells=(3,))
        self.assertFalse(board.has_won(X) or board.has_won(O))

    def test_wrong_cell_is_rejected(self):
        board = make_board(x_cells=(5,))
        for cell in (0, 10, -1, 5):
            with self.subTest(cell=cell), self.assertRaises(ValueError):
                board.place(cell, O)
        self.assertEqual(board.empty_cells(), [1, 2, 3, 4, 6, 7, 8, 9])

    def test_show_gives_symbols_and_free_numbers(self):
        board = make_board(x_cells=(1,), o_cells=(5,))
        line = "\n---+---+---\n"
        expected = line.join((" X | 2 | 3", " 4 | O | 6", " 7 | 8 | 9"))
        self.assertEqual(board.show(), expected)


class ComputerPlayerTests(unittest.TestCase):
    def choose(self, x_cells, o_cells):
        board = make_board(x_cells, o_cells)
        return ComputerPlayer("Computer", O).choose_cell(board)

    def test_takes_the_middle_first(self):
        self.assertEqual(self.choose((1,), ()), 5)

    def test_blocks_the_rival(self):
        self.assertEqual(self.choose((4, 5), (1,)), 6)

    def test_winning_is_better_than_blocking(self):
        self.assertEqual(self.choose((1, 2, 9), (4, 5)), 6)

    def test_never_chooses_a_taken_cell(self):
        self.assertEqual(self.choose((5,), ()), 1)


class HumanPlayerTests(unittest.TestCase):
    def test_asks_again_after_a_wrong_answer(self):
        board = make_board(o_cells=(5,))
        typed = ["hello", "", "0", "10", "-1", "²", "5", "3"]
        output = io.StringIO()
        with patch("builtins.input", side_effect=typed), redirect_stdout(output):
            cell = HumanPlayer("You", X).choose_cell(board)
        self.assertEqual(cell, 3)
        self.assertEqual(output.getvalue().count("Please choose"), 7)
        self.assertIn(board.show(), output.getvalue())


class GameTests(unittest.TestCase):
    def test_players_take_turns(self):
        game = make_game([1], [5])
        self.assertEqual(game.current_player().name, "Asha")
        game.play_turn()
        self.assertEqual(game.current_player().name, "Ravi")
        game.play_turn()
        self.assertEqual(game.current_player().name, "Asha")
        self.assertEqual(game.board.cells[0], X)
        self.assertEqual(game.board.cells[4], O)

    def test_first_player_can_win(self):
        game = play(make_game([1, 2, 3], [4, 5]))
        self.assertEqual(game.status, GameStatus.WON)
        self.assertEqual(game.winner.name, "Asha")

    def test_second_player_can_win(self):
        game = play(make_game([1, 2, 9], [4, 5, 6]))
        self.assertEqual(game.winner.name, "Ravi")

    def test_draw(self):
        game = play(make_game([1, 3, 4, 8, 9], [2, 5, 6, 7]))
        self.assertEqual(game.status, GameStatus.DRAW)
        self.assertIsNone(game.winner)

    def test_win_on_the_last_cell_is_not_a_draw(self):
        game = play(make_game([1, 2, 6, 7, 3], [4, 5, 8, 9]))
        self.assertEqual(game.board.empty_cells(), [])
        self.assertEqual(game.status, GameStatus.WON)

    def test_no_moves_after_the_end(self):
        won = play(make_game([1, 2, 3], [4, 5, 6]))
        draw = play(make_game([1, 3, 4, 8, 9], [2, 5, 6, 7]))
        for game in (won, draw):
            with self.subTest(status=game.status):
                with self.assertRaisesRegex(ValueError, "The game is over"):
                    game.play_turn()

    def test_wrong_move_does_not_lose_the_turn(self):
        game = make_game([1, 2], [1, 5])
        game.play_turn()
        with self.assertRaises(ValueError):
            game.play_turn()
        self.assertEqual(game.current_player().name, "Ravi")

    def test_players_need_different_symbols(self):
        with self.assertRaises(ValueError):
            Game(ComputerPlayer("One", X), ComputerPlayer("Two", X))

    def test_two_computers_finish_a_game(self):
        game = play(Game(ComputerPlayer("One", X), ComputerPlayer("Two", O)))
        self.assertNotEqual(game.status, GameStatus.PLAYING)


class MainTests(unittest.TestCase):
    def run_main(self, typed):
        output = io.StringIO()
        with patch("builtins.input", side_effect=typed), redirect_stdout(output):
            main()
        return output.getvalue()

    def test_sample_game_from_the_readme(self):
        output = self.run_main(["1", "9", "7", "4"])
        self.assertTrue(output.endswith(" X | O | X\nWinner: You\n"))

    def test_draw_is_announced(self):
        output = self.run_main(["1", "2", "7", "6", "8"])
        self.assertTrue(output.endswith("It is a draw\n"))


if __name__ == "__main__":
    unittest.main()
