"""Gives the owner's horse a skeleton. It came as one still shape in mid-gallop: bones are laid along its legs, neck and tail as they lie, every
point is bound to the nearest, and the clips turn them into a standing, grazing, walking and galloping horse.
python tools/horse.py horse.blend out.glb [preview dir]     (horse.blend: the owner's model, thinned to 16,000 triangles)"""
import bpy, sys, math, os
import numpy as np
from mathutils import Matrix, Vector
src, out = sys.argv[1:3]; bpy.ops.wm.open_mainfile(filepath=src); o = next(q for q in bpy.data.objects if q.type == 'MESH')
for q in list(bpy.data.objects):
    if q is not o: bpy.data.objects.remove(q)
SX = .115                                                                     # legs stand this far out from the middle
B = {'Hips': (None, (0, .30, .16), (0, .12, .14)), 'Spine': ('Hips', (0, .12, .14), (0, -.12, .12)), 'Chest': ('Spine', (0, -.12, .12), (0, -.40, .16)), 'Neck': ('Chest', (0, -.40, .16), (0, -.55, .33)), 'Neck2': ('Neck', (0, -.55, .33), (0, -.70, .47)), 'Head': ('Neck2', (0, -.70, .47), (0, -.92, .22)), 'Tail': ('Hips', (0, .46, .14), (0, .62, .06)), 'Tail2': ('Tail', (0, .62, .06), (0, .72, -.10)), 'Tail3': ('Tail2', (0, .72, -.10), (0, .92, -.17))}
F = {'L': [(-.36, .06), (-.46, -.11), (-.665, -.24), (-.745, -.47), (-.765, -.575)], 'R': [(-.36, .06), (-.45, -.11), (-.605, -.25), (-.47, -.395), (-.35, -.43)]}
H = {'L': [(.34, .10), (.215, -.09), (.335, -.30), (.235, -.50), (.165, -.585)], 'R': [(.33, .10), (.165, -.10), (.185, -.32), (-.045, -.50), (-.085, -.585)]}
for s, x in (('L', SX), ('R', -SX)):
    for nm, P, par in (('F', F, 'Chest'), ('H', H, 'Hips')):
        for i, k in enumerate(('Upper', 'Lower', 'Cannon', 'Foot')): B[nm + k + s] = (par if i == 0 else nm + ('Upper', 'Lower', 'Cannon')[i - 1] + s, (x, *P[s][i]), (x, *P[s][i + 1]))
arm = bpy.data.armatures.new('Horse'); rig = bpy.data.objects.new('Horse', arm); bpy.context.scene.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig; rig.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
for n, (p, a, b) in B.items(): e = arm.edit_bones.new(n); e.head = a; e.tail = b; e.align_roll(Vector((1, 0, 0)).cross((Vector(b) - Vector(a)).normalized()))
for n, (p, *_) in B.items():
    if p: arm.edit_bones[n].parent = arm.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
