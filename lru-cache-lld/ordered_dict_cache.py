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
