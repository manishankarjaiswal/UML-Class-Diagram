from datetime import date

from booking_app import BookingApp
from guest import Guest
from hotel import Hotel
from payment import UpiPayment
from pricing import NormalPricing
from rooms import DoubleRoom, SingleRoom
from stay import Stay


def main() -> None:
    app = BookingApp(NormalPricing())
    sea_view = Hotel("Sea View", "Goa")
    sea_view.add_room(SingleRoom)
    sea_view.add_room(DoubleRoom)
    app.add_hotel(sea_view)

    hotel = app.find_hotels("Goa")[0]
    print(f"Hotel in Goa: {hotel.name}")

    asha = Guest("Asha", "90000 03333")
    asha_stay = Stay(date(2026, 1, 10), date(2026, 1, 13))
    booking = app.book(asha, hotel, DoubleRoom, asha_stay)
    print(f"Asha gets {booking.room.label()} for {asha_stay.nights()} nights")

    ravi = Guest("Ravi", "90000 01111")
    try:
        app.book(ravi, hotel, DoubleRoom, Stay(date(2026, 1, 12), date(2026, 1, 14)))
    except ValueError as error:
        print(f"Ravi, 12 to 14 January: {error}")

    later_stay = Stay(date(2026, 1, 13), date(2026, 1, 15))
    ravi_booking = app.book(ravi, hotel, DoubleRoom, later_stay)
    print(f"Ravi, 13 to 15 January: gets {ravi_booking.room.label()}")

    booking.check_in()
    invoice = booking.check_out(UpiPayment())
    print(f"Invoice for booking {invoice.booking_id}: Rs {invoice.amount}")


if __name__ == "__main__":
    main()
