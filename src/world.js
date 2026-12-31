// Terrain data: heights and ground cover, sampled by both the CPU (physics) and the GPU (drawing).
import * as THREE from 'three';
import data from './world-data.json'; import { PADS } from './pads.js';
// The traced data is 1254 x 1254 at 4 m. Heights are refined to 2 m on load, with rock and soil detail added.
export const NB = data.n, CB = data.cell, N = NB * 2, CELL = CB / 2, HALF = NB * CB / 2, SY = data.sy;
export const sites = data.sites, lakes = data.lakes, rivers = data.rivers;
// The falls at the Waterfall Landing drop straight into the sea: their old valley is cut down into a narrow inlet
export const INLET = { pool: [171, -1253, 23], line: [[171, -1253], [172, -1200], [175, -1150], [178, -1115], [171, -1085], [171, -1040], [160, -1010]] };
{ const p = rivers[1].p, i = p.findIndex(q => q[1] > -1290); p.splice(i); p.push([170, -1287, 53], [170.2, -1281, 49.5], [170.4, -1277, 38], [170.7, -1274, 17], [171, -1272.6, .1]); }
export let H, C1, C2;           // heights (m), cover 1 (forest, rock, sand, snow), cover 2 (autumn, trail, wet, meadow)
export const tex = {};
export async function loadWorld(onProgress) {
  const res = await fetch('./data/world.dat');
  if (!res.ok) throw new Error('world.dat ' + res.status);
  const buf = await new Response(res.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  // tools/pack.py stored each value as its difference from what its neighbours predict: add them back up
  const nb = NB * NB, B = new Uint8Array(buf), h16 = new Int16Array(nb); if (String.fromCharCode(...B.subarray(0, 4)) !== 'VSW2' || B.length !== 8 + nb * 10) throw new Error('world.dat is not this version of the land'); C1 = new Uint8Array(nb * 4); C2 = new Uint8Array(nb * 4);
  for (let i = 0, k = 8; i < nb; i++, k++) { const z = B[k] | B[k + nb] << 8, r = (z >>> 1) ^ -(z & 1), x = i % NB; h16[i] = r + (x && i >= NB ? h16[i - NB] + h16[i - 1] - h16[i - NB - 1] : x ? h16[i - 1] : i ? h16[i - NB] : 0); }
  for (let c = 0; c < 8; c++) { const C = c < 4 ? C1 : C2, o = c & 3, w = NB * 4; for (let j = 0, k = 8 + nb * (2 + c), i = o; j < NB; j++) for (let x = 0; x < NB; x++, i += 4, k++) C[i] = B[k] + (x && j ? C[i - w] + C[i - 4] - C[i - w - 4] : x ? C[i - 4] : j ? C[i - w] : 0); }
  H = refine(h16); reshape(); const n2 = N * N; await new Promise(r => setTimeout(r));
  onProgress?.(0.5);
  const t = (d, f, type, filter, mip, n = N) => { const x = new THREE.DataTexture(d, n, n, f, type); x.magFilter = filter; x.minFilter = mip ? THREE.LinearMipmapLinearFilter : filter; x.generateMipmaps = !!mip; x.anisotropy = mip ? 4 : 1; x.needsUpdate = true; return x; };
  tex.height = t(H, THREE.RedFormat, THREE.FloatType, THREE.NearestFilter);
  const nm = new Uint8Array(n2 * 4), OLD = H.slice(); for (const c of CAVES) for (let j = 0; j < c.n; j++) for (let i = 0; i < c.n; i++) OLD[(j + c.j0) * N + i + c.i0] = c.old[j * c.n + i]; // light and shade as the hill was
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const i = y * N + x, l = OLD[y * N + Math.max(0, x - 1)], r = OLD[y * N + Math.min(N - 1, x + 1)], u = OLD[Math.max(0, y - 1) * N + x], d = OLD[Math.min(N - 1, y + 1) * N + x];
    const nx = (l - r) / 4, nz = (u - d) / 4, q = 1 / Math.sqrt(nx * nx + nz * nz + 1), lap = (l + r + u + d) / 4 - OLD[i];
    nm[i * 4] = (nx * q * .5 + .5) * 255; nm[i * 4 + 1] = (nz * q * .5 + .5) * 255;
    nm[i * 4 + 2] = Math.sqrt(Math.min(25, Math.max(0, -H[i])) / 25) * 255; // sea depth, fine near the shore
    nm[i * 4 + 3] = Math.min(255, Math.max(0, 205 - lap * 110));             // hollows are darker
  }
  tex.normal = t(nm, THREE.RGBAFormat, THREE.UnsignedByteType, THREE.LinearFilter, true);
  tex.cover1 = t(new Uint8Array(C1), THREE.RGBAFormat, THREE.UnsignedByteType, THREE.LinearFilter, true, NB);
  tex.cover2 = t(new Uint8Array(C2), THREE.RGBAFormat, THREE.UnsignedByteType, THREE.LinearFilter, true, NB);
  tex.path = t(PATH, THREE.RedFormat, THREE.UnsignedByteType, THREE.LinearFilter, true, PN); onProgress?.(1);
}
function refine(b) {
  const h = new Float32Array(N * N), k = SY / 100, at = (i, j) => b[Math.min(NB - 1, Math.max(0, j)) * NB + Math.min(NB - 1, Math.max(0, i))];
  for (let j = 0; j < NB; j++) for (let i = 0; i < NB; i++) { const o = j * 2 * N + i * 2; h[o] = at(i, j) * k; h[o + 1] = (9 * (at(i, j) + at(i + 1, j)) - at(i - 1, j) - at(i + 2, j)) / 16 * k; }
  const row = (j, i) => h[Math.min(NB - 1, Math.max(0, j)) * 2 * N + i];
  for (let j = 0; j < NB; j++) for (let i = 0; i < N; i++) h[(j * 2 + 1) * N + i] = (9 * (row(j, i) + row(j + 1, i)) - row(j - 1, i) - row(j + 2, i)) / 16;
  const ns = 64, g = new Float32Array(ns * ns), r = rng(77); for (let i = 0; i < g.length; i++) g[i] = r() * 2 - 1;
  const noise = (x, y) => { const i = Math.floor(x), j = Math.floor(y), u = x - i, v = y - j, G = (a, c) => g[(c & 63) * 64 + (a & 63)]; return (G(i, j) * (1 - u) + G(i + 1, j) * u) * (1 - v) + (G(i, j + 1) * (1 - u) + G(i + 1, j + 1) * u) * v; };
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const o = j * N + i, y = h[o]; if (y < 1.5 && y > -1.5) continue; const c = ((j >> 1) * NB + (i >> 1)) * 4, rock = C1[c + 1] / 255, calm = 1 - Math.min(1, (C2[c + 1] + C2[c + 2]) / 160); if (calm <= 0) continue; h[o] += (noise(i * .37, j * .37) * 1.5 + noise(i * .83 + 9, j * .83) * .7) * (rock * .95 + .07) * calm * Math.min(1, (Math.abs(y) - 1.5) / 3); }
  return h;
}
// Worn paths, 1.2 m to a dot: stamped once the sites are laid out, read by the ground, the grass and the plants
export const PN = 4096, PATH = new Uint8Array(PN * PN), PC = NB * CB / PN;
export function wear(x, z, r, v = 1) { const u = (x + HALF) / PC, w = (z + HALF) / PC, R = Math.ceil(r / PC) + 1; for (let j = Math.max(0, w - R | 0); j <= Math.min(PN - 1, w + R); j++) for (let i = Math.max(0, u - R | 0); i <= Math.min(PN - 1, u + R); i++) { const d = Math.hypot(i + .5 - u, j + .5 - w) * PC / r, a = v * 255 * Math.min(1, Math.max(0, (1.25 - d) / .6)); if (a > PATH[j * PN + i]) PATH[j * PN + i] = a; } }
export const pathAt = (x, z) => { const i = (x + HALF) / PC | 0, j = (z + HALF) / PC | 0; return i < 0 || j < 0 || i >= PN || j >= PN ? 0 : PATH[j * PN + i] / 255; };
// ---- caves. The land is a height map and can't hold a hollow, so each is cut as a trench, lined with a rock tunnel, and the old
// hillside is laid back over it (src/caves.js). x, z is the mouth, a the way in, L how deep; w half the width, t the headroom, f the floor
// ---- cities: the ground levelled into terraces. d: ellipses [x, z, half-x, half-z, height, how far the edge slopes]; r: ramps [x0, z0, y0, x1, z1, y1, half-width]
export const CITIES = [
  { id: 'KS01', x: -140, z: -745, R: 82, d: [[-142, -755, 43, 34, 9.4, 13], [-160, -697, 25, 17, 17.6, 9]], r: [[-120, -728, 9.4, -140, -703, 17.6, 3.2], [-150, -788, 9.4, -150, -832, 6.4, 4], [-102, -741, 9.4, -70, -741, 1.9, 4]] },
  { id: 'WT01', x: -1000, z: -620, R: 80, d: [[-1000, -620, 66, 62, 9.4, 14]], r: [] },
  { id: 'SB03', x: -228, z: 552, R: 142, d: [], // three terraces above a dug harbour: b is boxes [x0, z0, x1, z1, height, how far the edge slopes]
    b: [[-346, 572.5, -110, 622, 6.2, 8], [-326, 533, -116, 561, 13, 9], [-306, 466, -146, 522, 21, 9]],
    r: [-298, -226, -160].flatMap(x => [[x, 586, 6.2, x, 556, 13, 3.4], [x, 538, 13, x, 509, 21, 3.4]]).concat([30, 58, 86, 114, 142, 164].map(r => [r - 300, 619, 6.2, r - 300, 627, 1.2, 1.7])), basin: [-286, -128, 628, 700, -3.4] }];
