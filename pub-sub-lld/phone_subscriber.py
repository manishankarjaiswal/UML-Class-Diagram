from message import Message
from subscriber import DeliveryError, Subscriber


class PhoneSubscriber(Subscriber):  # Realization
    def __init__(self, owner: str) -> None:
        self.owner = owner
        self.is_on = True

    def receive(self, message: Message) -> None:
        if not self.is_on:
            raise DeliveryError("The phone is off")
        print(f"Message on {self.owner}'s phone: [{message.topic_name}] {message.text}")
