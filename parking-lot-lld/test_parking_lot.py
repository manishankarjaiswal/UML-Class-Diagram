"""Run with: python3 -m unittest"""

import io
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timedelta

from attendant import Attendant
from main import main
from parking_lot import ParkingLot
from payment import CashPayment, PaymentMethod
from pricing import FlatPricing, HourlyPricing
from vehicles import Bike, Car, Size, Truck

TEN_AM = datetime(2026, 1, 1, 10, 0)


class FailingPayment(PaymentMethod):
    def pay(self, amount):
        raise RuntimeError("Payment failed")


class ParkingLotTests(unittest.TestCase):
    def setUp(self):
        self.lot = ParkingLot(HourlyPricing())
        self.lot.add_floor([Size.MEDIUM, Size.LARGE])
        self.lot.add_floor([Size.SMALL])

    def leave(self, ticket, minutes, method=None):
        with redirect_stdout(io.StringIO()):
            return self.lot.exit(
                ticket, method or CashPayment(), TEN_AM + timedelta(minutes=minutes)
            )

    def test_smallest_fitting_spot_is_chosen(self):
        self.assertEqual(self.lot.enter(Bike("B1"), TEN_AM).spot.name, "F2-S1")
        self.assertEqual(self.lot.enter(Bike("B2"), TEN_AM).spot.name, "F1-S1")

    def test_big_vehicle_does_not_get_a_small_spot(self):
        self.assertEqual(self.lot.enter(Truck("T1"), TEN_AM).spot.name, "F1-S2")
        with self.assertRaises(ValueError):
            self.lot.enter(Truck("T2"), TEN_AM)

    def test_spot_rejects_a_vehicle_that_cannot_fit(self):
        spot = self.lot.enter(Car("C1"), TEN_AM).spot
        with self.assertRaises(ValueError):
            spot.park(Bike("B1"))

    def test_leaving_frees_the_spot(self):
        ticket = self.lot.enter(Truck("T1"), TEN_AM)
        self.leave(ticket, 30)
        self.assertIsNone(ticket.spot.vehicle)
        self.assertIs(self.lot.enter(Truck("T2"), TEN_AM).spot, ticket.spot)

    def test_part_of_an_hour_counts_as_a_full_hour(self):
        for minutes, fee in ((0, 40), (60, 40), (61, 80), (150, 120)):
            with self.subTest(minutes=minutes):
                ticket = self.lot.enter(Car("C1"), TEN_AM)
                self.assertEqual(self.leave(ticket, minutes).amount, fee)

    def test_fee_follows_the_pricing_rule(self):
        self.lot.pricing = FlatPricing()
        ticket = self.lot.enter(Car("C1"), TEN_AM)
        self.assertEqual(self.leave(ticket, 600).amount, 100)

    def test_ticket_is_used_only_once(self):
        ticket = self.lot.enter(Car("C1"), TEN_AM)
        self.leave(ticket, 60)
        with self.assertRaises(ValueError):
            self.leave(ticket, 60)

    def test_cannot_leave_before_entering(self):
        ticket = self.lot.enter(Car("C1"), TEN_AM)
        with self.assertRaises(ValueError):
            self.leave(ticket, -1)

    def test_failed_payment_keeps_the_vehicle_parked(self):
        ticket = self.lot.enter(Car("C1"), TEN_AM)
        with self.assertRaises(RuntimeError):
            self.leave(ticket, 60, FailingPayment())
        self.assertIsNone(ticket.receipt)
        self.assertIs(ticket.spot.vehicle, ticket.vehicle)

    def test_attendants_come_from_outside(self):
        ravi = Attendant("Ravi")
        self.lot.add_attendant(ravi)
        self.assertIs(self.lot.attendants[0], ravi)

    def test_demo_runs(self):
        output = io.StringIO()
        with redirect_stdout(output):
            main()
        self.assertIn("Paid Rs 120 using UPI", output.getvalue())


if __name__ == "__main__":
    unittest.main()
