"""The horse of the game: body, legs and movement of anymove:horse from Patch's library (CC0), thinned for a browser, its coat baked anew,
with a saddle, blanket, bridle and long tail made here to fit it.   python tools/horse.py anymove_horse.glb out.glb [preview dir]"""
import bpy, sys, os, math, random
import numpy as np
from mathutils import Matrix, Vector
ref, out = sys.argv[1:3]; pic = sys.argv[3] if len(sys.argv) > 3 else None; K = .745; random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=ref); sc = bpy.context.scene
rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); high = next(o for o in bpy.data.objects if o.type == 'MESH' and len(o.data.vertices) > 1000)
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o is not high: bpy.data.objects.remove(o)
KEEP = {}
for a in bpy.data.actions:
    for n in ('Idle', 'Walk', 'Run'):
        if a.name.startswith(n) and 'Root' not in a.name: KEEP[n] = a
if rig.animation_data: rig.animation_data.action = None; [rig.animation_data.nla_tracks.remove(t) for t in list(rig.animation_data.nla_tracks)]
for b in rig.pose.bones: b.matrix_basis = Matrix()
bpy.context.view_layer.update(); act = lambda o: (bpy.ops.object.select_all(action='DESELECT'), o.select_set(True), setattr(bpy.context.view_layer.objects, 'active', o))
# ---- fewer triangles, more of them kept in the head and the legs; no seams to tear
body = high.copy(); body.data = high.data.copy(); body.name = 'horse'; sc.collection.objects.link(body); act(body); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.mesh.customdata_custom_splitnormals_clear() if body.data.has_custom_normals else None; bpy.ops.object.mode_set(mode='OBJECT')
MW = body.matrix_world
g = body.vertex_groups.new(name='thin')
for v in body.data.vertices: p = MW @ v.co; g.add([v.index], .3 if p.z < .8 or p.y < -.95 and p.z > 1.6 else 1, 'REPLACE')
m = body.modifiers.new('thin', 'DECIMATE'); m.ratio = .3; m.vertex_group = 'thin'; m.vertex_group_factor = 1
while body.modifiers[0].name != 'thin': bpy.ops.object.modifier_move_up(modifier='thin')
bpy.ops.object.modifier_apply(modifier='thin'); body.vertex_groups.remove(body.vertex_groups['thin']); [setattr(f, 'use_smooth', True) for f in body.data.polygons]; print('body', len(high.data.polygons), '->', len(body.data.polygons))
# ---- a new skin: unwrapped once more, colour and relief baked from the original
while body.data.uv_layers: body.data.uv_layers.remove(body.data.uv_layers[0])
body.data.uv_layers.new(name='UVMap'); act(body); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.006); bpy.ops.object.mode_set(mode='OBJECT')
mt = bpy.data.materials.new('coat'); mt.use_nodes = True; nt = mt.node_tree; body.data.materials.clear(); body.data.materials.append(mt); IM = {}
for n, cs in (('colour', 'sRGB'), ('relief', 'Non-Color')): IM[n] = bpy.data.images.new(n, 1024, 1024); IM[n].colorspace_settings.name = cs
node = nt.nodes.new('ShaderNodeTexImage'); nt.nodes.active = node; sc.render.engine = 'CYCLES'; sc.cycles.samples = 4; sc.render.bake.use_selected_to_active = True; sc.render.bake.cage_extrusion = .05; sc.render.bake.max_ray_distance = .14; sc.render.bake.margin = 12; bpy.ops.object.select_all(action='DESELECT'); high.select_set(True); body.select_set(True); bpy.context.view_layer.objects.active = body
for s_ in high.material_slots:
    for n_ in s_.material.node_tree.nodes:
        if n_.type == 'BSDF_PRINCIPLED': n_.inputs['Metallic'].default_value = 0; [s_.material.node_tree.links.remove(l) for l in list(n_.inputs['Metallic'].links)]
