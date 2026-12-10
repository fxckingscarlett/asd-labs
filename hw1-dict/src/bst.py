from dict_iface import DictIface

class _Node:
    __slots__ = ("key", "val", "left", "right")
    def __init__(self, key, val):
        self.key = key
        self.val = val
        self.left = None
        self.right = None

class BST(DictIface):
    def __init__(self):
        self._root = None
        self._size = 0

    def insert(self, key, value):
        if self._root is None:
            self._root = _Node(key, value)
            self._size = 1
            return False
        cur = self._root
        while True:
            if key == cur.key:
                cur.val = value
                return True
            elif key < cur.key:
                if cur.left is None:
                    cur.left = _Node(key, value)
                    self._size += 1
                    return False
                cur = cur.left
            else:
                if cur.right is None:
                    cur.right = _Node(key, value)
                    self._size += 1
                    return False
                cur = cur.right

    def find(self, key):
        cur = self._root
        while cur:
            if key == cur.key:
                return cur.val
            cur = cur.left if key < cur.key else cur.right
        return None

    def erase(self, key):
        parent = None
        cur = self._root
        while cur and cur.key != key:
            parent = cur
            cur = cur.left if key < cur.key else cur.right
        if not cur:
            return False
        if cur.left and cur.right:
            succ_par = cur
            succ = cur.right
            while succ.left:
                succ_par = succ
                succ = succ.left
            cur.key, cur.val = succ.key, succ.val
            if succ_par.left is succ:
                succ_par.left = succ.right
            else:
                succ_par.right = succ.right
        else:
            child = cur.left if cur.left else cur.right
            if parent is None:
                self._root = child
            elif parent.left is cur:
                parent.left = child
            else:
                parent.right = child
        self._size -= 1
        return True

    def size(self):
        return self._size

    def iter_sorted(self):
        stack = []
        cur = self._root
        while stack or cur:
            while cur:
                stack.append(cur)
                cur = cur.left
            cur = stack.pop()
            yield cur.key, cur.val
            cur = cur.right