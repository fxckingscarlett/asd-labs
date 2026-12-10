
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from hash_table import HashTable
from hash_fns import poly31
from bst import BST
from avl import AVL
import time

def keys(n, seed):
    # простой генератор, чтобы не тащить random (в задании сказано только sys/os)
    out = []
    x = seed
    for _ in range(n):
        x = (x * 1103515245 + 12345) & 0x7FFFFFFF
        out.append(("k" + str(x)).encode())
    return out

def run(impl_factory, ks):
    times = []
    for _ in range(3):
        d = impl_factory()
        t0 = time.perf_counter()
        for i, k in enumerate(ks): d.insert(k, i)
        for k in ks: d.find(k)
        t1 = time.perf_counter()
        times.append(t1 - t0)
    return sorted(times)[len(times)//2]

def main():
    for mode in ("random", "sorted"):
        for n in (1000, 3000, 10000, 30000):
            ks = keys(n, 52751)
            if mode == "sorted": ks.sort()
            for name, f in (("hash", lambda: HashTable(poly31)), ("bst", BST), ("avl", AVL)):
                t = run(f, ks)
                print(f"{mode},{n},{name},{t:.6f}")

if __name__ == "__main__":
    main()