function level() { for (const c of CITIES) { const I = v => Math.round((v + HALF) / CELL), R = c.R + 10; for (let j = I(c.z - R); j <= I(c.basin ? c.basin[3] : c.z + R); j++) for (let i = I(c.x - R); i <= I(c.x + R); i++) { const o = j * N + i, x = i * CELL - HALF, z = j * CELL - HALF; let h = H[o]; for (const [a, b, rx, rz, y, e] of c.d) { const q = Math.hypot((x - a) / rx, (z - b) / rz), out = q <= 1 ? 0 : (q - 1) * Math.min(rx, rz); if (out < e) { const t = out / e, w = 1 - t * t * (3 - 2 * t); h += (y + Math.sin(x * .31) * Math.sin(z * .27) * .12 - h) * w; } } for (const [x0, z0, x1, z1, y, e] of c.b || []) { const out = Math.hypot(Math.max(0, x0 - x, x - x1), Math.max(0, z0 - z, z - z1)); if (out < e) { const t = out / e; h += (y + Math.sin(x * .31) * Math.sin(z * .27) * .1 - h) * (1 - t * t * (3 - 2 * t)); } } for (const [x0, z0, y0, x1, z1, y1, w] of c.r) { const ux = x1 - x0, uz = z1 - z0, t = clamp(((x - x0) * ux + (z - z0) * uz) / (ux * ux + uz * uz)), q = Math.hypot(x - x0 - ux * t, z - z0 - uz * t) - w; if (q < 3.5) { const e = clamp(q / 3.5); h += (y0 + (y1 - y0) * t - h) * (1 - e * e * (3 - 2 * e)); } } if (c.basin) { const [a, b, z0, z1, y] = c.basin, q = Math.max(a - x, x - b, z0 - z); if (z < z1 && q < 7) h = Math.min(h, q <= 0 ? y : y + (q < 2.2 ? q * 2.1 : 4.6 + (q - 2.2) * (c.b ? 1.7 : .5))); } H[o] = h; } for (let j = Math.round((c.z - R + HALF) / CB); j <= Math.round((c.z + R + HALF) / CB); j++) for (let i = Math.round((c.x - R + HALF) / CB); i <= Math.round((c.x + R + HALF) / CB); i++) { const k = (j * NB + i) * 4, d = Math.hypot(i * CB - HALF - c.x, j * CB - HALF - c.z), w = clamp((c.R + 4 - d) / 12); if (w <= 0) continue; C1[k] *= 1 - w; C2[k + 1] *= 1 - w * .8; if (H[j * 2 * N + i * 2] > 3.5 && !(c.id === 'KS01' && j * CB - HALF > -706)) { C1[k + 1] *= 1 - w * .8; C1[k + 2] *= 1 - w * .85; } } } }
function footings() { for (const [x0, z0, hw, hd, yaw, y] of PADS) { const E = 5.5, R = Math.hypot(hw, hd) + E, s = Math.sin(yaw), c = Math.cos(yaw), I = v => Math.round((v + HALF) / CELL); for (let j = I(z0 - R); j <= I(z0 + R); j++) for (let i = I(x0 - R); i <= I(x0 + R); i++) { const dx = i * CELL - HALF - x0, dz = j * CELL - HALF - z0, a = Math.abs(dx * c - dz * s) - hw, b = Math.abs(dx * s + dz * c) - hd, q = Math.hypot(Math.max(0, a), Math.max(0, b)); if (q >= E) continue; const t = q / E, o = j * N + i; H[o] += (y - H[o]) * (1 - t * t * (3 - 2 * t)); } } }
const ease = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const CAVES = [
  { id: 'NH04', x: 256, z: -1959, a: 2.618, L: 28, bend: 3, w: d => 1.5 + 2.6 * ease(15, 19.5, d) - 1.2 * ease(25, 28, d), t: d => 2.75 + 1.3 * ease(15, 20, d) },
  { id: 'CV01', x: 866, z: -970, a: 5.498, L: 15, bend: -1.2, w: d => 2.1 + 1.7 * ease(2, 7, d) - 1.6 * ease(11, 15, d), t: d => 2.7 + .7 * ease(3, 8, d) },
  { id: 'CV02', x: -56, z: -1308, a: 1.571, L: 27, bend: 2, sea: 1, w: d => 4 + 1.4 * ease(8, 15, d) - 2 * ease(22, 27, d), f: d => -2.3 + 3.5 * ease(10.5, 16.5, d), t: d => 6.6 - 2.6 * ease(10, 17, d) }];
