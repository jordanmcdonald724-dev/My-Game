"""Step 1: read the painted map -> land / sand / forest / rock / snow masks."""
import numpy as np, cv2
from PIL import Image
im=np.array(Image.open('art/map.webp').convert('RGB')); print(im.shape)
f=im.astype(np.float32)/255
hsv=cv2.cvtColor(f,cv2.COLOR_RGB2HSV); H,S,V=hsv[...,0],hsv[...,1],hsv[...,2]
R,G,B=f[...,0],f[...,1],f[...,2]
water=(H>150)&(H<235)&(S>.28)&(B>R*1.25)
yy,xx=np.mgrid[0:im.shape[0],0:im.shape[1]]
# clouds in the corners + labels/compass/ships over the sea
def box(x0,y0,x1,y1): return (xx>=x0)&(xx<=x1)&(yy>=y0)&(yy<=y1)
force=box(0,0,130,120)|box(0,590,24,770)|box(0,1050,150,1254)|box(140,1130,268,1254)|box(1110,1130,1254,1254)|box(1165,690,1254,790)|box(1180,10,1254,110)
force|=box(600,478,692,524)|box(495,806,628,832)|box(980,993,1150,1034)|box(530,1055,590,1110)|box(668,1115,695,1155)|box(645,572,675,604)|box(675,650,695,675)|box(525,995,545,1020)|box(305,900,365,935)
water|=force
land=~water
land=cv2.morphologyEx(land.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3)))
# rivers/lakes: strip thin or enclosed water
w=cv2.morphologyEx(1-land,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))
n,l,st,_=cv2.connectedComponentsWithStats(w); big=1+np.argmax(st[1:,4]); w=(l==big).astype(np.uint8)
# navigable straits round the Highlands
for pts,wd in [([(395,262),(350,232),(300,215),(255,205),(225,180),(205,150)],15),([(840,300),(880,268),(925,240),(950,205),(965,170)],15)]:
    cv2.polylines(w,[np.array(pts,np.int32)],False,1,wd,cv2.LINE_AA)
land=1-w
n,l,st,_=cv2.connectedComponentsWithStats(land,connectivity=4)
for i in range(1,n):
    if st[i,4]<45: land[l==i]=0
blur=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
edge=cv2.distanceTransform(land,cv2.DIST_L2,5)
sand=(land>0)&(H<55)&(S>.1)&(S<.45)&(V>.62)&(edge<26)
sand=cv2.morphologyEx(sand.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3)))
forest=(land>0)&(G>B*1.12)&(V<.36)&(S>.25)
snow=(land>0)&(V>.68)&(S<.2)&(yy<150)&(xx>430)&(xx<770)
rock=(land>0)&(S<.3)&(V>.28)&(sand==0)&(~snow)
autumn=(land>0)&(H>25)&(H<52)&(S>.55)&(V>.3)
grass=(land>0)&(H>38)&(H<75)&(S>.35)&(V>.36)
np.savez('/tmp/claude-0/s/465175083059/scratchpad/masks.npz',land=land,sand=blur(sand,2),forest=blur(forest,4),snow=blur(snow,5),rock=blur(rock,4),autumn=blur(autumn,5),grass=blur(grass,4),V=V,img=im)
o=np.zeros_like(im); o[...]=(20,50,90)
o[land>0]=(120,130,70);o[rock&(land>0)]=(130,130,130);o[forest]=(20,70,20);o[sand>0]=(240,210,130);o[snow]=(255,255,255);o[autumn]=(220,140,20)
Image.fromarray(np.hstack([im,o])).resize((1700,850)).save('/tmp/claude-0/s/465175083059/scratchpad/mask.png')
print(land.mean())
