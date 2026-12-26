"""A manually implemented double-ended queue using a doubly linked list."""


class DequeNode:
    """One node in the deque."""

    def __init__(self, value):
        self.value = value
        self.previous = None
        self.next = None


class Deque:
    """A double-ended queue with O(1) insertion and removal at both ends."""

    def __init__(self):
        self.front = None
        self.rear = None
        self.size = 0

    def append(self, value):
        """Add a value to the rear of the deque."""
        new_node = DequeNode(value)

        if self.rear is None:
            self.front = new_node
            self.rear = new_node
        else:
            new_node.previous = self.rear
            self.rear.next = new_node
            self.rear = new_node

        self.size += 1

    def appendleft(self, value):
        """Add a value to the front of the deque."""
        new_node = DequeNode(value)

        if self.front is None:
            self.front = new_node
            self.rear = new_node
        else:
            new_node.next = self.front
            self.front.previous = new_node
            self.front = new_node

        self.size += 1

    def pop(self):
        """Remove and return the value at the rear."""
        if self.is_empty():
            raise IndexError("pop from empty deque")

        value = self.rear.value
        self.rear = self.rear.previous

        if self.rear is None:
            self.front = None
        else:
            self.rear.next = None

        self.size -= 1
        return value

    def popleft(self):
        """Remove and return the value at the front."""
        if self.is_empty():
            raise IndexError("popleft from empty deque")

        value = self.front.value
        self.front = self.front.next

        if self.front is None:
            self.rear = None
        else:
            self.front.previous = None

        self.size -= 1
        return value

    def peek(self):
        """Return the front value without removing it."""
        if self.is_empty():
            raise IndexError("peek from empty deque")
        return self.front.value

    def peek_rear(self):
        """Return the rear value without removing it."""
        if self.is_empty():
            raise IndexError("peek_rear from empty deque")
        return self.rear.value

    def is_empty(self):
        """Return True when the deque has no values."""
        return self.size == 0

    def __len__(self):
        return self.size

    def __iter__(self):
        """Iterate from the front of the deque to the rear."""
        current_node = self.front

        while current_node is not None:
            yield current_node.value
            current_node = current_node.next
