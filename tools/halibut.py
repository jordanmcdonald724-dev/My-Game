"""The owner's halibut, from a .glb: smoothed one step like the other fish, nose to +Z, eyed side to the viewer.
Needs Blender's Python module:  python tools/halibut.py halibut.glb out_dir"""
import bpy, sys, os
src, out = sys.argv[1:3]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
o = next(q for q in bpy.data.objects if q.type == 'MESH' and len(q.data.polygons) > 100); mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
for m in list(o.modifiers): o.modifiers.remove(m)
for q in list(bpy.data.objects):
    if q != o: bpy.data.objects.remove(q)
o.vertex_groups.clear(); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
m = o.modifiers.new('smooth', 'SUBSURF'); m.levels = m.render_levels = 1; m.boundary_smooth = 'PRESERVE_CORNERS'; m.uv_smooth = 'PRESERVE_BOUNDARIES'
for p in o.data.polygons: p.use_smooth = True
vs = [v.co for v in o.data.vertices]; print([(round(min(v[i] for v in vs), 3), round(max(v[i] for v in vs), 3)) for i in range(3)])
img = next(q.image for q in o.material_slots[0].material.node_tree.nodes if q.type == 'TEX_IMAGE'); print(tuple(img.size)); img.scale(768, 768)
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'halibut.glb'), use_selection=True, export_apply=True, export_image_format='WEBP', export_image_quality=82, export_animations=False, export_yup=True)
