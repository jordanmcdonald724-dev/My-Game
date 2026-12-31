"""Prepares the owner's armed woman: takes the skeleton and shapes from base_mesh.fbx (with the pictures already bound, in girl.blend), drops the
weapons in her hands and every bit of skin her clothes cover, and keeps hood, mask and belt knives as pieces that can be left off.
python tools/maiden.py girl.blend hair_with_alpha.png out.glb fit_woman.blend"""
import bpy, sys, os
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
src, hair, out = sys.argv[1:4]; bpy.ops.wm.open_mainfile(filepath=src); O = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
for o in list(bpy.data.objects):
    if o.type not in ('MESH', 'ARMATURE') or o.name in ('sword', 'knife', 'knife1'): bpy.data.objects.remove(o)
O = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}; rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
cloth = [o for n, o in O.items() if n not in ('body1', 'mask', 'biggin1', 'weapons') and not n.startswith('hair')]; vs, fs = [], []
for o in cloth: b = len(vs); vs += [o.matrix_world @ v.co for v in o.data.vertices]; fs += [[b + i for i in p.vertices] for p in o.data.polygons]
T = BVHTree.FromPolygons(vs, fs); body = O['body1']; M = body.matrix_world; N = M.to_3x3().normalized(); dirs = [Vector(d).normalized() for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1), (1, 1, 0), (1, -1, 0), (-1, 1, 0), (-1, -1, 0), (1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (0, -1, -1), (0, 1, -1), (1, 0, -1), (-1, 0, -1))]
gone = []
for p in body.data.polygons:
    c = M @ p.center; n = (N @ p.normal).normalized(); up = [d for d in dirs if d.dot(n) > .25] + [n]
    if c.z < 1.42 and sum(T.ray_cast(c + n * .002, d, .4)[0] is not None for d in up) >= .86 * len(up): gone.append(p.index)
import bmesh
bm = bmesh.new(); bm.from_mesh(body.data); bm.faces.ensure_lookup_table(); keep = len(bm.faces); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in gone], context='FACES'); bm.to_mesh(body.data); bm.free(); print('skin faces', keep, 'hidden', len(gone))
h = bpy.data.materials['g_hair']; t = next(n for n in h.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image.name.startswith('hair_c')); t.image = bpy.data.images.load(hair); t.image.pack(); P = h.node_tree.nodes['Principled BSDF']; h.node_tree.links.new(t.outputs[1], P.inputs['Alpha'])
for a, b in (('hair', 'maiden_locks'), ('body1', 'maiden_body'), ('armor', 'maiden_kit'), ('weapons', 'maiden_arms')): bpy.data.materials['g_' + a].name = b
import bmesh
def split(o, name, f):
    q = o.copy(); q.data = o.data.copy(); q.name = name; bpy.context.scene.collection.objects.link(q); O[name] = q
    for e, want in ((q, True), (o, False)): b = bmesh.new(); b.from_mesh(e.data); mw = e.matrix_world; ul = b.loops.layers.uv.active; bmesh.ops.delete(b, geom=[x for x in b.faces if f(mw @ x.calc_center_median(), x.loops[0][ul].uv) != want], context='FACES'); b.to_mesh(e.data); b.free()
split(body, 'head', lambda c, u: c.z > 1.485 and abs(c.x) < .1 and not (.2 < u.x < .46 and .54 < u.y < .66) and not (.87 < u.x < .952 and .565 < u.y < .8027))   # the last two are the shirt under her clothes
# her face and eyes get pictures of their own, cut from the full-size originals (u from .51, the top .18 of the sheet; the eyes at the left edge)
G_ = os.path.join(os.path.dirname(os.path.abspath(src)), 'gt')
def cutmat(name, pic, x0, y0, w, h, inside):
    m = bpy.data.materials.new(name); m.use_nodes = True; N_, L_ = m.node_tree.nodes, m.node_tree.links; P_ = N_['Principled BSDF']; t = lambda k, cs: (lambda q: (setattr(q, 'image', bpy.data.images.load(f'{G_}/{pic}_{k}.png')), setattr(q.image.colorspace_settings, 'name', cs), q.image.pack(), q)[-1])(N_.new('ShaderNodeTexImage')); q_ = t('c', 'sRGB'); q_.image.alpha_mode = 'CHANNEL_PACKED'; L_.new(q_.outputs[0], P_.inputs['Base Color']); pic == 'face' and L_.new(q_.outputs[1], P_.inputs['Alpha']); u = N_.new('ShaderNodeNormalMap'); L_.new(t('n', 'Non-Color').outputs[0], u.inputs['Color']); L_.new(u.outputs[0], P_.inputs['Normal']); P_.inputs['Roughness'].default_value = .55 if pic == 'face' else .12
    me = O['head'].data; me.materials.append(m); idx = len(me.materials) - 1; uv = me.uv_layers[0].data; cap_i = [i for i, q in enumerate(me.materials) if q and q.name == 'maiden_cap']
    for p in me.polygons:
        U = [uv[l].uv for l in p.loop_indices]
        if p.material_index not in cap_i and all(inside(a.x, 1 - a.y) for a in U):
            p.material_index = idx
            for a in U: a.x, a.y = (a.x - x0) / w, 1 - (1 - a.y - y0) / h
