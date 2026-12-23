"""Run with: python3 -m unittest"""

import io
import unittest
from contextlib import redirect_stdout

from broker import Broker
from email_subscriber import EmailSubscriber
from main import main
from message import Message
from phone_subscriber import PhoneSubscriber
from publisher import Publisher
from subscriber import DeliveryError, Subscriber


class ListSubscriber(Subscriber):
    """Keeps what it receives, so that tests can look at it."""

    def __init__(self):
        self.texts = []
        self.is_working = True

    def receive(self, message):
        if not self.is_working:
            raise DeliveryError("Not working")
        self.texts.append(message.text)


class PubSubTests(unittest.TestCase):
    def setUp(self):
        self.broker = Broker()
        self.broker.create_topic("cricket")
        self.broker.create_topic("movies")
        self.asha = ListSubscriber()
        self.ravi = ListSubscriber()

    def send(self, *texts, topic="cricket"):
        publisher = Publisher(self.broker, topic)
        for text in texts:
            publisher.publish(text)

    def test_every_subscriber_of_the_topic_gets_the_message(self):
        self.broker.subscribe("cricket", self.asha)
        self.broker.subscribe("cricket", self.ravi)
        self.send("one")
        self.assertEqual(self.broker.deliver(), 0)
        self.assertEqual(self.asha.texts, ["one"])
        self.assertEqual(self.ravi.texts, ["one"])

    def test_other_topics_are_not_mixed(self):
        self.broker.subscribe("cricket", self.asha)
        self.broker.subscribe("movies", self.ravi)
        self.send("match")
        self.send("film", topic="movies")
        self.broker.deliver()
        self.assertEqual(self.asha.texts, ["match"])
        self.assertEqual(self.ravi.texts, ["film"])

    def test_one_subscriber_can_follow_many_topics(self):
        self.broker.subscribe("cricket", self.asha)
        self.broker.subscribe("movies", self.asha)
        self.send("match")
        self.send("film", topic="movies")
        self.broker.deliver()
        self.assertEqual(self.asha.texts, ["match", "film"])

    def test_publishing_does_not_wait_for_subscribers(self):
        self.broker.subscribe("cricket", self.asha)
        self.send("one")
        self.assertEqual(self.asha.texts, [])

    def test_message_is_delivered_only_once(self):
        self.broker.subscribe("cricket", self.asha)
        self.send("one")
        self.broker.deliver()
        self.broker.deliver()
        self.assertEqual(self.asha.texts, ["one"])

    def test_new_subscriber_gets_only_new_messages(self):
        self.send("old")
        self.broker.subscribe("cricket", self.asha)
        self.send("new")
        self.broker.deliver()
        self.assertEqual(self.asha.texts, ["new"])

    def test_messages_wait_in_order_and_others_are_not_blocked(self):
        self.broker.subscribe("cricket", self.ravi)
        self.broker.subscribe("cricket", self.asha)
        self.ravi.is_working = False
        self.send("one", "two")
        self.assertEqual(self.broker.deliver(), 2)
        self.assertEqual(self.asha.texts, ["one", "two"])
        self.assertEqual(self.ravi.texts, [])
        self.ravi.is_working = True
        self.send("three")
        self.assertEqual(self.broker.deliver(), 0)
        self.assertEqual(self.ravi.texts, ["one", "two", "three"])

    def test_waiting_messages_are_added_up_for_all_topics(self):
        for topic in ("cricket", "movies"):
            self.broker.subscribe(topic, self.ravi)
            self.send("one", topic=topic)
        self.ravi.is_working = False
        self.assertEqual(self.broker.deliver(), 2)

    def test_no_messages_after_unsubscribing(self):
        self.broker.subscribe("cricket", self.ravi)
        self.broker.subscribe("cricket", self.asha)
        self.send("one")
        self.broker.unsubscribe("cricket", self.asha)
        self.send("two")
        self.broker.deliver()
        self.assertEqual(self.asha.texts, [])
        self.assertEqual(self.ravi.texts, ["one", "two"])

    def test_leaving_during_delivery_does_not_skip_the_next_subscriber(self):
        class OneTimeSubscriber(ListSubscriber):
            def receive(subscriber, message):
                super().receive(message)
                self.broker.unsubscribe("cricket", subscriber)

        self.broker.subscribe("cricket", OneTimeSubscriber())
        self.broker.subscribe("cricket", self.asha)
        self.send("one")
        self.broker.deliver()
        self.assertEqual(self.asha.texts, ["one"])

    def test_other_errors_are_not_hidden(self):
        class BrokenSubscriber(Subscriber):
            def receive(self, message):
                raise RuntimeError("A mistake in the code")

        self.broker.subscribe("cricket", BrokenSubscriber())
        self.send("one")
        with self.assertRaises(RuntimeError):
            self.broker.deliver()

    def test_wrong_requests_are_rejected(self):
        self.broker.subscribe("cricket", self.asha)
        wrong_requests = {
            "topic exists": lambda: self.broker.create_topic("cricket"),
            "no topic to publish": lambda: self.send("one", topic="food"),
            "no topic to follow": lambda: self.broker.subscribe("food", self.asha),
            "already follows": lambda: self.broker.subscribe("cricket", self.asha),
            "not following": lambda: self.broker.unsubscribe("cricket", self.ravi),
        }
        for name, request in wrong_requests.items():
            with self.subTest(name), self.assertRaises(ValueError):
                request()

    def test_email_and_phone_print_the_message(self):
        output = io.StringIO()
        message = Message("cricket", "India won")
        with redirect_stdout(output):
            EmailSubscriber("asha@example.com").receive(message)
            PhoneSubscriber("Ravi").receive(message)
        self.assertEqual(
            output.getvalue(),
            "Email to asha@example.com: [cricket] India won\n"
            "Message on Ravi's phone: [cricket] India won\n",
        )

    def test_phone_that_is_off_cannot_receive(self):
        phone = PhoneSubscriber("Ravi")
        phone.is_on = False
        with self.assertRaises(DeliveryError):
            phone.receive(Message("cricket", "India won"))

    def test_demo_runs(self):
        output = io.StringIO()
        with redirect_stdout(output):
            main()
        self.assertIn("Still waiting: 1", output.getvalue())
        self.assertTrue(output.getvalue().endswith("Still waiting: 0\n"))


if __name__ == "__main__":
    unittest.main()
