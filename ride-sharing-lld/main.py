from location import Location
from payment import UpiPayment
from people import Driver, Rider
from pricing import NormalPricing
from ride_service import RideService
from vehicle import Vehicle


def main() -> None:
    service = RideService(NormalPricing())
    ravi_car = Vehicle("MH12 AB 1234", "Swift")
    meena_car = Vehicle("MH12 CD 5678", "WagonR")
    service.add_driver(Driver("Ravi", "90000 01111", ravi_car, Location(1, 0)))
    service.add_driver(Driver("Meena", "90000 02222", meena_car, Location(3, 0)))

    asha = Rider("Asha", "90000 03333")
    trip = service.book_ride(asha, Location(0, 0), Location(3, 4))
    print(f"Driver: {trip.driver.contact()}, car: {trip.driver.vehicle.model}")
    print(f"Fare: Rs {trip.fare}")

    trip.start()
    trip.complete()
    trip.pay(UpiPayment())
    print(f"Receipt for trip {trip.receipt.trip_id}: Rs {trip.receipt.amount}")


if __name__ == "__main__":
    main()
