// How much this computer can draw: a first guess from its graphics chip, a budget of pixels, and a hand on the tap while you play
export const BUDGET = [1.25e6, 2.2e6, 3.6e6], SHARP = [1.5, 1.5, 1.75]; // pixels in one picture, and the most for each point of the page: low, medium, high
// Chips that share the computer's own memory. Arc cards have a letter and a number; the Arc inside a laptop has not
export const weak = gpu => /swiftshader|llvmpipe|basic render|adreno|mali|powervr/i.test(gpu) || (/intel/i.test(gpu) && !/arc(\(tm\))?\s+(pro\s+)?[ab]\d{2,3}/i.test(gpu)) || (/radeon/i.test(gpu) && /graphics/i.test(gpu) && !/\b(rx|pro|r9|r7)\b/i.test(gpu)) || /vega\s*\d+\s*(mobile|graphics)|radeon(\(tm\))?\s*(graphics|[6-9]\d0m\b)/i.test(gpu);
export const gpuOf = gl => { try { const x = gl.getExtension('WEBGL_debug_renderer_info'); return String(gl.getParameter(x ? x.UNMASKED_RENDERER_WEBGL : gl.RENDERER)); } catch { return ''; } };
export function askGpu() { try { const c = document.createElement('canvas'), gl = c.getContext('webgl2', { powerPreference: 'high-performance' }), g = gpuOf(gl); gl.getExtension('WEBGL_lose_context')?.loseContext(); return g; } catch { return ''; } }
export function tierOf({ want, gpu, patch, touch, learned }) { const W = { low: 0, medium: 1, high: 2 }; if (want in W) return W[want]; let t = weak(gpu) || touch ? 0 : 2; if (patch === 'low') t = 0; else if (patch === 'medium') t = Math.min(t, 1); if (learned && learned.gpu === gpu && learned.t < t) t = learned.t; return t; }
export const ratio = (tier, dpr, w, h) => Math.min(dpr, SHARP[tier], Math.sqrt(BUDGET[tier] / Math.max(1, w * h)));
// Fed once a second with the pictures drawn in it. Slow: fewer pixels first, then less of the world, by turns. Steady again for a while: the pixels come back
export class Tap {
  constructor(lite = 0) { this.k = 1; this.lite = lite; this.bad = this.good = this.wait = 0; this.cap = 1; this.turn = 0; this.top = 60; }
  feed(fps) { this.top = Math.max(this.top * .999, Math.min(fps, 240)); if (this.wait > 0) { this.wait--; if (fps < 46 && this.rose) { this.cap = Math.max(.6, this.k - .08); this.k = this.cap; this.rose = 0; this.hold = 45; this.wait = 2; return true; } return false; } this.rose = 0; this.hold = Math.max(0, (this.hold || 0) - 1); if (!this.hold) this.cap = 1;
    if (fps < 48) { this.good = 0; this.bad += fps < 30 ? 2 : 1; if (this.bad < 2) return false; this.bad = 0; this.wait = 2; const px = this.k > .601; if (px && (this.turn++ % 2 === 0 || this.lite >= 2)) this.k = Math.max(.6, this.k * Math.min(.9, Math.max(.72, Math.sqrt(fps / 56)))); else if (this.lite < 2) this.lite++; else return false; return true; }
    this.bad = 0; if (fps > 56) { if (++this.good >= 8 && this.k < this.cap) { this.good = 5; this.k = Math.min(this.cap, this.k + .06); this.rose = 1; this.wait = 3; return true; } } else this.good = 0; return false; }
}
