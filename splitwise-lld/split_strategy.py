from abc import ABC, abstractmethod


class SplitStrategy(ABC):
    @abstractmethod
    def split(self, amount: int, count: int) -> list[int]:
        """Every way to split must give one amount for each person."""


class EqualSplit(SplitStrategy):  # Realization
    def split(self, amount: int, count: int) -> list[int]:
        each, extra = divmod(amount, count)
        return [each + 1] * extra + [each] * (count - extra)


class ExactSplit(SplitStrategy):  # Realization
    def __init__(self, amounts: list[int]) -> None:
        self.amounts = amounts

    def split(self, amount: int, count: int) -> list[int]:
        if len(self.amounts) != count or min(self.amounts) < 0:
            raise ValueError("Give one amount, zero or more, for each person")
        if sum(self.amounts) != amount:
            raise ValueError("The amounts must add up to the bill")
        return list(self.amounts)


class PercentSplit(SplitStrategy):  # Realization
    def __init__(self, percents: list[int]) -> None:
        self.percents = percents

    def split(self, amount: int, count: int) -> list[int]:
        if len(self.percents) != count or min(self.percents) < 0:
            raise ValueError("Give one percent, zero or more, for each person")
        if sum(self.percents) != 100:
            raise ValueError("The percents must add up to 100")
        amounts = [amount * percent // 100 for percent in self.percents]
        biggest = self.percents.index(max(self.percents))
        amounts[biggest] += amount - sum(amounts)  # Add the rupees left over
        return amounts
