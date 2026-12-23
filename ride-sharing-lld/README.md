# Ride Sharing App: Low-Level Design Made Simple

*A small app like Uber or Ola, built in five easy steps, with a picture and Python code for each step.*

The [UML guide](../README.md) taught you the six arrows. Here we use **all six** in one small design. For every arrow, we ask the same question: **why this one?**

**In this folder:** read this page first. Then open the code files in this order:

| File | What is inside |
|---|---|
| [`location.py`](location.py) | `Location` |
| [`vehicle.py`](vehicle.py) | `Vehicle` |
| [`people.py`](people.py) | `User`, `Rider`, `Driver` |
| [`payment.py`](payment.py) | `PaymentMethod`, `UpiPayment`, `CashPayment` |
| [`trip.py`](trip.py) | `TripStatus`, `Receipt`, `Trip` |
| [`pricing.py`](pricing.py) | `PricingStrategy`, `NormalPricing`, `SurgePricing` |
| [`ride_service.py`](ride_service.py) | `RideService`, the front desk that connects everything |
| [`main.py`](main.py) | A small example you can run |
| [`test_ride_sharing.py`](test_ride_sharing.py) | Small tests |

A line like `from vehicle import Vehicle` means "bring `Vehicle` from the file `vehicle.py`".

To run the example, open a terminal in this folder (Python 3.10 or newer):

```bash
python3 main.py
```

To run the tests:

```bash
python3 -m unittest
```

## What are we building?

> A rider books a ride. The app finds the nearest free driver and tells the fare. After the trip, the rider pays by UPI or cash and gets a receipt.

Four simple rules:

1. A driver can do only one trip at a time.
2. A trip can be cancelled only before it starts.
3. The fare is fixed when the ride is booked.
4. The fare can be normal or surge.

We are skipping maps, login, ratings and the database.

## Find the classes

Look for the **nouns** in the story. They usually become classes.

| In the story | Class |
|---|---|
| rider, driver | `Rider`, `Driver` |
| what both have: name, phone | `User` |
| the car | `Vehicle` |
| a place | `Location` |
| the ride | `Trip` |
| UPI or cash | `PaymentMethod` |
| receipt | `Receipt` |
| normal or surge fare | `PricingStrategy` |
| the app | `RideService` |

In the UML guide, a `Rider` was a delivery person. Here, a `Rider` is the **passenger**.

Each step below uses the classes from the steps before it. The code for each step is in its own small files, so you can read a little at a time.

## Step 1: The people

![Rider and Driver inherit from User, and Driver is associated with Vehicle](images/01-people.png)

**File: [`location.py`](location.py)**

```python
import math


class Location:
    def __init__(self, x: float, y: float) -> None:
        self.x = x
        self.y = y

    def distance_to(self, other: "Location") -> float:
        return math.hypot(self.x - other.x, self.y - other.y)
```

**File: [`vehicle.py`](vehicle.py)**

```python
class Vehicle:
    def __init__(self, number: str, model: str) -> None:
        self.number = number
        self.model = model
```

**File: [`people.py`](people.py)**

```python
from location import Location
from vehicle import Vehicle


class User:
    def __init__(self, name: str, phone: str) -> None:
        self.name = name
        self.phone = phone

    def contact(self) -> str:
        return f"{self.name} ({self.phone})"


class Rider(User):  # Inheritance: Rider is a User
    pass


class Driver(User):  # Inheritance: Driver is a User
    def __init__(
        self, name: str, phone: str, vehicle: Vehicle, location: Location
    ) -> None:
        super().__init__(name, phone)
        self.vehicle = vehicle  # Association: saved, not owned
        self.location = location
        self.is_available = True
```

`Location` is a point on a simple grid, and `distance_to()` gives the straight-line distance in km.

**Why these arrows?**

- **Driver to User is inheritance.** "A driver is a user" sounds right, and both reuse `contact()`.
- **Driver to Vehicle is association.** The driver saves the car, but the car was created outside. If the driver leaves, the car still exists.

## Step 2: Payment

![Trip depends on PaymentMethod, which is realized by UpiPayment and CashPayment](images/03-payment.png)

**File: [`payment.py`](payment.py)**

