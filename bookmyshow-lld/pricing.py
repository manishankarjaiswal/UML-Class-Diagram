from abc import ABC, abstractmethod

from seats import Seat


class PricingStrategy(ABC):
    @abstractmethod
    def price(self, seat: Seat) -> int:
        """Every pricing rule must provide this."""


class NormalPricing(PricingStrategy):  # Realization
    def price(self, seat: Seat) -> int:
        return seat.price


class WeekendPricing(PricingStrategy):  # Realization
    def price(self, seat: Seat) -> int:
        return seat.price + 50
