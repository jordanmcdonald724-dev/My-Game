// A face of one's own: gentle pushes in the space round the head, the same for skin, hair, eyebrows and hood, so everything still fits.
// Worked out once for each body and face, from nothing but a number
import * as THREE from 'three'; import { clamp } from './world.js';
const V = () => new THREE.Vector3(), made = new Map(), rnd = (s, i) => { const v = Math.sin(s * 12.9898 + i * 78.233) * 43758.5453; return v - Math.floor(v); };
export const seedOf = t => { let h = 7; for (const c of String(t)) h = (Math.imul(h, 31) + c.charCodeAt(0)) | 0; return (h >>> 0) % 9973 + 1; };
// from pale to weathered
export const skinOf = s => { const t = rnd(s, 40), r = rnd(s, 41); return new THREE.Color(1 - t * .13, .985 - t * .19 - r * .03, .97 - t * .24 - r * .03); };
const g = (d, s) => Math.exp(-d * d / (2 * s * s));
function shape(s, k) { const r = (i, a) => (rnd(s, i) + rnd(s, i + 20) - 1) * a * k, m = k > .8 ? 1 : .35; return { jaw: r(1, .017), chinY: r(2, .013), chinZ: r(3, .013), nose: r(4, .011), hook: r(5, .009) * m, noseW: r(6, .5), tip: r(7, .008), cheek: r(8, .011), hollow: r(9, .009), brow: r(10, .007) * m, mouth: r(11, .3), skull: r(12, .1), top: r(13, .024), ear: r(14, .3), neck: r(15, .16) * m, lip: r(16, .005) }; }
function push(F, N, p, o) { const x = p.x, ax = Math.abs(x), sx = Math.sign(x), y = p.y - N.y, z = p.z - N.z; let dx = 0, dy = 0, dz = 0; if (y < -.24) return o.set(0, 0, 0); const front = clamp((z + .16) / .1);
  dx += sx * F.jaw * g(y + .066, .034) * clamp(ax / .05) * front; const c = g(ax, .032) * g(y + .098, .03) * g(z + .025, .05); dy -= F.chinY * c; dz += F.chinZ * c; dy -= F.chinY * .6 * clamp((-y - .05) / .05) * g(y + .1, .06) * front * (1 - c);
  const n = g(ax, .013) * g(y, .017) * g(z + .008, .02); dz += F.nose * n; dy += F.tip * n; dz += F.hook * g(ax, .009) * g(y - .024, .011) * g(z + .018, .02); dx += x * F.noseW * g(ax, .02) * g(y + .004, .013) * g(z + .02, .018);
  const q = g(ax - .05, .018) * g(y - .008, .02) * front; dx += sx * F.cheek * q; dz += F.cheek * .5 * q; const h = g(ax - .043, .016) * g(y + .038, .02) * front; dx -= sx * F.hollow * h; dz -= F.hollow * .4 * h;
  dz += F.brow * g(ax - .02, .03) * g(y - .056, .009) * g(z + .025, .025); dx += x * F.mouth * g(ax, .034) * g(y + .031, .011) * g(z + .025, .03); dz += F.lip * g(ax, .018) * g(y + .033, .008) * g(z + .015, .02);
  const up = clamp((y + .02) / .07) * clamp((ax - .045) / .03 + clamp((-z - .06) / .05)); dx += x * F.skull * up; dy += F.top * clamp((y - .075) / .08) ** 2; if (ax > .068) dx += (x - sx * .068) * F.ear * g(y - .01, .035); const nk = clamp((-y - .1) / .03) * clamp((y + .175) / .04); dx += x * F.neck * nk; dz += (z + .11) * F.neck * nk * .8; return o.set(dx, dy, dz); }
// P: a Person whose body is already dressed; hy is the height of the head bone. Call before anything is hung on the head
export function reface(P, body, hy, seed, much = 1) {
  const inv = new THREE.Matrix4().copy(P.m.matrixWorld).invert(), F = shape(seed, much), a = V(), b = V(), d = V(), o = V(); const read = (q, i, M, t) => { t.fromBufferAttribute(q.geometry.attributes.position, i); q.applyBoneTransform(i, t); return t.applyMatrix4(M); };
  const id = P.o.model; let N = made.get(id); const mat = q => new THREE.Matrix4().multiplyMatrices(inv, q.matrixWorld);
  if (!N) { N = V().set(0, 0, -9); const M = mat(body), n = body.geometry.attributes.position.count; body.skeleton.update(); for (let i = 0; i < n; i++) { read(body, i, M, a); if (Math.abs(a.x) < .012 && a.y > hy && a.y < hy + .13 && a.z > N.z) N.copy(a); } made.set(id, N); }
  P.m.traverse(q => { if (!q.isSkinnedMesh || !q.visible || q.name === 'garb') return; const key = [id, q.name, seed, much].join(), was = made.get(key); if (was) { q.geometry = was; return; } const G = q.geometry, p = G.attributes.position, M = mat(q); let hit = null; q.skeleton.update(); const w = G.attributes.skinWeight; if (/helmet/.test(q.name)) return;
    for (let i = 0; i < p.count; i++) { read(q, i, M, a); if (a.y < N.y - .23 || Math.abs(a.x) > .2) continue; push(F, N, a, o); if (o.lengthSq() < 1e-10) continue; if (!hit) { hit = { p: p.clone(), L: null }; const O = V().fromBufferAttribute(p, i), e = [1, 0, 0, 0, 1, 0, 0, 0, 1], C = []; const st = 1e-2 * (O.length() || 1); for (let j = 0; j < 3; j++) { b.set(O.x + e[j * 3] * st, O.y + e[j * 3 + 1] * st, O.z + e[j * 3 + 2] * st); q.applyBoneTransform(i, b); b.applyMatrix4(M).sub(a).divideScalar(st); C.push(b.clone()); } hit.L = new THREE.Matrix3().set(C[0].x, C[1].x, C[2].x, C[0].y, C[1].y, C[2].y, C[0].z, C[1].z, C[2].z).invert(); }
      d.copy(o).applyMatrix3(hit.L); hit.p.setXYZ(i, p.getX(i) + d.x, p.getY(i) + d.y, p.getZ(i) + d.z); }
    if (!hit) return; const H = new THREE.BufferGeometry(); for (const k in G.attributes) H.setAttribute(k, k === 'position' ? hit.p : G.attributes[k]); H.setIndex(G.index); H.userData.shared = true; H.boundingSphere = G.boundingSphere; H.boundingBox = G.boundingBox; made.set(key, H); q.geometry = H; });
}
