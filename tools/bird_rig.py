"""Gives a bird or a rabbit from the owner's farm pack a skeleton and movements. bpy's python: tools/bird_rig.py <pack.blend> <object> <out.glb> <faces>
JOINTS: how far ahead and how high each joint is, seen from the side, in metres (see also tools/statue_rig.py)"""
import bpy, sys, math, os
import numpy as np
from mathutils import Vector, Quaternion, Matrix
SRC, OBJ, OUT, FACES = sys.argv[1:5]
bird = lambda body, n0, n1, head, beak, t0, t1, hip=None, shank=None, foot=None, toe=None: dict(body=body, neck0=n0, neck1=n1, head=head, beak=beak, tail=(t0, t1), leg=hip and (hip, shank, foot, toe))
JOINTS = {
  'Hen_4': bird((0, .2), (.12, .26), (.15, .31), (.165, .36), (.205, .355), (-.08, .25), (-.19, .33), (.01, .12), (.015, .07), (.03, .015), (.1, .005)),
  'Rooster_1': bird((0, .24), (.15, .32), (.2, .39), (.215, .46), (.265, .46), (-.08, .35), (-.25, .45), (.05, .17), (.05, .1), (.06, .02), (.15, .005)),
  'Duck_1': bird((0, .17), (.14, .27), (.15, .32), (.17, .385), (.27, .345), (-.13, .18), (-.26, .18), (.03, .12), (.03, .07), (.04, .015), (.11, .003)),
  'Duck_2': bird((0, .1), (.13, .17), (.14, .22), (.16, .285), (.25, .235), (-.13, .12), (-.25, .15)),
  'Goose_1': bird((0, .3), (.27, .46), (.26, .56), (.28, .69), (.41, .66), (-.15, .3), (-.42, .28), (.1, .2), (.1, .13), (.11, .025), (.23, .005)),
  'Chick': bird((-.01, .045), (.01, .055), (.015, .06), (.02, .067), (.045, .065), (-.03, .045), (-.048, .04), (0, .03), (0, .02), (.003, .004), (.02, .001)),
  'Rabbit_2': dict(body=(-.06, .12), neck0=(.07, .15), neck1=(.095, .18), head=(.115, .21), beak=(.2, .175), tail=((-.17, .07), (-.2, .05)), ears=((.105, .25), (.095, .33)), fore=((.1, .09), (.12, .012)), hind=((-.04, .07), (.03, .012)))}
JOINTS['Rabbit_1'] = JOINTS['Rabbit_2']; J = JOINTS[OBJ]; RAB = 'ears' in J; LEGS = bool(J.get('leg')); B3 = lambda q, x=0.: Vector((x, -q[0], q[1]))
bpy.ops.wm.open_mainfile(filepath=SRC, use_scripts=False, load_ui=False); sc = bpy.context.scene; o = bpy.data.objects[OBJ]
for q in list(bpy.data.objects):
    if q is not o: bpy.data.objects.remove(q, do_unlink=True)
me = o.data; W = o.matrix_world.copy(); W.translation = (0, 0, 0); me.transform(W); o.matrix_world = Matrix(); bpy.context.view_layer.objects.active = o; o.select_set(True)
if 'skin' in sys.argv:  # a tangle too fine to thin: one new skin over the same shape, each corner coloured from the picture under it
    from mathutils.bvhtree import BVHTree; from mathutils.geometry import barycentric_transform
    me.calc_loop_triangles(); tri = [tuple(t.vertices) for t in me.loop_triangles]; uvs = [[me.uv_layers[0].data[l].uv.copy() for l in t.loops] for t in me.loop_triangles]; co = [v.co.copy() for v in me.vertices]; tree = BVHTree.FromPolygons(co, tri); im = next(i for i in bpy.data.images if i.name.startswith(f'T_{OBJ}_BaseColor')); im.scale(512, 512); px = np.array(im.pixels[:]).reshape(512, 512, -1)[..., :3]
    q = o.modifiers.new('r', 'REMESH'); q.mode = 'VOXEL'; q.voxel_size = J['head'][1] * .022; bpy.ops.object.modifier_apply(modifier='r'); q = o.modifiers.new('t', 'DECIMATE'); q.ratio = int(FACES) / max(1, len(me.polygons)); bpy.ops.object.modifier_apply(modifier='t'); ca = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
    for v in me.vertices: h = tree.find_nearest(v.co); t = tri[h[2]]; u = barycentric_transform(h[0], *[co[a] for a in t], *[Vector((*a, 0)) for a in uvs[h[2]]]); c = px[int(u.y % 1 * 511), int(u.x % 1 * 511)]; ca.data[v.index].color = (*[float(a) ** 2.2 * m for a, m in zip(c, (.95, .74, .36))], 1)
    me.color_attributes.active_color = ca
