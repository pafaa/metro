class StackNode:
    """A single node stored by the stack."""

    def __init__(self, value):
        self.value = value
        self.next = None


class Stack:
    """A manually implemented LIFO stack using a singly linked chain.

    push, pop and peek take O(1) time. No Python list or built-in
    stack operation is used to store stack elements.
    """

    def __init__(self):
        self.top = None
        self.size = 0

    def push(self, value):
        """Add a value to the top of the stack."""
        node = StackNode(value)
        node.next = self.top
        self.top = node
        self.size += 1

    def pop(self):
        """Remove and return the top value."""
        if self.is_empty():
            raise IndexError("pop from empty stack")

        value = self.top.value
        self.top = self.top.next
        self.size -= 1
        return value

    def peek(self):
        """Return the top value without removing it."""
        if self.is_empty():
            raise IndexError("peek from empty stack")
        return self.top.value

    def is_empty(self):
        """Return True when the stack has no elements."""
        return self.top is None

    def __len__(self):
        return self.size
