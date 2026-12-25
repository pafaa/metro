"""A singly linked list used by the metro graph."""


class Node:
    """One element in a singly linked list."""

    def __init__(self, value):
        self.value = value
        self.next = None


class LinkedList:
    """A linked list that keeps references to its first and last nodes."""

    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0

    def append(self, value):
        """Add a new value to the end of the list."""
        new_node = Node(value)

        if self.tail is None:
            self.head = new_node
            self.tail = new_node
        else:
            self.tail.next = new_node
            self.tail = new_node

        self.size += 1

    def prepend(self, value):
        """Add a new value to the beginning of the list."""
        new_node = Node(value)
        new_node.next = self.head
        self.head = new_node

        if self.tail is None:
            self.tail = new_node

        self.size += 1

    def remove(self, value):
        """Remove the first matching value and report whether it was found."""
        previous_node = None
        current_node = self.head

        while current_node is not None:
            if current_node.value == value:
                if previous_node is None:
                    self.head = current_node.next
                else:
                    previous_node.next = current_node.next

                if current_node is self.tail:
                    self.tail = previous_node

                self.size -= 1
                return True

            previous_node = current_node
            current_node = current_node.next

        return False

    def contains(self, value):
        """Check whether a value exists in the list."""
        for item in self:
            if item == value:
                return True

        return False

    def __iter__(self):
        current_node = self.head

        while current_node is not None:
            yield current_node.value
            current_node = current_node.next

    def __len__(self):
        return self.size

    def to_list(self):
        """Return the linked-list values as a regular Python list."""
        return list(iter(self))
