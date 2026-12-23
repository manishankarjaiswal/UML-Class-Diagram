from abc import ABC, abstractmethod


class PricingStrategy(ABC):
    @abstractmethod
    def fare(self, distance: float) -> float:
        """Every pricing rule must provide this."""


class NormalPricing(PricingStrategy):  # Realization
    def fare(self, distance: float) -> float:
        return 40 + 12 * distance


class SurgePricing(PricingStrategy):  # Realization
    def fare(self, distance: float) -> float:
        return 60 + 18 * distance
