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
for x, z, r in [(171, -1240, 60)]: keep = np.maximum(keep, near(x, z, r, 40))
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
# the old river to the sound went where King's Seat now stands: its bed is filled to the level of the ground beside it
o7 = [p[:2] + [0] for p in W['rivers'][7]['p'] if p[0] > 760]; D7 = np.full((n, n), 1e9)
for a in o7: D7 = np.minimum(D7, np.hypot(X - a[0], Z - a[1]))
m = (D7 > 46).astype(float); g = blur(h * m, 14) / np.maximum(blur(m, 14), 1e-3); fill = ss(70, 34, D7); h = h + (np.maximum(h, g) - h) * fill
# ---- 3. rivers lie in valleys: a level bed, low banks, then ground that opens out
V = json.load(open('src/rivers.json'))
def dist(P):  # nearest point of a polyline of [x, z, value]: distance and value
    D = np.full((n, n), 1e9); V = np.zeros((n, n))
    for a, c in zip(P[:-1], P[1:]):
        R = 170; i0, i1 = [int(np.clip((v + HALF) / CB, 0, n)) for v in (min(a[0], c[0]) - R, max(a[0], c[0]) + R)]; j0, j1 = [int(np.clip((v + HALF) / CB, 0, n)) for v in (min(a[1], c[1]) - R, max(a[1], c[1]) + R)]
        x, z = X[j0:j1, i0:i1], Z[j0:j1, i0:i1]; ux, uz = c[0] - a[0], c[1] - a[1]; t = np.clip(((x - a[0]) * ux + (z - a[1]) * uz) / (ux * ux + uz * uz + 1e-9), 0, 1); d = np.hypot(x - a[0] - ux * t, z - a[1] - uz * t); m = d < D[j0:j1, i0:i1]; D[j0:j1, i0:i1][m] = d[m]; V[j0:j1, i0:i1][m] = (a[2] + (c[2] - a[2]) * t)[m]
    return D, V
CAVES = [(420, -2110, 2.094, 28, 15), (1432, -388, 3.1416, 15, 11), (298, -316, 1.5708, 27, 14, 1)]
rough = np.clip(h0 - blur(h0, 9), -14, 18) * .8 + noise(34) * 10; noise2 = noise(90); wob = noise(26) * 5; cuts = []
for i, r in enumerate(V['rivers']):                # streams that fall from the mountains: narrow, shallow, lying on the land
    if r['w'] != 19: P = [p for p in r['p'] if i != 1 or p[1] <= -1290]; D, S = dist(P); hw = r['w'] * .5; d = np.maximum(0, D - hw + np.clip(wob, -2, 5) * ss(hw, hw + 25, D)); hi = ss(12, 30, S); cuts.append((D, d, S, S + .35 + (.16 + .22 * hi) * np.minimum(d, 26) + (.33 + .1 * noise2 + .72 * hi) * np.maximum(0, d - 26) + rough * hi * ss(10, 50, d), hw, 0))
for r in V['nav']:                                 # rivers for ships: deep, with shelving banks; a valley in the lowlands, a glen in the mountains
    D, S = dist(r['line']); hw = 7.5; d = np.maximum(0, D - hw - 2.5 + np.clip(wob, -2, 5) * ss(hw, hw + 25, D)); hi = ss(4, 14, S) * ('mountain' in r['name']); bank = S + .35 + (.16 + .22 * hi) * np.minimum(d, 26) + (.33 + .1 * noise2 + .72 * hi) * np.maximum(0, d - 26) + rough * hi * ss(10, 50, d); bank = np.where(d < 9, S - .5 + d * .17, bank); cuts.append((D, d, S, bank, hw, 1))
