# BookMyShow: Low-Level Design Made Simple

*A small movie ticket app like BookMyShow, built in five easy steps, with pictures and Python code for each step.*

The [UML guide](../README.md) taught you the six arrows. Here we use **all six** in one small design. For every arrow, we ask the same question: **why this one?**

**In this folder:** read this page first. Then open the code files in this order:

| File | What is inside |
|---|---|
| [`seats.py`](seats.py) | `Seat`, `SilverSeat`, `GoldSeat` |
| [`theatre.py`](theatre.py) | `Screen`, `Theatre` |
| [`movie.py`](movie.py) | `Movie` |
| [`show.py`](show.py) | `SeatStatus`, `ShowSeat`, `Show` |
| [`pricing.py`](pricing.py) | `PricingStrategy`, `NormalPricing`, `WeekendPricing` |
| [`payment.py`](payment.py) | `PaymentMethod`, `UpiPayment`, `CardPayment` |
| [`customer.py`](customer.py) | `Customer` |
| [`booking.py`](booking.py) | `BookingStatus`, `Ticket`, `Booking` |
| [`book_my_show.py`](book_my_show.py) | `BookMyShow`, the app that connects everything |
| [`main.py`](main.py) | A small example you can run |
| [`test_book_my_show.py`](test_book_my_show.py) | Small tests |

A line like `from movie import Movie` means "bring `Movie` from the file `movie.py`".

To run the example, open a terminal in this folder (Python 3.10 or newer):

```bash
python3 main.py
```

To run the tests:

```bash
python3 -m unittest
```

## What are we building?

> A customer picks a show of a movie and chooses seats. The app holds those seats while the customer pays by UPI or card. After payment, the seats are booked and the customer gets a ticket.

Four simple rules:

1. In one show, a seat can be sold only once.
2. Chosen seats are **held** until the customer pays or cancels. Nobody else can take them.
3. You get all the seats you chose, or none of them.
4. Only an unpaid booking can be cancelled.

We are skipping login, food orders, refunds, reviews and the database.

## Find the classes

Look for the **nouns** in the story. They usually become classes.

| In the story | Class |
|---|---|
| seat | `Seat`, with `SilverSeat` and `GoldSeat` |
| the hall with the seats | `Screen` |
| the building with the screens | `Theatre` |
| movie | `Movie` |
| a movie, on a screen, at a time | `Show` |
| one seat **in one show** | `ShowSeat` |
| how the price is decided | `PricingStrategy` |
| UPI or card | `PaymentMethod` |
| the person booking | `Customer` |
| the booking | `Booking` |
| ticket | `Ticket` |
| the app | `BookMyShow` |

Most of these are easy to spot. `ShowSeat` is the tricky one, and it is the most important idea on this page. You will meet it in Step 2.

Each step below uses the classes from the steps before it. The code for each step is in its own small files, so you can read a little at a time.

## Step 1: Seats and theatre

First, the seats:

![SilverSeat and GoldSeat inherit from Seat](images/01-seats.png)

**File: [`seats.py`](seats.py)**

```python
class Seat:
    def __init__(self, name: str, price: int) -> None:
        self.name = name
        self.price = price

    def label(self) -> str:
        return f"{type(self).__name__} {self.name}"


class SilverSeat(Seat):  # Inheritance: SilverSeat is a Seat
    def __init__(self, name: str) -> None:
        super().__init__(name, 150)


class GoldSeat(Seat):  # Inheritance: GoldSeat is a Seat
    def __init__(self, name: str) -> None:
        super().__init__(name, 250)
```

Next, the building that holds them:

![Theatre is composed of Screens, and Screen is composed of Seats](images/02-theatre.png)

**File: [`theatre.py`](theatre.py)**

```python
from seats import GoldSeat, Seat, SilverSeat


class Screen:
    def __init__(self, name: str, silver: int, gold: int) -> None:
        self.name = name
        silver_seats = [SilverSeat(f"S{n}") for n in range(1, silver + 1)]
        gold_seats = [GoldSeat(f"G{n}") for n in range(1, gold + 1)]
        self.seats: list[Seat] = [*silver_seats, *gold_seats]  # Composition


class Theatre:
    def __init__(self, name: str, city: str) -> None:
        self.name = name
        self.city = city
        self.screens: list[Screen] = []

    def add_screen(self, silver: int, gold: int) -> Screen:
        screen = Screen(f"Screen {len(self.screens) + 1}", silver, gold)  # Composition
        self.screens.append(screen)
        return screen
```

A screen with 3 silver and 2 gold seats gets the names `S1`, `S2`, `S3`, `G1` and `G2`.

**Why these arrows?**

