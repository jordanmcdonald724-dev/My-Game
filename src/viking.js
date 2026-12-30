// The Viking: a still model given a skeleton here, posed by code. Also used for villagers, crew and draugr.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { damp, clamp } from './world.js';
const J = { // joint: parent, position in the still model (1 unit tall)
  hips: [null, .077, .58, -.05], spine: ['hips', .077, .66, -.05], chest: ['spine', .077, .75, -.05], neck: ['chest', .077, .845, -.04], head: ['neck', .077, .885, -.03],
  armR: ['chest', -.045, .815, -.045], foreR: ['armR', -.104, .636, -.045], handR: ['foreR', -.131, .47, .0], armL: ['chest', .2, .815, -.045], foreL: ['armL', .248, .628, -.03], handL: ['foreL', .261, .476, .005],
  legR: ['hips', .015, .53, -.05], shinR: ['legR', -.04, .27, -.05], footR: ['shinR', -.067, .06, -.07], legL: ['hips', .14, .53, -.05], shinL: ['legL', .192, .27, -.05], footL: ['shinL', .216, .06, -.07] };
const names = Object.keys(J), P = n => new THREE.Vector3(J[n][1], J[n][2], J[n][3]);
const seg = [['hips', P('hips'), P('spine'), .1], ['spine', P('spine'), P('chest'), .1], ['chest', P('chest'), P('neck'), .11], ['head', P('head'), new THREE.Vector3(.077, .96, -.03), .06],
  ['armR', P('armR'), P('foreR'), .045], ['foreR', P('foreR'), P('handR'), .04], ['handR', P('handR'), new THREE.Vector3(-.138, .44, .012), .03], ['armL', P('armL'), P('foreL'), .045], ['foreL', P('foreL'), P('handL'), .04], ['handL', P('handL'), new THREE.Vector3(.262, .44, .012), .03],
  ['legR', P('legR'), P('shinR'), .06], ['shinR', P('shinR'), P('footR'), .05], ['footR', P('footR'), new THREE.Vector3(-.075, .02, .03), .035], ['legL', P('legL'), P('shinL'), .06], ['shinL', P('shinL'), P('footL'), .05], ['footL', P('footL'), new THREE.Vector3(.23, .02, .03), .035]];
