"""Finds a way for a river across the land: the cheapest line that keeps low and turns gently.  route((px,py), (px,py)) in map pixels"""
import gzip, json, heapq
import numpy as np
from scipy.ndimage import gaussian_filter as blur
n = 1254; h0 = blur(np.frombuffer(gzip.decompress(open('tools/work/world.base.gz', 'rb').read()), '<i2', n * n).reshape(n, n) * json.load(open('src/world-data.json'))['sy'] / 100, 2)
def route(a, b, top, base=0., via=(), stiff=9.):
    """from the sea (a) up to `top` metres (b): digging deep costs, so it winds along valleys"""
    P = [a, *via, b]; out = []; tot = sum(np.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]) for i in range(len(P) - 1)); run = 0
    for s, e in zip(P[:-1], P[1:]):
        L = np.hypot(e[0] - s[0], e[1] - s[1]); x0, x1 = int(min(s[0], e[0]) - 60), int(max(s[0], e[0]) + 60); y0, y1 = max(0, int(min(s[1], e[1]) - 60)), int(max(s[1], e[1]) + 60); W = x1 - x0; D = {}; Q = [(0., s, None)]; prev = {}
        while Q:
            c, p, q = heapq.heappop(Q)
            if p in D: continue
            D[p] = c; prev[p] = q
            if p == e: break
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1), (2, 1), (2, -1), (-2, 1), (-2, -1), (1, 2), (1, -2), (-1, 2), (-1, -2)):
                r = (p[0] + dx, p[1] + dy)
                if not (x0 <= r[0] < x1 and y0 <= r[1] < y1) or r in D: continue
                f = (run + L * (1 - min(1, np.hypot(e[0] - r[0], e[1] - r[1]) / L))) / tot; want = base + (top - base) * f; cut = max(0, h0[r[1], r[0]] - want); fill = max(0, want - 2 - h0[r[1], r[0]]); heapq.heappush(Q, (c + np.hypot(dx, dy) * (1 + (cut / stiff) ** 1.5 + fill / 2), r, p))
        seg = []; p = e
        while p: seg.append(p); p = prev[p]
        out += seg[::-1][1 if out else 0:]; run += L
    p = np.array(out, float)
    for _ in range(6): p[1:-1] = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4
    q = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; m = max(2, int(q[-1] / 3)); t = np.linspace(0, q[-1], m + 1); return np.c_[np.interp(t, q, p[:, 0]), np.interp(t, q, p[:, 1])]
if __name__ == '__main__':
    def show(name, r, top, base=0):
        L = np.hypot(*np.diff(r, axis=0).T).sum() * 4; g = [h0[int(y), int(x)] for x, y in r]; w = np.linspace(base, top, len(g)); print(name, int(L), 'm  1 in', int(L / abs(top - base)), 'deepest cut', int(max(np.array(g) - w)), 'ground', [int(v) for v in g[::max(1, len(g) // 14)]])
    for top in (30, 45): show('west lake from the ore channel', route((300, 212), (415, 122), top), top); show('west lake from the west coast', route((222, 145), (415, 122), top), top); show('east tarn from the NE sound', route((930, 215), (795, 157), top), top); show('east tarn from the NE coast', route((950, 120), (795, 157), top), top); show('east tarn, N coast', route((850, 95), (790, 155), top), top)
    show('forest lake', route((742, 440), (975, 435), 4), 4); show('tarn to fjord', route((612, 400), (535, 400), 8), 8); show('mill link', route((398, 548), (438, 526), 4.6, 3.4), 4.6, 3.4)
    print('lake', h0[120, 437], 'tarn', h0[158, 782])
