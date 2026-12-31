"""Prepares the owner's ranger: takes her out of the animator's file, gives her bones the names our people use, drops control bones and face
shapes, and binds plain painted materials. python tools/ranger.py cassandrae.blend out.glb"""
import bpy, sys, os, re
import numpy as np
src, out = sys.argv[1:3]; bpy.ops.wm.open_mainfile(filepath=src, use_scripts=False, load_ui=False); D = bpy.data
rig = D.objects['Rig']; body, eye = D.objects['Hair.001'], D.objects['Eye']
for o in list(D.objects):
    if o not in (rig, body, eye): D.objects.remove(o)
if rig.animation_data: rig.animation_data_clear()
body.shape_key_clear()
for m in list(body.modifiers):
    if m.type == 'ARMATURE' and m.object is None: body.modifiers.remove(m)
for b in rig.pose.bones:
    for c in list(b.constraints): b.constraints.remove(c)
    b.matrix_basis.identity()
N = {'spine': 'pelvis', 'spine.001': 'spine_01', 'spine.002': 'spine_02', 'spine.003': 'spine_03', 'Neck': 'neck_01', 'Neck.001': 'neck_02', 'Head': 'head'}
for S_, s in (('L', 'l'), ('R', 'r')):
    N.update({f'shoulder.{S_}': f'clavicle_{s}', f'upper_arm.{S_}': f'upperarm_{s}', f'forearm.{S_}': f'lowerarm_{s}', f'hand.{S_}': f'hand_{s}', f'thigh.{S_}': f'thigh_{s}', f'shin.{S_}': f'calf_{s}', f'foot.{S_}': f'foot_{s}', f'toe.{S_}': f'ball_{s}'})
for f in ('Index', 'Middle', 'Ring', 'Pinky', 'Thumb'):
    for s in 'lr':
        root = {('Ring', 'r'): 'Pinky.r.003', ('Pinky', 'r'): 'Pinky.r'}.get((f, s), f'{f}.{s}'); b = rig.data.bones.get(root); i = 1
        while b and i < 4: N[b.name] = f'{f.lower()}_0{i}_{s}'; b = next(iter(b.children), None); i += 1
if 'Pinky.r' in rig.data.bones and 'Pinky.r' not in N: print('right little finger', [(b.name, b.parent.name) for b in rig.data.bones if 'Pinky.r' in b.name])
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT'); E = rig.data.edit_bones
for b in E: b.use_connect = False
used = {g.name for o in (body, eye) for g in o.vertex_groups}
for b in list(E):
    if b.name not in N and (b.name not in used or b.name.startswith(('Eye', 'heel'))): E.remove(b)
bpy.ops.object.mode_set(mode='OBJECT')
for o in (body, eye):
    to = {'Eye.l': 'Head', 'Eye.r': 'Head', 'Eye Controller': 'Head', 'heel.02.L': 'foot.L', 'heel.02.R': 'foot.R'}   # control bones that carried weight hand it on
    for a, b in to.items():
        g = o.vertex_groups.get(a)
        if g and b in o.vertex_groups or g and b in rig.data.bones:
            h = o.vertex_groups.get(b) or o.vertex_groups.new(name=b)
            for v in o.data.vertices:
                for x in v.groups:
                    if x.group == g.index: w = x.weight; h.add([v.index], w, 'ADD'); break
    for g in list(o.vertex_groups):
        if g.name not in rig.data.bones: o.vertex_groups.remove(g)
for a, b in N.items():
    if a in rig.data.bones: rig.data.bones[a].name = b
print('bones', len(rig.data.bones), [b.name for b in rig.data.bones if b.parent is None], [b.name for b in rig.data.bones if not re.search(r'_[lr]$|spine|pelvis|neck|head', b.name)])
def img(name, size):
    i = next((i for i in D.images if i.name.lower().startswith(name.lower())), None)
    if i and i.size[0] > size: i.scale(size, size); i.pack()
    return i
