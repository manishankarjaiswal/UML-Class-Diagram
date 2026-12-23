# Rate Limiter: Low-Level Design Made Simple

*A guard that stops one user from sending too many requests, built in four easy steps, with pictures and Python code.*

The [UML guide](../README.md) taught you the six arrows. This design is small, so it needs **four** of them. That is normal: a good design uses only the arrows it needs. For every arrow, we ask the same question: **why this one?**

**In this folder:** read this page first. Then open the code files in this order:

| File | What is inside |
|---|---|
| [`limit.py`](limit.py) | `Limit`, the parent of all three ways to count |
| [`fixed_window.py`](fixed_window.py) | `FixedWindow`, the simplest way |
| [`sliding_window.py`](sliding_window.py) | `SlidingWindow`, the most exact way |
| [`token_bucket.py`](token_bucket.py) | `TokenBucket`, a popular way |
| [`request.py`](request.py) | `Request` |
| [`rate_limiter.py`](rate_limiter.py) | `RateLimiter`, which keeps one limit for each user |
| [`api_server.py`](api_server.py) | `ApiServer`, which asks the limiter before working |
| [`main.py`](main.py) | A small example you can run |
| [`test_rate_limiter.py`](test_rate_limiter.py) | Small tests |

A line like `from request import Request` means "bring `Request` from the file `request.py`".

To run the example, open a terminal in this folder (Python 3.10 or newer):

```bash
python3 main.py
```

To run the tests:

```bash
python3 -m unittest
```

## What are we building?

Think of an ATM that lets you take out money only 3 times a day. The fourth time, it says no. Tomorrow you can use it again.

Websites do the same with requests. Without a limit, one user (or one broken program) can send so many requests that the site becomes slow for everybody.

> A user sends a request. The rate limiter checks how many requests this user has sent recently. If there are too many, the server answers "429". If not, it does the work and answers "200".

`200` and `429` are the real web codes for "OK" and "Too Many Requests".

![A request goes to the rate limiter, which lets it through or answers 429](images/01-idea.png)

Four simple rules:

1. Every user has their own limit. Asha's requests never use up Ravi's.
2. The limit looks like this: at most **3 requests in 60 seconds**.
3. A rejected request does not count against you.
4. We can change **how we count** without changing the server.

We are skipping login, waiting queues, and many servers sharing one count.

## Step 1: The parent of all limits

There is more than one good way to count. All of them need the same two numbers, and all of them must answer one question: **may this request pass?**

![FixedWindow, SlidingWindow and TokenBucket inherit from Limit](images/05-limits.png)

**File: [`limit.py`](limit.py)**

```python
from abc import ABC, abstractmethod


class Limit(ABC):
    def __init__(self, max_requests: int, seconds: float) -> None:
        self.max_requests = max_requests
        self.seconds = seconds

    @abstractmethod
    def allow(self, time: float) -> bool:
        """Every way of counting must provide this."""
```

`Limit` is **abstract**. You cannot create a plain `Limit`, because it does not say how to count. Only its children do.

The time comes in as a plain number of seconds. This makes the code easy to test: we can jump to second 110 without really waiting.

**Why this arrow?**

- **FixedWindow to Limit is inheritance.** "A fixed window is a limit" sounds right, and it reuses the working `__init__()` of its parent.
- **Why not realization?** Realization is for a parent with **only** promises and no working code. `Limit` has a promise, `allow()`, but it also has working code that its children share. So we use the solid line.

## Step 2: Three ways to count

We will send the **same seven requests** to all three, with a limit of 3 requests in 60 seconds. Watch how the answers change.

### Way 1: Fixed window

Cut time into blocks of 60 seconds. Count the requests in each block. A new block starts from zero.

![Fixed window: the count goes back to zero at second 60](images/02-fixed-window.png)

**File: [`fixed_window.py`](fixed_window.py)**

```python
from limit import Limit


class FixedWindow(Limit):  # Inheritance: FixedWindow is a Limit
    def __init__(self, max_requests: int, seconds: float) -> None:
        super().__init__(max_requests, seconds)
        self.window = 0
        self.count = 0

    def allow(self, time: float) -> bool:
        window = int(time // self.seconds)
        if window != self.window:  # A new window starts, so count from zero
            self.window = window
            self.count = 0
        if self.count >= self.max_requests:
            return False
        self.count += 1
        return True
```

`time // self.seconds` gives the number of the block. Second 59 is in block 0, and second 61 is in block 1.

**Good:** very simple, and it saves only two numbers.

**Problem:** look at the edge between two blocks. A user can send 3 requests at second 59 and 3 more at second 60. That is **6 requests in about 1 second**, and all of them pass.

