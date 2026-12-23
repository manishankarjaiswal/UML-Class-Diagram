"""Run with: python3 -m unittest"""

import io
import unittest
from contextlib import redirect_stdout
from datetime import date

from booking import BookingStatus
from booking_app import BookingApp
from guest import Guest
from hotel import Hotel
from main import main
from payment import CardPayment, PaymentMethod
from pricing import HolidayPricing, NormalPricing
from rooms import DoubleRoom, SingleRoom, SuiteRoom
from stay import Stay


def january(first_day, last_day):
    return Stay(date(2026, 1, first_day), date(2026, 1, last_day))


class FailingPayment(PaymentMethod):
    def pay(self, amount):
        raise RuntimeError("Payment failed")


class StayTests(unittest.TestCase):
    def test_nights_are_counted(self):
        self.assertEqual(january(10, 13).nights(), 3)

    def test_leaving_must_be_after_arriving(self):
        for last_day in (10, 9):
            with self.subTest(last_day=last_day), self.assertRaises(ValueError):
                january(10, last_day)

    def test_overlap(self):
        stay = january(10, 13)
        cases = {
            (12, 14): True,
            (8, 11): True,
            (11, 12): True,
            (9, 15): True,
            (13, 15): False,
            (8, 10): False,
        }
        for days, expected in cases.items():
            with self.subTest(days=days):
                self.assertEqual(stay.overlaps(january(*days)), expected)
                self.assertEqual(january(*days).overlaps(stay), expected)


class HotelBookingTests(unittest.TestCase):
    def setUp(self):
        self.app = BookingApp(NormalPricing())
        self.hotel = Hotel("Sea View", "Goa")
        self.app.add_hotel(self.hotel)
        self.single = self.hotel.add_room(SingleRoom)
        self.double = self.hotel.add_room(DoubleRoom)
        self.asha = Guest("Asha", "90000 03333")

    def book(self, first_day=10, last_day=13, room_type=DoubleRoom):
        stay = january(first_day, last_day)
        return self.app.book(self.asha, self.hotel, room_type, stay)

    def check_out(self, booking):
        with redirect_stdout(io.StringIO()):
            return booking.check_out(CardPayment())

    def test_hotel_creates_numbered_rooms(self):
        self.assertEqual([room.number for room in self.hotel.rooms], [101, 102])

    def test_search_by_city(self):
        self.assertEqual(self.app.find_hotels("Goa"), [self.hotel])
        self.assertEqual(self.app.find_hotels("Delhi"), [])

    def test_guest_gets_the_room_type_they_asked_for(self):
        self.assertIs(self.book().room, self.double)
        self.assertIs(self.book(room_type=SingleRoom).room, self.single)
        with self.assertRaises(ValueError):
            self.book(room_type=SuiteRoom)

    def test_room_cannot_be_booked_twice_for_the_same_dates(self):
        self.book(10, 13)
        with self.assertRaises(ValueError):
            self.book(12, 14)

    def test_room_is_free_from_the_day_a_guest_leaves(self):
        self.book(10, 13)
        self.assertIs(self.book(13, 15).room, self.double)

    def test_second_room_of_the_same_type_is_used(self):
        second = self.hotel.add_room(DoubleRoom)
        self.book()
        self.assertIs(self.book().room, second)

    def test_price_follows_the_pricing_rule(self):
        self.assertEqual(self.book(10, 13).amount, 10500)
        self.app.pricing = HolidayPricing()
        self.assertEqual(self.book(20, 22).amount, 9000)

    def test_cancelling_frees_the_dates(self):
        booking = self.book()
        booking.cancel()
        self.assertEqual(booking.status, BookingStatus.CANCELLED)
        self.assertIs(self.book().room, self.double)

    def test_room_stays_taken_after_check_in(self):
        self.book().check_in()
        with self.assertRaises(ValueError):
            self.book()

    def test_check_out_takes_payment_and_gives_an_invoice(self):
        booking = self.book()
        booking.check_in()
        invoice = self.check_out(booking)
        self.assertEqual(invoice.amount, 10500)
        self.assertIs(booking.invoice, invoice)
        self.assertEqual(booking.status, BookingStatus.CHECKED_OUT)

    def test_check_out_frees_the_room(self):
        booking = self.book()
        booking.check_in()
        self.check_out(booking)
        self.assertIs(self.book().room, self.double)

    def test_every_booking_has_its_own_number(self):
        self.book(10, 13)
        second = self.book(13, 15)
        second.check_in()
        self.assertEqual(second.booking_id, 2)
        self.assertEqual(self.check_out(second).booking_id, 2)

    def test_finished_booking_cannot_change(self):
        cancelled = self.book()
        cancelled.cancel()
        checked_out = self.book()
        checked_out.check_in()
        self.check_out(checked_out)
        for booking in (cancelled, checked_out):
            for action in (
                booking.check_in,
                booking.cancel,
                lambda: self.check_out(booking),
            ):
                with self.subTest(status=booking.status):
                    with self.assertRaises(ValueError):
                        action()

    def test_wrong_order_is_rejected(self):
        booking = self.book()
        with self.assertRaises(ValueError):
            self.check_out(booking)
        booking.check_in()
        for action in (booking.check_in, booking.cancel):
            with self.assertRaises(ValueError):
                action()
        self.check_out(booking)
        with self.assertRaises(ValueError):
            self.check_out(booking)

    def test_guest_can_try_again_after_a_failed_payment(self):
        booking = self.book()
        booking.check_in()
        with self.assertRaises(RuntimeError):
            booking.check_out(FailingPayment())
        self.assertIsNone(booking.invoice)
        self.assertEqual(booking.status, BookingStatus.CHECKED_IN)
        self.assertEqual(self.check_out(booking).amount, 10500)

    def test_demo_runs(self):
        output = io.StringIO()
        with redirect_stdout(output):
            main()
        self.assertIn("Paid Rs 10500 using UPI", output.getvalue())


if __name__ == "__main__":
    unittest.main()
