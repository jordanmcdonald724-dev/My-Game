"""Weapons in parts, out of the owner's kit: every blade, guard, grip, head and shaft as its own small mesh, and the bows. bpy's python:
tools/arms.py <Weapons.blend> <wood_bow.glb> <wrapped_bow.blend> <horn_bow.blend> <rune axe.fbx> <out.glb>
Materials are only names here: M metal, F fittings, G grip, W wood, J stone, L cloth. src/arms.js gives them their finish by quality."""
import bpy, sys, math, re
import numpy as np
from mathutils import Matrix, Vector
KIT, B1, B2, B3, AXE, OUT = sys.argv[1:7]; parts = {}
TILE = .22
def take(o, name, slot, fix=Matrix(), faces=None, uv=True):
    me = o.data.copy(); me.transform(fix); names = [slot(m.name if m else '') for m in o.data.materials] or ['M']
    parts[name] = (me, names, faces, uv)
def kit(n): return 'J' if re.search('Ruby|Sapphire|Gem|Blue', n) else 'F' if re.search('Brass|Wrought', n) else 'G' if 'Leather' in n else 'W' if 'Wood' in n else 'M' if 'Iron' in n else 'J'
bpy.ops.wm.open_mainfile(filepath=KIT, use_scripts=False, load_ui=False); O = bpy.data.objects
turn = lambda o: o.matrix_world.to_3x3().to_4x4()
for i in range(1, 9): take(O[f'StraightSwordBlade{i}'], f'sb{i}', kit)
for i in range(1, 6): take(O[f'StraightSwordGuard{i}'], f'sg{i}', lambda n: 'F', Matrix.Diagonal((.56, .95, 1, 1)))  # a Norse guard hardly passes the hand
for i in range(1, 5): take(O[f'StraightSwordHandle{i}'], f'sh{i}', kit)
for i in range(1, 9): take(O[f'AxeHead{i}'], f'ah{i}', kit)
take(O['AxeHaftLong1'], 'atl', lambda n: 'W'); take(O['AxeHaftShort1'], 'ats', lambda n: 'W')
for i in (1, 2): take(O[f'AxeHandleLong{i}'], f'al{i}', kit)
for i in (1, 2, 3): take(O[f'AxeHandleShort{i}'], f'as{i}', kit)
for i in range(1, 9): take(O[f'MaceHead{i}'], f'mh{i}', kit)
take(O['MaceHaft1'], 'mt', lambda n: 'W')
for i in (1, 2, 3, 4, 6): take(O[f'MaceHandle{i}'], f'mg{i}', kit)
for i in range(1, 5): take(O[f'DaggerBlade{i}'], f'db{i}', kit); take(O[f'DaggerGuard{i}'], f'dg{i}', lambda n: 'F', Matrix.Diagonal((.7, 1, 1, 1)))
for i in range(1, 6): take(O[f'DaggerHandle{i}'], f'dh{i}', kit, turn(O[f'DaggerHandle{i}']))
for i in range(1, 8): take(O[f'PoleArmHead{i}'], f'ph{i}', kit)
for k, c in (('Long', 'l'), ('Short', 's')):
    take(O[f'PoleArmShaft{k}1'], f'pt{c}', lambda n: 'W')
    for i in (1, 2, 3): take(O[f'PoleArmHandle{k}{i}'], f'p{c}{i}', lambda n: 'F')
