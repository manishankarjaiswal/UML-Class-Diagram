from enum import Enum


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
