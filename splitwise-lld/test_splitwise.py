"""Run with: python3 -m unittest"""

import io
import random
import unittest
from contextlib import redirect_stdout

from group import Group
from main import main
from split_strategy import EqualSplit, ExactSplit, PercentSplit
from user import User


class SplitTests(unittest.TestCase):
    def test_equal_split_shares_the_extra_rupees(self):
        for amount, count, expected in (
            (900, 3, [300, 300, 300]),
            (100, 3, [34, 33, 33]),
            (101, 3, [34, 34, 33]),
            (50, 1, [50]),
            (2, 3, [1, 1, 0]),
        ):
            with self.subTest(amount=amount, count=count):
                self.assertEqual(EqualSplit().split(amount, count), expected)

    def test_exact_split_uses_the_given_amounts(self):
        self.assertEqual(ExactSplit([400, 300, 200]).split(900, 3), [400, 300, 200])

    def test_percent_split(self):
        self.assertEqual(PercentSplit([50, 30, 20]).split(500, 3), [250, 150, 100])

    def test_percent_split_gives_extra_rupees_to_the_biggest_share(self):
        self.assertEqual(PercentSplit([25, 0, 75]).split(101, 3), [25, 0, 76])

    def test_wrong_splits_are_rejected(self):
        wrong_splits = {
            "too little": (ExactSplit([400, 300]), 2),
            "too much": (ExactSplit([600, 400]), 2),
            "negative amount": (ExactSplit([1000, -100]), 2),
            "too few amounts": (ExactSplit([400, 500]), 3),
            "too many amounts": (ExactSplit([400, 300, 200]), 2),
            "less than 100 percent": (PercentSplit([50, 40]), 2),
            "more than 100 percent": (PercentSplit([50, 60]), 2),
            "negative percent": (PercentSplit([110, -10]), 2),
            "too few percents": (PercentSplit([50, 50]), 3),
            "too many percents": (PercentSplit([50, 30, 20]), 2),
        }
        for name, (strategy, count) in wrong_splits.items():
            with self.subTest(name), self.assertRaises(ValueError):
                strategy.split(900, count)


class GroupTests(unittest.TestCase):
    def setUp(self):
        self.asha, self.ravi, self.meena = map(User, ("Asha", "Ravi", "Meena"))
        self.everyone = [self.asha, self.ravi, self.meena]
        self.group = Group("Trip", self.everyone)

    def add(self, amount, paid_by, users=None, strategy=None):
        users = self.everyone if users is None else users
        self.group.add_expense("Food", amount, paid_by, users, strategy or EqualSplit())

    def balances(self):
        return [self.group.balances()[user] for user in self.everyone]

    def suggestions(self):
        payments = self.group.suggest_payments()
        return [(p.sender.name, p.receiver.name, p.amount) for p in payments]

    def test_new_group_has_no_balances(self):
        self.assertEqual(self.balances(), [0, 0, 0])
        self.assertEqual(self.suggestions(), [])

    def test_payer_gets_back_what_others_used(self):
        self.add(900, self.asha)
        self.assertEqual(self.balances(), [600, -300, -300])

    def test_payer_does_not_need_to_share_the_expense(self):
        self.add(200, self.asha, [self.ravi, self.meena])
        self.assertEqual(self.balances(), [200, -100, -100])

    def test_shares_follow_the_order_of_the_users(self):
        self.add(900, self.asha, strategy=ExactSplit([400, 300, 200]))
        expense = self.group.expenses[0]
        shares = [(share.user, share.amount) for share in expense.shares]
        expected = [(self.asha, 400), (self.ravi, 300), (self.meena, 200)]
        self.assertEqual(shares, expected)

    def test_debt_chain_becomes_one_payment(self):
        self.add(100, self.ravi, [self.asha])
        self.add(100, self.meena, [self.ravi])
        self.assertEqual(self.suggestions(), [("Asha", "Meena", 100)])

    def test_person_who_gets_back_the_most_is_paid_first(self):
        self.add(100, self.ravi, [self.asha])
        self.add(300, self.meena, [self.asha])
        expected = [("Asha", "Meena", 300), ("Asha", "Ravi", 100)]
        self.assertEqual(self.suggestions(), expected)

    def test_person_who_owes_the_most_pays_first(self):
        self.add(400, self.meena, [self.asha, self.ravi], ExactSplit([100, 300]))
        expected = [("Ravi", "Meena", 300), ("Asha", "Meena", 100)]
        self.assertEqual(self.suggestions(), expected)

    def test_suggesting_does_not_change_the_balances(self):
        self.add(900, self.asha)
        self.group.suggest_payments()
        self.assertEqual(self.balances(), [600, -300, -300])

    def test_payment_changes_the_balances(self):
        self.add(900, self.asha)
        self.group.record_payment(self.ravi, self.asha, 100)
        self.assertEqual(self.balances(), [500, -200, -300])

    def test_wrong_expenses_are_rejected_and_not_saved(self):
        stranger = User("Stranger")
        wrong_expenses = {
            "zero": (0, self.asha, self.everyone),
            "negative": (-5, self.asha, self.everyone),
            "nobody shares": (100, self.asha, []),
            "same user twice": (100, self.asha, [self.ravi, self.ravi]),
            "payer not in group": (100, stranger, self.everyone),
            "user not in group": (100, self.asha, [stranger]),
        }
        for name, expense in wrong_expenses.items():
            with self.subTest(name), self.assertRaises(ValueError):
                self.add(*expense)
        self.assertEqual(self.group.expenses, [])

    def test_wrong_payments_are_rejected(self):
        wrong_payments = {
            "zero": (self.ravi, self.asha, 0),
            "to self": (self.asha, self.asha, 10),
            "stranger pays": (User("Stranger"), self.asha, 10),
            "stranger is paid": (self.asha, User("Stranger"), 10),
        }
        for name, payment in wrong_payments.items():
            with self.subTest(name), self.assertRaises(ValueError):
                self.group.record_payment(*payment)
        self.assertEqual(self.group.payments, [])

    def test_many_random_groups_can_always_settle(self):
        picker = random.Random(1)
        for _ in range(100):
            users = [User(str(n)) for n in range(6)]
            group = Group("Random", users)
            for _ in range(10):
                sharing = picker.sample(users, picker.randint(1, 6))
                amount = picker.randint(1, 1000)
                payer = picker.choice(users)
                group.add_expense("Food", amount, payer, sharing, EqualSplit())
            self.assertEqual(sum(group.balances().values()), 0)
            payments = group.suggest_payments()
            self.assertLess(len(payments), len(users))
            for payment in payments:
                group.record_payment(payment.sender, payment.receiver, payment.amount)
            self.assertFalse(any(group.balances().values()))

    def test_demo_runs(self):
        output = io.StringIO()
        with redirect_stdout(output):
            main()
        self.assertIn("Asha gets back Rs 1350\nRavi owes Rs 550\n", output.getvalue())
        self.assertTrue(output.getvalue().endswith("Meena is settled\n"))


if __name__ == "__main__":
    unittest.main()
