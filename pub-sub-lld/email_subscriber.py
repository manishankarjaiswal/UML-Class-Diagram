from message import Message
from subscriber import Subscriber


class EmailSubscriber(Subscriber):  # Realization
    def __init__(self, address: str) -> None:
        self.address = address

    def receive(self, message: Message) -> None:
        print(f"Email to {self.address}: [{message.topic_name}] {message.text}")
