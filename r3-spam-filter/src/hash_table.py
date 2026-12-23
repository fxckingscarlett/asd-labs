from dict_iface import DictIface

EMPTY = 0
FULL = 1
TOMB = 2

class HashTable(DictIface):
    def __init__(self, hash_fn, initial_capacity=8, load_factor=0.5):
        self._hash = hash_fn
        self._cap = initial_capacity
        self._lf = load_factor
        self._mask = self._cap - 1
        self._keys = [None] * self._cap
        self._vals = [0] * self._cap
        self._state = [EMPTY] * self._cap
        self._size = 0
        self._used = 0

    def _probe_index(self, h, i):
        return (h + (i * (i + 1)) // 2) & self._mask

    def _find_slot(self, key, h):
        first_tomb = -1
        for i in range(self._cap):
            idx = self._probe_index(h, i)
            st = self._state[idx]
            if st == EMPTY:
                return (first_tomb if first_tomb != -1 else idx), False
            if st == TOMB:
                if first_tomb == -1:
                    first_tomb = idx
                continue
            if self._keys[idx] == key:
                return idx, True
        return first_tomb, False

    def _rehash(self, new_cap):
        old = list(zip(self._keys, self._vals, self._state))
        self._cap = new_cap
        self._mask = new_cap - 1
        self._keys = [None] * new_cap
        self._vals = [0] * new_cap
        self._state = [EMPTY] * new_cap
        self._size = 0
        self._used = 0
        for k, v, st in old:
            if st == FULL:
                self._insert_no_grow(k, v)

    def _insert_no_grow(self, key, value):
        h = self._hash(key)
        idx, found = self._find_slot(key, h)
        if found:
            self._vals[idx] = value
            return True
        self._keys[idx] = key
        self._vals[idx] = value
        self._state[idx] = FULL
        self._size += 1
        self._used += 1
        return False

    def insert(self, key, value):
        if self._used + 1 > self._cap * self._lf:
            self._rehash(self._cap * 2)
        return self._insert_no_grow(key, value)

    def find(self, key):
        h = self._hash(key)
        idx, found = self._find_slot(key, h)
        return self._vals[idx] if found else None

    def erase(self, key):
        h = self._hash(key)
        idx, found = self._find_slot(key, h)
        if not found:
            return False
        self._state[idx] = TOMB
        self._keys[idx] = None
        self._size -= 1
        return True

    def size(self):
        return self._size

    def iter_sorted(self):
        pairs = [(self._keys[i], self._vals[i]) for i in range(self._cap) if self._state[i] == FULL]
        pairs.sort(key=lambda kv: kv[0])
        for p in pairs:
            yield p