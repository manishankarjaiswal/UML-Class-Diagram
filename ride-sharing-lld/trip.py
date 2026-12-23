from enum import Enum

from location import Location
from payment import PaymentMethod
from people import Driver, Rider


class TripStatus(Enum):
    BOOKED = "booked"
    STARTED = "started"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class Receipt:
    def __init__(self, trip_id: int, amount: float) -> None:
        self.trip_id = trip_id
        self.amount = amount


class Trip:
    def __init__(
        self, trip_id: int, rider: Rider, driver: Driver, drop: Location, fare: float
    ) -> None:
        self.trip_id = trip_id
        self.rider = rider  # Association: saved, not owned
        self.driver = driver  # Association: saved, not owned
        self.drop = drop
        self.fare = fare
        self.status = TripStatus.BOOKED
        self.receipt: Receipt | None = None

    def start(self) -> None:
        if self.status != TripStatus.BOOKED:
            raise ValueError("Only a booked trip can start")
        self.status = TripStatus.STARTED

    def cancel(self) -> None:
        if self.status != TripStatus.BOOKED:
            raise ValueError("Only a booked trip can be cancelled")
        self.status = TripStatus.CANCELLED
        self.driver.is_available = True

    def complete(self) -> None:
        if self.status != TripStatus.STARTED:
            raise ValueError("Only a started trip can be completed")
        self.status = TripStatus.COMPLETED
        self.driver.location = self.drop
        self.driver.is_available = True

    def pay(self, method: PaymentMethod) -> None:
        if self.status != TripStatus.COMPLETED:
            raise ValueError("Only a completed trip can be paid")
        if self.receipt is not None:
            raise ValueError("This trip is already paid")
        method.pay(self.fare)  # Dependency: used, not saved
        self.receipt = Receipt(self.trip_id, self.fare)  # Composition
