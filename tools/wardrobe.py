"""Tailors the owner's Viking wardrobe (made for the ranger) to our man and our woman, and cuts a mail shirt and a leather jerkin out of it.
bpy's python: tools/wardrobe.py man|woman|ranger <knight1.blend|girl.blend|ranger.glb> <Viking_Wardrobe.blend> <Viking_Expansion.blend> <out.glb>
Each garment is moved bone by bone: along the trunk by height, along arms and legs by their joints. Materials are only names: D1 D2 D3 dyed cloth,
LN linen, LW LD LJ leathers, TW woven band, M metal, F fittings, FD FW fur, ML mail. src/wardrobe.js gives them their looks."""
import bpy, bmesh, sys, math, os
import numpy as np
from mathutils import Vector, Matrix
WHO, BODY, W1, W2, OUT = sys.argv[1:6]; MAN, HERS = WHO == 'man', WHO == 'ranger'  # the ranger is who it was all made for: nothing has to move
(bpy.ops.wm.open_mainfile(filepath=BODY, use_scripts=False, load_ui=False) if not HERS else (bpy.ops.wm.read_factory_settings(use_empty=True), bpy.ops.import_scene.gltf(filepath=BODY))); sc = bpy.context.scene; D = bpy.data
rig = next(o for o in D.objects if o.type == 'ARMATURE'); rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
J = lambda n: np.array(rig.matrix_world @ rig.data.bones[n].head_local)
UNDER = ['k_mail', 'k_gloves', 'k_pants', 'k_shirt', 'k_base'] if MAN else ['r_body'] if HERS else ['body1']
def read(o): mw = np.array(o.matrix_world); V = np.array([v.co for v in o.data.vertices]); V = V @ mw[:3, :3].T + mw[:3, 3]; nm = {g.index: g.name for g in o.vertex_groups}; return V, [{nm[g.group]: g.weight for g in v.groups if g.weight > .005} for v in o.data.vertices]
BV, BW = [], []
for n in UNDER: v, w = read(D.objects[n]); BV.append(v); BW += w
BV = np.vstack(BV)
ARMY = ('upperarm', 'lowerarm', 'hand', 'index', 'middle', 'ring', 'pinky', 'thumb', 'twist_01_l', 'wrist'); LEGY = ('thigh', 'calf', 'foot', 'ball')
part = lambda w: (sum(x for g, x in w.items() if g.startswith(ARMY)), sum(x for g, x in w.items() if g.startswith(LEGY)))
BP = np.array([part(w) for w in BW])
# ---- the wardrobe, as it was made
had = set(D.objects)
for f in (W1, W2):
    with D.libraries.load(f) as (a, b): b.objects = list(a.objects)
src = [o for o in D.objects if o not in had]; [sc.collection.objects.link(o) for o in src if o.name not in sc.collection.objects]; sr = next(o for o in src if o.type == 'ARMATURE'); sr.data.pose_position = 'REST'; bpy.context.view_layer.update()
SJ = lambda n: np.array(sr.matrix_world @ sr.data.bones[n].head_local)
N = {'spine': 'pelvis', 'spine.001': 'spine_01', 'spine.002': 'spine_02', 'spine.003': 'spine_03', 'Neck': 'neck_01', 'Neck.001': 'neck_01', 'Head': 'head'}
for A, s in (('L', 'l'), ('R', 'r')): N.update({f'shoulder.{A}': f'clavicle_{s}', f'upper_arm.{A}': f'upperarm_{s}', f'forearm.{A}': f'lowerarm_{s}', f'hand.{A}': f'hand_{s}', f'thigh.{A}': f'thigh_{s}', f'shin.{A}': f'calf_{s}', f'foot.{A}': f'foot_{s}', f'toe.{A}': f'ball_{s}', f'heel.02.{A}': f'foot_{s}'})
if not MAN and not HERS: N.update({'spine.001': 'spine_02', 'spine.002': 'spine_04', 'spine.003': 'spine_05'})
for b in sr.data.bones:
    if b.name not in N:
        p = b
        while p and p.name not in N: p = p.parent
        N[b.name] = N[p.name] if p else 'pelvis'