for mo in list(high.modifiers) + list(body.modifiers): mo.show_viewport = mo.show_render = False
node.image = IM['colour']; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}); node.image = IM['relief']; bpy.ops.object.bake(type='NORMAL')
for mo in body.modifiers: mo.show_viewport = mo.show_render = True
# ---- three coats, painted in the round so that no seam shows
sc.render.bake.use_selected_to_active = False; act(body); out_ = nt.nodes['Material Output'] if 'Material Output' in nt.nodes else next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); em = nt.nodes.new('ShaderNodeEmission'); old = out_.inputs[0].links[0].from_socket; src = nt.nodes.new('ShaderNodeTexImage'); src.image = IM['colour']
def N_(t, **k): q = nt.nodes.new('ShaderNode' + t); [setattr(q, a, b) for a, b in k.items()]; return q
def m_(op, a, b=0, c=None):
    q = N_('Math', operation=op)
    for i_, v in enumerate((a, b, c)):
        if v is None: continue
        if isinstance(v, (int, float)): q.inputs[i_].default_value = v
        else: nt.links.new(v, q.inputs[i_])
    return q.outputs[0]
def ss(x, a, b): q = N_('MapRange', interpolation_type='SMOOTHSTEP'); nt.links.new(x, q.inputs[0]); q.inputs[1].default_value = a; q.inputs[2].default_value = b; return q.outputs[0]
def mix(f, a, b):
    q = N_('MixRGB'); nt.links.new(f, q.inputs[0])
    for i_, v in ((1, a), (2, b)):
        if isinstance(v, tuple): q.inputs[i_].default_value = (*v, 1)
        else: nt.links.new(v, q.inputs[i_])
    return q.outputs[0]
def times(rgb, f): q = N_('CombineXYZ'); [nt.links.new(m_('MULTIPLY', f, c), q.inputs[i_]) for i_, c in enumerate(rgb)]; return q.outputs[0]
hsv = N_('SeparateColor', mode='HSV'); nt.links.new(src.outputs[0], hsv.inputs[0]); fur = m_('MULTIPLY', ss(hsv.outputs[1], .35, .7), ss(hsv.outputs[2], .035, .2)); lit = m_('POWER', m_('DIVIDE', hsv.outputs[2], .42), .55); geo = N_('NewGeometry'); xyz = N_('SeparateXYZ'); nt.links.new(geo.outputs['Position'], xyz.inputs[0])
wob = N_('TexNoise'); wob.inputs['Scale'].default_value = 7; nt.links.new(geo.outputs['Position'], wob.inputs['Vector']); sh = N_('VectorMath', operation='MULTIPLY_ADD'); nt.links.new(wob.outputs['Color'], sh.inputs[0]); sh.inputs[1].default_value = (.09, .09, .09); nt.links.new(geo.outputs['Position'], sh.inputs[2]); vo = N_('TexVoronoi'); vo.inputs['Scale'].default_value = 11; nt.links.new(sh.outputs[0], vo.inputs['Vector'])
spot = m_('SUBTRACT', 1, ss(vo.outputs['Distance'], .18, .62)); where = m_('MULTIPLY', ss(xyz.outputs[2], .8, 1.15), ss(xyz.outputs[1], -.75, -.3)); dap = m_('MULTIPLY', spot, where); tone = m_('ADD', m_('MULTIPLY', dap, .24), m_('SUBTRACT', .50, m_('MULTIPLY', where, .17))); face = m_('SUBTRACT', 1, ss(xyz.outputs[1], -.95, -.6)); tone = m_('ADD', tone, m_('MULTIPLY', face, .12)); ash = times((.95, .97, 1), m_('MULTIPLY', hsv.outputs[2], .6)); pale = mix(ss(hsv.outputs[1], .3, .5), src.outputs[0], ash); gr = mix(fur, pale, times((.98, 1, 1.03), m_('MULTIPLY', tone, lit)))
line = m_('MULTIPLY', m_('SUBTRACT', 1, ss(m_('ABSOLUTE', xyz.outputs[0]), .018, .045)), m_('MULTIPLY', ss(xyz.outputs[2], 1.48, 1.58), ss(xyz.outputs[1], -.3, -.1))); du = mix(line, mix(fur, src.outputs[0], times((.56, .38, .19), lit)), (.05, .032, .02))
nt.links.new(em.outputs[0], out_.inputs[0])
for n_, sock in (('bay', src.outputs[0]), ('grey', gr), ('dun', du)):
    im = bpy.data.images.new('coat_' + n_, 1024, 1024); im.colorspace_settings.name = 'sRGB'; node.image = im; nt.nodes.active = node; nt.links.new(sock, em.inputs[0]); sc.render.bake.margin = 48; bpy.ops.object.bake(type='EMIT'); IM['coat_' + n_] = im
