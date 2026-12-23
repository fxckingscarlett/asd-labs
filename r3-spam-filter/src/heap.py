class MaxHeap:
    def __init__(self, k):
        self.k = k
        self.data = []

    def push(self, item):
        if len(self.data) < self.k:
            self.data.append(item)
            self._sift_up(len(self.data) - 1)
        elif item < self.data[0]:
            self.data[0] = item
            self._sift_down(0)

    def _sift_up(self, i):
        d = self.data
        while i > 0:
            p = (i - 1) // 2
            if d[i] > d[p]:
                d[i], d[p] = d[p], d[i]
                i = p
            else:
                break

    def _sift_down(self, i):
        d = self.data
        n = len(d)
        while True:
            l = 2 * i + 1
            r = 2 * i + 2
            m = i
            if l < n and d[l] > d[m]:
                m = l
            if r < n and d[r] > d[m]:
                m = r
            if m == i:
                break
            d[i], d[m] = d[m], d[i]
            i = m

    def result(self):
        return sorted(self.data)