meres = []
for lx, lz, rx, rz, y in V['lakes']: hi = y > 20; q = np.hypot((X - lx) / rx, (Z - lz) / rz); d = (q - 1) * min(rx, rz) + noise(40) * min(9, rz * .16); meres.append((d, y, np.where(d < 9, y - .5 + d * .1, y + .4 + (.3 if hi else .13) * np.minimum(d, 40) + (1.15 if hi else .3 + .1 * noise2) * np.maximum(0, d - 40) + (rough * ss(12, 60, d) if hi else 0)), rx))
dry = np.min([m[0] for m in meres], axis=0) > 12        # a river has no banks where it crosses a lake
def carve(h, final):
    for d, y, bank, rx in meres: h = np.where(d < 190, np.minimum(h, bank), h); h = np.where((d > 0) & (d < 14), np.maximum(h, bank), h); h = np.where(d < 0, np.minimum(np.maximum(h, y - 7), np.maximum(y - 5, y - .6 + d * .12)), h)
    for D, d, S, bank, hw, ship in cuts:
        h = np.where(D < 160, h + (np.minimum(h, bank) - h) * (1 - keep), h)
        if ship: rise = dry & (S > .1) & (D < hw + 26) & (d > 3); h = np.where(rise, np.maximum(h, S + np.minimum(.6, (d - 3) * .17)), h)
        else: h = np.where(dry & (D > hw + 1) & (D < hw + 14) & (S > .1), np.maximum(h, S + .45), h)
    for D, d, S, bank, hw, ship in cuts:           # beds last, so no bank of one river lies across another
        if ship: h = np.where(D < hw + 4, np.minimum(h, np.maximum(S - 3.2, S - 3.2 + 2.9 * np.clip((D - 4.5) / 6.5, 0, 1) ** 1.5)), h)
        else: h = np.where(D < hw + 1, np.minimum(h, S - 1.25 + np.clip(D / hw, 0, 1.3) ** 3 * 1.05), h)
    return h
# ---- 4. Old Harbour: a round cove with a low shore, and the hill behind it as it was
q = np.hypot((X + 222) / 92, (Z - 676) / 66); cove = (q - 1) * 74 + noise(18) * 1.5 + noise(60) * 2.5; land = Z < 716
def harbour(h):
    d = np.maximum(0, cove); shelf = 1.2 + .035 * np.minimum(d, 20) + .072 * np.maximum(0, d - 20); town = ss(40, 0, np.hypot(np.maximum(0, np.abs(X + 226) - 118), np.maximum(0, 470 - Z))); w = ss(330, 150, d) * land; h = h + (np.minimum(h, shelf) - h) * w; h = h + (shelf - h) * town * land * (d > 0)   # the town climbs the hill no faster than a loaded cart can
    h = np.where((d < 17) & (Z < 640) & (d > 0), np.maximum(h, 1.05 + .02 * d), h); return np.where(cove < 0, np.minimum(h, np.maximum(-3.6, .9 + cove * .55)), h)
# ---- 5. King's Seat on its headland, Western Town on a wide level green
def towns(h):
    for x, z, rx, rz, y, e in [(964, -1156, 116, 106, 11.5, 140), (933, -1206, 42, 30, 13.2, 30), (-1128, -688, 112, 104, 9.6, 80), (-1128, -688, 60, 50, 9.6, 60)]:
        q = np.hypot((X - x) / rx, (Z - z) / rz); o = np.maximum(0, q - 1) * min(rx, rz) + noise(24) * 4 * ss(1, 1.4, q); h = h + (y + noise(30) * .35 - h) * ss(e, 0, o) * np.where((h > .8) | (o <= 0), 1, 0)
    return h
