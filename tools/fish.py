"""Makes the game's fish from the owner's Blender pack: takes the northern species, smooths each mesh one step, turns it nose to +Z, and writes
one small model a species with its picture. Needs Blender's Python module:  python tools/fish.py fishbundle.blend out_dir"""
import bpy, sys, os, math
from mathutils import Matrix
KINDS = {'herring': 'AtlanticHerring', 'mackerel': 'AtlanticMackerel', 'cod': 'AtlanticCod', 'haddock': 'Haddock', 'hake': 'EuropeanHake', 'eel': 'EuropeanEel', 'salmon': 'DanubeSalmon', 'trout': 'BrownTrout', 'char': 'ArcticChar', 'grayling': 'Grayling', 'perch': 'EuropeanPerch', 'pike': 'NorthernPike', 'whitefish': 'EuropeanWhitefish', 'bream': 'CommonBream', 'burbot': 'Burbot', 'sturgeon': 'DanubeSturgeon'}
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); bpy.ops.wm.open_mainfile(filepath=src, use_scripts=False, load_ui=False)
for o in bpy.data.objects: o.select_set(False)
for k, n in KINDS.items():
    o = bpy.data.objects[n]; bpy.context.view_layer.objects.active = o; o.location = (0, 0, 0); before = len(o.data.polygons)
    m = o.modifiers.new('smooth', 'SUBSURF'); m.levels = m.render_levels = 1; m.boundary_smooth = 'PRESERVE_CORNERS'; m.uv_smooth = 'PRESERVE_BOUNDARIES'
    for u in list(o.data.uv_layers)[1:]: o.data.uv_layers.remove(u)
    for p in o.data.polygons: p.use_smooth = True
    o.select_set(True); bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    vs = [v.co for v in o.data.vertices]; xs = [v.x for v in vs]; print(k, before, 'faces, x', round(min(xs), 2), round(max(xs), 2), 'z', round(min(v.z for v in vs), 2), round(max(v.z for v in vs), 2))
    img = next(q.image for q in o.material_slots[0].material.node_tree.nodes if q.type == 'TEX_IMAGE'); img.scale(int(os.environ.get('TEX', 768)), int(os.environ.get('TEX', 768)))
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, k + '.glb'), use_selection=True, export_apply=True, export_image_format='WEBP', export_image_quality=82, export_animations=False, export_yup=True); o.select_set(False)
