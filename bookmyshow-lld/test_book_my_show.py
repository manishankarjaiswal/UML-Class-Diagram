"""Run with: python3 -m unittest"""

import io
import unittest
from contextlib import redirect_stdout
from datetime import datetime

from book_my_show import BookMyShow
from booking import BookingStatus
from customer import Customer
from main import main
from movie import Movie
from payment import CardPayment, PaymentMethod
from pricing import NormalPricing, WeekendPricing
from show import SeatStatus
from theatre import Theatre

SIX_PM = datetime(2026, 1, 1, 18, 0)
NINE_PM = datetime(2026, 1, 1, 21, 0)


class FailingPayment(PaymentMethod):
    def pay(self, amount):
        raise RuntimeError("Payment failed")


class BookMyShowTests(unittest.TestCase):
    def setUp(self):
        self.app = BookMyShow(NormalPricing())
        self.theatre = Theatre("City Cinema", "Pune")
        self.app.add_theatre(self.theatre)
        self.screen = self.theatre.add_screen(silver=2, gold=1)
        self.movie = Movie("Star Journey", 120)
        self.show = self.app.add_show(self.movie, self.screen, SIX_PM)
        self.asha = Customer("Asha", "90000 03333")

    def book(self, *seat_names):
        return self.app.book(self.asha, self.show, list(seat_names))

    def pay(self, booking):
        with redirect_stdout(io.StringIO()):
            return booking.pay(CardPayment())

    def test_screen_creates_its_seats(self):
        self.assertEqual([s.name for s in self.screen.seats], ["S1", "S2", "G1"])

    def test_search_by_city_and_movie(self):
        self.assertEqual(self.app.find_theatres("Pune"), [self.theatre])
        self.assertEqual(self.app.find_theatres("Delhi"), [])
        self.assertEqual(self.app.find_shows("Star Journey"), [self.show])
        self.assertEqual(self.app.find_shows("Other"), [])

    def test_held_seat_cannot_be_booked_again(self):
        self.book("S1")
        with self.assertRaises(ValueError):
            self.book("S1")

    def test_paid_seat_cannot_be_booked_again(self):
        self.pay(self.book("S1"))
        with self.assertRaises(ValueError):
            self.book("S1")

    def test_same_seat_is_free_in_another_show(self):
        self.book("S1")
        late_show = self.app.add_show(self.movie, self.screen, NINE_PM)
        self.assertIn("S1", late_show.free_seats())
        self.assertNotIn("S1", self.show.free_seats())

    def test_all_seats_are_held_or_none(self):
        self.book("S1")
        with self.assertRaises(ValueError):
            self.book("S2", "S1")
        self.assertIn("S2", self.show.free_seats())

    def test_wrong_seat_choice_is_rejected(self):
        for names in ([], ["Z9"], ["S1", "S1"]):
            with self.subTest(names=names), self.assertRaises(ValueError):
                self.book(*names)
        self.assertEqual(self.show.free_seats(), ["S1", "S2", "G1"])

    def test_price_follows_the_pricing_rule(self):
        self.assertEqual(self.book("S1", "G1").amount, 400)
        self.app.pricing = WeekendPricing()
        self.assertEqual(self.book("S2").amount, 200)

    def test_paying_books_the_seats_and_gives_a_ticket(self):
        booking = self.book("S1", "G1")
        ticket = self.pay(booking)
        self.assertEqual(ticket.seat_names, ["S1", "G1"])
        self.assertIs(booking.ticket, ticket)
        self.assertEqual(booking.status, BookingStatus.CONFIRMED)
        self.assertEqual(booking.show_seats[0].status, SeatStatus.BOOKED)

    def test_cancelling_frees_the_seats(self):
        booking = self.book("S1")
        booking.cancel()
        self.assertEqual(booking.status, BookingStatus.CANCELLED)
        self.assertIn("S1", self.show.free_seats())
        with self.assertRaises(ValueError):
            self.pay(booking)

    def test_paid_booking_cannot_be_paid_or_cancelled(self):
        booking = self.book("S1")
        self.pay(booking)
        with self.assertRaises(ValueError):
            self.pay(booking)
        with self.assertRaises(ValueError):
            booking.cancel()

    def test_customer_can_try_again_after_a_failed_payment(self):
        booking = self.book("S1")
        with self.assertRaises(RuntimeError):
            booking.pay(FailingPayment())
        self.assertIsNone(booking.ticket)
        self.assertEqual(booking.show_seats[0].status, SeatStatus.HELD)
        self.assertEqual(self.pay(booking).seat_names, ["S1"])

    def test_show_seat_rejects_a_wrong_move(self):
        show_seat = self.show.show_seats[0]
        for move in (show_seat.book, show_seat.release):
            with self.assertRaises(ValueError):
                move()
        show_seat.hold()
        with self.assertRaises(ValueError):
            show_seat.hold()

    def test_demo_runs(self):
        output = io.StringIO()
        with redirect_stdout(output):
            main()
        self.assertIn("Paid Rs 400 using UPI", output.getvalue())


if __name__ == "__main__":
    unittest.main()