# a bird's face is small and made of scraps, and thinning the whole evenly eats comb and beak: the head and the feet are kept as they are
hd = Vector((0, -J['head'][0], J['head'][1])); rr = abs(J['beak'][0] - J['head'][0]) + .32 * (J['head'][1] - J['neck1'][1]); vg = o.vertex_groups.new(name='thin')
for v in me.vertices: q = v.co.copy(); q.x *= .8; vg.add([v.index], min(1, max(0, ((q - hd).length / rr - .95) / .5)) * (.35 if v.co.z < J['head'][1] * .05 else 1) , 'REPLACE')
m = o.modifiers.new('d', 'DECIMATE'); m.vertex_group = 'thin'; m.vertex_group_factor = 1; m.ratio = int(FACES) / len(me.polygons); bpy.ops.object.modifier_apply(modifier='d') if 'skin' not in sys.argv else o.modifiers.clear(); o.vertex_groups.clear(); V = np.array([v.co for v in me.vertices]); H, T, P = {}, {}, {}
def bone(n, a, b, p): H[n], T[n], P[n] = a, b, p
bone('body', B3(J['body']), B3(J['neck0']), None); bone('neck0', B3(J['neck0']), B3(J['neck1']), 'body'); bone('neck1', B3(J['neck1']), B3(J['head']), 'neck0'); bone('head', B3(J['head']), B3(J['beak']), 'neck1'); bone('tail', B3(J['tail'][0]), B3(J['tail'][1]), 'body')
def side(q, s, r): k = (V[:, 0] * s > .002) & (abs(V[:, 2] - q[1]) < r) & (abs(V[:, 1] + q[0]) < r * 3); return float(V[k, 0].mean()) if k.sum() > 3 else s * r
for s, c in ((1, 'L'), (-1, 'R')):
    if LEGS:
        L = J['leg']; r = J['head'][1] * .06; x = side(L[1], s, r); xf = side(L[2], s, r); xs = (x * .9, x, xf, xf); p = 'body'
        for i, n in enumerate(('thigh', 'shank', 'foot')): bone(f'{n}_{c}', B3(L[i], xs[i]), B3(L[i + 1], xs[i + 1]), p); p = f'{n}_{c}'
    if RAB:
        for n, p in (('ears', 'head'), ('fore', 'body'), ('hind', 'body')): a, b = J[n]; bone(f'{n}_{c}', B3(a, side(a, s, .012)), B3(b, side(b, s, .012)), p)
A = bpy.data.armatures.new(OBJ); rig = bpy.data.objects.new(OBJ + '_rig', A); sc.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
for n in H: e = A.edit_bones.new(n); e.head, e.tail = H[n], T[n]; e.align_roll(Vector((1, 0, 0)))
for n in H:
    if P[n]: A.edit_bones[n].parent = A.edit_bones[P[n]]
