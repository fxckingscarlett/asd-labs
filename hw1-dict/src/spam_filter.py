import sys
from hash_table import HashTable
from hash_fns import fnv1a
from heap import MaxHeap

def tokenize(text):
    out = []
    cur = bytearray()
    for b in text:
        if b > 0x20 and b != 0x7F:
            cur.append(b)
        else:
            if cur:
                out.append(bytes(cur).lower())
                cur.clear()
    if cur:
        out.append(bytes(cur).lower())
    return out

def dist(a, b):
    i = j = 0
    inter = 0
    while i < len(a) and j < len(b):
        if a[i] == b[j]:
            inter += 1
            i += 1
            j += 1
        elif a[i] < b[j]:
            i += 1
        else:
            j += 1
    return len(a) + len(b) - 2 * inter

def qselect(arr, k):
    if k <= 0: return []
    if k >= len(arr): return list(arr)
    a = list(arr)
    lo, hi = 0, len(a) - 1
    while lo < hi:
        p = lo + (hi - lo) // 2
        a[lo], a[p] = a[p], a[lo]
        pivot = a[lo]
        i, j = lo, hi
        while i < j:
            while i < j and a[j] > pivot: j -= 1
            if i < j: a[i] = a[j]; i += 1
            while i < j and a[i] <= pivot: i += 1
            if i < j: a[j] = a[i]; j -= 1
        a[i] = pivot
        if i == k - 1: break
        elif i > k - 1: hi = i - 1
        else: lo = i + 1
    return a[:k]

def main():
    if len(sys.argv) != 5 or sys.argv[1] != "--method":
        sys.exit("usage: spam_filter.py --method sort|heap|select in.txt out.txt")
    method = sys.argv[2]
    with open(sys.argv[3], "rb") as f:
        lines = f.read().split(b"\n")
    k = 1
    mode = 0
    train_rows = []
    train_labels = []
    query_rows = []
    for raw in lines:
        line = raw.strip()
        if not line: continue
        if line.startswith(b"K "):
            k = int(line[2:])
            continue
        if line == b"TRAIN":
            mode = 1
            continue
        if line == b"QUERY":
            mode = 2
            continue
        if mode == 1:
            if b"||" in line:
                lab, txt = line.split(b"||", 1)
                train_labels.append(lab.strip())
                train_rows.append(tokenize(txt))
        elif mode == 2:
            query_rows.append(tokenize(line))

    table = HashTable(fnv1a)
    nxt = 0
    def encode(toks):
        nonlocal nxt
        ids = []
        for t in toks:
            v = table.find(t)
            if v is None:
                table.insert(t, nxt)
                ids.append(nxt)
                nxt += 1
            else:
                ids.append(v)
        return sorted(set(ids))
    train_docs = [encode(t) for t in train_rows]
    query_docs = [encode(t) for t in query_rows]

    out_lines = []
    for qi, q in enumerate(query_docs, 1):
        dists = [(dist(q, d), ri + 1) for ri, d in enumerate(train_docs)]
        if method == "sort":
            nb = sorted(dists)[:k]
        elif method == "heap":
            h = MaxHeap(k)
            for d in dists: h.push(d)
            nb = h.result()
        elif method == "select":
            nb = sorted(qselect(dists, k))
        else:
            sys.exit("unknown method")
        votes = {}
        for _, ri in nb:
            lab = train_labels[ri - 1]
            votes[lab] = votes.get(lab, 0) + 1
        best = max(votes.items(), key=lambda kv: (kv[1], -train_labels.index(kv[0])))
        label = best[0]
        parts = [b"Q", str(qi).encode(), label]
        for d, ri in nb:
            parts.append(str(ri).encode() + b":" + str(d).encode())
        out_lines.append(b" ".join(parts))

    with open(sys.argv[4], "wb") as f:
        for line in out_lines:
            f.write(line + b"\n")

if __name__ == "__main__":
    main()