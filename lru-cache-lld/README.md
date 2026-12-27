# LRU Cache: Low-Level Design Made Simple

*A small, fast memory that forgets the oldest things first, built in four easy steps, and then again the short way with `OrderedDict`.*

The [UML guide](../README.md) taught you the six arrows. This design is small, so it needs only **three** of them. That is normal: a good design uses only the arrows it needs. For every arrow, we ask the same question: **why this one?**

**In this folder:** read this page first. Then open the code files in this order:

| File | What is inside |
|---|---|
| [`node.py`](node.py) | `Node`, one saved item |
| [`linked_list.py`](linked_list.py) | `LinkedList`, which remembers the order |
| [`cache.py`](cache.py) | `Cache`, the promise every cache makes |
| [`lru_cache.py`](lru_cache.py) | `LRUCache`, which connects everything |
| [`ordered_dict_cache.py`](ordered_dict_cache.py) | `OrderedDictCache`, the same cache in a shorter way |
| [`main.py`](main.py) | A small example you can run |
| [`test_lru_cache.py`](test_lru_cache.py) | Small tests, with the same rules for both caches |

A line like `from node import Node` means "bring `Node` from the file `node.py`".

To run the example, open a terminal in this folder (Python 3.10 or newer):

```bash
python3 main.py
```

To run the tests:

```bash
python3 -m unittest
```

## What are we building?

A **cache** is a small, fast place to keep things you may need again soon. Your study table is a cache: you keep a few books on it, so you do not walk to the shelf every time.

But the table is small. When it is full and you need a new book, which one goes back? The one you have not touched for the longest time. That rule is called **LRU: Least Recently Used**.

> The cache saves values by key, and it has a fixed number of places. When it is full and a new item comes in, it removes the item that was used longest ago.

Four simple rules:

1. The cache never holds more items than its capacity.
2. **Reading** an item counts as using it.
3. **Saving** an item, new or changed, also counts as using it.
4. Reading and saving must be fast, even when the cache is very big.

Here is a cache with 3 places:

![An LRU cache with three places: reading A moves it to the front, and saving D removes B](images/01-idea.png)

Look at the second row. Reading A saved it! Without that, A would have been removed instead of B.

We are skipping expiry times, saving to disk, and many programs using the cache at once.

## Step 1: Choose the tools

We need to do two jobs quickly:

- **Find** an item by its key.
- **Keep the order**, from newest to oldest.

No single simple tool does both well:

| Tool | Find by key | Move an item to the front |
|---|---|---|
| Normal list | Slow: look at items one by one | Slow: the other items must shift |
| Linked list | Slow: walk through it one by one | **Fast**, once you have the item |
| Dictionary | **Fast** | It has no easy "front" to move to |
| **Dictionary + linked list** | **Fast** | **Fast** |

So we use both together:

![A dictionary points to nodes, and the nodes form a linked list between head and tail](images/02-two-tools.png)

The dictionary jumps straight to the right node. The linked list keeps the nodes in order. This pair is the heart of the design.

In an interview, "fast" is written as **O(1)**. It means the work stays about the same whether the cache holds 10 items or 10 million.

## Step 2: The node and the linked list

![LinkedList is composed of Nodes, and Node is associated with its neighbours](images/04-node-list.png)

**File: [`node.py`](node.py)**

```python
class Node:
    def __init__(self, key: str, value: str) -> None:
        self.key = key
        self.value = value
        self.prev: Node | None = None  # Association: the neighbour before
        self.next: Node | None = None  # Association: the neighbour after
```

A node is like a person standing in a queue. It knows only who is just before it and who is just after it.

### One small idea: hold hands

A linked list is a queue of people holding hands. Everything we do needs only one small action: **make two nodes hold hands**. We call it `_join`:

```python
def _join(self, left: Node, right: Node) -> None:
    left.next = right
    right.prev = left
```

The left node now knows who is after it, and the right node knows who is before it. That is all! The `_` at the start of the name means "only for use inside this class".

**To take a node out, join once.** Its two neighbours hold hands with each other:

![Removing C from the list: A and B now point to each other](images/03-remove.png)

**To add a node at the front, join twice.** First `head` with the new node, then the new node with the old first node:

![Adding D at the front: join head and D, then join D and A](images/09-add-first.png)

**To move a node to the front?** Nothing new to learn. Take it out, then add it again at the front, like a person who leaves a queue and joins it again at the front.

Now the full class is easy to read:

**File: [`linked_list.py`](linked_list.py)**

```python
from node import Node


class LinkedList:
    def __init__(self) -> None:
        self.head = Node("", "")  # Composition: two empty nodes mark the ends
        self.tail = Node("", "")
        self._join(self.head, self.tail)

    def add_first(self, key: str, value: str) -> Node:
        node = Node(key, value)  # Composition: created inside
        old_first = self.head.next
        self._join(self.head, node)
        self._join(node, old_first)
        return node

    def remove(self, node: Node) -> None:
        self._join(node.prev, node.next)

    def remove_last(self) -> Node:
        last = self.tail.prev
        if last is self.head:
            raise ValueError("The list is empty")
        self.remove(last)
        return last

    def keys(self) -> list[str]:
        keys = []
        node = self.head.next
        while node is not self.tail:
            keys.append(node.key)
            node = node.next
        return keys

    def _join(self, left: Node, right: Node) -> None:
        left.next = right
        right.prev = left
```

| Method | In simple words |
|---|---|
| `add_first()` | Make a new node and join it at the front |
| `remove()` | Join its two neighbours, so the node is out |
| `remove_last()` | Remove the node just before `tail` |
| `keys()` | Walk from `head` to `tail` and note each key |

### Play with the list alone

Before we use it in the cache, try it by itself. Open `python3` in this folder and type:

```python
from linked_list import LinkedList

queue = LinkedList()
a = queue.add_first("A", "Apple")
b = queue.add_first("B", "Ball")
c = queue.add_first("C", "Cat")
print(queue.keys())  # ['C', 'B', 'A']

queue.remove(b)
print(queue.keys())  # ['C', 'A']

queue.remove_last()
print(queue.keys())  # ['C']
```

**Why the empty `head` and `tail` nodes?** Because of them, every real node always has a neighbour on both sides. Without them, we would need extra `if` checks for the first node, the last node and an empty list.

**Why these arrows?**

- **LinkedList to Node is composition.** The list creates its own nodes, and they have no meaning outside this cache.
- **Node to Node is association.** A node knows its neighbours, but does not own them. This arrow starts and ends at the same class, and that is allowed.
- **Why `0..1`?** Every real node in the list has one neighbour on each side. But `head` has nobody before it, and `tail` has nobody after it.

## Step 3: The promise

**File: [`cache.py`](cache.py)**

```python
from abc import ABC, abstractmethod


class Cache(ABC):
    @abstractmethod
    def get(self, key: str) -> str | None:
        """Give the value, or None if the key is not here."""

    @abstractmethod
    def put(self, key: str, value: str) -> None:
        """Save the value."""
```

This class has no working code. It only says what every cache must be able to do: `get()` and `put()`. Other code can use any `Cache` without knowing which rule it uses to remove items.

## Step 4: The LRU cache

![LRUCache realizes Cache, is composed of a LinkedList and is associated with Nodes](images/05-cache.png)

**File: [`lru_cache.py`](lru_cache.py)**

```python
from cache import Cache
from linked_list import LinkedList
from node import Node


class LRUCache(Cache):  # Realization
    def __init__(self, capacity: int) -> None:
        if capacity < 1:
            raise ValueError("Capacity must be at least 1")
        self.capacity = capacity
        self.nodes: dict[str, Node] = {}  # Association: finds a node by its key
        self.order = LinkedList()  # Composition: created inside

    def get(self, key: str) -> str | None:
        node = self.nodes.get(key)
        if node is None:
            return None
        self.put(key, node.value)  # Save it again, so it becomes the newest
        return node.value

    def put(self, key: str, value: str) -> None:
        if key in self.nodes:
            self.order.remove(self.nodes[key])
        elif len(self.nodes) == self.capacity:
            oldest = self.order.remove_last()
            del self.nodes[oldest.key]
        self.nodes[key] = self.order.add_first(key, value)

    def keys(self) -> list[str]:
        return self.order.keys()
```

Read the two main methods like a story:

- **`get()`**: find the node. Not here? Give `None`. Here? Save it again with the same value, so it becomes the newest. Then give its value.
- **`put()`**: is the key already here? Take its old node out. Is it new, and is the cache full? Remove the oldest item. Then, in every case, add the item at the front.

So the cache uses only three methods to change the list: `remove()`, `remove_last()` and `add_first()`.

**A small note:** moving an item this way makes a new node each time. Many books move the same node instead, which saves a little work. Both ways are O(1), and ours is easier to read.

**Why does a node save its key too?** Look at `del self.nodes[oldest.key]`. The list tells us which node is the oldest, but we must also delete it from the dictionary. For that, we need its key.

**Why these arrows?**

- **LRUCache to Cache is realization.** The parent is only a promise, and `LRUCache` keeps it.
- **LRUCache to LinkedList is composition.** The cache creates its own list, and nobody else uses it.
- **LRUCache to Node is association.** The dictionary only points to nodes so that we can find them quickly. The list is the one that owns them.

## The full picture

![Full class diagram of the LRU cache using realization, composition and association](images/06-full-diagram.png)

Start from `Cache` at the top and read one line at a time:

- LRUCache **promises to do** what Cache says. *(realization)*
- LRUCache **owns** its LinkedList, and the LinkedList **owns** its Nodes. *(composition)*
- LRUCache **knows about** the Nodes through its dictionary. *(association)*
- Each Node **knows about** its neighbours. *(association)*

**Why not the other three arrows?**

- **Inheritance:** no class here reuses working code from a parent.
- **Aggregation:** nothing is created outside and then added as a part.
- **Dependency:** no class borrows another one only for a moment.

## Let's run it

This is the same story as the first picture.

**File: [`main.py`](main.py)**

```python
from lru_cache import LRUCache


def show_order(cache: LRUCache) -> None:
    print(f"Order: {', '.join(cache.keys())}")


def main() -> None:
    cache = LRUCache(3)
    cache.put("A", "Apple")
    cache.put("B", "Ball")
    cache.put("C", "Cat")
    show_order(cache)

    print(f"Read A: {cache.get('A')}")
    show_order(cache)

    print("Add D")
    cache.put("D", "Dog")
    show_order(cache)
    print(f"Read B: {cache.get('B')}")


if __name__ == "__main__":
    main()
```

Output (newest first):

```text
Order: C, B, A
Read A: Apple
Order: A, C, B
Add D
Order: D, A, C
Read B: None
```

B is gone, because it was the oldest when D came in.

## The short way: OrderedDict

We built the dictionary and the linked list by hand, so you can see how they work. Python already has a tool that does both jobs: **`OrderedDict`**.

An `OrderedDict` is a dictionary that also remembers the order of its items. Think of a row of books on a shelf. You can find any book by its name, and you can also move a book to the end of the row.

We need only four things from it:

| Code | What it does |
|---|---|
| `items[key]` | Finds the value by its key |
| `items[key] = value` | Saves the value. A **new** key goes to the end |
| `items.move_to_end(key)` | Moves the item to the end |
| `items.popitem(last=False)` | Removes the **first** item |

All four are fast: O(1).

**Be careful, the direction changes.** In our linked list, the newest item was at the front. In an `OrderedDict`, new items go to the **end**. So the first item is the oldest, and the last item is the newest:

![With an OrderedDict: reading A moves it to the end, popitem removes B, and D is added at the end](images/07-ordered-dict.png)

**File: [`ordered_dict_cache.py`](ordered_dict_cache.py)**

```python
from collections import OrderedDict

from cache import Cache


class OrderedDictCache(Cache):  # Realization
    def __init__(self, capacity: int) -> None:
        if capacity < 1:
            raise ValueError("Capacity must be at least 1")
        self.capacity = capacity
        self.items: OrderedDict[str, str] = OrderedDict()  # Oldest first, newest last

    def get(self, key: str) -> str | None:
        if key not in self.items:
            return None
        self.items.move_to_end(key)
        return self.items[key]

    def put(self, key: str, value: str) -> None:
        if key not in self.items and len(self.items) == self.capacity:
            self.items.popitem(last=False)
        self.items[key] = value
        self.items.move_to_end(key)

    def keys(self) -> list[str]:
        return list(reversed(self.items))
```

