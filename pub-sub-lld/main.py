from broker import Broker
from email_subscriber import EmailSubscriber
from phone_subscriber import PhoneSubscriber
from publisher import Publisher


def main() -> None:
    broker = Broker()
    broker.create_topic("cricket")
    broker.create_topic("movies")

    asha = EmailSubscriber("asha@example.com")
    ravi = PhoneSubscriber("Ravi")
    broker.subscribe("cricket", asha)
    broker.subscribe("movies", asha)
    broker.subscribe("cricket", ravi)

    cricket_news = Publisher(broker, "cricket")
    movie_news = Publisher(broker, "movies")

    ravi.is_on = False
    print("Ravi's phone is off")
    cricket_news.publish("India won")
    movie_news.publish("New film today")
    print(f"Still waiting: {broker.deliver()}")

    ravi.is_on = True
    print("Ravi's phone is on")
    print(f"Still waiting: {broker.deliver()}")


if __name__ == "__main__":
    main()
