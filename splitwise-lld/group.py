from expense import Expense
from payment import Payment
from split_strategy import SplitStrategy
from user import User


class Group:
    def __init__(self, name: str, members: list[User]) -> None:
        self.name = name
        self.members = list(members)  # Aggregation: created outside
        self.expenses: list[Expense] = []
        self.payments: list[Payment] = []

    def add_expense(
        self,
        description: str,
        amount: int,
        paid_by: User,
        users: list[User],
        strategy: SplitStrategy,
    ) -> None:
        self.check(amount, [paid_by, *users])
        if not users or len(set(users)) != len(users):
            raise ValueError("Choose each person once, and at least one person")
        amounts = strategy.split(amount, len(users))  # Dependency: used, not saved
        expense = Expense(description, amount, paid_by, users, amounts)  # Composition
        self.expenses.append(expense)

    def record_payment(self, sender: User, receiver: User, amount: int) -> None:
        self.check(amount, [sender, receiver])
        if sender is receiver:
            raise ValueError("You cannot pay yourself")
        self.payments.append(Payment(sender, receiver, amount))  # Composition

    def check(self, amount: int, users: list[User]) -> None:
        if amount <= 0:
            raise ValueError("The amount must be more than zero")
        if any(user not in self.members for user in users):
            raise ValueError("Everyone must be in the group")

    def balances(self) -> dict[User, int]:
        balances = {member: 0 for member in self.members}
        for expense in self.expenses:
            balances[expense.paid_by] += expense.amount
            for share in expense.shares:
                balances[share.user] -= share.amount
        for payment in self.payments:
            balances[payment.sender] += payment.amount
            balances[payment.receiver] -= payment.amount
        return balances

    def suggest_payments(self) -> list[Payment]:
        balances = self.balances()
        payments = []
        while any(balances.values()):
            sender = min(balances, key=balances.get)  # Owes the most
            receiver = max(balances, key=balances.get)  # Gets back the most
            amount = min(-balances[sender], balances[receiver])
            payments.append(Payment(sender, receiver, amount))
            balances[sender] += amount
            balances[receiver] -= amount
        return payments
