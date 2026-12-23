from abc import ABC, abstractmethod


class PaymentMethod(ABC):
    @abstractmethod
    def pay(self, amount: int) -> None:
        """Every payment method must provide this."""


class UpiPayment(PaymentMethod):  # Realization
    def pay(self, amount: int) -> None:
        print(f"Paid Rs {amount} using UPI")


class CardPayment(PaymentMethod):  # Realization
    def pay(self, amount: int) -> None:
        print(f"Paid Rs {amount} by card")