T = dict(tunic='01_Coastal_Settler_Tunic', hose='01_Coastal_Settler_Trousers', boots='01_Coastal_Settler_Boots_and_Legwraps', belt='01_Coastal_Settler_Belt_and_Pouches', strap='01_Coastal_Settler_Crossbody_Satchel_Strap', lamel='02_Hird_Guard_Lamellar_Cuirass', pauld='02_Hird_Guard_Layered_Shoulder_Guards', brace='02_Hird_Guard_Leather_Bracers', coat='03_Frostland_Scout_Fitted_Winter_Coat', mantle='03_Frostland_Scout_Fur_Mantle_and_Back_Cloak', furboots='03_Frostland_Scout_Footwear', apron='04_Forge_Artisan_Scorched_Leather_Apron', workboots='04_Forge_Artisan_Footwear', gown='05_Jarls_Household_Linen_Underdress', over='05_Jarls_Household_Wool_Overdress_and_Brooches')
KEEP = dict(tunic=4200, hose=1700, boots=2600, belt=1300, strap=700, lamel=5200, pauld=2000, brace=1500, coat=4400, mantle=3600, furboots=2200, apron=1900, workboots=2000, gown=3200, over=3900)
if MAN: [T.pop(k) for k in ('gown', 'over')]
SLOT = lambda n: next(v for k, v in (('Tablet', 'TW'), ('Oat_Linen', 'LN'), ('Saltblue', 'D1'), ('Rust', 'D1'), ('Moss', 'D1'), ('Ash', 'D1'), ('Teal', 'D1'), ('Mulberry', 'D3'), ('Peat', 'D2'), ('Charcoal', 'D2'), ('Forge_L', 'LW'), ('Weathered', 'LW'), ('Dark_Leather', 'LD'), ('Forged', 'M'), ('Bronze', 'F'), ('Dark_Fur', 'FD'), ('Winter_Fur', 'FW')) if k in n)
# ---- how one body becomes the other
ss = lambda t: (lambda q: q * q * (3 - 2 * q))(np.clip(t, 0, 1)); unit = lambda v: v / np.linalg.norm(v)
def rot(a, b): a, b = unit(a), unit(b); v, c = np.cross(a, b), a @ b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
low = lambda f, a, b: (f(a) + f(b) * (1, 1, 1)) / 2
ZS = [0, SJ('foot.L')[2], SJ('shin.L')[2], SJ('thigh.L')[2], SJ('upper_arm.L')[2], SJ('Neck')[2], SJ('Head')[2], 2.2]; neckT = J('neck_01')[2]; ZT = [0, J('foot_l')[2], J('calf_l')[2], J('thigh_l')[2], J('upperarm_l')[2], neckT, J('head')[2], J('head')[2] + .39]
up = lambda z: np.interp(z, ZS, ZT); tv, tw = read(D.objects[T['tunic']]); tp = np.array([part({N[g]: x for g, x in w.items()}) for w in tw])
def girth(V, P, z, arms=.25): # half width, front and back at a height, of the trunk alone
    k = (abs(V[:, 2] - z) < .022) & (P[:, 0] < arms); q = V[k]
    return None if len(q) < 8 else (np.percentile(abs(q[:, 0]), 97), np.percentile(q[:, 1], 2), np.percentile(q[:, 1], 98))
zs = np.linspace(SJ('thigh.L')[2] + .03, SJ('Neck')[2] + .02, 15); G = []
for z in zs:
    a = girth(tv, tp, z); b = a if HERS else girth(BV, BP, up(z))
    if a and b: e = .016; G.append((z, (b[0] + e) / a[0], (b[2] - b[1] + 2 * e) / (a[2] - a[1]), (a[1] + a[2]) / 2, (b[1] + b[2]) / 2))