nt.links.new(old, out_.inputs[0]); IM['colour'] = IM['coat_bay']
P = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); node.image = IM['colour']; nt.links.new(node.outputs[0], P.inputs['Base Color']); n2 = nt.nodes.new('ShaderNodeTexImage'); n2.image = IM['relief']; nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(n2.outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], P.inputs['Normal']); P.inputs['Roughness'].default_value = .72
bpy.data.objects.remove(high); bpy.context.view_layer.update()
# ---- tack, laid on by feeling for the surface
from mathutils.bvhtree import BVHTree
T = BVHTree.FromPolygons([MW @ v.co for v in body.data.vertices], [tuple(f.vertices) for f in body.data.polygons])
def feel(c, d, off, far=1.4): c, d = Vector(c), Vector(d).normalized(); r = T.ray_cast(c + d * far, -d, far); return (r[0] + d * off) if r[0] else c + d * min(.3, far * .6)
def stuff(n, rgb, rough=.8, metal=0): q = bpy.data.materials.new(n); q.use_nodes = True; b = next(x for x in q.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; q.use_backface_culling = False; return q
M = {'leather': stuff('tack_leather', (.085, .038, .018), .62), 'strap': stuff('tack_strap', (.05, .024, .013), .7), 'wool': stuff('tack_wool', (.26, .045, .03), .95), 'trim': stuff('tack_trim', (.55, .42, .22), .95), 'iron': stuff('tack_iron', (.3, .3, .32), .45, .7), 'hair': stuff('tail_hair', (.03, .022, .018), .75)}
new = []
def mesh(name, V, F, mat, w):
    d = bpy.data.meshes.new(name); d.from_pydata([tuple(v) for v in V], [], F); d.materials.append(M[mat]); o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); [setattr(f, 'use_smooth', True) for f in d.polygons]; gs = {}
    for i, v in enumerate(V):
        for b, k in w(Vector(v), i).items():
            if k > .004: gs.setdefault(b, o.vertex_groups.get(b) or o.vertex_groups.new(name=b)).add([i], k, 'REPLACE')
    new.append(o); return o
def sheet(name, mat, rows, w, close=False):
    n = len(rows[0]); F = []
    for i in range(len(rows) - 1):
        for j in range(n if close else n - 1): a, b = i * n + j, i * n + (j + 1) % n; F.append((a, b, b + n, a + n))
    return mesh(name, [v for r in rows for v in r], F, mat, w)
