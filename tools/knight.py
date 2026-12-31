"""Puts the painted knight together for the game: one skeleton, his pieces in groups that can be left off (coat, mail, plates, hood, helmet,
mask, hair), hair and eyebrows fitted from a townsman with the same point pairs that carried the skin across.
python tools/knight.py <work folder> out.glb"""
import bpy, sys, os
import numpy as np
S, out = sys.argv[1:3]; bpy.ops.wm.open_mainfile(filepath=S + '/knight.blend'); O = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}; rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
GROUP = {'base': ['SK_boots', 'SK_belt_1'], 'pants': ['SK_pants'], 'gloves': ['SK_gloves'], 'hands': ['SK_Hend'], 'shirt': ['shirt'], 'cowl': ['cowl'], 'coat': ['SK_cloak', 'SK_strap_2'], 'sleeves': ['SK_hauberk_short'], 'mail': ['SK_hauberk'], 'plates': ['SK_shield_top', 'SK_strap_1', 'SK_shield_down', 'SK_belt_3', 'SK_srtap_3'], 'hood': ['SK_hood'], 'helmet': ['SK_helmet'], 'mask': ['SK_mask'], 'head': ['SK_Head'], 'eyes': ['SK_Eye'], 'bag': ['SK_bag']}
keep = {n for g in GROUP.values() for n in g}
for n, o in list(O.items()):
    if n not in keep: bpy.data.objects.remove(o); del O[n]