G = np.array(G); [G.__setitem__((slice(None), i), np.convolve(np.pad(G[:, i], 1, 'edge'), [.25, .5, .25], 'valid')) for i in (1, 2, 3, 4)]; print(WHO, 'trunk', [(round(z, 2), round(a, 2), round(b, 2), round(c, 3), round(d, 3)) for z, a, b, c, d in G])
if not MAN: G[:, 1] = G[:, 1] * .7 + G[:, 1].mean() * .3  # less of an hourglass
def trunk(V, hang=False): z = V[:, 2]; z = np.maximum(z, 1.42) if hang else z; g = [np.interp(z, G[:, 0], G[:, i]) for i in range(1, 5)]; z = V[:, 2]; return np.stack([V[:, 0] * g[0], (V[:, 1] - g[2]) * g[1] + g[3], up(z)], 1)
def limb(V, A, B, fat, soft=.12):
    out, ts = [], []
    for i in range(len(A) - 1):
        d, e = A[i + 1] - A[i], B[i + 1] - B[i]; L, M = np.linalg.norm(d), np.linalg.norm(e); u = d / L; q = V - A[i]; t = q @ u; side = q - t[:, None] * u; f = fat[i]; out.append(B[i] + (t * M / L)[:, None] * (e / M) + (side @ rot(d, e).T) * f); ts.append(t / L)
    r = out[0]
    for i in range(1, len(out)): k = ss((ts[i] + soft) / (2 * soft))[:, None]; r = r * (1 - k) + out[i] * k
    return r
mirror = lambda v: v * (-1, 1, 1); AS = [SJ('upper_arm.L'), SJ('forearm.L'), SJ('hand.L')]; AS.append(AS[2] + (AS[2] - AS[1]) * .4); AT = [J('upperarm_l'), J('lowerarm_l'), J('hand_l')]; AT.append(AT[2] + (AT[2] - AT[1]) * .4)
LS = [SJ('thigh.L'), SJ('shin.L'), SJ('foot.L'), SJ('toe.L')]; LT = [J('thigh_l'), J('calf_l'), J('foot_l'), J('ball_l')]
def thick(V, P, k, a, b, lo=.35, hi=.65):
    if HERS: return 1.
    u = unit(b - a); L = np.linalg.norm(b - a); q = V - a; t = q @ u / L; m = (P[:, k] > .8) & (t > lo) & (t < hi) & (V[:, 0] > 0); s = q[m] - (q[m] @ u)[:, None] * u; return np.median(np.linalg.norm(s, axis=1)) if m.sum() > 5 else None
hv, hw = read(D.objects[T['hose']]); hp = np.array([part({N[g]: x for g, x in w.items()}) for w in hw])
FA = [(thick(BV, BP, 0, AT[i], AT[i + 1]) + .013) / thick(tv, tp, 0, AS[i], AS[i + 1]) for i in (0, 1)]; FA.append(FA[1]); FA = [min(x, 1.16) for x in FA]; FL = [(thick(BV, BP, 1, LT[i], LT[i + 1]) + .012) / thick(hv, hp, 1, LS[i], LS[i + 1]) for i in (0, 1)]
fs = lambda V, f: V[(V[:, 2] < .06) & (V[:, 0] > 0)]; bv, _ = read(D.objects[T['boots']]); foot = np.ptp(fs(BV, 0)[:, 1]) + .03, np.ptp(fs(bv, 0)[:, 1]); FL = [min(x, 1.22) for x in FL]; FL.append(foot[0] / foot[1]); print('arms', np.round(FA, 2), 'legs', np.round(FL, 2))
def tailor(V, W, hang=False):
    if HERS: return V
    P = np.array([part({N[g]: x for g, x in w.items()}) for w in W]) / np.maximum(1e-6, np.array([sum(w.values()) for w in W]))[:, None]; s = np.where(V[:, 0] < 0, -1., 1.)[:, None] * (1, 0, 0) + (0, 1, 1); q = V * s; a, l = P[:, :1], P[:, 1:]; a = ss(a); skirt = ss((np.abs(q[:, 1]) + np.abs(q[:, 0] - .1) * 0 - .5) / .1)[:, None]; l = ss(l) * (1 - skirt)
    return (trunk(q, hang) * (1 - a - l) + limb(q, AS, AT, FA) * a + limb(q, LS, LT, FL) * l) * s
