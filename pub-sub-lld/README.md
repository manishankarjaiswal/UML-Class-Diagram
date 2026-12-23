# Pub/Sub System: Low-Level Design Made Simple

*A system that sends one message to everyone who wants it, built in four easy steps, with pictures and Python code.*

**Pub/Sub** is short for **Publish/Subscribe**. The [UML guide](../README.md) taught you the six arrows. This design needs **four** of them. That is normal: a good design uses only the arrows it needs. For every arrow, we ask the same question: **why this one?**

**In this folder:** read this page first. Then open the code files in this order:

| File | What is inside |
|---|---|
| [`message.py`](message.py) | `Message` |
| [`subscriber.py`](subscriber.py) | `Subscriber`, the promise every subscriber makes, and `DeliveryError` |
| [`email_subscriber.py`](email_subscriber.py) | `EmailSubscriber` |
| [`phone_subscriber.py`](phone_subscriber.py) | `PhoneSubscriber`, which can be off |
| [`subscription.py`](subscription.py) | `Subscription`, the waiting line of one subscriber |
| [`topic.py`](topic.py) | `Topic` |
| [`broker.py`](broker.py) | `Broker`, which connects everything |
| [`publisher.py`](publisher.py) | `Publisher` |
| [`main.py`](main.py) | A small example you can run |
| [`test_pub_sub.py`](test_pub_sub.py) | Small tests |

A line like `from topic import Topic` means "bring `Topic` from the file `topic.py`".

To run the example, open a terminal in this folder (Python 3.10 or newer):

```bash
python3 main.py
```

To run the tests:

```bash
python3 -m unittest
```

## What are we building?

Think of a YouTube channel. The channel uploads one video, and everyone who subscribed gets a notification. The channel does not call each person. It does not even know who they are.

> A publisher sends a message to a topic. The broker keeps the message for everyone who subscribed to that topic, and then delivers it. If a subscriber cannot receive it now, the message waits.

![Publishers send to topics inside the broker, and the broker sends to subscribers](images/01-idea.png)

Four simple rules:

1. Every subscriber of a topic gets every new message of that topic.
2. A publisher never needs to know who the subscribers are.
3. A new subscriber gets only the messages sent **after** joining.
4. If one subscriber cannot receive a message now, the others still get theirs.

We are skipping saving to disk, many servers, and reading old messages again.

## Find the classes

Look for the **nouns** in the story. They usually become classes.

| In the story | Class |
|---|---|
| message | `Message` |
| who receives | `Subscriber`, with `EmailSubscriber` and `PhoneSubscriber` |
| topic | `Topic` |
| one person following one topic | `Subscription` |
| the one in the middle | `Broker` |
| who sends | `Publisher` |

`Subscription` is the tricky one. It is easy to miss, and it is the most important idea on this page. You will meet it in Step 2.

## Step 1: The message and the subscribers

![EmailSubscriber and PhoneSubscriber realize Subscriber, and Subscriber depends on Message](images/03-subscribers.png)

**File: [`message.py`](message.py)**

```python
class Message:
    def __init__(self, topic_name: str, text: str) -> None:
        self.topic_name = topic_name
        self.text = text
```

**File: [`subscriber.py`](subscriber.py)**

```python
from abc import ABC, abstractmethod

from message import Message


class DeliveryError(Exception):
    """The subscriber could not receive the message."""


class Subscriber(ABC):
    @abstractmethod
    def receive(self, message: Message) -> None:
        """Every subscriber must provide this."""
```

`Subscriber` has no working code. It only says: "Anyone who wants messages must have `receive()`."

**File: [`email_subscriber.py`](email_subscriber.py)**

```python
from message import Message
from subscriber import Subscriber


class EmailSubscriber(Subscriber):  # Realization
    def __init__(self, address: str) -> None:
        self.address = address

    def receive(self, message: Message) -> None:
        print(f"Email to {self.address}: [{message.topic_name}] {message.text}")
```

**File: [`phone_subscriber.py`](phone_subscriber.py)**

```python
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
```

When a phone is off, it raises a `DeliveryError`. This is how a subscriber says, "I could not take it. Please try again later." Every subscriber must use this error for that. Any other error means a mistake in the code, so we do not hide it.

**Why these arrows?**

- **EmailSubscriber to Subscriber is realization.** The parent is only a promise, and the email subscriber keeps it.
- **Subscriber to Message is dependency.** It reads the message once and does not save it.

## Step 2: The topic and its subscriptions

**Think about this first:** Asha's email works, but Ravi's phone is off. A message arrives. Where do we keep it for Ravi?

- If we keep **one** waiting line for the whole topic, everyone must wait for Ravi.
- So we give **each subscriber their own** waiting line. That is a `Subscription`.

![Each subscription has its own waiting line: Asha's is empty, and Ravi's has two messages](images/02-waiting.png)

**File: [`subscription.py`](subscription.py)**

```python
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
```

Look closely at `deliver()`. It sends the first message, and removes it **only after** it was received. If the phone is off, we stop, and the message stays first in line. The message is not lost, and the order stays correct.

A `deque` is a list that can quickly remove items from its front, just like a real waiting line.

**File: [`topic.py`](topic.py)**

```python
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
```