def tube(name, mat, P, r, w, flat=1, sides=6):
    R = []
    for i, p in enumerate(P):
        t = (Vector(P[min(i + 1, len(P) - 1)]) - Vector(P[max(i - 1, 0)])).normalized(); u = t.cross(Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((0, 1, 0))).normalized(); v = t.cross(u); R.append([Vector(p) + u * math.cos(a) * r + v * math.sin(a) * r * flat for a in (k * 2 * math.pi / sides for k in range(sides))])
    return sheet(name, mat, R, w, True)
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
def back(v, i=0): t = sm(-.28, .05, v.y); u = sm(0, .4, v.y); return {'chest': 1 - t, 'spine2': t * (1 - u), 'spine1': t * u}
AX = 1.38; arc = lambda y, a, off: feel((0, y, AX), (math.sin(a), 0, math.cos(a)), off); rad = math.radians
# blanket, with a woven border
Y0, Y1 = -.24, .42; ny, na = 15, 27
rows = [[arc(Y0 + (Y1 - Y0) * i / (ny - 1), rad(-98 + 196 * j / (na - 1)), .012 + .004 * math.sin(i * 1.7 + j)) for j in range(na)] for i in range(ny)]; sheet('blanket', 'wool', rows, back)
for y in (Y0 - .004, Y1 - .032): sheet('border', 'trim', [[arc(y + .036 * i, rad(-98.5 + 197 * j / 26), .019) for j in range(27)] for i in range(2)], back)
for s in (-1, 1): sheet('border', 'trim', [[arc(Y0 + (Y1 - Y0) * j / 14, rad(s * (98.5 - 4 * i)), .019) for j in range(15)] for i in range(2)], back)
# the seat: low in the middle, a pommel before and a cantle behind
S0, S1 = -.17, .33; rows = []
for i in range(19):
    t = i / 18; y = S0 + (S1 - S0) * t; h = .05 + .085 * (1 - sm(0, .26, t)) ** 1.3 + .075 * sm(.72, 1, t); lim = 46 + 8 * math.sin(math.pi * t); r = []
    for j in range(17): u = j / 8 - 1; f = (1 - abs(u) ** 2.4); r.append(arc(y - .05 * (1 - sm(0, .2, t)) * f + .05 * sm(.8, 1, t) * f, rad(u * lim), .022 + h * f ** (1.0 if .2 < t < .8 else .8)))
    rows.append(r)
sheet('seat', 'leather', rows, back); under = [[arc(S0 + (S1 - S0) * i / 9, rad((j / 8 - 1) * 47), .02) for j in range(17)] for i in range(10)]; sheet('seat', 'leather', under, back)
for e in (0, -1): sheet('seat', 'leather', [rows[e], [arc(v.y, math.atan2(v.x, v.z - AX), .018) for v in rows[e]]], back)
for s in (-1, 1):
    sheet('flap', 'leather', [[arc(-.03 + .2 * j / 7 - .02 * math.cos(i), rad(s * (40 + 47 * i / 8 - (6 * (abs(j / 3.5 - 1)) ** 3 if i == 8 else 0))), .027) for j in range(8)] for i in range(9)], back)
    P0 = [arc(.05, rad(s * a), .045) for a in (30, 45, 60, 74)]; a0 = P0[-1]; drop = [Vector((a0.x + s * .012 * k, .05, a0.z - .085 * k)) for k in range(1, 5)]; tube('leathers', 'strap', P0 + drop, .02, back, .3); c = drop[-1] + Vector((s * .004, 0, -.085)); ring = [c + Vector((0, math.sin(a) * .072, math.cos(a) * .085)) for a in (k * math.pi / 8 for k in range(17))]; tube('stirrup', 'iron', ring, .009, back, 1, 5); tube('stirrup', 'iron', [c + Vector((0, -.07, -.05)), c + Vector((0, .07, -.05))], .016, back, .35)
for y in (-.1, .2): sheet('girth', 'strap', [[arc(y + .052 * i, rad(360 * j / 40), .021) for j in range(41)] for i in range(2)], back)
# bridle: bands round the muzzle and behind the ears, a strap down each cheek, and reins to the pommel
H0, H1 = Vector((0, -.86, 2.13)), Vector((0, -1.17, 1.79)); ax = (H1 - H0).normalized(); up = Vector((1, 0, 0)).cross(ax).normalized(); head = lambda v, i=0: {'head': 1}
def band(t, off, tilt=0):
    c = H0.lerp(H1, t); u2 = (up + ax * tilt).normalized(); return lambda a: feel(c, Vector((math.sin(a), 0, 0)) + u2 * math.cos(a), off, .27)