- **GoldSeat to Seat is inheritance.** "A gold seat is a seat" sounds right, and it reuses the working code in `label()`.
- **Theatre to Screen is composition.** The theatre creates its own screens. Break down the theatre, and its screens are gone too.
- **Screen to Seat is composition**, for the same reason.

## Step 2: The movie and the show

**Think about this first:** seat G1 is sold for the 6 pm show. Is it sold for the 9 pm show too?

No! It is the same chair, but each show sells it again. So we cannot write "sold" on the `Seat` itself. We need one small record for **each seat in each show**. That record is `ShowSeat`.

| | 6 pm show | 9 pm show |
|---|---|---|
| Seat G1 | `ShowSeat`: booked | `ShowSeat`: free |

![Show is associated with Movie and Screen, and is composed of ShowSeats](images/03-show.png)

**File: [`movie.py`](movie.py)**

```python
class Movie:
    def __init__(self, title: str, minutes: int) -> None:
        self.title = title
        self.minutes = minutes
```

**File: [`show.py`](show.py)**

```python
from datetime import datetime
from enum import Enum

from movie import Movie
from seats import Seat
from theatre import Screen


class SeatStatus(Enum):
    FREE = "free"
    HELD = "held"
    BOOKED = "booked"


class ShowSeat:
    def __init__(self, seat: Seat) -> None:
        self.seat = seat  # Association: saved, not owned
        self.status = SeatStatus.FREE

    def hold(self) -> None:
        if self.status != SeatStatus.FREE:
            raise ValueError("Only a free seat can be held")
        self.status = SeatStatus.HELD

    def book(self) -> None:
        if self.status != SeatStatus.HELD:
            raise ValueError("Only a held seat can be booked")
        self.status = SeatStatus.BOOKED

    def release(self) -> None:
        if self.status != SeatStatus.HELD:
            raise ValueError("Only a held seat can be released")
        self.status = SeatStatus.FREE


class Show:
    def __init__(self, movie: Movie, screen: Screen, start_time: datetime) -> None:
        self.movie = movie  # Association: saved, not owned
        self.screen = screen  # Association: saved, not owned
        self.start_time = start_time
        self.show_seats = [ShowSeat(seat) for seat in screen.seats]  # Composition

    def free_seats(self) -> list[str]:
        return [s.seat.name for s in self.show_seats if s.status == SeatStatus.FREE]

    def hold_seats(self, seat_names: list[str]) -> list[ShowSeat]:
        chosen = [s for s in self.show_seats if s.seat.name in seat_names]
        if not chosen or len(chosen) != len(seat_names):
            raise ValueError("Please choose valid seats")
        if any(s.status != SeatStatus.FREE for s in chosen):
            raise ValueError("One of these seats is already taken")
        for show_seat in chosen:
            show_seat.hold()
        return chosen
```

A show seat moves through a few stages:

![Show seat states: free, held and booked](images/04-seat-states.png)

*These arrows mean "can move to". They are not class diagram arrows.*

`hold_seats()` looks long, but it does three things: **find** the seats, **check** that all of them are free, then **hold** them. It checks everything before it holds anything, so you never end up with only half of your seats.

**Why these arrows?**

- **Show to Movie and Screen is association.** The show saves both, but they were created outside. When the show is over, the movie and the screen still exist.
- **Show to ShowSeat is composition.** The show creates its own show seats, and they mean nothing without that show.
- **ShowSeat to Seat is association.** The show seat points to the real chair, but does not own it. Many shows use the same chair.

## Step 3: The price and the payment

First, the price:

![BookMyShow is associated with PricingStrategy, which is realized by NormalPricing and WeekendPricing](images/05-pricing.png)

**File: [`pricing.py`](pricing.py)**

```python
from abc import ABC, abstractmethod

from seats import Seat


class PricingStrategy(ABC):
    @abstractmethod
    def price(self, seat: Seat) -> int:
        """Every pricing rule must provide this."""


class NormalPricing(PricingStrategy):  # Realization
    def price(self, seat: Seat) -> int:
        return seat.price


class WeekendPricing(PricingStrategy):  # Realization
    def price(self, seat: Seat) -> int:
        return seat.price + 50
```

| Seat | Normal price | Weekend price |
|---|---|---|
| Silver | Rs 150 | 150 + 50 = Rs 200 |
| Gold | Rs 250 | 250 + 50 = Rs 300 |

**Why not just use `if weekend:` inside the app?** Because every new rule would mean editing the main class again. Now a new rule is just a new class. This is called the **Strategy pattern**.

Next, the payment:

![Booking depends on PaymentMethod, which is realized by UpiPayment and CardPayment](images/06-payment.png)

**File: [`payment.py`](payment.py)**