### Way 2: Sliding window

Do not cut time into blocks. For every request, look back at the **last 60 seconds** from right now.

![Sliding window: each request looks back at the last 60 seconds](images/03-sliding-window.png)

**File: [`sliding_window.py`](sliding_window.py)**

```python
from collections import deque

from limit import Limit


class SlidingWindow(Limit):  # Inheritance: SlidingWindow is a Limit
    def __init__(self, max_requests: int, seconds: float) -> None:
        super().__init__(max_requests, seconds)
        self.times: deque[float] = deque()

    def allow(self, time: float) -> bool:
        while self.times and self.times[0] <= time - self.seconds:
            self.times.popleft()  # Too old, so forget it
        if len(self.times) >= self.max_requests:
            return False
        self.times.append(time)
        return True
```

A `deque` is a list that can quickly remove items from its front. We remove the old times first, then count what is left.

**Good:** exact. There is no edge problem.

**Problem:** it saves the time of every allowed request. With a limit of 10,000, that is up to 10,000 numbers for each user.

### Way 3: Token bucket

Give every user a bucket with 3 tokens. Each request takes one token. New tokens drop in slowly, one every 20 seconds, until the bucket is full again. No token, no entry.

![Token bucket: tokens before and after each request](images/04-token-bucket.png)

**File: [`token_bucket.py`](token_bucket.py)**

```python
from limit import Limit

TINY = 1e-9  # Computers round decimals, so 0.9999999999 counts as 1


class TokenBucket(Limit):  # Inheritance: TokenBucket is a Limit
    def __init__(self, max_requests: int, seconds: float) -> None:
        super().__init__(max_requests, seconds)
        self.tokens = float(max_requests)  # The bucket starts full
        self.last_time = 0.0

    def allow(self, time: float) -> bool:
        new_tokens = (time - self.last_time) * self.max_requests / self.seconds
        tokens = min(self.max_requests, self.tokens + new_tokens)
        if tokens < 1 - TINY:
            return False
        self.tokens = tokens - 1
        self.last_time = time
        return True
```

There is no timer that adds tokens. When a request comes, we work out how many tokens **would have** arrived since the last allowed request. `min()` makes sure the bucket never holds more than it can.

**Good:** it saves only two numbers, and users come back slowly instead of all at once.

**Problem:** it is a little harder to explain. Also, a user can spend a full bucket and then the new tokens too. For example, 3 requests at second 0, one at 20 and one at 40 all pass. That is 5 requests in less than 60 seconds.

### Which one should you choose?

| | Fixed window | Sliding window | Token bucket |
|---|---|---|---|
| Easy to write | **Yes** | Yes | A little harder |
| Memory for each user | **Very small** | Grows with the limit | **Very small** |
| Exact | No, there is the edge problem | **Yes** | No, a full bucket allows some extra |
| Choose it when | A rough limit is enough | The limit must never be broken | You want a good balance |

## Step 3: The rate limiter

![ApiServer is associated with RateLimiter, which is composed of Limits, and both depend on Request](images/06-rate-limiter.png)

**File: [`request.py`](request.py)**

```python
class Request:
    def __init__(self, user: str, time: float) -> None:
        self.user = user
        self.time = time  # In seconds
```

**File: [`rate_limiter.py`](rate_limiter.py)**

```python
from limit import Limit
from request import Request


class RateLimiter:
    def __init__(
        self, limit_type: type[Limit], max_requests: int, seconds: float
    ) -> None:
        if max_requests < 1 or seconds <= 0:
            raise ValueError("The limit and the seconds must be more than zero")
        self.limit_type = limit_type
        self.max_requests = max_requests
        self.seconds = seconds
        self.limits: dict[str, Limit] = {}

    def allow(self, request: Request) -> bool:  # Dependency: used, not saved
        if request.user not in self.limits:
            limit = self.limit_type(self.max_requests, self.seconds)  # Composition
            self.limits[request.user] = limit
        return self.limits[request.user].allow(request.time)
```

You write `RateLimiter(FixedWindow, 3, 60)`. Notice that there are no brackets after `FixedWindow`. You only say **which kind** of limit you want. The limiter creates a new one when it sees a user for the first time.

This is the **Strategy pattern**: each way to count is its own class, and you can swap one for another. A new way to count is just a new class, and `RateLimiter` does not change.

**Why these arrows?**

- **RateLimiter to Limit is composition.** The limiter creates one limit for each user, and nobody else uses them. Without the limiter, they mean nothing.
- **RateLimiter to Request is dependency.** It reads the user and the time, and does not save the request.

## Step 4: The server

