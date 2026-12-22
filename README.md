# UML Class Diagram Arrows Explained Visually, with Python Code

*Six arrows, six clear pictures, and simple Python code for each one.*

You open a design document at work, or a low-level design question in an interview. There are boxes everywhere. Some arrows are solid, some are dotted. Some have a triangle at the end, others have a diamond.

Everyone else seems to understand it. You just nod.

The good news is that a class diagram has only two things to learn: **boxes** (the classes) and **lines** (how the classes are connected). If you can write a basic Python class, you can learn to read one today.

We will take each symbol, draw it, and write the same thing in Python. For every relationship, we will also answer a question that most tutorials skip: **why does this code match this arrow, and not one of the others?**

## What you will learn

- What a UML class diagram is and why developers use it
- How to read a class box
- What `+`, `-` and `#` mean, and how Python handles them
- An easy way to read any arrow by asking three questions
- The six relationships, each with a clear picture and Python code
- Why each piece of code fits one relationship and not another
- What UML can show that Python cannot enforce
- How to draw your own diagram from a plain English requirement

**Before you start:** you should know how to write a Python class with `__init__` and methods. That's all. The code uses only the standard library, and you can run each example on its own.

## What is a UML class diagram?

UML stands for **Unified Modeling Language**. It is a standard way to draw software. It has many diagram types, and the class diagram is one of the most widely used.

A class diagram shows three things:

- The classes in your system
- The data and methods inside each class
- How the classes are connected

Think of the floor plan of a house. It shows the rooms and how they connect, but not what people do inside them all day. A class diagram is the floor plan of your code. It shows the **structure**, not the step-by-step flow.

## Why should you care?

- **You find mistakes early.** Erasing a line is easier than rewriting five files.
- **You explain ideas faster.** One small picture can replace a long meeting.
- **You understand old code sooner.** A diagram shows the big picture before you read the details.
- **You will need it in interviews.** Low-level design rounds often ask you to draw your classes.

## How to read a class box

A class is drawn as a box with three parts: the name, the attributes (data) and the methods (behaviour).

![A UML class box for BankAccount with its three parts labelled](images/uml-class-diagrams/01-class-box.png)

*A class box has three parts: name, attributes and methods.*

Here is how to read one line:

- `+ owner: str` means a public attribute called `owner` that holds a string.
- `+ get_balance(): float` means a public method called `get_balance` that returns a float.

Now the same box in Python:

```python
class BankAccount:
    def __init__(self, owner: str, balance: float) -> None:
        self.owner = owner
        self.__balance = balance

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Amount must be more than zero")
        self.__balance += amount

    def get_balance(self) -> float:
        return self.__balance


account = BankAccount("Asha", 1000)
account.deposit(500)
print(account.get_balance())
```

Output:

```text
1500
```

Notice that `self` and `__init__` are not in the diagram. `self` is a Python detail, so we leave it out. You can show the constructor if it helps, but many diagrams skip it.

## What do +, - and # mean?

These symbols show **visibility**, which means who is allowed to use something.

- `+` **public**: anyone can use it. In Python: `name`
- `#` **protected**: the class and its child classes can use it. In Python: `_name`
- `-` **private**: only the class itself can use it. In Python: `__name`
- `~` **package**: only code in the same package can use it. Python has no direct match for this.

### Does Python really block private access?

Not completely. Python treats privacy mostly as an agreement between developers.

```python
class BankAccount:
    def __init__(self) -> None:
        self._branch = "Pune"
        self.__balance = 1000


account = BankAccount()
print(account._branch)

try:
    print(account.__balance)
except AttributeError:
    print("Cannot find __balance")

print(account._BankAccount__balance)
```

Output:

```text
Pune
Cannot find __balance
1000
```

One underscore is only a polite "please don't touch". Two underscores make Python rename the attribute to `_BankAccount__balance`. This is called **name mangling**. It prevents accidents, but it is not a real lock.

