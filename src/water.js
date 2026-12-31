// The sea (one wave function on GPU and CPU, so ships ride what you see), lakes, rivers and waterfalls.
import * as THREE from 'three';
import { tex, height, level, groundGLSL, lakes, rivers, clamp, N, CELL, HALF } from './world.js';
import { skyGLSL } from './sky.js';
export const WAVES = [[.9, .44, 46, .42], [.62, .78, 31, .3], [1, -.1, 21, .2], [.2, 1, 13.5, .13], [.75, -.66, 8.6, .08], [-.3, .95, 5.7, .05]].map(([x, z, L, a]) => { const l = Math.hypot(x, z), k = 2 * Math.PI / L; return { x: x / l, z: z / l, k, w: Math.sqrt(9.81 * k), a }; });
export const sea = { level: 1 };
const amp = d => (.12 + .88 * clamp(d / 11)) * sea.level;
export function waveAt(x, z, t) { // surface height, corrected for the sideways drift of the crests
  const lv = level(x, z), d = lv - height(x, z), A = lv > .02 ? .06 : d <= 0 ? .1 * sea.level : amp(d); let px = x, pz = z, y = 0;
  for (let it = 0; it < 2; it++) { let ox = 0, oz = 0; y = 0; for (const w of WAVES) { const p = w.k * (w.x * px + w.z * pz) - w.w * t, c = Math.cos(p) * w.a * A * .8; ox += w.x * c; oz += w.z * c; y += Math.sin(p) * w.a * A; } px = x - ox; pz = z - oz; }
  return y + lv;
}
function noiseNormal() { // tileable ripple normals
  const n = 256, h = new Float32Array(n * n); let s = 5; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let k = 0; k < 90; k++) { const f = 2 + Math.floor(r() * r() * 22), g = Math.round((r() - .5) * 2 * f), p = r() * 6.28, a = 1 / (Math.hypot(f, g) + 1.5); const fx = r() < .5 ? f : g, fy = fx === f ? g : f; for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) h[y * n + x] += a * Math.sin((fx * x + fy * y) / n * 6.28318 + p); }
  const d = new Uint8Array(n * n * 4); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const i = y * n + x, dx = h[y * n + (x + 1) % n] - h[y * n + (x + n - 1) % n], dy = h[((y + 1) % n) * n + x] - h[((y + n - 1) % n) * n + x]; d[i * 4] = clamp(.5 + dx * .9) * 255; d[i * 4 + 1] = clamp(.5 + dy * .9) * 255; d[i * 4 + 2] = clamp(.5 + h[i] * .22) * 255; d[i * 4 + 3] = 255; }
  const t = new THREE.DataTexture(d, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t;
}
export function createWater(scene, shared, sky, low) {
  const nt = noiseNormal(), wakes = Array.from({ length: 24 }, () => new THREE.Vector4(0, 0, 0, 0));
  const uni = { ...sky.uni, uHeight: { value: tex.height }, uNorm: { value: tex.normal }, uRip: { value: nt }, uCov: { value: tex.cover2 }, uSea: shared.sea, uFogD: { value: 0 }, uSunI: { value: 1 }, uWake: { value: wakes }, uWind: shared.wind };
  const ring = [], idx = [], A = low ? 90 : 150, rad = [0]; for (let r = 1.2; r < 5200; r *= (low ? 1.075 : 1.05), r += .25) rad.push(r); rad.push(5200);
  for (const r of rad) for (let i = 0; i < A; i++) { const a = i / A * Math.PI * 2; ring.push(Math.cos(a) * r, 0, Math.sin(a) * r); }
  for (let j = 0; j < rad.length - 1; j++) for (let i = 0; i < A; i++) { const a = j * A + i, b = j * A + (i + 1) % A, c = a + A, d = b + A; idx.push(a, b, c, b, d, c); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(ring, 3)); g.setIndex(idx);
  const W = WAVES.map(w => `W(${w.x.toFixed(4)},${w.z.toFixed(4)},${w.k.toFixed(5)},${w.w.toFixed(5)},${w.a.toFixed(3)})`).join('\n');
  const mat = new THREE.ShaderMaterial({
    transparent: true, uniforms: uni,
    vertexShader: `${groundGLSL} uniform float uTime,uSea; varying vec3 vW; varying vec2 vF; varying vec3 vN; varying float vCrest;
void main(){ vec2 p=position.xz+vec2(cameraPosition.x,cameraPosition.z); float d=max(0.,-groundH(p)); float dist=length(position.xz); float A=(.12+.88*clamp(d/11.,0.,1.))*uSea*(1.-smoothstep(500.,1400.,dist)); if(d<=0.)A=.1*uSea;
 vec3 o=vec3(p.x,0.,p.y); vec3 n=vec3(0.,1.,0.); float cr=0.;
 #define W(X,Z,K,OM,AM) { float ph=K*(X*p.x+Z*p.y)-OM*uTime; float a=AM*A; float s=sin(ph),c=cos(ph); o+=vec3(X*c*a*.8,s*a,Z*c*a*.8); n.x-=X*K*a*c; n.z-=Z*K*a*c; cr+=s*AM; }
 ${W}
 vW=o; vN=normalize(n); vCrest=cr*A; gl_Position=projectionMatrix*viewMatrix*vec4(o,1.); }`,
    fragmentShader: `${skyGLSL} uniform sampler2D uNorm,uRip,uCov; uniform float uFogD,uSunI,uSea; uniform vec4 uWake[24]; uniform vec2 uWind; varying vec3 vW; varying vec3 vN; varying float vCrest;
float dep(vec2 w){ vec2 u=((w+${HALF}.)/${CELL}.+.5)/${N}.; if(u.x<0.||u.y<0.||u.x>1.||u.y>1.) return 25.; float q=texture2D(uNorm,u).b; return q*q*25.; }
void main(){ vec3 V=cameraPosition-vW; float dist=length(V); V/=dist; float d=dep(vW.xz)+vW.y; if(d<-.4||texture2D(uCov,(vW.xz+${HALF}.)/${HALF * 2}.).b>.5) discard; // where a river stands above the sea, its own water shows
 vec2 w=vW.xz; vec2 r1=texture2D(uRip,w*.035+vec2(uTime*.018,uTime*.011)).rg-.5, r2=texture2D(uRip,w.yx*.093-vec2(uTime*.03,uTime*.017)).rg-.5, r3=texture2D(uRip,w*.0065+uTime*.003).rg-.5;
 vec2 r4=(texture2D(uRip,w*.31+vec2(uTime*.05,-uTime*.04)).rg-.5)*(1.-smoothstep(15.,70.,dist)); r2+=r4*.9; float rs=mix(1.,.35,smoothstep(30.,700.,dist))*(.55+.45*uSea); vec3 N=normalize(vN+vec3((r1+r2*.8).x,0.,(r1+r2*.8).y)*.3*rs+vec3(r3.x,0.,r3.y)*.14);
 float foamN=texture2D(uRip,w*.11+r1*.12+uTime*.01).b, foamF=texture2D(uRip,w*.41-uTime*.02).b;
 float wake=0.; for(int i=0;i<24;i++){ vec4 k=uWake[i]; if(k.w<=0.) continue; float l=length(w-k.xy); float rr=k.z; wake=max(wake,k.w*(smoothstep(rr,rr*.72,l)*(.35+.65*smoothstep(rr*.3,rr*.85,l)))); }
 float F=.02+.98*pow(1.-max(dot(N,V),0.),5.); F=min(F,.85);
 vec3 R=reflect(-V,N); R.y=abs(R.y)+.02; R=normalize(R); vec3 refl=skyBase(R);
 float day=clamp(uSunI*.3,.08,1.); vec3 deepC=vec3(.006,.05,.085), shal=vec3(.03,.36,.36); float k=1.-exp(-d*.16); vec3 body=mix(shal,deepC,smoothstep(0.,1.,k))*(uHorizon*.55+uSunCol*.6*day)*1.25;
 body+=vec3(.03,.22,.18)*max(0.,vCrest)*.55*pow(max(dot(-V,uSunDir),0.),2.)*day;
 vec3 Hh=normalize(V+uSunDir); float sp=pow(max(dot(N,Hh),0.),mix(420.,120.,smoothstep(40.,900.,dist)))*uSunI*(1.-uCloud*.8);
 vec3 c=mix(body,refl,F)+uSunCol*sp*1.6;
 float lap=sin(uTime*.9+foamN*5.+w.x*.05+w.y*.04)*.35; float shore=smoothstep(1.5+lap,.1,d)*smoothstep(.32,.62,foamN+.25*smoothstep(.8,0.,d)+foamF*.12); float lace=smoothstep(.4,.62,foamF*.62+foamN*.45); shore=max(shore,smoothstep(.42,.08,d)*lace*.85); shore*=.35+.65*mix(lace,1.,smoothstep(.5,1.2,d));
 float caps=smoothstep(.62,1.15,vCrest*.75+(foamN-.5)*1.3)*smoothstep(.9,1.8,uSea)*.8;
 float foam=clamp(max(max(shore,caps),wake*smoothstep(.3,.6,foamN*.6+foamF*.5+wake*.2)),0.,1.); vec3 fc=(uHorizon*.55+uSunCol*.5*day+.05)*.95; c=mix(c,fc,foam);
 float al=max(1.-exp(-max(d,0.)*.42),F); al=mix(al,1.,foam*.92)*smoothstep(.0,.3,d+(foamF-.5)*.12); al=max(al,smoothstep(120.,600.,dist));
 float fg=1.-exp(-uFogD*uFogD*dist*dist); c=mix(c,uHorizon,fg);
 gl_FragColor=vec4(c,al); // where a river stands above the sea, the river's own water shows
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}` });
  const ocean = new THREE.Mesh(g, mat); ocean.frustumCulled = false; ocean.renderOrder = 2; scene.add(ocean);
  // fresh water: ribbons down each river, discs on each lake
  const P = [], U = [], S = [], I = [];
  for (const r of rivers) { let run = 0; const base0 = P.length / 3; r.p.forEach((p, i) => { const a = r.p[Math.max(0, i - 1)], b = r.p[Math.min(r.p.length - 1, i + 1)]; const dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1, steep = clamp((a[2] - b[2]) / l * .9 - .12); if (i) run += Math.hypot(p[0] - r.p[i - 1][0], p[2] - r.p[i - 1][2], p[1] - r.p[i - 1][1]); const hw = r.w * .5 + (steep > .3 ? .4 : r.w > 17 ? 5 : 1.9); for (let s = -2; s <= 2; s++) { P.push(p[0] - dz / l * hw * s / 2, p[2] - (steep < .3 ? 0 : -.25) - Math.abs(s) * steep * .1, p[1] + dx / l * hw * s / 2); U.push(s / 2, run); S.push(steep); } if (i) for (let s = 0; s < 4; s++) { const q = base0 + (i - 1) * 5 + s; I.push(q, q + 1, q + 5, q + 1, q + 6, q + 5); } }); }
  for (const [x, z, rx, rz, y] of lakes) { const b = P.length / 3; P.push(x, y, z); U.push(0, 0); S.push(-1); for (let i = 0; i <= 40; i++) { const a = i / 40 * 6.2832; P.push(x + Math.cos(a) * rx * 1.25, y, z + Math.sin(a) * rz * 1.3); U.push(0, 0); S.push(-1); if (i) I.push(b, b + i + 1, b + i); } }
  const fg = new THREE.BufferGeometry(); fg.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); fg.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); fg.setAttribute('aS', new THREE.Float32BufferAttribute(S, 1)); fg.setIndex(I);
  const fresh = new THREE.Mesh(fg, new THREE.ShaderMaterial({ transparent: true, side: THREE.DoubleSide, depthWrite: false, uniforms: uni, vertexShader: 'attribute float aS; varying vec3 vW; varying vec2 vU; varying float vS; void main(){ vW=position; vU=uv; vS=aS; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }',
    fragmentShader: `${skyGLSL} uniform sampler2D uRip; uniform vec4 uWake[24]; uniform float uFogD,uSunI; varying vec3 vW; varying vec2 vU; varying float vS;
void main(){ vec3 V=cameraPosition-vW; float dist=length(V); V/=dist; float st=max(vS,0.); vec2 a,b; if(vS<-.2){ a=vW.xz*.06+uTime*.008; b=vW.zx*.13-uTime*.011; } else { float sp=mix(.35,1.6,st); a=vec2(vU.x*.35,vU.y*.09-uTime*sp*.32); b=vec2(vU.x*.6+.4,vU.y*.17-uTime*sp*.5); }
 vec3 t1=texture2D(uRip,a).rgb,t2=texture2D(uRip,b).rgb; vec2 r=(t1.rg+t2.rg-1.); vec3 N=normalize(vec3(r.x*.4,1.,r.y*.4)); float F=.03+.8*pow(1.-max(dot(N,V),0.),5.); vec3 R=reflect(-V,N); R.y=abs(R.y); float day=clamp(uSunI*.3,.08,1.); vec3 L=uHorizon*.55+uSunCol*.6*day;
 vec3 c=mix(mix(vec3(.03,.27,.28),vec3(.03,.17,.19),smoothstep(.1,2.2,vW.y))*L,skyBase(R),F)+uSunCol*pow(max(dot(N,normalize(V+uSunDir)),0.),200.)*uSunI;
 float f=smoothstep(.5,.72,t1.b*.6+t2.b*.45+st*.55-.02)*smoothstep(.0,.25,st+.04*step(0.,vS)); f=max(f,st*.55); c=mix(c,L*1.05,clamp(f,0.,1.)); float wake=0.; if(dist<220.) for(int i=0;i<24;i++){ vec4 k=uWake[i]; if(k.w<=0.) continue; float l=length(vW.xz-k.xy); wake=max(wake,k.w*(smoothstep(k.z,k.z*.72,l)*(.35+.65*smoothstep(k.z*.3,k.z*.85,l)))); } c=mix(c,L*1.05,wake*smoothstep(.35,.6,t1.b*.6+t2.b*.4+wake*.15)); st=max(st,wake*.2);
 float al=mix(.72,.96,max(st,F)); if(st>.25){ float k=texture2D(uRip,vec2(vU.x*.9,vU.y*.012-uTime*.21)).b, k2=texture2D(uRip,vec2(vU.x*2.1+.3,vU.y*.02-uTime*.34)).b; c*=mix(1.,.6+.62*smoothstep(.3,.7,k*.6+k2*.4),st*.85); } if(vS>-.2) al*=smoothstep(1.,mix(.75,.5,st),abs(vU.x)+(t1.b-.5)*mix(.0,.34,st)); al*=smoothstep(0.,.055,vW.y); c=mix(c,uHorizon,1.-exp(-uFogD*uFogD*dist*dist)); gl_FragColor=vec4(c,al);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}` })); fresh.frustumCulled = false; fresh.renderOrder = 3; scene.add(fresh);
  // spray where the falls land
  const falls = []; for (const r of rivers) for (let i = 1; i < r.p.length; i++) { const a = r.p[i - 1], b = r.p[i]; if (a[2] - b[2] > 6) { const L = falls[falls.length - 1]; if (L && Math.hypot(L.x - b[0], L.z - b[1]) < 30) { L.x = b[0]; L.y = b[2]; L.z = b[1]; L.h += a[2] - b[2]; } else falls.push({ x: b[0], y: b[2], z: b[1], h: a[2] - b[2] }); } }
  const n = 90, mp = [], ms = []; for (const f of falls) for (let i = 0; i < n; i++) { mp.push(f.x, f.y, f.z); ms.push(Math.random(), Math.random(), Math.random(), Math.min(f.h, 45)); }
  const mg = new THREE.BufferGeometry(); mg.setAttribute('position', new THREE.Float32BufferAttribute(mp, 3)); mg.setAttribute('aR', new THREE.Float32BufferAttribute(ms, 4));
  const mist = new THREE.Points(mg, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: uni, vertexShader: 'attribute vec4 aR; uniform float uTime; varying float vA; void main(){ float t=fract(uTime*.16+aR.x); float an=aR.y*6.28; vec3 p=position+vec3(cos(an),0.,sin(an))*(1.5+t*11.*aR.z)+vec3(0.,t*aR.w*.32*(.4+aR.z),0.); vA=(1.-t)*smoothstep(0.,.12,t); vec4 m=viewMatrix*vec4(p,1.); gl_Position=projectionMatrix*m; gl_PointSize=min(220.,(1400.+t*2600.)/-m.z); }', fragmentShader: 'uniform vec3 uHorizon; varying float vA; void main(){ float d=length(gl_PointCoord-.5); gl_FragColor=vec4(uHorizon*1.05,smoothstep(.5,.05,d)*vA*.2);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' })); mist.frustumCulled = false; mist.renderOrder = 5; scene.add(mist);
  let wi = 0;
  return { ocean, falls, uni, wake(x, z, r, s) { wakes[wi].set(x, z, r, s); wi = (wi + 1) % wakes.length; }, update(dt, cam) { ocean.position.set(0, 0, 0); uni.uFogD.value = scene.fog.density; uni.uSunI.value = sky.sun.intensity; for (const w of wakes) if (w.w > 0) { w.z += dt * 1.1; w.w = Math.max(0, w.w - dt * .16); } } };
}