const arm = new Set(['armR', 'foreR', 'handR', 'armL', 'foreL', 'handL']);
const S = 1.86;
export const V = {};
export async function loadViking() {
  const g = (await new GLTFLoader().loadAsync('./models/viking.glb')).scene; g.updateMatrixWorld(true); let m; g.traverse(o => { if (o.isMesh) m = o; });
  const geo = m.geometry.clone().applyMatrix4(m.matrixWorld), pos = geo.attributes.position, n = pos.count, si = new Uint16Array(n * 4), sw = new Float32Array(n * 4), p = new THREE.Vector3(), l = new THREE.Line3(), c = new THREE.Vector3(), ham = new Uint8Array(n);
  const ha = new THREE.Vector3(-.135, .455, .005), hb = new THREE.Vector3(-.205, .12, .11);
  for (let i = 0; i < n; i++) {
    p.fromBufferAttribute(pos, i); l.set(ha, hb); l.closestPointToPoint(p, true, c); const hd = c.distanceTo(p);
    if ((p.y < .22 && p.x < -.122) || (p.y < .43 && hd < .03)) { ham[i] = 1; }
    const w = seg.map(([b, a, e, r]) => { l.set(a, e); l.closestPointToPoint(p, true, c); let d = Math.max(0, c.distanceTo(p) - r * .5) / r; if (arm.has(b)) { const right = b.endsWith('R'); if (right ? p.x > -.03 : p.x < .19) d += 1.2; if (p.z < -.13) d += 1.6; if (p.y > .84) d += 1; } else if (p.x < -.088 && p.y > .4 || p.x > .245 && p.y > .4 && p.z > -.12) d += 1.5; if ((b === 'legR' || b === 'legL') && p.y > .5) d += (p.y - .5) * 12; if (b === 'hips' && p.y < .5) d += (.5 - p.y) * 3; if (b.endsWith('R') && !arm.has(b) && p.x > .077 || b.endsWith('L') && !arm.has(b) && p.x < .077) d += Math.abs(p.x - .077) * 16; if (b === 'head' && p.y < .82) d += 1; if (b !== 'head' && p.y > .88 && p.z > -.09) d += 3; return [b, 1 / (d ** 3 + .0025)]; }).sort((a, b) => b[1] - a[1]).slice(0, 4);
    const t = w.reduce((a, b) => a + b[1], 0); w.forEach(([b, x], k) => { si[i * 4 + k] = names.indexOf(b); sw[i * 4 + k] = x / t; });
  }
  geo.setAttribute('skinIndex', new THREE.BufferAttribute(si, 4)); geo.setAttribute('skinWeight', new THREE.BufferAttribute(sw, 4));
  const ix = geo.index.array, body = [], hm = []; for (let i = 0; i < ix.length; i += 3) (ham[ix[i]] + ham[ix[i + 1]] + ham[ix[i + 2]] >= (pos.getY(ix[i]) < .43 && pos.getY(ix[i]) > .2 ? 1 : 2) ? hm : body).push(ix[i], ix[i + 1], ix[i + 2]);
  V.body = geo; V.body.setIndex(body); const hg = new THREE.BufferGeometry(); for (const a of ['position', 'normal', 'uv']) hg.setAttribute(a, geo.attributes[a]); hg.setIndex(hm); V.hammer = hg.toNonIndexed();
  // lay the hammer along the hand: grip at the origin, head towards -Y
  V.hammer.translate(-.137, -.43, 0).translate(.137 * 2, 0, 0); V.hammer.translate(0, 0, -.012); V.hammer.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(hb.clone().sub(ha).normalize(), new THREE.Vector3(0, -1, 0)));
  // first-person arms: the forearm and hand triangles, moved so the fist is at the origin and the arm runs back along +Z
  for (const side of ['R', 'L']) { const A = names.indexOf('fore' + side), B = names.indexOf('hand' + side), tri = [], dom = i => si[i * 4]; for (let i = 0; i < body.length; i += 3) { const t = [body[i], body[i + 1], body[i + 2]]; if (t.filter(q => dom(q) === A || dom(q) === B).length >= 2 && t.every(q => { const x = pos.getX(q), y = pos.getY(q); return y > .43 && y < .66 && (side === 'R' ? x < -.06 : x > .2) && pos.getZ(q) > -.11; })) tri.push(...t); } const g = new THREE.BufferGeometry(); for (const a of ['position', 'normal', 'uv']) g.setAttribute(a, geo.attributes[a]); g.setIndex(tri); const f = g.toNonIndexed(), h = P('hand' + side), e = P('fore' + side); f.translate(-h.x, -h.y + .025, -h.z); f.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(e.sub(h).normalize(), new THREE.Vector3(0, 0, 1))); f.scale(S, S, S); V['arm' + side] = f; }
  const src = m.material; V.mat = new THREE.MeshStandardMaterial({ map: src.map, normalMap: src.normalMap, roughness: .82, metalness: 0, color: 0xffffff }); V.map = src.map;
}
const steel = new THREE.MeshStandardMaterial({ color: 0xb8c0c6, metalness: .75, roughness: .38 }), iron2 = new THREE.MeshStandardMaterial({ color: 0x7d8388, metalness: .5, roughness: .55 }), wood = new THREE.MeshStandardMaterial({ color: 0x6b4a2e, roughness: .85 }), stoneM = new THREE.MeshStandardMaterial({ color: 0x8a8782, roughness: .9 }), leather = new THREE.MeshStandardMaterial({ color: 0x3f2a1b, roughness: .8 }), gold = new THREE.MeshStandardMaterial({ color: 0xc79a3c, metalness: .7, roughness: .4 });
export function toolMesh(kind) { // held at the origin, pointing down -Y out of the fist, like the hammer; metres
  const g = new THREE.Group(), add = (geo, m, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) => { const k = new THREE.Mesh(geo, m); k.position.set(x, y, z); k.rotation.set(rx, ry, rz); k.castShadow = true; g.add(k); return k; };
  const cyl = (a, b, h) => new THREE.CylinderGeometry(a, b, h, 8);
  const blade = (pts, d) => { const s = new THREE.Shape(pts.map(p => new THREE.Vector2(...p))); const e = new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: true, bevelSize: .008, bevelThickness: .008, bevelSegments: 1 }); e.translate(0, 0, -d / 2); return e; };
  if (kind === 'axe' || kind === 'ironaxe') { const M = kind === 'axe' ? stoneM : steel; add(cyl(.018, .02, .82), wood, 0, -.2); add(blade(kind === 'axe' ? [[-.05, .06], [.15, .1], [.2, 0], [.15, -.1], [-.05, -.06]] : [[-.03, .04], [.08, .05], [.2, .15], [.235, 0], [.2, -.17], [.08, -.05], [-.03, -.04]], .035), M, 0, -.54, 0, 0, -Math.PI / 2, 0); }
  if (kind === 'pick') { add(cyl(.019, .021, .86), wood, 0, -.21); for (const s of [-1, 1]) add(new THREE.ConeGeometry(.036, .21, 5), stoneM, 0, -.565, s * .105, s * 1.75); add(cyl(.032, .032, .07), leather, 0, -.55); }
  if (kind === 'knife') { add(cyl(.016, .018, .14), wood, 0, -.02); add(blade([[-.02, 0], [.024, 0], [.02, -.12], [-.006, -.2]], .012), stoneM, 0, -.08, 0, 0, -Math.PI / 2); }
  if (kind === 'spear') { add(cyl(.016, .018, 2), wood, 0, -.25); add(new THREE.ConeGeometry(.04, .24, 4), stoneM, 0, -1.35, 0, Math.PI); add(cyl(.024, .024, .1), leather, 0, -1.2); }
  if (kind === 'sword') { add(blade([[-.026, 0], [.026, 0], [.02, -.74], [0, -.86], [-.02, -.74]], .006), steel, 0, -.1, 0, 0, Math.PI / 2); add(new THREE.BoxGeometry(.045, .035, .2), iron2, 0, -.09); add(cyl(.016, .016, .18), leather, 0, .01); add(new THREE.SphereGeometry(.032, 8, 6), gold, 0, .11); }
  if (kind === 'torch') { add(cyl(.018, .015, .6), wood, 0, -.15); add(cyl(.045, .035, .14), leather, 0, -.47); const f = new THREE.Object3D(); f.name = 'flame'; f.position.y = -.56; g.add(f); }
  if (kind === 'bow') { const c = new THREE.QuadraticBezierCurve3(new THREE.Vector3(0, .75, -.18), new THREE.Vector3(0, 0, .22), new THREE.Vector3(0, -.75, -.18)); add(new THREE.TubeGeometry(c, 14, .015, 6), wood); add(cyl(.003, .003, 1.5), new THREE.MeshBasicMaterial({ color: 0xd8ccb0 }), 0, 0, -.18); }
  if (kind === 'rod') { add(cyl(.005, .016, 2.3), wood, 0, -.95); }
  if (kind === 'shield') { const d = add(new THREE.CylinderGeometry(.42, .42, .035, 24), new THREE.MeshStandardMaterial({ map: shieldTex('#8c2f24', '#d8c9a4'), roughness: .8 }), 0, 0, 0, Math.PI / 2); d.name = 'disc'; add(new THREE.SphereGeometry(.09, 12, 8), iron2, 0, 0, .02); add(new THREE.TorusGeometry(.42, .018, 6, 28), leather, 0, 0, 0); }
  return g;
}
export function shieldTex(a, b) { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'); for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? a : b; g.beginPath(); g.moveTo(64, 64); g.arc(64, 64, 100, i * Math.PI / 4, (i + 1) * Math.PI / 4); g.fill(); } g.strokeStyle = 'rgba(30,18,10,.5)'; g.lineWidth = 1.5; for (let x = 8; x < 128; x += 16) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 128); g.stroke(); } const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }

export class Viking {
  constructor(mat = V.mat, scale = 1) {
    this.root = new THREE.Group(); this.inner = new THREE.Group(); this.inner.scale.setScalar(S * scale); this.inner.position.x = -.077 * S * scale; this.root.add(this.inner);
    this.b = {}; const bones = names.map(n => { const b = new THREE.Bone(); b.name = n; this.b[n] = b; const p = P(n), q = J[n][0]; if (q) { p.sub(P(q)); this.b[q].add(b); } b.position.copy(p); b.userData.p = p.clone(); return b; });
    const mesh = this.mesh = new THREE.SkinnedMesh(V.body, mat); mesh.castShadow = true; mesh.receiveShadow = true; mesh.frustumCulled = false; this.inner.add(bones[0], mesh); this.inner.updateMatrixWorld(true); const inv = bones.map(b => { const v = P(b.name); return new THREE.Matrix4().makeTranslation(-v.x, -v.y, -v.z); }); mesh.bind(new THREE.Skeleton(bones, inv), new THREE.Matrix4());
    this.r = {}; names.forEach(n => this.r[n] = [0, 0, 0]); this.phase = 0; this.hipY = 0; this.act = null; this.actT = 0; this.tools = {}; this.held = null; this.k = 14;
    this.grip = new THREE.Group(); this.grip.position.set(-.006, -.035, .012); this.grip.scale.setScalar(1 / (S * scale)); this.b.handR.add(this.grip); this.gripL = new THREE.Group(); this.gripL.position.set(.0, -.03, .01); this.gripL.scale.setScalar(1 / (S * scale)); this.b.handL.add(this.gripL);
  }
  hold(kind, left) {
    const slot = left ? 'left' : 'right'; if (this[slot] === kind) return; const G = left ? this.gripL : this.grip; G.clear(); this[slot] = kind; if (!kind) return;
    let t; if (kind === 'hammer') { t = new THREE.Mesh(V.hammer, V.mat); t.scale.setScalar(S); t.castShadow = true; } else t = toolMesh(kind); G.add(t); if (kind === 'shield') { t.rotation.set(0, Math.PI / 2, 0); t.position.set(.1, .12, 0); }
  }
  play(act, dur, on) { this.act = act; this.actT = 0; this.dur = dur; this.hit = on; }
  // s: {speed (m/s), air, swim, sit, steer, row, aim, block, carry, dead, sprint}
  update(dt, s) {
    const T = {}, set = (n, x = 0, y = 0, z = 0) => { T[n] = [x, y, z]; }; const sp = s.speed || 0, run = clamp((sp - 2.6) / 3.5), mv = clamp(sp / 1.6); this.t = (this.t || Math.random() * 9) + dt; const t = this.t;
    this.phase += dt * (sp < .1 ? 0 : 3.4 + sp * 1.13); const p = this.phase, sn = Math.sin(p), cs = Math.cos(p); let hip = 0, k = this.k, lean = 0;
    const br = Math.sin(t * 1.6) * .02;
    set('hips', 0, sn * .1 * mv, 0); set('spine', br + .05 * mv + run * .16, -sn * .08 * mv); set('chest', br + run * .06, -sn * .12 * mv); set('neck', 0, 0); set('head', -br * 2 - run * .16, sn * .06 * mv);
    const A = (.42 + run * .42) * mv; const leg = (n, s1, c1) => { set('leg' + n, -s1 * A - run * .12, 0, 0); set('shin' + n, (Math.max(0, c1) * (.7 + run * .95) + .08) * mv); set('foot' + n, (-Math.max(0, s1) * .28 + Math.max(0, -s1) * .3) * mv); }; leg('R', sn, cs); leg('L', -sn, -cs);
    set('armR', sn * A * .75 + .03, 0, -.05 - run * .1); set('foreR', -.22 - run * .85 * mv - .1 * mv); set('handR', -.12 - (this.right && this.right !== 'torch' ? .5 : 0)); set('armL', -sn * A * .8, 0, .05 + run * .1); set('foreL', -.2 - run * .95 * mv - .1 * mv); set('handL');
    hip = -Math.abs(cs) * .018 * mv - run * .015;
    if (this.right === 'torch') { set('armR', -.75, 0, -.12); set('foreR', -.95); set('handR', -1.35); }
    if (this.right === 'spear') { set('handR', -1.0); set('foreR', -.75 - run * .3); }
    if (this.left === 'shield') { set('foreL', -.75); set('armL', -sn * A * .3 - .05, 0, .12); }
    if (this.left === 'bow') { set('armL', -sn * A * .4 - .1, 0, .1); set('foreL', -.4); }
    if (s.air) { set('legR', -.75); set('shinR', .95); set('legL', -.1); set('shinL', .55); set('armR', -.3, 0, -.7); set('armL', -.3, 0, .7); }
    if (s.swim) { const q = t * (sp > .5 ? 4.6 : 2.4), a = Math.sin(q), amt = sp > .5 ? 1 : .4; lean = sp > .5 ? 1.22 : .35; set('head', -lean * .6); set('armR', -2.1 * amt - .6 + Math.cos(q) * 1.3 * amt, 0, -.35); set('armL', -2.1 * amt - .6 - Math.cos(q) * 1.3 * amt, 0, .35); set('foreR', -.5 - a * .4); set('foreL', -.5 + a * .4); set('legR', Math.sin(q * 1.6) * .35); set('legL', -Math.sin(q * 1.6) * .35); set('shinR', .3); set('shinL', .3); hip = sp > .5 ? -.12 : -.02; }
    if (s.sit) { hip = -.27; set('legR', -1.5, 0, -.12); set('legL', -1.5, 0, .12); set('shinR', 1.45); set('shinL', 1.45); set('spine', .06 + br); set('armR', -.55); set('armL', -.55); set('foreR', -.7); set('foreL', -.7); }
    if (s.row !== undefined) { hip = -.27; const c = Math.cos(s.row), q = Math.sin(s.row); set('legR', -1.42, 0, -.12); set('legL', -1.42, 0, .12); set('shinR', 1.1 + c * .15); set('shinL', 1.1 + c * .15); set('spine', .12 + c * .3); set('chest', c * .16); set('head', -c * .25); set('armR', -1.15 - c * .25 - q * .12, 0, .1); set('armL', -1.15 - c * .25 - q * .12, 0, -.1); set('foreR', -.75 + c * .55); set('foreL', -.75 + c * .55); set('handR', .2); }
    if (s.steer !== undefined) { set('armR', -.95 + s.steer * .3, 0, -.25); set('foreR', -.7); set('handR', .2); set('armL', -.15, 0, .15); set('foreL', -.35); set('legR', .1, 0, -.12); set('legL', -.1, 0, .12); set('shinR', .06); set('shinL', .16); set('spine', br * 2 + .03, -s.steer * .2); }
    if (s.block) { set('armL', -1.1, -.35, .2); set('foreL', -1.25); set('spine', .14, .25); set('head', 0, -.2); set('legL', -.25); set('shinL', .35); set('legR', .22); set('shinR', .3); hip -= .04; }
    if (s.aim) { set('spine', 0, -.55); set('chest', 0, -.45); set('head', 0, .95); set('armL', -1.55 + (s.pitch || 0), 0, .95); set('foreL', -.05); set('handL', 1.45); set('armR', -1.45, 0, -.55); set('foreR', -2.1); set('handR', 0); }
    if (this.act) {
      this.actT += dt / this.dur; const x = this.actT; if (this.hit && x > .42) { const h = this.hit; this.hit = null; h(); } k = 26;
      if (this.act === 'chop') { const w = x < .4 ? x / .4 : 1 - Math.min(1, (x - .4) / .13), e = w * w * (3 - 2 * w), f = clamp(1 - (x - .55) / .45); set('armR', -.6 - e * 1.9 * 1 + 0, -.2, -.1 - e * .25); set('foreR', -.35 - e * 1.1); set('handR', -1.05 + (x > .42 ? .35 * f : -e * .5)); set('spine', -.12 * e + (x > .42 ? .42 * f : 0), -.5 * e + (x > .42 ? .35 * f : 0)); set('chest', 0, -.3 * e + (x > .42 ? .25 * f : 0)); set('armL', -.4, 0, .25); set('foreL', -.8); set('head', 0, .4 * e); hip -= .03 * f; }
      if (this.act === 'slash') { const w = x < .32 ? x / .32 : Math.max(0, 1 - (x - .32) / .16), e = w * w * (3 - 2 * w), f = x > .34 ? clamp(1 - (x - .6) / .4) : 0; set('armR', -1.25, 0, -.2 - e * 1.25 + f * .85); set('foreR', -.35 - e * .8); set('handR', -1.1); set('spine', .08, -.65 * e + .75 * f); set('chest', 0, -.35 * e + .4 * f); set('head', 0, .7 * e - .8 * f); set('legL', -.35 * f); set('shinL', .3 * f); }
      if (this.act === 'thrust') { const e = x < .35 ? x / .35 : 0, f = x > .35 ? clamp(1 - (x - .55) / .45) : 0; set('armR', .5 * e - 1.35 * f - .3, 0, -.2); set('foreR', -1.5 * e - .25); set('handR', -1.1 + .9 * e - .1 * f); set('spine', .22 * f, -.5 * e + .55 * f); set('legL', -.5 * f); set('shinL', .4 * f); set('legR', .35 * f); }
      if (this.act === 'gather') { const e = Math.sin(clamp(x) * Math.PI); set('spine', .75 * e); set('chest', .35 * e); set('legR', -.85 * e); set('legL', -.75 * e); set('shinR', 1.3 * e); set('shinL', 1.2 * e); set('armR', -.9 * e); set('armL', -.8 * e); hip -= .15 * e; k = 16; }
      if (this.act === 'eat') { const e = Math.sin(clamp(x) * Math.PI); set('armL', -1.05 * e, 0, -.15 * e); set('foreL', -1.9 * e); set('head', .1 * Math.sin(x * 30) * e); k = 12; }
      if (this.act === 'hurt') { const e = 1 - x; set('spine', -.28 * e, .3 * e); set('head', .3 * e); }
      if (this.actT >= 1) this.act = null;
    }
    if (s.dead) { hip = -.5 * clamp(s.dead * 1.6); lean = -1.45 * clamp(s.dead * 1.6); set('armR', -.4, 0, -.8); set('armL', -.4, 0, .8); set('legR', -.2); set('shinR', .4); set('legL', -.1); }
    const f = 1 - Math.exp(-k * dt); for (const n of names) { const r = this.r[n], g = T[n]; for (let i = 0; i < 3; i++) r[i] += (g[i] - r[i]) * f; this.b[n].rotation.set(r[0], r[1], r[2]); }
    this.hipY += (hip - this.hipY) * f; this.lean = damp(this.lean || 0, lean, 8, dt); this.b.hips.position.y = J.hips[2] + this.hipY; this.b.hips.rotation.x += this.lean;
  }
}