So when a diagram says `-`, it is telling you the **design rule**. In Python, following that rule is partly your job.

## The six arrows in one picture

Now we come to the lines, which is the part that confuses most people. Here are all six together:

![The six UML class diagram arrows with their names and meanings](images/uml-class-diagrams/02-six-arrows.png)

*All six UML arrows. Save this one for revision.*

You don't have to memorise six separate arrows. Just ask three small questions.

**Question 1: What shape is at the end?**

- **Triangle:** it is about types. One class is a kind of the other, or keeps its promise.
- **Diamond:** it is about parts. One class is made up of the other.
- **Simple open arrow:** it is about using or knowing another class.

**Question 2: Is the line solid or dashed?**

- Triangle with a solid line is inheritance. Triangle with a dashed line is realization.
- Open arrow with a solid line is association. Open arrow with a dashed line is dependency.

**Question 3: If it is a diamond, is it empty or filled?**

- Empty means the parts can live alone. That is aggregation.
- Filled means the parts belong fully to the owner. That is composition.

### Which box does the shape touch?

This is the most common confusion, so keep these three lines in mind:

- The **triangle** touches the parent or the interface.
- The **diamond** touches the whole, meaning the one that has the parts.
- The **open arrow** touches the class that is being used or known.

The colours in this article are only there to help you learn. Real UML diagrams are often plain black and white, so always look at the **shape** and the **line**, not the colour.

We will use one theme for everything: **a food delivery app**.

## 1. Inheritance: "is a"

**Meaning:** the child class is a type of the parent class, and it gets the parent's code.

**In our app:** a customer *is a* user.

![Inheritance arrow from Customer to User](images/uml-class-diagrams/03-inheritance.png)

*Inheritance: solid line, empty triangle on the parent.*

Follow the line from left to right and say it aloud: "Customer **is a** User." The triangle always touches the **parent**.

```python
class User:
    def __init__(self, name: str) -> None:
        self.name = name

    def login(self) -> None:
        print(f"{self.name} logged in")


class Customer(User):
    def place_order(self) -> None:
        print(f"{self.name} placed an order")


customer = Customer("Asha")
customer.login()
customer.place_order()
```

Output:

```text
Asha logged in
Asha placed an order
```

### Why is this inheritance and not something else?

- **Not composition or aggregation:** `Customer` does not keep a `User` inside it. There is no `self.user = ...`. The customer itself is the user.
- **Not realization:** `User` has real, working code in `login()`, and `Customer` reuses it. An interface only gives method names.

**Quick test:** say "A customer is a user." It sounds right. Now say "A car is an engine." It sounds wrong, so a car should not inherit from an engine.

## 2. Realization: "promises to do"

**Meaning:** a class promises to provide the methods listed in an interface.

**In our app:** UPI and card are both payment methods. Each one must have a `pay()` method, but each does it in its own way.

![Realization arrows from UpiPayment and CardPayment to PaymentMethod](images/uml-class-diagrams/04-realization.png)

*Realization: dashed line, empty triangle on the interface.*

The triangle is the same as in inheritance, but the line is **dashed**.

```python
from abc import ABC, abstractmethod


class PaymentMethod(ABC):
    @abstractmethod
    def pay(self, amount: float) -> None:
        """Every payment method must provide this."""


class UpiPayment(PaymentMethod):
    def pay(self, amount: float) -> None:
        print(f"Paid Rs {amount} using UPI")


class CardPayment(PaymentMethod):
    def pay(self, amount: float) -> None:
        print(f"Paid Rs {amount} using card")


for method in (UpiPayment(), CardPayment()):
    method.pay(250)

try:
    PaymentMethod()
except TypeError:
    print("Cannot create PaymentMethod directly")
```

Output:

```text
Paid Rs 250 using UPI
Paid Rs 250 using card
Cannot create PaymentMethod directly
```

### Why is this realization and not inheritance?

