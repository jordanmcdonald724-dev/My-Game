"""The owner's wolf (Wolf_Black.blend and its brothers) for the game: a film rig of 837 bones boiled down to 45, its movements baked onto
them, two levels of detail on one skeleton. bpy's python: tools/wolf.py <Wolf_Black.blend> <out.glb>   (the coats: tools/wolf_coats.py)"""
import bpy, sys, re, math
from mathutils import Matrix, Vector
SRC, OUT = sys.argv[1:3]; bpy.ops.wm.open_mainfile(filepath=SRC, use_scripts=False, load_ui=False)
sc = bpy.context.scene; rig = bpy.data.objects['Rig_Wolf']; K = rig.matrix_world.to_scale()[0]  # the size is on the empty it hangs from
for t in rig.animation_data.nla_tracks: t.mute = True
rig.hide_viewport = rig.hide_render = False; rig.hide_set(False)
# ---- the bones that stay, each with the one it hangs from
P = {'spine.005': None, 'spine.004': 'spine.005', 'spine.003': 'spine.004', 'spine.002': 'spine.003', 'spine.001': 'spine.002', 'spine': 'spine.001'}
for i in range(6, 12): P['spine.%03d' % i] = 'spine.%03d' % (i - 1)
HEAD = 'spine.011'; P['jaw'] = HEAD
for s in '.L', '.R':
    P['ear' + s] = HEAD; P['shoulder' + s] = 'spine.008'
    for base, up in (('front_', 'shoulder' + s), ('', 'spine.005')):
        for b in ('thigh', 'shin', 'foot'): P[base + b + s] = up; P[base + b + s + '.001'] = base + b + s; up = base + b + s + '.001'
        P[base + 'toe' + s] = up
def goes(n):  # where a bone's pull on the skin goes: [(bone, share)]
    s = '.L' if '.L' in n else '.R' if '.R' in n else ''
    if n in P: return [(n, 1)]
    if n.startswith('pelvis'): return [('spine.005', 1)]
    if n.startswith('breast'): return [('spine.008', 1)]
    if re.match(r'f_', n): return [('front_toe' + s, 1)]
    if re.match(r'r_', n): return [('toe' + s, 1)]
    if n.startswith('ear'): return [('ear' + s, 1)]
    if re.match(r'(lip\.B\.[LR]\.001|chin\.[LR]|jaw\.[LR]\.001)', n): return [('jaw', .5), (HEAD, .5)]
    if re.match(r'(chin|lip\.B|teeth\.B|tongue)', n): return [('jaw', 1)]
    return [(HEAD, 1)]
def pose(a, f):
    rig.animation_data.action = a
    if a and a.slots: rig.animation_data.action_slot = a.slots[0]
    sc.frame_set(int(f), subframe=f - int(f)); bpy.context.view_layer.update()
def clear():
    rig.animation_data.action = None
    for b in rig.pose.bones: b.matrix_basis = Matrix()
    bpy.context.view_layer.update()
acts = {re.sub(r'\s+', ' ', a.name.strip().lower()): a for a in bpy.data.actions}
# ---- the snarl, as a shape: the face of the angry wolf less the face at rest
clear(); hi = bpy.data.objects['Wolf_Black'] if 'Wolf_Black' in bpy.data.objects else next(o for o in bpy.data.objects if re.fullmatch(r'Wolf_[A-Z][a-z]+', o.name) and o.type == 'MESH')
lo = bpy.data.objects[hi.name + '_LOD2']
for o in (hi, lo): o.hide_viewport = False; o.hide_set(False)
for o in (hi, lo):
    for m in list(o.modifiers):
        if m.type == 'TRIANGULATE': o.modifiers.remove(m)
def shape(o): d = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); return [v.co.copy() for v in d.data.vertices]
rest = shape(hi); pose(acts['fp angry wolf'], 0); angry = shape(hi); clear()
far = max((a - b).length for a, b in zip(angry, rest)); print('snarl moves', round(far, 3), sum((a - b).length > .001 for a, b in zip(angry, rest)))
# ---- a new armature at true size
A = bpy.data.armatures.new('wolf'); new = bpy.data.objects.new('wolf', A); sc.collection.objects.link(new); bpy.context.view_layer.objects.active = new; bpy.ops.object.mode_set(mode='EDIT')
for n in P:
    b = rig.data.bones['DEF-' + n]; e = A.edit_bones.new(n.replace('.', '_')); M = b.matrix_local.copy(); e.head = M.translation * K; e.tail = M.translation * K + M.col[1].xyz.normalized() * b.length * K; e.align_roll(M.col[2].xyz)
for n, p in P.items():
    if p: A.edit_bones[n.replace('.', '_')].parent = A.edit_bones[p.replace('.', '_')]
