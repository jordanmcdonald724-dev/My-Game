"""Prepares the owner's armed woman: takes the skeleton and shapes from base_mesh.fbx (with the pictures already bound, in girl.blend), drops the
weapons in her hands and every bit of skin her clothes cover, and keeps hood, mask and belt knives as pieces that can be left off.
python tools/maiden.py girl.blend hair_with_alpha.png out.glb"""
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
def thin(o, k): bpy.context.view_layer.objects.active = o; m = o.modifiers.new('thin', 'DECIMATE'); m.ratio = k; bpy.ops.object.modifier_move_to_index(modifier='thin', index=0); bpy.ops.object.modifier_apply(modifier='thin')
for n, o in O.items(): thin(o, .42 if n == 'body1' else .75 if n.startswith('hair') else .28 if n == 'boots' else .5)
# under the strands: the scalp takes the colour of the hair, back from the hairline
cap = bpy.data.materials.new('maiden_cap'); cap.use_nodes = True; cap.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .85; body.data.materials.append(cap); ci = len(body.data.materials) - 1; Z = [M @ v.co for v in body.data.vertices]; top = max(v.z for v in Z); HD = [v for v in Z if v.z > top - .2]; y0 = min(v.y for v in HD); y1 = max(v.y for v in HD); k = 0
for p in body.data.polygons:
    c = M @ p.center; f = (c.y - y0) / (y1 - y0); line = top - .047 - .125 * min(1, max(0, (f - .28) / .3)) - .03 * min(1, max(0, (f - .62) / .2))
    if c.z > line and f > .1: p.material_index = ci; k += 1
print('head', round(top, 3), round(y0, 3), round(y1, 3), 'scalp', k)
def join(names, to):
    bpy.ops.object.select_all(action='DESELECT'); L = [O[n] for n in names]
    for o in L: o.select_set(True)
    bpy.context.view_layer.objects.active = L[0]
    if len(L) > 1: bpy.ops.object.join()
    L[0].name = to; return L[0]
main = join([n for n in O if n not in ('biggin1', 'mask', 'weapons')], 'maiden'); hood = join(['biggin1'], 'maiden_hood'); mask = join(['mask'], 'maiden_mask'); arms = join(['weapons'], 'maiden_belt')
for i in bpy.data.images:
    if i.size[0] and i.name.startswith(('hair_n', 'hair_r', 'weapons', 'body1_r', 'body1_n')): i.scale(512, 512)
for o in (main, hood, mask, arms):
    for p in o.data.polygons: p.use_smooth = True
bpy.data.actions and [bpy.data.actions.remove(a) for a in list(bpy.data.actions)]
bpy.ops.export_scene.gltf(filepath=out, export_image_format='WEBP', export_image_quality=80, export_animations=False, export_yup=True, export_influence_nb=4); print('maiden', os.path.getsize(out) >> 10, 'KB, triangles', sum(len(p.vertices) - 2 for o in (main, hood, mask, arms) for p in o.data.polygons))