This one is confusing, because the Python syntax is **exactly the same**: `class UpiPayment(PaymentMethod)`.

Python has no `interface` keyword like Java. We usually build an interface with `ABC` and `@abstractmethod`. So don't look at the brackets. Look **inside the parent**:

- The parent has working code that children reuse: draw **inheritance**.
- The parent has only abstract methods and no data: draw **realization**.

Here, `PaymentMethod` has no working code to pass on. It only gives a promise that the children must keep.

What if a parent has both working methods and abstract methods? That is an abstract class, so draw **inheritance** with a solid line.

## 3. Association: "knows about"

**Meaning:** one object keeps a link to another object. Neither one is a part of the other.

**In our app:** an order knows which customer placed it.

![Association arrow from Order to Customer](images/uml-class-diagrams/05-association.png)

*Association: solid line, open arrow on the class that is known.*

```python
class Customer:
    def __init__(self, name: str) -> None:
        self.name = name


class Order:
    def __init__(self, order_id: int, customer: Customer) -> None:
        self.order_id = order_id
        self.customer = customer


asha = Customer("Asha")
order = Order(101, asha)
print(f"Order {order.order_id} belongs to {order.customer.name}")
```

Output:

```text
Order 101 belongs to Asha
```

The arrow goes from `Order` to `Customer` because the order can reach the customer. The customer has no list of orders, so it cannot reach back. If both sides could reach each other, you would draw a line with arrows on both ends.

### Why is this association and not something else?

- **Not dependency:** the order **saves** the customer in `self.customer`. The link stays after the method ends.
- **Not composition:** the customer was created outside and passed in. Delete the order, and Asha still has an account.
- **Not aggregation:** a customer is not a *part* of an order. They are just connected.

## 4. Aggregation: "has a, but does not own"

**Meaning:** one object is a group or a whole, and the others are its parts. The parts can live without it.

**In our app:** a delivery team has riders. If the team is closed, the riders still exist and can join another team.

![Aggregation line with an empty diamond on DeliveryTeam, connected to Rider](images/uml-class-diagrams/06-aggregation.png)

*Aggregation: solid line, empty diamond on the whole.*

Start reading from the diamond: "DeliveryTeam **has** Riders." The empty diamond always touches the **whole**, which is the team here.

```python
class Rider:
    def __init__(self, name: str) -> None:
        self.name = name


class DeliveryTeam:
    def __init__(self, area: str, riders: list[Rider]) -> None:
        self.area = area
        self.riders = list(riders)


ravi = Rider("Ravi")
meena = Rider("Meena")

team = DeliveryTeam("Baner", [ravi, meena])
print(f"{team.area} team has {len(team.riders)} riders")

del team
print(f"{ravi.name} is still a rider")
```

Output:

```text
Baner team has 2 riders
Ravi is still a rider
```

### Why is this aggregation and not something else?

- **Not composition:** the team did not create the riders. They were made outside and given to the team, so they continue to exist without it.
- **Not inheritance:** a team is not a type of rider.
- **Not plain association:** this is a close call. In code, both simply store a reference. The difference is only in the **meaning**: riders are members of a team, while a customer is not a member of an order.

Python cannot tell you which of these two you meant. If your team keeps arguing about it, use a plain association. It is rarely wrong.

## 5. Composition: "owns"

**Meaning:** the part belongs to one whole, and it has no purpose without that whole.

**In our app:** an order has order items. A line like "2 x Masala Dosa" makes no sense without its order.

![Composition line with a filled diamond on Order, connected to OrderItem](images/uml-class-diagrams/07-composition.png)

*Composition: solid line, filled diamond on the owner.*

Start reading from the diamond again: "Order **owns** OrderItems." The filled diamond touches the **owner**, which is the order here.

