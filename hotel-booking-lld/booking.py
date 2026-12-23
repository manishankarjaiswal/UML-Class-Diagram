from enum import Enum

from guest import Guest
from payment import PaymentMethod
from rooms import Room
from stay import Stay


class BookingStatus(Enum):
    CONFIRMED = "confirmed"
    CHECKED_IN = "checked in"
    CHECKED_OUT = "checked out"
    CANCELLED = "cancelled"


class Invoice:
    def __init__(self, booking_id: int, amount: int) -> None:
        self.booking_id = booking_id
        self.amount = amount


class Booking:
    def __init__(
        self, booking_id: int, guest: Guest, room: Room, stay: Stay, amount: int
    ) -> None:
        self.booking_id = booking_id
        self.guest = guest  # Association: saved, not owned
        self.room = room  # Association: saved, not owned
        self.stay = stay  # Association: saved, not owned
        self.amount = amount
        self.status = BookingStatus.CONFIRMED
        self.invoice: Invoice | None = None

    def blocks(self, room: Room, stay: Stay) -> bool:
        is_active = self.status in (BookingStatus.CONFIRMED, BookingStatus.CHECKED_IN)
        return is_active and self.room is room and self.stay.overlaps(stay)

    def check_in(self) -> None:
        if self.status != BookingStatus.CONFIRMED:
            raise ValueError("Only a confirmed booking can check in")
        self.status = BookingStatus.CHECKED_IN

    def cancel(self) -> None:
        if self.status != BookingStatus.CONFIRMED:
            raise ValueError("Only a confirmed booking can be cancelled")
        self.status = BookingStatus.CANCELLED

    def check_out(self, method: PaymentMethod) -> Invoice:
        if self.status != BookingStatus.CHECKED_IN:
            raise ValueError("Only a checked-in booking can check out")
        method.pay(self.amount)  # Dependency: used, not saved
        self.status = BookingStatus.CHECKED_OUT
        self.invoice = Invoice(self.booking_id, self.amount)  # Composition
        return self.invoice
