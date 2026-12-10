import sys
import os
from hash_table import HashTable
from hash_fns import poly31
from bst import BST
from avl import AVL

def parse_int(tok):
    if not tok:
        return None
    neg = False
    if tok[0:1] == b"-":
        neg = True
        tok = tok[1:]
        if not tok:
            return None
    if not tok.isdigit():
        return None
    try:
        val = int(tok)
    except ValueError:
        return None
    if neg:
        val = -val
    if val < -9223372036854775808 or val > 9223372036854775807:
        return None
    return val

def valid_key(tok):
    if not (1 <= len(tok) <= 256):
        return False
    for b in tok:
        if b <= 0x20 or b == 0x7F:
            return False
    return True

def make_dict(impl):
    if impl == "hash":
        return HashTable(poly31)
    elif impl == "bst":
        return BST()
    elif impl == "tree":
        return AVL()
    raise ValueError("unknown impl")

def run(in_path, out_path, impl):
    d = make_dict(impl)
    with open(in_path, "rb") as fin, open(out_path, "wb") as fout:
        for raw in fin:
            line = raw.rstrip(b"\r\n")
            toks = line.split()
            if not toks:
                continue
            cmd = toks[0]
            if cmd == b"INSERT":
                if len(toks) != 3 or not valid_key(toks[1]):
                    fout.write(b"BAD\n")
                    continue
                val = parse_int(toks[2])
                if val is None:
                    fout.write(b"BAD\n")
                    continue
                res = d.insert(toks[1], val)
                fout.write(b"UPDATED\n" if res else b"NEW\n")
            elif cmd == b"FIND":
                if len(toks) != 2 or not valid_key(toks[1]):
                    fout.write(b"BAD\n")
                    continue
                v = d.find(toks[1])
                fout.write(b"NOT_FOUND\n" if v is None else str(v).encode() + b"\n")
            elif cmd == b"ERASE":
                if len(toks) != 2 or not valid_key(toks[1]):
                    fout.write(b"BAD\n")
                    continue
                res = d.erase(toks[1])
                fout.write(b"ERASED\n" if res else b"ABSENT\n")
            elif cmd == b"SIZE":
                if len(toks) != 1:
                    fout.write(b"BAD\n")
                    continue
                fout.write(str(d.size()).encode() + b"\n")
            elif cmd == b"DUMP":
                if len(toks) != 1:
                    fout.write(b"BAD\n")
                    continue
                pairs = list(d.iter_sorted())
                fout.write(b"DUMP " + str(len(pairs)).encode() + b"\n")
                for k, v in pairs:
                    fout.write(k + b" " + str(v).encode() + b"\n")
            else:
                fout.write(b"BAD\n")

def main():
    if len(sys.argv) != 5 or sys.argv[1] != "--impl":
        sys.exit("usage: main.py --impl hash|bst|tree input.txt output.txt")
    run(sys.argv[3], sys.argv[4], sys.argv[2])

if __name__ == "__main__":
    main()