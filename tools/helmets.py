"""The owner's two helmets, light and without pictures: M the bowl, F bands, rivets and brow. Brim centre at the origin, half as deep as one unit,
facing -Y. bpy's python: tools/helmets.py <nasal Low_UV.fbx> <spectacle Helmet_SF.fbx> <its BaseColor.png> <out.glb>"""
import bpy, sys, os, numpy as np
from mathutils import Matrix
A, B, PIC, OUT = sys.argv[1:5]; bpy.ops.wm.read_factory_settings(use_empty=True); D = bpy.data; MAT = {k: D.materials.new(k) for k in ('M', 'F', 'H')}; out = []
def load(f): had = set(D.objects); bpy.ops.wm.fbx_import(filepath=f); return [o for o in D.objects if o not in had and o.type == 'MESH']
def make(name, objs, turn, slot):
    V, F, S = [], [], []
    for o in objs:
        k = len(V); V += [o.matrix_world @ v.co for v in o.data.vertices]; uv = o.data.uv_layers[0].data if o.data.uv_layers else None
        for p in o.data.polygons: F.append([k + i for i in p.vertices]); S.append(slot(o, p, uv))
    P = np.array(V) @ np.array(Matrix.Rotation(turn, 3, 'Z')).T; z0 = P[P[:, 1] > P[:, 1].max() * .6][:, 2].min(); rim = P[(abs(P[:, 2] - z0) < np.ptp(P[:, 2]) * .08) | (P[:, 2] > z0)]; c = np.array([(rim[:, 0].min() + rim[:, 0].max()) / 2, (rim[:, 1].min() + rim[:, 1].max()) / 2, z0]); P = (P - c) * (2 / np.ptp(rim[:, 1])); me = D.meshes.new(name); me.from_pydata(P.tolist(), [], F); names = list(dict.fromkeys(S)); [me.materials.append(MAT[n]) for n in names]; [setattr(p, 'material_index', names.index(s)) for p, s in zip(me.polygons, S)]; [setattr(p, 'use_smooth', True) for p in me.polygons]
    L = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        n = [abs(x) for x in p.normal]; i = n.index(max(n))
        for li, vi in zip(p.loop_indices, p.vertices): q = me.vertices[vi].co; L.data[li].uv = [x * .62 for x in ((q.y, q.z) if i == 0 else (q.x, q.z) if i == 1 else (q.x, q.y))]
    o = D.objects.new(name, me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new('e', 'EDGE_SPLIT'); m.split_angle = .7; out.append(o); print(name, len(F), names, P.min(0).round(2), P.max(0).round(2))
n = load(A); make('hn', n, 0, lambda o, p, uv: 'M' if 'Part01' in o.name else 'F')
im = D.images.load(PIC); w, h = im.size; px = np.array(im.pixels[:], np.float32).reshape(h, w, -1)
def metal(o, p, uv):
    if 'Pipka' in o.name: return 'F'
    c = np.mean([px[int(uv[i].uv[1] % 1 * (h - 1)), int(uv[i].uv[0] % 1 * (w - 1))][:3] for i in p.loop_indices], 0); return 'F' if c[0] > c[2] * 1.35 else 'M'
s = load(B); make('hs', [o for o in s if 'Horns' not in o.name and 'Base' not in o.name], np.pi / 2, metal); 
for o in [o for o in D.objects if o not in out]: D.objects.remove(o)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_image_format='NONE', export_yup=False, export_animations=False, export_apply=True); print('wrote', os.path.getsize(OUT) >> 10, 'KB')
