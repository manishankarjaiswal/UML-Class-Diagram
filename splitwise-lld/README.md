# Splitwise: Low-Level Design Made Simple

*An app that splits bills between friends, built in four easy steps, with pictures and Python code for each step.*

The [UML guide](../README.md) taught you the six arrows. This design needs **five** of them. That is normal: a good design uses only the arrows it needs. For every arrow, we ask the same question: **why this one?**

**In this folder:** read this page first. Then open the code files in this order:

| File | What is inside |
|---|---|
| [`user.py`](user.py) | `User` |
| [`split_strategy.py`](split_strategy.py) | `SplitStrategy`, `EqualSplit`, `ExactSplit`, `PercentSplit` |
| [`expense.py`](expense.py) | `Share`, `Expense` |
| [`payment.py`](payment.py) | `Payment` |
| [`group.py`](group.py) | `Group`, which connects everything |
| [`main.py`](main.py) | A small example you can run |
| [`test_splitwise.py`](test_splitwise.py) | Small tests |

A line like `from user import User` means "bring `User` from the file `user.py`".

To run the example, open a terminal in this folder (Python 3.10 or newer):

```bash
python3 main.py
```

To run the tests:

```bash
python3 -m unittest
```

## What are we building?

> Friends go on a trip. One person pays a bill, and the app splits it between the people who shared it. At any time, the app can show who owes money and who gets money back. At the end, it suggests a few payments so that everyone is settled.

Four simple rules:

1. A bill can be split equally, by exact amounts, or by percent.
2. The shares must always add up to the full bill. Not one rupee can be lost.
3. Only people in the group can pay or share a bill.
4. Balances of the whole group always add up to zero.

We are skipping login, different currencies, and changing or deleting a bill.

## The most important idea: one balance for each person

Asha, Ravi and Meena go to Goa. Asha pays the hotel, Ravi pays dinner, and Meena pays the taxi.

You could write down every debt: "Ravi owes Asha for the hotel, Asha owes Ravi for dinner..." It becomes messy very quickly.

There is an easier way. For each person, keep **one number**:

> **balance = what you paid − what you used**

![A table of what each friend paid and used, and the final balances](images/01-idea.png)

Asha paid 3000 but used only 1650, so the app shows that Asha gets back 1350.

## Find the classes

Look for the **nouns** in the story. They usually become classes.

| In the story | Class |
|---|---|
| friend | `User` |
| bill | `Expense` |
| one person's part of a bill | `Share` |
| how the bill is split | `SplitStrategy` |
| paying someone back | `Payment` |
| the friends together | `Group` |

What about **balance**? It is a noun too, but we do not save it. We work it out from the bills and payments whenever we need it. This way, it can never be wrong or out of date.

## Step 1: Three ways to split

**File: [`user.py`](user.py)**

```python
class User:
    def __init__(self, name: str) -> None:
        self.name = name
```

![EqualSplit, ExactSplit and PercentSplit realize SplitStrategy, and Group depends on it](images/03-split.png)

**File: [`split_strategy.py`](split_strategy.py)**

```python
from abc import ABC, abstractmethod


class SplitStrategy(ABC):
    @abstractmethod
    def split(self, amount: int, count: int) -> list[int]:
        """Every way to split must give one amount for each person."""


class EqualSplit(SplitStrategy):  # Realization
    def split(self, amount: int, count: int) -> list[int]:
        each, extra = divmod(amount, count)
        return [each + 1] * extra + [each] * (count - extra)


class ExactSplit(SplitStrategy):  # Realization
    def __init__(self, amounts: list[int]) -> None:
        self.amounts = amounts

    def split(self, amount: int, count: int) -> list[int]:
        if len(self.amounts) != count or min(self.amounts) < 0:
            raise ValueError("Give one amount, zero or more, for each person")
        if sum(self.amounts) != amount:
            raise ValueError("The amounts must add up to the bill")
        return list(self.amounts)


class PercentSplit(SplitStrategy):  # Realization
    def __init__(self, percents: list[int]) -> None:
        self.percents = percents

    def split(self, amount: int, count: int) -> list[int]:
        if len(self.percents) != count or min(self.percents) < 0:
            raise ValueError("Give one percent, zero or more, for each person")
        if sum(self.percents) != 100:
            raise ValueError("The percents must add up to 100")
        amounts = [amount * percent // 100 for percent in self.percents]
        biggest = self.percents.index(max(self.percents))
        amounts[biggest] += amount - sum(amounts)  # Add the rupees left over
        return amounts
```

Every way answers the same question: "Here is a bill and a number of people. How much is each person's part?"

| | Example | Result |
|---|---|---|
| Equal | Rs 3000 for 3 people | 1000, 1000, 1000 |
| Exact | Rs 900 as 400, 300, 200 | 400, 300, 200 |
| Percent | Rs 500 as 50%, 30%, 20% | 250, 150, 100 |

