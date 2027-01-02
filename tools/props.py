"""Furniture for the player's house out of the owner's Medieval Big Pack. First tools/props_sort.py gathers each file's loose parts into whole props.
bpy's python: tools/props.py <folder with door.blend, house.blend, dish.blend, nec.blend, nec2.blend, war.blend> <out.glb>
Every loose part gets one of the game's own materials by name (M in src/util.js) and a fresh unwrap with the grain along its length. The pack is about 4.1 times too small."""
import bpy, bmesh, sys, math, os
import numpy as np
from mathutils import Matrix, Vector
SRC, OUT = sys.argv[1:3]; WORLD = 'world' in os.path.basename(OUT); K = 4.1
# name: file, prop, height in metres (or a size), faces, quarter turns, and what each part is made of: (verts, size x, y, z, middle height 0..1) -> material, or None to leave it out
big = lambda s, m: max(s) > m
IR = lambda wood, test: (lambda n, s, h: 'iron' if test(n, s, h) else wood)
LIST = {
    'strongdoor': ('door', 5, (None, 1.19, 2.09), 1500, 0, lambda n, s, h: 'iron' if s[2] < .12 else 'dark'),
    'table': ('house', 0, .78, 900, 1, lambda n, s, h: 'floor' if s[2] < .06 and max(s) > 2 else 'dark'),
    'bucket': ('house', 4, .5, 900, 0, lambda n, s, h: 'iron' if s[2] < .035 and max(s) > .36 or n in (458, 427) else 'floor'),
    'rack': ('house', 5, 1.75, 500, 1, lambda n, s, h: 'dark'),
    'crate': ('house', 7, .68, 1100, 1, lambda n, s, h: 'floor'),
    'tub': ('house', 10, .42, 900, 0, lambda n, s, h: 'iron' if s[2] < .035 and max(s) > .5 else 'floor'),
    'barrel2': ('house', 18, .92, 1500, 0, lambda n, s, h: 'iron' if s[2] < .05 and max(s) > .55 else 'floor'),
    'strongbox': ('house', 20, .72, 5200, 1, lambda n, s, h: 'iron' if n > 200 and not (n in (455, 204)) else 'dark'),
    'cauldron': ('dish', 4, 1.72, 4200, 0, lambda n, s, h: None if n == 1859 else 'iron'),
    'pot_b': ('dish', 6, .5, 700, 0, lambda n, s, h: 'clay'),
    'firebasket': ('nec', 25, .8, 1500, 0, lambda n, s, h: 'log' if n > 230 and s[2] > .4 else 'iron'),
    'candle_a': ('nec', 27, .24, 380, 0, lambda n, s, h: 'wax' if n > 600 else 'black'), 'candle_b': ('nec', 11, .15, 300, 0, lambda n, s, h: 'wax' if n > 600 else 'black'),
    'rug': ('nec', 0, .03, 400, 1, lambda n, s, h: 'rug'),
    'grindstone': ('nec2', 7, 1.02, 2400, 1, lambda n, s, h: 'pale' if n > 5000 else 'iron' if n in (262, 230) else 'dark'),
    'sacks': ('nec2', 4, None, 1700, 0, lambda n, s, h: 'sacking' if n == 2760 else None),
    'spikes': ('war', 10, 1.35, 1900, 0, lambda n, s, h: 'rope' if n > 2000 and max(s) < .5 else 'log')}
# For the camps, towns and shores. Round timber is log, flat timber boards
def W(n, s, h):
    a = sorted(s); return 'floor' if a[0] / max(a[1], 1e-6) < .5 else 'log'
def CART(n, s, h): a = sorted(s); return 'dark' if a[0] / max(a[1], 1e-6) < .5 and a[1] / max(a[2], 1e-6) > .8 else W(n, s, h)
if WORLD: LIST = {
    'tower_low': ('con2', 5, 6.2, 3400, 0, W), 'tower_high': ('con2', 1, 9.6, 4200, 0, W),
    'waggon': ('wag', 1, 1.75, 4200, 1, CART), 'cart_a': ('wag', 2, 1.3, 2600, 1, CART), 'cart_b': ('wag', 3, 1.15, 2400, 1, CART), 'cart_c': ('wag', 4, 1.55, 3200, 1, CART), 'barrow': ('wag', 5, .78, 1300, 1, CART),
    'scaffold_a': ('con1', 3, 3.7, 3000, 0, W), 'scaffold_b': ('con1', 5, 3.1, 1000, 0, W),
    'jetty_a': ('pier', 0, 2.9, 1900, 0, W), 'jetty_b': ('pier', 4, 2.75, 1900, 0, W),
    'stakes': ('war', 13, 1.25, 1500, 0, lambda n, s, h: 'rope' if n > 2000 and max(s) < .6 else 'log'), 'manger': ('house', 2, 1.1, 800, 0, W), 'sawbuck': ('house', 3, .95, 500, 0, W), 'timber': ('house', 14, .32, 900, 1, lambda n, s, h: 'floor') }
