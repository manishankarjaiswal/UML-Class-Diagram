from location import Location
from people import Driver, Rider
from pricing import PricingStrategy
from trip import Trip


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