```python
class OrderItem:
    def __init__(self, name: str, price: float, quantity: int) -> None:
        self.name = name
        self.price = price
        self.quantity = quantity


class Order:
    def __init__(self) -> None:
        self.__items: list[OrderItem] = []

    def add_item(self, name: str, price: float, quantity: int) -> None:
        self.__items.append(OrderItem(name, price, quantity))

    def total(self) -> float:
        return sum(item.price * item.quantity for item in self.__items)


order = Order()
order.add_item("Masala Dosa", 80, 2)
order.add_item("Filter Coffee", 40, 1)
print(f"Total: Rs {order.total()}")
```

Output:

```text
Total: Rs 200
```

### Why is this composition and not aggregation?

Look at **who creates the part**.

In the aggregation example, we created `Rider` objects outside and passed them in. Here, we only pass a name, a price and a quantity. The `Order` creates the `OrderItem` itself and keeps it in a private list. No other object is given a reference to it. When the order goes away, its items go away too.

Here are the two styles side by side:

```text
Aggregation:  self.riders = list(riders)          # received from outside
Composition:  self.__items.append(OrderItem(...)) # created inside
```

Creating the part inside is a strong **clue**, not a strict law. What really matters is ownership: does this part belong to only one whole, and should it disappear with it?

## 6. Dependency: "uses for a moment"

**Meaning:** one class uses another for a short time, usually inside a single method, and does not keep it.

**In our app:** an invoice printer needs an order only while it is printing.

![Dependency arrow from InvoicePrinter to Order](images/uml-class-diagrams/08-dependency.png)

*Dependency: dashed line, open arrow on the class that is used.*

```python
class Order:
    def __init__(self, order_id: int, total: float) -> None:
        self.order_id = order_id
        self.total = total


class InvoicePrinter:
    def print_bill(self, order: Order) -> None:
        print(f"Order {order.order_id}: Rs {order.total}")


printer = InvoicePrinter()
printer.print_bill(Order(101, 200))
print(f"Data saved in printer: {vars(printer)}")
```

Output:

```text
Order 101: Rs 200
Data saved in printer: {}
```

### Why is this dependency and not association?

Check whether the object is saved in `self`.

`InvoicePrinter` never writes `self.order = order`. The last line of the output proves it: the printer is empty after the job is done. If we saved the order in `__init__`, the same two classes would now have an **association**.

It is still a real connection. If you rename `total` in `Order`, `InvoicePrinter` will break. That is why we draw it.

## What do the numbers on the lines mean?

The small numbers near a line are called **multiplicity**. They tell you how many objects can be on that side.

- `1` means exactly one
- `0..1` means zero or one (optional)
- `*` or `0..*` means zero or more
- `1..*` means at least one

In Python, they usually look like this:

- `1` becomes a normal attribute: `self.customer = customer`
- `0..1` becomes an attribute that can be `None`: `self.coupon: Coupon | None = None`
- `*` becomes a collection: `self.items: list[OrderItem] = []`

Python will not check these numbers for you. An empty list is fine for Python even if your diagram says `1..*`. You have to write that check:

```python
class DeliveryTeam:
    def __init__(self, riders: list[str]) -> None:
        if not riders:
            raise ValueError("A team needs at least one rider")
        self.riders = list(riders)


try:
    DeliveryTeam([])
except ValueError as error:
    print(error)
```

Output:

```text
A team needs at least one rider
```

## Why can't Python code show everything in the diagram?

UML is a **design language**. It was not made for Python or for any single language. So some things you can draw have no exact match in Python code.

**1. There is no `interface` keyword.** We use `ABC`, or `Protocol` from the `typing` module. This is why inheritance and realization look the same in code.

**2. Private is not fully private.** As we saw, `__balance` can still be reached using its longer name.

**3. Python does not enforce ownership.** Nothing stops you from keeping a reference to a part after its owner is gone. If any variable still points to an object, Python keeps it alive. So composition is a promise made by your design, not a rule checked by Python.

**4. Association and aggregation look the same.** Both are just `self.something = something`. Only the meaning is different.

