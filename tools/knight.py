"""Puts the painted knight together for the game: one skeleton, his pieces in groups that can be left off (coat, mail, plates, hood, helmet,
mask, hair), hair and eyebrows fitted from a townsman with the same point pairs that carried the skin across.
python tools/knight.py <work folder> out.glb"""
import bpy, sys, os
import numpy as np
S, out = sys.argv[1:3]; bpy.ops.wm.open_mainfile(filepath=S + '/knight.blend'); O = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}; rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
GROUP = {'base': ['SK_pants', 'SK_boots', 'SK_gloves', 'SK_belt_1'], 'coat': ['SK_cloak', 'SK_hauberk_short', 'SK_strap_2'], 'mail': ['SK_hauberk'], 'plates': ['SK_shield_top', 'SK_strap_1', 'SK_shield_down', 'SK_belt_3', 'SK_srtap_3'], 'hood': ['SK_hood'], 'helmet': ['SK_helmet'], 'mask': ['SK_mask'], 'head': ['SK_Head'], 'eyes': ['SK_Eye'], 'bag': ['SK_bag']}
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
def only_head(o): o.vertex_groups.clear(); g = o.vertex_groups.new(name='head'); g.add(range(len(o.data.vertices)), 1, 'REPLACE'); m = o.modifiers.new('a', 'ARMATURE'); m.object = rig; o.parent = rig; o.matrix_parent_inverse = rig.matrix_world.inverted()
W = np.load(S + '/warp.npz'); A, B = W['B'], W['A']; n = len(A); D = np.linalg.norm(A[:, None] - A[None], axis=2); K = np.block([[D + np.eye(n) * 1e-4, np.c_[np.ones(n), A]], [np.c_[np.ones(n), A].T, np.zeros((4, 4))]]); C = np.linalg.solve(K, np.r_[B, np.zeros((4, 3))]); warp = lambda q: np.linalg.norm(q[:, None] - A[None], axis=2) @ C[:n] + np.c_[np.ones(len(q)), q] @ C[n:]
old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath='/home/user/My-Game/public/models/folk/m3.glb'); new = [o for o in bpy.data.objects if o not in old]; hair = []
for o in new:
    if o.type == 'MESH' and ('short01' in o.name or 'eyebrow' in o.name):
        q = np.array([o.matrix_world @ v.co for v in o.data.vertices]); q = warp(q); h = bpy.data.objects.new('hair', o.data.copy()); bpy.context.scene.collection.objects.link(h)
        for v, p in zip(h.data.vertices, q): v.co = p
        for s in h.material_slots: s.material.name = 'knight_eyebrow' if 'eyebrow' in o.name else 'knight_short01'
        only_head(h); hair.append(h)
for o in new: bpy.data.objects.remove(o)
def join(L, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in L: o.select_set(True)
    bpy.context.view_layer.objects.active = L[0]; len(L) > 1 and bpy.ops.object.join(); L[0].name = 'k_' + name; L[0].data.name = 'k_' + name; [setattr(p, 'use_smooth', True) for p in L[0].data.polygons]; return L[0]
for g, L in GROUP.items():
    L = [O[n] for n in L if n in O]
    for o in L:
        if len(o.data.polygons) > 1500 and o.name not in ('SK_Head',): bpy.context.view_layer.objects.active = o; m = o.modifiers.new('thin', 'DECIMATE'); m.ratio = .7; bpy.ops.object.modifier_move_to_index(modifier='thin', index=0); bpy.ops.object.modifier_apply(modifier='thin')
    join(L, g)
hb = [h for h in hair if 'eyebrow' in h.material_slots[0].material.name]; hs = [h for h in hair if h not in hb]; join(hb, 'brow'); join(hs, 'hair')
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
R = [o for o in bpy.data.objects if o.type == 'MESH']; tri = sum(len(p.vertices) - 2 for o in R for p in o.data.polygons); bpy.ops.wm.save_as_mainfile(filepath=S + '/knight1.blend')
bpy.ops.export_scene.gltf(filepath=out, export_image_format='WEBP', export_image_quality=80, export_animations=False, export_yup=True, export_influence_nb=4, export_morph=False); print('knight', os.path.getsize(out) >> 10, 'KB, triangles', tri, [o.name for o in R])
