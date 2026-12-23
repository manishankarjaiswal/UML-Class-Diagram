# Tic Tac Toe: Low-Level Design Made Simple

*A tic tac toe game you can play against the computer, built in four easy steps, with pictures and Python code.*

The [UML guide](../README.md) taught you the six arrows. This design is small, so it needs **four** of them. That is normal: a good design uses only the arrows it needs. For every arrow, we ask the same question: **why this one?**

**In this folder:** read this page first. Then open the code files in this order:

| File | What is inside |
|---|---|
| [`symbol.py`](symbol.py) | `Symbol`: X or O |
| [`board.py`](board.py) | `Board`, the nine cells |
| [`player.py`](player.py) | `Player`, the parent of all players |
| [`human_player.py`](human_player.py) | `HumanPlayer`, who types a number |
| [`computer_player.py`](computer_player.py) | `ComputerPlayer`, which thinks for itself |
| [`game.py`](game.py) | `GameStatus`, and `Game`, which connects everything |
| [`main.py`](main.py) | Starts a game: you against the computer |
| [`test_tic_tac_toe.py`](test_tic_tac_toe.py) | Small tests |

A line like `from board import Board` means "bring `Board` from the file `board.py`".

To play, open a terminal in this folder (Python 3.10 or newer):

```bash
python3 main.py
```

To run the tests:

```bash
python3 -m unittest
```

## What are we building?

> Two players take turns on a board with 9 cells. One plays X and the other plays O. The first player with three symbols in a line wins. If the board is full and nobody has won, it is a draw.

![An empty board, a board during the game, and a board where X has won](images/01-idea.png)

Four simple rules:

1. X and O take turns, and X goes first when you play.
2. A player can choose only a free cell.
3. Three in a row, column or diagonal wins.
4. After a win or a draw, nobody can move.

We are skipping bigger boards, scores, undo and playing online.

## Find the classes

Look for the **nouns** in the story. They usually become classes.

| In the story | Class |
|---|---|
| X and O | `Symbol` |
| board | `Board` |
| player | `Player`, with `HumanPlayer` and `ComputerPlayer` |
| the game | `Game` |

What about **cell**? It is a noun too, but a cell only holds X, O or nothing. It has no work of its own, so a simple list inside `Board` is enough. Not every noun needs a class.

## Step 1: The board

**File: [`symbol.py`](symbol.py)**

```python
from enum import Enum


class Symbol(Enum):
    X = "X"
    O = "O"

    def rival(self) -> "Symbol":
        return Symbol.O if self == Symbol.X else Symbol.X
```

`Symbol` offers only two values, X and O. We use them everywhere instead of plain text, so a typing mistake like `Symbol.Z` gives an error at once.

There are only eight ways to win:

![The eight winning lines: three rows, three columns and two diagonals](images/02-lines.png)

**File: [`board.py`](board.py)**

```python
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
```

`LINES` is this picture, written as numbers. To check for a win, we count the symbols in each line. If any line has 3, that symbol has won.

Players count cells from 1 to 9, but Python lists count from 0. That is why you see `cell - 1`.

Notice that the board knows nothing about players or turns. It only looks after the cells.

## Step 2: The players

A person types a number. A computer works it out. But the game does not care. It only asks: **which cell do you choose?**

![HumanPlayer and ComputerPlayer inherit from Player, and Player depends on Board](images/03-players.png)

**File: [`player.py`](player.py)**

```python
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
```

`Player` is **abstract**. You cannot create a plain `Player`, because it does not say how to choose a cell. Only its children do.

**File: [`human_player.py`](human_player.py)**

```python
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
```

It keeps asking until the answer is the number of a free cell. Never trust what a person types!

**File: [`computer_player.py`](computer_player.py)**

```python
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
```

The computer thinks in three steps:

1. **Can I win now?** Look for a line with two of my symbols and one free cell.
2. **Can my rival win next?** Look for the same thing with the rival's symbol, and block it.
3. **If not**, take the best free cell: the middle, then a corner, then a side.

**Why these arrows?**

- **ComputerPlayer to Player is inheritance.** "A computer player is a player" sounds right, and it reuses the working `__init__()` of its parent.
- **Why not realization?** Realization is for a parent with **only** promises. `Player` has a promise, `choose_cell()`, but it also has working code that its children share. So we use the solid line.
- **Player to Board is dependency.** A player looks at the board to choose a cell, and does not save it.

