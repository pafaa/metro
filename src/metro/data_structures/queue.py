class Queue:
    """Circular-array FIFO queue; enqueue/dequeue are O(1) amortized."""
    def __init__(self, capacity=8):
        self.items = [None] * max(2, capacity)
        self.front = 0
        self.size = 0

    def _grow(self):
        old = self.items
        self.items = [None] * (len(old) * 2)
        for i in range(self.size):
            self.items[i] = old[(self.front + i) % len(old)]
        self.front = 0

    def enqueue(self, value):
        if self.size == len(self.items): self._grow()
        rear = (self.front + self.size) % len(self.items)
        self.items[rear] = value
        self.size += 1

    def dequeue(self):
        if self.is_empty(): raise IndexError("dequeue from empty queue")
        value = self.items[self.front]
        self.items[self.front] = None
        self.front = (self.front + 1) % len(self.items)
        self.size -= 1
        return value

    def is_empty(self):
        return self.size == 0
