class Node:
    def __init__(self, value):
        self.value, self.next = value, None


class LinkedList:
    def __init__(self):
        self.head = self.tail = None
        self.size = 0

    def append(self, value):
        node = Node(value)
        if self.tail is None:
            self.head = self.tail = node
        else:
            self.tail.next = node
            self.tail = node
        self.size += 1

    def prepend(self, value):
        node = Node(value)
        node.next = self.head
        self.head = node
        if self.tail is None:
            self.tail = node
        self.size += 1

    def remove(self, value):
        prev, cur = None, self.head
        while cur:
            if cur.value == value:
                if prev is None: self.head = cur.next
                else: prev.next = cur.next
                if cur is self.tail: self.tail = prev
                self.size -= 1
                return True
            prev, cur = cur, cur.next
        return False

    def contains(self, value):
        return any(item == value for item in self)

    def __iter__(self):
        cur = self.head
        while cur:
            yield cur.value
            cur = cur.next

    def __len__(self):
        return self.size

    def to_list(self):
        return list(iter(self))