## Step 3: The game

Think of `Game` as the referee. It knows whose turn it is and when to stop.

![Game aggregates two Players and is composed of a Board](images/04-game.png)

**File: [`game.py`](game.py)**

```python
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
```

Read `play_turn()` like a story: ask the player for a cell, place the symbol, then check. Did this player win? Is the board full? If neither, it is the next player's turn.

`self.turn % 2` gives 0, 1, 0, 1 and so on. That is how the two players take turns.

![Game states: playing, won and draw](images/05-game-states.png)

*These arrows mean "can move to". They are not class diagram arrows.*

**Why check for a win before a draw?** The ninth move can fill the board **and** make a line. If we checked for a full board first, we would call it a draw by mistake.

**Why these arrows?**

- **Game to Player is aggregation.** The players are created outside and added. When the game ends, they still exist and can play another one.
- **Game to Board is composition.** The game creates its own board, and no other game shares it. A new game gets a new board.

Compare these two lines, because this is the whole difference:

```text
Aggregation:  self.players = [first, second]     # received from outside
Composition:  self.board = Board()               # created inside
```

## The full picture

![Full class diagram of tic tac toe using inheritance, aggregation, composition and dependency](images/06-full-diagram.png)

*Symbol and GameStatus are left out, because they are only small lists of values.*

Start from `Game` at the top and read one line at a time:

- Game **has** two Players, but does not own them. *(aggregation)*
- Game **owns** its Board. *(composition)*
- HumanPlayer and ComputerPlayer **are** Players. *(inheritance)*
- Player **looks at** the Board for a moment. *(dependency)*

**Why not the other two arrows?**

- **Realization:** the only parent here, `Player`, has some working code.
- **Association:** `Game` also remembers the winner, but that is one of the players it already has. A second arrow would add nothing new.

## Step 4: Let's play

**File: [`main.py`](main.py)**

```python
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
```

Here is a full game. The person typed 1, 9, 7 and 4:

```text
 1 | 2 | 3
---+---+---
 4 | 5 | 6
---+---+---
 7 | 8 | 9
You (X), choose a cell: 1
You chose 1

Computer chose 5

 X | 2 | 3
---+---+---
 4 | O | 6
---+---+---
 7 | 8 | 9
You (X), choose a cell: 9
You chose 9

Computer chose 3

 X | 2 | O
---+---+---
 4 | O | 6
---+---+---
 7 | 8 | X
You (X), choose a cell: 7
You chose 7

Computer chose 8

 X | 2 | O
---+---+---
 4 | O | 6
---+---+---
 X | O | X
You (X), choose a cell: 4
You chose 4

 X | 2 | O
---+---+---
 X | O | 6
---+---+---
 X | O | X
Winner: You
```

Look at the third move. Cell 7 makes **two** chances to win at once: 4 for the first column, and 8 for the last row. The computer can block only one. It blocks 8, so 4 wins.

To play with a friend, change one line in `main.py`: write `HumanPlayer("Friend", Symbol.O)` instead of `ComputerPlayer("Computer", Symbol.O)`. The `Game` class does not change at all. That is what a good design gives you.

## Three things to say in an interview

1. **Give each class one job.** "The board looks after cells, the player chooses, and the game is the referee."
2. **Show how easy it is to change.** "A new kind of player is a new class. `Game` stays the same."
3. **Talk about a bigger board.** We check all 8 lines after every move, and that is fine here. For a very big board, keep a running count for each row, column and diagonal, and update only the few that the new move touches.

## Practice time

1. Add a `RandomPlayer` class that chooses any free cell. Did you have to change `Game`? You should not.
2. Add `undo()` to the game. What must you remember about each move?
3. The computer lost the sample game. How would you make a computer that never loses?
4. Which arrow fits: a `Tournament` is given a list of players, and creates its own games?

**Answer for 2:** remember the cell. To undo, make that cell empty, go back one turn, and set the status to `PLAYING` with no winner. Take care: after a win or a draw, `turn` did not go up, so do not take one away.

**Answer for 3:** let it try every possible game from the current board, and choose the move with the best result even if the rival plays perfectly. This is called **minimax**. The board is small, so a computer can check them all.

**Answer for 4:** two arrows. Tournament to Player is aggregation, because the players come from outside. Tournament to Game is composition, because it creates the games itself.

Now close this page and try to draw the full picture from memory. The arrows you miss are the ones to revise.
