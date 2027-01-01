// Simpler shapes for people and animals: the same points, fewer triangles between them. Made while you play, a part at a time, and used far away and for shadows
import * as THREE from 'three'; import { MeshoptSimplifier as S } from 'three/addons/libs/meshopt_simplifier.module.js'; import { inShade } from './shade.js';
const made = new Map(), queue = [], live = new Set(); let ready = false; S.ready.then(() => ready = true).catch(() => { });
const keyOf = g => g.userData.thinKey ||= [g.index?.count, g.attributes.position.count, g.index?.array[7], g.index?.array[g.index.count >> 1]].join();
function simplify(g) { const ix = new Uint32Array(g.index.array), p = g.attributes.position, P = new Float32Array(p.count * 3); for (let i = 0; i < p.count; i++) { P[i * 3] = p.getX(i); P[i * 3 + 1] = p.getY(i); P[i * 3 + 2] = p.getZ(i); } const [out] = S.simplify(ix, P, 3, Math.max(150, Math.floor(ix.length * .22 / 3)) * 3, .03, []); return new THREE.BufferAttribute(p.count > 65535 ? out : new Uint16Array(out), 1); }
const thinOf = g => { const t = new THREE.BufferGeometry(); for (const k in g.attributes) t.setAttribute(k, g.attributes[k]); t.morphAttributes = g.morphAttributes; t.index = made.get(keyOf(g)); t.boundingSphere = g.boundingSphere; t.boundingBox = g.boundingBox; return t; };
export class Thin {
  constructor(root) { this.L = []; this.far = false; root.traverse(m => { if (!m.isMesh || !m.geometry.index || m.geometry.index.count < 1500 || m.geometry.groups.length || m.material.defines?.USE_ALEN) return; this.L.push({ m, full: m.geometry, thin: null }); if (!made.has(keyOf(m.geometry))) { made.set(keyOf(m.geometry), null); queue.push(m.geometry); } }); live.add(this); }
  set(far) { if (this.far !== far) { this.far = far; this.put(far); } else if (far && this.late) this.put(far); }
  put(on) { this.late = false; for (const q of this.L) { if (on && !q.thin) { if (made.get(keyOf(q.full))) q.thin = thinOf(q.full); else this.late = true; } q.m.geometry = on && q.thin || q.full; } }
  end() { this.put(false); live.delete(this); }
}
inShade(on => { for (const t of live) if (!t.far && t.L[0]?.m.castShadow) t.put(on); });
// one shape a call, from the frame loop
export function thinning() { if (!ready || !queue.length) return; const g = queue.shift(); try { made.set(keyOf(g), simplify(g)); } catch (e) { made.delete(keyOf(g)); console.warn('thin', e.message); } for (const t of live) if (t.far) t.late = true; }
