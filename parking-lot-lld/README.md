# Parking Lot: Low-Level Design Made Simple

*A parking lot with floors, tickets and fees, built in five easy steps, with pictures and Python code for each step.*

The [UML guide](../README.md) taught you the six arrows. Here we use **all six** in one small design. For every arrow, we ask the same question: **why this one?**

**In this folder:** read this page first. Then open the code files in this order:

| File | What is inside |
|---|---|
| [`vehicles.py`](vehicles.py) | `Size`, `Vehicle`, `Bike`, `Car`, `Truck` |
| [`spots.py`](spots.py) | `ParkingSpot`, `ParkingFloor` |
| [`ticket.py`](ticket.py) | `Receipt`, `Ticket` |
| [`pricing.py`](pricing.py) | `PricingStrategy`, `HourlyPricing`, `FlatPricing` |
| [`payment.py`](payment.py) | `PaymentMethod`, `UpiPayment`, `CashPayment` |
| [`attendant.py`](attendant.py) | `Attendant` |
| [`parking_lot.py`](parking_lot.py) | `ParkingLot`, the manager that connects everything |
| [`main.py`](main.py) | A small example you can run |
| [`test_parking_lot.py`](test_parking_lot.py) | Small tests |

A line like `from vehicles import Car` means "bring `Car` from the file `vehicles.py`".

To run the example, open a terminal in this folder (Python 3.10 or newer):

```bash
python3 main.py
```

To run the tests:

```bash
python3 -m unittest
```

## What are we building?

> A vehicle enters the parking lot. The lot finds a free spot that fits and gives a ticket. When leaving, the driver pays by UPI or cash, gets a receipt, and the spot becomes free again.

Four simple rules:

1. A spot holds only one vehicle at a time.
2. A vehicle needs a spot of its own size or bigger.
3. Part of an hour counts as a full hour.
4. The spot becomes free only after payment.

We are skipping gates, online booking, lost tickets and the database.

## Find the classes

Look for the **nouns** in the story. They usually become classes.

| In the story | Class |
|---|---|
| vehicle | `Vehicle`, with `Bike`, `Car` and `Truck` |
| a place to park | `ParkingSpot` |
| a floor full of spots | `ParkingFloor` |
| ticket | `Ticket` |
| receipt | `Receipt` |
| how the fee is decided | `PricingStrategy` |
| UPI or cash | `PaymentMethod` |
| the person who helps drivers | `Attendant` |
| the whole place | `ParkingLot` |

Each step below uses the classes from the steps before it. Each step also has its own file, so you can read one small file at a time.

## Step 1: The vehicles

![Bike, Car and Truck inherit from Vehicle](images/01-vehicles.png)

**File: [`vehicles.py`](vehicles.py)**

```python
from enum import Enum


class Size(Enum):
    SMALL = 1
    MEDIUM = 2
    LARGE = 3


class Vehicle:
    def __init__(self, number: str, size: Size) -> None:
        self.number = number
        self.size = size

    def label(self) -> str:
        return f"{type(self).__name__} {self.number}"


class Bike(Vehicle):  # Inheritance: Bike is a Vehicle
    def __init__(self, number: str) -> None:
        super().__init__(number, Size.SMALL)


class Car(Vehicle):  # Inheritance: Car is a Vehicle
    def __init__(self, number: str) -> None:
        super().__init__(number, Size.MEDIUM)


class Truck(Vehicle):  # Inheritance: Truck is a Vehicle
    def __init__(self, number: str) -> None:
        super().__init__(number, Size.LARGE)
```

`Size` is a small list of allowed values. The numbers 1, 2 and 3 let us compare sizes later.

**Why this arrow?**

- **Car to Vehicle is inheritance.** "A car is a vehicle" sounds right, and the car reuses the working code in `label()`.

## Step 2: Floors and spots

![ParkingFloor is composed of ParkingSpots, and ParkingSpot is associated with Vehicle](images/02-spots.png)

