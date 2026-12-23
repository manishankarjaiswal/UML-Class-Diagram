from user import User


class Payment:
    def __init__(self, sender: User, receiver: User, amount: int) -> None:
        self.sender = sender  # Association: saved, not owned
        self.receiver = receiver  # Association: saved, not owned
        self.amount = amount
