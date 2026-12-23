from abc import ABC, abstractmethod

from vehicles import Size


class PricingStrategy(ABC):
    @abstractmethod
    def fee(self, size: Size, hours: int) -> int:
        """Every pricing rule must provide this."""


class HourlyPricing(PricingStrategy):  # Realization
    def fee(self, size: Size, hours: int) -> int:
        rates = {Size.SMALL: 20, Size.MEDIUM: 40, Size.LARGE: 60}
        return rates[size] * hours


class FlatPricing(PricingStrategy):  # Realization
    def fee(self, size: Size, hours: int) -> int:
        return 100
