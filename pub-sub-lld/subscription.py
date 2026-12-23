from collections import deque

from message import Message
from subscriber import DeliveryError, Subscriber


class Subscription:
    def __init__(self, subscriber: Subscriber) -> None:
        self.subscriber = subscriber  # Association: saved, not owned
        self.waiting: deque[Message] = deque()  # Association: saved, not owned

    def add(self, message: Message) -> None:
        self.waiting.append(message)

    def deliver(self) -> int:
        while self.waiting:
            try:
                self.subscriber.receive(self.waiting[0])
            except DeliveryError:
                break  # Keep the message and try again next time
            self.waiting.popleft()  # Received, so remove it
        return len(self.waiting)