# ---- what the kit lacks: short straight guards and lobed pommels, as on the swords of the north
import bmesh
def lump(items):  # [(kind, centre, size, material)]: smooth balls and rounded bars
    b = bmesh.new(); tags = []
    for kind, c, s, m in items:
        n0 = len(b.faces)
        if kind == 'ball': bmesh.ops.create_uvsphere(b, u_segments=14, v_segments=9, radius=1, matrix=Matrix.Translation(c) @ Matrix.Diagonal((*s, 1)))
        elif kind == 'bar':
            r = bmesh.ops.create_cube(b, size=2, matrix=Matrix.Translation(c) @ Matrix.Diagonal((*s, 1))); E = list({e for v in r['verts'] for e in v.link_edges}); bmesh.ops.bevel(b, geom=E, offset=min(s) * .55, segments=3, affect='EDGES', profile=.6)
        else: bmesh.ops.create_cone(b, cap_ends=True, segments=16, radius1=1, radius2=.92, depth=2, matrix=Matrix.Translation(c) @ Matrix.Diagonal((*s, 1)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
        b.faces.ensure_lookup_table(); tags += [m] * (len(b.faces) - n0)
    names = list(dict.fromkeys(tags)); b.faces.ensure_lookup_table()
    for f, t in zip(b.faces, tags): f.material_index = names.index(t); f.smooth = True
    me = bpy.data.meshes.new('x'); b.to_mesh(me); b.free(); return me, names
def own(name, items): me, names = lump(items); parts[name] = (me, names, None, True)
own('sg6', [('bar', (0, 0, 0), (.052, .0115, .0135), 'F')]); own('sg7', [('bar', (0, 0, 0), (.043, .013, .014), 'F'), ('ball', (.045, .002, 0), (.013, .015, .0145), 'F'), ('ball', (-.045, .002, 0), (.013, .015, .0145), 'F')])
grip = lambda y=.056: ('rod', (0, -y - .008, 0), (.0135, y, .0105), 'G')
own('sh5', [grip(), ('bar', (0, -.127, 0), (.036, .0095, .0125), 'F'), ('ball', (0, -.143, 0), (.017, .021, .012), 'F'), ('ball', (.021, -.139, 0), (.014, .015, .0115), 'F'), ('ball', (-.021, -.139, 0), (.014, .015, .0115), 'F')])
own('sh6', [grip(), ('bar', (0, -.127, 0), (.04, .009, .0125), 'F')] + [('ball', (x, -.14 - h, 0), (.0105, .011 + h, .0115), 'F') for x, h in ((-.03, 0), (-.0155, .004), (0, .009), (.0155, .004), (.03, 0))])
own('sh7', [grip(), ('bar', (0, -.127, 0), (.037, .0095, .0125), 'F'), ('ball', (0, -.14, 0), (.034, .022, .0125), 'F'), ('ball', (0, -.146, .0125), (.0065, .0065, .003), 'J'), ('ball', (0, -.146, -.0125), (.0065, .0065, .003), 'J')])
own('dg5', [('bar', (0, 0, 0), (.029, .0075, .0095), 'F')])
# ---- bows: string along Z behind, belly forward, grip in the middle
def bow(name, objs, slot, faces, up, span=1.56, keep=False):
    P = np.vstack([np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in objs]); c = (P.min(0) + P.max(0)) / 2; d = P.max(0) - P.min(0); a = list(np.argsort(-d)); R = Matrix.Identity(4); flip = 1
    for i in range(3): R[i][:] = (0, 0, 0, 0)
    R[1][a[0]] = 1; R[0][a[1]] = 1; R[2][a[2]] = 1; R[3][:] = (0, 0, 0, 1); k = span / d[a[0]]
    mid = P[abs(P[:, a[0]] - c[a[0]]) < d[a[0]] * .03][:, a[1]]; tip = P[abs(P[:, a[0]] - c[a[0]]) > d[a[0]] * .44][:, a[1]]; w = mid.max() if abs(mid.max() - np.median(tip)) > abs(mid.min() - np.median(tip)) else mid.min()
    if w < np.median(tip): flip = -1
    o0 = c.copy(); o0[a[1]] = w; M = Matrix.Diagonal((flip * k, k, k * flip, 1)) @ R @ Matrix.Translation(-Vector(o0))
    for j, o in enumerate(objs): take(o, name + ('' if not j else 's'), slot, M @ o.matrix_world, faces[j], not keep)
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
def only(f):
    had = set(bpy.data.objects); (bpy.ops.import_scene.gltf if f.endswith('glb') else bpy.ops.wm.fbx_import)(filepath=f); return [o for o in bpy.data.objects if o not in had and o.type == 'MESH']
def lend(f, names):
    with bpy.data.libraries.load(f) as (a, b): b.objects = [n for n in a.objects if n in names]
    for o in b.objects: bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update(); return b.objects
bow('bw1', only(B1), lambda n: 'P1', [3200], 0, 1.6, True); q = lend(B2, ('Bow', 'Thread')); bow('bw2', sorted(q, key=lambda o: o.name), lambda n: {'cloth': 'L', 'Wood': 'W'}.get(n.split('.')[0], 'G'), [2700, 160], 0, 1.5); bow('bw3', lend(B3, ('Mesh_0',)), lambda n: 'P3', [6500], 0, 1.52, True)
# ---- the old axe with runes, whole: its haft becomes the long axis, its edge points along X
Q = [o for o in only(AXE)]; P = np.vstack([np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in Q]); hd = max(Q, key=lambda o: o.dimensions.x * o.dimensions.y * o.dimensions.z if 'axe_1' in o.name else 0); hp = np.array([hd.matrix_world @ v.co for v in hd.data.vertices]); hf = next(o for o in Q if 'axe_2' in o.name); fp = np.array([hf.matrix_world @ v.co for v in hf.data.vertices])
w, E = np.linalg.eigh(np.cov((fp - fp.mean(0)).T)); hx = E[:, 2]; hx = hx if (hp.mean(0) - fp.mean(0)) @ hx > 0 else -hx; out = hp.mean(0) - fp.mean(0); out -= hx * (out @ hx); w, H = np.linalg.eigh(np.cov((hp - hp.mean(0)).T)); th = H[:, 0]; out -= th * (out @ th); out /= np.linalg.norm(out); up = np.cross(np.cross(out, hx), out); up /= np.linalg.norm(up); th = np.cross(out, up)
R = Matrix((*[(*v, 0) for v in (out, up, th)], (0, 0, 0, 1))); L = P @ up; k = .86 / (L.max() - L.min()); n = fp[fp @ up > np.percentile(fp @ up, 80)].mean(0); c0 = n + up * ((hp.mean(0) - n) @ up); G = Matrix.Scale(k, 4) @ R @ Matrix.Translation(-Vector(c0))
for j, o in enumerate(Q): take(o, f'rx{j}', lambda n: 'P2', G @ o.matrix_world, None, False)
# ---- everything into one file
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
MAT = {}
for n, (me, names, faces, uv) in parts.items():
    me = me.copy(); idx = np.zeros(len(me.polygons), int); me.polygons.foreach_get('material_index', idx); me.materials.clear(); uniq = list(dict.fromkeys(names))
    for m in uniq: me.materials.append(MAT.setdefault(m, bpy.data.materials.get(m + '_') or bpy.data.materials.new(m)))
    me.polygons.foreach_set('material_index', np.array([uniq.index(names[min(i, len(names) - 1)]) for i in idx])); o = bpy.data.objects.new(n, me); me.name = n; sc.collection.objects.link(o); bpy.context.view_layer.objects.active = o
    if faces and len(me.polygons) > faces: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = faces / len(me.polygons); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.modifier_apply(modifier='d'); me = o.data
    while len(me.uv_layers) > 1: me.uv_layers.remove(me.uv_layers[-1])
    if uv:
        L = me.uv_layers[0] if me.uv_layers else me.uv_layers.new(name='UVMap'); co = [v.co for v in me.vertices]
        for p in me.polygons:
            N = [abs(x) for x in p.normal]; k = N.index(max(N))
            for li, vi in zip(p.loop_indices, p.vertices): c = co[vi]; L.data[li].uv = ((c[0], c[1]) if k == 2 else (c[2] + .07, c[1]) if k == 0 else (c[0], c[2] + .11)); L.data[li].uv = [x / TILE for x in L.data[li].uv]
    if me.color_attributes:
        for c in list(me.color_attributes): me.color_attributes.remove(c)
    P = np.array([v.co for v in me.vertices]); print(n, len(me.polygons), uniq, P.min(0).round(3).tolist(), P.max(0).round(3).tolist())
bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_image_format='NONE', export_yup=False, export_animations=False, export_materials='EXPORT', export_apply=True)
import os; print('wrote', os.path.getsize(OUT) // 1024, 'KB', len(parts), 'parts')
