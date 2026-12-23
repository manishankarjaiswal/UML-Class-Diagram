import math
from datetime import datetime

from spots import ParkingSpot
from vehicles import Vehicle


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
