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
