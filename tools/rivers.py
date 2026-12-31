"""Where every river runs and how high its water stands, for the map in docs/reference/world-map.jpg. Rivers for ships start level with the
sea, then rise so gently that a longship can be rowed all the way: about 1 in 80 in the lowlands, 1 in 23 up to the two mountain lakes. Writes
src/rivers.json, which the game and tools/shape.py both read:  python3 tools/rivers.py"""
import json, sys
import numpy as np
sys.path.insert(0, 'tools'); from route import route
W = json.load(open('src/world-data.json')); R = [r['p'] for r in W['rivers']]; world = lambda r: [[float(x) * 4 - 2508, float(y) * 4 - 2508] for x, y in r]
MOUTHS = {0: [[-531, -1533], [-543, -1515], [-537, -1497], [-519, -1482], [-501, -1473], [-483, -1455]], 3: [[-1653, 15], [-1655, 3], [-1665, -9], [-1677, -21], [-1700, -44]], 4: [[-372, 640], [-364, 650], [-357, 662], [-352, 681], [-350, 705]], 5: [[1911, 63], [1923, 51], [1945, 30]], 6: [[711, 327], [687, 351], [663, 375], [639, 399], [622, 418], [600, 440]]}
WIDE = 19; EAST, WEST, HIGH, PASS = 4.0, 3.4, 40.0, 8.0     # width of a river for ships; the forest lake, the western pond, the mountain lakes, the pond on the pass
lakes = [list(l) for l in W['lakes']]; lakes[0][2:] = [118, 62, HIGH]; lakes[1][2:] = [100, 60, HIGH]; lakes[2][4] = EAST; lakes[3][4] = WEST; tarn = R[4][0][:2]; lakes.append([tarn[0], tarn[1], 38, 30, PASS])
rivers, nav = [], []
def lay(name, pts, top, flat=.35, curve=1.4, base=0., draw=True):
    """pts from the head down to the mouth; the surface rises from `base` to `top`"""
    p = np.array(pts, float)[:, :2]; q = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; w = np.linspace(0, q[-1], max(3, int(q[-1] / 11))); p = np.c_[np.interp(w, q, p[:, 0]), np.interp(w, q, p[:, 1])]
    for _ in range(5): p[1:-1] = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4             # no bend tighter than a long ship can take
    q = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; s = q[-1] - q; lake = np.min([((p[:, 0] - l[0]) / l[2]) ** 2 + ((p[:, 1] - l[1]) / l[3]) ** 2 for l in lakes if abs(l[4] - top) < .01] or [np.full(len(p), 9.)], axis=0) < 1.5
    far = s[~lake].max(); t = np.clip((s / far - flat) / (1 - flat), 0, 1); y = base + (top - base) * t ** curve; grade = np.max(-np.diff(y) / np.maximum(np.diff(q), 1e-6)); line = [[round(a, 1), round(b, 1), round(c, 3)] for (a, b), c in zip(p, y)]
    nav.append(dict(name=name, w=WIDE, line=line)); print(name.ljust(28), int(q[-1]), 'm, up to', round(float(top), 1), 'm, steepest 1 in', int(1 / grade) if grade > 1e-6 else 'level')
    wet = [k for k in range(len(y)) if y[k] > 0]
    if wet: rivers.append(dict(w=WIDE, p=line[:min(len(y), len(wet) + 1)]))
    return np.array(line)
old = lambda i: [q[:2] for q in R[i]] + [q[:2] for q in MOUTHS.get(i, [])]
lay('western river', old(3), WEST); south = lay('harbour river', old(4), PASS); near = lambda L, a: L[np.argmin(np.hypot(L[:, 0] - a[0], L[:, 1] - a[1]))]
lay('over the pass to the fjord', world(route((614, 402), (535, 396), PASS)[::-1]), PASS, .1, 1.1)
join = near(south, (-748, -424)); link = world(route((398, 548), (round((join[0] + 2508) / 4), round((join[1] + 2508) / 4)), float(join[2]), WEST)[::-1]); lay('mill link', [join[:2].tolist()] + link + [[-968, -308]], float(join[2]), 0, 1, WEST)
east = lay('forest river', old(5), EAST); fork = near(east, R[6][0]); lay('southern fork', [fork[:2].tolist()] + old(6), float(fork[2])); lay('eastern river', old(8), EAST)
lay("king's river", world(route((742, 440), (975, 435), EAST)[::-1]), EAST)
lay('western mountain river', world(route((222, 145), (415, 122), HIGH)[::-1]) , HIGH, .08, 1.05); lay('eastern mountain river', world(route((950, 120), (795, 157), HIGH)[::-1]), HIGH, .08, 1.05)
for i, name in ((0, 'western falls'), (2, 'eastern falls')):   # each mountain lake also spills over a waterfall; ships reach its foot from the sea
    foot = max(k for k, q in enumerate(R[i]) if q[2] > 7) + 1; lay(name, [q[:2] for q in R[i][foot:]] + [q[:2] for q in MOUTHS.get(i, [])], 0); y = HIGH; P = []
    for q in R[i][:foot]: y = min(y, q[2]); P.append([q[0], q[1], round(y, 2)]); y -= .03
    q = R[i][foot]; rivers.append(dict(w=W['rivers'][i]['w'], p=P + [[q[0], q[1], .02]]))
for r in rivers:                                  # the lake's own water covers a river that crosses it
    inside = [min(((q[0] - l[0]) / l[2]) ** 2 + ((q[1] - l[1]) / l[3]) ** 2 for l in lakes) < 1.0 for q in r['p']]; k = next((i for i, v in enumerate(inside) if not v), 0); r['p'] = r['p'][max(0, k - 1):]
rivers.insert(1, W['rivers'][1]); json.dump(dict(lakes=lakes, rivers=rivers, nav=nav), open('src/rivers.json', 'w'), separators=(',', ':'))