# The shoulder straps of apron and overdress stop short on the back: drawn down to what they ought to hang from, lying on the shirt
from mathutils.bvhtree import BVHTree
# Cut close: whatever stands off the body is drawn in to less than half of that, so the clothes sit on our people as their own do. What lies over what stays so
def solid(names, arms):
    vs, fs = [], []
    for n in names:
        o = D.objects[n]; v, w = read(o); a = np.array([part(x)[0] for x in w]); k = len(vs); vs += [tuple(x) for x in v]; fs += [tuple(k + i for i in p.vertices) for p in o.data.polygons if (np.mean([a[i] for i in p.vertices]) > .45) == arms]
    return BVHTree.FromPolygons(vs, fs)
CORE = ['k_mail', 'k_shirt', 'k_pants'] if MAN else UNDER; TREES = {}; HIP = None
def draw_in(o, V, W, lift=0):
    global HIP
    if not TREES: TREES.update({a: solid(CORE, a) for a in (False, True)})
    P = np.array([part({N[g]: x for g, x in w.items()}) for w in W]); a = ss((P[:, 0] - .25) / .5); move = np.zeros_like(V); hz = J('thigh_l')[2] + .04
    for i, v in enumerate(V):
        for on, k in ((True, a[i]), (False, 1 - a[i])):
            if k < .01: continue
            p, n, _, d = TREES[on].find_nearest(tuple(v))
            if p is None: continue
            p = np.array(p); n = np.array(n); r = v - p; d = max(0., d if r @ n > 0 else -d); u = r / d if d > .004 else n; g = .007 + lift + .3 * min(d, .025) + (.36 if on else .45 if MAN else .62) * min(d, .075) + max(0., d - .075); move[i] += k * (p + u * g - v)
    E = np.array([e.vertices for e in o.data.edges])
    for _ in range(6): # no dents where the nearest part of the body changes
        s, c = np.zeros_like(move), np.zeros(len(V)); np.add.at(s, E[:, 0], move[E[:, 1]]); np.add.at(s, E[:, 1], move[E[:, 0]]); np.add.at(c, E[:, 0], 1); np.add.at(c, E[:, 1], 1); move = move * .5 + .5 * s / np.maximum(c, 1)[:, None]
    new = V + move
    if HIP is None: # o is the tunic: how much narrower it has become at the hip, which its skirt and every other then follow
        k = (abs(V[:, 2] - hz - .04) < .04) & (a < .2); m = V[k, 1].mean(); HIP = np.ptp(new[k, 0]) / np.ptp(V[k, 0]), np.ptp(new[k, 1]) / np.ptp(V[k, 1]), m, new[k, 1].mean(); print('hip', np.round(HIP, 3))
    f = (ss((hz + .07 - V[:, 2]) / .1) * (1 - a))[:, None]; skirt = np.stack([V[:, 0] * HIP[0], (V[:, 1] - HIP[2]) * HIP[1] + HIP[3], V[:, 2]], 1); return new * (1 - f) + skirt * f
def mend(o, V):
    V = V.copy(); up_ = list(range(len(V)))
    def root(i):
        while up_[i] != i: up_[i] = up_[up_[i]]; i = up_[i]
        return i
    for e in o.data.edges: a, b = root(e.vertices[0]), root(e.vertices[1]); up_[a] = b
    R = np.array([root(i) for i in range(len(V))]); t = D.objects[T['tunic']]; tree = BVHTree.FromPolygons([tuple(v) for v in tv], [tuple(p.vertices) for p in t.data.polygons]); hit = lambda x, z: tree.ray_cast((x, 1.5, z), (0, -1, 0))[0]
    for k in np.unique(R):
        m = R == k; q = V[m]
        if q[:, 2].max() < 1.4 or np.median(q[:, 1]) < 0 or np.ptp(q[:, 0]) > .12 or q[:, 2].min() < 1.2: continue
        top, bot = q[:, 2].max(), q[:, 2].min(); aim = 1.2 if 'Apron' in o.name else 1.36; z = top - (top - q[:, 2]) * (top - aim) / (top - bot)
        for j, i in enumerate(np.where(m)[0]): a, b = hit(q[j, 0], q[j, 2]), hit(q[j, 0], z[j]); V[i] = (q[j, 0], (b.y + (q[j, 1] - a.y if a else .01)) if b else q[j, 1], z[j])
    return V
