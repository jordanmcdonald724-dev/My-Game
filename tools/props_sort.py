"""Gathers the loose parts of one FBX of the owner's Medieval Big Pack into whole props, by touch. bpy's python: tools/props_sort.py <file.FBX> <gap> <out, no ending>"""
import bpy,sys,os,math
import numpy as np, builtins; print=lambda *a:builtins.print(*a,flush=True)
from mathutils import Vector
f,gap,out=sys.argv[1],float(sys.argv[2]),sys.argv[3]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f); bpy.context.view_layer.update()
O=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.polygons)]; B=[]
for o in O:
    c=np.array([o.matrix_world@Vector(v) for v in o.bound_box]); B.append((c.min(0),c.max(0)))
lo=np.array([b[0] for b in B]); hi=np.array([b[1] for b in B]); print('PR',os.path.basename(f),len(O),'all',lo.min(0).round(2),hi.max(0).round(2))
n=len(O); up=list(range(n))
def r(i):
    while up[i]!=i: up[i]=up[up[i]]; i=up[i]
    return i
for i in range(n):
    t=np.where(((lo[i]-gap<=hi)&(hi[i]+gap>=lo)).all(1))[0]
    for j in t: a,b=r(i),r(int(j)); up[a]=b
G={}
for i in range(n): G.setdefault(r(i),[]).append(i)
G=sorted(G.values(),key=lambda g:(round(-hi[g].max(0)[1]/1),lo[g].min(0)[0])); K=[]
for k,g in enumerate(G):
    a,b=lo[g].min(0),hi[g].max(0); nf=sum(len(O[i].data.polygons) for i in g); print('PR',k,len(g),nf,(b-a).round(2)); K.append((a,b))
    bpy.ops.object.select_all(action='DESELECT'); [O[i].select_set(True) for i in g]; bpy.context.view_layer.objects.active=O[g[0]]
    for i in g: O[i].data=O[i].data.copy() if O[i].data.users>1 else O[i].data
    if len(g)>1: bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active; o.name=f'P{k:02d}'; bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
for o in list(bpy.data.objects):
    if not o.name.startswith('P') or o.type!='MESH': bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=out+'.blend')
# lay out on a grid for the sheet
N=len(K); C=math.ceil(math.sqrt(N*1.5)); sz=1.
for k,(a,b) in enumerate(K):
    o=bpy.data.objects[f'P{k:02d}']; m=max(b-a); s=.82/m; o.scale=(s,s,s); c=(a+b)/2; x,y=k%C,-(k//C); o.location=(x-c[0]*s,-c[1]*s,y-c[2]*s)
    t=bpy.data.curves.new('t','FONT'); t.body=str(k); t.size=.14; q=bpy.data.objects.new('t',t); bpy.context.scene.collection.objects.link(q); q.location=(x-.45,-.8,y+.33); q.rotation_euler=(math.pi/2,0,0)
for o in bpy.data.objects:
    if o.name.startswith('P') and o.type=='MESH': o.rotation_euler=(0,0,0)
m=bpy.data.materials.new('w'); m.diffuse_color=(.6,.45,.3,1)
sc=bpy.context.scene; cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; R=math.ceil(N/C); cam.data.type='ORTHO'; cam.data.ortho_scale=max(C,R*1.0)+.1
e=math.radians(68); cen=Vector(((C-1)/2,0,-(R-1)/2)); d=Vector((-.28,-1,.36)).normalized(); cam.location=cen+d*20; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
sc.render.engine='CYCLES'; sc.cycles.samples=6; sc.cycles.use_denoising=False; sc.cycles.max_bounces=1; W=bpy.data.worlds.new('w'); sc.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(.5,.55,.6,1); L=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); L.data.energy=3; L.rotation_euler=(.8,.4,.3); sc.collection.objects.link(L)
mm=bpy.data.materials.new('mm'); mm.use_nodes=True; mm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.55,.4,.25,1)
for o in bpy.data.objects:
    if o.type in('MESH','FONT'): o.data.materials.clear(); o.data.materials.append(mm)
sc.render.resolution_x=1200; sc.render.resolution_y=int(1200*max(R*1.05,1)/C) if R<=C else 1200; sc.render.filepath=out+'.png'; bpy.ops.render.render(write_still=True)
