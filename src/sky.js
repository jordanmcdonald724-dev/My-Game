// Sun, moon, sky dome, clouds, stars, northern lights, fog and weather.
import * as THREE from 'three';
import { clamp, lerp, smooth, damp } from './world.js';
export const skyGLSL = /* glsl */`
uniform vec3 uZenith,uHorizon,uSunCol,uSunDir; uniform float uNight,uCloud,uTime;
vec3 skyBase(vec3 d){ float h=max(d.y,0.); vec3 c=mix(uHorizon,uZenith,1.-exp(-h*3.4)); float s=max(dot(d,uSunDir),0.); c+=uSunCol*(pow(s,8.)*.16+pow(s,90.)*.35)*(1.-uCloud*.75); return c; }`;
const C = (h) => new THREE.Color(h);
const K = [ // sun elevation, zenith, horizon, sun light, sun strength, ambient
  [-.3, C(0x070d1e), C(0x16233a), C(0x8fb0e8), .55, .55], [-.06, C(0x18264a), C(0x55506a), C(0xa08cb0), .4, .75], [.04, C(0x2f5188), C(0xe8976a), C(0xff9a55), 1.5, 1.0], [.2, C(0x3a74b8), C(0xd9cdb8), C(0xffd2a0), 2.9, 1.35], [.55, C(0x2f6fbe), C(0xb4cfe2), C(0xfff0dc), 3.7, 1.6], [1, C(0x2a68ba), C(0xaccbe2), C(0xfff5e8), 3.9, 1.65]];
