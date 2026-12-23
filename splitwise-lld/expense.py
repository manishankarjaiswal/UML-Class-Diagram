from user import User


class Share:
    def __init__(self, user: User, amount: int) -> None:
        self.user = user  # Association: saved, not owned
        self.amount = amount


class Expense:
    def __init__(
        self,
        description: str,
        amount: int,
        paid_by: User,
        users: list[User],
        amounts: list[int],
    ) -> None:
        self.description = description
        self.amount = amount
        self.paid_by = paid_by  # Association: saved, not owned
        self.shares = [Share(u, a) for u, a in zip(users, amounts)]  # Composition
