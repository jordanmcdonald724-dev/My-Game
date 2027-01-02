// The land: a quadtree of instanced patches displaced from the height texture.
import * as THREE from 'three';
import { tex, groundGLSL, H, N, CELL, HALF } from './world.js';
export const LAYERS = ['grass', 'forest', 'rock', 'sand', 'snow', 'pebble'];
async function arrayTex(kind, size, srgb) {
  const cv = document.createElement('canvas'); cv.width = cv.height = size; const g = cv.getContext('2d', { willReadFrequently: true });
  const out = new Uint8Array(size * size * 4 * LAYERS.length);
  const imgs = await Promise.all(LAYERS.map(l => new THREE.ImageLoader().loadAsync(`./tex/${l}_${kind}.jpg`)));
  imgs.forEach((im, i) => { g.drawImage(im, 0, 0, size, size); out.set(g.getImageData(0, 0, size, size).data, i * size * size * 4); });
  const t = new THREE.DataArrayTexture(out, size, size, LAYERS.length); t.format = THREE.RGBAFormat; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = size < 1000 ? 2 : 4; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t;
}
export async function createTerrain(scene, shared, low) {
  const [alb, nrm] = await Promise.all([arrayTex('c', low ? 512 : 1024, true), arrayTex('n', low ? 256 : 1024, false)]);
  const Q = 32, pos = [], idx = [];
  for (let j = 0; j <= Q; j++) for (let i = 0; i <= Q; i++) pos.push(i / Q, 0, j / Q);
  for (let j = 0; j < Q; j++) for (let i = 0; i < Q; i++) { const a = j * (Q + 1) + i, b = a + 1, c = a + Q + 1, d = c + 1; idx.push(a, c, b, b, c, d); }
  const skirt = (list) => { const base = pos.length / 3; list.forEach(k => pos.push(pos[k * 3], 1, pos[k * 3 + 2])); for (let i = 0; i < list.length - 1; i++) { const a = list[i], b = list[i + 1], c = base + i, d = c + 1; idx.push(a, c, b, b, c, d, a, b, c, b, d, c); } };
  const r = [...Array(Q + 1).keys()]; skirt(r); skirt(r.map(i => Q * (Q + 1) + i)); skirt(r.map(i => i * (Q + 1))); skirt(r.map(i => i * (Q + 1) + Q));
  const geo = new THREE.InstancedBufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('normal', new THREE.Float32BufferAttribute(pos.map((_, i) => i % 3 === 1 ? 1 : 0), 3)); geo.setIndex(idx);
  const MAX = 1400, inst = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 3), 3); inst.setUsage(THREE.DynamicDrawUsage); geo.setAttribute('aPatch', inst);
  const none = new THREE.DataTexture(new Uint8Array([0]), 1, 1, THREE.RedFormat); none.needsUpdate = true;
  const dice = (() => { const d = new Uint8Array(65536); const F = Math.fround; for (let y = 0; y < 256; y++) for (let x = 0; x < 256; x++) { const a = (x + 128) % 256 - 128, b = (y + 128) % 256 - 128, v = F(F(Math.sin(F(F(a * F(127.1)) + F(b * F(311.7))))) * F(43758.5453)); d[y * 256 + x] = Math.round((v - Math.floor(v)) * 255); } const t = new THREE.DataTexture(d, 256, 256, THREE.RedFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t; })();
  const ground = lid => { const mat = new THREE.MeshStandardMaterial({ roughness: 1, metalness: 0, side: lid ? THREE.DoubleSide : THREE.FrontSide }); if (low) mat.defines = { ...mat.defines, LOWQ: 1 }; if (lid) mat.customProgramCacheKey = () => 'lid'; mat.onBeforeCompile = s => {
    Object.assign(s.uniforms, { uDice: { value: dice }, uHeight: { value: tex.height }, uNorm: { value: tex.normal }, uC1: { value: tex.cover1 }, uC2: { value: tex.cover2 }, uPath: { value: lid ? none : tex.path }, uAlb: { value: alb }, uNrm: { value: nrm }, uTime: shared.time, uSunDir: shared.sunDir, uWetness: shared.wet, uHor: shared.horizon });
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nattribute vec3 aPatch; varying vec3 vW;${groundGLSL}`)
      .replace('#include <begin_vertex>', `vec2 wp=aPatch.xy+position.xz*aPatch.z; vec3 transformed=vec3(wp.x, groundH(wp)-position.y*aPatch.z*.07, wp.y); vW=transformed;`); if (lid) s.vertexShader = s.vertexShader.replace('attribute vec3 aPatch;', '').replace(/vec2 wp=aPatch[^;]*; vec3 transformed=[^;]*;/, 'vec3 transformed=position;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
precision highp sampler2DArray;
varying vec3 vW; uniform sampler2D uNorm,uC1,uC2,uPath; uniform sampler2DArray uAlb,uNrm; uniform float uTime,uWetness; uniform vec3 uSunDir,uHor;
vec3 gN; float gRough; vec3 gDetail;
uniform sampler2D uDice; // random numbers on a grid, thrown once: the card blends four of them in one look
float vnoise(vec2 p){vec2 i=floor(p),f=p-i;return textureLod(uDice,(i+f*f*(3.-2.*f)+.5)/256.,0.).r;}
vec2 gUV(vec2 w){return ((w+${HALF}.)/${CELL}.+.5)/${N}.;}
float caustic(vec2 p,float t){vec2 q=p;float c=0.;for(int i=0;i<3;i++){q+=vec2(cos(t+q.y*1.3),sin(t*.9+q.x*1.5))*.45;c+=abs(sin(q.x+q.y+t*.4));}return pow(1.-c/3.,3.)*3.;}`)
      .replace('#include <map_fragment>', `
vec2 uvw=gUV(vW.xz); vec4 nd=texture2D(uNorm,uvw), c1=texture2D(uC1,uvw), c2=texture2D(uC2,uvw);
vec3 n; n.xz=nd.xy*2.-1.; n.y=sqrt(max(.02,1.-dot(n.xz,n.xz))); n=normalize(n);
float mac=vnoise(vW.xz*.021)*.6+vnoise(vW.xz*.083)*.4, mic=vnoise(vW.xz*.9);
float dist=length(vW-cameraPosition);
float slope=1.-n.y;
float wR=smoothstep(.3,.62,c1.g*.75+max(0.,slope-.1)*1.3*(.62+.62*vnoise(vW.xz*.021)+.3*vnoise(vW.xz*.09))+(mic-.5)*.22), wN=smoothstep(.35,.65,c1.a+(mic-.5)*.3)*(1.-smoothstep(.34,.5,slope));
float wS=smoothstep(.35,.7,c1.b+(mac-.5)*.3), under=smoothstep(.3,-1.2,vW.y); wS=max(wS,under*(1.-wR*.8));
float sn1=vnoise(vW.xz*.07)*.45+vnoise(vW.xz*.23)*.35+vnoise(vW.xz*.71)*.2; float bare=smoothstep(.45,.5,sn1*.8+vnoise(vW.xz*2.9)*.07+mic*.09+c1.a*.05-slope*.3); wR=max(wR,smoothstep(.3,.7,c1.a)*.85); wN*=bare; // snow lies in patches, with stone between
float wP=smoothstep(.4,.5,vnoise(vW.xz*.045+7.)*.62+vnoise(vW.xz*.17)*.26+mic*.12+smoothstep(1.7,.5,vW.y)*.07)*smoothstep(3.2,1.5,vW.y)*smoothstep(-2.2,-.2,vW.y)*max(wS,.0)*(1.-wR); wP=max(wP,smoothstep(.12,.4,c2.b)*smoothstep(.3,.55,mic*.5+mac*.5)*.85*(1.-wR));
float wF=smoothstep(.25,.7,c1.r+(mac-.5)*.35), trail=smoothstep(.3,.75,c2.g+(mic-.5)*.4);
float worn=smoothstep(.2,.62,texture2D(uPath,(vW.xz+${HALF}.)/${(HALF * 2).toFixed(1)}).r+(mic-.5)*.45+(vnoise(vW.xz*3.1)-.5)*.2)*smoothstep(.55,.2,slope); wF=max(wF,trail); wF=max(wF,worn); wR*=1.-worn*.8; wS*=1.-worn*.55; wN*=1.-worn*.5; wF=max(wF,c2.b*.7);
float L[6]; L[2]=wR*(1.-wN*.9); float rest=1.-L[2]; L[4]=wN*rest; rest-=L[4]; L[5]=wP*rest; rest-=L[5]; L[3]=wS*rest; rest-=L[3]; L[1]=wF*rest; L[0]=rest-L[1];
vec3 col=vec3(0.); vec3 dn=vec3(0.);
vec2 p1=vW.xz/5.5, dx=dFdx(p1), dy=dFdy(p1); float far=smoothstep(25.,140.,dist); float even=max(length(dx),length(dy))*.7; // the wide blend is only colour: it is read once, not sharpened along the view
for(int i=0;i<6;i++){ if(L[i]<.03) continue; float fi=float(i);
  if(i==2){ vec3 an=pow(abs(n),vec3(4.)); an/=an.x+an.y+an.z; vec2 a=vW.zy/9., b=vW.xy/9., c=vW.xz/9.; vec2 f=vec2(1./9.);
    vec3 r=textureGrad(uAlb,vec3(a,2.),dx*.6,dy*.6).rgb*an.x+textureGrad(uAlb,vec3(b,2.),dx*.6,dy*.6).rgb*an.z+textureGrad(uAlb,vec3(c,2.),dx*.6,dy*.6).rgb*an.y;
    vec3 r2=textureGrad(uAlb,vec3((an.x>an.z?a:b)*.17,2.),vec2(even*.1,0.),vec2(0.,even*.1)).rgb; r=mix(r,r2,.35+.4*far); r=mix(vec3(dot(r,vec3(.34,.4,.26)))*vec3(.98,1.02,1.04),r,.22)*1.06*mix(vec3(.82,.84,.88),vec3(1.12,1.06,.96),mac);
    float moss=smoothstep(.62,.9,n.y)*smoothstep(.45,.7,mac+mic*.2)*(1.-c1.a)*(1.-smoothstep(.45,.8,c1.g)); r=mix(r,vec3(.17,.2,.07),moss*.75*(1.-under)); col+=r*L[i];
    #ifndef LOWQ
    vec3 m1=textureGrad(uNrm,vec3(an.x>an.z?a:b,2.),dx*.6,dy*.6).xyz*2.-1.; dn+=vec3(m1.x,m1.y,0.)*L[i]*1.3;
    #endif
  } else { float s=i==5?2.2:i==3?1.4:1.; vec3 t=textureGrad(uAlb,vec3(p1*s,fi),dx*s,dy*s).rgb, u=textureGrad(uAlb,vec3(p1.yx*.137*s+.3,fi),vec2(even*.137*s,0.),vec2(0.,even*.137*s)).rgb; t=mix(t,u,.35+.35*far);
    if(i==0) t*=mix(vec3(.5,.84,.36),vec3(.84,1.06,.5),mac*.8+c2.a*.2); else if(i==1) t*=mix(vec3(.72,.74,.5),mix(vec3(.95,.9,.66),vec3(1.08,.98,.64),c2.r),mac); else if(i==3) t*=mix(vec3(.8,.86,.93),vec3(1.02,1.03,1.),mac); else if(i==5) t*=vec3(1.5,1.5,1.46)*mix(.8,1.1,mac); else t=mix(t,vec3(.86,.9,.97),.55);
    if(i==1) t*=mix(vec3(1.),vec3(1.25,1.08,.88),trail); if(i==1) t=mix(t,vec3(dot(t,vec3(.33)))*mix(vec3(1.5,1.2,.92),vec3(2.1,1.8,1.45),vnoise(vW.xz*1.7)),worn*.85);
    col+=t*L[i];
    #ifndef LOWQ
    if(dist<90.){ vec3 m1=textureGrad(uNrm,vec3(p1*s,fi),dx*s,dy*s).xyz*2.-1.; dn+=vec3(m1.x,0.,-m1.y)*L[i]*.9*(1.-smoothstep(50.,90.,dist)); }
    #endif
  } }
{ float tl=vW.y-.78-(mac-.5)*.5-(mic-.5)*.22; float wr=smoothstep(.13,.02,abs(tl))*smoothstep(.42,.6,vnoise(vW.xz*2.3)*.6+vnoise(vW.xz*7.)*.4)*(L[3]+L[5]); col=mix(col,vec3(.055,.045,.022),wr*.7); }
float ao=mix(.55,1.08,nd.a); ao*=1.-.16*c1.r*(1.-L[2]);
col*=ao; float flat1=1.-smoothstep(.01,.07,slope), pud=uWetness*flat1*smoothstep(.52,.66,vnoise(vW.xz*.33)*.65+vnoise(vW.xz*1.1)*.35)*(.45+.55*max(L[1],max(L[3],L[5])))*(1.-L[4])*(1.-under); float wetS=max(smoothstep(mix(1.1,2.,L[2]),.15,vW.y)*(1.-under),uWetness*.95*(1.-L[4])); col*=1.-.42*wetS; { vec3 vd=normalize(cameraPosition-vW); float fr=.05+.75*pow(1.-max(vd.y,0.),4.); col=mix(col,uHor*.5,pud*fr); col*=1.-pud*.3*(1.-fr); }
if(vW.y<.2){ float k=exp(vW.y*.16); col*=mix(vec3(.16,.5,.52),vec3(1.),k); float ca=caustic(vW.xz*.55,uTime*1.1)*exp(vW.y*.22)*smoothstep(.1,-.8,vW.y); col*=1.+ca*.55*clamp(uSunDir.y*2.,0.,1.); }
diffuseColor.rgb=col; gN=normalize(n+dn*.55); gRough=mix(.96,.45,wetS*.7); if(L[4]>.4) gRough=.8;`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=gRough;')
      .replace('#include <normal_fragment_maps>', 'normal=normalize((viewMatrix*vec4(gN,0.)).xyz);');
  }; return mat; }, mat = ground(0);
  const mesh = new THREE.Mesh(geo, mat); mesh.frustumCulled = false; mesh.receiveShadow = true; mesh.renderOrder = 4; /* the dearest pixels of all: after everything that may stand in front of them */ scene.add(mesh);
  // max height per 64 m leaf for culling
  const LV = 80, maxH = new Float32Array(LV * LV).fill(-70), S0 = -2560;
  for (let j = 0; j < N; j += 2) for (let i = 0; i < N; i += 2) { const a = ((i * CELL - HALF - S0) / 64) | 0, b = ((j * CELL - HALF - S0) / 64) | 0, k = b * LV + a; if (H[j * N + i] > maxH[k]) maxH[k] = H[j * N + i]; }
  const top = (x, z, s) => { let m = -70; const a = ((x - S0) / 64) | 0, b = ((z - S0) / 64) | 0, n = s / 64; for (let j = b; j < b + n; j++) for (let i = a; i < a + n; i++) m = Math.max(m, maxH[j * LV + i]); return m; };
  const nodes = new Map(); for (let s = 64; s <= 512; s *= 2) for (let z = S0; z < 2560; z += s) for (let x = S0; x < 2560; x += s) nodes.set(x + ',' + z + ',' + s, top(x, z, s));
  const fr = new THREE.Frustum(), pm = new THREE.Matrix4(), box = new THREE.Box3(); let detail = low ? 1.15 : 1.7;
  let count = 0;
  const visit = (x, z, s, c) => {
    const t = nodes.get(x + ',' + z + ',' + s); box.min.set(x, -75, z); box.max.set(x + s, t + 2, z + s); if (!fr.intersectsBox(box)) return;
    const dx = Math.max(x - c.x, 0, c.x - x - s), dz = Math.max(z - c.z, 0, c.z - z - s), d = Math.hypot(dx, dz, Math.max(0, c.y - t)); if (t < -20 && Math.hypot(dx, dz) > 1100) return; /* the deep bed shows through clear water, seen along it from a beach, a good way out */
    if (s > 64 && d < s * detail) { const h = s / 2; visit(x, z, h, c); visit(x + h, z, h, c); visit(x, z + h, h, c); visit(x + h, z + h, h, c); }
    else if (count < MAX) { inst.array[count * 3] = x; inst.array[count * 3 + 1] = z; inst.array[count * 3 + 2] = s; count++; }
  };
  return { mesh, ground, setDetail: v => detail = v, update(cam) { count = 0; fr.setFromProjectionMatrix(pm.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); for (let z = S0; z < 2560; z += 512) for (let x = S0; x < 2560; x += 512) visit(x, z, 512, cam.position); geo.instanceCount = count; inst.needsUpdate = true; } };
}
