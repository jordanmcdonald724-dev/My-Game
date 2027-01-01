"""The owner's boar for the game. It came without pictures, so its coat is painted here by body part, and the strips of hair are laid out anew,
root to tip, for one strand picture made in the game. bpy's python: tools/boar.py <boarsculpt.blend> <out.glb>"""
import bpy, sys, math
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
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
# ---- the coat: colour, and in the fourth number how long the bristles grow there
clamp = lambda x: max(0., min(1., x)); bump = lambda v, c, w: math.exp(-((v - c) / w) ** 2); mix = lambda a, b, t: tuple(x + (y - x) * t for x, y in zip(a, b))
me = body.data; uv = me.uv_layers[0].data; V = np.array([v.co for v in me.vertices]); top = V[:, 2].max(); print('size', V.min(0).round(2), V.max(0).round(2)); UV = {}
for l in me.loops: UV[l.vertex_index] = tuple(uv[l.index].uv)
G = {g.index: g.name for g in body.vertex_groups}; nose = np.array(R['nose'].translation) * s0; eyeL = np.array(R['eye_L'].translation) * s0; snout = V[:, 1].min()
col = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
for i, v in enumerate(me.vertices):
    x, y, z = v.co; w = {G[g.group]: g.weight for g in v.groups}; f = lambda *n: sum(w.get(k, 0) for k in n); u0, v0 = UV.get(i, (.5, .5)); up = clamp((z - .25) / (top - .25)); noise = .8 + .4 * (math.sin(x * 37 + y * 23) * math.sin(z * 41 - y * 17) * .5 + .5)
    hoof = clamp((.075 - z) / .025); leg = clamp((.4 - z) / .14); head = f('head', 'mouth', 'nose', 'eyelid_L', 'eyelid_R', 'ear_1_L', 'ear_2_L', 'ear_1_R', 'ear_2_R'); ear = f('ear_2_L', 'ear_2_R') + .5 * f('ear_1_L', 'ear_1_R'); disc = clamp((snout + .035 - y) / .02); muz = clamp((snout + .3 - y) / .22); eyed = bump(min(np.linalg.norm(np.array((abs(x), y, z)) - np.array((abs(eyeL[0]), eyeL[1], eyeL[2]))), 9), 0, .035)
    c = mix((.15, .108, .074), (.062, .045, .034), clamp(.15 + up * .75)); c = mix(c, (.21, .165, .12), .55 * bump(up, .38, .2) * (1 - leg)); c = mix(c, (.03, .024, .021), .9 * leg); c = mix(c, (.2, .165, .13), .5 * head * (1 - muz) * bump(z, .68, .16)); c = mix(c, (.07, .055, .047), .75 * muz); c = mix(c, (.19, .125, .11), disc); c = mix(c, (.03, .023, .02), .8 * ear + .7 * eyed); c = tuple(q * noise for q in c); L = .62 + .38 * clamp((up - .6) / .25)
    L *= (1 - .62 * leg) * (1 - .8 * muz) * (1 - .55 * ear) * (1 - .9 * eyed) * (1 - disc) * (1 - hoof) * (1 - .35 * head); c = mix(c, (.022, .02, .019), hoof)
    if u0 < .12 and v0 > .82: c, L = (.62, .55, .4), 0  # teeth
    col.data[i].color = (*c, L)
# ---- hair: each strip runs along the body, its near edge in the skin and its far edge in the air
tree = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get()); me = cards.data; n = len(me.vertices); link = [[] for _ in range(n)]
for e in me.edges: a, b = e.vertices; link[a].append(b); link[b].append(a)
far = [tree.find_nearest(v.co)[3] for v in me.vertices]; seen = [0] * n; P = np.array([v.co for v in me.vertices]); nu = np.zeros((n, 2)); col = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); strips = 0
for s in range(n):
    if seen[s]: continue
    Q = [s]; seen[s] = 1
    for a in Q:
        for b in link[a]:
            if not seen[b]: seen[b] = 1; Q.append(b)
    X = P[Q]; c = X.mean(0); D = np.linalg.svd(X - c)[2][0]; d = np.array([far[i] for i in Q]); lo, hi = np.percentile(d, 12), np.percentile(d, 88); strips += 1; run = (X - c) @ D; off = (strips * .37) % 1
    for i, r, q in zip(Q, run, d): nu[i] = (r / .16 + off, clamp((q - lo) / max(hi - lo, 1e-4))); k = .75 + .5 * ((strips * 7 % 5) / 5); col.data[i].color = (.072 * k, .054 * k, .042 * k, 1)
for l in me.loops: me.uv_layers[0].data[l.index].uv = nu[l.vertex_index]
print('strips', strips)
me = eye.data; col = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
for i in range(len(me.vertices)): col.data[i].color = (.028, .014, .008, 1)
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
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_animation_mode='NLA_TRACKS', export_force_sampling=False, export_optimize_animation_size=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True, export_image_format='NONE', export_materials='EXPORT')
import os; print('wrote', os.path.getsize(OUT) // 1024, 'KB')
