from datetime import datetime

from book_my_show import BookMyShow
from customer import Customer
from movie import Movie
from payment import UpiPayment
from pricing import NormalPricing
from theatre import Theatre


def main() -> None:
    app = BookMyShow(NormalPricing())
    theatre = Theatre("City Cinema", "Pune")
    app.add_theatre(theatre)
    screen = theatre.add_screen(silver=3, gold=2)
    app.add_show(Movie("Star Journey", 120), screen, datetime(2026, 1, 1, 18, 0))

    print(f"Theatre in Pune: {app.find_theatres('Pune')[0].name}")
    show = app.find_shows("Star Journey")[0]
    print(f"Free seats: {', '.join(show.free_seats())}")

    booking = app.book(Customer("Asha", "90000 03333"), show, ["S1", "G1"])
    labels = [show_seat.seat.label() for show_seat in booking.show_seats]
    print(f"Asha is holding {', '.join(labels)} for Rs {booking.amount}")

    try:
        app.book(Customer("Ravi", "90000 01111"), show, ["G1"])
    except ValueError as error:
        print(f"Ravi tried G1: {error}")

    ticket = booking.pay(UpiPayment())
    print(f"Ticket for booking {ticket.booking_id}: {', '.join(ticket.seat_names)}")
    print(f"Free seats now: {', '.join(show.free_seats())}")


if __name__ == "__main__":
    main()
