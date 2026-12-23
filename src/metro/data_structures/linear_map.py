class LinearMap:
    """Sequential key/value collection. No hashing; lookup is O(n)."""
    def __init__(self): self.entries = []
    def set(self, key, value):
        for i, (old, _) in enumerate(self.entries):
            if old == key: self.entries[i] = (key, value); return
        self.entries.append((key, value))
    def get(self, key, default=None):
        for old, value in self.entries:
            if old == key: return value
        return default
    def contains(self, key): return any(old == key for old, _ in self.entries)
    def keys(self): return [key for key, _ in self.entries]
    def values(self): return [value for _, value in self.entries]
    def items(self): return list(self.entries)
    def __iter__(self): return iter(self.keys())
    def __contains__(self, key): return self.contains(key)
    def __getitem__(self, key):
        marker = object(); value = self.get(key, marker)
        if value is marker: raise KeyError(key)
        return value
    def __setitem__(self, key, value): self.set(key, value)
    def __len__(self): return len(self.entries)
    def __eq__(self, other):
        try: return len(self) == len(other) and all(k in other and other[k] == v for k, v in self.entries)
        except (TypeError, KeyError): return False