cutmat('maiden_body_face', 'face', .51, 0, .30, .18, lambda u, v: .515 < u < .807 and v < .172); cutmat('maiden_iris', 'iris', 0, .056, .062, .038, lambda u, v: u < .0595 and .058 < v < .0915)
def thin(o, k): bpy.context.view_layer.objects.active = o; m = o.modifiers.new('thin', 'DECIMATE'); m.ratio = k; bpy.ops.object.modifier_move_to_index(modifier='thin', index=0); bpy.ops.object.modifier_apply(modifier='thin')
for n, o in O.items(): n != 'head' and thin(o, .42 if n == 'body1' else 1 if n.startswith('hair') else .28 if n == 'boots' else .5)
with bpy.data.libraries.load(sys.argv[4]) as (a, b): b.objects = [n for n in a.objects if n.startswith(('ArmChest', 'Bag_', 'Belt_', 'Boat', 'Chest_', 'Cloth_'))]
plate = []
for o in [o for o in b.objects if o.type == 'MESH']: # the owner's women's armour, already fitted by tools/fit.py
    bpy.context.scene.collection.objects.link(o); o.parent = rig; o.matrix_parent_inverse = rig.matrix_world.inverted(); O[o.name] = o; plate.append(o.name)
    for q in o.modifiers: q.object = rig
    for s in o.material_slots:
        s.material.name = 'plate_' + s.material.name.split('.')[0].lower()
        for n in s.material.node_tree.nodes:
            if n.type == 'TEX_IMAGE' and n.image and n.image.size[0] > 512 and (n.image.colorspace_settings.name != 'sRGB' or any(k in s.material.name for k in ('material', 'belt', 'chest2', 'boat'))): (n.image.scale(512, 512), n.image.pack())
def marks(V): h = V[V[:, 2] > V[:, 2].max() - .2]; f = h[np.abs(h[:, 0]) < .012]; n_ = f[f[:, 1].argmin()]; return np.array([0, n_[1], n_[2]]), V[:, 2].max(), h[:, 1].max(), np.abs(h[h[:, 2] > n_[2] + .07][:, 0]).max()
hd = O['head']; ref = marks(np.array([hd.matrix_world @ v.co for v in hd.data.vertices])); others = []
for who, key, to in (('w1', 'long01', 'long'), ('w2', 'bob', 'bob'), ('w4', 'braid01', 'braid')):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'/home/user/My-Game/public/models/folk/{who}.glb'); new = [o for o in bpy.data.objects if o not in old]; g = next(o for o in new if o.type == 'MESH' and o.name.split('.')[1].endswith('generic')); mk = marks(np.array([g.matrix_world @ v.co for v in g.data.vertices]))
    for o in new:
        if o.type == 'MESH' and key in o.name:
            q = np.array([o.matrix_world @ v.co for v in o.data.vertices]); k = np.array([ref[3] / mk[3], (ref[2] - ref[0][1]) / (mk[2] - mk[0][1]), (ref[1] - ref[0][2]) / (mk[1] - mk[0][2])]) * 1.02; q = (q - mk[0]) * k + ref[0]; q[:, 1] += .002; h2 = bpy.data.objects.new(to, o.data.copy()); bpy.context.scene.collection.objects.link(h2); O[to] = h2
            for v, p in zip(h2.data.vertices, q): v.co = p
            for sl in h2.material_slots: sl.material.name = 'maiden_' + {'long': 'long01', 'bob': 'bob', 'braid': 'braid'}[to]
            h2.vertex_groups.clear(); zs = q[:, 2]; hg, sg = h2.vertex_groups.new(name='head'), h2.vertex_groups.new(name='spine_05')
            for v, p in zip(h2.data.vertices, q): t = min(1, max(0, (1.50 - p[2]) / .12)); hg.add([v.index], 1 - t, 'REPLACE'); t > 0 and sg.add([v.index], t, 'REPLACE')
            m = h2.modifiers.new('a', 'ARMATURE'); m.object = rig; h2.parent = rig; h2.matrix_parent_inverse = rig.matrix_world.inverted()
    for o in new: bpy.data.objects.remove(o)
def join(names, to):
    bpy.ops.object.select_all(action='DESELECT'); L = [O[n] for n in names]
    for o in L: o.select_set(True)
    bpy.context.view_layer.objects.active = L[0]
    if len(L) > 1: bpy.ops.object.join()
    L[0].name = to; return L[0]
FULL = {'m_head': ['head'], 'm_skin': ['body1'], 'm_locks': [n for n in O if n.startswith('hair')], 'm_hood': ['biggin1'], 'm_mask': ['mask'], 'm_belt': ['weapons'], 'm_plate': plate, 'm_long': ['long'], 'm_bob': ['bob'], 'm_braid': ['braid']}
FULL['m_leathers'] = [n for n in O if not any(n in v for v in FULL.values())]; R_ = [join(v, k) for k, v in FULL.items()]
for i in bpy.data.images:
    if i.size[0] and i.name.startswith(('hair_n', 'hair_r', 'weapons', 'body1_r', 'body1_n')): i.scale(512, 512); i.pack()
for o in R_:
    for p in o.data.polygons: p.use_smooth = True
bpy.data.actions and [bpy.data.actions.remove(a) for a in list(bpy.data.actions)]
bpy.ops.export_scene.gltf(filepath=out, export_image_format='WEBP', export_image_quality=80, export_animations=False, export_yup=True, export_influence_nb=4); print('maiden', os.path.getsize(out) >> 10, 'KB, triangles', sum(len(p.vertices) - 2 for o in R_ for p in o.data.polygons))