MAT = {}
def mat(n): return MAT.setdefault(n, D.materials.new(n + '_' if n in D.materials else n))
OUTS = []
def finish(name, me, faces=None):
    o = D.objects.new('w_' + name, me); sc.collection.objects.link(o); bpy.context.view_layer.objects.active = o; me.calc_loop_triangles(); n = len(me.loop_triangles)
    if faces and n > faces: bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = faces / n; m.use_symmetry = False; bpy.ops.object.modifier_apply(modifier='d')
    OUTS.append(o); return o
def dress(name, source=None, cut=None, out=0, faces=None, slot=None, rings=False, rim=0):
    o = D.objects[T[source or name]]; V, W = read(o); V = mend(o, V) if name in ('apron', 'over') else V; R = tailor(V, W, name == 'mantle'); R = R if 'boots' in name or name == 'hose' else draw_in(o, R, W, dict(belt=.014, strap=.006, apron=.004, lamel=.004).get(name, 0)); me = o.data.copy(); me.transform(Matrix()); [setattr(v, 'co', p) for v, p in zip(me.vertices, R)]; names = [slot or SLOT(m.name) for m in o.data.materials]; uniq = list(dict.fromkeys(names)); idx = [p.material_index for p in me.polygons]; me.materials.clear(); [me.materials.append(mat(m)) for m in uniq]
    for p, i in zip(me.polygons, idx): p.material_index = uniq.index(names[i]); p.use_smooth = True
    q = D.objects.new('tmp', me); sc.collection.objects.link(q); q.vertex_groups.clear(); G_ = {}
    for i, w in enumerate(W):
        acc = {}
        for g, x in w.items(): acc[N[g]] = acc.get(N[g], 0) + x
        if (source or name) in ('tunic', 'coat', 'apron', 'belt') and uniq and sum(x for g, x in acc.items() if g.startswith(ARMY)) < .2: # a skirt goes where the knees go, or they come through it
            x0, _, z0 = R[i]; hz = LT[0][2] + .02; k = float(ss((hz - z0) / .17)) * .93
            if k > 0: m = float(ss((x0 + .075) / .15)); acc = {g: x * (1 - k) for g, x in acc.items()}; acc['thigh_l'] = acc.get('thigh_l', 0) + k * m; acc['thigh_r'] = acc.get('thigh_r', 0) + k * (1 - m)
        top = sorted(acc.items(), key=lambda z: -z[1])[:4]; t = sum(x for _, x in top) or 1
        for g, x in top:
            if g not in G_: G_[g] = q.vertex_groups.new(name=g)
            G_[g].add([i], x / t, 'REPLACE')
    gn = [g.name for g in q.vertex_groups]
    if cut:
        b = bmesh.new(); b.from_mesh(me); dl = b.verts.layers.deform.active; arm = lambda v: sum(x for g, x in v[dl].items() if gn[g].startswith(ARMY)); loose = [f for f in b.faces if cut.get('drop') and uniq[f.material_index] in cut['drop']]; bmesh.ops.delete(b, geom=loose, context='FACES')
        if cut.get('hem'): bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, cut['hem']), plane_no=(0, 0, 1), clear_inner=True)
        if cut.get('sleeve') is not None:
            for s in (1, -1):
                a0, a1 = AT[0] * (s, 1, 1), AT[1] * (s, 1, 1); co = a0 + (a1 - a0) * cut['sleeve']; no = a1 - a0; F = [f for f in b.faces if all(v.co.x * s > AT[0][0] * .55 for v in f.verts) and all(v.co.z > AT[1][2] - .5 for v in f.verts) and sum(arm(v) for v in f.verts) / len(f.verts) > .12]; geom = list({v for f in F for v in f.verts}) + list({e for f in F for e in f.edges}) + F; bmesh.ops.bisect_plane(b, geom=geom, plane_co=co, plane_no=no, clear_outer=True)
        if cut.get('top'): bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, cut['top']), plane_no=(0, 0, 1), clear_outer=True)
        if cut.get('neck'): bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, cut['neck']), plane_no=(0, .25, 1), clear_outer=True)
        big = []; seen = set()
        for v in b.verts:
            if v in seen: continue
            st, isl = [v], []
            seen.add(v)
            while st:
                x = st.pop(); isl.append(x)
                for e in x.link_edges:
                    y = e.other_vert(x)
                    if y not in seen: seen.add(y); st.append(y)
            big.append(isl)
        big.sort(key=len, reverse=True); bmesh.ops.delete(b, geom=[v for i in big if len(i) < len(big[0]) * .2 and not cut.get('top') for v in i], context='VERTS'); b.normal_update(); b.to_mesh(me); b.free()
    D.objects.remove(q, do_unlink=True); r = finish(name, me, faces or KEEP.get(source or name)); [r.vertex_groups.new(name=n) for n in gn]; me = r.data
    if out: nn = [v.normal.copy() for v in me.vertices]; [setattr(v, 'co', v.co + k * out) for v, k in zip(me.vertices, nn)]; me.update()
    if rings: # rows of rings lie level round the trunk, and round the arm on the sleeves
        L = me.uv_layers[0]; arms = {g.index for g in r.vertex_groups if g.name.startswith(ARMY)}; aw = [sum(g.weight for g in v.groups if g.group in arms) for v in me.vertices]; cy = np.median([v.co.y for v in me.vertices])
        for p in me.polygons:
            on = sum(aw[v] for v in p.vertices) / len(p.vertices) > .6; s = 1 if p.center.x > 0 else -1; pts = []
            for v in p.vertices:
                c = np.array(me.vertices[v].co)
                if on: a0, a1 = AT[0] * (s, 1, 1), AT[1] * (s, 1, 1); u = unit(a1 - a0); d = c - a0; t = d @ u; e = d - t * u; x = unit(np.cross(u, (0, 1, 0))); y = np.cross(u, x); pts.append([math.atan2(e @ x, e @ y), t, .06])
                else: pts.append([math.atan2(c[0], -(c[1] - cy)), c[2], .17])
            m0 = pts[0][0]; w_ = .1
            for li, (a, t, rad) in zip(p.loop_indices, pts): a = m0 + (a - m0 + math.pi) % (2 * math.pi) - math.pi; n = round(2 * math.pi * rad / w_); L.data[li].uv = (a / (2 * math.pi) * n, t / w_)
    if rim: bpy.context.view_layer.objects.active = r; bpy.ops.object.select_all(action='DESELECT'); r.select_set(True); m = r.modifiers.new('s', 'SOLIDIFY'); m.thickness = rim; m.offset = -1; m.use_rim_only = True; bpy.ops.object.modifier_apply(modifier='s')
    return r