Read the methods like a story:

- **`get()`**: not here? Give `None`. Here? Move it to the end, because it is now the newest, and give its value.
- **`put()`**: is the key new, and is the cache full? Remove the first item, which is the oldest. Then save the value and move it to the end.
- **`keys()`**: turn the order around, so it shows the newest first, just like `LRUCache`.

**Three easy mistakes:**

1. **Writing `popitem()` without `last=False`.** That removes the last item, which is the **newest** one.
2. **Forgetting `move_to_end()` in `put()`.** When you change the value of an old key, `OrderedDict` keeps it in its old place. We must move it ourselves.
3. **Removing an item when the key is already here.** Changing a value needs no extra place, so nothing should be removed. That is why `put()` checks `key not in self.items` first.

### What replaced what?

| By hand | With `OrderedDict` |
|---|---|
| `Node` and `LinkedList` | Not needed |
| `self.nodes` and `self.order` | Only `self.items` |
| `order.remove(node)` and `order.add_first(key, value)` | `items.move_to_end(key)` |
| `order.remove_last()` and `del nodes[key]` | `items.popitem(last=False)` |

The idea did not change. `OrderedDict` also keeps a dictionary and a linked list inside. It just hides them from us.

### The class diagram

![LRUCache and OrderedDictCache both realize the Cache interface](images/08-two-caches.png)

**Why these arrows?**

- **OrderedDictCache to Cache is realization.** It keeps the same promise as `LRUCache`: `get()` and `put()`.
- **Why no arrow to `OrderedDict`?** It is a ready-made Python tool, like `dict` or `str`. We write it as an attribute inside the box.
- **Why not inherit from `OrderedDict`?** Then other code could write `cache["X"] = "Box"` and skip our `put()`. The cache could grow past its capacity. Keeping the `OrderedDict` inside our class is safer.

### Try it

In [`main.py`](main.py), change only the first line:

```python
from ordered_dict_cache import OrderedDictCache as LRUCache
```

Run it again. The output is exactly the same. This is why the `Cache` promise is useful: we changed how the cache works inside, and the rest of the code did not notice.

### Which one should you use?

- **In real work:** `OrderedDict`. It is shorter, and there are fewer places to make a mistake.
- **To remember the results of a function:** `functools.lru_cache`, which is even shorter.
- **In an interview:** ask if you may use `OrderedDict`. Many interviewers want to see the dictionary and the linked list built by hand, so be ready for both.

**Can a normal `dict` do it?** Almost. A normal `dict` also remembers the order in which keys were added, but it has no `move_to_end()`. You would have to remove the item and add it again. `OrderedDict` is made for moving items often.

## Three things to say in an interview

1. **Explain the pair early.** "A dictionary finds the item, and a linked list keeps the order. Together, both `get` and `put` are O(1)."
2. **Say why the list goes both ways.** "To take a node out, I need the one before it. With `prev`, I have it at once."
3. **Mention many threads.** If two threads change the list at the same moment, the links can break. A real cache uses a **lock**. We skipped it here to keep the code simple.

## Practice time

1. Add a `delete(key)` method to `LRUCache`. Remember that the item lives in **two** places.
2. Count how often `get()` finds an item and how often it does not. This tells you how useful the cache is.
3. Change the rule to **FIFO**: remove the item that was **added** first, even if it was used recently. What would you change?
4. Which arrow fits: a `ShopPage` is given a cache from outside, saves it in `self.cache`, and uses it for every request?

**Answer for 1:** find the node in the dictionary, call `self.order.remove(node)`, then delete the key from `self.nodes`. In `OrderedDictCache` there is only one place, so `del self.items[key]` is enough. In both, first decide what to do if the key is not there.

**Answer for 3:** very little. In `get()`, do not save the item again. In `put()`, when the key is already here, only change `node.value` and leave the node in its place. A better way is a new class, `FIFOCache`, that also keeps the `Cache` promise.

**Answer for 4:** association, because the page saves the cache but did not create it, and a cache is a helper, not a part of the page. It should point to `Cache`, not `LRUCache`, so that any cache will work.

Now close this page and try to draw the full picture from memory. The arrows you miss are the ones to revise.
