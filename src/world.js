// Terrain data: heights and ground cover, sampled by both the CPU (physics) and the GPU (drawing).
import * as THREE from 'three';
import data from './world-data.json';
// The traced data is 1254 x 1254 at 4 m. Heights are refined to 2 m on load, with rock and soil detail added.
export const NB = data.n, CB = data.cell, N = NB * 2, CELL = CB / 2, HALF = NB * CB / 2, SY = data.sy;
export const sites = data.sites, lakes = data.lakes, rivers = data.rivers;
export let H, C1, C2;           // heights (m), cover 1 (forest, rock, sand, snow), cover 2 (autumn, trail, wet, meadow)
export const tex = {};
export async function loadWorld(onProgress) {
  const res = await fetch('./data/world.dat');
  if (!res.ok) throw new Error('world.dat ' + res.status);
  const buf = await new Response(res.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  const nb = NB * NB, h16 = new Int16Array(buf, 0, nb);
  C1 = new Uint8Array(buf, nb * 2, nb * 4); C2 = new Uint8Array(buf, nb * 6, nb * 4);
  H = refine(h16); const n2 = N * N; await new Promise(r => setTimeout(r));
  onProgress?.(0.5);
  const t = (d, f, type, filter, mip, n = N) => { const x = new THREE.DataTexture(d, n, n, f, type); x.magFilter = filter; x.minFilter = mip ? THREE.LinearMipmapLinearFilter : filter; x.generateMipmaps = !!mip; x.anisotropy = mip ? 4 : 1; x.needsUpdate = true; return x; };
  tex.height = t(H, THREE.RedFormat, THREE.FloatType, THREE.NearestFilter);
  const nm = new Uint8Array(n2 * 4);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const i = y * N + x, l = H[y * N + Math.max(0, x - 1)], r = H[y * N + Math.min(N - 1, x + 1)], u = H[Math.max(0, y - 1) * N + x], d = H[Math.min(N - 1, y + 1) * N + x];
    const nx = (l - r) / 4, nz = (u - d) / 4, q = 1 / Math.sqrt(nx * nx + nz * nz + 1), lap = (l + r + u + d) / 4 - H[i];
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
export function height(x, z) {
  let u = (x + HALF) / CELL, v = (z + HALF) / CELL;
  if (u < 0 || v < 0 || u >= N - 1 || v >= N - 1) return -40;
  const i = u | 0, j = v | 0; u -= i; v -= j; const k = j * N + i;
  return (H[k] * (1 - u) + H[k + 1] * u) * (1 - v) + (H[k + N] * (1 - u) + H[k + N + 1] * u) * v;
}
export function slopeAt(x, z, out) { const e = 1.2, gx = (height(x + e, z) - height(x - e, z)) / (2 * e), gz = (height(x, z + e) - height(x, z - e)) / (2 * e); if (out) { out.x = gx; out.z = gz; } return Math.hypot(gx, gz); }
export function cover(set, ch, x, z) { const i = Math.round((x + HALF) / CB), j = Math.round((z + HALF) / CB); if (i < 0 || j < 0 || i >= NB || j >= NB) return 0; return set[(j * NB + i) * 4 + ch] / 255; }
// Fresh water surface height at a point, or null
const riverHash = new Map();
export const riverPts = [];
for (const r of rivers) r.p.forEach((p, i) => { const q = r.p[i + 1]; if (!q) return; const L = Math.hypot(q[0] - p[0], q[1] - p[1]), k = Math.max(1, Math.ceil(L / 2)); for (let s = 0; s < k; s++) { const t = s / k, o = { x: p[0] + (q[0] - p[0]) * t, z: p[1] + (q[1] - p[1]) * t, y: p[2] + (q[2] - p[2]) * t, w: r.w }; riverPts.push(o); const key = (o.x >> 3) + ',' + (o.z >> 3); if (!riverHash.has(key)) riverHash.set(key, []); riverHash.get(key).push(o); } });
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
