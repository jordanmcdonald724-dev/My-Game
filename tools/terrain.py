"""Step 2: sculpt heights from the masks. 1 map pixel = 4 m, so the region is 5.0 km (3.1 miles) a side. Writes public/data/world.dat (gzip) and src/world-data.json."""
import numpy as np, cv2, json, gzip, subprocess
T='tools/work/'
m=np.load(T+'masks.npz'); land=m['land'];N=1254
yy,xx=np.mgrid[0:N,0:N].astype(np.float32)
rng=np.random.default_rng(7)
def blur(a,s): return cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
def noise(cell):
    n=int(N/cell)+4; g=rng.random((n,n)).astype(np.float32)
    r=cv2.resize(g,None,fx=cell,fy=cell,interpolation=cv2.INTER_CUBIC); return r[:N,:N]*2-1
def fbm(cell,o=5): 
    a=0;amp=1;t=0
    for i in range(o): a=a+noise(max(2,int(cell)))*amp;t+=amp;amp*=.5;cell/=2
    return a/t
def ridged(cell,o=5):
    a=0;amp=1;t=0;w=1
    for i in range(o):
        r=(1-np.abs(noise(max(2,int(cell)))*1.4).clip(0,1))**2; a=a+r*amp*w; w=r.clip(.2,1); t+=amp;amp*=.5;cell/=2
    return a/t
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
wx=xx+noise(40)*9+noise(14)*3; wy=yy+noise(40)*9+noise(14)*3
d=cv2.distanceTransform(land,cv2.DIST_L2,5); d=np.where(land>0,blur(d,.8),0)
sea=cv2.distanceTransform(1-land,cv2.DIST_L2,5)
G=lambda x,y,s,h:h*np.exp(-((wx-x)**2+(wy-y)**2)/(2*s*s))
rock=np.clip(m['rock']*1.3,0,1); beach=np.clip(blur(m['sand'],7)*2.6,0,1)
# regions
high=ss(300,235,yy)*ss(210,260,xx)*ss(985,945,xx)
wedge=((yy<380)&(xx>560)&(xx<790)&(yy<380-np.abs(xx-672)*.9)).astype(np.float32); 
hmask=np.zeros((N,N),np.uint8); n,l=cv2.connectedComponents(land); hl=l==l[200,640]; high=blur(hl,4)
east=blur(l==l[500,900],4); west=blur(l==l[430,300],4); isl=np.clip(1-high-east-west,0,1)
print('regions',high.mean(),east.mean(),west.mean(), len({l[200,640],l[500,900],l[430,300]}))
low=12+fbm(90)*9+G(190,185,50,30)+G(330,240,50,16)+G(525,340,60,34)+G(320,705,60,24)+G(720,850,45,30)+G(600,680,45,16)+G(70,320,50,28)+G(420,800,40,20)+G(90,480,35,14)
eas=27+fbm(80)*12+G(1080,150,60,44)+G(960,290,70,28)+G(770,520,60,26)+G(960,690,55,20)+G(1190,560,45,16)+G(840,770,35,18)
peaks=[(570,34,150,225),(520,62,115,172),(655,46,125,196),(600,112,125,170),(738,72,105,142),(468,88,85,104),(300,118,100,84),(885,118,95,82),(640,205,115,104),(345,200,70,46),(560,215,75,72),(835,205,75,66),(250,110,50,45),(720,250,60,60)]
acc=np.zeros((N,N),np.float32)
for x,y,r,h in peaks: acc+=(h*np.clip(1-np.hypot(wx-x,wy-y)/r,0,1)**1.15)**3
hi=26+acc**(1/3)+ridged(70)*34*ss(0,60,acc**(1/3))+fbm(60)*10
il=np.clip(5+d*1.15,0,34)+fbm(40)*5
base=high*hi+east*eas+west*low+isl*il
# coast: cliffs where the painting is rocky, gentle sand where it is sandy
cliff=1-np.exp(-d/(5.5+4*(1-rock))); base=np.maximum(base,2.5)
h=base*cliff+rock*np.minimum(d,3)*1.4
h+=rock*(ridged(26)-.35)*17*ss(1,9,d)*(1-beach)
h+=(ridged(12,3)-.4)*4*rock*ss(1,5,d)
bh=np.minimum(d*.42,10)+fbm(20)*.25
h=h*(1-beach)+np.minimum(bh,h+.5)*beach
h=np.where(land>0,np.maximum(h,.35+np.minimum(d,2)*.3),0)
# erosion
hard=(1-.55*rock)*(1-np.clip(beach*1.6,0,1)*.98)
h.astype('<f4').tofile(T+'h.f32'); hard.astype('<f4').tofile(T+'hard.f32')
subprocess.check_call([T+'erode',T+'h.f32',T+'hard.f32',T+'o.f32',str(N),'1500000'])
h=np.fromfile(T+'o.f32','<f4').reshape(N,N); h=np.where(land>0,np.maximum(h,.4),0)
h=h*.75+blur(h,1)*.25
bk=np.clip(beach*1.5,0,1)*ss(30,14,d); h=np.where(land>0,h*(1-bk)+np.maximum(np.minimum(d*.3,6),.3)*bk,h)
# building sites
sites={'home':(492,742,24,4.2),'ruin':(322,320,22,None),'hof':(335,482,28,None),'farm':(378,612,28,None),'tower':(380,1040,13,None),'keep':(1180,828,24,None),'summit':(612,150,13,None),'camp':(905,560,16,None),'marsh':(960,590,30,None)}
info={}
for k,(x,y,r,lv) in sites.items():
    dd=np.hypot(xx-x,yy-y); lv=lv or float(h[dd<r*.6].mean()); 
    h=h+(lv-h)*(ss(r,r*.5,dd))*(land>0); info[k]=[x,y,round(lv,2)]