```python
from abc import ABC, abstractmethod


class PaymentMethod(ABC):
    @abstractmethod
    def pay(self, amount: float) -> None:
        """Every payment method must provide this."""


class UpiPayment(PaymentMethod):  # Realization
    def pay(self, amount: float) -> None:
        print(f"Paid Rs {amount} using UPI")


class CashPayment(PaymentMethod):  # Realization
    def pay(self, amount: float) -> None:
        print(f"Paid Rs {amount} in cash")
```

**Why these arrows?**

- **UpiPayment to PaymentMethod is realization.** The parent has no working code, only a promise: "I will have `pay()`."
- **Trip to PaymentMethod is dependency.** The trip uses it once and does not save it. You will see this in the next step.

## Step 3: The trip

A trip moves through a few stages:

![Trip states: booked, started, completed and cancelled](images/07-trip-states.png)

*These arrows mean "can move to". They are not class diagram arrows.*

And here is how it connects to other classes:

![Trip is associated with Rider and Driver, and is composed of a Receipt](images/02-trip.png)

**File: [`trip.py`](trip.py)**

```python
from enum import Enum

from location import Location
from payment import PaymentMethod
from people import Driver, Rider


class TripStatus(Enum):
    BOOKED = "booked"
    STARTED = "started"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class Receipt:
    def __init__(self, trip_id: int, amount: float) -> None:
        self.trip_id = trip_id
        self.amount = amount


class Trip:
    def __init__(
        self, trip_id: int, rider: Rider, driver: Driver, drop: Location, fare: float
    ) -> None:
        self.trip_id = trip_id
        self.rider = rider  # Association: saved, not owned
        self.driver = driver  # Association: saved, not owned
        self.drop = drop
        self.fare = fare
        self.status = TripStatus.BOOKED
        self.receipt: Receipt | None = None

    def start(self) -> None:
        if self.status != TripStatus.BOOKED:
            raise ValueError("Only a booked trip can start")
        self.status = TripStatus.STARTED

    def cancel(self) -> None:
        if self.status != TripStatus.BOOKED:
            raise ValueError("Only a booked trip can be cancelled")
        self.status = TripStatus.CANCELLED
        self.driver.is_available = True

    def complete(self) -> None:
        if self.status != TripStatus.STARTED:
            raise ValueError("Only a started trip can be completed")
        self.status = TripStatus.COMPLETED
        self.driver.location = self.drop
        self.driver.is_available = True

    def pay(self, method: PaymentMethod) -> None:
        if self.status != TripStatus.COMPLETED:
            raise ValueError("Only a completed trip can be paid")
        if self.receipt is not None:
            raise ValueError("This trip is already paid")
        method.pay(self.fare)  # Dependency: used, not saved
        self.receipt = Receipt(self.trip_id, self.fare)  # Composition
```

It looks long, but every method does the same two things: **check** if the move is allowed, then **do** it. When a trip is completed or cancelled, the driver becomes free again.

**Why these arrows?**

- **Trip to Rider and Driver is association.** They are saved in the trip, but they still exist after it ends.
- **Trip to Receipt is composition.** The trip creates its own receipt, and a receipt without a trip means nothing.
- **Why `0..1`?** Before payment there is no receipt. After payment there is one.

## Step 4: The fare

![RideService is associated with PricingStrategy, which is realized by NormalPricing and SurgePricing](images/04-pricing.png)

**File: [`pricing.py`](pricing.py)**

```python
from abc import ABC, abstractmethod


class PricingStrategy(ABC):
    @abstractmethod
    def fare(self, distance: float) -> float:
        """Every pricing rule must provide this."""


class NormalPricing(PricingStrategy):  # Realization
    def fare(self, distance: float) -> float:
        return 40 + 12 * distance


class SurgePricing(PricingStrategy):  # Realization
    def fare(self, distance: float) -> float:
        return 60 + 18 * distance
```

For 5 km, the normal fare is `40 + 12 x 5 = Rs 100`. The surge fare is `60 + 18 x 5 = Rs 150`.

**Why not just use `if surge:` inside the service?** Because every new rule would mean editing the main class again. Now a new rule is just a new class. This is called the **Strategy pattern**.

**Why these arrows?**

- **NormalPricing to PricingStrategy is realization**, for the same reason as payment.
- **RideService to PricingStrategy is association**, because the service saves it in `self.pricing`.

## Step 5: The ride service

Think of `RideService` as the front desk. It takes the booking and asks the right classes to do the work.

![RideService aggregates Drivers and is composed of Trips](images/05-service.png)

