class CustomSet:
    """Unordered set backed by a dynamic array, not a hash table."""
    def __init__(self, values=None):
        self.items = []
        for value in values or []: self.add(value)
    def add(self, value):
        if value not in self.items: self.items.append(value)
    def discard(self, value):
        if value in self.items: self.items.remove(value)
    def __contains__(self, value): return value in self.items
    def __iter__(self): return iter(self.items)
    def __len__(self): return len(self.items)
    def is_empty(self): return len(self.items) == 0
    def __eq__(self, other):
        try: return len(self) == len(other) and all(value in other for value in self.items)
        except TypeError: return False
