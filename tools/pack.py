"""Packs the land for download, without losing anything: each height and cover value is stored as its difference from what its
neighbours predict, one plane at a time. Run after terrain.py:  python3 tools/pack.py  (reads and rewrites public/data/world.dat)"""
import gzip, sys
import numpy as np
P = 'public/data/world.dat'
b = gzip.decompress(open(P, 'rb').read())
if b[:4] == b'VSW2': sys.exit('already packed')
n = int((len(b) // 10) ** .5); h = np.frombuffer(b, '<i2', n * n).reshape(n, n).astype(np.int32); c = np.frombuffer(b, 'u1', n * n * 8, n * n * 2).reshape(2, n, n, 4).astype(np.int32)
def rest(x):
    r = x.copy(); r[1:, 1:] = x[1:, 1:] - (x[:-1, 1:] + x[1:, :-1] - x[:-1, :-1]); r[0, 1:] = x[0, 1:] - x[0, :-1]; r[1:, 0] = x[1:, 0] - x[:-1, 0]; return r
r = rest(h); z = ((r << 1) ^ (r >> 31)) & 0xffff
out = [b'VSW2', n.to_bytes(4, 'little'), (z & 255).astype('u1').tobytes(), (z >> 8).astype('u1').tobytes()]
for i in (0, 1):
    for k in range(4): out.append((rest(c[i, :, :, k]) & 255).astype('u1').tobytes())
q = gzip.compress(b''.join(out), 9, mtime=0); open(P, 'wb').write(q); print(len(b), 'bytes of land,', len(q), 'to download')
