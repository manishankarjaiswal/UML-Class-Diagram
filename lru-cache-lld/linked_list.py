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
