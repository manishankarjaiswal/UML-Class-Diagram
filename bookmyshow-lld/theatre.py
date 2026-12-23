from seats import GoldSeat, Seat, SilverSeat


class Screen:
    def __init__(self, name: str, silver: int, gold: int) -> None:
        self.name = name
        silver_seats = [SilverSeat(f"S{n}") for n in range(1, silver + 1)]
        gold_seats = [GoldSeat(f"G{n}") for n in range(1, gold + 1)]
        self.seats: list[Seat] = [*silver_seats, *gold_seats]  # Composition


class Theatre:
    def __init__(self, name: str, city: str) -> None:
        self.name = name
        self.city = city
        self.screens: list[Screen] = []

    def add_screen(self, silver: int, gold: int) -> Screen:
        screen = Screen(f"Screen {len(self.screens) + 1}", silver, gold)  # Composition
        self.screens.append(screen)
        return screen
