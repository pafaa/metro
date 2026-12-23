from .linked_list import LinkedList


class Stack:
    """LIFO stack implemented using a linked list."""
    def __init__(self):
        self.items = LinkedList()

    def push(self, value):
        self.items.prepend(value)

    def pop(self):
        if len(self.items) == 0: raise IndexError("pop from empty stack")
        value = self.items.head.value
        self.items.remove(value)
        return value

    def is_empty(self):
        return len(self.items) == 0
