"""Run with: python3 -m unittest"""

import io
import unittest
from contextlib import redirect_stdout

from location import Location
from main import main
from payment import CashPayment
from people import Driver, Rider
from pricing import NormalPricing, SurgePricing
from ride_service import RideService
from trip import TripStatus
from vehicle import Vehicle

HOME = Location(0, 0)
OFFICE = Location(3, 4)


def make_driver(name, x):
    return Driver(name, "90000 01111", Vehicle("MH12", "Swift"), Location(x, 0))


class RideSharingTests(unittest.TestCase):
    def setUp(self):
        self.near = make_driver("Ravi", 1)
        self.far = make_driver("Meena", 3)
        self.service = RideService(NormalPricing())
        self.service.add_driver(self.far)
        self.service.add_driver(self.near)
        self.asha = Rider("Asha", "90000 03333")

    def book(self):
        return self.service.book_ride(self.asha, HOME, OFFICE)

    def test_nearest_free_driver_is_chosen(self):
        self.assertIs(self.book().driver, self.near)
        self.assertIs(self.book().driver, self.far)
        with self.assertRaises(ValueError):
            self.book()

    def test_fare_follows_the_pricing_rule(self):
        self.assertEqual(self.book().fare, 100)
        self.service.pricing = SurgePricing()
        self.assertEqual(self.book().fare, 150)

    def test_cancelling_frees_the_driver(self):
        trip = self.book()
        trip.cancel()
        self.assertEqual(trip.status, TripStatus.CANCELLED)
        self.assertTrue(self.near.is_available)

    def test_completing_frees_and_moves_the_driver(self):
        trip = self.book()
        trip.start()
        trip.complete()
        self.assertTrue(self.near.is_available)
        self.assertIs(self.near.location, OFFICE)

    def test_wrong_order_is_rejected(self):
        trip = self.book()
        for action in (trip.complete, lambda: trip.pay(CashPayment())):
            with self.assertRaises(ValueError):
                action()
        trip.start()
        for action in (trip.start, trip.cancel):
            with self.assertRaises(ValueError):
                action()

    def test_trip_is_paid_only_once(self):
        trip = self.book()
        trip.start()
        trip.complete()
        with redirect_stdout(io.StringIO()):
            trip.pay(CashPayment())
        self.assertEqual(trip.receipt.amount, 100)
        with self.assertRaises(ValueError):
            trip.pay(CashPayment())

    def test_demo_runs(self):
        output = io.StringIO()
        with redirect_stdout(output):
            main()
        self.assertIn("using UPI", output.getvalue())


if __name__ == "__main__":
    unittest.main()
