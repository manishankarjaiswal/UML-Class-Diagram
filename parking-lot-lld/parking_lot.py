from datetime import datetime

from attendant import Attendant
from payment import PaymentMethod
from pricing import PricingStrategy
from spots import ParkingFloor, ParkingSpot
from ticket import Receipt, Ticket
from vehicles import Size, Vehicle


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

    def _find_spot(self, vehicle: Vehicle) -> ParkingSpot:
        spots = [spot for floor in self.floors for spot in floor.spots_for(vehicle)]
        if not spots:
            raise ValueError("No spot is available")
        return min(spots, key=lambda spot: spot.size.value)

    def enter(self, vehicle: Vehicle, entry_time: datetime) -> Ticket:
        spot = self._find_spot(vehicle)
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
