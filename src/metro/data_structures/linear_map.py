"""A key/value collection that uses sequential search instead of hashing."""


class LinearMap:
    """Store key/value pairs in a list with O(n) lookup."""

    def __init__(self):
        self.entries = []

    def set(self, key, value):
        """Update an existing key or append a new key/value pair."""
        for index, (existing_key, _) in enumerate(self.entries):
            if existing_key == key:
                self.entries[index] = (key, value)
                return

        self.entries.append((key, value))

    def get(self, key, default=None):
        """Return the value for key, or default when key is absent."""
        for existing_key, value in self.entries:
            if existing_key == key:
                return value

        return default

    def contains(self, key):
        """Check whether the map contains a key."""
        for existing_key, _ in self.entries:
            if existing_key == key:
                return True

        return False

    def keys(self):
        """Return all keys in insertion order."""
        result = []

        for key, _ in self.entries:
            result.append(key)

        return result

    def values(self):
        """Return all values in insertion order."""
        result = []

        for _, value in self.entries:
            result.append(value)

        return result

    def items(self):
        """Return all key/value pairs in insertion order."""
        return list(self.entries)

    def __iter__(self):
        return iter(self.keys())

    def __contains__(self, key):
        return self.contains(key)

    def __getitem__(self, key):
        missing_value = object()
        value = self.get(key, missing_value)

        if value is missing_value:
            raise KeyError(key)

        return value

    def __setitem__(self, key, value):
        self.set(key, value)

    def __len__(self):
        return len(self.entries)

    def __eq__(self, other):
        """Compare keys and values without relying on dictionary storage."""
        try:
            if len(self) != len(other):
                return False

            for key, value in self.entries:
                if key not in other:
                    return False

                if other[key] != value:
                    return False

            return True
        except (TypeError, KeyError):
            return False