export const caveAt = (c, d, r) => { const o = c.bend * (d / c.L) ** 2 + r, s = Math.sin(c.a), k = Math.cos(c.a); return [c.x + s * d + k * o, c.z + k * d - s * o]; };
export const inCave = (c, x, z) => { const s = Math.sin(c.a), k = Math.cos(c.a), dx = x - c.x, dz = z - c.z, d = dx * s + dz * k; return [d, dx * k - dz * s - c.bend * (d / c.L) ** 2]; };
export const floorOf = (c, d) => c.f ? c.f(clamp(d, 0, c.L)) : c.y + clamp(d, 0, c.L) * .02;
export function height0(x, z) { for (const c of CAVES) { const u = (x + HALF) / CELL - c.i0, v = (z + HALF) / CELL - c.j0, i = u | 0, j = v | 0, n = c.n; if (u < 0 || v < 0 || i >= n - 1 || j >= n - 1) continue; const a = u - i, b = v - j, k = j * n + i, O = c.old; return (O[k] * (1 - a) + O[k + 1] * a) * (1 - b) + (O[k + n] * (1 - a) + O[k + n + 1] * a) * b; } return height(x, z); }
function dig() { for (const c of CAVES) { const m = caveAt(c, c.L / 2, 0), n = c.n = Math.ceil((c.L + 26) / CELL), i0 = c.i0 = Math.round((m[0] + HALF) / CELL) - (n >> 1), j0 = c.j0 = Math.round((m[1] + HALF) / CELL) - (n >> 1); c.y = height(c.x, c.z); c.old = new Float32Array(n * n); for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) c.old[j * n + i] = H[(j + j0) * N + i + i0]; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const [d, r] = inCave(c, (i + i0) * CELL - HALF, (j + j0) * CELL - HALF), e = Math.abs(r) - c.w(clamp(d, 0, c.L)) - (d < 3 ? .9 : 3.1); if (d < (c.sea ? -9 : -2.5) || d > c.L + 4 || e > 0) continue; const o = (j + j0) * N + i + i0; H[o] = Math.min(H[o], floorOf(c, d)); } // where the hill first stands high enough to walk under
    for (c.d0 = 0; c.d0 < 12; c.d0 += .25) { const f = floorOf(c, c.d0) + c.t(c.d0) + .5; if ([-1, 0, 1].every(s => height0(...caveAt(c, c.d0, s * c.w(c.d0) * .8)) > f)) break; } } }
