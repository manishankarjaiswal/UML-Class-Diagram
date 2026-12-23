# Hotel Booking: Low-Level Design Made Simple

*A small hotel booking app, built in five easy steps, with pictures and Python code for each step.*

The [UML guide](../README.md) taught you the six arrows. Here we use **all six** in one small design. For every arrow, we ask the same question: **why this one?**

**In this folder:** read this page first. Then open the code files in this order:

| File | What is inside |
|---|---|
| [`rooms.py`](rooms.py) | `Room`, `SingleRoom`, `DoubleRoom`, `SuiteRoom` |
| [`hotel.py`](hotel.py) | `Hotel` |
| [`stay.py`](stay.py) | `Stay`, the dates of a visit |
| [`pricing.py`](pricing.py) | `PricingStrategy`, `NormalPricing`, `HolidayPricing` |
| [`payment.py`](payment.py) | `PaymentMethod`, `UpiPayment`, `CardPayment` |
| [`guest.py`](guest.py) | `Guest` |
| [`booking.py`](booking.py) | `BookingStatus`, `Invoice`, `Booking` |
| [`booking_app.py`](booking_app.py) | `BookingApp`, which connects everything |
| [`main.py`](main.py) | A small example you can run |
| [`test_hotel_booking.py`](test_hotel_booking.py) | Small tests |

A line like `from guest import Guest` means "bring `Guest` from the file `guest.py`".

To run the example, open a terminal in this folder (Python 3.10 or newer):

```bash
python3 main.py
```

To run the tests:

```bash
python3 -m unittest
```

## What are we building?

> A guest chooses a hotel, a type of room and their dates. The app finds a room that is free for those dates and books it. The guest checks in, stays, and pays by UPI or card when checking out. Then they get an invoice.

Four simple rules:

1. A room cannot have two guests' bookings for the same night.
2. A room is free again from the day a guest leaves.
3. The price is fixed when the room is booked.
4. A booking can be cancelled only before check-in.

We are skipping login, food, reviews, refunds and the database.

## Find the classes

Look for the **nouns** in the story. They usually become classes.

| In the story | Class |
|---|---|
| room | `Room`, with `SingleRoom`, `DoubleRoom` and `SuiteRoom` |
| hotel | `Hotel` |
| the dates | `Stay` |
| how the price is decided | `PricingStrategy` |
| UPI or card | `PaymentMethod` |
| guest | `Guest` |
| the booking | `Booking` |
| invoice | `Invoice` |
| the app | `BookingApp` |

Each step below uses the classes from the steps before it. The code for each step is in its own small files, so you can read a little at a time.

## Step 1: Rooms and hotel

First, the rooms:

![SingleRoom, DoubleRoom and SuiteRoom inherit from Room](images/01-rooms.png)

**File: [`rooms.py`](rooms.py)**

```python
class Room:
    def __init__(self, number: int, price: int) -> None:
        self.number = number
        self.price = price  # For one night

    def label(self) -> str:
        return f"{type(self).__name__} {self.number}"


class SingleRoom(Room):  # Inheritance: SingleRoom is a Room
    def __init__(self, number: int) -> None:
        super().__init__(number, 2000)


class DoubleRoom(Room):  # Inheritance: DoubleRoom is a Room
    def __init__(self, number: int) -> None:
        super().__init__(number, 3500)


class SuiteRoom(Room):  # Inheritance: SuiteRoom is a Room
    def __init__(self, number: int) -> None:
        super().__init__(number, 8000)
```

Next, the hotel that holds them:

![Hotel is composed of Rooms](images/02-hotel.png)

**File: [`hotel.py`](hotel.py)**

```python
from rooms import DoubleRoom, Room, SingleRoom, SuiteRoom

RoomType = type[SingleRoom] | type[DoubleRoom] | type[SuiteRoom]


class Hotel:
    def __init__(self, name: str, city: str) -> None:
        self.name = name
        self.city = city
        self.rooms: list[Room] = []

    def add_room(self, room_type: RoomType) -> Room:
        room = room_type(101 + len(self.rooms))  # Composition: created inside
        self.rooms.append(room)
        return room

    def rooms_of(self, room_type: RoomType) -> list[Room]:
        return [room for room in self.rooms if isinstance(room, room_type)]
```

You write `hotel.add_room(DoubleRoom)`. Notice that there are no brackets after `DoubleRoom`. You only say **which kind** of room you want, and the hotel creates it and gives it a number: 101, 102, and so on. `RoomType` is just a short name for "one of these three classes".

