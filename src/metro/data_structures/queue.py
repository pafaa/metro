"""A circular-array FIFO queue used by breadth-first search."""


class Queue:
    """A queue with amortized O(1) enqueue and dequeue operations."""

    def __init__(self, capacity=8):
        initial_capacity = max(2, capacity)
        self.items = [None] * initial_capacity
        self.front = 0
        self.size = 0

    def _grow(self):
        """Double the storage capacity while preserving queue order."""
        old_items = self.items
        new_capacity = len(old_items) * 2
        self.items = [None] * new_capacity

        for index in range(self.size):
            old_index = (self.front + index) % len(old_items)
            self.items[index] = old_items[old_index]

        self.front = 0

    def enqueue(self, value):
        """Add a value to the back of the queue."""
        if self.size == len(self.items):
            self._grow()

        rear_index = (self.front + self.size) % len(self.items)
        self.items[rear_index] = value
        self.size += 1

    def dequeue(self):
        """Remove and return the value at the front of the queue."""
        if self.is_empty():
            raise IndexError("dequeue from empty queue")

        value = self.items[self.front]
        self.items[self.front] = None

        self.front = (self.front + 1) % len(self.items)
        self.size -= 1

        return value

    def is_empty(self):
        """Return True when the queue has no values."""
        return self.size == 0
