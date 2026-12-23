from abc import ABC, abstractmethod


class Limit(ABC):
    def __init__(self, max_requests: int, seconds: float) -> None:
        self.max_requests = max_requests
        self.seconds = seconds

    @abstractmethod
    def allow(self, time: float) -> bool:
        """Every way of counting must provide this."""