hem = tailor(*read(D.objects[T['tunic']]))[:, 2].min()
for n in T:
    if n != 'hose': dress(n)
dress('hose', None, dict(top=hem + .04))  # nothing of them shows above the hem, so nothing can push through it
hip, knee, sh = J('thigh_l')[2], J('calf_l')[2], J('upperarm_l')[2]
dress('mail', 'tunic', dict(drop=['TW', 'LN', 'LD', 'D2'], hem=hip - (hip - knee) * .42, sleeve=.93, neck=J('neck_01')[2] - .005), .009, 3800, 'ML' if False else None, True, .007)
dress('jerkin', 'tunic', dict(drop=['TW', 'LN', 'LD', 'D2'], hem=hip - (hip - knee) * .3, sleeve=.12, neck=J('neck_01')[2] - .02), .011, 2600, None, False, .009)
for n, m in (('mail', 'ML'), ('jerkin', 'LJ')): o = D.objects['w_' + n]; o.data.materials.clear(); o.data.materials.append(mat(m)); [setattr(p, 'material_index', 0) for p in o.data.polygons]
def flip(me): # her pictures lie upside down against her mesh in girl.blend; maiden.glb has them right
    for u in me.uv_layers[0].data: u.uv = (u.uv[0], 1 - u.uv[1])
