"""Step 1: brings all the pieces of the knight onto one skeleton. python tools/knight_merge.py <work folder with in/knight>"""
import bpy,sys,math,glob,os,colorsys,json
from mathutils import Vector
S=sys.argv[1]; bpy.ops.wm.read_factory_settings(use_empty=True); rig=None
for f in sorted(glob.glob(S+'/in/knight/*/FBX/*.fbx')):
    old=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f); new=[o for o in bpy.data.objects if o not in old]
    a=next((o for o in new if o.type=='ARMATURE'),None)
    for o in new:
        if o.type!='MESH': continue
        if a and rig and a is not rig:
            m=o.matrix_world.copy(); o.parent=rig; o.matrix_world=m
            for q in o.modifiers:
                if q.type=='ARMATURE': q.object=rig
        for u in o.data.uv_layers[:1]: u.name='UVMap'
    if a:
        if rig is None: rig=a
        else: bpy.data.objects.remove(a)
ms=sorted([o for o in bpy.data.objects if o.type=='MESH'],key=lambda o:o.name)
M={}
for o in ms:
    for s in o.material_slots:
        b=s.material.name.split('.')[0]; M.setdefault(b,s.material); s.material=M[b]
bpy.ops.wm.save_as_mainfile(filepath=S+'/knight.blend')
print('N',len(ms),[(o.name,round(o.dimensions.z,2),[s.material.name for s in o.material_slots]) for o in ms])
