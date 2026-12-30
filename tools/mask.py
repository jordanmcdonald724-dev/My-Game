"""Step 1: trace the owner's references. Coast, sand, rock and snow come from docs/reference/terrain-reference.jpg
(no labels or clouds); forest and autumn colour come from the labelled map, art/map.webp."""
import numpy as np, cv2
from PIL import Image
im=np.array(Image.open('docs/reference/terrain-reference.jpg').convert('RGB')); lab=np.array(Image.open('art/map.webp').convert('RGB'))
f=im.astype(np.float32)/255
hsv=cv2.cvtColor(f,cv2.COLOR_RGB2HSV); H,S,V=hsv[...,0],hsv[...,1],hsv[...,2]
R,G,B=f[...,0],f[...,1],f[...,2]
water=(H>150)&(H<235)&(S>.28)&(B>R*1.25)
yy,xx=np.mgrid[0:im.shape[0],0:im.shape[1]]
# clouds in the corners + labels/compass/ships over the sea
def box(x0,y0,x1,y1): return (xx>=x0)&(xx<=x1)&(yy>=y0)&(yy<=y1)
force=box(305,900,365,935)|box(0,0,1254,5)|box(0,0,5,1254)  # the quarry jetty is built separately; frame edge
water|=force
land=~water
land=cv2.morphologyEx(land.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3)))
# rivers/lakes: strip thin or enclosed water
w=cv2.morphologyEx(1-land,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))
n,l,st,_=cv2.connectedComponentsWithStats(w); big=1+np.argmax(st[1:,4]); w=(l==big).astype(np.uint8)
# navigable straits round the Highlands
for pts,wd in [([(395,262),(350,232),(300,215),(255,205),(225,180),(205,150)],8),([(840,300),(880,268),(925,240),(950,205),(965,170)],8)]:
    cv2.polylines(w,[np.array(pts,np.int32)],False,1,wd,cv2.LINE_AA)
land=1-w
n,l,st,_=cv2.connectedComponentsWithStats(land,connectivity=4)
for i in range(1,n):
    if st[i,4]<45: land[l==i]=0
blur=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
edge=cv2.distanceTransform(land,cv2.DIST_L2,5)
sand=(land>0)&(H<55)&(S>.1)&(S<.45)&(V>.62)&(edge<26)
sand=cv2.morphologyEx(sand.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3)))
g2=lab.astype(np.float32)/255; h2=cv2.cvtColor(g2,cv2.COLOR_RGB2HSV)
forest=(land>0)&(g2[...,1]>g2[...,2]*1.12)&(h2[...,2]<.36)&(h2[...,1]>.25)
snow=(land>0)&(V>.68)&(S<.2)&(yy<150)&(xx>430)&(xx<770)
rock=(land>0)&(S<.3)&(V>.28)&(sand==0)&(~snow)
autumn=(land>0)&(h2[...,0]>25)&(h2[...,0]<52)&(h2[...,1]>.55)&(h2[...,2]>.3)
grass=(land>0)&(h2[...,0]>38)&(h2[...,0]<75)&(h2[...,1]>.35)&(h2[...,2]>.36)
np.savez('/tmp/claude-0/s/465175083059/scratchpad/masks.npz',land=land,sand=blur(sand,2),forest=blur(forest,4),snow=blur(snow,5),rock=blur(rock,4),autumn=blur(autumn,5),grass=blur(grass,4),V=V,img=im)
# coastline overlay on the reference, and an independent trace of the labelled map to compare with
ov=im.copy(); e=cv2.morphologyEx(land,cv2.MORPH_GRADIENT,np.ones((3,3))); ov[e>0]=(255,40,30); Image.fromarray(ov).save('docs/evidence/coastline-overlay.jpg',quality=88)
l2=~((h2[...,0]>150)&(h2[...,0]<235)&(h2[...,1]>.28)&(g2[...,2]>g2[...,0]*1.25)); core=box(150,130,1100,1050)
print('land fraction %.3f'%land.mean(),'| agreement with labelled map (cloud-free core) %.3f'%((l2==(land>0))&core).sum().__truediv__(core.sum()))
n,l,st,_=cv2.connectedComponentsWithStats(land); a=np.sort(st[1:,4])[::-1]; print('land masses over 2000 px:',(a>2000).sum(),' skerries:',(a<=2000).sum())