bpy.ops.object.mode_set(mode='OBJECT'); err = max((new.data.bones[n.replace('.', '_')].matrix_local.to_3x3() - rig.data.bones['DEF-' + n].matrix_local.to_3x3().normalized()).median_scale if 0 else 0 for n in P)
for o, name in ((hi, 'hi'), (lo, 'lo')):
    me = o.data; names = [g.name for g in o.vertex_groups]; W = []
    for v in me.vertices:
        w = {}
        for g in v.groups:
            n = names[g.group]
            if n.startswith('DEF-') and g.weight > 0:
                for q, k in goes(n[4:]): w[q] = w.get(q, 0) + g.weight * k
        top = sorted(w.items(), key=lambda x: -x[1])[:4]; t = sum(x[1] for x in top) or 1; W.append([(q, x / t) for q, x in top])
    Mw = rig.matrix_world.inverted() @ o.matrix_world; S = Matrix.Scale(K, 4) @ Mw; nrm = None
    o.vertex_groups.clear(); G = {n: o.vertex_groups.new(name=n.replace('.', '_')) for n in P}
    for i, w in enumerate(W):
        for q, x in w: G[q].add([i], x, 'REPLACE')
    o.parent = None; o.matrix_world = Matrix(); me.transform(S); o.modifiers.clear(); o.name = me.name = name
    if name == 'hi':
        R3 = S.to_3x3(); o.shape_key_add(name='Basis'); k = o.shape_key_add(name='snarl')
        for i in range(len(me.vertices)):
            d = R3 @ (angry[i] - rest[i]);
            if d.length > .0004: k.data[i].co = me.vertices[i].co + d
    m = o.modifiers.new('a', 'ARMATURE'); m.object = new; o.parent = new
    for i, mt in enumerate(me.materials): q = bpy.data.materials.get(['body', 'hair'][i]) or bpy.data.materials.new(['body', 'hair'][i]); me.materials[i] = q
# ---- the movements
CLIPS = {'Idle': ('wolf idle 0_30', 2), 'Walk': ('wolf walk 1_55', 2), 'Trot': ('wolf fast walk 1_27', 1), 'Run': ('wolf run 1_18', 1), 'Sneak': ('wolf sneaking 1_64', 2), 'Howl': ('howling wolf 1_180', 3), 'Bark': ('wolf bark 1_59', 2), 'Jump': ('wolf jump 1_24', 1), 'Leap': ('wolf jump attack 1_24', 1), 'Eat': ('wolf eating 0_95', 3), 'Rest': ('wolf resting 0_83', 4), 'Sleep': ('wolf sleep 1_120', 6), 'Angry': ('angry wolf pos', 1), 'Stand': ('hard stand wolf pos', 1)}
order = list(P); new.animation_data_create(); rest_ = {n: rig.data.bones['DEF-' + n].matrix_local.normalized() for n in P}
for clip, (name, step) in CLIPS.items():
    a = acts[name]; f0, f1 = a.frame_range; F = []; f = f0
    while f < f1 - .01: F.append(f); f += step
    F.append(f1); clear(); mats = []
    for f in F: pose(a, f); mats.append({n: rig.pose.bones['DEF-' + n].matrix.normalized() for n in P})
    d = mats[-1]['spine.005'].translation - mats[0]['spine.005'].translation; lows = [m['spine.005'].translation.z * K for m in mats]; print(clip, len(F), 'frames', round((f1 - f0) / 24, 2), 's drift', [round(x * K, 2) for x in d], 'hip', round(min(lows), 2), round(max(lows), 2), 'ahead', round(max(-(m['spine.005'].translation.y - mats[0]['spine.005'].translation.y) * K for m in mats), 2))
    act = bpy.data.actions.new(clip); new.animation_data.action = act
    for i, (f, M) in enumerate(zip(F, mats)):
        t = (f - f0) / 24 * 30; L = {}
        for n in order:
            p = P[n]; w = M[n]; par = M[p] if p else None
            loc = (rest_[p].inverted() @ rest_[n]).inverted() @ (par.inverted() @ w) if p else rest_[n].inverted() @ w
            b = new.pose.bones[n.replace('.', '_')]; b.rotation_mode = 'QUATERNION'; q = loc.to_quaternion(); last = L.get(n)
            b.rotation_quaternion = q; b.keyframe_insert('rotation_quaternion', frame=t)
            if not p or i == 0 and False: 
                v = loc.translation * K; b.location = v; b.keyframe_insert('location', frame=t)
    new.animation_data.action = None
    tr = new.animation_data.nla_tracks.new(); tr.name = clip; st = tr.strips.new(clip, 0, act); tr.mute = True
    if act.slots: st.action_slot = act.slots[0]
sc.render.fps = 30; keep = {new, hi, lo}
for o in list(bpy.data.objects):
    if o not in keep: bpy.data.objects.remove(o, do_unlink=True)
for b in new.pose.bones: b.rotation_quaternion = (1, 0, 0, 0); b.location = (0, 0, 0)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_animation_mode='NLA_TRACKS', export_force_sampling=False, export_optimize_animation_size=True, export_morph=True, export_morph_normal=False, export_tangents=False, export_materials='EXPORT', export_image_format='NONE', export_yup=True, export_skins=True, export_apply=False)
import os; print('wrote', os.path.getsize(OUT) // 1024, 'KB', len(P), 'bones')