def strip(name, f, wide, mat='strap', lim=math.pi): B2 = [f(lim * (k / 14 - 1)) for k in range(29)]; sheet(name, mat, [[v - ax * wide / 2 for v in B2], [v + ax * wide / 2 for v in B2]], head)
nose, brow, poll = band(.66, .008), band(.1, .008, -.25), band(-.1, .009, -.42); strip('bridle', nose, .026); strip('bridle', brow, .022, 'strap', 1.2); strip('bridle', poll, .024, 'strap', 1.6)
for s in (-1, 1):
    a = s * math.pi * .5; A, Z = poll(a), nose(a); C = []
    for k in range(9): t = k / 8; q = A.lerp(Z, t); cc = H0.lerp(H1, -.14 + .8 * t); C.append(feel(cc, (q - cc) - ax * (q - cc).dot(ax), .01, .27))
    tube('bridle', 'strap', C, .011, head, .4); tube('bridle', 'iron', [Z + Vector((s * .012, 0, 0)) + up * math.cos(b) * .028 + ax * math.sin(b) * .028 for b in (k * math.pi / 5 for k in range(11))], .005, head, 1, 5); E_ = Vector((s * .07, -.17, 1.93)); R = []
    for k in range(15): t = k / 14; q = Z.lerp(E_, t) + Vector((s * .11 * math.sin(math.pi * t), 0, -.17 * math.sin(math.pi * t ** .8))); R.append(q)
    def rein(v, i): t = (i // 6) / 14; a_ = 1 - sm(0, .3, t); b_ = sm(.72, 1, t); m_ = 1 - a_ - b_; return {'head': a_, 'neck2': m_ * (1 - t), 'neck1': m_ * t, 'chest': b_}
    tube('reins', 'strap', R, .008, rein)
# tail: locks rooted all over the dock, falling round it to the hocks
V, F, root = [], [], Vector((0, 1.045, 1.60)); TOP = BVHTree.FromPolygons([MW @ v.co for v in body.data.vertices], [tuple(f.vertices) for f in body.data.polygons])
for k in range(190):
    a = random.uniform(0, 2 * math.pi); r = math.sqrt(random.random()); L_ = random.uniform(.74, 1.02); ox, oy = math.cos(a) * r, math.sin(a) * r; n0 = len(V); wd = random.uniform(.013, .028); th = a + math.pi / 2 + random.uniform(-.5, .5); y0 = 1.0 + .13 * (oy + 1) / 2; x0 = ox * .045; h_ = TOP.ray_cast(Vector((x0, y0, 1.9)), Vector((0, 0, -1)))[0]; A_ = Vector((x0, y0, (h_.z if h_ and h_.z > 1.4 else 1.58) + .004))
    for i in range(10):
        t = i / 9; fat = .1 * (1 - .62 * max(0, t - .35) / .65); C_ = Vector((ox * fat, 1.125 - .03 * t + oy * fat * .85, 1.60 - L_ * t)); e_ = min(1, t * 4.5); e_ = e_ * e_ * (3 - 2 * e_); q = A_.lerp(C_, e_); q.z = A_.z + .012 * math.sin(math.pi * min(1, t * 4)) - L_ * t * (.35 + .65 * e_); q += Vector((math.sin(k + t * 3) * .012 * t, math.cos(k * 1.3 + t * 4) * .012 * t, 0)); wv = wd * (1 - .85 * t ** 2.5); d = Vector((math.cos(th), math.sin(th), 0)) * wv; V += [q - d, q + d]
    F += [(n0 + 2 * i, n0 + 2 * i + 1, n0 + 2 * i + 3, n0 + 2 * i + 2) for i in range(9)]
tl = mesh('tail', V, F, 'hair', lambda v, i: (lambda t: {'tail1': 1 - sm(.1, .5, t), 'tail2': sm(.1, .5, t)})((root.z - v.z)))
# ---- one mesh, one skeleton; all the tack is one material with its colours on the points
one = bpy.data.materials.new('tack'); one.use_nodes = True; ca = one.node_tree.nodes.new('ShaderNodeVertexColor'); ca.layer_name = 'Color'; b_ = next(x for x in one.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); one.node_tree.links.new(ca.outputs[0], b_.inputs['Base Color']); b_.inputs['Roughness'].default_value = .75
def paint(o, rgb): at = o.data.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.tile([*rgb, 1], len(o.data.vertices)).astype(np.float32)); o.data.color_attributes.active_color = at
for o in new:
    if o.name.startswith('tail'): paint(o, (1, 1, 1)); continue
    paint(o, next(x for x in o.data.materials[0].node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value[:3]); o.data.materials.clear(); o.data.materials.append(one)
paint(body, (1, 1, 1))
for o in new: act(o); bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')
W2 = body.matrix_world.copy()
for o in new: o.data.transform(W2.inverted()); o.matrix_world = W2
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in new + [body]]; bpy.context.view_layer.objects.active = body; bpy.ops.object.join(); print('whole', len(body.data.polygons), [s.material.name for s in body.material_slots])
if pic:
    sc.cycles.samples = 12; sc.cycles.use_denoising = False; sc.render.resolution_x = 700; sc.render.resolution_y = 600; w_ = bpy.data.worlds.new('w'); w_.use_nodes = True; w_.node_tree.nodes['Background'].inputs[0].default_value = (.8, .85, .9, 1); sc.world = w_; su = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); su.data.energy = 2.5; su.rotation_euler = (.6, .4, .5); sc.collection.objects.link(su); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
    for k, (d, z) in enumerate([((4, .1, .2), 2.9), ((2.5, -3, .8), 2.9), ((-2.5, 3, .9), 2.9), ((3, -1.2, .6), 1.5)]): cam.data.ortho_scale = z; c = Vector((0, .05 if k < 3 else -.35, 1.22 if k < 3 else 1.75)); cam.location = c + Vector(d); cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = f'{pic}/w_r{k}.png'; bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam); bpy.data.objects.remove(su)