def mat(name, pic, cloth=False, size=None, rs=512):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; P = N['Principled BSDF']
    def t(k, cs, sz): q = N.new('ShaderNodeTexImage'); q.image = bpy.data.images.load(f'{S}/kt_{pic}_{k}.png'); q.image.colorspace_settings.name = cs; q.image.alpha_mode = 'CHANNEL_PACKED'; (sz and sz < q.image.size[0] and q.image.scale(sz, sz)); q.image.pack(); return q
    c = t('c', 'sRGB', size); L.new(c.outputs[0], P.inputs['Base Color']); 
    if cloth: L.new(c.outputs[1], P.inputs['Alpha'])
    s = N.new('ShaderNodeSeparateColor'); L.new(t('r', 'Non-Color', rs).outputs[0], s.inputs[0]); L.new(s.outputs[1], P.inputs['Roughness']); L.new(s.outputs[2], P.inputs['Metallic']); u = N.new('ShaderNodeNormalMap'); L.new(t('n', 'Non-Color', size and size // 2 or None).outputs[0], u.inputs['Color']); L.new(u.outputs[0], P.inputs['Normal']); return m
M = {'things_top': mat('knight_top', 'top', True, None, 1024), 'thihgs_down_shield': mat('knight_low', 'low', True, None, 1024), 'face': mat('knight_body', 'face', False, 1024), 'body': mat('knight_hand', 'body', False, 512, 256), 'Eyes': mat('knight_eye', 'eye', False, 256, 128), 'Clo': None}; M['Clo'] = M['things_top']
for o in O.values(): # the coat's lining had a picture of its own: it takes a piece of the coat instead
    for i, s in enumerate(o.material_slots):
        if s.material.name.split('.')[0] == 'Clo':
            uv = o.data.uv_layers[0].data
            for p in o.data.polygons:
                if p.material_index == i:
                    for l in p.loop_indices: u, v = uv[l].uv; uv[l].uv = (.53 + (u % 1) * .16, .27 + (v % 1) * .35)
for o in O.values():
    if o.data.shape_keys: o.shape_key_clear()
    for s in o.material_slots: s.material = M[s.material.name.split('.')[0]]
# civilian clothes from his own shapes: a long-sleeved shirt off the arms, a wool cowl off the mail hood, bare hands. All take a piece of the coat's wool
import bmesh, math
wx = abs((rig.matrix_world @ rig.data.bones['hand_l'].head_local).x); linen = M['things_top'].copy(); linen.name = 'knight_linen'; legs = M['thihgs_down_shield'].copy(); legs.name = 'knight_pants'; O['SK_pants'].material_slots[0].material = legs
def keepfaces(o, f): b = bmesh.new(); b.from_mesh(o.data); mw = o.matrix_world; bmesh.ops.delete(b, geom=[q for q in b.faces if not f(mw @ q.calc_center_median())], context='FACES'); b.to_mesh(o.data); b.free()
def twin(o, name): q = o.copy(); q.data = o.data.copy(); q.name = name; bpy.context.scene.collection.objects.link(q); O[name] = q; q.data.materials.clear(); q.data.materials.append(linen); [setattr(p, 'material_index', 0) for p in q.data.polygons]; return q
arm = O['SK_Hend']; sh = twin(arm, 'shirt'); keepfaces(sh, lambda c: abs(c.x) < wx + .004); keepfaces(arm, lambda c: abs(c.x) > wx - .03); mw = sh.matrix_world; inv = mw.inverted(); P = np.array([mw @ v.co for v in sh.data.vertices]); nm = [(mw.to_3x3() @ v.normal).normalized() for v in sh.data.vertices]; ax = np.abs(P[:, 0]); bins = np.linspace(ax.min(), ax.max() + 1e-6, 14); mid = [(P[(ax >= a) & (ax <= b)][:, 1:].min(0) + P[(ax >= a) & (ax <= b)][:, 1:].max(0)) / 2 if ((ax >= a) & (ax <= b)).any() else np.zeros(2) for a, b in zip(bins[:-1], bins[1:])]; xc = (bins[1:] + bins[:-1]) / 2; mid = np.array(mid); cen = lambda x: np.array([np.interp(x, xc, mid[:, 0]), np.interp(x, xc, mid[:, 1])])
for v, p, n_ in zip(sh.data.vertices, P, nm): a = abs(p[0]); t = min(1, max(0, (a - .36) / .06)); g = .004 + .010 * t + .004 * t * math.sin(a * 95 + p[1] * 30); v.co = inv @ (type(v.co)(p) + n_ * g)
uv = sh.data.uv_layers[0].data
for p in sh.data.polygons:
    L_ = [(l, P[sh.data.loops[l].vertex_index]) for l in p.loop_indices]; an = []
    for l, q in L_: c = cen(abs(q[0])); an.append(math.atan2(q[1] - c[0], q[2] - c[1]))
    for (l, q), a in zip(L_, an): a = a + (2 * math.pi if a < an[0] - math.pi else -2 * math.pi if a > an[0] + math.pi else 0); uv[l].uv = (.53 + (abs(q[0]) - .15) * .36, .36 + a / 6.283 * .17)
cowl = twin(O['SK_hood'], 'cowl'); U = np.array([l.uv for l in cowl.data.uv_layers[0].data]); lo, hi = U.min(0), U.max(0)
for l, u in zip(cowl.data.uv_layers[0].data, U): l.uv = (.53 + (u[0] - lo[0]) / (hi[0] - lo[0]) * .17, .28 + (u[1] - lo[1]) / (hi[1] - lo[1]) * .13)
def only_head(o): o.vertex_groups.clear(); g = o.vertex_groups.new(name='head'); g.add(range(len(o.data.vertices)), 1, 'REPLACE'); m = o.modifiers.new('a', 'ARMATURE'); m.object = rig; o.parent = rig; o.matrix_parent_inverse = rig.matrix_world.inverted()
W = np.load(S + '/warp.npz'); A, B = W['B'], W['A']; n = len(A); D = np.linalg.norm(A[:, None] - A[None], axis=2); K = np.block([[D + np.eye(n) * 1e-4, np.c_[np.ones(n), A]], [np.c_[np.ones(n), A].T, np.zeros((4, 4))]]); C = np.linalg.solve(K, np.r_[B, np.zeros((4, 3))]); warp = lambda q: np.linalg.norm(q[:, None] - A[None], axis=2) @ C[:n] + np.c_[np.ones(len(q)), q] @ C[n:]
with bpy.data.libraries.load(S + '/fit_man.blend') as (a, b): b.objects = [z_ for z_ in a.objects if z_.startswith(('ArmAmr', 'Ch_Ch', 'ChestArmor', 'Parts'))]
for o in [o for o in b.objects if o.type == 'MESH']: # the owner's fantasy armour, already fitted by tools/fit.py
    bpy.context.scene.collection.objects.link(o); o.parent = rig; o.matrix_parent_inverse = rig.matrix_world.inverted(); O[o.name] = o; GROUP.setdefault('harness', []).append(o.name)
    for md_ in o.modifiers: md_.object = rig
    for s in o.material_slots:
        s.material.name = 'harness_' + s.material.name.split('.')[0].lower()
        for t_ in s.material.node_tree.nodes:
            if t_.type == 'TEX_IMAGE' and t_.image and t_.image.size[0] > 512 and (t_.image.colorspace_settings.name != 'sRGB' or 'parts' in s.material.name or s.material.name == 'harness_material'): t_.image.scale(512, 512); t_.image.pack()
hair = []; ref = None
def marks(L): b = next(o for o in L if o.type == 'MESH' and o.name.split('.')[1].endswith('generic')); V = np.array([b.matrix_world @ v.co for v in b.data.vertices]); h = V[V[:, 2] > V[:, 2].max() - .2]; f = h[np.abs(h[:, 0]) < .012]; n_ = f[f[:, 1].argmin()]; return np.array([0, n_[1], n_[2]]), V[:, 2].max(), h[:, 1].max(), np.abs(h[h[:, 2] > n_[2] + .07][:, 0]).max()
for body, keys in (('m3', ('short01', 'eyebrow')), ('m1', ('short03',)), ('m2', ('ponytail01',)), ('m4', ('hair_05',))): # hair of the others is first fitted to the same townsman
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'/home/user/My-Game/public/models/folk/{body}.glb'); new = [o for o in bpy.data.objects if o not in old]; mk = marks(new); ref = ref or mk
    for o in new:
        k = next((k for k in keys if o.type == 'MESH' and k in o.name), None)
        if not k: continue
        q = np.array([o.matrix_world @ v.co for v in o.data.vertices]); s_ = np.array([ref[3] / mk[3], (ref[2] - ref[0][1]) / (mk[2] - mk[0][1]), (ref[1] - ref[0][2]) / (mk[1] - mk[0][2])]); q = warp((q - mk[0]) * s_ + ref[0]); h = bpy.data.objects.new('hair', o.data.copy()); bpy.context.scene.collection.objects.link(h); h['k'] = {'eyebrow': 'brow', 'short01': 'hair', 'short03': 'crop', 'ponytail01': 'pony', 'hair_05': 'shag'}[k]
        for v, p in zip(h.data.vertices, q): v.co = p
        for sl in h.material_slots: sl.material.name = 'knight_' + {'brow': 'eyebrow', 'hair': 'short01', 'crop': 'short03', 'pony': 'pony', 'shag': 'hair_05'}[h['k']]
        only_head(h); hair.append(h)
    for o in new: bpy.data.objects.remove(o)
def join(L, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in L: o.select_set(True)
    bpy.context.view_layer.objects.active = L[0]; len(L) > 1 and bpy.ops.object.join(); L[0].name = 'k_' + name; L[0].data.name = 'k_' + name; [setattr(p, 'use_smooth', True) for p in L[0].data.polygons]; return L[0]
for g, L in GROUP.items():
    L = [O[n] for n in L if n in O]
    for o in L:
        if len(o.data.polygons) > 1500 and g not in ('head', 'harness'): bpy.context.view_layer.objects.active = o; m = o.modifiers.new('thin', 'DECIMATE'); m.ratio = .7; bpy.ops.object.modifier_move_to_index(modifier='thin', index=0); bpy.ops.object.modifier_apply(modifier='thin')
    join(L, g)
for h in hair: join([h], h['k'])
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
R = [o for o in bpy.data.objects if o.type == 'MESH']; tri = sum(len(p.vertices) - 2 for o in R for p in o.data.polygons); bpy.ops.wm.save_as_mainfile(filepath=S + '/knight1.blend')
bpy.ops.export_scene.gltf(filepath=out, export_image_format='WEBP', export_image_quality=80, export_animations=False, export_yup=True, export_influence_nb=4, export_morph=False); print('knight', os.path.getsize(out) >> 10, 'KB, triangles', tri, [o.name for o in R])
