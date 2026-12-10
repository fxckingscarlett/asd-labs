from dict_iface import DictIface

class _Node:
    __slots__ = ("key", "val", "left", "right", "h")
    def __init__(self, key, val):
        self.key = key
        self.val = val
        self.left = None
        self.right = None
        self.h = 1

def _h(n): return n.h if n else 0
def _upd(n): n.h = 1 + max(_h(n.left), _h(n.right))
def _bf(n): return _h(n.left) - _h(n.right)

def _rot_right(y):
    x = y.left
    t = x.right
    x.right = y
    y.left = t
    _upd(y); _upd(x)
    return x

def _rot_left(x):
    y = x.right
    t = y.left
    y.left = x
    x.right = t
    _upd(x); _upd(y)
    return y

def _balance(n):
    _upd(n)
    b = _bf(n)
    if b > 1:
        if _bf(n.left) < 0:
            n.left = _rot_left(n.left)
        return _rot_right(n)
    if b < -1:
        if _bf(n.right) > 0:
            n.right = _rot_right(n.right)
        return _rot_left(n)
    return n

class AVL(DictIface):
    def __init__(self):
        self._root = None
        self._size = 0

    def insert(self, key, value):
        if self._root is None:
            self._root = _Node(key, value)
            self._size = 1
            return False
        path = []
        cur = self._root
        while True:
            path.append(cur)
            if key == cur.key:
                cur.val = value
                return True
            elif key < cur.key:
                if cur.left is None:
                    cur.left = _Node(key, value)
                    self._size += 1
                    break
                cur = cur.left
            else:
                if cur.right is None:
                    cur.right = _Node(key, value)
                    self._size += 1
                    break
                cur = cur.right
        for i in range(len(path) - 1, -1, -1):
            n = path[i]
            new_sub = _balance(n)
            if i == 0:
                self._root = new_sub
            else:
                p = path[i - 1]
                if p.left is n:
                    p.left = new_sub
                else:
                    p.right = new_sub
        return False

    def find(self, key):
        cur = self._root
        while cur:
            if key == cur.key:
                return cur.val
            cur = cur.left if key < cur.key else cur.right
        return None

    def erase(self, key):
        if not self._root:
            return False
        path = []
        cur = self._root
        while cur and cur.key != key:
            path.append(cur)
            cur = cur.left if key < cur.key else cur.right
        if not cur:
            return False
        if cur.left and cur.right:
            path.append(cur)
            succ_par = cur
            succ = cur.right
            while succ.left:
                path.append(succ)
                succ_par = succ
                succ = succ.left
            cur.key, cur.val = succ.key, succ.val
            if succ_par.left is succ:
                succ_par.left = succ.right
            else:
                succ_par.right = succ.right
        else:
            child = cur.left if cur.left else cur.right
            if not path:
                self._root = child
            else:
                p = path[-1]
                if p.left is cur:
                    p.left = child
                else:
                    p.right = child
        self._size -= 1
        for i in range(len(path) - 1, -1, -1):
            n = path[i]
            new_sub = _balance(n)
            if i == 0:
                self._root = new_sub
            else:
                p = path[i - 1]
                if p.left is n:
                    p.left = new_sub
                else:
                    p.right = new_sub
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