**File: [`spots.py`](spots.py)**

```python
from vehicles import Size, Vehicle


class ParkingSpot:
    def __init__(self, name: str, size: Size) -> None:
        self.name = name
        self.size = size
        self.vehicle: Vehicle | None = None  # Association: saved, not owned

    def can_fit(self, vehicle: Vehicle) -> bool:
        return self.vehicle is None and self.size.value >= vehicle.size.value

    def park(self, vehicle: Vehicle) -> None:
        if not self.can_fit(vehicle):
            raise ValueError("This vehicle cannot park here")
        self.vehicle = vehicle

    def leave(self) -> None:
        self.vehicle = None


class ParkingFloor:
    def __init__(self, number: int, sizes: list[Size]) -> None:
        self.number = number
        self.spots = [  # Composition: the floor creates its spots
            ParkingSpot(f"F{number}-S{position}", size)
            for position, size in enumerate(sizes, start=1)
        ]

    def spots_for(self, vehicle: Vehicle) -> list[ParkingSpot]:
        return [spot for spot in self.spots if spot.can_fit(vehicle)]
```

The spot itself knows whether a vehicle fits. A bike can use a car spot, but a truck cannot.

A spot has only two states:

![Spot states: free and occupied](images/08-spot-states.png)

*These arrows mean "can move to". They are not class diagram arrows.*

**Why these arrows?**

- **ParkingFloor to ParkingSpot is composition.** The floor creates its own spots. Break down the floor, and its spots are gone too.
- **ParkingSpot to Vehicle is association.** The spot saves the vehicle, but does not own it. The car drives away and still exists.
- **Why `0..1`?** A free spot has no vehicle. An occupied spot has one.

## Step 3: The ticket

![Ticket is associated with Vehicle and ParkingSpot, and is composed of a Receipt](images/03-ticket.png)

**File: [`ticket.py`](ticket.py)**

```python
import math
from datetime import datetime

from spots import ParkingSpot
from vehicles import Vehicle


class Receipt:
    def __init__(self, ticket_id: int, amount: int) -> None:
        self.ticket_id = ticket_id
        self.amount = amount


class Ticket:
    def __init__(
        self, ticket_id: int, vehicle: Vehicle, spot: ParkingSpot, entry_time: datetime
    ) -> None:
        self.ticket_id = ticket_id
        self.vehicle = vehicle  # Association: saved, not owned
        self.spot = spot  # Association: saved, not owned
        self.entry_time = entry_time
        self.receipt: Receipt | None = None

    def hours(self, exit_time: datetime) -> int:
        if exit_time < self.entry_time:
            raise ValueError("Exit time cannot be before entry time")
        seconds = (exit_time - self.entry_time).total_seconds()
        return max(1, math.ceil(seconds / 3600))

    def close(self, amount: int) -> Receipt:
        self.receipt = Receipt(self.ticket_id, amount)  # Composition
        self.spot.leave()
        return self.receipt
```

`math.ceil` rounds up, so 2 hours 30 minutes becomes 3 hours. `max(1, ...)` means you always pay for at least one hour.

**Why these arrows?**

- **Ticket to Vehicle and ParkingSpot is association.** The ticket saves both, but they still exist after the ticket is closed.
- **Ticket to Receipt is composition.** The ticket creates its own receipt, and a receipt without a ticket means nothing.

## Step 4: The fee and the payment

First, the fee:

![ParkingLot is associated with PricingStrategy, which is realized by HourlyPricing and FlatPricing](images/04-pricing.png)

**File: [`pricing.py`](pricing.py)**

```python
from abc import ABC, abstractmethod

from vehicles import Size


class PricingStrategy(ABC):
    @abstractmethod
    def fee(self, size: Size, hours: int) -> int:
        """Every pricing rule must provide this."""


class HourlyPricing(PricingStrategy):  # Realization
    def fee(self, size: Size, hours: int) -> int:
        rates = {Size.SMALL: 20, Size.MEDIUM: 40, Size.LARGE: 60}
        return rates[size] * hours


class FlatPricing(PricingStrategy):  # Realization
    def fee(self, size: Size, hours: int) -> int:
        return 100
```

