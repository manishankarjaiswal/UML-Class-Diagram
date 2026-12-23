class Node:
    def __init__(self, key: str, value: str) -> None:
        self.key = key
        self.value = value
        self.prev: Node | None = None  # Association: the neighbour before
        self.next: Node | None = None  # Association: the neighbour after