# ---- every point to its bones: by distance along each, legs only on their own side and below the body
V = np.array([v.co for v in o.data.vertices]); N = list(B); W = np.zeros((len(V), len(N)))
R = {'Hips': .26, 'Spine': .27, 'Chest': .27, 'Neck': .17, 'Neck2': .13, 'Head': .11, 'Tail': .06, 'Tail2': .08, 'Tail3': .09}
def seg(a, b): a, b = np.array(a), np.array(b); t = np.clip(((V - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); return np.linalg.norm(V - a - t[:, None] * (b - a), axis=1)
for i, n in enumerate(N):
    _, a, b = B[n]; leg = n[-1] in 'LR' and n[0] in 'FH' and n not in ('Hips', 'Head'); d = seg(a, b); r = R.get(n, .09 if 'Upper' in n else .062 if 'Lower' in n else .04); w = 1 / (np.maximum(d / r, .15) ** 4)
    if leg: side = V[:, 0] * (1 if n[-1] == 'L' else -1); w *= np.clip((side + .012) / .03, 0, 1); lim = {'F': -.02, 'H': .10}[n[0]] if 'Upper' in n else {'F': -.10, 'H': -.04}[n[0]] if 'Lower' in n else -.2; w *= np.clip((lim - V[:, 2]) / .09 + .5, 0, 1); w *= 1.6
    elif n in ('Hips', 'Spine', 'Chest'): w *= np.clip((V[:, 2] + .24) / .1, 0, 1)
    if n.startswith('Tail'): w *= V[:, 1] > .45
    elif not leg: w *= np.where(V[:, 1] > .5, .02, 1)
    if n == 'Head': w *= np.clip((-.60 - V[:, 1]) / .08, 0, 1)
    W[:, i] = w
tack = (V[:, 1] > -.36) & (V[:, 1] < .13) & (V[:, 2] > -.17)                    # saddle, girth and stirrups go with the back
for i, n in enumerate(N):
    if n not in ('Hips', 'Spine', 'Chest'): W[tack, i] *= .05
W /= np.maximum(W.sum(1, keepdims=True), 1e-9); E = np.array([e.vertices for e in o.data.edges]); deg = np.zeros(len(V)); np.add.at(deg, E.ravel(), 1)
for _ in range(7): S = np.zeros_like(W); np.add.at(S, E[:, 0], W[E[:, 1]]); np.add.at(S, E[:, 1], W[E[:, 0]]); W = .5 * W + .5 * S / np.maximum(deg, 1)[:, None]
o.vertex_groups.clear(); top = np.argsort(-W, axis=1)[:, :4]; G = [o.vertex_groups.new(name=n) for n in N]
for v in range(len(V)):
    q = W[v, top[v]]; q = q / q.sum()
    for k, g in zip(top[v], q):
        if g > .01: G[k].add([v], float(g), 'REPLACE')
o.parent = rig; m = o.modifiers.new('rig', 'ARMATURE'); m.object = rig
# ---- clips. An angle is how far a bone leans forward of straight down (legs), in degrees; the skeleton is flat, so every turn is about one axis
ang = lambda a, b: math.degrees(math.atan2(-(b[1] - a[1]), -(b[2] - a[2]))); REST = {n: ang(a, b) for n, (_, a, b) in B.items()}
for b in rig.pose.bones: b.rotation_mode = 'QUATERNION'
sign = {n: (1 if arm.bones[n].x_axis.x > 0 else -1) for n in N}
STAND = {'FUpper': REST['FUpperL'], 'FLower': -4, 'FCannon': 1, 'FFoot': 28, 'HUpper': 34, 'HLower': -33, 'HCannon': 3, 'HFoot': 30}
def wrap(a): return (a + 180) % 360 - 180
def frame(f, leg, spine):
    A = dict(spine); 
    for n in N:
        if n not in A: A[n] = leg[n] if n in leg else REST[n]
    turn = {n: wrap(A[n] - REST[n]) for n in N}
    for n in N: p = B[n][0]; d = turn[n] - (turn[p] if p else 0); q = rig.pose.bones[n]; q.rotation_quaternion = Matrix.Rotation(math.radians(d) * -sign[n], 3, 'X').to_quaternion(); q.keyframe_insert('rotation_quaternion', frame=f)
    r = rig.pose.bones['Hips']; r.location = (0, 0, 0); bpy.context.view_layer.update(); low = min((rig.pose.bones[k].tail.z for k in ('FFootL', 'FFootR', 'HFootL', 'HFootR'))); return low
GROUND = -.70
def clip(name, frames, fn, air=lambda t: 0):
    act = bpy.data.actions.new(name); rig.animation_data_create(); rig.animation_data.action = act; act.use_fake_user = True
    for i in range(0, frames + 1, 3):
        t = i / frames; leg, spine = fn(t); low = frame(i, leg, spine); r = rig.pose.bones['Hips']; up = Vector((0, 0, GROUND + .012 + air(t) - low)); r.location = arm.bones['Hips'].matrix_local.to_3x3().inverted() @ up; r.keyframe_insert('location', frame=i)
    return act
tau = 2 * math.pi; sn = lambda t: math.sin(tau * t)
def legs(fn):
    L = {}
    for s in 'LR':
        for e in 'FH': 
            for k, v in fn(e, s).items(): L[e + k + s] = v
    return L
stand = lambda e, s: {k: STAND[e + k] + (3 if (e, s) == ('H', 'R') and k == 'Upper' else 0) for k in ('Upper', 'Lower', 'Cannon', 'Foot')}
def idle(t): return legs(stand), {'Neck': REST['Neck'] + 5 + 2 * sn(t), 'Neck2': REST['Neck2'] + 7 + 2.5 * sn(t - .08), 'Head': REST['Head'] + 6 + 3 * sn(t - .15), 'Chest': REST['Chest'] + .4 * sn(2 * t), 'Tail': REST['Tail'] - 38 + 4 * sn(t), 'Tail2': -14 + 6 * sn(t - .1), 'Tail3': -6 + 8 * sn(t - .2)}
def eat(t): j = 3 * abs(sn(4 * t)); return legs(lambda e, s: {**stand(e, s), **({'Lower': 10 if s == 'L' else -14, 'Cannon': 14 if s == 'L' else -10} if e == 'F' else {})}), {'Chest': REST['Chest'] - 5, 'Neck': REST['Neck'] - 76, 'Neck2': REST['Neck2'] - 98, 'Head': REST['Head'] - 34 + j, 'Tail': REST['Tail'] - 38, 'Tail2': -14 + 10 * sn(2 * t), 'Tail3': -6 + 16 * sn(2 * t - .1)}
def gait(t, ph, reach, flexf, flexh, duty):
    def f(e, s):
        u = (t + ph[e + s]) % 1
        if u < duty: k = u / duty; sw = 1 - 2 * k; fl = 0; toe = -20 * max(0, (k - .72) / .28)     # on the ground, going back under the body
        else: k = (u - duty) / (1 - duty); sw = -math.cos(math.pi * k); fl = math.sin(math.pi * k ** .8); toe = -34 * fl
        if e == 'F': return {'Upper': STAND['FUpper'] + reach * .35 * sw, 'Lower': STAND['FLower'] + reach * sw + 16 * fl, 'Cannon': STAND['FCannon'] + reach * sw - flexf * fl, 'Foot': STAND['FFoot'] + reach * sw * .8 - flexf * 1.1 * fl + toe * .4}
        return {'Upper': STAND['HUpper'] + reach * .7 * sw + 9 * fl, 'Lower': STAND['HLower'] + reach * .9 * sw - flexh * .35 * fl, 'Cannon': STAND['HCannon'] + reach * sw + flexh * .1 * fl, 'Foot': STAND['HFoot'] + reach * sw - flexh * fl + toe * .3}
    return legs(f)
def walk(t): return gait(t, {'HL': 0, 'FL': .75, 'HR': .5, 'FR': .25}, 21, 48, 40, .62), {'Neck': REST['Neck'] - 3 + 3.5 * sn(2 * t), 'Neck2': REST['Neck2'] - 1 + 3 * sn(2 * t - .1), 'Head': REST['Head'] + 3 * sn(2 * t - .2), 'Tail': REST['Tail'] - 30 + 3 * sn(2 * t), 'Tail2': -4 + 6 * sn(2 * t - .1), 'Tail3': 4 + 8 * sn(2 * t - .2)}
def run(t): b = 5 * sn(t + .1); return gait(t, {'HL': 0, 'HR': .1, 'FL': .5, 'FR': .62}, 40, 92, 62, .36), {'Hips': REST['Hips'] + b, 'Spine': REST['Spine'] + b * .4, 'Chest': REST['Chest'] - b * .5, 'Neck': REST['Neck'] - 9 + 7 * sn(t + .2), 'Neck2': REST['Neck2'] - 8 + 6 * sn(t + .15), 'Head': REST['Head'] + 12 + 4 * sn(t), 'Tail': REST['Tail'] + 4 * sn(t), 'Tail2': REST['Tail2'] + 6 * sn(t - .1), 'Tail3': REST['Tail3'] + 9 * sn(t - .2)}
bpy.context.scene.render.fps = 60
C = {'Idle': clip('Idle', 240, idle), 'Eat': clip('Eat', 240, eat), 'Walk': clip('Walk', 66, walk), 'Run': clip('Run', 33, run, lambda t: .05 * max(0, sn(t - .1)))}
if len(sys.argv) > 3:
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 8; sc.cycles.use_denoising = False; sc.render.resolution_x = 420; sc.render.resolution_y = 300; w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.8, .85, .9, 1); sc.world = w; L = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); L.data.energy = 3; L.rotation_euler = (.7, .3, .5); sc.collection.objects.link(L); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2.3; cam.location = (3, -.9, .35); cam.rotation_euler = (Vector((0, 0, -.1)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); i = 0
    for n, F_ in (('Idle', [0]), ('Eat', [30]), ('Walk', [0, 12, 24, 36, 51]), ('Run', [0, 9, 15, 21, 27])):
        rig.animation_data.action = C[n]
        for f in F_: sc.frame_set(f); sc.render.filepath = f'{sys.argv[3]}/w_o{i}.png'; bpy.ops.render.render(write_still=True); i += 1
    bpy.data.objects.remove(cam); bpy.data.objects.remove(L)
t = o.material_slots[0].material; I = {i.name: i for i in bpy.data.images}; I['Image_0'].scale(1024, 1024); I['Image_2'].scale(1024, 1024)
P = next(n for n in t.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
for l in list(t.node_tree.links):
    if l.to_socket.name == 'Emission Color': t.node_tree.links.remove(l)
P.inputs['Emission Strength'].default_value = 0; P.inputs['Roughness'].default_value = .7; P.inputs['Metallic'].default_value = 0
rig.scale = (1.47,) * 3; rig.location = (0, 0, -GROUND * 1.47); bpy.ops.export_scene.gltf(filepath=out, export_image_format='WEBP', export_image_quality=80, export_animation_mode='ACTIONS', export_yup=True, export_influence_nb=4, export_frame_step=3); print('horse', os.path.getsize(out) >> 10, 'KB')
