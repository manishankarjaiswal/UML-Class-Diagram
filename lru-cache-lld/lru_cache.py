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
