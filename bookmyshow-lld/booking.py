from enum import Enum

from customer import Customer
from payment import PaymentMethod
from show import Show, ShowSeat


class BookingStatus(Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"


class Ticket:
    def __init__(self, booking_id: int, seat_names: list[str]) -> None:
        self.booking_id = booking_id
        self.seat_names = seat_names


class Booking:
    def __init__(
        self,
        booking_id: int,
        customer: Customer,
        show: Show,
        show_seats: list[ShowSeat],
        amount: int,
    ) -> None:
        self.booking_id = booking_id
        self.customer = customer  # Association: saved, not owned
        self.show = show  # Association: saved, not owned
        self.show_seats = show_seats  # Association: saved, not owned
        self.amount = amount
        self.status = BookingStatus.PENDING
        self.ticket: Ticket | None = None

    def seat_names(self) -> list[str]:
        return [show_seat.seat.name for show_seat in self.show_seats]

    def pay(self, method: PaymentMethod) -> Ticket:
        if self.status != BookingStatus.PENDING:
            raise ValueError("Only a pending booking can be paid")
        method.pay(self.amount)  # Dependency: used, not saved
        for show_seat in self.show_seats:
            show_seat.book()
        self.status = BookingStatus.CONFIRMED
        self.ticket = Ticket(self.booking_id, self.seat_names())  # Composition
        return self.ticket

    def cancel(self) -> None:
        if self.status != BookingStatus.PENDING:
            raise ValueError("Only a pending booking can be cancelled")
        for show_seat in self.show_seats:
            show_seat.release()
        self.status = BookingStatus.CANCELLED