**5. Types are not checked when the code runs.** The diagram may say `amount: float`, but Python will happily accept a string. Type hints help your editor and tools like `mypy`. They do not stop the program.

**6. Methods cannot be overloaded in the usual way.** In Java, a class can have two methods with the same name and different parameters. A diagram can show both. In Python, the second one replaces the first:

```python
class Search:
    def find(self, name: str) -> str:
        return f"Searching for {name}"

    def find(self, name: str, city: str) -> str:
        return f"Searching for {name} in {city}"


search = Search()
print(search.find("Dosa", "Pune"))

try:
    search.find("Dosa")
except TypeError:
    print("The first find() no longer exists")
```

Output:

```text
Searching for Dosa in Pune
The first find() no longer exists
```

The simple fix is one method with a default value: `def find(self, name, city=None)`.

This does not make UML useless for Python. It makes it **more useful**, because the diagram records the intention that the code alone cannot show.

## Putting it all together

Let's say you get this requirement:

> A customer is a user of the app. A customer places orders. Each order has items. An order can be paid by UPI or card. A delivery team has many riders.

Follow these steps:

1. **Find the nouns.** They usually become classes: User, Customer, Order, OrderItem, PaymentMethod, DeliveryTeam, Rider.
2. **Find the verbs.** They usually become methods: place, add, pay.
3. **Connect the classes.** Ask "is a", "has a" or "uses a" for each pair.
4. **Add the numbers.** One order has many items.
5. **Remove what you don't need.** A small, clear diagram beats a complete but messy one.

And here is the result:

![Full class diagram of the food delivery app with all six relationships](images/uml-class-diagrams/09-full-diagram.png)

*The complete food delivery app in one diagram.*

Don't try to read it all at once. Take one line at a time:

- Customer **is a** User.
- Order **knows about** its Customer.
- Order **owns** its OrderItems.
- Order **uses** a PaymentMethod for a moment.
- UpiPayment and CardPayment **promise to do** what PaymentMethod says.
- DeliveryTeam **has** Riders, but does not own them.

DeliveryTeam stands apart because our requirement does not connect it to an order yet.

Now the full code:

```python
from abc import ABC, abstractmethod


class User:
    def __init__(self, name: str) -> None:
        self.name = name

    def login(self) -> None:
        print(f"{self.name} logged in")


class Customer(User):  # Inheritance: Customer is a User
    pass


class PaymentMethod(ABC):
    @abstractmethod
    def pay(self, amount: float) -> None:
        """Every payment method must provide this."""


class UpiPayment(PaymentMethod):  # Realization
    def pay(self, amount: float) -> None:
        print(f"Paid Rs {amount} using UPI")


class CardPayment(PaymentMethod):  # Realization
    def pay(self, amount: float) -> None:
        print(f"Paid Rs {amount} using card")


class OrderItem:
    def __init__(self, name: str, price: float, quantity: int) -> None:
        self.name = name
        self.price = price
        self.quantity = quantity


class Order:
    def __init__(self, customer: Customer) -> None:
        self.customer = customer  # Association: saved, not owned
        self.__items: list[OrderItem] = []

    def add_item(self, name: str, price: float, quantity: int) -> None:
        # Composition: Order creates and owns its items
        self.__items.append(OrderItem(name, price, quantity))

    def total(self) -> float:
        return sum(item.price * item.quantity for item in self.__items)

    def pay(self, method: PaymentMethod) -> None:
        method.pay(self.total())  # Dependency: used, not saved


class Rider:
    def __init__(self, name: str) -> None:
        self.name = name


class DeliveryTeam:
    def __init__(self, riders: list[Rider]) -> None:
        self.riders = list(riders)  # Aggregation: riders come from outside


asha = Customer("Asha")
asha.login()

order = Order(asha)
order.add_item("Masala Dosa", 80, 2)
order.add_item("Filter Coffee", 40, 1)
order.pay(UpiPayment())

team = DeliveryTeam([Rider("Ravi"), Rider("Meena")])
print(f"Riders available: {len(team.riders)}")
```

