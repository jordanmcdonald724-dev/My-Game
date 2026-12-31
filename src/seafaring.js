// Life aboard: wind in the sail, a hull that takes damage but never sinks, mooring posts, the berth and the fire box.
import { height, clamp, lerp } from './world.js'; import { TUNE, ITEMS } from './data.js'; import * as Inv from './inventory.js';
export const MEND = { faering: { cost: { wood: 4, rope: 1 }, n: 25 }, longship: { cost: { planks: 4, resin: 1, nails: 5 }, n: 25 } };
export const WINDS = ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'], from8 = a => WINDS[Math.round((((Math.PI - a) / 6.28319 % 1) + 1) % 1 * 8) % 8];
// How much of a full wind the sail holds: best with it behind or across, about half when it is on the bow
export const drive = (yaw, wind) => { const c = Math.cos(yaw - wind); return c > -.2 ? lerp(.92, 1.12, clamp((c + .2) / .9)) : lerp(.92, .5, clamp((-.2 - c) / .7)); };
export const Seafaring = Base => class extends Base {
  moorAt(b) { let best = null, bd = b.S.L > 12 ? 24 : 15; for (const m of this.moorings) { const d = Math.hypot(m[0] - b.x, m[1] - b.z); if (d < bd) { bd = d; best = m; } } if (!best) for (const q of this.pieces.values()) if (q.k === 'dock' && Math.hypot(q.x - b.x, q.z - b.z) < bd) return [q.x, q.z]; return best; }
  shipSays(b) { if (this.net) this.net.send({ k: 'ship', id: b.id, h: Math.round(b.hp), m: b.moored ? 1 : 0 }); }
  moor(b) { if (b.moored) { b.moored = false; this.audio.play('cloth', .6); this.ui.toast('Cast off'); this.shipSays(b); return; } if (Math.abs(b.v) > 1.5) return this.ui.toast('Slow down before you moor', 'no'); if (!this.moorAt(b)) return this.ui.toast('There is nothing to tie up to here. Look for a jetty or a mooring post', 'no'); b.moored = true; b.gear = 0; b.v = 0; this.audio.play('creak', .7); this.ui.toast('Moored. She will be safe here'); this.shipSays(b); }
  knock(b, v) { if (v < 3.2) return; const n = Math.round((v - 2.6) * (b.kind === 'longship' ? 3 : 4.5)), was = b.hp; b.hp = Math.max(0, b.hp - n); if (b.hp !== was) this.shipSays(b); if (was > 0 && b.hp <= 0) this.ui.toast('The hull is badly holed. She floats, but only just. Mend her ashore', 'big no'); else if (was > 60 && b.hp <= 60) this.ui.toast('Planks are sprung. Mend the hull ashore', 'big no'); }
  mendable(b) { const M = MEND[b.kind], ok = Inv.canAfford(this.inv, M.cost); if (b.hp >= 100) return 'the hull is sound'; if (!b.moored && !b.grounded && Math.abs(b.v) > .3) return 'stop first'; if (!b.moored && b.shoal(b.x, b.z, b.yaw) < -2.4 && !this.moorAt(b)) return 'bring her to the shore or a mooring'; return ok ? '' : 'needs ' + Object.entries(M.cost).map(([i, n]) => `${n} ${ITEMS[i].name.toLowerCase()}`).join(', '); }
  mendHull(b) { if (this.mendable(b) || this.busy > 0 || !Inv.pay(this.inv, MEND[b.kind].cost)) return; this.busy = .5; b.hp = Math.min(100, b.hp + MEND[b.kind].n); this.audio.play('build', .8); this.shipSays(b); this.ui.toast(b.hp >= 100 ? 'The hull is sound again' : `Hull ${Math.round(b.hp)}%`); }
  berthWhy(b) { return b.kind !== 'longship' ? 'only a longship has a berth' : !this.night() ? 'sleep after dark' : !b.moored ? 'moor the ship first' : this.sky.st.storm > .6 ? 'the sea is too rough' : ''; }
  sleepAboard(b) { if (this.berthWhy(b)) return; this.ui.close(); this.rest(); }
  shipFire(b) { return b.fire ||= { id: 'fire.' + b.id, k: 'campfire', fuel: 0, ship: b }; }
};
