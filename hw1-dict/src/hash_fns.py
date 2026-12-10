def poly31(key):
    h = 0
    for b in key:
        h = ((h * 31) + b) & 0xFFFFFFFF
    return h

def fnv1a(key):
    h = 14695981039346656037
    for b in key:
        h = h ^ b
        h = (h * 1099511628211) & 0xFFFFFFFFFFFFFFFF
    return h