"""Fits armour that came without a skeleton onto one of our people. The armour's own joints (measured once, below) are carried onto the
body's: each stretch of arm and leg is turned and scaled to match, and every point then bends with the nearest part of the body under it.
python tools/fit.py <work folder> man|woman  ->  fit_man.blend, fit_woman.blend  (thinned, painted, bound)"""
import bpy, sys
import numpy as np
from mathutils import Matrix
from mathutils.kdtree import KDTree
S, WHO = sys.argv[1:3]
SET = {'man': dict(src='armor.blend', body='knight1.blend', under=['k_mail', 'k_gloves', 'k_pants', 'k_shirt', 'k_base', 'k_plates'], scale=.72, arm=[(.25, .055, .57), (.62, .055, .26), (.90, -.05, .07), (1.075, -.122, -.119)], leg=None, torso=((0, .02, .57), (0, None, 1.586)), keep=16000, size=1024),
       'woman': dict(src='farmor.blend', body='girl.blend', under=['body1'], scale=2.12, arm=[(.085, .015, .665), (.175, .012, .59), (.255, -.02, .535), (.315, -.043, .485)], leg=[(.045, .002, .44), (.062, .03, .235), (.068, .041, .055), (.085, -.06, .008)], torso=((0, .012, .665), (0, None, 1.428)), keep=17000, size=1024)}[WHO]
bpy.ops.wm.open_mainfile(filepath=f"{S}/{SET['body']}"); rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); J = lambda n: np.array(rig.matrix_world @ rig.data.bones[n].head_local); under = [o for o in bpy.data.objects if o.name in SET['under']]
P, W = [], []
for o in under:
    names = {g.index: g.name for g in o.vertex_groups}
    for v in o.data.vertices: P.append(o.matrix_world @ v.co); W.append({names[g.group]: g.weight for g in v.groups if g.weight > .01 and names[g.group] in rig.data.bones})
kd = KDTree(len(P)); [kd.insert(p, i) for i, p in enumerate(P)]; kd.balance(); PA = np.array(P)
tz = J('spine_03')[2]; sl = PA[(np.abs(PA[:, 2] - tz) < .05) & (np.abs(PA[:, 0]) < .14)]; cy = (sl[:, 1].min() + sl[:, 1].max()) / 2; print('chest centre', cy)
with bpy.data.libraries.load(f"{S}/{SET['src']}") as (a, b): b.objects = [n for n in a.objects]
arm = [o for o in b.objects if o and o.type == 'MESH' and o.name != 'Icosphere']
for o in b.objects:
    if o: bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()
s = SET['scale']; c0, c1 = np.array(SET['torso'][0], float), np.array([0, cy, SET['torso'][1][2]]); ss = lambda t: (lambda q: q * q * (3 - 2 * q))(np.clip(t, 0, 1))
def rot(a, b): a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); v, c = np.cross(a, b), a @ b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
def chain(p, src, dst, girth): # p moved as part of a limb; returns the moved points for each stretch and how far along it they lie
    out = []
    for i in range(len(src) - 1):
        d, e = src[i + 1] - src[i], dst[i + 1] - dst[i]; L, M = np.linalg.norm(d), np.linalg.norm(e); R = rot(d, e); u = d / L; q = p - src[i]; t = q @ u; side = q - t[:, None] * u; out.append((dst[i] + (t * M / L)[:, None] * (e / M) + (side @ R.T) * girth, t / L))
    return out
def limb(p, src, dst, girth, soft):
    c = chain(p, src, dst, girth); r = c[0][0]
    for i in range(1, len(c)): k = ss((c[i][1] + soft) / (2 * soft))[:, None]; r = r * (1 - k) + c[i][0] * k
    return r, c[0][1]
total = sum(len(o.data.polygons) for o in arm)
for o in arm:
    mw = np.array(o.matrix_world); V = np.array([v.co for v in o.data.vertices]); V = V @ mw[:3, :3].T + mw[:3, 3]; o.parent = None; o.matrix_world = Matrix.Identity(4); sx = np.where(V[:, 0] < 0, -1., 1.); q = V.copy(); q[:, 0] = np.abs(q[:, 0]); T = (q - c0) * s + c1; T[:, 0] = q[:, 0] * s
    A = [np.array(a, float) for a in SET['arm']]; D = [J('upperarm_l'), J('lowerarm_l'), J('hand_l'), J('middle_03_l')]
    if WHO == 'woman': D[3] = J('middle_02_l')
    m, t = limb(q, A, D, s, .12); d0 = (A[1] - A[0]) / np.linalg.norm(A[1] - A[0]); reach = (q - A[0]) @ d0 / np.linalg.norm(A[1] - A[0]); low = q[:, 2] > A[0][2] - 1.25 * (q[:, 0] - A[0][0] * .75) - .13 / s * .72; k = ss((reach + .1) / .5) * low; k = np.where(q[:, 0] > A[0][0] * 1.75, np.maximum(k, ss((q[:, 0] - A[0][0] * 1.75) / (A[0][0] * .3))), k) if WHO == 'man' else np.where((q[:, 0] > A[0][0] * 1.35) & ((q[:, 2] > .47) | (q[:, 0] > .2)), 1., k * (q[:, 2] > .56)); r = T * (1 - k[:, None]) + m * k[:, None]
    if SET['leg'] is not None:
        G = [np.array(a, float) for a in SET['leg']]; H = [J('thigh_l'), J('calf_l'), J('foot_l'), J('ball_l')]; H[0] = H[0] * (1, 1, 1); m, t = limb(q, G, H, s, .10); k = ss((G[0][2] + .02 - q[:, 2]) / .07) * (q[:, 0] < .2); skirt = 'Cloth' in o.name; k = k * (ss((.335 - q[:, 2]) / .03) if skirt and False else 1); r = r * (1 - k[:, None]) + m * k[:, None]
    r[:, 0] *= sx
    for v, p in zip(o.data.vertices, r): v.co = p
    o.data.update(); n = len(o.data.polygons); ratio = min(1, SET['keep'] / total * (1.6 if n < 12000 else 1)); bpy.context.view_layer.objects.active = o; md = o.modifiers.new('thin', 'DECIMATE'); md.ratio = ratio; bpy.ops.object.modifier_apply(modifier='thin')
    o.vertex_groups.clear(); G_ = {}
    for v in o.data.vertices:
        acc = {}
        for co, i, d in kd.find_n(v.co, 6):
            if co.x * v.co.x < -1e-4 and abs(v.co.x) > .02: continue
            w = 1 / (d + .004) ** 2
            for g, x in W[i].items(): acc[g] = acc.get(g, 0) + w * x
        top = sorted(acc.items(), key=lambda z: -z[1])[:4]; z = sum(x for _, x in top) or 1
        for g, x in top: G_.setdefault(g, o.vertex_groups.new(name=g) if g not in o.vertex_groups else o.vertex_groups[g]).add([v.index], x / z, 'REPLACE')
    md = o.modifiers.new('a', 'ARMATURE'); md.object = rig; o.parent = rig; o.matrix_parent_inverse = rig.matrix_world.inverted(); print(o.name, n, '->', len(o.data.polygons), [round(float(x), 2) for x in (*r.min(0), *r.max(0))])
for i in bpy.data.images:
    if i.size[0] > SET['size']: i.scale(SET['size'], SET['size']); i.pack()
bpy.ops.wm.save_as_mainfile(filepath=f'{S}/fit_{WHO}.blend')
