"""The owner's boar for the game: both halves in one piece, its own skin layout, five movements. Its pictures: tools/boar_coats.py.
bpy's python: tools/boar.py <boarsculpt.blend> <out.glb>"""
import bpy, sys
import numpy as np
from mathutils import Matrix, Vector
SRC, OUT = sys.argv[1:3]; bpy.ops.wm.open_mainfile(filepath=SRC, use_scripts=False, load_ui=False); sc = bpy.context.scene
rig = bpy.data.objects['Armature']; K = .01; sc.frame_set(1)
def flat(o):  # both halves, in one piece
    bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    for m in list(o.modifiers):
        if m.type == 'MIRROR': bpy.ops.object.modifier_apply(modifier=m.name)
        elif m.type == 'ARMATURE': o.modifiers.remove(m)
body, cards, eye = (bpy.data.objects[n] for n in ('BoarHairCards', 'BoarBody', 'BoarEye'))  # the first two names are the wrong way round
for o in (body, cards, eye): flat(o)
bones = [b.name for b in rig.data.bones]; R = {b.name: b.matrix_local.normalized() for b in rig.data.bones}; par = {b.name: b.parent and b.parent.name for b in rig.data.bones}
A = bpy.data.armatures.new('boar'); new = bpy.data.objects.new('boar', A); sc.collection.objects.link(new); bpy.context.view_layer.objects.active = new; bpy.ops.object.mode_set(mode='EDIT')
W0 = rig.matrix_world.normalized(); s0 = rig.matrix_world.to_scale()[0] * K
for n in bones:
    e = A.edit_bones.new(n); M = R[n]; e.head = M.translation * s0; e.tail = e.head + M.col[1].xyz * max(.01, rig.data.bones[n].length * s0); e.align_roll(M.col[2].xyz)
for n in bones:
    if par[n]: A.edit_bones[n].parent = A.edit_bones[par[n]]
bpy.ops.object.mode_set(mode='OBJECT')
for o, name in ((body, 'body'), (cards, 'hair'), (eye, 'eye')):
    me = o.data; me.transform(Matrix.Scale(s0, 4) @ rig.matrix_world.inverted() @ o.matrix_world); o.parent = None; o.matrix_world = Matrix(); o.name = me.name = name; m = o.modifiers.new('a', 'ARMATURE'); m.object = new; o.parent = new
    for p in me.polygons: p.use_smooth = True; p.material_index = 0
    me.materials.clear(); me.materials.append(bpy.data.materials.new(name))
# ---- the movements
new.animation_data_create(); rest = {n: (R[par[n]].inverted() @ R[n] if par[n] else R[n]) for n in bones}; FPS = sc.render.fps; print('fps', FPS); acts = {a.name: a for a in bpy.data.actions}
for name, step in (('Idle', 4), ('IdleRandom', 3), ('Walk', 2), ('Run', 1), ('Alert', 3)):
    a = acts[name]; rig.animation_data_create(); rig.animation_data.action = a
    if a.slots: rig.animation_data.action_slot = a.slots[0]
    f0, f1 = a.frame_range; F = list(np.arange(f0, f1 - .01, step)) + [f1]; act = bpy.data.actions.new('C_' + name); new.animation_data.action = act; H = []
    for f in F:
        sc.frame_set(int(f)); bpy.context.view_layer.update(); M = {n: rig.pose.bones[n].matrix.normalized() for n in bones}; t = (f - f0) / FPS * 30; H.append(M['Spine_base'].translation * s0)
        for n in bones:
            l = rest[n].inverted() @ ((M[par[n]].inverted() if par[n] else Matrix()) @ M[n]); b = new.pose.bones[n]; b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = l.to_quaternion(); b.keyframe_insert('rotation_quaternion', frame=t)
            if n in ('root_bone', 'Spine_base'): b.location = l.translation * s0; b.keyframe_insert('location', frame=t)
    print(name, len(F), 'frames', round((f1 - f0) / FPS, 2), 's, moves', [round(x, 2) for x in H[-1] - H[0]], 'hip', round(min(h.z for h in H), 2), round(max(h.z for h in H), 2))
    new.animation_data.action = None; tr = new.animation_data.nla_tracks.new(); tr.name = name; st = tr.strips.new(name, 0, act); tr.mute = True
    if act.slots: st.action_slot = act.slots[0]
sc.render.fps = 30
for o in list(bpy.data.objects):
    if o not in (new, body, cards, eye): bpy.data.objects.remove(o, do_unlink=True)
for b in new.pose.bones: b.rotation_quaternion = (1, 0, 0, 0); b.location = (0, 0, 0)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_animation_mode='NLA_TRACKS', export_force_sampling=False, export_optimize_animation_size=True, export_image_format='NONE', export_materials='EXPORT')
import os; print('wrote', os.path.getsize(OUT) // 1024, 'KB')
