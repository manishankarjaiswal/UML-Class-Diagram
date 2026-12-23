from abc import ABC, abstractmethod


class PaymentMethod(ABC):
    @abstractmethod
    def pay(self, amount: float) -> None:
        """Every payment method must provide this."""


class UpiPayment(PaymentMethod):  # Realization
    def pay(self, amount: float) -> None:
        print(f"Paid Rs {amount} using UPI")


class CashPayment(PaymentMethod):  # Realization
    def pay(self, amount: float) -> None:
        print(f"Paid Rs {amount} in cash")