# quarry
q=np.zeros((N,N),np.uint8); cv2.fillPoly(q,[np.array([(98,892),(118,872),(160,868),(205,872),(245,888),(268,908),(290,930),(262,958),(200,968),(150,950),(112,925)],np.int32)],1)
t2=np.zeros((N,N),np.uint8); cv2.fillPoly(t2,[np.array([(98,892),(118,872),(160,868),(205,872),(245,888),(200,898),(150,900),(112,905)],np.int32)],1)
rim=blur(q,10); h=h+rim*(1-q)*12*(yy<925)
qf=8+fbm(12)*.5; qb=blur(q,1.2); h=h*(1-qb)+qf*qb; tb=blur(t2,.9); h=h*(1-tb)+(18+fbm(10)*.4)*tb
info['quarry']=[190,935,8]
# lakes and rivers: level-controlled corridors
lakes=[(437,120,24,9,64),(782,157,20,8,70),(1012,437,50,33,24),(385,550,15,9,16)]
rivers=[
 [(437,122,64),(465,130,63),(482,150,58),(490,172,52),(492,181,50),(493,191,11),(493,205,4),(495,240,-2)],
 [(600,215,88),(625,240,80),(645,265,72),(662,285,64),(668,300,60),(670,311,14),(670,335,3),(672,378,-2)],
 [(782,160,70),(775,182,64),(772,215,50),(782,240,34),(786,248,12),(795,264,5),(797,290,-2)],
 [(385,550,16),(340,562,14.5),(310,580,12),(275,598,7),(240,612,2.5),(214,634,-1.5)],
 [(535,395,32),(525,435,27),(500,480,22),(455,490,20),(440,520,17.5),(455,545,15),(455,585,12),(478,620,9.5),(475,660,7.5),(482,695,5),(515,712,3.2),(538,735,1.2),(533,785,-1.5)],
 [(1035,462,24),(1048,490,23),(1050,525,20),(1035,560,17),(1032,595,15),(1060,618,10),(1085,628,4),(1104,646,-1.5)],
 [(1032,595,15),(985,605,14),(925,622,12),(880,625,10),(835,640,6),(815,665,3),(806,706,-1.5)],
 [(975,420,24),(935,400,22),(905,375,16),(890,355,8),(845,350,2),(812,342,-1.5)],
 [(1055,445,24),(1110,450,20),(1160,465,12),(1205,490,4),(1240,508,-1.5)]]
width=[4,3.4,2.4,2.2,2.6,3,2.4,2,2]
def cat(p):
    p=np.array(p,float); out=[]
    for i in range(len(p)-1):
        a,b,c,e=p[max(i-1,0)],p[i],p[i+1],p[min(i+2,len(p)-1)]; k=max(2,int(np.hypot(*(c-b)[:2])/2.5))
        for t in np.arange(k)/k:
            q=.5*(2*b+(c-a)*t+(2*a-5*b+4*c-e)*t*t+(3*b-a-3*c+e)*t**3); z=b[2]+(c[2]-b[2])*t; out.append((q[0],q[1],z))
    out.append(tuple(p[-1])); return np.array(out)
