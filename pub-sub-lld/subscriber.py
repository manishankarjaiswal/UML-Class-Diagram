from abc import ABC, abstractmethod

from message import Message


class DeliveryError(Exception):
    """The subscriber could not receive the message."""


class Subscriber(ABC):
    @abstractmethod
    def receive(self, message: Message) -> None:
        """Every subscriber must provide this."""
