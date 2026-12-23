from vehicles import Size, Vehicle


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