for n, im in IM.items(): im.filepath_raw = os.path.splitext(out)[0] + '_' + n + '.png'; im.file_format = 'PNG'; im.save()
# ---- movement: its own standing, walk and trot; grazing, looking and a gallop made from them
for a in list(bpy.data.actions):
    if a not in KEEP.values(): bpy.data.actions.remove(a)
KEEP['Trot'] = KEEP.pop('Run'); [setattr(a, 'name', n) for n, a in KEEP.items()]; PB = rig.pose.bones; rig.animation_data_create(); AD = rig.animation_data
def use(a): AD.action = a; AD.action_slot = a.slots[0] if a and a.slots else None
def at(f): sc.frame_set(int(f), subframe=f - int(f)); return {b.name: (b.location.copy(), b.rotation_quaternion.copy()) for b in PB}
RB = {b.name: (b.location.copy(), b.rotation_quaternion.copy()) for b in PB}; RW = rig.matrix_world.copy(); FOOT = {n: [v.index for v in body.data.vertices if (body.matrix_world @ v.co).z < .07 and ((body.matrix_world @ v.co).x > 0) == (n[-1] == 'L') and ((body.matrix_world @ v.co).y < .3) == (n[0] == 'f')] for n in ('fpaw_L', 'fpaw_R', 'hpaw_L', 'hpaw_R')}
def feet():
    o = body.evaluated_get(bpy.context.evaluated_depsgraph_get()); return {n: (min((o.matrix_world @ o.data.vertices[i].co).z for i in I), sum((o.matrix_world @ o.data.vertices[i].co).y for i in I) / len(I)) for n, I in FOOT.items()}
