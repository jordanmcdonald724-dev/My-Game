"""Gives a standing or lying statue from the owner's farm pack a skeleton and movements. bpy's python:
tools/statue_rig.py <pack.blend> <object> <out.glb> <faces> <doe.glb>
JOINTS says where its joints are, seen from the side: how far ahead and how high, in metres. The legs then find their own middle. The walk, the
breathing and the looking about come from the doe, as turns of each bone; grazing is worked out so that the mouth reaches the grass."""
import bpy, sys, math, os
import numpy as np
from mathutils import Matrix, Vector, Quaternion
SRC, OBJ, OUT, FACES, DOE = sys.argv[1:6]
def cow(f, b, head=0, tail=((-1., 1.38), (-1.08, 1.1), (-1.12, .75), (-1.14, .42))): return dict(pelvis=(-.75 + b, 1.24), spine=(-.25, 1.2), chest=(.2, 1.2), neck0=(.38, 1.2), neck1=(.58, 1.23), neck2=(.73, 1.3), head=(.84 + head, 1.4), muzzle=(1.12 + head, 1.04), jaw=(.92 + head, 1.2), chin=(1.08 + head, 1.02), tail=tail, front=[(.36 + f, 1.2), (.46 + f, .95), (.38 + f, .68), (.4 + f, .42), (.42 + f, .14), (.5 + f, .02)], hind=[(-.72 + b, 1.08), (-.6 + b, .78), (-.88 + b, .5), (-.82 + b, .14), (-.72 + b, .02)])
JOINTS = {
  'Cow_5': cow(.03, 0), 'Cow_2': cow(-.06, -.12, -.03, ((-1.06, 1.38), (-1.1, 1.05), (-1.1, .7), (-1.08, .35))),
  'Bull_2': dict(pelvis=(-.85, 1.26), spine=(-.25, 1.22), chest=(.2, 1.22), neck0=(.4, 1.22), neck1=(.6, 1.22), neck2=(.77, 1.26), head=(.9, 1.34), muzzle=(1.2, .99), jaw=(.99, 1.12), chin=(1.14, .96), tail=((-1.17, 1.35), (-1.2, 1.), (-1.2, .62), (-1.19, .32)), front=[(.3, 1.22), (.42, .95), (.32, .7), (.32, .42), (.33, .14), (.42, .02)], hind=[(-.85, 1.1), (-.76, .8), (-1.08, .5), (-1.04, .14), (-.94, .02)]),
  'Calf_2': dict(pelvis=(-.4, .79), spine=(-.13, .76), chest=(.08, .76), neck0=(.17, .76), neck1=(.27, .77), neck2=(.35, .82), head=(.42, .9), muzzle=(.6, .73), jaw=(.47, .8), chin=(.58, .71), tail=((-.55, .87), (-.6, .7), (-.61, .55), (-.62, .44)), front=[(.17, .75), (.24, .6), (.17, .46), (.17, .28), (.19, .09), (.24, .015)], hind=[(-.4, .68), (-.33, .5), (-.5, .33), (-.47, .09), (-.4, .015)]),
  'Cow_3': dict(pelvis=(-.75, .5), spine=(-.25, .55), chest=(.2, .6), neck0=(.38, .65), neck1=(.58, .72), neck2=(.72, .8), head=(.82, .92), muzzle=(1.07, .56), jaw=(.9, .7), chin=(1.02, .52), tail=((-1., .6), (-1.1, .35), (-1.05, .12))),
  'Calf_1': dict(pelvis=(-.42, .24), spine=(-.13, .28), chest=(.08, .3), neck0=(.17, .33), neck1=(.27, .37), neck2=(.34, .42), head=(.4, .5), muzzle=(.58, .32), jaw=(.45, .4), chin=(.55, .3), tail=((-.55, .3), (-.58, .15), (-.55, .05))),
  'Sheep_1': dict(pelvis=(-.42, .72), spine=(-.13, .7), chest=(.12, .7), neck0=(.2, .71), neck1=(.28, .75), neck2=(.35, .8), head=(.42, .86), muzzle=(.61, .7), jaw=(.47, .76), chin=(.58, .66), tail=((-.57, .76), (-.6, .71), (-.615, .67), (-.615, .63)), front=[(.15, .7), (.24, .55), (.18, .42), (.2, .27), (.21, .09), (.25, .015)], hind=[(-.43, .62), (-.36, .46), (-.56, .32), (-.53, .09), (-.46, .015)]),
  'Lamb_1': dict(pelvis=(-.23, .4), spine=(-.07, .39), chest=(.05, .39), neck0=(.09, .4), neck1=(.14, .43), neck2=(.18, .46), head=(.21, .5), muzzle=(.31, .4), jaw=(.24, .43), chin=(.29, .38), tail=((-.29, .42), (-.31, .35), (-.32, .28), (-.32, .22)), front=[(.07, .39), (.13, .31), (.1, .25), (.11, .16), (.11, .055), (.14, .01)], hind=[(-.23, .35), (-.19, .27), (-.28, .19), (-.24, .055), (-.19, .01)]),
  'Sheep_2': dict(pelvis=(-.45, .36), spine=(-.13, .38), chest=(.12, .42), neck0=(.25, .46), neck1=(.33, .5), neck2=(.4, .55), head=(.47, .63), muzzle=(.72, .48), jaw=(.54, .53), chin=(.68, .44), tail=((-.58, .25), (-.66, .15), (-.72, .11))),
  'Lamb_2': dict(pelvis=(-.18, .15), spine=(-.05, .16), chest=(.05, .17), neck0=(.08, .19), neck1=(.11, .22), neck2=(.13, .25), head=(.15, .3), muzzle=(.21, .23), jaw=(.17, .26), chin=(.2, .22), tail=((-.24, .12), (-.27, .07), (-.28, .03))),
  'Pig_3': dict(face=1., pelvis=(-.45, .72), spine=(-.12, .72), chest=(.15, .7), neck0=(.25, .7), neck1=(.35, .71), neck2=(.43, .72), head=(.5, .74), muzzle=(.78, .6), jaw=(.55, .6), chin=(.72, .55), tail=((-.66, .84), (-.72, .86), (-.76, .88), (-.78, .92)), front=[(.17, .72), (.25, .56), (.19, .42), (.21, .26), (.23, .09), (.3, .015)], hind=[(-.47, .62), (-.4, .46), (-.6, .3), (-.57, .09), (-.5, .015)]),
  'Pig_2': dict(pelvis=(-.5, .3), spine=(-.15, .33), chest=(.12, .36), neck0=(.25, .38), neck1=(.34, .4), neck2=(.42, .42), head=(.48, .46), muzzle=(.78, .34), jaw=(.54, .33), chin=(.7, .26), tail=((-.7, .34), (-.76, .38), (-.78, .42))),
  'Piglet_2': dict(face=1., pelvis=(-.18, .31), spine=(-.05, .31), chest=(.06, .31), neck0=(.1, .31), neck1=(.14, .31), neck2=(.17, .315), head=(.2, .32), muzzle=(.31, .26), jaw=(.22, .26), chin=(.28, .24), tail=((-.25, .35), (-.28, .36), (-.3, .37), (-.31, .38)), front=[(.07, .31), (.1, .24), (.07, .18), (.08, .11), (.08, .04), (.11, .008)], hind=[(-.18, .27), (-.15, .2), (-.235, .13), (-.225, .04), (-.195, .008)]),
  'Piglet_1': dict(pelvis=(-.2, .12), spine=(-.06, .13), chest=(.05, .14), neck0=(.1, .15), neck1=(.13, .16), neck2=(.16, .17), head=(.19, .19), muzzle=(.32, .14), jaw=(.21, .13), chin=(.29, .11), tail=((-.27, .14), (-.3, .15), (-.32, .16))),
  'Donkey_3': dict(pelvis=(-.55, .93), spine=(-.17, .9), chest=(.1, .88), neck0=(.22, .9), neck1=(.35, 1.), neck2=(.47, 1.08), head=(.58, 1.15), muzzle=(.85, .82), jaw=(.64, .95), chin=(.78, .77), tail=((-.78, .98), (-.84, .78), (-.86, .58), (-.87, .38)), front=[(.1, .93), (.24, .75), (.15, .56), (.17, .36), (.17, .12), (.24, .02)], hind=[(-.55, .82), (-.46, .6), (-.68, .4), (-.65, .12), (-.55, .02)]),
  'Donkey_1': dict(pelvis=(-.5, .38), spine=(-.15, .42), chest=(.1, .45), neck0=(.2, .5), neck1=(.3, .58), neck2=(.38, .66), head=(.45, .74), muzzle=(.7, .42), jaw=(.5, .53), chin=(.64, .38), tail=((-.7, .3), (-.74, .15), (-.72, .04))),
  'Goat_5': dict(pelvis=(-.25, .7), spine=(0, .68), chest=(.22, .66), neck0=(.32, .68), neck1=(.4, .73), neck2=(.47, .8), head=(.54, .9), muzzle=(.78, .8), jaw=(.6, .8), chin=(.73, .76), tail=((-.42, .72), (-.55, .74), (-.66, .74), (-.78, .72)), front=[(.25, .72), (.37, .55), (.3, .42), (.31, .28), (.33, .09), (.39, .015)], hind=[(-.25, .6), (-.18, .46), (-.35, .32), (-.33, .09), (-.26, .015)]),
  'Goat_2': dict(pelvis=(-.25, .28), spine=(0, .3), chest=(.2, .32), neck0=(.31, .36), neck1=(.38, .42), neck2=(.45, .48), head=(.52, .56), muzzle=(.67, .45), jaw=(.55, .46), chin=(.63, .42), tail=((-.42, .27), (-.52, .25), (-.6, .21))),
  'Baby_Goat_3': dict(pelvis=(-.12, .33), spine=(-.01, .32), chest=(.08, .32), neck0=(.12, .33), neck1=(.16, .36), neck2=(.19, .39), head=(.22, .43), muzzle=(.32, .37), jaw=(.24, .38), chin=(.3, .35), tail=((-.2, .38), (-.25, .4), (-.29, .42), (-.32, .43)), front=[(.09, .33), (.14, .26), (.12, .2), (.125, .13), (.13, .045), (.16, .01)], hind=[(-.12, .28), (-.09, .22), (-.2, .15), (-.195, .045), (-.165, .01)]),
  'Baby_Goat_1': dict(pelvis=(-.13, .1), spine=(-.02, .12), chest=(.07, .13), neck0=(.11, .15), neck1=(.14, .18), neck2=(.17, .21), head=(.2, .25), muzzle=(.31, .2), jaw=(.22, .2), chin=(.28, .17), tail=((-.2, .12), (-.26, .14), (-.31, .16)))}