def islands(b):
    seen, L = set(), []
    for v in b.verts:
        if v in seen: continue
        st, I = [v], []; seen.add(v)
        while st:
            x = st.pop(); I.append(x)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y not in seen: seen.add(y); st.append(y)
        L.append(I)
    return L
DONE = []; last = None; rng = np.random.default_rng(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
for name, (f, k, size, faces, turn, what) in LIST.items():
    with bpy.data.libraries.load(f'{SRC}/{f}.blend') as (a, c): c.objects = [f'P{k:02d}']
    o = c.objects[0]; bpy.context.scene.collection.objects.link(o); me = o.data; me.transform(Matrix.Scale(K, 4)); b = bmesh.new(); b.from_mesh(me); keepuv = name == 'rug'; uv = b.loops.layers.uv.verify(); L = islands(b); mats = []; drop = []; nos = 0
    zs = [v.co.z for v in b.verts]; z0, z1 = min(zs), max(zs)
    for I in L:
        P = np.array([v.co for v in I]); s = np.ptp(P, 0); m = what(len(I), s, (P[:, 2].mean() - z0) / (z1 - z0))
        if m is None or max(s) < .045: drop += I; continue
        if name == 'sacks':
            if nos > 4: drop += I; continue
            # laid out again as a small heap: three below, two on top
            x, y, z, r = [(-.42, 0, 0, .1), (.42, .05, 0, -.15), (0, .62, 0, 1.5), (-.12, .22, .2, .5), (.5, .5, .19, -.9)][nos]; nos += 1; c0 = P.mean(0); g = min(.95 / max(s[0], s[1]), 1); M = Matrix.Translation((x, y, z + s[2] * g / 2)) @ Matrix.Rotation(r, 4, 'Z') @ Matrix.Scale(g, 4) @ Matrix.Translation(-Vector(c0)); [setattr(v, 'co', M @ v.co) for v in I]
        if m not in mats: mats.append(m)
        i = mats.index(m); F = {q for v in I for q in v.link_faces}
        for q in F: q.material_index = i; q.smooth = True
        if keepuv: continue
        P = np.array([v.co for v in I]); c0 = P.mean(0); w, E = np.linalg.eigh(np.cov((P - c0).T) + np.eye(3) * 1e-9); ax = [Vector(E[:, j]) for j in (2, 1, 0)]; off = rng.random(2); sc = .55 if m in ('dark', 'floor', 'log') else .9
        for q in F:
            d = [abs(q.normal @ a) for a in ax]; j = 2 if d[2] >= d[1] else 1 # across the part; the grain always runs along it
            for l in q.loops: p = l.vert.co - Vector(c0); l[uv].uv = (p @ ax[1 if j == 2 else 2] * sc + off[0], p @ ax[0] * sc + off[1])
    bmesh.ops.delete(b, geom=drop, context='VERTS'); b.to_mesh(me); b.free(); idx = [p.material_index for p in me.polygons]; me.materials.clear() # which also forgets who wore what
    for m in mats: me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    for p, i in zip(me.polygons, idx): p.material_index = i
    me.transform(Matrix.Rotation(turn * math.pi / 2, 4, 'Z')); V = np.array([v.co for v in me.vertices]); lo, hi = V.min(0), V.max(0); d = hi - lo
    if isinstance(size, tuple): me.transform(Matrix.Rotation(math.pi / 2, 4, 'Z')); V = np.array([v.co for v in me.vertices]); lo, hi = V.min(0), V.max(0); d = hi - lo; sx, sy, sz = size[1] / d[0], 1, size[2] / d[2]
    else: sx = sy = sz = 1 if size is None or name == 'rug' else size / d[2]
    me.transform(Matrix.Diagonal((sx, sy, sz, 1)) @ Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))); o.name = name; o.matrix_world = Matrix()
    me.calc_loop_triangles(); n = len(me.loop_triangles); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    w = o.modifiers.new('w', 'WELD'); w.merge_threshold = .0015; bpy.ops.object.modifier_apply(modifier='w')
    if n > faces: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = faces / n; bpy.ops.object.modifier_apply(modifier='d')
    bpy.ops.object.shade_auto_smooth(angle=math.radians(38)) if hasattr(bpy.ops.object, 'shade_auto_smooth') else None
    for m in list(o.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)
    me = o.data; me.calc_loop_triangles(); V = np.array([v.co for v in me.vertices]); print('  ', name, n, '->', len(me.loop_triangles), np.ptp(V, 0).round(2), mats, flush=True); DONE.append(o)
for o in list(bpy.data.objects):
    if o not in DONE: bpy.data.objects.remove(o)
if os.environ.get('WORK'): bpy.ops.wm.save_as_mainfile(filepath=os.environ['WORK'] + '/home.blend', copy=True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_image_format='NONE', export_yup=True, export_animations=False); print('wrote', os.path.getsize(OUT) >> 10, 'KB')
