class Seat:
    def __init__(self, name: str, price: int) -> None:
        self.name = name
        self.price = price

    def label(self) -> str:
        return f"{type(self).__name__} {self.name}"


class SilverSeat(Seat):  # Inheritance: SilverSeat is a Seat
    def __init__(self, name: str) -> None:
        super().__init__(name, 150)


class GoldSeat(Seat):  # Inheritance: GoldSeat is a Seat
    def __init__(self, name: str) -> None:
        super().__init__(name, 250)