**Why these arrows?**

- **DoubleRoom to Room is inheritance.** "A double room is a room" sounds right, and it reuses the working code in `label()`.
- **Hotel to Room is composition.** The hotel creates its own rooms. Break down the hotel, and its rooms are gone too.

## Step 2: The dates

**Think about this first:** Asha has booked room 102 from 10 to 13 January. Is room 102 free?

The right answer is another question: **free for which dates?** So we do not write "booked" on the `Room` itself. We save the dates in a `Stay`, and compare stays with each other.

![Timeline showing which stays clash with Asha's stay](images/03-dates.png)

**File: [`stay.py`](stay.py)**

```python
from datetime import date


class Stay:
    def __init__(self, arrive: date, leave: date) -> None:
        if leave <= arrive:
            raise ValueError("The leaving date must be after the arriving date")
        self.arrive = arrive
        self.leave = leave

    def nights(self) -> int:
        return (self.leave - self.arrive).days

    def overlaps(self, other: "Stay") -> bool:
        return self.arrive < other.leave and other.arrive < self.leave
```

`overlaps()` is the most important line in this design. Two stays clash when **both** of these are true:

- I arrive before you leave.
- You arrive before I leave.

| Asha has 10 to 13 | Ravi arrives before 13? | Asha arrives before Ravi leaves? | Clash? |
|---|---|---|---|
| Ravi wants 12 to 14 | Yes, 12 is before 13 | Yes, 10 is before 14 | **Yes** |
| Ravi wants 13 to 15 | No, 13 is not before 13 | Yes, 10 is before 15 | **No** |

We use `<` and not `<=`, so one guest can leave and the next can arrive on the same day.

## Step 3: The price and the payment

First, the price:

![BookingApp is associated with PricingStrategy, which is realized by NormalPricing and HolidayPricing](images/04-pricing.png)

**File: [`pricing.py`](pricing.py)**

```python
from abc import ABC, abstractmethod

from rooms import Room


class PricingStrategy(ABC):
    @abstractmethod
    def price(self, room: Room, nights: int) -> int:
        """Every pricing rule must provide this."""


class NormalPricing(PricingStrategy):  # Realization
    def price(self, room: Room, nights: int) -> int:
        return room.price * nights


class HolidayPricing(PricingStrategy):  # Realization
    def price(self, room: Room, nights: int) -> int:
        return (room.price + 1000) * nights
```

| Room | Normal, 1 night | Normal, 3 nights | Holiday, 3 nights |
|---|---|---|---|
| Single | Rs 2000 | Rs 6000 | 3000 x 3 = Rs 9000 |
| Double | Rs 3500 | Rs 10500 | 4500 x 3 = Rs 13500 |
| Suite | Rs 8000 | Rs 24000 | 9000 x 3 = Rs 27000 |

**Why not just use `if holiday:` inside the app?** Because every new rule would mean editing the main class again. Now a new rule is just a new class. This is called the **Strategy pattern**.

Next, the payment:

![Booking depends on PaymentMethod, which is realized by UpiPayment and CardPayment](images/05-payment.png)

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
- **BookingApp to PricingStrategy is association**, because the app **saves** it in `self.pricing`. You will see this in Step 5.
- **Booking to PaymentMethod is dependency**, because the booking **uses it once** and does not save it. You will see this in the next step.

## Step 4: The booking

![Booking is associated with Guest, Room and Stay, and is composed of an Invoice](images/06-booking.png)

**File: [`guest.py`](guest.py)**

```python
class Guest:
    def __init__(self, name: str, phone: str) -> None:
        self.name = name
        self.phone = phone
```

**File: [`booking.py`](booking.py)**

```python
from enum import Enum

from guest import Guest
from payment import PaymentMethod
from rooms import Room
from stay import Stay


class BookingStatus(Enum):
    CONFIRMED = "confirmed"
    CHECKED_IN = "checked in"
    CHECKED_OUT = "checked out"
    CANCELLED = "cancelled"


class Invoice:
    def __init__(self, booking_id: int, amount: int) -> None:
        self.booking_id = booking_id
        self.amount = amount


class Booking:
    def __init__(
        self, booking_id: int, guest: Guest, room: Room, stay: Stay, amount: int
    ) -> None:
        self.booking_id = booking_id
        self.guest = guest  # Association: saved, not owned
        self.room = room  # Association: saved, not owned
        self.stay = stay  # Association: saved, not owned
        self.amount = amount
        self.status = BookingStatus.CONFIRMED
        self.invoice: Invoice | None = None

    def blocks(self, room: Room, stay: Stay) -> bool:
        is_active = self.status in (BookingStatus.CONFIRMED, BookingStatus.CHECKED_IN)
        return is_active and self.room is room and self.stay.overlaps(stay)

    def check_in(self) -> None:
        if self.status != BookingStatus.CONFIRMED:
            raise ValueError("Only a confirmed booking can check in")
        self.status = BookingStatus.CHECKED_IN

    def cancel(self) -> None:
        if self.status != BookingStatus.CONFIRMED:
            raise ValueError("Only a confirmed booking can be cancelled")
        self.status = BookingStatus.CANCELLED

    def check_out(self, method: PaymentMethod) -> Invoice:
        if self.status != BookingStatus.CHECKED_IN:
            raise ValueError("Only a checked-in booking can check out")
        method.pay(self.amount)  # Dependency: used, not saved
        self.status = BookingStatus.CHECKED_OUT
        self.invoice = Invoice(self.booking_id, self.amount)  # Composition
        return self.invoice
```

A booking moves through a few stages:

![Booking states: confirmed, checked in, checked out and cancelled](images/07-booking-states.png)

*These arrows mean "can move to". They are not class diagram arrows.*

`check_in()`, `cancel()` and `check_out()` all work the same way: **check** if the move is allowed, then **do** it. If the payment fails, the code stops at `method.pay()`. The guest stays checked in and can try again.

`blocks()` answers one question: "Does this booking stop someone else from taking this room on these dates?" A cancelled or finished booking blocks nothing.

**Why these arrows?**

- **Booking to Guest, Room and Stay is association.** The booking saves them, but they were created outside and exist without it.
- **Booking to Invoice is composition.** The booking creates its own invoice, and an invoice without a booking means nothing.
- **Why `0..1`?** Before check-out there is no invoice. After check-out there is one.

## Step 5: The app

Think of `BookingApp` as the front desk. It asks the right classes to do the work.

![BookingApp aggregates Hotels and is composed of Bookings](images/08-app.png)

**File: [`booking_app.py`](booking_app.py)**

```python
from booking import Booking
from guest import Guest
from hotel import Hotel, RoomType
from pricing import PricingStrategy
from rooms import Room
from stay import Stay


class BookingApp:
    def __init__(self, pricing: PricingStrategy) -> None:
        self.pricing = pricing  # Association: saved, not owned
        self.hotels: list[Hotel] = []
        self.bookings: list[Booking] = []

    def add_hotel(self, hotel: Hotel) -> None:
        self.hotels.append(hotel)  # Aggregation: created outside

    def find_hotels(self, city: str) -> list[Hotel]:
        return [hotel for hotel in self.hotels if hotel.city == city]

    def is_free(self, room: Room, stay: Stay) -> bool:
        return not any(booking.blocks(room, stay) for booking in self.bookings)

    def find_room(self, hotel: Hotel, room_type: RoomType, stay: Stay) -> Room:
        for room in hotel.rooms_of(room_type):
            if self.is_free(room, stay):
                return room
        raise ValueError("No room is free for these dates")

    def book(
        self, guest: Guest, hotel: Hotel, room_type: RoomType, stay: Stay
    ) -> Booking:
        room = self.find_room(hotel, room_type, stay)
        amount = self.pricing.price(room, stay.nights())
        booking_id = len(self.bookings) + 1
        booking = Booking(booking_id, guest, room, stay, amount)  # Composition
        self.bookings.append(booking)
        return booking
```

Read the main methods like a story:

- **`is_free()`**: a room is free if no booking blocks it.
- **`find_room()`**: go through the rooms of the right type, and take the first free one.
- **`book()`**: find a room, get the price, create the booking.

**Why these arrows?**

- **BookingApp to Hotel is aggregation.** Hotels are created outside and added. If the app closes, the hotels are still there.
- **BookingApp to Booking is composition.** The app creates the bookings, and they are its own records.

Compare these two lines, because this is the whole difference:

```text
Aggregation:  self.hotels.append(hotel)                                  # received from outside
Composition:  booking = Booking(booking_id, guest, room, stay, amount)   # created inside
```

## The full picture

![Full class diagram of the hotel booking app using all six relationships](images/09-full-diagram.png)

*The status list is left out, and so are the places where a class uses another one only to do its work, like pricing reading a room.*

Start from `BookingApp` at the top and read one line at a time:

- SingleRoom, DoubleRoom and SuiteRoom **are** Rooms. *(inheritance)*
- NormalPricing and UpiPayment **promise to do** what their interface says. *(realization)*
- Booking **knows about** its Guest, Room and Stay. *(association)*
- BookingApp **has** Hotels, but does not own them. *(aggregation)*
- Hotel **owns** its Rooms, and Booking **owns** its Invoice. *(composition)*
- Booking **uses** a PaymentMethod for a moment. *(dependency)*

## Let's run it

The hotel has only one double room. Asha books it from 10 to 13 January. Then Ravi tries two different dates.

**File: [`main.py`](main.py)**

```python
from datetime import date

from booking_app import BookingApp
from guest import Guest
from hotel import Hotel
from payment import UpiPayment
from pricing import NormalPricing
from rooms import DoubleRoom, SingleRoom
from stay import Stay


def main() -> None:
    app = BookingApp(NormalPricing())
    sea_view = Hotel("Sea View", "Goa")
    sea_view.add_room(SingleRoom)
    sea_view.add_room(DoubleRoom)
    app.add_hotel(sea_view)

    hotel = app.find_hotels("Goa")[0]
    print(f"Hotel in Goa: {hotel.name}")

    asha = Guest("Asha", "90000 03333")
    asha_stay = Stay(date(2026, 1, 10), date(2026, 1, 13))
    booking = app.book(asha, hotel, DoubleRoom, asha_stay)
    print(f"Asha gets {booking.room.label()} for {asha_stay.nights()} nights")

    ravi = Guest("Ravi", "90000 01111")
    try:
        app.book(ravi, hotel, DoubleRoom, Stay(date(2026, 1, 12), date(2026, 1, 14)))
    except ValueError as error:
        print(f"Ravi, 12 to 14 January: {error}")

    later_stay = Stay(date(2026, 1, 13), date(2026, 1, 15))
    ravi_booking = app.book(ravi, hotel, DoubleRoom, later_stay)
    print(f"Ravi, 13 to 15 January: gets {ravi_booking.room.label()}")

    booking.check_in()
    invoice = booking.check_out(UpiPayment())
    print(f"Invoice for booking {invoice.booking_id}: Rs {invoice.amount}")


if __name__ == "__main__":
    main()
```

Output:

```text
Hotel in Goa: Sea View
Asha gets DoubleRoom 102 for 3 nights
Ravi, 12 to 14 January: No room is free for these dates
Ravi, 13 to 15 January: gets DoubleRoom 102
Paid Rs 10500 using UPI
Invoice for booking 1: Rs 10500
```

Ravi's first dates clash with Asha's stay. His second dates start on the day she leaves, so he gets the same room. Asha pays 3500 x 3 = Rs 10500.

To use holiday prices, you change two lines in `main.py`: import `HolidayPricing` instead of `NormalPricing`, and write `BookingApp(HolidayPricing())`. `test_demo_runs` will then fail, because it expects Rs 10500. That is normal: change the price in the test too.

## Three things to say in an interview

1. **Talk about dates early.** "A room is not free or booked. It is free or booked **for certain dates**." Then explain the overlap check. This is the heart of the design.
2. **Explain your arrows.** "The hotel owns its rooms, so this is composition."
3. **Mention two guests booking the same room at the same moment.** Both could see it as free. A real app uses a **lock**, so that only one of them gets it. We skipped it here to keep the code simple.

## Practice time

1. Add a `CashPayment` class in `payment.py`. Did you have to change `Booking`? You should not.
2. Add a `LongStayPricing` class in `pricing.py` that takes 10% off for 7 nights or more.
3. A guest wants to stay one more night. What must you check before changing the dates?
4. Which arrow fits: a hotel and the travel websites that list it?

**Answer for 3:** check that no **other** booking blocks the same room for the extra night. Skip the guest's own booking in this check. Then add the price of the extra night. The nights already booked keep their old price (rule 3).

**Answer for 4:** aggregation, from the website to the hotel. The website has a list of hotels but does not own them, just like `BookingApp`.

Now close this page and try to draw the full picture from memory. The arrows you miss are the ones to revise.