export function createSky(scene, shared, low) {
  const u = Object.assign(shared, { roof: { value: 0 }, zenith: { value: new THREE.Color() }, horizon: { value: new THREE.Color() }, sunCol: { value: new THREE.Color() }, night: { value: 0 }, cloud: { value: .3 } });
  const uni = { uZenith: u.zenith, uHorizon: u.horizon, uSunCol: u.sunCol, uSunDir: u.sunDir, uNight: u.night, uCloud: u.cloud, uTime: u.time };
  const dome = new THREE.Mesh(new THREE.SphereGeometry(5500, 40, 24), new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, uniforms: uni, vertexShader: 'varying vec3 vD; void main(){ vD=position; vec4 p=projectionMatrix*modelViewMatrix*vec4(position,1.); gl_Position=p.xyww; }',
    fragmentShader: `varying vec3 vD; ${skyGLSL}
float h21(vec2 p){p=fract(p*vec2(123.34,345.45));p+=dot(p,p+34.345);return fract(p.x*p.y);}
float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*ns(p);p=p*2.03+17.1;a*=.5;}return s;}
void main(){ vec3 d=normalize(vD); vec3 c=skyBase(d);
 float s=dot(d,uSunDir); if(uNight<.6) c+=uSunCol*smoothstep(.9994,.9997,s)*6.*(1.-uCloud*.7);
 if(uNight>.02&&d.y>0.){ vec2 q=d.xz/(d.y+.35)*70.; vec2 id=floor(q); float r=h21(id); vec2 f=fract(q)-.5; c+=vec3(.8,.9,1.)*smoothstep(.985,1.,r)*smoothstep(.22,.0,length(f))*(.6+.4*sin(uTime*2.+r*90.))*uNight*(1.-uCloud);
  c+=vec3(.75,.82,1.)*smoothstep(.9988,.9992,s)*1.4*uNight;
  vec2 a=d.xz/(d.y+.25); float band=fb(vec2(a.x*1.3+uTime*.012,a.y*.35+uTime*.006)); float cur=pow(max(0.,1.-abs(band-.5)*7.),2.)*smoothstep(.04,.3,d.y)*smoothstep(.95,.35,d.y)*smoothstep(.3,-.5,d.z);
  float ray=.6+.4*ns(vec2(a.x*22.+band*9.,uTime*.4)); c+=mix(vec3(.05,.9,.45),vec3(.45,.2,.85),smoothstep(.15,.6,d.y))*cur*ray*.55*uNight*(1.-uCloud); }
 if(d.y>.01){ vec2 p=d.xz/(d.y+.12)*1.15+uTime*.0045; float n=fb(p+fb(p*1.7)*.35), cov=mix(.62,.3,uCloud); float a=smoothstep(cov,cov+.27,n)*smoothstep(.01,.16,d.y);
  float l=fb(p+uSunDir.xz*.18); vec3 lit=mix(uHorizon*1.15+uSunCol*.28,uHorizon*.55,clamp((n-l)*-2.5+.45+uCloud*.35,0.,1.)); c=mix(c,lit,a*(.88-.3*uNight)); }
 gl_FragColor=vec4(c,1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}` }));
  dome.frustumCulled = false; dome.renderOrder = 9; /* behind everything, so last of what is solid: only where nothing else is */ scene.add(dome);
  const sun = new THREE.DirectionalLight(0xffffff, 3); sun.castShadow = true; const S = low ? 1024 : 2048; sun.shadow.mapSize.set(S, S); const R = low ? 45 : 62; Object.assign(sun.shadow.camera, { left: -R, right: R, top: R, bottom: -R, near: 1, far: 420 }); sun.shadow.bias = -.0004; sun.shadow.normalBias = .12; scene.add(sun, sun.target);
  const hemi = new THREE.HemisphereLight(0xffffff, 0x554433, 1.5); scene.add(hemi);
  scene.fog = new THREE.FogExp2(0xaaccee, .0005);
  // rain / snow streaks round the camera
  const RN = 1600, rp = new Float32Array(RN * 6); for (let i = 0; i < RN; i++) { const x = Math.random() * 40 - 20, y = Math.random() * 24, z = Math.random() * 40 - 20; rp.set([x, y, z, x, y + .5, z], i * 6); }
  const rg = new THREE.BufferGeometry(); rg.setAttribute('position', new THREE.BufferAttribute(rp, 3)); rg.setAttribute('aEnd', new THREE.BufferAttribute(new Float32Array(RN * 2).map((_, i) => i % 2), 1));
  const rainU = { uTime: u.time, uAmt: { value: 0 }, uCam: { value: new THREE.Vector3() }, uCol: { value: new THREE.Color(0xbfd0e0) }, uSnow: { value: 0 }, uWind: u.wind, uRoof: u.roof };
  const rain = new THREE.LineSegments(rg, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: rainU, vertexShader: `attribute float aEnd; uniform float uTime,uSnow,uRoof; uniform vec3 uCam; uniform vec2 uWind; varying float vA; void main(){ vec3 p=position; float sp=mix(19.,2.6,uSnow); float len=mix(1.,.09,uSnow); p.y-=aEnd*.5*(1.-len); vec2 w=uWind*mix(.35,.8,uSnow); p.y-=uTime*sp; p.xz+=w*uTime; p.xz+=vec2(sin(uTime+position.x*3.),cos(uTime*.8+position.z*3.))*.4*uSnow; vec3 b=vec3(40.,24.,40.); vec3 base=position; base.y-=aEnd*.5; vec3 rel=vec3(p.x,p.y-aEnd*.5*len,p.z)-uCam; vec3 m=mod(rel+b*.5,b)-b*.5; p=uCam+m; p.y+=aEnd*.5*len; p.xz-=w/sp*aEnd*.5*len; vA=1.-length(m)/22.; vA*=mix(1.,smoothstep(3.6,4.6,length(m.xz)),uRoof); gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`, fragmentShader: 'uniform vec3 uCol; uniform float uAmt; varying float vA; void main(){ gl_FragColor=vec4(uCol,clamp(vA,0.,1.)*uAmt); }' })); rain.frustumCulled = false; rain.visible = false; rain.renderOrder = 6; scene.add(rain);
  const st = { time: 8.2, day: 1, storm: 0, stormT: 0, fogT: 0, fog: 0, next: 140, windA: .7, windT: .7, windS: 7, windST: 7, rain: 0, snow: 0 }, tmp = new THREE.Vector3(), a = C(0), grey = C(0);
  function update(dt, focus, cam, alt) {
    st.time += dt / (st.time > 5.5 && st.time < 19.5 ? 34 * 60 / 14 : 14 * 60 / 10); if (st.time >= 24) { st.time -= 24; st.day++; } // 34 minutes of light, 14 of dark
    st.next -= dt; if (st.next < 0) { const r = Math.random(); st.stormT = r < .12 ? .6 + Math.random() * .2 : r < .4 ? .2 + Math.random() * .2 : 0; st.fogT = r > .92 ? .7 : 0; st.next = 110 + Math.random() * 170; st.windT = st.windT + (Math.random() - .5) * 2.4; st.windST = 5 + Math.random() * 5 + st.stormT * 8; }
    st.storm = damp(st.storm, st.stormT, .06, dt); st.fog = damp(st.fog, st.fogT, .05, dt); st.windA = damp(st.windA, st.windT, .05, dt); st.windS = damp(st.windS, st.windST, .05, dt);
    u.wind.value.set(Math.sin(st.windA) * st.windS, Math.cos(st.windA) * st.windS);
    const ang = (st.time - 6) / 24 * Math.PI * 2, el = Math.sin(ang); // sun climbs from the east, low in the south
    tmp.set(Math.cos(ang), el * .8 + .02, .62).normalize(); const nightness = smooth(.05, -.16, tmp.y);
    let i = 0; while (i < K.length - 2 && tmp.y > K[i + 1][0]) i++; const A = K[i], B = K[i + 1], k = clamp((tmp.y - A[0]) / (B[0] - A[0]));
    const st2 = st.storm;
    u.zenith.value.lerpColors(A[1], B[1], k); u.horizon.value.lerpColors(A[2], B[2], k); u.sunCol.value.lerpColors(A[3], B[3], k);
    const lum = u.horizon.value.r * .3 + u.horizon.value.g * .5 + u.horizon.value.b * .2; grey.setRGB(lum * .62, lum * .68, lum * .74);
    u.zenith.value.lerp(a.copy(grey).multiplyScalar(.72), st2 * .85); u.horizon.value.lerp(grey, Math.max(st2 * .8, st.fog * .4));
    u.night.value = nightness; u.cloud.value = clamp(.25 + st2 * .8);
    if (nightness > .5) tmp.set(-tmp.x, Math.max(.25, -tmp.y), .5).normalize(); // moonlight
    u.sunDir.value.copy(tmp);
    sun.color.copy(u.sunCol.value); sun.intensity = lerp(A[4], B[4], k) * (1 - st2 * .7) * (Math.abs(nightness - .5) < .5 ? Math.abs(nightness - .5) * 2 : 1);
    hemi.color.copy(u.zenith.value).lerp(u.horizon.value, .55).lerp(a.set(0xffffff), .25); hemi.groundColor.set(0x5a5040).multiplyScalar(.6 + .4 * (1 - nightness)); hemi.intensity = 1.35 * lerp(A[5], B[5], k) * (1 - st2 * .2);
    scene.fog.color.copy(u.horizon.value); scene.fog.density = .00026 + st2 * .0006 + st.fog * .004 + nightness * .0001;
    const g = R * 2 / S; sun.target.position.set(Math.round(focus.x / g) * g, focus.y, Math.round(focus.z / g) * g); sun.position.copy(sun.target.position).addScaledVector(tmp, 200);
    dome.position.copy(cam.position);
    st.rain = clamp((st2 - .45) * 2.4); st.snow = smooth(110, 150, alt); u.wet.value = damp(u.wet.value, st.rain, .15, dt); rain.visible = st.rain > .02 && !(u.inside > .05); rainU.uAmt.value = st.rain * .45; rainU.uSnow.value = st.snow; rainU.uCam.value.copy(cam.position);
  }
  return { st, sun, hemi, uni, update, isNight: () => u.night.value > .5 };
}
