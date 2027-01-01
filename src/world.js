// Terrain data: heights and ground cover, sampled by both the CPU (physics) and the GPU (drawing).
import * as THREE from 'three';
import ROADS from './roads.json';
import data from './world-data.json'; import run from './rivers.json'; import { PADS } from './pads.js';
// The traced data is 1254 x 1254 at 4 m. Heights are refined to 2 m on load, with rock and soil detail added.
export const NB = data.n, CB = data.cell, N = NB * 2, CELL = CB / 2, HALF = NB * CB / 2, SY = data.sy;
export const sites = { ...data.sites, home: [-790, 590], hof: [-848, -1100], farm: [-1048, -48], summit: [1452, -1556], marsh: [1392, -160] }, lakes = run.lakes, rivers = run.rivers;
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
  H = refine(h16); reshape(); wooded(); const n2 = N * N; await new Promise(r => setTimeout(r));
  onProgress?.(0.5);
  const t = (d, f, type, filter, mip, n = N) => { const x = new THREE.DataTexture(d, n, n, f, type); x.magFilter = filter; x.minFilter = mip ? THREE.LinearMipmapLinearFilter : filter; x.generateMipmaps = !!mip; x.anisotropy = 1; x.needsUpdate = true; return x; };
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
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const o = j * N + i, y = h[o]; if (y < 1.5 && y > -1.5) continue; const c = ((j >> 1) * NB + (i >> 1)) * 4, rock = C1[c + 1] / 255, calm = 1 - Math.min(1, (C2[c + 1] + C2[c + 2]) / 160); if (calm <= 0) continue; h[o] += (noise(i * .37, j * .37) * 1.5 + noise(i * .83 + 9, j * .83) * .7) * (rock * (y > 55 ? .95 : .4) + .05) * calm * Math.min(1, (Math.abs(y) - 1.5) / 3); }
  return h;
}
// Worn paths, 1.2 m to a dot: stamped once the sites are laid out, read by the ground, the grass and the plants
export const PN = 4096, PATH = new Uint8Array(PN * PN), PC = NB * CB / PN;
export function wear(x, z, r, v = 1) { const u = (x + HALF) / PC, w = (z + HALF) / PC, R = Math.ceil(r / PC) + 1; for (let j = Math.max(0, w - R | 0); j <= Math.min(PN - 1, w + R); j++) for (let i = Math.max(0, u - R | 0); i <= Math.min(PN - 1, u + R); i++) { const d = Math.hypot(i + .5 - u, j + .5 - w) * PC / r, a = v * 255 * Math.min(1, Math.max(0, (1.25 - d) / .6)); if (a > PATH[j * PN + i]) PATH[j * PN + i] = a; } }
export const pathAt = (x, z) => { const i = (x + HALF) / PC | 0, j = (z + HALF) / PC | 0; return i < 0 || j < 0 || i >= PN || j >= PN ? 0 : PATH[j * PN + i] / 255; };
// ---- caves. The land is a height map and can't hold a hollow, so each is cut as a trench, lined with a rock tunnel, and the old
// hillside is laid back over it (src/caves.js). x, z is the mouth, a the way in, L how deep; w half the width, t the headroom, f the floor
// The court at King's Seat: ground raised to one level behind stone walls, with a broad ramp up the front. r right and f ahead of the town's middle
export const COURT = { x: 964, z: -1156, r0: -38, r1: 26, f0: 46, f1: 92, q0: -12, q1: 0, g0: 30, y: 16.4, foot: 12.4 };
export const courtY = f => COURT.foot + (COURT.y - COURT.foot) * clamp((f - COURT.g0) / (COURT.f0 - COURT.g0));
function court() { const C = COURT, I = v => Math.round((v + HALF) / CELL); for (let j = I(C.z - C.f1); j <= I(C.z - C.g0 + 8); j++) for (let i = I(C.x - C.r1); i <= I(C.x - C.r0); i++) { const r = C.x - (i * CELL - HALF), f = C.z - (j * CELL - HALF), o = j * N + i; if (f >= C.f0) H[o] = C.y; else if (r >= C.q0 && r <= C.q1) H[o] = f >= C.g0 ? courtY(f) : lerp(C.foot, H[o], (C.g0 - f) / 8); } }
function footings() { const A = new Map(); for (const [x0, z0, hw, hd, yaw, y] of PADS) { const E = 8, R = Math.hypot(hw, hd) + E, s = Math.sin(yaw), c = Math.cos(yaw), I = v => Math.round((v + HALF) / CELL); for (let j = I(z0 - R); j <= I(z0 + R); j++) for (let i = I(x0 - R); i <= I(x0 + R); i++) { const dx = i * CELL - HALF - x0, dz = j * CELL - HALF - z0, a = Math.abs(dx * c - dz * s) - hw, b = Math.abs(dx * s + dz * c) - hd, q = Math.hypot(Math.max(0, a), Math.max(0, b)); if (q >= E) continue; const t = q / E, v = 1 - t * t * (3 - 2 * t), o = j * N + i, k = v ** 4 / (1.002 - v), m = A.get(o); if (m) { m[0] += k; m[1] += k * y; m[2] = Math.max(m[2], v); } else A.set(o, [k, k * y, v]); } } for (const [o, [k, y, v]] of A) H[o] += (y / k - H[o]) * v; } // neighbours share the ground between them
const ease = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const CAVES = [
  { id: 'NH04', x: 420, z: -2110, a: 2.094, L0: 28, L: 50, bend: 3, w: d => 1.5 + 2.6 * ease(15, 19.5, d) - 1.2 * ease(25, 28, d) - 1.3 * ease(27.6, 29.5, d) + 2.9 * ease(36, 41, d) - 1.5 * ease(47, 50, d), t: d => 2.75 + 1.3 * ease(15, 20, d) - 1.5 * ease(27.6, 29.5, d) + 2 * ease(36, 41, d) },
  { id: 'CV01', x: 1432, z: -388, a: 3.1416, L0: 15, L: 30, bend: -1.2, w: d => 2.1 + 1.7 * ease(2, 7, d) - 1.6 * ease(11, 15, d) - .7 * ease(15, 17, d) + 2.3 * ease(20, 24, d) - 1.3 * ease(27.5, 30, d), t: d => 2.7 + .7 * ease(3, 8, d) - .9 * ease(15, 17, d) + .7 * ease(20, 24, d) },
  { id: 'CV02', x: 298, z: -316, a: 1.5708, L0: 27, L: 46, bend: 2, sea: 1, w: d => 4 + 1.4 * ease(8, 15, d) - 2 * ease(22, 27, d) - 1.7 * ease(27, 29, d) + 2.7 * ease(34, 39, d) - 1.5 * ease(43, 46, d), f: d => -2.3 + 3.5 * ease(10.5, 16.5, d), t: d => 6.6 - 2.6 * ease(10, 17, d) - 1.4 * ease(27, 29, d) + 1.4 * ease(34, 39, d) },
  // three that no map shows: beside the great falls, and in two cliffs of the far north
  { id: 'CV03', hid: 1, x: 184, z: -1268, a: 2.5, L: 26, bend: 1.5, sea: 1, w: d => 1.9 + 2.6 * ease(11, 16, d) - 1.5 * ease(23, 26, d), f: d => -2 + 3.2 * ease(6, 11, d), t: d => 3.6 - .9 * ease(6, 11, d) + 1.7 * ease(12, 17, d) },
  { id: 'CV04', hid: 1, x: 1168, z: -2060, a: 4.712, L: 25, bend: 1.5, w: d => 1.5 + 2.6 * ease(11, 16, d) - 1.5 * ease(22, 25, d), t: d => 2.6 + 1.7 * ease(11, 16, d) },
  { id: 'CV05', hid: 1, x: -1496, z: -2036, a: 1.571, L: 25, bend: -1.5, w: d => 1.5 + 3 * ease(9.5, 13, d) - 1.5 * ease(22.5, 25, d), t: d => 2.6 + 1.5 * ease(9.5, 13, d) }];