fair = np.maximum(h0, -4.5); ship = ss(-2, -3, blur(h0, .8)) * (1 - ss(92, 60, np.abs(X + 222)) * ss(80, 50, np.abs(Z - 690)))   # water deep enough for a longship stays that deep
sound = np.clip(blur((h0 < -1.8).astype(float), 1.2) * 1.7 - .1, 0, 1) * ss(-1020, -1090, Z)              # and the narrow sounds round the highlands stay wide enough for her
# ---- gentle country where people live: the land behind the landing, and a level place under every farm, camp and hamlet
k = near(-640, 590, 210, 150); h = np.where(h > 3, 3 + (h - 3) * (1 - .66 * k), h); k = near(150, 800, 120, 120); h = np.where(h > 3, 3 + (h - 3) * (1 - .5 * k), h)
HOMES = [(-724, 692, 40, 60, 5.0), (180, 820, 44, 60, 5.2), (460, 1072, 26, 50, 0), (-628, -1455, 28, 80, 4.2), (540, -316, 34, 50, 0), (1800, -806, 36, 55, 8.0), (1392, -160, 32, 60, 7), (-988, 1632, 26, 40, 0), (-960, 1652, 26, 40, 0), (-722, -232, 24, 34, 5.6), (-1100, -1820, 30, 44, 0), (2012, -348, 26, 40, 0), (-1048, -48, 44, 50, 0), (-848, -1100, 46, 50, 0)]
planes = []
for x, z, r, e, y in HOMES:
    m = np.hypot(X - x, Z - z) < r * 1.5; A = np.c_[X[m] - x, Z[m] - z, np.ones(m.sum())]; g = np.linalg.lstsq(A, h[m], rcond=None)[0]; f = min(1, .045 / max(1e-6, np.hypot(g[0], g[1]))); planes.append((x, z, r, e, g[0] * f, g[1] * f, y or g[2]))
def places(h):
    for x, z, r, e, a, b, y in planes: k = near(x, z, r, e); h = h + (np.where((h > .6) | (np.hypot(X - x, Z - z) < r * .6), np.maximum(1.2, y + a * (X - x) + b * (Z - z)), h) - h) * k
    return h
# ---- roads: an even grade along them, level across, and shoulders that run out into the land
def grade(h, last=False):
    for P in json.load(open('src/roads.json'))['roads']:
        q = np.array([p[:2] for p in P], float); L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; t = np.arange(0, L[-1] + 3, 4.); x, z = np.interp(t, L, q[:, 0]), np.interp(t, L, q[:, 1])
        for _ in range(12): x[1:-1] = (x[:-2] + 2 * x[1:-1] + x[2:]) / 4; z[1:-1] = (z[:-2] + 2 * z[1:-1] + z[2:]) / 4
        y = np.maximum(1.3, h[((z + HALF) / CB).astype(int), ((x + HALF) / CB).astype(int)]); fix = {i * (len(t) - 1): p[2] for i, p in ((0, P[0]), (1, P[-1])) if len(p) > 2}
        for i, v in fix.items(): y[i] = v
        for _ in range(500):
            y[1:-1] = (y[:-2] + 2 * y[1:-1] + y[2:]) / 4; g = np.diff(y); o = np.sign(g) * np.maximum(0, np.abs(g) - .085 * 4) * .5; y[:-1] += o; y[1:] -= o
            for i, v in fix.items(): y[i] = v
        D, Y = dist(np.c_[x, z, y]); k = ss(34, 6, D) * np.where(h > -.3, 1, 0); h = h + (Y - h) * k
        if last: C[1, :, :, 1] = np.maximum(C[1, :, :, 1], 150 * ss(5, 1.5, D)); C[0, :, :, 0] *= 1 - ss(15, 8, D)
    return h
kept = 1 - near(964, -1156, 122, 26); ship *= kept; sound *= kept
for step in range(3):
    h = grade(places(towns(harbour(carve(h, 0))))); h = settle(h, lim, 90); a = blur(h, 1.1); m = (1 - high) * (1 - keep); h = h + (a - h) * m