**What about Rs 100 for 3 people?** 100 / 3 is 33.33..., and 33 x 3 is only 99. One rupee is missing! `divmod(100, 3)` gives 33 for each person, and 1 left over. We give the extra rupee to the first person: 34, 33, 33.

**Why whole numbers and not decimals?** Computers cannot store every decimal exactly. In Python, `0.1 + 0.2` gives `0.30000000000000004`. For money, that is not good enough. We use whole rupees to keep it simple. A real app counts in whole **paise**, so Rs 99.50 is saved as 9950.

**Why these arrows?**

- **EqualSplit to SplitStrategy is realization.** The parent has no working code, only a promise: "I will have `split()`."
- **Group to SplitStrategy is dependency.** The group uses it once for each bill and does not save it. You will see this in Step 3.

A new way to split is just a new class. This is called the **Strategy pattern**.

## Step 2: The expense and the payment

![Expense is associated with User and is composed of Shares](images/04-expense.png)

**File: [`expense.py`](expense.py)**

```python
from user import User


class Share:
    def __init__(self, user: User, amount: int) -> None:
        self.user = user  # Association: saved, not owned
        self.amount = amount


class Expense:
    def __init__(
        self,
        description: str,
        amount: int,
        paid_by: User,
        users: list[User],
        amounts: list[int],
    ) -> None:
        self.description = description
        self.amount = amount
        self.paid_by = paid_by  # Association: saved, not owned
        self.shares = [Share(u, a) for u, a in zip(users, amounts)]  # Composition
```

`zip(users, amounts)` joins two lists, pair by pair: the first person with the first amount, the second with the second, and so on.

**File: [`payment.py`](payment.py)**

```python
from user import User


class Payment:
    def __init__(self, sender: User, receiver: User, amount: int) -> None:
        self.sender = sender  # Association: saved, not owned
        self.receiver = receiver  # Association: saved, not owned
        self.amount = amount
```

An **expense** is a bill that the group shares. A **payment** is one friend giving money back to another.

**Why these arrows?**

- **Expense to Share is composition.** The expense creates its own shares, and "Rs 300" means nothing without its bill.
- **Expense, Share and Payment to User is association.** They save the user but do not own them. If the bill is removed, Asha still exists.
- **Why `1..*`?** Every bill has at least one share, and it can have many.

## Step 3: The group

Think of `Group` as the friend with the notebook. It writes down every bill and payment, and does the sums.

![Group aggregates Users and is composed of Expenses and Payments](images/05-group.png)

**File: [`group.py`](group.py)**

```python
from expense import Expense
from payment import Payment
from split_strategy import SplitStrategy
from user import User


class Group:
    def __init__(self, name: str, members: list[User]) -> None:
        self.name = name
        self.members = list(members)  # Aggregation: created outside
        self.expenses: list[Expense] = []
        self.payments: list[Payment] = []

    def add_expense(
        self,
        description: str,
        amount: int,
        paid_by: User,
        users: list[User],
        strategy: SplitStrategy,
    ) -> None:
        self.check(amount, [paid_by, *users])
        if not users or len(set(users)) != len(users):
            raise ValueError("Choose each person once, and at least one person")
        amounts = strategy.split(amount, len(users))  # Dependency: used, not saved
        expense = Expense(description, amount, paid_by, users, amounts)  # Composition
        self.expenses.append(expense)

    def record_payment(self, sender: User, receiver: User, amount: int) -> None:
        self.check(amount, [sender, receiver])
        if sender is receiver:
            raise ValueError("You cannot pay yourself")
        self.payments.append(Payment(sender, receiver, amount))  # Composition

    def check(self, amount: int, users: list[User]) -> None:
        if amount <= 0:
            raise ValueError("The amount must be more than zero")
        if any(user not in self.members for user in users):
            raise ValueError("Everyone must be in the group")

    def balances(self) -> dict[User, int]:
        balances = {member: 0 for member in self.members}
        for expense in self.expenses:
            balances[expense.paid_by] += expense.amount
            for share in expense.shares:
                balances[share.user] -= share.amount
        for payment in self.payments:
            balances[payment.sender] += payment.amount
            balances[payment.receiver] -= payment.amount
        return balances

    def suggest_payments(self) -> list[Payment]:
        balances = self.balances()
        payments = []
        while any(balances.values()):
            sender = min(balances, key=balances.get)  # Owes the most
            receiver = max(balances, key=balances.get)  # Gets back the most
            amount = min(-balances[sender], balances[receiver])
            payments.append(Payment(sender, receiver, amount))
            balances[sender] += amount
            balances[receiver] -= amount
        return payments
```

Look at the three main methods:

**`add_expense()`** checks everything first, splits the bill, and then saves it. If something is wrong, nothing is saved.