| Vehicle | Hourly rate | 2 hours 30 minutes | With flat pricing |
|---|---|---|---|
| Bike | Rs 20 | 20 x 3 = Rs 60 | Rs 100 |
| Car | Rs 40 | 40 x 3 = Rs 120 | Rs 100 |
| Truck | Rs 60 | 60 x 3 = Rs 180 | Rs 100 |

**Why not just use `if flat:` inside the parking lot?** Because every new rule would mean editing the main class again. Now a new rule is just a new class. This is called the **Strategy pattern**.

Next, the payment:

![ParkingLot depends on PaymentMethod, which is realized by UpiPayment and CashPayment](images/05-payment.png)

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


class CashPayment(PaymentMethod):  # Realization
    def pay(self, amount: int) -> None:
        print(f"Paid Rs {amount} in cash")
```

**Why these arrows?**

- **HourlyPricing to PricingStrategy is realization.** The parent has no working code, only a promise: "I will have `fee()`." UpiPayment to PaymentMethod is the same idea.
- **ParkingLot to PricingStrategy is association**, because the lot **saves** it in `self.pricing`.
- **ParkingLot to PaymentMethod is dependency**, because the lot **uses it once** and does not save it. You will see both in the next step.

## Step 5: The parking lot

Think of `ParkingLot` as the manager. It asks the right classes to do the work.

![ParkingLot aggregates Attendants and is composed of ParkingFloors and Tickets](images/06-parking-lot.png)

**File: [`attendant.py`](attendant.py)**

```python
class Attendant:
    def __init__(self, name: str) -> None:
        self.name = name
```

**File: [`parking_lot.py`](parking_lot.py)**

```python
from datetime import datetime

from attendant import Attendant
from payment import PaymentMethod
from pricing import PricingStrategy
from spots import ParkingFloor, ParkingSpot
from ticket import Receipt, Ticket
from vehicles import Size, Vehicle


class ParkingLot:
    def __init__(self, pricing: PricingStrategy) -> None:
        self.pricing = pricing  # Association: saved, not owned
        self.attendants: list[Attendant] = []
        self.floors: list[ParkingFloor] = []
        self.tickets: list[Ticket] = []

    def add_attendant(self, attendant: Attendant) -> None:
        self.attendants.append(attendant)  # Aggregation: created outside

    def add_floor(self, sizes: list[Size]) -> None:
        self.floors.append(ParkingFloor(len(self.floors) + 1, sizes))  # Composition

    def find_spot(self, vehicle: Vehicle) -> ParkingSpot:
        spots = [spot for floor in self.floors for spot in floor.spots_for(vehicle)]
        if not spots:
            raise ValueError("No spot is available")
        return min(spots, key=lambda spot: spot.size.value)

    def enter(self, vehicle: Vehicle, entry_time: datetime) -> Ticket:
        spot = self.find_spot(vehicle)
        ticket = Ticket(len(self.tickets) + 1, vehicle, spot, entry_time)  # Composition
        spot.park(vehicle)
        self.tickets.append(ticket)
        return ticket

    def exit(
        self, ticket: Ticket, method: PaymentMethod, exit_time: datetime
    ) -> Receipt:
        if ticket.receipt is not None:
            raise ValueError("This ticket is already closed")
        fee = self.pricing.fee(ticket.vehicle.size, ticket.hours(exit_time))
        method.pay(fee)  # Dependency: used, not saved
        return ticket.close(fee)