J = JOINTS[OBJ]; LIES = 'front' not in J; B3 = lambda q, x=0.: Vector((x, -q[0], q[1]))  # the animal looks along -y here
bpy.ops.wm.open_mainfile(filepath=SRC, use_scripts=False, load_ui=False); sc = bpy.context.scene; o = bpy.data.objects[OBJ]
for q in list(bpy.data.objects):
    if q is not o: bpy.data.objects.remove(q, do_unlink=True)
me = o.data; W = o.matrix_world.copy(); W.translation = (0, 0, 0); me.transform(W); o.matrix_world = Matrix(); o.parent = None; bpy.context.view_layer.objects.active = o; o.select_set(True)
m = o.modifiers.new('d', 'DECIMATE'); m.ratio = int(FACES) / len(me.polygons); bpy.ops.object.modifier_apply(modifier='d'); V = np.array([v.co for v in me.vertices]); print(OBJ, len(me.polygons), 'faces', [round(x, 2) for x in np.ptp(V, axis=0)])
# ---- the skeleton
H, P, T = {}, {}, {}  # where each bone starts, hangs from, and ends
def bone(n, a, b, p): H[n], T[n], P[n] = a, b, p
for n, t, p in (('pelvis', 'spine', None), ('spine', 'chest', 'pelvis'), ('chest', 'neck0', 'spine'), ('neck0', 'neck1', 'chest'), ('neck1', 'neck2', 'neck0'), ('neck2', 'head', 'neck1'), ('head', 'muzzle', 'neck2'), ('jaw', 'chin', 'head')): bone(n, B3(J[n]), B3(J[t]), p)
for i in range(len(J['tail']) - 1): bone(f'tail{i}', B3(J['tail'][i]), B3(J['tail'][i + 1]), f'tail{i - 1}' if i else 'pelvis')
big = min(1.1, J['head'][1] / 1.4)
def middle(q, s):  # the middle of a leg at this height
    k = (V[:, 0] * s > .015 * big) & (abs(V[:, 2] - q[1]) < .035 * big) & (abs(V[:, 1] + q[0]) < .16 * big); return V[k].mean(0) if k.sum() > 5 else np.array([s * .14 * big, -q[0], q[1]])