function reshape() {
  const each = (x0, x1, z0, z1, f) => { const I = v => Math.round((v + HALF) / CELL); for (let j = I(z0); j <= I(z1); j++) for (let i = I(x0); i <= I(x1); i++) { const o = j * N + i; H[o] = f(i * CELL - HALF, j * CELL - HALF, H[o]); } };
  const L = INLET.line, [px, pz, pr] = INLET.pool; each(60, 290, -1300, -990, (x, z, h) => { let d = 1e9; for (let i = 1; i < L.length; i++) { const a = L[i - 1], b = L[i], ux = b[0] - a[0], uz = b[1] - a[1], t = clamp(((x - a[0]) * ux + (z - a[1]) * uz) / (ux * ux + uz * uz)); d = Math.min(d, Math.hypot(x - a[0] - ux * t, z - a[1] - uz * t) - 13); } d = Math.min(d, Math.hypot(x - px, z - pz) - pr); const w = Math.sin(x * .21) * Math.sin(z * .17) * 1.6, e = d + w; if (e < 0) return Math.min(h, -5 + clamp(e / 6 + 1) * 1.5); const west = x < 172 && z > -1236 && z < -1164, k = z < -1262 ? 7 : 2.4, y = west ? (e < 3 ? -3.5 + e * 1.55 : 1.15 + (e - 3) * .34) : -3.5 + e * k; const r = west ? 1 : e < 30 ? 1 : 0; return r ? Math.min(h, y + (west ? smooth(20, 46, Math.abs(z + 1200)) * 9 : 0)) : h; });
  // a level yard by the mill stream, just above the water
  const q = MILL; each(q.x - 34, q.x + 34, q.z - 34, q.z + 34, (x, z, h) => { let dr = 1e9; for (const p of riverPts) if (Math.abs(p.x - x) < 16 && Math.abs(p.z - z) < 16) dr = Math.min(dr, Math.hypot(p.x - x, p.z - z) - p.w / 2); if (dr < 1.2) return h; const d = Math.hypot(x - q.x, z - q.z), t = q.y + .55 + clamp((dr - 1.2) / 14) * .8; return lerp(t, h, smooth(17, 33, d)); }); level(); footings(); channels(); dig();
}
export function height(x, z) {
  let u = (x + HALF) / CELL, v = (z + HALF) / CELL;
  if (u < 0 || v < 0 || u >= N - 1 || v >= N - 1) return -40;
  const i = u | 0, j = v | 0; u -= i; v -= j; const k = j * N + i;
  return (H[k] * (1 - u) + H[k + 1] * u) * (1 - v) + (H[k + N] * (1 - u) + H[k + N + 1] * u) * v;
}
export function slopeAt(x, z, out) { const e = 1.2, gx = (height(x + e, z) - height(x - e, z)) / (2 * e), gz = (height(x, z + e) - height(x, z - e)) / (2 * e); if (out) { out.x = gx; out.z = gz; } return Math.hypot(gx, gz); }
export function cover(set, ch, x, z) { const i = Math.round((x + HALF) / CB), j = Math.round((z + HALF) / CB); if (i < 0 || j < 0 || i >= NB || j >= NB) return 0; return set[(j * NB + i) * 4 + ch] / 255; }
// Below the last rapids a river is the sea's: level, deep, and open to boats. The traced lines stopped short of the coast, so each is led out to open water
const MOUTHS = { 0: [[-531, -1533], [-543, -1515], [-537, -1497], [-519, -1482], [-501, -1473], [-483, -1455]], 3: [[-1653, 15], [-1655, 3], [-1665, -9], [-1677, -21], [-1700, -44]], 4: [[-372, 640], [-364, 650], [-357, 662], [-352, 681], [-350, 705]], 5: [[1911, 63], [1923, 51], [1945, 30]], 6: [[711, 327], [687, 351], [663, 375], [639, 399], [622, 418], [600, 440]] };
export const TIDAL = []; rivers.forEach((r, i) => { if (i === 1) return; const P = r.p; let k = P.length - 1; while (k > 0 && P[k][2] < 3.4) k--; if (k > P.length - 4) return; const y = P[k][2], end = k + 2; TIDAL.push({ w: r.w, line: [...P.slice(end).map(p => [p[0], p[1]]), ...(MOUTHS[i] || [])], rapid: [P[k], [P[k + 1][0], P[k + 1][1], y * .5], [P[end][0], P[end][1], .02]] }); P.splice(k + 1, 1, [P[k + 1][0], P[k + 1][1], y * .5]); P.splice(end, 1, [P[end][0], P[end][1], .02]); P.length = end + 1; });
function channels() { const seg = (a, b, R, f) => { const I = v => clamp(Math.round((v + HALF) / CELL), 0, N - 1), ux = b[0] - a[0], uz = b[1] - a[1], L2 = ux * ux + uz * uz || 1; for (let j = I(Math.min(a[1], b[1]) - R); j <= I(Math.max(a[1], b[1]) + R); j++) for (let i = I(Math.min(a[0], b[0]) - R); i <= I(Math.max(a[0], b[0]) + R); i++) { const x = i * CELL - HALF, z = j * CELL - HALF, t = clamp(((x - a[0]) * ux + (z - a[1]) * uz) / L2), d = Math.hypot(x - a[0] - ux * t, z - a[1] - uz * t); if (d < R) { const o = j * N + i; H[o] = Math.min(H[o], f(d + Math.sin(x * .19) * Math.sin(z * .23) * 1.3, t)); } } };
  for (const T of TIDAL) { const n = T.line.length; for (let i = 1; i < n; i++) { const wide = k => T.w * .5 + 3.5 + 6 * smooth(n - 9, n - 1, k); seg(T.line[i - 1], T.line[i], 34, (d, t) => { const w = lerp(wide(i - 1), wide(i), t); return d < w ? -3.1 + Math.max(0, d / w) ** 3 * 1.7 : d < w + 5 ? -1.4 + (d - w) * .55 : 1.35 + (d - w - 5) * .95; }); } for (let i = 1; i < 3; i++) { const [a, b] = [T.rapid[i - 1], T.rapid[i]]; seg(a, b, 20, (d, t) => { const y = lerp(a[2], b[2], t), w = T.w * .5; return d < w ? y - 1.1 + Math.max(0, d / w) ** 3 * .7 : y - .4 + (d - w) * .9; }); } } }
