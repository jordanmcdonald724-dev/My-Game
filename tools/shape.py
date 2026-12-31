"""Shapes the land by hand after terrain.py: softens what erosion left jagged, opens valleys for the rivers, cuts the harbour cove and
lays the two inland towns on natural rises. Works on the unpacked land (tools/work/world.base.gz), then packs it. Run from the project:
python3 tools/shape.py"""
import gzip, json, re, subprocess
import numpy as np
from scipy.ndimage import gaussian_filter as blur, distance_transform_edt as edt
b = gzip.decompress(open('tools/work/world.base.gz', 'rb').read()); n = int((len(b) // 10) ** .5); W = json.load(open('src/world-data.json')); SY = W['sy'] / 100; CB = W['cell']; HALF = n * CB / 2
h = np.frombuffer(b, '<i2', n * n).reshape(n, n).astype(np.float64) * SY; C = np.frombuffer(b, 'u1', n * n * 8, n * n * 2).reshape(2, n, n, 4).astype(np.float64).copy(); h0 = h.copy()
X = np.arange(n) * CB - HALF; X, Z = np.meshgrid(X, X); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); near = lambda x, z, r, e: ss(r + e, r, np.hypot(X - x, Z - z))
rs = np.random.RandomState(5); noise = lambda s: (lambda q: q / np.abs(q).max())(blur(rs.randn(n, n), s / CB))
# ---- what must stay as it was drawn: caves, the falls, the mine terraces, the wide channels' banks close to them
keep = np.zeros((n, n)); 
for x, z, r in [(256, -1959, 50), (866, -970, 38), (-56, -1308, 55), (171, -1240, 60), (-60, -1908, 40), (262, -1923, 60)]: keep = np.maximum(keep, near(x, z, r, 40))
high = ss(-1080, -1330, Z) * ss(8, 60, h)                       # the Northern Highlands keep their crags
# ---- 1. take the comb out of the coasts and the straight edges out of the quarry island
wide = blur(h, 5.5); mid = blur(h, 3); small = blur(h, 1.4); quarry = np.maximum(near(-1810, 1160, 330, 90), 0)
soft = small * high + (mid * (1 - quarry) + blur(h, 7) * quarry) * (1 - high); rough = np.clip(blur(np.abs(h - mid), 4) / 1.2, 0, 1); soft = soft * (1 - rough * (1 - high) * .7) + wide * rough * (1 - high) * .7
h = h * keep + soft * (1 - keep)
# ---- 2. no slope steeper than the ground could hold; more is allowed on the high ground and beside the fjord
lim = .5 + .12 * ss(0, 1, noise(60)) ; lim = lim + (1.15 - lim) * high; lim = np.maximum(lim, .75 * near(413, -192, 40, 70)); lim = np.where(keep > .05, np.maximum(lim, 3 * keep), lim)
def settle(h, lim, it):
    for _ in range(it):
        d = np.zeros_like(h)
        for ax, s, q in ((0, 1, 1), (1, 1, 1)):
            g = np.diff(h, axis=ax); L = (np.minimum(lim[1:], lim[:-1]) if ax == 0 else np.minimum(lim[:, 1:], lim[:, :-1])) * CB; e = np.sign(g) * np.maximum(0, np.abs(g) - L) * .24
            if ax == 0: d[1:] -= e; d[:-1] += e
            else: d[:, 1:] -= e; d[:, :-1] += e
        h = h + d
    return h
h = settle(h, lim, 420)
# ---- 3. rivers lie in valleys: a level bed, low banks, then ground that opens out
src = open('src/world.js').read(); MOUTHS = {int(k): json.loads(v) for k, v in re.findall(r"(\d+): (\[\[[^\n]*?\]\])(?=, \d+:| \};)", src[src.index('const MOUTHS'):src.index('export const TIDAL')])}
def dist(P):  # nearest point of a polyline of [x, z, value]: distance and value
    D = np.full((n, n), 1e9); V = np.zeros((n, n))
    for a, c in zip(P[:-1], P[1:]):
        R = 170; i0, i1 = [int(np.clip((v + HALF) / CB, 0, n)) for v in (min(a[0], c[0]) - R, max(a[0], c[0]) + R)]; j0, j1 = [int(np.clip((v + HALF) / CB, 0, n)) for v in (min(a[1], c[1]) - R, max(a[1], c[1]) + R)]
        x, z = X[j0:j1, i0:i1], Z[j0:j1, i0:i1]; ux, uz = c[0] - a[0], c[1] - a[1]; t = np.clip(((x - a[0]) * ux + (z - a[1]) * uz) / (ux * ux + uz * uz + 1e-9), 0, 1); d = np.hypot(x - a[0] - ux * t, z - a[1] - uz * t); m = d < D[j0:j1, i0:i1]; D[j0:j1, i0:i1][m] = d[m]; V[j0:j1, i0:i1][m] = (a[2] + (c[2] - a[2]) * t)[m]
    return D, V
noise2 = noise(90); wob = noise(26) * 5; cuts = []
for i, r in enumerate(W['rivers']):
    P = [list(p) for p in r['p']]
    if i == 1: P = [p for p in P if p[1] <= -1290]
    else:
        k = len(P) - 1
        while k > 0 and P[k][2] < 3.4: k -= 1
        if k <= len(P) - 4: y = P[k][2]; P[k + 1][2] = y * .5; P = P[:k + 2] + [[p[0], p[1], .02 if q == 0 else -.6] for q, p in enumerate(P[k + 2:])] + [[p[0], p[1], -.6] for p in MOUTHS.get(i, [])]
    D, S = dist(P); hw = r['w'] * .5; tide = ss(.6, 0, S); d = np.maximum(0, D - hw - 2.5 * tide + np.clip(wob, -2, 5) * ss(hw, hw + 25, D)); surf = np.maximum(S, 0)
    bank = surf + .35 + .16 * np.minimum(d, 26) + (.33 + .1 * noise2) * np.maximum(0, d - 26); bank = np.where(d < 9 * tide, surf - .5 + d * .17, bank); cuts.append((D, d, surf, bank, hw, tide, S))
def carve(h, final):
    for D, d, surf, bank, hw, tide, S in cuts:
        k = 1 - keep; h = np.where(D < 160, h + (np.minimum(h, bank) - h) * k, h)
        rim = (D > hw + 1) & (D < hw + 14) & (tide < .5); h = np.where(rim, np.maximum(h, surf + .45), h)
        bed = np.where(tide > .5, -3.3, S - 1.25) + np.clip(D / (hw + 2.5 * tide), 0, 1.3) ** 3 * np.where(tide > .5, 2.6, 1.05); h = np.where(D < hw + 3.5 * tide + 1, np.minimum(h, bed), h)
    return h
# ---- 4. Old Harbour: a round cove with a low shore, and the hill behind it as it was
q = np.hypot((X + 222) / 92, (Z - 676) / 66); cove = (q - 1) * 74 + noise(18) * 1.5 + noise(60) * 2.5; land = Z < 716
def harbour(h):
    d = np.maximum(0, cove); shelf = 1.15 + .02 * np.minimum(d, 17) + .205 * np.maximum(0, d - 17); w = ss(185, 115, d) * land; h = h + (np.minimum(h, shelf) - h) * w
    h = np.where((d < 17) & (Z < 640) & (d > 0), np.maximum(h, 1.05 + .02 * d), h); return np.where(cove < 0, np.minimum(h, np.maximum(-3.6, .9 + cove * .55)), h)
# ---- 5. King's Seat on its headland, Western Town on a wide level green
def towns(h):
    for x, z, rx, rz, y, e in [(-142, -755, 43, 34, 9.4, 40), (-160, -697, 23, 16, 17.2, 24), (-1000, -620, 60, 56, 9.4, 75), (-237, 500, 15, 17, 22.5, 42)]:
        q = np.hypot((X - x) / rx, (Z - z) / rz); o = np.maximum(0, q - 1) * min(rx, rz) + noise(24) * 4 * ss(1, 1.4, q); h = h + (y + noise(30) * .35 - h) * ss(e, 0, o) * np.where((h > .8) | (o <= 0), 1, 0)
    return h
fair = np.maximum(h0, -4.5); ship = ss(-2, -3, blur(h0, .8)) * (1 - ss(92, 60, np.abs(X + 222)) * ss(80, 50, np.abs(Z - 690)))   # water deep enough for a longship stays that deep
sound = np.clip(blur((h0 < -1.8).astype(float), 1.2) * 1.7 - .1, 0, 1) * ss(-1020, -1090, Z)              # and the narrow sounds round the highlands stay wide enough for her
for step in range(3):
    h = towns(harbour(carve(h, 0))); h = settle(h, lim, 90); a = blur(h, 1.1); m = (1 - high) * (1 - keep); h = h + (a - h) * m
h = settle(h + (np.minimum(h, fair) - h) * ship, lim, 60); h = harbour(carve(towns(h), 1)); a = blur(h, .7); h = h + (a - h) * (1 - high) * (1 - keep) * ss(0, .8, np.abs(h)); h = carve(h, 1); h = h + (np.minimum(h, -3.6) - h) * sound * (1 - keep)
# ---- 6. bare rock where it is steep, grass where it no longer is; sand only low down by the sea
gz, gx = np.gradient(h, CB); s = np.hypot(gx, gz); low = 1 - high; C[0, :, :, 1] *= 1 - low * (1 - keep) * (1 - np.clip(s / .42, .22, 1)); C[0, :, :, 2] *= ss(5.5, 3, h); shore = ss(14, 6, np.abs(cove)) * land; C[0, :, :, 2] *= 1 - .6 * shore; sea = edt(h > 0) * CB; C[0, :, :, 2] = np.maximum(C[0, :, :, 2], 235 * ss(3, 1.6, h) * ss(52, 30, sea) * ss(.4, .25, s) * (1 - np.clip(C[0, :, :, 1] / 160, 0, 1)) * (1 - .6 * shore))
for x, z, r in [(-225, 560, 95), (-140, -735, 62), (-1000, -620, 60)]: C[0, :, :, 0] *= 1 - .92 * near(x, z, r, 45)
C[0, :, :, 0] = np.where(h < .8, 0, C[0, :, :, 0])
raw = np.round(np.clip(h / SY, -32000, 32000)).astype('<i2').tobytes() + np.clip(C, 0, 255).astype('u1').tobytes(); open('public/data/world.dat', 'wb').write(gzip.compress(raw, 1)); subprocess.run(['python3', 'tools/pack.py'], check=True)
land0, land1 = (h0 > .5).sum(), (h > .5).sum(); np.save('tools/work/shaped.npy', h.astype(np.float32)); print('land', land0, 'to', land1, '; low ground steeper than .8:', int(((s > .8) & (h > .5) & (Z > -1100) & (keep < .1)).sum()))
