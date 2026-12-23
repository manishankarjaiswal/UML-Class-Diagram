from subscriber import Subscriber
from topic import Topic


class Broker:
    def __init__(self) -> None:
        self.topics: dict[str, Topic] = {}

    def create_topic(self, name: str) -> None:
        if name in self.topics:
            raise ValueError("This topic already exists")
        self.topics[name] = Topic(name)  # Composition: created inside

    def find_topic(self, name: str) -> Topic:
        if name not in self.topics:
            raise ValueError("There is no such topic")
        return self.topics[name]

    def subscribe(self, topic_name: str, subscriber: Subscriber) -> None:
        self.find_topic(topic_name).subscribe(subscriber)

    def unsubscribe(self, topic_name: str, subscriber: Subscriber) -> None:
        self.find_topic(topic_name).unsubscribe(subscriber)

    def publish(self, topic_name: str, text: str) -> None:
        self.find_topic(topic_name).publish(text)

    def deliver(self) -> int:
        return sum(topic.deliver() for topic in self.topics.values())
