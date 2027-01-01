"""One animal out of the owner's Unity packs (SK_Name.FBX and its Name@Movement.FBX files) as one model for the game: true size, chosen movements baked in.
bpy's python: tools/pack_animal.py <SK_*.FBX> <out.glb> Idle=IdleBreathe Walk=Walk ... [lod=LOD0]
Where a movement has a twin with the way it travels (_RM), its real speed is printed. Its pictures: tools/pack_coat.py"""
import bpy, sys, os, glob, re
from mathutils import Matrix
SK, OUT, *REST = sys.argv[1:]; opt = dict(a.split('=') for a in REST); LOD = opt.pop('lod', 'LOD0'); DIR = os.path.dirname(SK); STEM = os.path.basename(SK)[3:-4]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def load(f):
    old = set(bpy.data.objects); bpy.ops.wm.fbx_import(filepath=f); new = [o for o in bpy.data.objects if o not in old]; return next(o for o in new if o.type == 'ARMATURE'), [o for o in new if o.type == 'MESH']
rig, meshes = load(SK); sc.frame_set(1); K = rig.matrix_world.to_scale()[0]; T = rig.matrix_world.to_3x3().normalized().to_4x4(); names = [b.name for b in rig.data.bones]; par = {b.name: b.parent and b.parent.name for b in rig.data.bones}; safe = lambda n: re.sub(r'\W+', '_', n).strip('_')
true = lambda m: Matrix.Translation(T @ (m.translation * K)) @ (T.to_3x3() @ m.to_3x3().normalized()).to_4x4()
R = {b.name: true(b.matrix_local) for b in rig.data.bones}; body = next(o for o in meshes if LOD in o.name)
A = bpy.data.armatures.new(STEM); new = bpy.data.objects.new(STEM, A); sc.collection.objects.link(new); bpy.context.view_layer.objects.active = new; bpy.ops.object.mode_set(mode='EDIT')
for n in names: e = A.edit_bones.new(safe(n)); e.head = R[n].translation; e.tail = e.head + R[n].col[1].xyz * .1; e.align_roll(R[n].col[2].xyz)
for n in names:
    if par[n]: A.edit_bones[safe(n)].parent = A.edit_bones[safe(par[n])]
bpy.ops.object.mode_set(mode='OBJECT')
me = body.data; W = body.matrix_world.copy(); body.parent = None; me.transform(W); body.matrix_world = Matrix(); body.modifiers.clear(); body.name = me.name = 'body'; m = body.modifiers.new('a', 'ARMATURE'); m.object = new; body.parent = new
for g in body.vertex_groups: g.name = safe(g.name)
for i, q in enumerate(me.materials): k = 'hair' if re.search('fur|hair|mane', q.name, re.I) else 'body'; me.materials[i] = bpy.data.materials.get(k) or bpy.data.materials.new(k)
print(STEM, len(me.polygons), 'faces', len(names), 'bones, size', [round(x, 2) for x in body.dimensions])
new.animation_data_create(); rest = {n: R[par[n]].inverted() @ R[n] if par[n] else R[n] for n in names}; FPS = sc.render.fps
for clip, src in opt.items():
    f = f'{DIR}/{STEM}@{src}.FBX'
    if not os.path.exists(f): print('MISSING', src); continue
    r, x = load(f); act = r.animation_data.action; f0, f1 = act.frame_range; n_ = int(f1 - f0); step = 1 if n_ <= 32 else 2 if n_ <= 80 else 3; F = list(range(int(f0), int(f1), step)) + [int(f1)]; out = bpy.data.actions.new('C_' + clip); new.animation_data.action = out; P = []
    for fr in F: sc.frame_set(fr); bpy.context.view_layer.update(); P.append({n: true(r.pose.bones[n].matrix) for n in names})
    L = [{n: rest[n].inverted() @ ((M[par[n]].inverted() if par[n] else Matrix()) @ M[n]) for n in names} for M in P]; moving = [n for n in names if max((l[n].translation).length for l in L) > .004]
    for fr, l in zip(F, L):
        for n in names:
            b = new.pose.bones[safe(n)]; b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = l[n].to_quaternion(); b.keyframe_insert('rotation_quaternion', frame=(fr - f0) / FPS * 30)
            if n in moving: b.location = l[n].translation; b.keyframe_insert('location', frame=(fr - f0) / FPS * 30)
    secs = (f1 - f0) / FPS; speed = ''; g = f[:-4] + '_RM.FBX'
    if os.path.exists(g): r2, x2 = load(g); a2 = r2.animation_data.action.frame_range; D = []; [(sc.frame_set(int(q)), bpy.context.view_layer.update(), D.append((r2.matrix_world @ r2.pose.bones[names[1]].matrix).translation.copy())) for q in a2]; speed = f'travels {(D[1] - D[0]).length / secs:.2f} m/s'; [bpy.data.objects.remove(o, do_unlink=True) for o in [r2] + x2]
    print(' ', clip, '<-', src, len(F), 'of', n_, 'frames', round(secs, 2), 's', speed, 'moving:', len(moving)); new.animation_data.action = None; tr = new.animation_data.nla_tracks.new(); tr.name = clip; st = tr.strips.new(clip, 0, out); tr.mute = True
    if out.slots: st.action_slot = out.slots[0]
    for o in [r] + x: bpy.data.objects.remove(o, do_unlink=True)
sc.render.fps = 30
for o in list(bpy.data.objects):
    if o not in (new, body): bpy.data.objects.remove(o, do_unlink=True)
for b in new.pose.bones: b.rotation_quaternion = (1, 0, 0, 0); b.location = (0, 0, 0)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_animation_mode='NLA_TRACKS', export_force_sampling=False, export_optimize_animation_size=True, export_image_format='NONE', export_materials='EXPORT'); print('wrote', os.path.getsize(OUT) // 1024, 'KB')
