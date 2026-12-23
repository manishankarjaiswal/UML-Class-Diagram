# LRU Cache: Low-Level Design Made Simple

*A small, fast memory that forgets the oldest things first, built in four easy steps, with pictures and Python code.*

The [UML guide](../README.md) taught you the six arrows. This design is small, so it needs only **three** of them. That is normal: a good design uses only the arrows it needs. For every arrow, we ask the same question: **why this one?**

**In this folder:** read this page first. Then open the code files in this order:

| File | What is inside |
|---|---|
| [`node.py`](node.py) | `Node`, one saved item |
| [`linked_list.py`](linked_list.py) | `LinkedList`, which remembers the order |
| [`cache.py`](cache.py) | `Cache`, the promise every cache makes |
| [`lru_cache.py`](lru_cache.py) | `LRUCache`, which connects everything |
| [`main.py`](main.py) | A small example you can run |
| [`test_lru_cache.py`](test_lru_cache.py) | Small tests |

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

**File: [`linked_list.py`](linked_list.py)**

```python
from node import Node


class LinkedList:
    def __init__(self) -> None:
        self.head = Node("", "")  # Composition: two empty nodes mark the ends
        self.tail = Node("", "")
        self.head.next = self.tail
        self.tail.prev = self.head

    def add_first(self, key: str, value: str) -> Node:
        node = Node(key, value)  # Composition: created inside
        self._link_first(node)
        return node

    def remove(self, node: Node) -> None:
        if node.prev is None or node.next is None:
            raise ValueError("This node is not in the list")
        node.prev.next = node.next
        node.next.prev = node.prev
        node.prev = None
        node.next = None

    def move_to_first(self, node: Node) -> None:
        self.remove(node)
        self._link_first(node)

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

    def _link_first(self, node: Node) -> None:
        old_first = self.head.next
        node.prev = self.head
        node.next = old_first
        self.head.next = node
        old_first.prev = node
```

It looks long, but there are only two real moves. The other methods that change the order use them.

**Move 1: `remove()`** takes a node out. Its two neighbours now hold hands with each other:

![Removing C from the list: A and B now point to each other](images/03-remove.png)

**Move 2: `_link_first()`** puts a node right after `head`. The `_` at the start of the name means "only for use inside this class".

**Why the empty `head` and `tail` nodes?** Because of them, every real node always has a neighbour on both sides. Without them, we would need extra `if` checks for the first node, the last node and an empty list.

**Why these arrows?**

- **LinkedList to Node is composition.** The list creates its own nodes, and they have no meaning outside this cache.
- **Node to Node is association.** A node knows its neighbours, but does not own them. This arrow starts and ends at the same class, and that is allowed.
- **Why `0..1`?** A node that has been taken out has no neighbours. A node in the list has one on each side. `head` and `tail` have only one neighbour each, because they are the ends.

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
        self.order.move_to_first(node)
        return node.value

    def put(self, key: str, value: str) -> None:
        node = self.nodes.get(key)
        if node is not None:
            node.value = value
            self.order.move_to_first(node)
            return
        if len(self.nodes) == self.capacity:
            oldest = self.order.remove_last()
            del self.nodes[oldest.key]
        self.nodes[key] = self.order.add_first(key, value)

    def keys(self) -> list[str]:
        return self.order.keys()
```

Read the two main methods like a story:

- **`get()`**: find the node. Not here? Give `None`. Here? Move it to the front and give its value.
- **`put()`**: is the key already here? Change its value and move it to the front. Is it new? If the cache is full, remove the oldest item first. Then add the new one at the front.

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

## Python already has this

For real work, you do not need to write it yourself:

- `functools.lru_cache` remembers the results of a function.
- `collections.OrderedDict` is a dictionary that can also move an item to one end quickly.

In an interview, mention them, then build it by hand if you are asked to. The interviewer usually wants to see the dictionary and the linked list.

## Three things to say in an interview

1. **Explain the pair early.** "A dictionary finds the item, and a linked list keeps the order. Together, both `get` and `put` are O(1)."
2. **Say why the list goes both ways.** "To take a node out, I need the one before it. With `prev`, I have it at once."
3. **Mention many threads.** If two threads change the list at the same moment, the links can break. A real cache uses a **lock**. We skipped it here to keep the code simple.

## Practice time

1. Add a `delete(key)` method to `LRUCache`. Remember that the item lives in **two** places.
2. Count how often `get()` finds an item and how often it does not. This tells you how useful the cache is.
3. Change the rule to **FIFO**: remove the item that was **added** first, even if it was used recently. What would you change?
4. Which arrow fits: a `ShopPage` is given a cache from outside, saves it in `self.cache`, and uses it for every request?

**Answer for 1:** find the node in the dictionary, call `self.order.remove(node)`, then delete the key from `self.nodes`.

**Answer for 3:** very little. Do not call `move_to_first()` in `get()` or when `put()` changes an old item. A better way is a new class, `FIFOCache`, that also keeps the `Cache` promise.

**Answer for 4:** association, because the page saves the cache but did not create it, and a cache is a helper, not a part of the page. It should point to `Cache`, not `LRUCache`, so that any cache will work.

Now close this page and try to draw the full picture from memory. The arrows you miss are the ones to revise.
