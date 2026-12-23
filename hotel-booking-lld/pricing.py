from abc import ABC, abstractmethod

from rooms import Room


class PricingStrategy(ABC):
    @abstractmethod
    def price(self, room: Room, nights: int) -> int:
        """Every pricing rule must provide this."""


class NormalPricing(PricingStrategy):  # Realization
    def price(self, room: Room, nights: int) -> int:
        return room.price * nights


class HolidayPricing(PricingStrategy):  # Realization
    def price(self, room: Room, nights: int) -> int:
        return (room.price + 1000) * nights