h = settle(h + (np.minimum(h, fair) - h) * ship, lim, 60); h = grade(places(harbour(carve(towns(h), 1)))); a = blur(h, .7); h = h + (a - h) * (1 - high) * (1 - keep) * ss(0, .8, np.abs(h)); h = grade(h, True); h = carve(h, 1); h = h + (np.minimum(h, -3.6) - h) * sound * (1 - keep)
# ---- the three caves each go into a crag of their own
def crag(h, x, z, a, L, H, sea=0):
    s, c = np.sin(a), np.cos(a); d = (X - x) * s + (Z - z) * c; r = np.abs((X - x) * c - (Z - z) * s); y = 0 if sea else float(h[int((z + HALF) / CB), int((x + HALF) / CB)]); side = ss(34, 15, r + noise(20) * 5) * ss(L + 44, L + 16, d)
    up = y + np.clip((d + 1) * 1.7, 0, (H + noise(12) * 4) * (1 - .45 * np.clip(r / 34, 0, 1) ** 2 - .3 * ss(L, L + 40, d))) * ss(L + 44, L + 12, d); h = np.where(d > -1, h + (np.maximum(h, up) - h) * side, h); front = ss(14 if sea else 27, 8 if sea else 15, r) * ss(-34 if sea else -40, -20 if sea else -24, d) * (d <= 1); return h + ((np.minimum(h, -3.4) if sea else y) - h) * front
for q in CAVES: h = crag(h, *q)
# ---- 6. bare rock where it is steep, grass where it no longer is; sand only low down by the sea
gz, gx = np.gradient(h, CB); s = np.hypot(gx, gz); low = 1 - high; C[0, :, :, 1] *= 1 - low * (1 - keep) * (1 - np.clip(s / .42, .22, 1)); C[0, :, :, 2] *= ss(5.5, 3, h); shore = ss(14, 6, np.abs(cove)) * land; C[0, :, :, 2] *= 1 - .6 * shore; sea = edt(h > 0) * CB; C[0, :, :, 2] = np.maximum(C[0, :, :, 2], 235 * ss(3, 1.6, h) * ss(52, 30, sea) * ss(.4, .25, s) * (1 - np.clip(C[0, :, :, 1] / 160, 0, 1)) * (1 - .6 * shore))
for x, z, r in [(-225, 560, 95), (964, -1156, 115), (-1128, -688, 115), (-724, 692, 34), (180, 820, 34), (-848, -1100, 46), (-1048, -48, 50), (-1548, -1290, 90), (-1100, -1820, 24), (1392, -160, 26), (2012, -348, 14), (540, -316, 20), (1800, -806, 18), (-628, -1455, 16), (-212, -284, 20), (1432, -376, 24), (412, -2100, 20), (1452, -1556, 18)]: C[0, :, :, 0] *= 1 - .92 * near(x, z, r, 45)
C[0, :, :, 0] = np.where(h < .8, 0, C[0, :, :, 0])
for c, k in ((0, 1), (0, 2), (1, 1), (1, 2)): C[c, :, :, k] *= 1 - ss(60, 40, D7)   # grass over the river that is gone
C[1, :, :, 2] = np.where(h < .3, 0, C[1, :, :, 2]); first = np.min([c[0] for c in cuts], axis=0)
for D, d, S, bank, hw, ship in cuts: m = D < 60; under = m & (h < S + .5); C[0, :, :, 0] = np.where(under, 0, C[0, :, :, 0]); C[1, :, :, 2] = np.where(m & (D <= first + .01), np.maximum(C[1, :, :, 2], 255 * ss(1.1, .1, h - S) * ss(.02, .1, S)), C[1, :, :, 2])
for d, y, bank, rx in meres: C[0, :, :, 0] = np.where((d < 60) & (h < y + .6), 0, C[0, :, :, 0]); C[1, :, :, 2] = np.where(d < 60, 255 * ss(1.1, .1, h - y), C[1, :, :, 2])
raw = np.round(np.clip(h / SY, -32000, 32000)).astype('<i2').tobytes() + np.clip(C, 0, 255).astype('u1').tobytes(); open('public/data/world.dat', 'wb').write(gzip.compress(raw, 1)); subprocess.run(['python3', 'tools/pack.py'], check=True)
land0, land1 = (h0 > .5).sum(), (h > .5).sum(); np.save('tools/work/shaped.npy', h.astype(np.float32)); print('land', land0, 'to', land1, '; low ground steeper than .8:', int(((s > .8) & (h > .5) & (Z > -1100) & (keep < .1)).sum()))