```

Read the two main methods like a story:

- **`enter()`**: find a spot, make a ticket, park the vehicle.
- **`exit()`**: check the ticket, get the fee, take the payment, close the ticket. Closing it creates the receipt and frees the spot.

`find_spot()` picks the **smallest** spot that fits. This way, a bike does not take a truck spot while a bike spot is free.

**Why these arrows?**

- **ParkingLot to Attendant is aggregation.** Attendants are created outside and added. If the lot closes, they can work somewhere else.
- **ParkingLot to ParkingFloor is composition.** The lot creates its floors, and a floor cannot exist without its building.
- **ParkingLot to Ticket is composition.** The lot creates the tickets, and they are its own records.

Compare these two lines, because this is the whole difference:

```text
Aggregation:  self.attendants.append(attendant)         # received from outside
Composition:  self.floors.append(ParkingFloor(...))     # created inside
```

## The full picture

![Full class diagram of the parking lot using all six relationships](images/07-full-diagram.png)

*Size is left out, and so are the places where a class uses a Vehicle only for a moment.*

Start from `ParkingLot` at the top and read one line at a time:

- Bike, Car and Truck **are** Vehicles. *(inheritance)*
- HourlyPricing and UpiPayment **promise to do** what their interface says. *(realization)*
- Ticket **knows about** its Vehicle and ParkingSpot. *(association)*
- ParkingLot **has** Attendants, but does not own them. *(aggregation)*
- ParkingLot **owns** Floors, and each Floor **owns** its Spots. *(composition)*
- ParkingLot **uses** a PaymentMethod for a moment. *(dependency)*

## Let's run it

A car enters at 10:00 and leaves at 12:30.

**File: [`main.py`](main.py)**

```python
from datetime import datetime

from attendant import Attendant
from parking_lot import ParkingLot
from payment import UpiPayment
from pricing import HourlyPricing
from vehicles import Car, Size


def main() -> None:
    lot = ParkingLot(HourlyPricing())
    lot.add_attendant(Attendant("Ravi"))
    lot.add_floor([Size.SMALL, Size.MEDIUM])
    lot.add_floor([Size.MEDIUM, Size.LARGE])

    car = Car("MH12 AB 1234")
    ticket = lot.enter(car, datetime(2026, 1, 1, 10, 0))
    print(f"{car.label()} is parked at {ticket.spot.name}")
    print(f"Need help? Ask {lot.attendants[0].name}")

    receipt = lot.exit(ticket, UpiPayment(), datetime(2026, 1, 1, 12, 30))
    print(f"Receipt for ticket {receipt.ticket_id}: Rs {receipt.amount}")
    print(f"Is the spot free again? {ticket.spot.vehicle is None}")


if __name__ == "__main__":
    main()
```

Output:

```text
Car MH12 AB 1234 is parked at F1-S2
Need help? Ask Ravi
Paid Rs 120 using UPI
Receipt for ticket 1: Rs 120
Is the spot free again? True
```

The car skips `F1-S1` because that spot is small. `F1-S2` means floor 1, spot 2. To charge a flat fee, you change two lines in `main.py`: import `FlatPricing` instead of `HourlyPricing`, and write `ParkingLot(FlatPricing())`.

## Three things to say in an interview

1. **Start small.** Say what you will build and what you will skip.
2. **Explain your arrows.** "The floor owns its spots, so this is composition."
3. **Mention two cars entering at the same moment.** Both could get the same spot. A real system uses a **lock**, so that only one car is given a spot at a time. We skipped it here to keep the code simple.

## Practice time

1. Add a `CardPayment` class in `payment.py`. Did you have to change `ParkingLot`? You should not.
2. Add a `WeekendPricing` class in `pricing.py` that charges double the hourly fee.
3. Right now, the same car can enter twice without leaving. Where would you stop it?
4. Which arrow fits: a spot has an electric charger that is built into it and removed along with it?

**Answer for 3:** in `enter()`, before finding a spot. Check whether any open ticket (one with no receipt) has the same vehicle number.

**Answer for 4:** composition, because the charger belongs to one spot and goes away with it.

Now close this page and try to draw the full picture from memory. The arrows you miss are the ones to revise.