if not LIES:
    for s, side in ((1, 'L'), (-1, 'R')):
        for kind, names, root in (('front', ('blade', 'arm', 'fore', 'shank', 'hoof'), 'chest'), ('hind', ('thigh', 'calf', 'hock', 'foot'), 'pelvis')):
            L = J[kind]; pts = []; low = next(i for i, q in enumerate(L) if q[1] < L[0][1] * .62)
            for i, q in enumerate(L): c = middle(q, s); pts.append([c[0], c[1] if i >= low else -q[0], q[1]])
            for i in range(low): pts[i][0] = pts[low][0] * (.9 if i else .75)
            pts[-1][1] = -(-pts[-2][1] + (L[-1][0] - L[-2][0])); up = root
            for i, n in enumerate(names): nm = f'{n}_{side}'; bone(nm, Vector(pts[i]), Vector(pts[i + 1]), up); up = nm
A = bpy.data.armatures.new(OBJ); rig = bpy.data.objects.new(OBJ + '_rig', A); sc.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
for n in H: e = A.edit_bones.new(n); e.head, e.tail = H[n], T[n]; e.align_roll(Vector((1, 0, 0)))
for n in H:
    if P[n]: A.edit_bones[n].parent = A.edit_bones[P[n]]
bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig; bpy.ops.object.parent_set(type='ARMATURE_AUTO')
G = {g.index: g.name for g in o.vertex_groups}; bare = [v.index for v in me.vertices if sum(g.weight for g in v.groups) < .05]; print('bones', len(H), 'skin without a bone', len(bare))
if bare:  # the heat did not reach these: they follow the nearest bone
    seg = [(n, np.array(H[n]), np.array(T[n])) for n in H]
    for i in bare:
        c = V[i]; best = min(seg, key=lambda q: np.linalg.norm(c - q[1] - (q[2] - q[1]) * np.clip(np.dot(c - q[1], q[2] - q[1]) / max(1e-6, np.dot(q[2] - q[1], q[2] - q[1])), 0, 1))); o.vertex_groups[best[0]].add([i], 1, 'REPLACE')