bpy.ops.object.mode_set(mode='OBJECT')
# a small thing is made ten times as big while the skin is fitted: the fitting is blind to millimetres
for q in (o, rig): q.scale = (10,) * 3
bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); bpy.ops.object.parent_set(type='ARMATURE_AUTO')
for q in (o, rig): q.matrix_world = Matrix()
me.transform(Matrix.Scale(.1, 4)); bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); bpy.context.view_layer.objects.active = rig; o.parent = None; rig.scale = (.1,) * 3; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.parent = rig; o.matrix_world = Matrix()
bare = [v.index for v in me.vertices if sum(g.weight for g in v.groups) < .05]; print(OBJ, len(me.polygons), 'faces', len(H), 'bones, skin without a bone', len(bare))
seg = [(n, np.array(H[n]), np.array(T[n])) for n in H]
for i in bare:
    c = V[i]; best = min(seg, key=lambda q: np.linalg.norm(c - q[1] - (q[2] - q[1]) * np.clip(np.dot(c - q[1], q[2] - q[1]) / max(1e-9, np.dot(q[2] - q[1], q[2] - q[1])), 0, 1)))
    o.vertex_groups[best[0]].add([i], 1, 'REPLACE')
NO = Quaternion(); turn = lambda a, ax=(1, 0, 0): Quaternion(ax, a); yaw = lambda a: turn(a, (0, 0, 1)); rest = {b.name: b.matrix_local.copy() for b in A.bones}; order = list(H); tall = J['head'][1]; pi2 = 2 * math.pi
def place(R, up=Vector()):
    M, Q = {}, {}
    for n in order:
        r = R.get(n); r = r if r is not None else (M[P[n]].to_quaternion() @ rest[P[n]].to_quaternion().inverted() if P[n] else NO); w = (r @ rest[n].to_quaternion()).to_matrix().to_4x4(); w.translation = M[P[n]] @ (rest[P[n]].inverted() @ rest[n].translation) if P[n] else rest[n].translation + up; M[n] = w; l = rest[P[n]].inverted() @ rest[n] if P[n] else rest[n]; g = M[P[n]].inverted() @ w if P[n] else w; Q[n] = l.inverted() @ g
    return Q, M['head'] @ (rest['head'].inverted() @ T['head'])
def legs(R, f=lambda s: (0, 0)):
    for s, c in ((0, 'L'), (.5, 'R')):
        if LEGS: a, b = f(s); R[f'thigh_{c}'] = turn(-a); R[f'shank_{c}'] = turn(-a + b); R[f'foot_{c}'] = turn(max(-.1, b * .9 - a * .2) if b > .05 else 0)
    return R
def peck(k): b = .1 if RAB else (.45 if OBJ[0] in 'DC' else .8) * min(1, k); return legs({'body': turn(b), 'neck0': turn(k * 1.15), 'neck1': turn(k * 1.35), 'head': turn(k * .95)})
K0 = min((abs(place(peck(k))[1].z - tall * .03), k) for k in np.arange(.1, 1.75, .02))[1]; print('  reaches down', round(float(K0), 2), 'to', round(place(peck(K0))[1].z, 3))
def steps(t, L):  # quick from one look to the next, and still between
    x = (t % 1) * len(L); i = int(x); f = min(1, (x - i) * 5); f = f * f * (3 - 2 * f); return L[i - 1] + (L[i] - L[i - 1]) * f
def idle(t):
    y = steps(t, [0, .55, .55, .1, -.5, -.65, -.1, 0]) * (.6 if RAB else 1); p = steps(t, [0, -.12, .05, .12, -.1, 0, .1, 0]); R = legs({'neck0': yaw(y * .3), 'neck1': yaw(y * .6) @ turn(p * .5), 'head': yaw(y) @ turn(p), 'tail': turn(.05 * math.sin(pi2 * t * 2))})
    if RAB: R.update({f'ears_{c}': yaw(y) @ turn(p + .22 * steps(t + s, [0, 1, 0, 0, -.6, 0, .8, 0])) for s, c in ((0, 'L'), (.3, 'R'))})
    return R, Vector()
