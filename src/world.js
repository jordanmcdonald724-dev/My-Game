// Terrain data: heights and ground cover, sampled by both the CPU (physics) and the GPU (drawing).
import * as THREE from 'three';
import data from './world-data.json';
export const N = data.n, CELL = data.cell, HALF = 1254;
export const sites = data.sites, lakes = data.lakes, rivers = data.rivers;
export let H, C1, C2;           // heights (m), cover 1 (forest, rock, sand, snow), cover 2 (autumn, trail, wet, meadow)
export const tex = {};
export async function loadWorld(onProgress) {
  const res = await fetch('./data/world.dat');
  if (!res.ok) throw new Error('world.dat ' + res.status);
  const buf = await new Response(res.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  const n2 = N * N, h16 = new Int16Array(buf, 0, n2);
  H = new Float32Array(n2); for (let i = 0; i < n2; i++) H[i] = h16[i] / 100;
  C1 = new Uint8Array(buf, n2 * 2, n2 * 4); C2 = new Uint8Array(buf, n2 * 6, n2 * 4);
  onProgress?.(0.5);
  const t = (d, f, type, filter, mip) => { const x = new THREE.DataTexture(d, N, N, f, type); x.magFilter = filter; x.minFilter = mip ? THREE.LinearMipmapLinearFilter : filter; x.generateMipmaps = !!mip; x.anisotropy = mip ? 4 : 1; x.needsUpdate = true; return x; };
  tex.height = t(H, THREE.RedFormat, THREE.FloatType, THREE.NearestFilter);
  const nm = new Uint8Array(n2 * 4);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const i = y * N + x, l = H[y * N + Math.max(0, x - 1)], r = H[y * N + Math.min(N - 1, x + 1)], u = H[Math.max(0, y - 1) * N + x], d = H[Math.min(N - 1, y + 1) * N + x];
    const nx = (l - r) / 4, nz = (u - d) / 4, q = 1 / Math.sqrt(nx * nx + nz * nz + 1), lap = (l + r + u + d) / 4 - H[i];
    nm[i * 4] = (nx * q * .5 + .5) * 255; nm[i * 4 + 1] = (nz * q * .5 + .5) * 255;
    nm[i * 4 + 2] = Math.sqrt(Math.min(25, Math.max(0, -H[i])) / 25) * 255; // sea depth, fine near the shore
    nm[i * 4 + 3] = Math.min(255, Math.max(0, 205 - lap * 90));             // hollows are darker
  }
  tex.normal = t(nm, THREE.RGBAFormat, THREE.UnsignedByteType, THREE.LinearFilter, true);
  tex.cover1 = t(new Uint8Array(C1), THREE.RGBAFormat, THREE.UnsignedByteType, THREE.LinearFilter, true);
  tex.cover2 = t(new Uint8Array(C2), THREE.RGBAFormat, THREE.UnsignedByteType, THREE.LinearFilter, true);
  onProgress?.(1);
}
export function height(x, z) {
  let u = (x + HALF) / CELL, v = (z + HALF) / CELL;
  if (u < 0 || v < 0 || u >= N - 1 || v >= N - 1) return -40;
  const i = u | 0, j = v | 0; u -= i; v -= j; const k = j * N + i;
  return (H[k] * (1 - u) + H[k + 1] * u) * (1 - v) + (H[k + N] * (1 - u) + H[k + N + 1] * u) * v;
}
export function slopeAt(x, z, out) { const e = 1.2, gx = (height(x + e, z) - height(x - e, z)) / (2 * e), gz = (height(x, z + e) - height(x, z - e)) / (2 * e); if (out) { out.x = gx; out.z = gz; } return Math.hypot(gx, gz); }
export function cover(set, ch, x, z) { const i = Math.round((x + HALF) / CELL), j = Math.round((z + HALF) / CELL); if (i < 0 || j < 0 || i >= N || j >= N) return 0; return set[(j * N + i) * 4 + ch] / 255; }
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