# ---- the doe's movements, as turns from her standing still
old = set(bpy.data.objects); oa = set(bpy.data.actions); bpy.ops.import_scene.gltf(filepath=DOE); D = next(q for q in bpy.data.objects if q not in old and q.type == 'ARMATURE'); ACT = {a.name.split('_')[0].split('.')[0]: a for a in bpy.data.actions if a not in oa}; print('doe has', sorted(ACT))
find = lambda e: next(b.name for b in D.data.bones if b.name.replace('__', '_').endswith(e)); MAP = {'pelvis': 'Pelvis', 'spine': 'Spine', 'chest': 'Spine1', 'neck0': 'Neck', 'neck1': 'Neck1', 'neck2': 'Neck2', 'head': 'Head', 'tail0': 'Tail', 'tail1': 'Tail1', 'tail2': 'Tail2'}
for s in 'LR': MAP.update({f'blade_{s}': f'{s}_Clavicle', f'arm_{s}': f'{s}_UpperArm', f'fore_{s}': f'{s}_Forearm', f'shank_{s}': f'{s}_Hand', f'hoof_{s}': f'{s}_Finger0', f'thigh_{s}': f'{s}_Thigh', f'calf_{s}': f'{s}_Calf', f'hock_{s}': f'{s}_HorseLink', f'foot_{s}': f'{s}_Foot'})
MAP = {k: find(v) for k, v in MAP.items() if k in H}; WD = D.matrix_world; still = {b.name: (WD @ b.matrix_local) for b in D.data.bones}; size = H['pelvis'].z / still[MAP['pelvis']].translation.z
def doe(clip, t):  # every bone's turn away from rest, in the world, and how the body rises and falls
    a = ACT[clip]; D.animation_data_create(); D.animation_data.action = a
    if a.slots: D.animation_data.action_slot = a.slots[0]
    f0, f1 = a.frame_range; f = f0 + (f1 - f0) * (t % 1); sc.frame_set(int(f), subframe=f - int(f)); bpy.context.view_layer.update(); R = {}
    for k, b in MAP.items(): R[k] = (WD @ D.pose.bones[b].matrix).to_quaternion() @ still[b].to_quaternion().inverted()
    return R, ((WD @ D.pose.bones[MAP['pelvis']].matrix).translation - still[MAP['pelvis']].translation) * size
