from datetime import datetime
from enum import Enum

from movie import Movie
from seats import Seat
from theatre import Screen


class SeatStatus(Enum):
    FREE = "free"
    HELD = "held"
    BOOKED = "booked"


class ShowSeat:
    def __init__(self, seat: Seat) -> None:
        self.seat = seat  # Association: saved, not owned
        self.status = SeatStatus.FREE

    def hold(self) -> None:
        if self.status != SeatStatus.FREE:
            raise ValueError("Only a free seat can be held")
        self.status = SeatStatus.HELD

    def book(self) -> None:
        if self.status != SeatStatus.HELD:
            raise ValueError("Only a held seat can be booked")
        self.status = SeatStatus.BOOKED

    def release(self) -> None:
        if self.status != SeatStatus.HELD:
            raise ValueError("Only a held seat can be released")
        self.status = SeatStatus.FREE


class Show:
    def __init__(self, movie: Movie, screen: Screen, start_time: datetime) -> None:
        self.movie = movie  # Association: saved, not owned
        self.screen = screen  # Association: saved, not owned
        self.start_time = start_time
        self.show_seats = [ShowSeat(seat) for seat in screen.seats]  # Composition

    def free_seats(self) -> list[str]:
        return [s.seat.name for s in self.show_seats if s.status == SeatStatus.FREE]

    def hold_seats(self, seat_names: list[str]) -> list[ShowSeat]:
        chosen = [s for s in self.show_seats if s.seat.name in seat_names]
        if not chosen or len(chosen) != len(seat_names):
            raise ValueError("Please choose valid seats")
        if any(s.status != SeatStatus.FREE for s in chosen):
            raise ValueError("One of these seats is already taken")
        for show_seat in chosen:
            show_seat.hold()
        return chosen