wet=np.zeros((N,N),np.float32); RV=[]
# organic wiggle
for ri,r in enumerate(rivers):
    c=cat(r); s=np.arange(len(c)); 
    env=np.minimum(1,np.minimum(s,s[::-1])/6); steep=np.abs(np.gradient(c[:,2]))
    c[:,0]+=np.sin(s*.55+ri)*1.6*env*(steep<1); c[:,1]+=np.cos(s*.43+ri*2)*1.6*env*(steep<1)
    c[:,2]=np.minimum.accumulate(c[:,2]); RV.append((c,width[ri]))
def corridor(h,c,w,path=False):
    best=np.full((N,N),1e9,np.float32); lev=np.zeros((N,N),np.float32)
    for (x0,y0,z0),(x1,y1,z1) in zip(c[:-1],c[1:]):
        R=26; X0,X1=int(max(0,min(x0,x1)-R)),int(min(N,max(x0,x1)+R)); Y0,Y1=int(max(0,min(y0,y1)-R)),int(min(N,max(y0,y1)+R))
        X,Y=xx[Y0:Y1,X0:X1],yy[Y0:Y1,X0:X1]; L=(x1-x0)**2+(y1-y0)**2+1e-6
        t=np.clip(((X-x0)*(x1-x0)+(Y-y0)*(y1-y0))/L,0,1); D=np.hypot(X-x0-t*(x1-x0),Y-y0-t*(y1-y0))
        b=best[Y0:Y1,X0:X1]; g=D<b; b[g]=D[g]; lev[Y0:Y1,X0:X1][g]=(z0+t*(z1-z0))[g]
    hw=w/2; bank=lev+.55+np.maximum(best-hw-1,0)*.22
    k=1-ss(hw+1.5,hw+17,best); h2=h*(1-k)+np.where((h>bank),bank+(h-bank)*ss(hw,hw+16,best),bank)*k
    if path: return np.where(best<18,h*ss(2.5,16,best)+lev*(1-ss(2.5,16,best)),h),best,lev
    bed=lev-1.15*(1-(best/(hw+1.1))**2).clip(-.6,1)
    h2=np.where(best<hw+1.6,np.minimum(h2,np.maximum(bed,lev-1.2)),h2)
    return np.where(best<30,h2,h),best,lev
for x,y,rx,ry,lv in lakes:
    e=np.hypot((wx*.35+xx*.65-x)/rx,(wy*.35+yy*.65-y)/ry); k=1-ss(1.05,2.3,e); tgt=np.where(h>lv+.8,lv+.8+(h-lv-.8)*ss(1,2.3,e),lv+.8)
    h=h*(1-k)+tgt*k; h=np.where(e<1.12,np.minimum(h,lv+.6-(1.12-e).clip(0,1)*(9 if rx>40 else 5)),h); wet=np.maximum(wet,1-ss(.95,1.35,e))
for c,w in RV:
    h,b,_=corridor(h,c,w); wet=np.maximum(wet,1-ss(w/2+.5,w/2+4,b))
