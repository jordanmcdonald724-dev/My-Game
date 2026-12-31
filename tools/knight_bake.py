"""Step 2. python tools/knight_bake.py <work folder> things_top face body; and again with thihgs_down_shield Clo Eyes"""
# shading in the creases (AO) and worn edges, baked into each picture's own layout; and the pieces' geometry for the painter
import bpy,sys
import numpy as np
S=sys.argv[1]; bpy.ops.wm.open_mainfile(filepath=S+'/knight.blend')
drop=[o for o in bpy.data.objects if o.type=='MESH' and (o.name.endswith('.001') or o.name in('SK_language','SK_lower_jaw','SK_upper_jaw','SK_hauberk_short','SK_Hend_short','SK_Torso','SK_Legs','SK_Head_2'))]
for o in drop: bpy.data.objects.remove(o)
ms=[o for o in bpy.data.objects if o.type=='MESH']; print([o.name for o in ms])
D={}
for o in ms:
    me=o.data; me.calc_loop_triangles(); M=o.matrix_world; N=M.to_3x3().inverted().transposed(); V=np.array([M@v.co for v in me.vertices],np.float32); nn=np.array([(N@v.normal).normalized() for v in me.vertices],np.float32); T=np.array([t.vertices for t in me.loop_triangles],np.int32); U=np.array([[me.uv_layers[0].data[l].uv for l in t.loops] for t in me.loop_triangles],np.float32); m=np.array([t.material_index for t in me.loop_triangles],np.int32); D[o.name+'|V']=V; D[o.name+'|N']=nn; D[o.name+'|T']=T; D[o.name+'|U']=U; D[o.name+'|M']=m; D[o.name+'|n']=np.array([s.material.name for s in o.material_slots])
np.savez(S+'/kgeo.npz',**D)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.render.bake.margin=6; sc.render.bake.use_clear=False
if not sc.world: sc.world=bpy.data.worlds.new('w')
which=sys.argv[2:]
for b in which:
    im=bpy.data.images.new('ao_'+b,1024,1024); im.generated_color=(1,1,1,1); m=bpy.data.materials[b]; m.use_nodes=True; n=m.node_tree.nodes.new('ShaderNodeTexImage'); n.image=im; m.node_tree.nodes.active=n
others=[]
for o in ms:
    for i,s in enumerate(o.material_slots):
        if s.material.name not in which:
            m=s.material; m.use_nodes=True; q=m.node_tree.nodes.new('ShaderNodeTexImage'); q.image=bpy.data.images.get('junk') or bpy.data.images.new('junk',16,16); m.node_tree.nodes.active=q
for o in ms:
    if not any(s.material.name in which for s in o.material_slots): continue
    # each outer piece is baked without what lies over it, so taking a piece off never leaves its shadow behind
    over={'SK_hauberk':['SK_cloak','SK_shield_top','SK_strap_1','SK_strap_2','SK_belt_1','SK_bag','SK_hood'],'SK_cloak':['SK_shield_top','SK_hood','SK_bag','SK_hauberk','SK_strap_1','SK_strap_2'],'SK_pants':['SK_cloak','SK_hauberk','SK_shield_down','SK_belt_3','SK_srtap_3'],'SK_Head':['SK_helmet','SK_mask','SK_hood'],'SK_Eye':['SK_helmet','SK_mask','SK_hood'],'SK_hood':['SK_helmet','SK_mask'],'SK_Hend':['SK_gloves','SK_hauberk','SK_cloak'],'SK_gloves':['SK_hauberk']}.get(o.name,[])
    for q in ms: q.hide_render=q.name in over or (o.name!='SK_helmet' and q.name=='SK_helmet')
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.bake(type='AO')
for b in which: im=bpy.data.images['ao_'+b]; im.filepath_raw=f'{S}/ao_{b}.png'; im.file_format='PNG'; im.save(); print('saved',b)