secs = lambda c: (ACT[c].frame_range[1] - ACT[c].frame_range[0]) / sc.render.fps
NO = Quaternion(); part = lambda q, k: NO.slerp(q, k) if k <= 1 else q; turn = lambda a, ax=(1, 0, 0): Quaternion(ax, a); rest = {b.name: b.matrix_local.copy() for b in A.bones}; order = list(H)
def place(R, up):  # from turns in the world to each bone's own, and where the mouth ends up
    M, Q = {}, {}
    for n in order:
        r = R.get(n); r = r if r is not None else (M[P[n]].to_quaternion() @ rest[P[n]].to_quaternion().inverted() if P[n] else NO); w = (r @ rest[n].to_quaternion()).to_matrix().to_4x4(); w.translation = M[P[n]] @ (rest[P[n]].inverted() @ rest[n].translation) if P[n] else rest[n].translation + up; M[n] = w; l = rest[P[n]].inverted() @ rest[n] if P[n] else rest[n]; g = M[P[n]].inverted() @ w if P[n] else w; Q[n] = l.inverted() @ g
    return Q, M['head'] @ (rest['head'].inverted() @ T['head'])
# grazing: the neck goes down as far as the mouth needs, while the face stays pointing at the grass just ahead and never back at the legs
tall = J['head'][1]; BEND = dict(chest=.16, neck0=.8, neck1=1., neck2=.95); slant = math.atan2(J['head'][1] - J['muzzle'][1], J['muzzle'][0] - J['head'][0])
def graze(k): return {**{n: turn(v * k) for n, v in BEND.items()}, 'head': turn(J.get('face', 1.42) - slant)}
goal = .06 * tall; down = min((abs(place(graze(k), Vector())[1].z - goal), k) for k in np.arange(.2, 1.42, .02))[1] if not LIES else 0; print('grazing bend', round(float(down), 2), 'mouth at', round(place(graze(down), Vector())[1].z, 2)) if not LIES else None
def swish(R, t, k=1., n=1):
    for i in range(3):
        if f'tail{i}' in H: a = math.sin(2 * math.pi * (t * n - i * .11)) * .2 * k * (1 + i * .5); R[f'tail{i}'] = turn(a, (0, 1, 0)) @ turn(-.03 * k * i)
    return R
