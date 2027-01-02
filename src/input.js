// Keyboard, mouse and any standard controller feed one set of actions.
import { TOUCHNAME } from './touch.js';
export const ACTIONS = { fwd: 'Forward / raise sail', back: 'Back / lower sail', left: 'Left', right: 'Right', jump: 'Jump', dodge: 'Dodge', sprint: 'Sprint', crouch: 'Crouch', use: 'Interact', alt: 'Second action / turn piece', move: 'Weapon move', eat: 'Eat', bag: 'Inventory and crafting', wheel: 'Item wheel (hold)', build: 'Build', map: 'Map', journal: 'Journal', team: 'Team (playing together)', ping: 'Point something out to your team', view: 'Change view', pause: 'Pause' };
export const KEYS = { fwd: 'KeyW', back: 'KeyS', left: 'KeyA', right: 'KeyD', jump: 'Space', dodge: 'KeyZ', sprint: 'ShiftLeft', crouch: 'KeyC', use: 'KeyE', alt: 'KeyR', move: 'KeyG', eat: 'KeyF', bag: 'Tab', wheel: 'KeyQ', build: 'KeyB', map: 'KeyM', journal: 'KeyJ', team: 'KeyT', ping: 'KeyX', view: 'KeyV', pause: 'KeyP' };
export const keyName = c => (c || '?').replace(/^Key|^Digit/, '').replace('ShiftLeft', 'Shift').replace('ControlLeft', 'Ctrl').replace(/^Arrow/, '');
// A controller's buttons by the browser's numbers, as they are called on the three common kinds
export const PADS = { use: 2, jump: 0, dodge: 10, attack: 7, cancel: 1, bag: 3, wheel: 5, build: 12, map: 8, pause: 9, sprint: 4, crouch: 11, alt: 6, eat: 13, view: 14, journal: 15 }, PADBTN = { attack: 'Use what you hold', cancel: 'Block or cancel' };
const NAMES = { xbox: ['A', 'B', 'X', 'Y', 'LB', 'RB', 'LT', 'RT', 'View', 'Menu'], play: ['Cross', 'Circle', 'Square', 'Triangle', 'L1', 'R1', 'L2', 'R2', 'Create', 'Options'], nintendo: ['B', 'A', 'Y', 'X', 'L', 'R', 'ZL', 'ZR', 'Minus', 'Plus'] }, REST = ['Left stick click', 'Right stick click', 'D-pad up', 'D-pad down', 'D-pad left', 'D-pad right'], SHAPES = ['\u2715', '\u25cb', '\u25a1', '\u25b3'];
export const padName = (i, kind = 'xbox', mark) => mark && kind === 'play' ? SHAPES[i] : NAMES[kind][i] || REST[i - 10] || 'Button ' + (i + 1);
export class Input {
  constructor(el, set) { this.set = set;
    this.keys = {}; this.hit = {}; this.down = {}; this.mx = this.my = 0; this.wheel = 0; this.pad = false; this.padPrev = []; this.num = 0; this.move = [0, 0]; this.look = [0, 0]; this.nav = null; this.el = el;
    const act = c => Object.keys(ACTIONS).filter(a => set.keys[a] === c);
    addEventListener('keydown', e => { if (this.capture) { e.preventDefault(); const f = this.capture; this.capture = null; f(e.code); return; } if (e.target.tagName === 'SELECT' || (e.target.type === 'text' && e.code !== 'Escape')) return; if (['Tab', 'Space', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'].includes(e.code) && !(this.inMenu?.() && e.code !== 'Tab' && !e.code.startsWith('Arrow'))) e.preventDefault(); if (e.repeat) return; this.pad = false; for (const a of act(e.code)) { this.hit[a] = 1; this.down[a] = 1; } if (e.code === 'Escape') this.hit.esc = 1; if (/^Digit[1-8]$/.test(e.code)) this.num = +e.code[5]; const n = { ArrowUp: 'up', ArrowDown: 'down', ArrowLeft: 'left', ArrowRight: 'right' }[e.code]; if (n) { this.nav = n; this.keys[e.code] = 1; } this.any?.(); });
    addEventListener('keyup', e => { this.keys[e.code] = 0; for (const a of act(e.code)) this.down[a] = 0; });
    el.addEventListener('mousedown', e => { if (this.touch) return; this.pad = false; if (!this.locked()) { if (this.wantLock?.()) { this.lock(); } return; } const a = e.button === 0 ? 'attack' : e.button === 2 ? 'cancel' : null; if (a) { this.hit[a] = 1; this.down[a] = 1; } });
    addEventListener('mouseup', e => { if (e.button === 0) this.down.attack = 0; if (e.button === 2) this.down.cancel = 0; });
    addEventListener('mousemove', e => { if (this.locked()) { this.mx += Math.max(-200, Math.min(200, e.movementX)); this.my += Math.max(-200, Math.min(200, e.movementY)); this.pad = false; } });
    addEventListener('wheel', e => { this.wheel += Math.sign(e.deltaY); }, { passive: true }); addEventListener('contextmenu', e => e.preventDefault()); addEventListener('blur', () => this.clear());
  }
  locked() { return document.pointerLockElement === this.el; }
  lock() { try { const p = this.el.requestPointerLock(); p?.catch?.(() => { }); } catch { } }
  unlock() { if (this.locked()) document.exitPointerLock(); }
  clear() { this.keys = {}; this.down = {}; this.hit = {}; if (this.thumb) this.thumb.x = this.thumb.y = 0; }
  kind() { const d = this.gp?.id || ''; return /054c|sony|dualsense|dualshock|playstation/i.test(d) ? 'play' : /057e|nintendo|joy-con|switch/i.test(d) ? 'nintendo' : 'xbox'; }
  name(a) { return this.touch && this.pad ? TOUCHNAME[a] || a : this.pad ? this.set.pad[a] != null ? padName(this.set.pad[a], this.kind()) : ACTIONS[a] || a : a === 'attack' ? 'Left click' : a === 'cancel' ? 'Right click' : keyName(this.set.keys[a]); }
  poll() {
    const k = this.keys, d = this.down; let x = (d.right || k.ArrowRight ? 1 : 0) - (d.left || k.ArrowLeft ? 1 : 0), y = (d.fwd || k.ArrowUp ? 1 : 0) - (d.back || k.ArrowDown ? 1 : 0); const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; } this.look = [0, 0];
    let p = null; try { for (const g of navigator.getGamepads?.() || []) if (g && g.connected && g.mapping === 'standard') { p = g; break; } } catch { }
    if (!p) this.gp = null; if (p) { this.gp = p; const dz = (a, b) => { const m = Math.hypot(a, b); if (m < .15) return [0, 0]; const s = Math.min(1, (m - .15) / .85) / m; return [a * s, b * s]; }; const L = dz(p.axes[0], p.axes[1]), R = dz(p.axes[2], p.axes[3]); if (Math.hypot(...L) > .5 || Math.hypot(...R) > .5) this.pad = true; if (L[0] || L[1]) { x = L[0]; y = -L[1]; } const m = Math.hypot(...R); this.look = [R[0] * m, R[1] * m];
      const B = {}; for (const a in this.set.pad) if (this.set.pad[a] != null) B[this.set.pad[a]] = a; p.buttons.forEach((b, i) => { const on = b.value > .4 || b.pressed, was = this.padPrev[i]; if (on && !was && this.capturePad) { const f = this.capturePad; this.padPrev[i] = on; f(i); return; } if (on && !was) { this.pad = true; if (B[i]) { this.hit[B[i]] = 1; this.down[B[i]] = 1; } if (i === 0) this.hit.pick = 1; if (i === 1) this.hit.padback = 1; const n = { 12: 'up', 13: 'down', 14: 'left', 15: 'right' }[i]; if (n) this.nav = n; this.any?.(); } if (!on && was && B[i]) this.down[B[i]] = 0; this.padPrev[i] = on; });
      const st = Math.abs(L[0]) > .6 ? (L[0] > 0 ? 'right' : 'left') : Math.abs(L[1]) > .6 ? (L[1] > 0 ? 'down' : 'up') : null; if (st && st !== this.stick) this.nav = this.nav || st; this.stick = st; this.gp = p; if (L[1] < -.6 && !this.sy) this.hit.fwd = 1; if (L[1] > .6 && !this.sy) this.hit.back = 1; this.sy = Math.abs(L[1]) > .6; }
    if (this.touch && this.thumb) { const T = this.thumb; if (T.x || T.y) { x = T.x; y = T.y; } if (T.run !== this.trun) { this.trun = T.run; this.down.sprint = T.run ? 1 : 0; } if (T.y > .6 && !this.ty) this.hit.fwd = 1; if (T.y < -.6 && !this.ty) this.hit.back = 1; this.ty = Math.abs(T.y) > .6; }
    this.move = [x, y];
  }
  end() { this.hit = {}; this.mx = this.my = 0; this.wheel = 0; this.num = 0; this.nav = null; }
  rumble(d, s) { try { this.pad && this.gp?.vibrationActuator?.playEffect('dual-rumble', { duration: d, strongMagnitude: s, weakMagnitude: s * .5 })?.catch?.(() => { }); } catch { } }
}