**File: [`ride_service.py`](ride_service.py)**

```python
from location import Location
from people import Driver, Rider
from pricing import PricingStrategy
from trip import Trip


class RideService:
    def __init__(self, pricing: PricingStrategy) -> None:
        self.pricing = pricing  # Association: saved, not owned
        self.drivers: list[Driver] = []
        self.trips: list[Trip] = []

    def add_driver(self, driver: Driver) -> None:
        self.drivers.append(driver)  # Aggregation: created outside

    def find_driver(self, pickup: Location) -> Driver:
        free_drivers = [d for d in self.drivers if d.is_available]
        if not free_drivers:
            raise ValueError("No driver is available")
        return min(free_drivers, key=lambda d: d.location.distance_to(pickup))

    def book_ride(self, rider: Rider, pickup: Location, drop: Location) -> Trip:
        driver = self.find_driver(pickup)
        fare = self.pricing.fare(pickup.distance_to(drop))
        trip = Trip(len(self.trips) + 1, rider, driver, drop, fare)  # Composition
        driver.is_available = False
        self.trips.append(trip)
        return trip
```

Read `book_ride()` like a story: find a driver, get the fare, create the trip, mark the driver busy.

**Why these arrows?**

- **RideService to Driver is aggregation.** Drivers are created outside and added. If the app closes, the drivers still exist.
- **RideService to Trip is composition.** The service creates the trip records, and they belong to the app.

## The full picture

![Full class diagram of the ride sharing app using all six relationships](images/06-full-diagram.png)

*Small helpers like Location and TripStatus are left out.*

Start from `Trip` in the middle and read one line at a time:

- Rider and Driver **are** Users. *(inheritance)*
- UpiPayment and NormalPricing **promise to do** what their interface says. *(realization)*
- Trip **knows about** its Rider and Driver. *(association)*
- RideService **has** Drivers, but does not own them. *(aggregation)*
- RideService **owns** Trips, and Trip **owns** its Receipt. *(composition)*
- Trip **uses** a PaymentMethod for a moment. *(dependency)*

## Let's run it

Asha books a ride. Ravi is 1 km away and Meena is 3 km away.

**File: [`main.py`](main.py)**

```python
from location import Location
from payment import UpiPayment
from people import Driver, Rider
from pricing import NormalPricing
from ride_service import RideService
from vehicle import Vehicle


def main() -> None:
    service = RideService(NormalPricing())
    ravi_car = Vehicle("MH12 AB 1234", "Swift")
    meena_car = Vehicle("MH12 CD 5678", "WagonR")
    service.add_driver(Driver("Ravi", "90000 01111", ravi_car, Location(1, 0)))
    service.add_driver(Driver("Meena", "90000 02222", meena_car, Location(3, 0)))

    asha = Rider("Asha", "90000 03333")
    trip = service.book_ride(asha, Location(0, 0), Location(3, 4))
    print(f"Driver: {trip.driver.contact()}, car: {trip.driver.vehicle.model}")
    print(f"Fare: Rs {trip.fare}")

    trip.start()
    trip.complete()
    trip.pay(UpiPayment())
    print(f"Receipt for trip {trip.receipt.trip_id}: Rs {trip.receipt.amount}")


if __name__ == "__main__":
    main()
```

Output:

```text
Driver: Ravi (90000 01111), car: Swift
Fare: Rs 100.0
Paid Rs 100.0 using UPI
Receipt for trip 1: Rs 100.0
```

Asha gets Ravi, who is the nearest free driver. To switch to surge fares, you change two lines in `main.py`: import `SurgePricing` instead of `NormalPricing`, and write `RideService(SurgePricing())`.

## Three things to say in an interview

1. **Start small.** Say what you will build and what you will skip.
2. **Explain your arrows.** "The trip owns its receipt, so this is composition."
3. **Mention two riders booking at the same moment.** Both could get the same driver. A real app uses a **lock**, so that only one booking happens at a time. We skipped it here to keep the code simple.

## Practice time

1. Add a `CardPayment` class in `payment.py`. Did you have to change `Trip`? You should not.
2. Add a `NightPricing` class in `pricing.py`.
3. Which arrow fits: a driver has a licence record, which the app deletes along with the driver?

**Answer for 3:** composition, because the record belongs to one driver and goes away with them.

Now close this page and try to draw the full picture from memory. The arrows you miss are the ones to revise.