**`balances()`** starts everyone at zero. The person who paid goes up. Everyone who used something goes down. Every rupee that is added is also taken away somewhere, so the total is always zero.

**`suggest_payments()`** repeats one simple step until everyone is at zero:

1. Find the person who **owes the most**.
2. Find the person who **gets back the most**.
3. The first pays the second, as much as possible.

Why is this good? It skips payments that are not needed:

![A chain of two debts becomes a single payment](images/02-fewer-payments.png)

Each step settles at least one person, so a group of 5 friends never needs more than 4 payments.

**Why these arrows?**

- **Group to User is aggregation.** The friends are created outside and collected in the group. If the group is deleted, they still exist and can be in other groups.
- **Group to Expense and Payment is composition.** The group creates these records, and they belong only to this group.

Compare these two lines, because this is the whole difference:

```text
Aggregation:  self.members = list(members)                  # received from outside
Composition:  expense = Expense(description, amount, ...)   # created inside
```

## The full picture

![Full class diagram of Splitwise using five of the six relationships](images/06-full-diagram.png)

Start from `Group` at the top and read one line at a time:

- Group **has** Users, but does not own them. *(aggregation)*
- Group **owns** its Expenses and Payments, and each Expense **owns** its Shares. *(composition)*
- Expense, Share and Payment **know about** their Users. *(association)*
- Group **uses** a SplitStrategy for a moment. *(dependency)*
- EqualSplit, ExactSplit and PercentSplit **promise to do** what SplitStrategy says. *(realization)*

**Why not inheritance?** The only parent here, `SplitStrategy`, has no working code to share.

## Step 4: Let's run it

This is the same Goa trip as in the first picture.

**File: [`main.py`](main.py)**

```python
from group import Group
from split_strategy import EqualSplit, ExactSplit, PercentSplit
from user import User


def show_balances(group: Group) -> None:
    for user, balance in group.balances().items():
        if balance > 0:
            print(f"{user.name} gets back Rs {balance}")
        elif balance < 0:
            print(f"{user.name} owes Rs {-balance}")
        else:
            print(f"{user.name} is settled")


def main() -> None:
    asha, ravi, meena = User("Asha"), User("Ravi"), User("Meena")
    friends = [asha, ravi, meena]
    trip = Group("Goa trip", friends)

    trip.add_expense("Hotel", 3000, asha, friends, EqualSplit())
    trip.add_expense("Dinner", 900, ravi, friends, ExactSplit([400, 300, 200]))
    trip.add_expense("Taxi", 500, meena, friends, PercentSplit([50, 30, 20]))
    show_balances(trip)

    print("\nTo settle:")
    for payment in trip.suggest_payments():
        sender, receiver = payment.sender, payment.receiver
        print(f"{sender.name} pays {receiver.name} Rs {payment.amount}")
        trip.record_payment(sender, receiver, payment.amount)

    print("\nAfter paying:")
    show_balances(trip)


if __name__ == "__main__":
    main()
```

Output:

```text
Asha gets back Rs 1350
Ravi owes Rs 550
Meena owes Rs 800

To settle:
Meena pays Asha Rs 800
Ravi pays Asha Rs 550

After paying:
Asha is settled
Ravi is settled
Meena is settled
```

Three bills and nine shares became only **two** payments. After them, everyone is at zero.

## Three things to say in an interview

1. **Explain balances early.** "I keep bills and payments, and work out one balance for each person. The total must be zero, so it is easy to check."
2. **Talk about money.** "I use whole numbers, not decimals, and I decide who gets the leftover rupee. A real app would count in paise."
3. **Be honest about the payments.** "Matching the biggest amounts is simple, and needs at most one payment less than the number of people. It does not always give the smallest possible number. Finding the smallest is a very hard problem for big groups."

In a real app, two friends can add bills at the same moment, so it also needs a database that saves each bill completely or not at all.

## Practice time

1. Add a `RatioSplit` class. With `RatioSplit([2, 1])`, the first person pays twice as much as the second. Did you have to change `Group`? You should not.
2. Asha wants to see only the money between Asha and Ravi, not the whole group. Can you work it out from the saved bills?
3. Ravi wants to leave the group. What must you check first?
4. Which arrow fits: an `Expense` is given a list of `Tag` objects like "food" and "travel", and other expenses use the same tags?

**Answer for 2:** yes. Look at the bills Asha paid and add up Ravi's shares. Then subtract Asha's shares in the bills Ravi paid. Last, count the payments between the two.

**Answer for 3:** the balance must be zero. Also, do not simply remove Ravi from `members`. The old bills still point to Ravi, so `balances()` would fail. Instead, mark Ravi as "left", keep the old bills, and refuse new bills and payments for Ravi.

**Answer for 4:** aggregation, because the expense has a list of tags, but they were created outside and are shared with other expenses.

Now close this page and try to draw the full picture from memory. The arrows you miss are the ones to revise.
