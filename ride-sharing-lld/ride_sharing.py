"""Ride sharing low-level design. Read README.md first, then run this file."""

# --- imports
import math
from abc import ABC, abstractmethod
from enum import Enum


# --- people
class User:
    def __init__(self, name: str, phone: str) -> None:
        self.name = name
        self.phone = phone

    def contact(self) -> str:
        return f"{self.name} ({self.phone})"


class Rider(User):  # Inheritance: Rider is a User
    pass


class Vehicle:
    def __init__(self, number: str, model: str) -> None:
        self.number = number
        self.model = model


class Location:
    def __init__(self, x: float, y: float) -> None:
        self.x = x
        self.y = y

    def distance_to(self, other: "Location") -> float:
        return math.hypot(self.x - other.x, self.y - other.y)


class Driver(User):  # Inheritance: Driver is a User
    def __init__(
        self, name: str, phone: str, vehicle: Vehicle, location: Location
    ) -> None:
        super().__init__(name, phone)
        self.vehicle = vehicle  # Association: saved, not owned
        self.location = location
        self.is_available = True


# --- payment
class PaymentMethod(ABC):
    @abstractmethod
    def pay(self, amount: float) -> None:
        """Every payment method must provide this."""


class UpiPayment(PaymentMethod):  # Realization
    def pay(self, amount: float) -> None:
        print(f"Paid Rs {amount} using UPI")


class CashPayment(PaymentMethod):  # Realization
    def pay(self, amount: float) -> None:
        print(f"Paid Rs {amount} in cash")


# --- trip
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


# --- pricing
class PricingStrategy(ABC):
    @abstractmethod
    def fare(self, distance: float) -> float:
        """Every pricing rule must provide this."""


class NormalPricing(PricingStrategy):  # Realization
    def fare(self, distance: float) -> float:
        return 40 + 12 * distance


class SurgePricing(PricingStrategy):  # Realization
    def fare(self, distance: float) -> float:
        return 60 + 18 * distance


# --- service
class RideService:
    def __init__(self, pricing: PricingStrategy) -> None:
        self.pricing = pricing  # Association: saved, not owned
        self.drivers: list[Driver] = []
        self.trips: list[Trip] = []

    def add_driver(self, driver: Driver) -> None:
        self.drivers.append(driver)  # Aggregation: created outside

    def find_driver(self, pickup: Location) -> Driver:
        free_drivers = [d for d in self.drivers if d.is_available]
        if not free_drivers:
            raise ValueError("No driver is available")
        return min(free_drivers, key=lambda d: d.location.distance_to(pickup))

    def book_ride(self, rider: Rider, pickup: Location, drop: Location) -> Trip:
        driver = self.find_driver(pickup)
        fare = self.pricing.fare(pickup.distance_to(drop))
        trip = Trip(len(self.trips) + 1, rider, driver, drop, fare)  # Composition
        driver.is_available = False
        self.trips.append(trip)
        return trip


# --- demo
def main() -> None:
    service = RideService(NormalPricing())
    ravi_car = Vehicle("MH12 AB 1234", "Swift")
    meena_car = Vehicle("MH12 CD 5678", "WagonR")
    service.add_driver(Driver("Ravi", "90000 01111", ravi_car, Location(1, 0)))
    service.add_driver(Driver("Meena", "90000 02222", meena_car, Location(3, 0)))

    asha = Rider("Asha", "90000 03333")
    trip = service.book_ride(asha, Location(0, 0), Location(3, 4))
    print(f"Driver: {trip.driver.contact()}, car: {trip.driver.vehicle.model}")
    print(f"Fare: Rs {trip.fare}")

    trip.start()
    trip.complete()
    trip.pay(UpiPayment())
    print(f"Receipt for trip {trip.receipt.trip_id}: Rs {trip.receipt.amount}")


if __name__ == "__main__":
    main()