def walk(t):
    if RAB: h = max(0, math.sin(pi2 * t)); a = .3 * math.sin(pi2 * t + .9); R = {'body': turn(-a * h), 'neck0': turn(a * .3 * h), 'neck1': turn(0), 'head': turn(0)}; R.update({f'fore_{c}': turn(-.75 * h + .3 * max(0, -math.sin(pi2 * t))) for c in 'LR'}); R.update({f'hind_{c}': turn(1.15 * h * math.cos(math.pi * max(0, min(1, t * 2)) * .8)) for c in 'LR'}); R.update({f'ears_{c}': turn(.45 * h) for c in 'LR'}); return R, Vector((0, 0, .075 * h))
    b = math.sin(2 * pi2 * t); R = legs({'body': turn(.03 * b) @ turn(.05 * math.sin(pi2 * t), (0, 1, 0)), 'neck0': turn(.2 * b), 'neck1': turn(-.05 * b), 'head': NO, 'tail': turn(.05 * b)}, lambda s: (.55 * math.sin(pi2 * (t + s)), .75 * max(0, math.cos(pi2 * (t + s))))); return R, Vector((0, 0, abs(b) * tall * .012))
def eat(t):
    if RAB: p = .5 + .5 * min(1, max(0, math.sin(pi2 * t) * 3)); R = peck(K0 * p); R['head'] = R['head'] @ turn(.05 * math.sin(pi2 * t * 14)); R.update({f'ears_{c}': R['head'] @ turn(.25) for c in 'LR'}); return R, Vector()
    p = steps(t, [0, 1, .72, 1, .7, 1, .1, 0, 0, 1, .7, 0]); R = peck(K0 * p); y = steps(t, [0, 0, .12, .12, -.1, -.1, .5, .5, -.4, 0, 0, 0]); R['neck1'] = yaw(y * .5) @ R['neck1']; R['head'] = yaw(y) @ R['head']; return R, Vector()
def swim(t): R, u = idle(t); return legs(R, lambda s: (-.9 + .3 * math.sin(pi2 * (t * 5 + s)), .3)), u
rig.animation_data_create(); D = [('Idle', idle, 7, 70), ('Look', lambda t: idle(t + .37), 7, 70)]
if LEGS or RAB: D += [('Walk', walk, .62 if RAB else .7 * (tall / .36) ** .5, 16), ('Eat', eat, 4.2, 64)]
if OBJ.startswith(('Duck', 'Goose')): D += [('Swim', swim, 6, 60)]
for clip, fn, dur, n in D:
    act = bpy.data.actions.new('C_' + clip); rig.animation_data.action = act
    for i in range(n + 1):
        R, u = fn(i / n if i < n else 0); Q = place(R, u)[0]
        for b in order:
            pb = rig.pose.bones[b]; pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = Q[b].to_quaternion(); pb.keyframe_insert('rotation_quaternion', frame=i / n * dur * 30)
            if not P[b]: pb.location = Q[b].translation; pb.keyframe_insert('location', frame=i / n * dur * 30)
    rig.animation_data.action = None; tr = rig.animation_data.nla_tracks.new(); tr.name = clip; st = tr.strips.new(clip, 0, act); tr.mute = True
    if act.slots: st.action_slot = act.slots[0]
sc.render.fps = 30
for b in rig.pose.bones: b.rotation_quaternion = (1, 0, 0, 0); b.location = (0, 0, 0)
me.materials.clear(); me.materials.append(bpy.data.materials.new('body')); o.name = me.name = 'body'
for p in me.polygons: p.material_index = 0; p.use_smooth = True
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_animation_mode='NLA_TRACKS', export_force_sampling=False, export_optimize_animation_size=True, export_image_format='NONE', export_materials='EXPORT', export_vertex_color='ACTIVE', export_active_vertex_color_when_no_material=True); print('  wrote', os.path.getsize(OUT) // 1024, 'KB')
