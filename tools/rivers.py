"""Where every river runs and how high its water stands. A river that boats can use is level with the sea for the first third, then rises so
gently that no reach is steeper than about one in seventy, all the way to its lake, its fork or the foot of a waterfall. Writes src/rivers.json,
which the game and tools/shape.py both read:  python3 tools/rivers.py"""
import json
import numpy as np
W = json.load(open('src/world-data.json')); R = [r['p'] for r in W['rivers']]
MOUTHS = {0: [[-531, -1533], [-543, -1515], [-537, -1497], [-519, -1482], [-501, -1473], [-483, -1455]], 3: [[-1653, 15], [-1655, 3], [-1665, -9], [-1677, -21], [-1700, -44]], 4: [[-372, 640], [-364, 650], [-357, 662], [-352, 681], [-350, 705]], 5: [[1911, 63], [1923, 51], [1945, 30]], 6: [[711, 327], [687, 351], [663, 375], [639, 399], [622, 418], [600, 440]]}
WIDE = 19; EAST, WEST = 4.0, 3.4                 # width of a river for ships; the two lowland lakes
lakes = [list(l) for l in W['lakes']]; lakes[2][4] = EAST; lakes[3][4] = WEST
rivers, nav = [None] * 9, [None] * 9
def lay(i, pts, top, flat=.35):
    """pts from the head down to the mouth; the surface rises from 0 to `top`"""
    p = np.array(pts, float)[:, :2]; q = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; s = q[-1] - q; lake = np.min([((p[:, 0] - l[0]) / l[2]) ** 2 + ((p[:, 1] - l[1]) / l[3]) ** 2 for l in lakes[2:]], axis=0) < 1.5; far = s[~lake].max(); t = np.clip((s / far - flat) / (1 - flat), 0, 1); y = top * t ** 1.4
    grade = np.max(-np.diff(y) / np.maximum(np.diff(q), 1e-6)) if len(y) > 1 else 0
    nav[i] = dict(w=WIDE, line=[[round(a, 1), round(b, 1), round(c, 3)] for (a, b), c in zip(p, y)]); print(i, 'boats go', int(q[-1]), 'm up, to', round(float(top), 1), 'm, steepest 1 in', int(1 / grade) if grade > 1e-6 else 'level')
    fresh = [k for k in range(len(y)) if y[k] > 0]
    return [nav[i]['line'][k] for k in range(min(len(y), len(fresh) + 1))] if fresh else []
sea = lambda i: [q[:2] for q in MOUTHS.get(i, [])]
for i, top in ((3, WEST), (5, EAST), (7, EAST), (8, EAST)): rivers[i] = dict(w=WIDE, p=lay(i, [q[:2] for q in R[i]] + sea(i), top))
a = R[6][0]; L = np.array(nav[5]['line']); fork = L[np.argmin(np.hypot(L[:, 0] - a[0], L[:, 1] - a[1]))]; rivers[6] = dict(w=WIDE, p=lay(6, [fork[:2].tolist()] + [q[:2] for q in R[6]] + sea(6), fork[2]))
head = max(k for k, q in enumerate(R[4]) if q[2] > 30); P = lay(4, [q[:2] for q in R[4][head:]] + sea(4), 8.0); a, b = np.array(R[4][head][:2]), np.array(R[4][head - 1][:2]); u = (b - a) / np.hypot(*(b - a))
brook = [q for q in R[4][:head] if np.hypot(q[0] - a[0], q[1] - a[1]) > 14]; y = R[4][head][2]
rivers[4] = dict(w=WIDE, p=P); falls = dict(w=7, p=brook + [[*(a + u * 11), y], [*(a + u * 9), y - 1], [*(a + u * 7.5), 14], [*(a + u * 6), 8.05]])
rivers[1] = W['rivers'][1]
for i in (0, 2):                                  # out of the mountains by a waterfall, and level from its foot
    foot = max(k for k, q in enumerate(R[i]) if q[2] > 7) + 1; lay(i, [q[:2] for q in R[i][foot:]] + sea(i), 0); q = R[i][foot]; rivers[i] = dict(w=W['rivers'][i]['w'], p=R[i][:foot] + [[q[0], q[1], .02]])
rivers.append(falls); json.dump(dict(lakes=lakes, rivers=rivers, nav=nav, head=[*map(float, a), *map(float, u), float(y)]), open('src/rivers.json', 'w'), separators=(',', ':'))
