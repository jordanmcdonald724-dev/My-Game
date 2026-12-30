import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { boxUV } from './flora.js';
export { damp, clamp, lerp, smooth, angDiff, rng } from './world.js';
const L = new THREE.TextureLoader();
const tex = (n, srgb, r = 1) => { const t = L.load(`./tex/${n}.jpg`); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.setScalar(r); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; };
export const M = {};
export function initMats() {
  const std = (n, o = {}, r = 1) => new THREE.MeshStandardMaterial({ map: tex(n + '_c', true, r), normalMap: tex(n + '_n', false, r), roughness: .9, side: THREE.DoubleSide, ...o });
  M.planks = std('planks', { color: new THREE.Color(1.15, .92, .68) }); M.dark = std('planks', { color: new THREE.Color(.5, .36, .24) }); M.log = std('bark', { color: new THREE.Color(1.3, 1.05, .8) }); M.thatch = std('thatch', { color: new THREE.Color(1, .9, .68) }); M.stone = std('stone', { color: new THREE.Color(1.3, 1.27, 1.2) }); M.rock = std('rock', { color: new THREE.Color(2.3, 2.2, 2.1) });
  M.iron = new THREE.MeshStandardMaterial({ color: 0x55585c, metalness: .5, roughness: .6 }); M.gold = new THREE.MeshStandardMaterial({ color: 0xc9a04a, metalness: .6, roughness: .45 }); M.hide = new THREE.MeshStandardMaterial({ color: 0x8c6a4a, roughness: 1, side: THREE.DoubleSide }); M.rope = new THREE.MeshStandardMaterial({ color: 0x9a8560, roughness: 1 }); M.black = new THREE.MeshBasicMaterial({ color: 0x050607 }); M.ember = new THREE.MeshBasicMaterial({ color: 0xff7a22 }); M.cloth = new THREE.MeshStandardMaterial({ color: 0x8e2b22, roughness: 1, side: THREE.DoubleSide });
}
// Collects parts by material, then merges them so each building is a few draw calls
export class Kit {
  constructor() { this.p = {}; }
  add(mat, g, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, uv = .5) { g = g.index ? g.toNonIndexed() : g; if (uv) boxUV(g, uv); g.applyMatrix4(new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz, 'YXZ')), new THREE.Vector3(1, 1, 1))); for (const a of Object.keys(g.attributes)) if (!['position', 'normal', 'uv'].includes(a)) g.deleteAttribute(a); (this.p[mat] ||= []).push(g); return this; }
  box(mat, w, h, d, x, y, z, rx, ry, rz) { return this.add(mat, new THREE.BoxGeometry(w, h, d), x, y, z, rx, ry, rz); }
  cyl(mat, a, b, h, x, y, z, rx, ry, rz, s = 8) { return this.add(mat, new THREE.CylinderGeometry(a, b, h, s), x, y, z, rx, ry, rz); }
  beam(mat, r, a, b, s = 6) { const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A), g = new THREE.CylinderGeometry(r, r, d.length(), s).toNonIndexed(); boxUV(g, .5); g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize())); A.add(B).multiplyScalar(.5); return this.add(mat, g, A.x, A.y, A.z, 0, 0, 0, 0); }
  build(group = new THREE.Group()) { for (const k in this.p) { const m = new THREE.Mesh(mergeGeometries(this.p[k]), M[k]); m.castShadow = m.receiveShadow = true; group.add(m); } return group; }
}
