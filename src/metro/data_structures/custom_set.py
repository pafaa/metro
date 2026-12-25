"""A simple set implementation backed by a dynamic array.

This class deliberately uses sequential lookup instead of a hash table.
"""


class CustomSet:
    """Store unique values in a list without using hashing."""

    def __init__(self, values=None):
        self.items = []

        if values is None:
            return

        for value in values:
            self.add(value)

    def add(self, value):
        """Add a value if it is not already present."""
        if value not in self.items:
            self.items.append(value)

    def discard(self, value):
        """Remove a value if it exists; do nothing otherwise."""
        if value in self.items:
            self.items.remove(value)

    def __contains__(self, value):
        return value in self.items

    def __iter__(self):
        return iter(self.items)

    def __len__(self):
        return len(self.items)

    def is_empty(self):
        """Return True when the set contains no values."""
        return len(self.items) == 0

    def __eq__(self, other):
        """Compare two collections by their values."""
        try:
            if len(self) != len(other):
                return False

            for value in self.items:
                if value not in other:
                    return False

            return True
        except TypeError:
            return False
