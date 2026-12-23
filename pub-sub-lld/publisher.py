from broker import Broker


class Publisher:
    def __init__(self, broker: Broker, topic_name: str) -> None:
        self.broker = broker  # Association: saved, not owned
        self.topic_name = topic_name

    def publish(self, text: str) -> None:
        self.broker.publish(self.topic_name, text)