export const caveAt = (c, d, r) => { const o = c.bend * (d / (c.L0 || c.L)) ** 2 + r, s = Math.sin(c.a), k = Math.cos(c.a); return [c.x + s * d + k * o, c.z + k * d - s * o]; };
export const inCave = (c, x, z) => { const s = Math.sin(c.a), k = Math.cos(c.a), dx = x - c.x, dz = z - c.z, d = dx * s + dz * k; return [d, dx * k - dz * s - c.bend * (d / (c.L0 || c.L)) ** 2]; };
export const floorOf = (c, d) => c.f ? c.f(clamp(d, 0, c.L)) : c.y + clamp(d, 0, c.L) * .02;
export function height0(x, z) { for (const c of CAVES) { const u = (x + HALF) / CELL - c.i0, v = (z + HALF) / CELL - c.j0, i = u | 0, j = v | 0, n = c.n; if (u < 0 || v < 0 || i >= n - 1 || j >= n - 1) continue; const a = u - i, b = v - j, k = j * n + i, O = c.old; return (O[k] * (1 - a) + O[k + 1] * a) * (1 - b) + (O[k + n] * (1 - a) + O[k + n + 1] * a) * b; } return height(x, z); }
function dig() { for (const c of CAVES) { const m = caveAt(c, c.L / 2, 0), n = c.n = Math.ceil((c.L + 26) / CELL), i0 = c.i0 = Math.round((m[0] + HALF) / CELL) - (n >> 1), j0 = c.j0 = Math.round((m[1] + HALF) / CELL) - (n >> 1); c.y = height(c.x, c.z); c.old = new Float32Array(n * n); for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) c.old[j * n + i] = H[(j + j0) * N + i + i0]; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const [d, r] = inCave(c, (i + i0) * CELL - HALF, (j + j0) * CELL - HALF), e = Math.abs(r) - c.w(clamp(d, 0, c.L)) - (d < 3 ? .9 : 3.1); if (d < (c.sea ? -9 : -2.5) || d > c.L + 4 || e > 0) continue; const o = (j + j0) * N + i + i0; H[o] = Math.min(H[o], floorOf(c, d)); if (c.sea && d < 14) { const X = Math.round(((i + i0) * CELL) / CB), Z = Math.round(((j + j0) * CELL) / CB); C2[(Z * NB + X) * 4 + 2] = 0; } } // where the hill first stands high enough to walk under
    for (c.d0 = 0; c.d0 < 12; c.d0 += .25) { const f = floorOf(c, c.d0) + c.t(c.d0) + .5; if ([-1, 0, 1].every(s => height0(...caveAt(c, c.d0, s * c.w(c.d0) * .8)) > f)) break; } } }
