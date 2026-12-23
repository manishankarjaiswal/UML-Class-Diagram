from abc import ABC, abstractmethod


class Cache(ABC):
    @abstractmethod
    def get(self, key: str) -> str | None:
        """Give the value, or None if the key is not here."""

    @abstractmethod
    def put(self, key: str, value: str) -> None:
        """Save the value."""