def study(name, T, n):
    L = [feet() for f in range(n) if sc.frame_set(f) is None]; v = [(b[k][1] - a[k][1]) * 24 * K for a, b in zip(L, L[1:]) for k in FOOT if a[k][0] < .035 and b[k][0] < .035]; print(name, n, 'frames; feet go back at', round(float(np.median(v)), 2) if v else 0, 'm/s; lowest foot', round(min(min(q[0] for q in l.values()) for l in L) * K, 3), 'to', round(max(min(q[0] for q in l.values()) for l in L) * K, 3), 'lift', round(max(q[0] for l in L for q in l.values()) * K, 2)); return L
use(KEEP['Idle']); ID = [at(f) for f in range(87)]; study('Idle', 0, 86); use(KEEP['Walk']); study('Walk', 0, 37); use(KEEP['Trot']); L = study('Trot', 0, 49); TR = [at(f / 4) for f in range(98)]; CY = 24.5
land = {n: max(range(24), key=lambda f: -L[f][n][1]) / CY for n in FOOT}; print('reach at', {k: round(v, 2) for k, v in land.items()})
def tilt(n, deg):
    b = PB[n]; h = RW @ b.head; M = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, 'X') @ Matrix.Translation(-h) @ RW @ b.matrix; b.matrix = RW.inverted() @ M; bpy.context.view_layer.update()
def put(P_):
    for n, (l, q) in P_.items(): PB[n].location = l; PB[n].rotation_quaternion = q
    bpy.context.view_layer.update()
def rise(dz): b = PB['pelvis']; b.location += b.bone.matrix_local.to_3x3().inverted() @ (RW.to_3x3().inverted() @ Vector((0, 0, dz)))
def clip(name, n, fn):
    if name in KEEP: bpy.data.actions.remove(KEEP[name])
    a = bpy.data.actions.new(name); a.use_fake_user = True; AD.action = None
    frames = []
    for f in range(n + 1): fn(f / n, f); frames.append({b.name: (b.location.copy(), b.rotation_quaternion.copy()) for b in PB})
    frames[-1] = frames[0]; AD.action = a
    for f, P_ in enumerate(frames):
        for m_n, (l, q) in P_.items():
            b = PB[m_n]; b.rotation_mode = 'QUATERNION'; b.location = l
            if f: q = q.copy(); q.make_compatible(frames[f - 1][m_n][1]); frames[f] = {**frames[f], m_n: (l, q)}
            b.rotation_quaternion = q; b.keyframe_insert('location', frame=f); b.keyframe_insert('rotation_quaternion', frame=f)
    KEEP[name] = a; study(name, 0, n)
tau = 2 * math.pi
def eat(t, f):
    put(ID[round(t * 86) % 86]); c = abs(math.sin(tau * 3 * t))
    for n, d in (('chest', EAT[0]), ('neck1', EAT[1] + 1.5 * math.sin(tau * t)), ('neck2', EAT[2]), ('head', EAT[3] + 3 * c), ('scapula_L', -EAT[0]), ('scapula_R', -EAT[0])): tilt(n, d)
def look(t, f):
    put(ID[round(t * 86) % 86])
    for n, d in (('neck1', 14 + 1.5 * math.sin(tau * t)), ('neck2', 10), ('head', -6 + 3 * math.sin(tau * t + 1))): tilt(n, d)