**File: [`api_server.py`](api_server.py)**

```python
from rate_limiter import RateLimiter
from request import Request

OK = 200
TOO_MANY_REQUESTS = 429


class ApiServer:
    def __init__(self, limiter: RateLimiter) -> None:
        self.limiter = limiter  # Association: saved, not owned

    def handle(self, request: Request) -> int:  # Dependency: used, not saved
        if not self.limiter.allow(request):
            return TOO_MANY_REQUESTS
        return OK  # A real server would do the work here
```

The server asks **before** it does any work. That is the whole point: a rejected request should cost almost nothing.

**Why these arrows?**

- **ApiServer to RateLimiter is association.** The server saves the limiter in `self.limiter`, but it was created outside. The limiter is a helper, not a part of the server.
- **ApiServer to Request is dependency.** The request is used once and not saved.

## The full picture

![Full class diagram of the rate limiter using inheritance, composition, association and dependency](images/07-full-diagram.png)

Start from `ApiServer` and read one line at a time:

- ApiServer **knows about** its RateLimiter. *(association)*
- RateLimiter **owns** its Limits, one for each user. *(composition)*
- FixedWindow, SlidingWindow and TokenBucket **are** Limits. *(inheritance)*
- ApiServer and RateLimiter **use** a Request for a moment. *(dependency)*

**Why not the other two arrows?**

- **Realization:** the only parent here, `Limit`, has some working code.
- **Aggregation:** nothing is created outside and then added as a part.

## Let's run it

**File: [`main.py`](main.py)**

```python
from api_server import ApiServer
from fixed_window import FixedWindow
from rate_limiter import RateLimiter
from request import Request
from sliding_window import SlidingWindow
from token_bucket import TokenBucket

TIMES = (50, 55, 58, 59, 61, 75, 110)


def show_row(name: str, cells: list[int]) -> None:
    print(f"{name:13}" + "".join(f"{cell:5}" for cell in cells))


def main() -> None:
    show_row("Second", list(TIMES))
    for limit_type in (FixedWindow, SlidingWindow, TokenBucket):
        server = ApiServer(RateLimiter(limit_type, 3, 60))
        answers = [server.handle(Request("Asha", time)) for time in TIMES]
        show_row(limit_type.__name__, answers)

    server = ApiServer(RateLimiter(TokenBucket, 1, 60))
    print(f"Asha: {server.handle(Request('Asha', 0))}")
    print(f"Asha again: {server.handle(Request('Asha', 1))}")
    print(f"Ravi: {server.handle(Request('Ravi', 1))}")


if __name__ == "__main__":
    main()
```

Output:

```text
Second          50   55   58   59   61   75  110
FixedWindow    200  200  200  429  200  200  200
SlidingWindow  200  200  200  429  429  429  200
TokenBucket    200  200  200  429  429  200  200
Asha: 200
Asha again: 429
Ravi: 200
```

The top part shows the same seven requests for each way to count. Look at seconds 61 and 75:

- **Fixed window** says yes to both, because a new block has started.
- **Sliding window** says no to both, because 3 requests are still inside the last 60 seconds.
- **Token bucket** says no at 61, but yes at 75, because one full token is ready by then.

The bottom part uses a limit of 1 request. Asha is stopped the second time, but Ravi can still enter. Ravi has a separate bucket.

## Three things to say in an interview

1. **Compare the ways to count.** Say what is good and bad about each one, then choose one and give your reason.
2. **Mention many requests at the same moment.** Two requests could both see "2 used" and both pass. A real limiter uses a **lock**, so that only one is checked at a time.
3. **Mention many servers.** If each server counts alone, a user can get 3 requests from **each** of them. Real systems keep the counts in one shared place, often Redis.

## Practice time

1. Each user type gets a different limit: free users 3 requests, paid users 100. What would you change?
2. The `limits` dictionary keeps every user forever. How would you clean it?
3. Tell a rejected user how many seconds to wait. How would you work it out for the fixed window?
4. Which arrow fits: a `Logger` is given to `RateLimiter` from outside, saved in `self.logger`, and used for every rejected request?

**Answer for 1:** the numbers must depend on the user. For example, keep two `RateLimiter` objects, one for each user type, and let the server choose the right one.

**Answer for 2:** remove users who have not sent a request for longer than `seconds`. After that long, every way to count would start fresh for them anyway.

**Answer for 3:** the next block starts at `(self.window + 1) * self.seconds`. Subtract the current time from it.

**Answer for 4:** association, because the limiter saves the logger, did not create it, and only uses it as a helper.

Now close this page and try to draw the full picture from memory. The arrows you miss are the ones to revise.