Output:

```text
Asha logged in
Paid Rs 200 using UPI
Riders available: 2
```

Did you notice that `Order` depends on `PaymentMethod`, and not on `UpiPayment`? You can add `CashPayment` tomorrow without changing the `Order` class. The diagram makes this easy to see, because no line goes from `Order` to `UpiPayment`.

## How to choose the right arrow

When you are stuck, ask these questions in order and stop at the first "yes":

1. **Is A a type of B, and does it reuse B's code?** Inheritance.
2. **Does A only keep a promise made by B?** Realization.
3. **Does A use B inside a method without saving it?** Dependency.
4. **Does A save B, and should B disappear with A?** Composition.
5. **Does A save B as a member of its group, but B can live alone?** Aggregation.
6. **Does A just save a link to B?** Association.

## Common mistakes beginners make

- **Pointing the triangle at the child.** It always points to the parent or the interface.
- **Putting the diamond on the part.** It always sits on the whole.
- **Using inheritance only to reuse code.** If "is a" sounds wrong, keep the object inside instead.
- **Calling every "has a" composition.** Check first whether the part can live alone.
- **Drawing everything.** Show the classes that matter for your discussion. Skip small helpers.
- **Forgetting to update the diagram.** An old diagram can mislead people more than having none.

## Tools you can use

- **Pen and paper:** the best place to start, and great practice for interviews
- **draw.io (diagrams.net):** free drag-and-drop drawing in the browser
- **Mermaid:** write diagrams as text, and GitHub shows them inside Markdown files
- **PlantUML:** also text-based, with many more options
- **pyreverse:** comes with Pylint and creates class diagrams from your Python code

Remember that a tool like pyreverse can only see your code. It cannot reliably guess your intention, so check the arrows it draws.

## Practice time

Try to draw this one before you read the answer:

> A library has many books. A book has chapters. An e-book is a type of book. A member can borrow a book. A receipt printer prints the details of a member.

**Answer:**

- `EBook` to `Book`: **inheritance**, because an e-book is a book.
- `Book` to `Chapter`: **composition**, because a chapter belongs to its book.
- `Library` to `Book`: **aggregation**, because the books still exist if the library closes.
- `Member` to `Book`: **association**, because a member keeps a link to the borrowed book.
- `ReceiptPrinter` to `Member`: **dependency**, because it uses the member only while printing.

If you chose something different for `Library` and `Book`, you may still be right. If your app deletes all book records along with the library, composition is a fair choice. The answer depends on **your requirements**.

## Frequently asked questions

**Do I need to know UML to be a Python developer?**
No, but reading a basic class diagram helps a lot in team discussions, documentation and interviews.

**What is the difference between aggregation and composition?**
In aggregation, the part can live without the whole. In composition, it cannot. Riders can leave a team, but an order item cannot leave its order.

**What is the difference between association and dependency?**
In association, the object is saved, usually in `self`. In dependency, it is used for a short time and then forgotten.

**Should I draw the diagram before or after coding?**
Draw a rough one before coding. Update it when the design changes.

**Do I need to draw every class?**
No. Draw only what helps the reader understand the idea.

## Conclusion

A UML class diagram is just boxes and lines. The boxes show what each class has and does. The lines show how the classes are connected.

Here is the whole article in six lines:

- **Inheritance:** is a
- **Realization:** promises to do
- **Association:** knows about
- **Aggregation:** has, but does not own
- **Composition:** owns
- **Dependency:** uses for a moment

Python will not enforce most of these for you. The syntax may look the same while the meaning is different. That is exactly why a small diagram is worth drawing.

Your next step is simple. Pick a small project you have already written, take a pen, and draw its classes. You will understand your own code better in ten minutes.

If this article helped you, share it with a friend who is preparing for interviews. And tell me in the comments: which arrow confused you the most?