def mat(name, pic, size, alpha=None, metal=True):
    m = D.materials.new(name); m.use_nodes = True; T, L = m.node_tree.nodes, m.node_tree.links; P = T['Principled BSDF']; c, r, me, n = img(pic + '_Base_color', size), img(pic + '_Roughness', 512), img(pic + '_Metallic', 512), img(pic + '_Normal', size // 2 if size > 512 else size)
    if alpha is None or not alpha.startswith('only:'):
        a = img(alpha, size) if alpha else None
        if a: # colour and cut-out in one picture
            x = np.array(c.pixels[:], np.float32).reshape(-1, 4); y = np.array(a.pixels[:], np.float32).reshape(-1, 4)
            if a.size[0] != c.size[0]: a.scale(*c.size); y = np.array(a.pixels[:], np.float32).reshape(-1, 4)
            x[:, 3] = y[:, 0]; k = D.images.new(name + '_c', c.size[0], c.size[1], alpha=True); k.pixels = x.ravel(); k.pack(); c = k
        q = T.new('ShaderNodeTexImage'); q.image = c; L.new(q.outputs[0], P.inputs['Base Color']); a and L.new(q.outputs[1], P.inputs['Alpha'])
        rm = D.images.new(name + '_rm', 512, 512); R = np.array(r.pixels[:], np.float32).reshape(-1, 4)[:, 0]; X = np.ones((512 * 512, 4), np.float32); X[:, 1] = R; X[:, 2] = np.array(me.pixels[:], np.float32).reshape(-1, 4)[:, 0] if me and metal else 0; rm.colorspace_settings.name = 'Non-Color'; rm.pixels = X.ravel(); rm.pack(); q = T.new('ShaderNodeTexImage'); q.image = rm; s = T.new('ShaderNodeSeparateColor'); L.new(q.outputs[0], s.inputs[0]); L.new(s.outputs[1], P.inputs['Roughness']); L.new(s.outputs[2], P.inputs['Metallic']); q = T.new('ShaderNodeTexImage'); n.colorspace_settings.name = 'Non-Color'; q.image = n; u = T.new('ShaderNodeNormalMap'); L.new(q.outputs[0], u.inputs['Color']); L.new(u.outputs[0], P.inputs['Normal'])
    else: # hair and lashes are only a cut-out: white, dyed in the game
        a = img(alpha[5:], size); y = np.array(a.pixels[:], np.float32).reshape(-1, 4); x = np.ones_like(y); x[:, 3] = y[:, 0]; k = D.images.new(name + '_c', a.size[0], a.size[1], alpha=True); k.pixels = x.ravel(); k.pack(); q = T.new('ShaderNodeTexImage'); q.image = k; L.new(q.outputs[0], P.inputs['Base Color']); L.new(q.outputs[1], P.inputs['Alpha']); P.inputs['Roughness'].default_value = .6
    return m
MM = {'Skin': mat('ranger_body', 'Skin', 1024), 'Fabric': mat('ranger_dress', 'Fabric', 1024, 'Fabric_Opacity'), 'Hip Belt And Arm Gaurd': mat('ranger_guard', 'Hip Belt And Arm Gaurd', 1024), 'Belt And Shoulder gaurd': mat('ranger_strap', 'Belt And Shoulder gaurd', 1024), 'Hip Cloth': mat('ranger_sash', 'Hip Cloth', 512, 'Hip Cloth_Opacity'), 'Pant': mat('ranger_hose', 'Pant, Boots And Pouch', 512), 'Eye': mat('ranger_iris', 'Eye', 512), 'Hair': mat('ranger_locks', '', 1024, 'only:Hair_Transparency'), 'Eye Lash': mat('ranger_lash', '', 256, 'only:Eye_Lash')}
for o in (body, eye):
    for s in o.material_slots: s.material = MM[s.material.name]
    for p in o.data.polygons: p.use_smooth = True
    if o.data.uv_layers.active: [o.data.uv_layers.remove(u) for u in [u for u in o.data.uv_layers if not u.active_render]] if len(o.data.uv_layers) > 1 else 0
bpy.context.view_layer.objects.active = body; md = body.modifiers.new('thin', 'DECIMATE'); md.ratio = .62; bpy.ops.object.modifier_move_to_index(modifier='thin', index=0); bpy.ops.object.modifier_apply(modifier='thin')
body.name = body.data.name = 'r_body'; eye.name = eye.data.name = 'r_eyes'
for a in list(D.actions): D.actions.remove(a)
bpy.ops.export_scene.gltf(filepath=out, export_image_format='WEBP', export_image_quality=80, export_animations=False, export_yup=True, export_influence_nb=4, export_morph=False, use_visible=False); print('ranger', os.path.getsize(out) >> 10, 'KB')
