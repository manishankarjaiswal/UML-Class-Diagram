from computer_player import ComputerPlayer
from game import Game, GameStatus
from human_player import HumanPlayer
from symbol import Symbol


def main() -> None:
    you = HumanPlayer("You", Symbol.X)
    computer = ComputerPlayer("Computer", Symbol.O)
    game = Game(you, computer)

    while game.status == GameStatus.PLAYING:
        player = game.current_player()
        cell = game.play_turn()
        print(f"{player.name} chose {cell}\n")

    print(game.board.show())
    print(f"Winner: {game.winner.name}" if game.winner else "It is a draw")


if __name__ == "__main__":
    main()