`publish()` only puts the message in every waiting line. It does not wait for anyone to receive it, so publishing is fast.

`deliver()` does the sending later. It gives back the number of messages that are still waiting. In our example we call it by hand. In a real system, a background worker calls it again and again.

![Topic is composed of Subscriptions, and Subscription is associated with Message and Subscriber](images/04-topic.png)

**Why these arrows?**

- **Topic to Subscription is composition.** The topic creates its own subscriptions. When you unsubscribe, that subscription is thrown away, together with its waiting messages.
- **Subscription to Subscriber is association.** It saves the subscriber but does not own it. After unsubscribing, Asha still exists and can follow other topics.
- **Subscription to Message is association.** The waiting line points to messages. One message can wait in many lines at the same time.
- **Topic to Message is dependency.** The topic creates a message and passes it on, but does not save it.

## Step 3: The broker and the publisher

Think of `Broker` as a post office. Everyone talks to it, so nobody needs to talk to each other.

![Publisher is associated with Broker, and Broker is composed of Topics](images/05-broker.png)

**File: [`broker.py`](broker.py)**

```python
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
```

Most of its methods are one line: find the right topic, and let the topic do the work.

**File: [`publisher.py`](publisher.py)**

```python
from broker import Broker


class Publisher:
    def __init__(self, broker: Broker, topic_name: str) -> None:
        self.broker = broker  # Association: saved, not owned
        self.topic_name = topic_name

    def publish(self, text: str) -> None:
        self.broker.publish(self.topic_name, text)
```

Read this class again. There is no word about email, phones, Asha or Ravi. That is the whole point of Pub/Sub: **the sender and the receivers do not know each other**, so you can change one side without touching the other.

**Why these arrows?**

- **Broker to Topic is composition.** The broker creates the topics and looks after them. Without the broker, they mean nothing.
- **Publisher to Broker is association.** The publisher saves the broker, but did not create it. Many publishers can use the same broker.

## The full picture

![Full class diagram of the Pub/Sub system using realization, association, composition and dependency](images/06-full-diagram.png)

*A few "uses for a moment" arrows are left out to keep the picture clear, like a Subscriber reading a Message.*

Start from `Publisher` and read one line at a time:

- Publisher **knows about** the Broker. *(association)*
- Broker **owns** its Topics, and each Topic **owns** its Subscriptions. *(composition)*
- Subscription **knows about** one Subscriber and its waiting Messages. *(association)*
- Topic **creates** a Message and passes it on. *(dependency)*
- EmailSubscriber and PhoneSubscriber **promise to do** what Subscriber says. *(realization)*

Now look for an arrow from Publisher to Subscriber. There is none!

**Why not the other two arrows?**

- **Inheritance:** the only parent here, `Subscriber`, has no working code to share.
- **Aggregation:** no class here simply collects parts that were created outside. Subscribers do come from outside, but each one is saved inside its own `Subscription`.

## Step 4: Let's run it

Asha follows both topics by email. Ravi follows only cricket, and the phone is off at first.

**File: [`main.py`](main.py)**

```python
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
```

Output:

```text
Ravi's phone is off
Email to asha@example.com: [cricket] India won
Email to asha@example.com: [movies] New film today
Still waiting: 1
Ravi's phone is on
Message on Ravi's phone: [cricket] India won
Still waiting: 0
```

Asha got both messages at once, even though Ravi's phone was off. When the phone came back on, Ravi got the waiting message. Asha did not get anything twice.

## Is this the Observer pattern?

They are close relatives, and interviewers like to ask about it:

| | Observer | Pub/Sub |
|---|---|---|
| Who sends to the receivers? | The sender itself | A broker in the middle |
| Does the sender keep a list of receivers? | Yes | No |
| When do receivers get it? | Usually at once | Often later, from a waiting line |

## Three things to say in an interview

1. **Explain the waiting lines early.** "Each subscription has its own line, so one slow subscriber does not block the others."
2. **Say when a message is removed.** "Only after it was received." If the waiting lines are also saved to disk, no message is lost even when the system stops, but one may arrive twice. This is called **at-least-once** delivery. Our lines are only in memory, so they are lost when the program stops.
3. **Mention what a real system adds.** Many background workers with a **lock**, saving messages to disk, and a limit on how long a message can wait. Kafka and RabbitMQ are well-known examples.

## Practice time

1. Add a `WhatsAppSubscriber` class. Did you have to change `Broker` or `Topic`? You should not.
2. A phone is broken forever. Its messages wait and wait. How would you fix it?
3. A new subscriber wants to see the last 10 messages of a topic. What would you change?
4. Which arrow fits: a `Subscription` is given a `Filter` from outside, saves it, and asks it, "Does this subscriber want this message?"

**Answer for 2:** count the failed tries. After, say, 5 tries, move the message to a separate list so that a person can look at it. This is called a **dead letter queue**.

**Answer for 3:** let the topic save its last 10 messages, for example in `deque(maxlen=10)`. When someone subscribes, put them in the new waiting line first. Topic to Message then becomes association, because the topic now saves them.

**Answer for 4:** association, because the subscription saves the filter but did not create it. It is a helper, not a part.

Now close this page and try to draw the full picture from memory. The arrows you miss are the ones to revise.
