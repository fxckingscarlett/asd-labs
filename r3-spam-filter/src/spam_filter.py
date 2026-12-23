import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from hash_table import HashTable
from hash_fns import fnv1a
from heap import MaxHeap


def tokenize(text):
    out = set()
    cur = bytearray()
    i = 0
    n = len(text)
    while i < n:
        b = text[i]
        nb = text[i + 1] if i + 1 < n else -1
        if 0x30 <= b <= 0x39 or 0x61 <= b <= 0x7A or 0x41 <= b <= 0x5A:
            cur.append(b + 0x20 if 0x41 <= b <= 0x5A else b)
            i += 1
            continue
        if b == 0xD0 and 0xB0 <= nb <= 0xBF:
            cur.extend((0xD0, nb)); i += 2; continue
        if b == 0xD1 and 0x80 <= nb <= 0x8F:
            cur.extend((0xD1, nb)); i += 2; continue
        if b == 0xD0 and 0x90 <= nb <= 0x9F:
            cur.extend((0xD0, nb + 0x20)); i += 2; continue
        if b == 0xD0 and 0xA0 <= nb <= 0xAF:
            cur.extend((0xD1, nb - 0x20)); i += 2; continue
        if b == 0xD0 and nb == 0x81:
            cur.extend((0xD1, 0x91)); i += 2; continue
        if b == 0xD1 and nb == 0x91:
            cur.extend((0xD1, 0x91)); i += 2; continue
        if cur:
            out.add(bytes(cur))
            cur.clear()
        i += 1
    if cur:
        out.add(bytes(cur))
    return sorted(out)


def dist(a, b):
    i = j = inter = 0
    while i < len(a) and j < len(b):
        if a[i] == b[j]:
            inter += 1; i += 1; j += 1
        elif a[i] < b[j]:
            i += 1
        else:
            j += 1
    return len(a) + len(b) - 2 * inter


class _Rand:
    def __init__(self):
        self.x = int.from_bytes(os.urandom(8), "little") | 1

    def next(self, n):
        self.x = (self.x * 6364136223846793005 + 1442695040888963407) & ((1 << 64) - 1)
        return (self.x >> 16) % n


def quickselect(arr, k, rng):
    if k <= 0:
        return []
    if k >= len(arr):
        return list(arr)
    a = list(arr)
    lo, hi = 0, len(a) - 1
    while lo < hi:
        p = lo + rng.next(hi - lo + 1)
        a[lo], a[p] = a[p], a[lo]
        pivot = a[lo]
        i, j = lo, hi
        while i < j:
            while i < j and a[j] > pivot:
                j -= 1
            if i < j:
                a[i] = a[j]; i += 1
            while i < j and a[i] <= pivot:
                i += 1
            if i < j:
                a[j] = a[i]; j -= 1
        a[i] = pivot
        if i == k - 1:
            break
        elif i > k - 1:
            hi = i - 1
        else:
            lo = i + 1
    return a[:k]


def vote(nb, line_to_label):
    counts = {}
    order = []
    for _, line_no in nb:
        lab = line_to_label[line_no]
        if lab not in counts:
            counts[lab] = 0
            order.append(lab)
        counts[lab] += 1
    best = order[0]
    best_c = counts[best]
    for lab in order:
        if counts[lab] > best_c:
            best = lab
            best_c = counts[lab]
    return best


def main():
    if len(sys.argv) != 5 or sys.argv[1] != "--method":
        sys.exit("usage: spam_filter.py --method sort|heap|select in.txt out.txt")
    method = sys.argv[2]
    in_path = sys.argv[3]
    out_path = sys.argv[4]

    with open(in_path, "rb") as f:
        raw = f.read().splitlines()
    lines = [ln.strip(b" \t\r") for ln in raw]

    k = None
    mode = 0
    train_rows = []
    train_labels = []
    train_line_nos = []
    query_rows = []
    errors = []
    header_err = None

    for idx, stripped in enumerate(lines, 1):
        if not stripped:
            continue
        if mode == 0:
            if stripped.startswith(b"K ") and stripped[2:].isdigit():
                k = int(stripped[2:])
                if k < 1:
                    header_err = f"ERROR {idx} bad_header"
                    break
                mode = 1
            else:
                header_err = f"ERROR {idx} bad_header"
                break
        elif mode == 1:
            if stripped == b"TRAIN":
                mode = 2
            else:
                header_err = f"ERROR {idx} bad_header"
                break
        elif mode == 2:
            if stripped == b"QUERY":
                mode = 3
                continue
            parts = stripped.split(b"||", 1)
            if len(parts) != 2:
                errors.append(f"ERROR {idx} bad_train_line")
                continue
            label = parts[0].strip(b" \t")
            if not label or b" " in label or b"\t" in label:
                errors.append(f"ERROR {idx} bad_train_line")
                continue
            train_labels.append(label)
            train_rows.append(tokenize(parts[1]))
            train_line_nos.append(idx)
        else:
            query_rows.append(tokenize(stripped))

    if header_err is None and mode < 2:
        header_err = f"ERROR {len(lines) + 1} bad_header"

    if header_err is not None:
        with open(out_path, "wb") as f:
            f.write((header_err + "\n").encode("utf-8"))
        return

    table = HashTable(fnv1a)
    nxt = [0]

    def encode(toks):
        ids = [] 
        for t in toks:
            v = table.find(t)
            if v is None:
                table.insert(t, nxt[0])
                ids.append(nxt[0])
                nxt[0] += 1
            else:
                ids.append(v)
        return sorted(set(ids))

    train_docs = [encode(t) for t in train_rows]
    query_docs = [encode(t) for t in query_rows]

    line_to_label = {train_line_nos[i]: train_labels[i] for i in range(len(train_labels))}

    out_lines = list(errors)
    rng = _Rand()
    for qi, q in enumerate(query_docs, 1):
        if not train_docs:
            out_lines.append(f"Q {qi} -")
            continue
        dists = [(dist(q, d), train_line_nos[ri]) for ri, d in enumerate(train_docs)]
        if method == "sort":
            nb = sorted(dists)[:k]
        elif method == "heap":
            h = MaxHeap(k)
            for d in dists:
                h.push(d)
            nb = h.result()
        elif method == "select":
            nb = sorted(quickselect(dists, k, rng))
        else:
            sys.exit("unknown method")
        lab = vote(nb, line_to_label)
        parts = [f"Q {qi} {lab.decode('utf-8', 'replace')}"]
        for d, line_no in nb:
            parts.append(f"{line_no}:{d}")
        out_lines.append(" ".join(parts))

    with open(out_path, "wb") as f:
        for line in out_lines:
            f.write(line.encode("utf-8") + b"\n")


if __name__ == "__main__":
    main()