// Fresh water surface height at a point, or null
const riverHash = new Map();
export const riverPts = [];
for (const r of rivers) r.p.forEach((p, i) => { const q = r.p[i + 1]; if (!q) return; const L = Math.hypot(q[0] - p[0], q[1] - p[1]), k = Math.max(1, Math.ceil(L / 2)); for (let s = 0; s < k; s++) { const t = s / k, o = { x: p[0] + (q[0] - p[0]) * t, z: p[1] + (q[1] - p[1]) * t, y: p[2] + (q[2] - p[2]) * t, w: r.w }; riverPts.push(o); const key = (o.x >> 3) + ',' + (o.z >> 3); if (!riverHash.has(key)) riverHash.set(key, []); riverHash.get(key).push(o); } });
// The mill stands on the outer bank where the river bends: a point on the water, and the way from the bank to the water
export const MILL = (() => { const p = riverPts.filter(p => Math.hypot(p.x + 748, p.z + 424) < 60), o = p.reduce((a, b) => Math.hypot(b.x + 749, b.z + 412) < Math.hypot(a.x + 749, a.z + 412) ? b : a), i = p.indexOf(o), a = p[i - 2], b = p[i + 2], l = Math.hypot(b.x - a.x, b.z - a.z), n = [-(b.z - a.z) / l, (b.x - a.x) / l], s = n[0] > 0 ? 1 : -1, f = [n[0] * s, n[1] * s]; return { rx: o.x, rz: o.z, y: o.y, w: o.w, f, x: o.x - f[0] * 14, z: o.z - f[1] * 14 }; })();
export function freshWater(x, z) {
  for (const [lx, lz, rx, rz, y] of lakes) if (((x - lx) / rx) ** 2 + ((z - lz) / rz) ** 2 < 1.5 && height(x, z) < y) return y;
  let best = 1e9, y = null; const cx = x >> 3, cz = z >> 3;
  for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) for (const p of riverHash.get((cx + i) + ',' + (cz + j)) || []) { const d = Math.hypot(p.x - x, p.z - z); if (d < best && d < p.w * .5 + 1.5) { best = d; y = p.y; } }
  return y !== null && y > .05 && height(x, z) < y ? y : null;
}
export function rng(seed) { let s = seed >>> 0 || 1; return () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t, smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const damp = (a, b, k, dt) => lerp(a, b, 1 - Math.exp(-k * dt));
export const angDiff = (a, b) => Math.atan2(Math.sin(b - a), Math.cos(b - a));
// GLSL shared by everything that sits on the ground
export const groundGLSL = /* glsl */`
uniform sampler2D uHeight;
float hTexel(ivec2 p){ return texelFetch(uHeight, clamp(p, ivec2(0), ivec2(${N - 1})), 0).r; }
float groundH(vec2 w){ vec2 g=(w+${HALF}.)/${CELL}.; if(g.x<0.||g.y<0.||g.x>${N - 1}.||g.y>${N - 1}.) return -40.; ivec2 i=ivec2(floor(g)); vec2 f=fract(g);
 return mix(mix(hTexel(i),hTexel(i+ivec2(1,0)),f.x),mix(hTexel(i+ivec2(0,1)),hTexel(i+ivec2(1,1)),f.x),f.y); }
vec2 groundUV(vec2 w){ return ((w+${HALF}.)/${CELL}.+.5)/${N}.; }`;