```python
from abc import ABC, abstractmethod


class PaymentMethod(ABC):
    @abstractmethod
    def pay(self, amount: int) -> None:
        """Every payment method must provide this."""


class UpiPayment(PaymentMethod):  # Realization
    def pay(self, amount: int) -> None:
        print(f"Paid Rs {amount} using UPI")


class CardPayment(PaymentMethod):  # Realization
    def pay(self, amount: int) -> None:
        print(f"Paid Rs {amount} by card")
```

**Why these arrows?**

- **NormalPricing to PricingStrategy is realization.** The parent has no working code, only a promise: "I will have `price()`." UpiPayment to PaymentMethod is the same idea.
- **BookMyShow to PricingStrategy is association**, because the app **saves** it in `self.pricing`. You will see this in Step 5.
- **Booking to PaymentMethod is dependency**, because the booking **uses it once** and does not save it. You will see this in the next step.

## Step 4: The booking

![Booking is associated with Customer, Show and ShowSeat, and is composed of a Ticket](images/07-booking.png)

**File: [`customer.py`](customer.py)**

```python
class Customer:
    def __init__(self, name: str, phone: str) -> None:
        self.name = name
        self.phone = phone
```

**File: [`booking.py`](booking.py)**

```python
from enum import Enum

from customer import Customer
from payment import PaymentMethod
from show import Show, ShowSeat


class BookingStatus(Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"


class Ticket:
    def __init__(self, booking_id: int, seat_names: list[str]) -> None:
        self.booking_id = booking_id
        self.seat_names = seat_names


class Booking:
    def __init__(
        self,
        booking_id: int,
        customer: Customer,
        show: Show,
        show_seats: list[ShowSeat],
        amount: int,
    ) -> None:
        self.booking_id = booking_id
        self.customer = customer  # Association: saved, not owned
        self.show = show  # Association: saved, not owned
        self.show_seats = show_seats  # Association: saved, not owned
        self.amount = amount
        self.status = BookingStatus.PENDING
        self.ticket: Ticket | None = None

    def seat_names(self) -> list[str]:
        return [show_seat.seat.name for show_seat in self.show_seats]

    def pay(self, method: PaymentMethod) -> Ticket:
        if self.status != BookingStatus.PENDING:
            raise ValueError("Only a pending booking can be paid")
        method.pay(self.amount)  # Dependency: used, not saved
        for show_seat in self.show_seats:
            show_seat.book()
        self.status = BookingStatus.CONFIRMED
        self.ticket = Ticket(self.booking_id, self.seat_names())  # Composition
        return self.ticket

    def cancel(self) -> None:
        if self.status != BookingStatus.PENDING:
            raise ValueError("Only a pending booking can be cancelled")
        for show_seat in self.show_seats:
            show_seat.release()
        self.status = BookingStatus.CANCELLED
```

A new booking is `PENDING`. Then one of two things happens:

- **`pay()`**: take the payment, book the seats, create the ticket. The booking is now `CONFIRMED`.
- **`cancel()`**: free the seats again. The booking is now `CANCELLED`.

If the payment fails, the code stops at `method.pay()`. The seats stay held, so the customer can try again.

**Why these arrows?**

- **Booking to Customer, Show and ShowSeat is association.** The booking saves them, but they were created outside and exist without it.
- **Booking to Ticket is composition.** The booking creates its own ticket, and a ticket without a booking means nothing.
- **Why `0..1`?** Before payment there is no ticket. After payment there is one.
- **Why `1..*`?** A booking must have at least one seat, and it can have many.

## Step 5: The app

Think of `BookMyShow` as the ticket counter. It asks the right classes to do the work.

![BookMyShow aggregates Theatres and is composed of Shows and Bookings](images/08-app.png)

**File: [`book_my_show.py`](book_my_show.py)**

```python
from datetime import datetime

from booking import Booking
from customer import Customer
from movie import Movie
from pricing import PricingStrategy
from show import Show
from theatre import Screen, Theatre


class BookMyShow:
    def __init__(self, pricing: PricingStrategy) -> None:
        self.pricing = pricing  # Association: saved, not owned
        self.theatres: list[Theatre] = []
        self.shows: list[Show] = []
        self.bookings: list[Booking] = []

    def add_theatre(self, theatre: Theatre) -> None:
        self.theatres.append(theatre)  # Aggregation: created outside

    def add_show(self, movie: Movie, screen: Screen, start_time: datetime) -> Show:
        show = Show(movie, screen, start_time)  # Composition
        self.shows.append(show)
        return show

    def find_theatres(self, city: str) -> list[Theatre]:
        return [theatre for theatre in self.theatres if theatre.city == city]

    def find_shows(self, title: str) -> list[Show]:
        return [show for show in self.shows if show.movie.title == title]

    def book(self, customer: Customer, show: Show, seat_names: list[str]) -> Booking:
        show_seats = show.hold_seats(seat_names)
        amount = sum(self.pricing.price(s.seat) for s in show_seats)
        booking_id = len(self.bookings) + 1
        booking = Booking(booking_id, customer, show, show_seats, amount)  # Composition
        self.bookings.append(booking)
        return booking
```

