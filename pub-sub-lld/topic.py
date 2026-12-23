from message import Message
from subscriber import Subscriber
from subscription import Subscription


class Topic:
    def __init__(self, name: str) -> None:
        self.name = name
        self.subscriptions: list[Subscription] = []

    def subscribe(self, subscriber: Subscriber) -> None:
        if self.find(subscriber) is not None:
            raise ValueError("Already subscribed to this topic")
        self.subscriptions.append(Subscription(subscriber))  # Composition

    def unsubscribe(self, subscriber: Subscriber) -> None:
        subscription = self.find(subscriber)
        if subscription is None:
            raise ValueError("Not subscribed to this topic")
        self.subscriptions.remove(subscription)

    def find(self, subscriber: Subscriber) -> Subscription | None:
        for subscription in self.subscriptions:
            if subscription.subscriber is subscriber:
                return subscription
        return None

    def publish(self, text: str) -> None:
        message = Message(self.name, text)  # Dependency: made here, not saved
        for subscription in self.subscriptions:
            subscription.add(message)

    def deliver(self) -> int:
        # Use a copy, because someone may unsubscribe while receiving
        return sum(s.deliver() for s in list(self.subscriptions))
