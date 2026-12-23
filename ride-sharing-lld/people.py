from location import Location
from vehicle import Vehicle


class User:
    def __init__(self, name: str, phone: str) -> None:
        self.name = name
        self.phone = phone

    def contact(self) -> str:
        return f"{self.name} ({self.phone})"


class Rider(User):  # Inheritance: Rider is a User
    pass


class Driver(User):  # Inheritance: Driver is a User
    def __init__(
        self, name: str, phone: str, vehicle: Vehicle, location: Location
    ) -> None:
        super().__init__(name, phone)
        self.vehicle = vehicle  # Association: saved, not owned
        self.location = location
        self.is_available = True
