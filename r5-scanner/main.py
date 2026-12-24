#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import time
from collections import deque


class ParseError(Exception):
    def __init__(self, line_no, code):
        self.line_no = line_no
        self.code = code
        super().__init__(f"ERROR {line_no} {code}")


def parse_input(raw: bytes):
    if raw.startswith(b'\xef\xbb\xbf'):
        raw = raw[3:]
    n = len(raw)
    pos = 0
    line_no = 0
    signatures = []
    header_seen = False

    def read_line(p):
        nl = raw.find(b'\n', p)
        if nl == -1:
            return raw[p:], n
        return raw[p:nl], nl + 1

    def strip_cr(b):
        return b[:-1] if b.endswith(b'\r') else b

    while pos < n:
        line_no += 1
        line, pos = read_line(pos)
        line = strip_cr(line)
        if line.strip(b' \t') == b'':
            continue
        if line.strip(b' \t') == b'SIGNATURES':
            header_seen = True
            break
        else:
            raise ParseError(line_no, "bad_header")

    if not header_seen:
        raise ParseError(line_no + 1, "bad_header")

    while True:
        if pos >= n:
            raise ParseError(line_no + 1, "bad_header")
        line_no += 1
        line, pos = read_line(pos)
        line = strip_cr(line)

        if line.strip(b' \t') == b'':
            continue
        if line == b'DATA':
            data = raw[pos:] if pos < n else b''
            return signatures, data
        signatures.append(line)


def naive_search(sig: bytes, data: bytes):
    m = len(sig)
    n = len(data)
    if m == 0:
        return 0, -1
    count = 0
    first = -1
    i = 0
    limit = n - m
    while i <= limit:
        j = 0
        while j < m and data[i + j] == sig[j]:
            j += 1
        if j == m:
            if first == -1:
                first = i
            count += 1
        i += 1
    return count, first


def run_naive(signatures, data):
    return [naive_search(sig, data) for sig in signatures]


class AhoCorasick:
    __slots__ = ("goto", "fail", "out", "depth", "_sig_len")

    def __init__(self):
        self.goto = [{}]
        self.fail = [0]
        self.out = [[]]
        self.depth = [0]
        self._sig_len = []

    def add(self, pattern: bytes, idx: int):
        v = 0
        for ch in pattern:
            nxt = self.goto[v].get(ch)
            if nxt is None:
                nxt = len(self.goto)
                self.goto[v][ch] = nxt
                self.goto.append({})
                self.fail.append(0)
                self.out.append([])
                self.depth.append(self.depth[v] + 1)
            v = nxt
        self.out[v].append(idx)

    def build(self):
        q = deque()
        for u in self.goto[0].values():
            self.fail[u] = 0
            q.append(u)

        while q:
            v = q.popleft()
            f = self.fail[v]
            if self.out[f]:
                self.out[v].extend(self.out[f])

            for ch, u in self.goto[v].items():
                f = self.fail[v]
                while f != 0 and ch not in self.goto[f]:
                    f = self.fail[f]
                if ch in self.goto[f] and self.goto[f][ch] != u:
                    self.fail[u] = self.goto[f][ch]
                else:
                    self.fail[u] = 0
                q.append(u)

    def search(self, data: bytes):
        max_idx = -1
        for lst in self.out:
            for i in lst:
                if i > max_idx:
                    max_idx = i
        counts = [0] * (max_idx + 1)
        firsts = [-1] * (max_idx + 1)

        v = 0
        goto = self.goto
        fail = self.fail
        out = self.out
        sig_len = self._sig_len

        for pos, ch in enumerate(data):
            while v != 0 and ch not in goto[v]:
                v = fail[v]
            nxt = goto[v].get(ch)
            v = nxt if nxt is not None else 0

            if out[v]:
                for pat_idx in out[v]:
                    counts[pat_idx] += 1
                    if firsts[pat_idx] == -1:
                        firsts[pat_idx] = pos - sig_len[pat_idx] + 1
        return counts, firsts


def run_ac(signatures, data):
    ac = AhoCorasick()
    for i, sig in enumerate(signatures):
        ac.add(sig, i)
    ac._sig_len = [len(s) for s in signatures]
    ac.build()
    return ac.search(data)


def main(argv):
    bench = False
    method = None
    in_path = None
    out_path = None

    args = argv[1:]
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--bench":
            bench = True
            i += 1
        elif a == "--method":
            method = args[i + 1] if i + 1 < len(args) else None
            i += 2
        elif a.startswith("--method="):
            method = a.split("=", 1)[1]
            i += 1
        elif a == "--in":
            in_path = args[i + 1] if i + 1 < len(args) else None
            i += 2
        elif a.startswith("--in="):
            in_path = a.split("=", 1)[1]
            i += 1
        elif a == "--out":
            out_path = args[i + 1] if i + 1 < len(args) else None
            i += 2
        elif a.startswith("--out="):
            out_path = a.split("=", 1)[1]
            i += 1
        else:
            if in_path is None:
                in_path = a
            elif out_path is None:
                out_path = a
            i += 1

    if method == "sort":
        method = "ac"

    if method not in ("naive", "ac") or in_path is None or out_path is None:
        sys.stdout.write("ERROR 1 bad_header\n")
        return 1

    with open(in_path, "rb") as f:
        raw = f.read()

    try:
        signatures, data = parse_input(raw)
    except ParseError as e:
        with open(out_path, "wb") as f:
            f.write(f"ERROR {e.line_no} {e.code}\n".encode("ascii"))
        return 0

    t0 = time.perf_counter()
    if method == "naive":
        results = run_naive(signatures, data)
    else:
        counts, firsts = run_ac(signatures, data)
        results = list(zip(counts, firsts))
    t_search = time.perf_counter() - t0

    with open(out_path, "wb") as f:
        for count, first in results:
            f.write(f"{count} {first}\n".encode("ascii"))

    if bench:
        sys.stderr.write(
            f"method={method} search={t_search:.6f}s "
            f"sigs={len(signatures)} data_len={len(data)}\n"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))