Read `book()` like a story: hold the seats, add up the prices, create the booking.

**Why these arrows?**

- **BookMyShow to Theatre is aggregation.** Theatres are created outside and added. If the app closes, the buildings are still there.
- **BookMyShow to Show and Booking is composition.** The app creates these records, and they belong to the app.

Compare these two lines, because this is the whole difference:

```text
Aggregation:  self.theatres.append(theatre)              # received from outside
Composition:  show = Show(movie, screen, start_time)     # created inside
```

## The full picture

![Full class diagram of BookMyShow using all six relationships](images/09-full-diagram.png)

*The status lists are left out, and so are the places where a class uses another one only to do its work, like pricing reading a seat.*

Start from `BookMyShow` at the top and read one line at a time:

- SilverSeat and GoldSeat **are** Seats. *(inheritance)*
- NormalPricing and UpiPayment **promise to do** what their interface says. *(realization)*
- Booking **knows about** its Customer, Show and ShowSeats. *(association)*
- BookMyShow **has** Theatres, but does not own them. *(aggregation)*
- Theatre **owns** Screens, and each Screen **owns** its Seats. *(composition)*
- Booking **uses** a PaymentMethod for a moment. *(dependency)*

## Let's run it

Asha chooses S1 and G1. Before she pays, Ravi tries to take G1.

**File: [`main.py`](main.py)**

```python
from datetime import datetime

from book_my_show import BookMyShow
from customer import Customer
from movie import Movie
from payment import UpiPayment
from pricing import NormalPricing
from theatre import Theatre


def main() -> None:
    app = BookMyShow(NormalPricing())
    theatre = Theatre("City Cinema", "Pune")
    app.add_theatre(theatre)
    screen = theatre.add_screen(silver=3, gold=2)
    app.add_show(Movie("Star Journey", 120), screen, datetime(2026, 1, 1, 18, 0))

    print(f"Theatre in Pune: {app.find_theatres('Pune')[0].name}")
    show = app.find_shows("Star Journey")[0]
    print(f"Free seats: {', '.join(show.free_seats())}")

    booking = app.book(Customer("Asha", "90000 03333"), show, ["S1", "G1"])
    labels = [show_seat.seat.label() for show_seat in booking.show_seats]
    print(f"Asha is holding {', '.join(labels)} for Rs {booking.amount}")

    try:
        app.book(Customer("Ravi", "90000 01111"), show, ["G1"])
    except ValueError as error:
        print(f"Ravi tried G1: {error}")

    ticket = booking.pay(UpiPayment())
    print(f"Ticket for booking {ticket.booking_id}: {', '.join(ticket.seat_names)}")
    print(f"Free seats now: {', '.join(show.free_seats())}")


if __name__ == "__main__":
    main()
```

Output:

```text
Theatre in Pune: City Cinema
Free seats: S1, S2, S3, G1, G2
Asha is holding SilverSeat S1, GoldSeat G1 for Rs 400
Ravi tried G1: One of these seats is already taken
Paid Rs 400 using UPI
Ticket for booking 1: S1, G1
Free seats now: S2, S3, G2
```

Ravi cannot take G1, because it is held for Asha. The price is 150 + 250 = Rs 400. To use weekend prices, you change two lines in `main.py`: import `WeekendPricing` instead of `NormalPricing`, and write `BookMyShow(WeekendPricing())`. `test_demo_runs` will then fail, because it expects Rs 400. That is normal: change the price in the test too.

## Three things to say in an interview

1. **Explain `ShowSeat` early.** "The chair is the same, but its status is different for every show." This is the heart of the design.
2. **Explain your arrows.** "The screen owns its seats, so this is composition."
3. **Mention two people choosing the same seat at the same moment.** Both could see it as free. A real app uses a **lock**, so that only one of them gets it. Real apps also free a held seat if nobody pays within a few minutes. We skipped both here to keep the code simple.

## Practice time

1. Add a `WalletPayment` class in `payment.py`. Did you have to change `Booking`? You should not.
2. Add a `MorningPricing` class in `pricing.py` that takes Rs 30 off every seat.
3. A customer chooses seats and closes the app without paying. The seats stay held forever. How would you fix it?
4. Which arrow fits: a movie and its list of actors, who also act in other movies?

**Answer for 3:** save the time when the booking was made. If it is still `PENDING` after, say, 10 minutes, call `cancel()` on it. That frees the seats.

**Answer for 4:** aggregation, because the movie has actors but does not own them. They exist without it.

Now close this page and try to draw the full picture from memory. The arrows you miss are the ones to revise.
