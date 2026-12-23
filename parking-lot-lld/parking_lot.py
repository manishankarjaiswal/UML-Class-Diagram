"""Parking lot low-level design. Read README.md first, then run this file."""

# --- imports
import math
from abc import ABC, abstractmethod
from datetime import datetime
from enum import Enum


# --- vehicles
class Size(Enum):
    SMALL = 1
    MEDIUM = 2
    LARGE = 3


class Vehicle:
    def __init__(self, number: str, size: Size) -> None:
        self.number = number
        self.size = size

    def label(self) -> str:
        return f"{type(self).__name__} {self.number}"


class Bike(Vehicle):  # Inheritance: Bike is a Vehicle
    def __init__(self, number: str) -> None:
        super().__init__(number, Size.SMALL)


class Car(Vehicle):  # Inheritance: Car is a Vehicle
    def __init__(self, number: str) -> None:
        super().__init__(number, Size.MEDIUM)


class Truck(Vehicle):  # Inheritance: Truck is a Vehicle
    def __init__(self, number: str) -> None:
        super().__init__(number, Size.LARGE)


# --- spots
class ParkingSpot:
    def __init__(self, name: str, size: Size) -> None:
        self.name = name
        self.size = size
        self.vehicle: Vehicle | None = None  # Association: saved, not owned

    def can_fit(self, vehicle: Vehicle) -> bool:
        return self.vehicle is None and self.size.value >= vehicle.size.value

    def park(self, vehicle: Vehicle) -> None:
        if not self.can_fit(vehicle):
            raise ValueError("This vehicle cannot park here")
        self.vehicle = vehicle

    def leave(self) -> None:
        self.vehicle = None


class ParkingFloor:
    def __init__(self, number: int, sizes: list[Size]) -> None:
        self.number = number
        self.spots = [  # Composition: the floor creates its spots
            ParkingSpot(f"F{number}-S{position}", size)
            for position, size in enumerate(sizes, start=1)
        ]

    def spots_for(self, vehicle: Vehicle) -> list[ParkingSpot]:
        return [spot for spot in self.spots if spot.can_fit(vehicle)]


# --- ticket
class Receipt:
    def __init__(self, ticket_id: int, amount: int) -> None:
        self.ticket_id = ticket_id
        self.amount = amount


class Ticket:
    def __init__(
        self, ticket_id: int, vehicle: Vehicle, spot: ParkingSpot, entry_time: datetime
    ) -> None:
        self.ticket_id = ticket_id
        self.vehicle = vehicle  # Association: saved, not owned
        self.spot = spot  # Association: saved, not owned
        self.entry_time = entry_time
        self.receipt: Receipt | None = None

    def hours(self, exit_time: datetime) -> int:
        if exit_time < self.entry_time:
            raise ValueError("Exit time cannot be before entry time")
        seconds = (exit_time - self.entry_time).total_seconds()
        return max(1, math.ceil(seconds / 3600))

    def close(self, amount: int) -> Receipt:
        self.receipt = Receipt(self.ticket_id, amount)  # Composition
        self.spot.leave()
        return self.receipt


# --- pricing
class PricingStrategy(ABC):
    @abstractmethod
    def fee(self, size: Size, hours: int) -> int:
        """Every pricing rule must provide this."""


class HourlyPricing(PricingStrategy):  # Realization
    def fee(self, size: Size, hours: int) -> int:
        rates = {Size.SMALL: 20, Size.MEDIUM: 40, Size.LARGE: 60}
        return rates[size] * hours


class FlatPricing(PricingStrategy):  # Realization
    def fee(self, size: Size, hours: int) -> int:
        return 100


# --- payment
class PaymentMethod(ABC):
    @abstractmethod
    def pay(self, amount: int) -> None:
        """Every payment method must provide this."""


class UpiPayment(PaymentMethod):  # Realization
    def pay(self, amount: int) -> None:
        print(f"Paid Rs {amount} using UPI")


class CashPayment(PaymentMethod):  # Realization
    def pay(self, amount: int) -> None:
        print(f"Paid Rs {amount} in cash")


# --- lot
class Attendant:
    def __init__(self, name: str) -> None:
        self.name = name


class ParkingLot:
    def __init__(self, pricing: PricingStrategy) -> None:
        self.pricing = pricing  # Association: saved, not owned
        self.attendants: list[Attendant] = []
        self.floors: list[ParkingFloor] = []
        self.tickets: list[Ticket] = []

    def add_attendant(self, attendant: Attendant) -> None:
        self.attendants.append(attendant)  # Aggregation: created outside

    def add_floor(self, sizes: list[Size]) -> None:
        self.floors.append(ParkingFloor(len(self.floors) + 1, sizes))  # Composition

    def find_spot(self, vehicle: Vehicle) -> ParkingSpot:
        spots = [spot for floor in self.floors for spot in floor.spots_for(vehicle)]
        if not spots:
            raise ValueError("No spot is available")
        return min(spots, key=lambda spot: spot.size.value)

    def enter(self, vehicle: Vehicle, entry_time: datetime) -> Ticket:
        spot = self.find_spot(vehicle)
        ticket = Ticket(len(self.tickets) + 1, vehicle, spot, entry_time)  # Composition
        spot.park(vehicle)
        self.tickets.append(ticket)
        return ticket

    def exit(
        self, ticket: Ticket, method: PaymentMethod, exit_time: datetime
    ) -> Receipt:
        if ticket.receipt is not None:
            raise ValueError("This ticket is already closed")
        fee = self.pricing.fee(ticket.vehicle.size, ticket.hours(exit_time))
        method.pay(fee)  # Dependency: used, not saved
        return ticket.close(fee)


# --- demo
def main() -> None:
    lot = ParkingLot(HourlyPricing())
    lot.add_attendant(Attendant("Ravi"))
    lot.add_floor([Size.SMALL, Size.MEDIUM])
    lot.add_floor([Size.MEDIUM, Size.LARGE])

    car = Car("MH12 AB 1234")
    ticket = lot.enter(car, datetime(2026, 1, 1, 10, 0))
    print(f"{car.label()} is parked at {ticket.spot.name}")
    print(f"Need help? Ask {lot.attendants[0].name}")

    receipt = lot.exit(ticket, UpiPayment(), datetime(2026, 1, 1, 12, 30))
    print(f"Receipt for ticket {receipt.ticket_id}: Rs {receipt.amount}")
    print(f"Is the spot free again? {ticket.spot.vehicle is None}")


if __name__ == "__main__":
    main()
