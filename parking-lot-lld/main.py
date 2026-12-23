from datetime import datetime

from attendant import Attendant
from parking_lot import ParkingLot
from payment import UpiPayment
from pricing import HourlyPricing
from vehicles import Car, Size


def main() -> None:
    lot = ParkingLot(HourlyPricing())
    lot.add_attendant(Attendant("Ravi"))
    lot.add_floor([Size.SMALL, Size.MEDIUM])
    lot.add_floor([Size.MEDIUM, Size.LARGE])

    car = Car("MH12 AB 1234")
    ticket = lot.enter(car, datetime(2026, 1, 1, 10, 0))
    print(f"{car.label()} is parked at {ticket.spot.name}")
    print(f"Need help? Ask {lot.attendants[0].name}")

    receipt = lot.exit(ticket, UpiPayment(), datetime(2026, 1, 1, 12, 30))
    print(f"Receipt for ticket {receipt.ticket_id}: Rs {receipt.amount}")
    print(f"Is the spot free again? {ticket.spot.vehicle is None}")


if __name__ == "__main__":
    main()