# graded trail from the eastern strait to the summit beacon
climb=cat([(768,306,1),(748,290,10),(735,268,24),(748,235,42),(735,208,58),(712,186,78),(680,176,104),(645,168,130),(612,150,info['summit'][2])])
h,cb,_=corridor(h,climb,3,True)
# sea floor: painted turquoise = shallow
V=blur(m['V'],5); H=cv2.cvtColor(m['img'].astype(np.float32)/255,cv2.COLOR_RGB2HSV)[...,0]
teal=blur((H<196)&(land==0),6); 
dep=np.minimum(sea*(.55+.9*rock_far) if (rock_far:=blur(rock,8)).any() else sea,1e9)
deep=np.minimum(dep,3+30*(1-teal)+fbm(30)*1.5+sea*.05); deep=np.maximum(deep,np.minimum(sea*.35,2.2))
deep=blur(deep,1.5)
bed=np.where(land==0,-deep-.25,0)
hh=np.where((land>0),h,np.minimum(bed,np.where(wet>0,h,bed)*0+bed))
hh=np.where((land==0)|(sea>0),bed,hh)
# world edge falls away to the abyss
ed=np.minimum(np.minimum(xx,yy),np.minimum(N-1-xx,N-1-yy)); hh=np.where(land==0,hh-25*ss(40,0,ed),hh)
hh=np.where((land>0)&(ed<4),-5,hh)
gy,gx=np.gradient(hh/2); slope=np.hypot(gx,gy)
print('height',hh.max(),hh.min(),'slope p50/p90',np.percentile(slope[land>0],[50,75,90,97]))
snow=np.clip(ss(95,135,hh+fbm(16)*18)*ss(1.5,.8,slope)+m['snow']*.8*(hh>70),0,1)
trail=np.zeros((N,N),np.uint8)
paths=[[(492,742),(470,690),(430,650),(378,612),(350,560),(335,482),(345,410),(330,360),(322,320)],[(335,482),(250,470),(215,440)],[(378,612),(300,640),(262,650)],[(492,742),(560,700),(660,720)],[(335,482),(420,455),(530,490)]]
for p in paths: cv2.polylines(trail,[(cat([(a,b,0) for a,b in p])[:,:2]).astype(np.int32)],False,1,1)
trail=np.maximum(blur(trail,1.0)*1.8,1-ss(1,2.6,cb))
forest=ss(.2,.5,blur(m['forest'],3))*ss(.95,.6,slope)*(1-np.clip(ss(.2,.7,beach)*ss(7,4,hh),0,1))*(1-wet)*(hh>1.5)
for k,(x,y,lv) in info.items(): forest*=ss(.55,1,np.hypot(xx-x,yy-y)/(sites[k][2] if k in sites else 60))
labels=np.zeros((N,N)); 
rockc=np.clip(ss(.6,1.05,slope)+rock*.55*ss(.35,.7,slope)+qb*.8,0,1)
sandc=np.clip(ss(.2,.7,beach)*ss(4.6,2.2,hh+fbm(12)*1.6)+ss(1.3,.3,hh)*(1-rock*.7)*(hh>-50),0,1)
u8=lambda a:(np.clip(a,0,1)*255).astype(np.uint8)
t1=np.stack([u8(forest),u8(rockc),u8(sandc),u8(snow)],-1); t2=np.stack([u8(np.clip(blur(m['autumn'],5)*2.4,0,1)),u8(trail),u8(wet),u8(np.clip(m['grass']*1.2,0,1))],-1)
raw=(np.clip(hh*100,-32000,32000)).astype('<i2').tobytes()+t1.tobytes()+t2.tobytes()
open('public/data/world.dat','wb').write(gzip.compress(raw,9))
SY=1.4  # vertical scale applied with the 4 m pixel
w=lambda a:round(float(a)*4-2508,1)
json.dump({'n':N,'cell':4,'sy':SY,'sites':{k:[w(x),w(y),round(lv*SY,2)] for k,(x,y,lv) in info.items()},'lakes':[[w(x),w(y),rx*4,ry*4,round(lv*SY,2)] for x,y,rx,ry,lv in lakes],
 'rivers':[{'w':ww*4,'p':[[w(a),w(b),round(float(z)*SY,2)] for a,b,z in c]} for c,ww in RV]},open('src/world-data.json','w'))
np.save(T+'hh.npy',hh)
# preview: hillshade
from PIL import Image
nx,ny=-gx,-gy; L=np.clip((nx*-.6+ny*-.6+.6)/np.sqrt(nx*nx+ny*ny+1),0,1)
col=np.stack([90+60*0*hh,110+0*hh,60+0*hh],-1); 
def mix(c,a): 
    global col; col=col*(1-a[...,None])+np.array(c)*a[...,None]
mix((40,75,35),forest);mix((125,120,112),rockc);mix((225,205,150),sandc);mix((245,248,255),snow);mix((150,120,80),np.clip(trail,0,1))
col=col*(.35+L[...,None]*1.1); s=hh<0; dd=np.clip(-hh/22,0,1)[...,None]; col=np.where(s[...,None],np.array([60,175,175])*(1-dd)+np.array([12,45,80])*dd,col); mix((70,140,190),wet*(hh>0))
Image.fromarray(col.clip(0,255).astype(np.uint8)).save('docs/evidence/terrain-overhead.png')
print({k:v for k,v in info.items()})