# their own trousers and boots, in their own pictures, cut off under the hem where nobody can see them
if not HERS:
    bpy.ops.object.select_all(action='DESELECT'); L = []
    for n in ('k_pants', 'k_base') if MAN else ('pants', 'boots'): o = D.objects[n]; c = o.copy(); c.data = o.data.copy(); c.modifiers.clear(); sc.collection.objects.link(c); c.parent = None; c.matrix_world = o.matrix_world; c.select_set(True); L.append(c)
    for c in L:
        k = [('KP' if 'pants' in m.name else 'KB') if MAN else 'KP' if c is L[0] else 'KT' for m in (list(c.data.materials) or [None])]; idx = [p.material_index for p in c.data.polygons]; c.data.materials.clear(); uq = list(dict.fromkeys(k)); [c.data.materials.append(mat(m)) for m in uq]; [setattr(p, 'material_index', uq.index(k[min(i, len(k) - 1)])) for p, i in zip(c.data.polygons, idx)]; c.data.uv_layers[0].name = 'UVMap'
    bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join(); o = L[0]; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); gn = [g.name for g in o.vertex_groups]; me = o.data
    if not MAN: flip(me)
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, hem + .05), plane_no=(0, 0, 1), clear_outer=True); b.to_mesh(me); b.free(); D.objects.remove(o); r = finish('legs', me, 4600); [r.vertex_groups.new(name=n) for n in gn]
# hands and a neck to come out of the sleeves and the collar
if not MAN and not HERS:
    o = D.objects['body1']; me = o.data.copy(); b = bmesh.new(); b.from_mesh(me); gn = [g.name for g in o.vertex_groups]; dl = b.verts.layers.deform.active; mw = o.matrix_world; keep = lambda v: (lambda d, c: sum(x for g, x in d if gn[g].startswith(ARMY[2:8] + ('wrist',))) > .3 or abs((Vector(c) - Vector(AT[2] * (1 if c[0] > 0 else -1, 1, 1))).length) < .075 or (c[2] > J('neck_01')[2] - .07 and abs(c[0]) < .1))(v[dl].items(), mw @ v.co); bmesh.ops.delete(b, geom=[f for f in b.faces if not all(keep(v) for v in f.verts)], context='FACES'); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS')
    b.to_mesh(me); b.free(); me.transform(mw); me.materials.clear(); me.materials.append(mat('SK')); [setattr(p, 'material_index', 0) for p in me.polygons]; flip(me); r = finish('hands', me, 6000); [r.vertex_groups.new(name=n) for n in gn]
tot = 0
for o in OUTS:
    o.parent = rig; o.matrix_parent_inverse = rig.matrix_world.inverted(); o.matrix_world = Matrix(); m = o.modifiers.new('a', 'ARMATURE'); m.object = rig; o.data.calc_loop_triangles(); n = len(o.data.loop_triangles); tot += n; P = np.array([v.co for v in o.data.vertices]); print(' ', o.name, n, [m.name for m in o.data.materials], P.min(0).round(2), P.max(0).round(2))
    while len(o.data.uv_layers) > 1: o.data.uv_layers.remove(o.data.uv_layers[-1])
    for c in list(o.data.color_attributes): o.data.color_attributes.remove(c)
bpy.ops.wm.save_as_mainfile(filepath=OUT.replace('.glb', '.blend') if 'scratchpad' in OUT else os.environ.get('WORK', '/tmp') + f'/wear_{WHO}.blend', copy=True)
for o in list(D.objects):
    if o is not rig and o not in OUTS: D.objects.remove(o, do_unlink=True)
bpy.ops.object.select_all(action='SELECT'); rig.data.pose_position = 'POSE'; bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_image_format='NONE', export_yup=True, export_animations=False, export_influence_nb=4, export_morph=False, export_def_bones=False); print('wrote', os.path.getsize(OUT) >> 10, 'KB', tot, 'faces')
