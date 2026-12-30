// Keyboard, mouse and any standard controller feed one set of actions.
export const PADNAME = { use: 'left face button', jump: 'bottom button', attack: 'right trigger', aim: 'left trigger', bag: 'top button', build: 'd-pad up', map: 'select', pause: 'start', sprint: 'left shoulder', next: 'right shoulder', rot: 'right shoulder', back: 'right face button', eat: 'd-pad down' };
const KEY = { use: 'E', jump: 'Space', attack: 'Left click', aim: 'Right click', bag: 'Tab', build: 'B', map: 'M', pause: 'Esc', sprint: 'Shift', next: 'Wheel', rot: 'R', back: 'Q', eat: 'F' };
const MAP = { KeyE: 'use', Space: 'jump', Tab: 'bag', KeyI: 'bag', KeyB: 'build', KeyM: 'map', Escape: 'pause', KeyP: 'pause', ShiftLeft: 'sprint', ShiftRight: 'sprint', KeyR: 'rot', KeyQ: 'back', KeyF: 'eat' };
export class Input {
  constructor(el) {
    this.keys = {}; this.hit = {}; this.down = {}; this.mx = this.my = 0; this.wheel = 0; this.pad = false; this.padPrev = []; this.num = 0; this.move = [0, 0]; this.look = [0, 0]; this.nav = null; this.el = el;
    addEventListener('keydown', e => { if (['Tab', 'Space', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'].includes(e.code)) e.preventDefault(); if (e.repeat) return; this.pad = false; this.keys[e.code] = 1; const a = MAP[e.code]; if (a) { this.hit[a] = 1; this.down[a] = 1; } if (/^Digit[1-7]$/.test(e.code)) this.num = +e.code[5]; const n = { ArrowUp: 'up', ArrowDown: 'down', ArrowLeft: 'left', ArrowRight: 'right' }[e.code]; if (n) this.nav = n; this.any?.(); });
    addEventListener('keyup', e => { this.keys[e.code] = 0; const a = MAP[e.code]; if (a) this.down[a] = 0; });
    el.addEventListener('mousedown', e => { this.pad = false; if (!this.locked()) { if (this.wantLock?.()) { this.lock(); } return; } const a = e.button === 0 ? 'attack' : e.button === 2 ? 'aim' : null; if (a) { this.hit[a] = 1; this.down[a] = 1; } });
    addEventListener('mouseup', e => { if (e.button === 0) this.down.attack = 0; if (e.button === 2) this.down.aim = 0; });
    addEventListener('mousemove', e => { if (this.locked()) { this.mx += Math.max(-200, Math.min(200, e.movementX)); this.my += Math.max(-200, Math.min(200, e.movementY)); this.pad = false; } });
    addEventListener('wheel', e => { this.wheel += Math.sign(e.deltaY); }, { passive: true }); addEventListener('contextmenu', e => e.preventDefault()); addEventListener('blur', () => this.clear());
  }
  locked() { return document.pointerLockElement === this.el; }
  lock() { try { const p = this.el.requestPointerLock(); p?.catch?.(() => { }); } catch { } }
  unlock() { if (this.locked()) document.exitPointerLock(); }
  clear() { this.keys = {}; this.down = {}; this.hit = {}; }
  name(a) { return this.pad ? PADNAME[a] : KEY[a]; }
  poll() {
    const k = this.keys; let x = (k.KeyD || k.ArrowRight ? 1 : 0) - (k.KeyA || k.ArrowLeft ? 1 : 0), y = (k.KeyW || k.ArrowUp ? 1 : 0) - (k.KeyS || k.ArrowDown ? 1 : 0); const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; } this.look = [0, 0];
    let p = null; try { for (const g of navigator.getGamepads?.() || []) if (g && g.connected && g.mapping === 'standard') { p = g; break; } } catch { }
    if (p) { const dz = (a, b) => { const m = Math.hypot(a, b); if (m < .15) return [0, 0]; const s = Math.min(1, (m - .15) / .85) / m; return [a * s, b * s]; }; const L = dz(p.axes[0], p.axes[1]), R = dz(p.axes[2], p.axes[3]); if (Math.hypot(...L) > .5 || Math.hypot(...R) > .5) this.pad = true; if (L[0] || L[1]) { x = L[0]; y = -L[1]; } const m = Math.hypot(...R); this.look = [R[0] * m, R[1] * m];
      const B = { 0: 'jump', 1: 'back', 2: 'use', 3: 'bag', 4: 'sprint', 5: 'next', 6: 'aim', 7: 'attack', 8: 'map', 9: 'pause', 12: 'build', 13: 'eat' }; p.buttons.forEach((b, i) => { const on = b.value > .4 || b.pressed, was = this.padPrev[i]; if (on && !was) { this.pad = true; if (B[i]) { this.hit[B[i]] = 1; this.down[B[i]] = 1; } if (i === 0) this.hit.pick = 1; const n = { 12: 'up', 13: 'down', 14: 'left', 15: 'right' }[i]; if (n) this.nav = n; this.any?.(); } if (!on && was && B[i]) this.down[B[i]] = 0; this.padPrev[i] = on; });
      const st = Math.abs(L[0]) > .6 ? (L[0] > 0 ? 'right' : 'left') : Math.abs(L[1]) > .6 ? (L[1] > 0 ? 'down' : 'up') : null; if (st && st !== this.stick) this.nav = this.nav || st; this.stick = st; this.gp = p; }
    this.move = [x, y];
  }
  end() { this.hit = {}; this.mx = this.my = 0; this.wheel = 0; this.num = 0; this.nav = null; }
  rumble(d, s) { try { this.pad && this.gp?.vibrationActuator?.playEffect('dual-rumble', { duration: d, strongMagnitude: s, weakMagnitude: s * .5 })?.catch?.(() => { }); } catch { } }
}