chew = lambda R, t, n: R.__setitem__('jaw', R.get('head', NO) @ turn(.05 + .05 * math.sin(2 * math.pi * t * n)) @ turn(.05 * math.cos(2 * math.pi * t * n), (0, 1, 0)))
NECK = ('chest', 'neck0', 'neck1', 'neck2', 'head'); none = Vector()
def idle(t): R, u = ({}, none) if LIES else doe('Idle', t * 3); R = {k: part(q, .6) for k, q in R.items()}; swish(R, t, .8, 2); chew(R, t, 5 if LIES else 0) if LIES else None; return R, u * .5
def look(t):  # to one side, a while, and then the other
    hold = lambda a, b, c, d: min(1, max(0, (t - a) / (b - a))) * min(1, max(0, (d - t) / (d - c))); e = lambda x: x * x * (3 - 2 * x); y = .62 * e(hold(.06, .18, .36, .48)) - .5 * e(hold(.54, .64, .82, .95)); up = -.1 * abs(y) / .6; R, u = idle(t); S = {'neck0': .3, 'neck1': .55, 'neck2': .8, 'head': 1.15}
    for n, k in S.items(): R[n] = turn(y * k, (0, 0, 1)) @ turn(up * k) @ R.get(n, NO)
    chew(R, t, 6) if LIES else None; return R, u
def walk(t):
    R, u = doe('Walk', t); R = {n: part(q, .55 if n in NECK else .92) for n, q in R.items()}; nod = .05 * math.sin(4 * math.pi * t); R['neck0'] = R['neck0'] @ turn(.1 + nod); return swish(R, t, .5), u * .8
def eat(t):
    k = down * (1 + .035 * math.sin(2 * math.pi * t) + .02 * math.sin(6 * math.pi * t)); R = graze(k); s = .16 * math.sin(2 * math.pi * t); R = {n: turn(s * {'chest': .1, 'neck0': .5, 'neck1': .8}.get(n, 1), (0, 0, 1)) @ q for n, q in R.items()}; chew(R, t, 7); return swish(R, t, 1, 2), none
rig.animation_data_create(); made = []
for clip, fn, dur, n in ([('Idle', idle, 6, 36), ('Look', look, 7.6, 48), ('Walk', walk, None, 24), ('Eat', eat, 5.6, 56)] if not LIES else [('Idle', idle, 6, 48), ('Look', look, 9, 54)]):
    dur = dur or secs('Walk') * 1.15; act = bpy.data.actions.new('C_' + clip); K = []
    for i in range(n + 1): R, u = fn(i / n); K.append(place(R, u)[0])
    rig.animation_data.action = act
    for i, Q in enumerate(K):
        for b in order:
            pb = rig.pose.bones[b]; pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = Q[b].to_quaternion(); pb.keyframe_insert('rotation_quaternion', frame=i / n * dur * 30)
            if not P[b]: pb.location = Q[b].translation; pb.keyframe_insert('location', frame=i / n * dur * 30)
    rig.animation_data.action = None; tr = rig.animation_data.nla_tracks.new(); tr.name = clip; st = tr.strips.new(clip, 0, act); tr.mute = True; made.append(f'{clip} {dur:.1f}s')
    if act.slots: st.action_slot = act.slots[0]
print(', '.join(made), 'size beside the doe', round(size, 3)); sc.render.fps = 30
for q in list(bpy.data.objects):
    if q not in (o, rig): bpy.data.objects.remove(q, do_unlink=True)
for b in rig.pose.bones: b.rotation_quaternion = (1, 0, 0, 0); b.location = (0, 0, 0)
me.materials.clear(); me.materials.append(bpy.data.materials.new('body')); o.name = me.name = 'body'
for p in me.polygons: p.material_index = 0; p.use_smooth = True
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_animation_mode='NLA_TRACKS', export_force_sampling=False, export_optimize_animation_size=True, export_image_format='NONE', export_materials='EXPORT'); print('wrote', os.path.getsize(OUT) // 1024, 'KB')