const SLOPES = [[-800, -340, -1860, -1330, .8, [[-611, -1420, 26], [-540, -1700, 26]]], [20, 340, -1340, -1000, .8, [[171, -1230, 30], [140, -1200, 14]]], [420, 800, -1680, -1380, .8, [[655, -1490, 24]]]];
// The plain behind the landing was bare for 200 m. Woods with glades stand there now, kept off the roads, the shore and the places people live
function wooded() {
  const n = (x, z, s, k) => { const X = x / s, Z = z / s, i = Math.floor(X), j = Math.floor(Z), u = X - i, v = Z - j, h = (a, b) => { const q = Math.sin(a * 127.1 + b * 311.7 + k * 74.7) * 43758.5453; return q - Math.floor(q); }, U = u * u * (3 - 2 * u), V = v * v * (3 - 2 * v); return (h(i, j) * (1 - U) + h(i + 1, j) * U) * (1 - V) + (h(i, j + 1) * (1 - U) + h(i + 1, j + 1) * U) * V; };
  const R = ROADS.roads.flatMap(P => P.slice(1).map((b, i) => [P[i], b])).filter(([a, b]) => Math.min(a[0], b[0]) < -330 && Math.max(a[0], b[0]) > -960 && Math.max(a[1], b[1]) > 330), road = (x, z) => { let d = 99; for (const [a, b] of R) { const ux = b[0] - a[0], uz = b[1] - a[1], t = clamp(((x - a[0]) * ux + (z - a[1]) * uz) / (ux * ux + uz * uz)); d = Math.min(d, Math.hypot(x - a[0] - ux * t, z - a[1] - uz * t)); } return d; };
  // thinner woods on the bare slopes of the upper fjord: [x0, x1, z0, z1, how much, places kept open]
  for (const [x0, x1, z0, z1, much, open] of SLOPES) for (let j = Math.round((z0 + HALF) / CB); j <= (z1 + HALF) / CB; j++) for (let i = Math.round((x0 + HALF) / CB); i <= (x1 + HALF) / CB; i++) { const x = i * CB - HALF, z = j * CB - HALF, h = height(x, z), o = (j * NB + i) * 4; if (h < 2.2 || h > 120 || C2[o + 1] > 50 || C2[o + 2] > 50 || C1[o + 3] > 90) continue; const rk = C1[o + 1] / 255, edge = smooth(2.2, 4, h) * smooth(1.05, .7, slopeAt(x, z)) * smooth(0, 50, Math.min(x - x0, x1 - x, z - z0, z1 - z)) * open.reduce((m, [a, b, r]) => m * smooth(r, r + 16, Math.hypot(x - a, z - b)), 1), f = smooth(.44, .66, n(x, z, 52, 3) * .62 + n(x, z, 19, 4) * .38) * edge * much * (1 - rk * .55); C1[o] = Math.max(C1[o], f * 255); }
  for (let j = Math.floor((HALF + 380) / CB); j * CB < HALF + 760; j++) for (let i = Math.floor((HALF - 930) / CB); i * CB < HALF - 380; i++) { const x = i * CB - HALF, z = j * CB - HALF; if (x < -930 || x > -380 || z < 380 || z > 760) continue; const h = height(x, z); if (h < 2.4 || h > 60) continue; const o = (j * NB + i) * 4, sand = C1[o + 2] / 255; if (C1[o + 1] > 120 || C2[o + 1] > 50 || C2[o + 2] > 50) continue;
    const near = Math.hypot(x + 616, z - 678), camp = Math.hypot(x + 724, z - 692), edge = smooth(2.4, 3.6, h) * smooth(5, 13, road(x, z)) * smooth(13, 30, Math.hypot(x + 616, z - 660)) * smooth(16, 30, camp) * smooth(0, 60, Math.min(x + 930, -380 - x, z - 380)); if (edge <= 0) continue; const v = n(x, z, 44, 1) * .65 + n(x, z, 17, 2) * .35, f = smooth(.36, .6, v + (near < 95 ? .12 : 0)) * edge * .82 * (1 - sand * .55); C1[o] = Math.max(C1[o], f * 255); if (f > .2) C1[o + 2] = sand * (1 - f) * 255; }
}
// Where a river stood above the land beside it, the hill is built up to hold it: a bank a little over the water, falling away to the old ground. Behind a fall the bed is filled too, so the water comes over a lip of rock
function banks() {
  const mask = new Uint8Array(N * N), I = v => Math.round((v + HALF) / CELL), S = [], noise = (x, z) => Math.sin(x * .071 + Math.sin(z * .053) * 2) * .5 + Math.sin(z * .117 - x * .043) * .5, wet = (x, z) => lakes.some(l => ((x - l[0]) / (l[2] * 1.15)) ** 2 + ((z - l[1]) / (l[3] * 1.15)) ** 2 < 1);
  for (const r of rivers) { const fallAt = r.p.findLastIndex((p, i) => i && r.p[i - 1][2] - p[2] > 6 && r.p[i - 1][2] - p[2] > .5 * Math.hypot(p[0] - r.p[i - 1][0], p[1] - r.p[i - 1][1])); for (let i = 1; i < r.p.length; i++) { const a = r.p[i - 1], b = r.p[i], l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.ceil(l / 3)); for (let k = 0; k < n; k++) { const t = k / n, x = a[0] + (b[0] - a[0]) * t, z = a[1] + (b[1] - a[1]) * t, y = a[2] + (b[2] - a[2]) * t, hw = r.w / 2, e = hw + 1.2; for (let j = I(z - e); j <= I(z + e); j++) for (let q = I(x - e); q <= I(x + e); q++) { const dx = q * CELL - HALF - x, dz = j * CELL - HALF - z; if (dx * dx + dz * dz < e * e) { const o = j * N + q; mask[o] = 1; if (r !== rivers[1] && fallAt > 0 && i < fallAt && H[o] < y - 2.4) H[o] = y - 2.4 - Math.abs(noise(x, z)) * .4; } }
        if (r === rivers[1] || y < .5 || (b[2] < a[2] - l * .5)) continue; const nx = -(b[1] - a[1]) / (l || 1), nz = (b[0] - a[0]) / (l || 1); for (const s of [-1, 1]) { let held = 0, low = 1e9; for (let q = hw; q < hw + 9; q += 1.5) { const h = height(x + nx * q * s, z + nz * q * s); low = Math.min(low, h); if (h > y - .1) held = 1; } if (!held && low < y - .8 && !wet(x + nx * (hw + 7) * s, z + nz * (hw + 7) * s)) S.push([x, z, y, hw, nx * s, nz * s, fallAt > 0]); } } } }
  const up = new Map(); for (const [x, z, y, hw, nx, nz, sheer] of S) { const top = y + .7 + noise(x * 1.7, z * 1.7) * .5, R = hw + 64; for (let j = I(z - R); j <= I(z + R); j++) for (let q = I(x - R); q <= I(x + R); q++) { const o = j * N + q; if (mask[o]) continue; const X = q * CELL - HALF, Z = j * CELL - HALF, dx = X - x, dz = Z - z; const out = dx * nx + dz * nz; if (out < -2 || Math.abs(dz * nx - dx * nz) > 4 + out * .16 || (sheer && H[o] < -.3)) continue; const d = Math.sqrt(dx * dx + dz * dz) - hw - 3.5; if (top - Math.max(0, d) * .36 < H[o]) continue; const g = .5 + noise(X, Z) * .14, t = top - Math.max(0, d) * g - Math.max(0, d - 14) * .12; if (t > H[o] && t > (up.get(o) ?? -99) && !wet(X, Z)) up.set(o, t); } }
  // the bank begins at the waterline beside it and climbs from there, so it never stands over the river like a wall
  const near = new Map(); if (up.size) for (const r of rivers) { if (r === rivers[1]) continue; for (let i = 1; i < r.p.length; i++) { const a = r.p[i - 1], b = r.p[i], l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.ceil(l / 4)); for (let k = 0; k < n; k++) { const t = k / n, x = a[0] + (b[0] - a[0]) * t, z = a[1] + (b[1] - a[1]) * t, y = a[2] + (b[2] - a[2]) * t, R = r.w / 2 + 26; if (!up.has(I(z + R * .6) * N + I(x)) && !up.has(I(z - R * .6) * N + I(x)) && !up.has(I(z) * N + I(x + R * .6)) && !up.has(I(z) * N + I(x - R * .6))) continue; for (let j = I(z - R); j <= I(z + R); j++) for (let q = I(x - R); q <= I(x + R); q++) { const o = j * N + q; if (!up.has(o)) continue; const d = Math.hypot(q * CELL - HALF - x, j * CELL - HALF - z) - r.w / 2, e = near.get(o); if (!e || d < e[0]) near.set(o, [d, y]); } } } }
  for (const [o, t] of up) { const e = near.get(o), x = (o % N) * CELL - HALF, z = Math.floor(o / N) * CELL - HALF, lim = e ? e[1] + .35 + Math.max(0, e[0] - 2) * (.62 + noise(x * 2.1, z * 2.1) * .26) : 1e9; H[o] = Math.max(H[o], Math.min(t, lim)); } return up.size;
}
function reshape() { banks();
  const each = (x0, x1, z0, z1, f) => { const I = v => Math.round((v + HALF) / CELL); for (let j = I(z0); j <= I(z1); j++) for (let i = I(x0); i <= I(x1); i++) { const o = j * N + i; H[o] = f(i * CELL - HALF, j * CELL - HALF, H[o]); } };
  // walls that lean and break into ledges, a deep pool under the falls, and one gentle shore on the west side to land on
  const L = INLET.line, [px, pz, pr] = INLET.pool, rough = (x, z, s, k) => { const X = x / s, Z = z / s, i = Math.floor(X), j = Math.floor(Z), u = X - i, v = Z - j, g = (a, b) => { const q = Math.sin(a * 127.1 + b * 311.7 + k * 74.7) * 43758.5453; return q - Math.floor(q); }, U = u * u * (3 - 2 * u), V = v * v * (3 - 2 * v); return (g(i, j) * (1 - U) + g(i + 1, j) * U) * (1 - V) + (g(i, j + 1) * (1 - U) + g(i + 1, j + 1) * U) * V; };
  each(60, 290, -1300, -990, (x, z, h) => { let d = 1e9; for (let i = 1; i < L.length; i++) { const a = L[i - 1], b = L[i], ux = b[0] - a[0], uz = b[1] - a[1], t = clamp(((x - a[0]) * ux + (z - a[1]) * uz) / (ux * ux + uz * uz)); d = Math.min(d, Math.hypot(x - a[0] - ux * t, z - a[1] - uz * t) - 13); } d = Math.min(d, Math.hypot(x - px, z - pz) - pr); const back = smooth(-1250, -1266, z), e = d + (.6 - rough(x, z, 19, 3) * 5.5 - rough(x, z, 7, 4) * 1.8) * (1 - back * .8); if (e < 0) return Math.min(h, -4 - clamp(-e / 9) * 4);
    const up = e * (2.1 + back * 5 + rough(x, z, 26, 5) * 1.1), cliff = -4 + up + Math.sin(up * .55 + rough(x, z, 31, 6) * 6) * 1.1 * (1 - back) - Math.max(0, up - 16) * .28 * (1 - back), W = smooth(176, 158, x) * smooth(-1246, -1216, z) * (1 - smooth(-1180, -1138, z)), shelf = -4 + Math.min(e, 4) * 1.25 + Math.max(0, e - 4) * (.3 + rough(x, z, 15, 7) * .12); return e > 34 && W < .01 ? h : Math.min(h, lerp(cliff, shelf, W)); });
  for (let j = Math.floor((HALF - 1274) / CB); j * CB < HALF - 990; j++) for (let i = Math.floor((HALF + 60) / CB); i * CB < HALF + 290; i++) { const x = i * CB - HALF, z = j * CB - HALF; if (x > 60 && z > -1274) { const o = (j * NB + i) * 4; if (height(x, z) < .4) C2[o + 2] = 0; } } // the old river bed: the sea stands here now
  // a level yard by the mill stream, just above the water
  const q = MILL; each(q.x - 34, q.x + 34, q.z - 34, q.z + 34, (x, z, h) => { let dr = 1e9; for (const p of riverPts) if (Math.abs(p.x - x) < 16 && Math.abs(p.z - z) < 16) dr = Math.min(dr, Math.hypot(p.x - x, p.z - z) - p.w / 2); if (dr < 5) return h; const d = Math.hypot(x - q.x, z - q.z), t = q.y + .55 + clamp((dr - 1.2) / 14) * .8; return lerp(t, h, smooth(17, 33, d)); }); footings(); court(); dig();
}
export function height(x, z) {
  let u = (x + HALF) / CELL, v = (z + HALF) / CELL;
  if (u < 0 || v < 0 || u >= N - 1 || v >= N - 1) return -40;
  const i = u | 0, j = v | 0; u -= i; v -= j; const k = j * N + i;
  return (H[k] * (1 - u) + H[k + 1] * u) * (1 - v) + (H[k + N] * (1 - u) + H[k + N + 1] * u) * v;
}
export function slopeAt(x, z, out) { const e = 1.2, gx = (height(x + e, z) - height(x - e, z)) / (2 * e), gz = (height(x, z + e) - height(x, z - e)) / (2 * e); if (out) { out.x = gx; out.z = gz; } return Math.hypot(gx, gz); }
export function cover(set, ch, x, z) { const i = Math.round((x + HALF) / CB), j = Math.round((z + HALF) / CB); if (i < 0 || j < 0 || i >= NB || j >= NB) return 0; return set[(j * NB + i) * 4 + ch] / 255; }
// The land is shaped by tools/shape.py and the rivers laid by tools/rivers.py. These are the ones boats can use, head to mouth, as [x, z, height of the water]
export const NAV = run.nav.filter(Boolean);
// Fresh water surface height at a point, or null
const riverHash = new Map();
export const riverPts = [];
for (const r of rivers) r.p.forEach((p, i) => { const q = r.p[i + 1]; if (!q) return; const L = Math.hypot(q[0] - p[0], q[1] - p[1]), k = Math.max(1, Math.ceil(L / 2)); for (let s = 0; s < k; s++) { const t = s / k, o = { x: p[0] + (q[0] - p[0]) * t, z: p[1] + (q[1] - p[1]) * t, y: p[2] + (q[2] - p[2]) * t, w: r.w }; riverPts.push(o); const key = (o.x >> 3) + ',' + (o.z >> 3); if (!riverHash.has(key)) riverHash.set(key, []); riverHash.get(key).push(o); } });
// The mill stands on the outer bank where the river bends: a point on the water, and the way from the bank to the water
export const MILL = (() => { const p = riverPts.filter(p => Math.hypot(p.x + 692, p.z + 228) < 60), o = p.reduce((a, b) => Math.hypot(b.x + 692, b.z + 220) < Math.hypot(a.x + 692, a.z + 220) ? b : a), i = p.indexOf(o), a = p[i - 2], b = p[i + 2], l = Math.hypot(b.x - a.x, b.z - a.z), n = [-(b.z - a.z) / l, (b.x - a.x) / l], s = n[0] > 0 ? 1 : -1, f = [n[0] * s, n[1] * s]; return { rx: o.x, rz: o.z, y: o.y, w: o.w, f, x: o.x - f[0] * (o.w / 2 + 15), z: o.z - f[1] * (o.w / 2 + 15) }; })();
// Height of the water a boat floats on: 0 at sea, more up a river or on a lake. Also right at the banks, where a hull reaches over them
const damp64 = new Set(); for (const p of riverPts) for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) damp64.add(((p.x + i * 24) >> 6) + ',' + ((p.z + j * 24) >> 6));
export function level(x, z) {
  for (const [lx, lz, rx, rz, y] of lakes) if (((x - lx) / rx) ** 2 + ((z - lz) / rz) ** 2 < 1.35) return y;
  if (!damp64.has((x >> 6) + ',' + (z >> 6))) return 0; let best = 1e9, y = 0; const cx = x >> 3, cz = z >> 3;
  for (let i = -3; i <= 3; i++) for (let j = -3; j <= 3; j++) for (const p of riverHash.get((cx + i) + ',' + (cz + j)) || []) { const d = (p.x - x) ** 2 + (p.z - z) ** 2; if (d < best && d < (p.w * .5 + 14) ** 2 && p.w > 17) { best = d; y = p.y; } }
  return Math.max(0, y);
}
export function freshWater(x, z) {
  for (const [lx, lz, rx, rz, y] of lakes) if (((x - lx) / rx) ** 2 + ((z - lz) / rz) ** 2 < 1.5 && height(x, z) < y) return y;
  let best = 1e9, y = null; const cx = x >> 3, cz = z >> 3;
  for (let i = -2; i <= 2; i++) for (let j = -2; j <= 2; j++) for (const p of riverHash.get((cx + i) + ',' + (cz + j)) || []) { const d = Math.hypot(p.x - x, p.z - z); if (d < best && d < p.w * .5 + 5) { best = d; y = p.y; } }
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
