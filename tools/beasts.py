"""Prepares the owner's animals for the game: fewer triangles, smaller pictures, only the clips the game plays, under the names it knows.
python tools/beasts.py farm <00_Free_Animals folder> out   |   python tools/beasts.py cat <Leopard fbx> out"""
import bpy, sys, os
import numpy as np
mode, src, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True)
def fresh(f): bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f, use_image_search=True); return next(o for o in bpy.data.objects if o.type == 'MESH'), next(o for o in bpy.data.objects if o.type == 'ARMATURE')
def clips(names):
    for a in list(bpy.data.actions):
        k = next((v for q, v in names.items() if a.name.split('|')[1 if a.name.count('|') == 1 else 2] == q), None)
        if k: a.name = 'keep_' + k
        else: bpy.data.actions.remove(a)
    for a in list(bpy.data.actions): a.name = a.name[5:]; a.use_fake_user = True
def thin(o, tris):
    n = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if n > tris: bpy.context.view_layer.objects.active = o; m = o.modifiers.new('thin', 'DECIMATE'); m.ratio = tris / n; bpy.ops.object.modifier_move_to_index(modifier='thin', index=0); bpy.ops.object.modifier_apply(modifier='thin')
    for p in o.data.polygons: p.use_smooth = True
    return n, sum(len(p.vertices) - 2 for p in o.data.polygons)
def save(name, q=80, step=2): bpy.ops.export_scene.gltf(filepath=os.path.join(out, name + '.glb'), export_image_format='WEBP', export_image_quality=q, export_animation_mode='ACTIONS', export_yup=True, export_optimize_animation_size=True, export_frame_step=step, export_influence_nb=4); print(name, os.path.getsize(os.path.join(out, name + '.glb')) >> 10, 'KB, fps', bpy.context.scene.render.fps, [a.name for a in bpy.data.actions])
def pic(path, size, to): i = bpy.data.images.load(path); i.scale(size, size); i.file_format = 'WEBP'; i.filepath_raw = to; s = bpy.context.scene.render.image_settings; s.file_format = 'WEBP'; s.quality = 80; i.save_render(to)
if mode == 'farm':
    for f, name, keep, tris in (('Goat', 'goat', {'idle': 'Idle', 'walk': 'Walk', 'eat': 'Eat', 'run': 'Run', 'lie_down': 'Lie'}, 6500), ('Hen', 'hen', {'idle': 'Idle', 'walk': 'Walk', 'eat': 'Eat', 'run': 'Run'}, 4200), ('Duck', 'duck', {'idle': 'Idle', 'walk': 'Walk', 'eat': 'Eat', 'swim': 'Swim'}, 4200), ('Shepherd_Dog', 'dog', {'idle': 'Idle', 'walk': 'Walk', 'run': 'Run', 'sit': 'Sit', 'idle_look': 'Look'}, 6500)):
        o, r = fresh(f'{src}/3D_Models_FBX/{f}.fbx'); clips(keep); print(thin(o, tris)); im = [i for i in bpy.data.images if i.size[0]]
        for i in im: i.scale(1024, 1024)
        save(name); T = f'{src}/Textures'
        for k in sorted(os.listdir(T)):
            if k.startswith(f + '_'): bpy.context.scene.view_settings.view_transform = 'Standard'; pic(f'{T}/{k}', 768, os.path.join(out, name + k[len(f):-4].lower() + '.webp'))
else:
    o, r = fresh(src); clips({'Idle1': 'Idle', 'Walk': 'Walk', 'Run': 'Run', 'Atk1': 'Attack'}); print(thin(o, 11000)); I = {k: next(i for i in bpy.data.images if i.name.endswith(k)) for k in ('Diffuse', 'Normal', 'Opacity')}
    for i in I.values(): i.scale(1024, 1024)
    small = I['Normal']
    a = np.empty(1024 * 1024 * 4, np.float32); b = a.copy(); I['Diffuse'].pixels.foreach_get(a); I['Opacity'].pixels.foreach_get(b); a[3::4] = b[0::4]; D = bpy.data.images.new('coat', 1024, 1024, alpha=True); D.pixels.foreach_set(a); D.pack(); print('opaque part', float((b[0::4] > .5).mean()))
    small.scale(512, 512); m = bpy.data.materials.new('cat'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; P = N['Principled BSDF']; t = N.new('ShaderNodeTexImage'); t.image = D; L.new(t.outputs[0], P.inputs['Base Color']); L.new(t.outputs[1], P.inputs['Alpha']); u = N.new('ShaderNodeTexImage'); u.image = I['Normal']; u.image.colorspace_settings.name = 'Non-Color'; v = N.new('ShaderNodeNormalMap'); L.new(u.outputs[0], v.inputs['Color']); L.new(v.outputs[0], P.inputs['Normal']); P.inputs['Roughness'].default_value = .85
    for s in o.material_slots: s.material = m
    save('cat', 74, 3)
