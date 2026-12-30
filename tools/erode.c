// Hydraulic droplet erosion. usage: erode in.f32 hard.f32 out.f32 N droplets
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
static float *h,*hd; static int N;
static unsigned long long s=88172645463325252ULL;
static float rnd(){s^=s<<13;s^=s>>7;s^=s<<17;return (s>>40)/16777216.f;}
int main(int c,char**v){N=atoi(v[4]);long D=atol(v[5]);size_t n=(size_t)N*N;h=malloc(n*4);hd=malloc(n*4);
FILE*f=fopen(v[1],"rb");if(fread(h,4,n,f)!=n)return 1;fclose(f);f=fopen(v[2],"rb");if(fread(hd,4,n,f)!=n)return 1;fclose(f);
for(long d=0;d<D;d++){float x=1+rnd()*(N-4),y=1+rnd()*(N-4),dx=0,dy=0,vel=1,w=1,sed=0;
 if(h[(int)y*N+(int)x]<1)continue;
 for(int i=0;i<64;i++){int ix=x,iy=y;float u=x-ix,t=y-iy;float*p=h+iy*N+ix;
  float a=p[0],b=p[1],e=p[N],g=p[N+1];float gx=(b-a)*(1-t)+(g-e)*t,gy=(e-a)*(1-u)+(g-b)*u;
  float H=a*(1-u)*(1-t)+b*u*(1-t)+e*(1-u)*t+g*u*t;if(H<.5)break;
  dx=dx*.08f-gx*.92f;dy=dy*.08f-gy*.92f;float L=sqrtf(dx*dx+dy*dy);if(L<1e-5)break;dx/=L;dy/=L;
  float nx=x+dx,ny=y+dy;if(nx<2||ny<2||nx>N-4||ny>N-4)break;int jx=nx,jy=ny;float uu=nx-jx,tt=ny-jy;float*q=h+jy*N+jx;
  float H2=q[0]*(1-uu)*(1-tt)+q[1]*uu*(1-tt)+q[N]*(1-uu)*tt+q[N+1]*uu*tt;float dh=H2-H;
  float cap=fmaxf(-dh,.02f)*vel*w*1.8f;
  if(sed>cap||dh>0){float dep=dh>0?fminf(dh,sed):(sed-cap)*.25f;sed-=dep;p[0]+=dep*(1-u)*(1-t);p[1]+=dep*u*(1-t);p[N]+=dep*(1-u)*t;p[N+1]+=dep*u*t;}
  else{float er=fminf((cap-sed)*.22f,-dh)*hd[iy*N+ix];sed+=er;
   for(int yy=-1;yy<=2;yy++)for(int xx=-1;xx<=2;xx++){static const float k[4]={.11f,.39f,.39f,.11f};int qx=ix+xx,qy=iy+yy;if(qx<0||qy<0||qx>=N||qy>=N)continue;h[qy*N+qx]-=er*k[xx+1]*k[yy+1];}}
  vel=sqrtf(fmaxf(0,vel*vel-dh*.6f));if(vel>6)vel=6;w*=.985f;x=nx;y=ny;}}
f=fopen(v[3],"wb");fwrite(h,4,n,f);return 0;}
