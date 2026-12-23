class Room:
    def __init__(self, number: int, price: int) -> None:
        self.number = number
        self.price = price  # For one night

    def label(self) -> str:
        return f"{type(self).__name__} {self.number}"


class SingleRoom(Room):  # Inheritance: SingleRoom is a Room
    def __init__(self, number: int) -> None:
        super().__init__(number, 2000)


class DoubleRoom(Room):  # Inheritance: DoubleRoom is a Room
    def __init__(self, number: int) -> None:
        super().__init__(number, 3500)


class SuiteRoom(Room):  # Inheritance: SuiteRoom is a Room
    def __init__(self, number: int) -> None:
        super().__init__(number, 8000)