EAT = [float(v) for v in os.environ.get('EAT', '8,105,12,-72').split(',')]
use(KEEP['Walk']); WK = [at(f / 4) for f in range(148)]; Q_ = __import__('mathutils').Quaternion
LEG = {'fpaw': ('scapula', 'upperarm', 'forearm', 'metacarpus', 'fpaw'), 'hpaw': ('thigh', 'shin', 'metatarsus', 'hpaw')}; WHEN = {'hpaw_L': 0, 'hpaw_R': .11, 'fpaw_L': .36, 'fpaw_R': .5}
def mean(T_, n): q = np.zeros(4); R0 = T_[0][n][1]; [q.__iadd__(np.array(x[n][1] if x[n][1].dot(R0) > 0 else -x[n][1])) for x in T_]; return Q_(q / np.linalg.norm(q))
def flat(T_): # which way each hoof points in the world, as recorded
    L_ = []
    for P_ in T_: put(P_); L_.append({n: (RW @ PB[n].matrix).to_quaternion() for n in FOOT})
    return L_
def strider(T_, big, small): return {'T': T_, 'M': {k + s_: mean(T_, k + s_) for L_ in LEG.values() for k in L_ for s_ in ('_L', '_R')}, 'F': flat(T_), 'big': big, 'small': small}
def stride(G, t, off=None):   # every leg makes its recorded stride, longer, with the sole held as recorded
    T_ = G['T']; n_ = len(T_); X = lambda u: int(round((u % 1) * n_)) % n_; put(T_[X(t)] if off is None else {n: T_[0][n] for n in T_[0]}); I_ = {}
    for e, names in LEG.items():
        for s_ in ('_L', '_R'):
            I_[e + s_] = X(t + (off[e + s_] if off else 0))
            for k in names:
                q = T_[I_[e + s_]][k + s_][1]; m = G['M'][k + s_]; d = m.inverted() @ q; d = -d if d.w < 0 else d; ax_, an = d.to_axis_angle(); PB[k + s_].rotation_quaternion = m @ Q_(ax_, an * (G['big'] if k in ('thigh', 'upperarm', 'scapula') else G['small']))
    bpy.context.view_layer.update(); return I_
def sole(G, I_):
    for n, i_ in I_.items(): b = PB[n]; M = RW @ b.matrix; l, q, c = M.decompose(); b.matrix = RW.inverted() @ Matrix.LocRotScale(l, G['F'][i_][n], c)
    bpy.context.view_layer.update()
def ground(up=0): rise(-min(q[0] for q in feet().values()) + .002 + up); bpy.context.view_layer.update()
GW, GT, GR = strider(WK, 1.5, 1.12), strider(TR, 1.95, 1.2), strider(TR, 2.3, 1.2); OFF = {n: land[n] - WHEN[n] for n in FOOT}
def walk(t, f): sole(GW, stride(GW, t)); ground()
def trot(t, f): I_ = stride(GT, t); tilt('tail1', 12); sole(GT, I_); ground(.035 * max(0, math.sin(tau * 2 * t + TROT)))
TROT = -tau * 2 * (land['fpaw_L'] - .02) + math.pi    # off the ground just before each pair lands
def run(t, f):
    I_ = stride(GR, t, OFF); w = math.sin(tau * (t - .12)); tilt('pelvis', 4.5 * w); tilt('neck1', 16 - 7 * w); tilt('neck2', 10 - 5 * w); tilt('head', -14 + 4 * w); tilt('tail1', 38 + 6 * w); tilt('tail2', -12); sole(GR, I_); u = (t - .72) / .28; ground(.09 * math.sin(math.pi * u) if 0 < u < 1 else 0)
clip('Eat', 86, eat); clip('Look', 86, look); clip('Walk', 28, walk); clip('Trot', 16, trot); clip('Run', 13, run); AD.action = None; put(RB)
rig.scale = [c * K for c in rig.scale]; bpy.ops.export_scene.gltf(filepath=out, export_image_format='WEBP', export_image_quality=82, export_animation_mode='ACTIONS', export_yup=True, export_influence_nb=4, export_force_sampling=True, export_frame_step=1, export_vertex_color='MATERIAL'); print('horse', os.path.getsize(out) >> 10, 'KB')
