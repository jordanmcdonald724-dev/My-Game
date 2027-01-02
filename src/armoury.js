// Weapons with a history: what you find, what you make, and what a smith can do for one you already love. The rules are in gear.js, the looks in arms.js
import { ITEMS } from './data.js'; import * as Inv from './inventory.js'; import { KIND, INK, isGear, isArms, placeFor, lets, forgeGear, strength, has, title, lasts, findQuality, madeQuality, raiseCost, raiseTo, refineCost, refined, scrapOf } from './gear.js';
import { loadArms, armsLight } from './arms.js'; import { levelOf } from './danger.js'; import { siteOf } from './level.js'; import { CAVES, height } from './world.js'; import { CRAFTS } from './growth.js';
const key = s => s?.g ? `${s.id}.${s.g[0]}.${s.g[2]}` : '';
export const Armoury = Base => class extends Base {
  async loadFolk() { if (await loadArms(this.renderer3)) { this.armR.kind = null; this.shieldM?.removeFromParent(); this.shieldM = null; } return super.loadFolk(); }
  growTick(dt) { super.growTick(dt); this.grade(); const t = this.sky.st.time; armsLight(.22 + .78 * Math.max(0, Math.min(1, (t - 5) / 2.5, (20.5 - t) / 2.5)) * (this.inside ? .45 : 1)); this.holdNews(); }
  // Anything from before there was a difference, or off a shop's wall: good work, for somebody like you
  grade() { for (const s of [...this.inv.slots, ...this.on.slots]) if (s && !s.g && isGear(s.id)) s.g = forgeGear(s.id, s.id === 'barrow_blade' ? 2 : 1, this.lv); }
  smithing() { return Object.keys(CRAFTS.Smithing).reduce((n, k) => n + this.skill(k), 0); }
  // something has just come off the anvil or the bench
  crafted(r) { const s = isGear(r.out) && this.inv.slots.find(s => s?.id === r.out && !s.g); if (!s) return; s.g = forgeGear(s.id, Math.max(s.id === 'barrow_blade' ? 2 : 0, Math.min(3, madeQuality(this.smithing()) + (this.calling('Smithing') && Math.random() < 1 / 3 ? 1 : 0))), this.lv); this.announce(s, 'You made'); this.changed(); return this.inv.slots.indexOf(s); }
  announce(s, how) { const q = s.g[0]; this.ui.toast(`${how}: <b style="color:${INK[q]}">${title(ITEMS[s.id], s)}</b>, level ${s.g[1]}`, 'big'); if (q > 2) this.audio.play('bell', q > 3 ? .9 : .6, q > 3 ? .8 : 1.1); }
  // into the pack, or at your feet when it is full
  giveArm(id, g, how = 'Found') { const s = { id, n: 1, g }; if (!Inv.put(this.inv, s, ITEMS)) { this.dropAt(...(this.afloat || height(this.p.x, this.p.z) < .3 ? this.dry() : [this.p.x, this.p.z]), [s]); this.ui.toast('Pack full: it is in a sack at your feet', 'no'); } this.made[id] = 1; this.announce(s, how); this.changed(); if (g[0] > 2) this.tell('great_find', { quality: g[0], item: id }); }
  // ---- finding
  roll(lv, lift) { const q = findQuality(lv, this.stat.dry || 0, this.attr('fortune'), Math.random, lift); this.stat.dry = q > 2 ? 0 : (this.stat.dry || 0) + 1; return q; }
  find(lv, L, lift = 0) { const id = L[Math.floor(Math.random() * L.length)]; return [id, forgeGear(id, this.roll(lv, lift), lv)]; }
  search(a) { const full = a.meat; super.search(a); if (!full) return; if (a.boss) { const first = !this.flags.nameless; this.flags.nameless = 1; if (first || Math.random() < .2) this.giveArm('iron_sword', forgeGear('iron_sword', 4, 120, Math.random, 0), 'From his hand'); else this.giveArm(...this.find(a.lv, ['iron_sword', 'war_axe', 'iron_mace'], 1), 'From his hand'); } else if (a.kind === 'draugr') { if (Math.random() < .6) this.giveArm(...this.find(a.lv, ['iron_sword', 'war_axe', 'iron_mace', 'iron_spear', 'iron_dagger', 'shield', 'helmet', 'mail_shirt', 'lamellar']), 'Buried with him'); }
    else if (Math.random() < .35) { const [id, g] = a.arm || this.find(a.lv, ['bow', 'iron_dagger']); this.stat.dry = g[0] > 2 ? 0 : (this.stat.dry || 0) + 1; this.giveArm(id, g, 'He carried'); } else if (Math.random() < .2) this.giveArm(...this.find(a.lv, ['shield', 'helmet', 'helmet', 'leather_set', 'leather_set', 'mail_shirt', a.lv > 60 ? 'lamellar' : 'mail_shirt']), 'He wore'); }
  skin(a) { const full = a.meat; super.skin(a); if (!full) return; const first = !this.flags.fetter; if (first || Math.random() < .15) { this.flags.fetter = 1; this.giveArm('war_axe', forgeGear('war_axe', 4, 220, Math.random, 0), 'Between his ribs'); } }
  // Old chests: what lies in them is as good as the land is hard. The hidden ones always hold something
  cacheOf(id) { const was = this.caches.get(id), v = super.cacheOf(id); if (!v || v === was) return v; const l = siteOf(id), c = l.cave && CAVES.find(c => c.id === l.cave), lv = c ? levelOf(c.x, c.z) : levelOf(l.px ?? 0, l.pz ?? 0); for (const s of v.slots) if (s && isGear(s.id)) s.g = forgeGear(s.id, this.roll(lv), lv); if ((l.rich || Math.random() < .3) && v.slots.includes(null)) { const [i, g] = this.find(lv, Object.keys(KIND).filter(k => !['barrow_blade', 'war_harness'].includes(k))); Inv.put(v, { id: i, n: 1, g }, ITEMS); } return v; }
  // ---- in the hand
  armed(h) { const g = h.slot.g; if (!g) return h; h.dmg *= strength(g, this.lv); if (has(h.slot, 'l')) h.reach = (h.reach || 2.5) + .25; if (has(h.slot, 's')) h.slow = (h.slow || 1) * .9; h.gear = g; return h; }
  shieldNow() { return this.inv.slots.slice(0, 8).find(s => s?.id === 'shield'); }
  lightly() { return [...this.inv.slots.filter(s => s && isArms(s.id)), ...this.on.slots].some(s => has(s, 't')) ? .9 : 1; }
  // ---- what you wear: head, body, cloak, charm
  carries(i) { return this.inv.slots.some(s => s?.id === i) || this.on.slots.some(s => s?.id === i); }
  quiet() { return this.skill('quiet') + (this.on.slots.some(s => has(s, 'q')) ? 1.34 : 0); }
  warmly() { return !!this.on.slots[2] || this.on.slots.some(s => has(s, 'c')); }
  armour(from) { let v = 1; for (const s of this.on.slots.slice(0, 2)) { if (!s) continue; const I = ITEMS[s.id], out = (s.w || 0) >= lasts(I, s); v *= out ? I.helm ? .97 : .92 : from?.player ? I.armour || I.helm : lets(I, s, this.lv); this.wearOut(s); } return v * (1 - this.skill('fitted') * .015); }
  // from the pack into its place; whatever was there takes its slot
  wear(i) { const s = this.inv.slots[i], k = s ? placeFor(s.id) : -1; if (k < 0) return false; this.inv.slots[i] = this.on.slots[k]; this.on.slots[k] = s; this.dressed2(s); return true; }
  takeOff(k) { const s = this.on.slots[k], j = this.inv.slots.indexOf(null); if (!s) return false; if (j < 0) { this.ui.toast('No room in your pack', 'no'); return false; } this.inv.slots[j] = s; this.on.slots[k] = null; this.dressed2(s); return true; }
  dressed2(s) { this.kitN = this.kitCount(); this.audio.play(ITEMS[s.id].armour < .65 || ITEMS[s.id].helm ? 'metal' : 'cloth', .5, .8); this.changed(); this.holdNews(); }
  kitCount() { return [...this.inv.slots, ...this.on.slots].filter(s => s && placeFor(s.id) >= 0).length; }
  // something new to wear goes on by itself when its place is empty; what you took off stays off
  folkUpdate(dt) { super.folkUpdate(dt); if ((this.kitT = (this.kitT || 0) - dt) > 0 || this.state !== 'play' || this.p.dead) return; this.kitT = .4; const n = this.kitCount(), more = n > (this.kitN ?? 0); this.kitN = n; if (more) { let put = 0; for (let k = 0; k < 4; k++) { if (this.on.slots[k]) continue; let b = -1, best = -1; this.inv.slots.forEach((s, i) => { if (s && placeFor(s.id) === k) { const w = (1 - lets(ITEMS[s.id], s, this.lv)) * 100 + (s.g?.[0] || 0); if (w > best) { best = w; b = i; } } }); if (b >= 0) { this.on.slots[k] = this.inv.slots[b]; this.inv.slots[b] = null; put++; } } if (put) { this.audio.play('metal', .5, .8); this.ui.toast('You put it on. Change what you wear under Inventory', 'big'); this.changed(); this.holdNews(); } } this.redress(); }
  wornLook() { const [h, b, c] = this.on.slots, q = s => s && { id: s.id, q: s.g?.[0] ?? 1 }; return { ...(b ? { body: q(b) } : {}), ...(h && this.set.helm !== false ? { head: q(h) } : {}), ...(c ? { cloak: q(c) } : {}) }; }
  // ---- at the forge
  raiseGear(s) { const c = raiseCost(s.id, s.g, this.lv); if (!c || !Inv.pay(this.inv, c)) return false; s.g = [s.g[0], raiseTo(s.g, this.lv), ...s.g.slice(2)]; this.worked(`${title(ITEMS[s.id], s)} is now level ${s.g[1]}`); return true; }
  refineGear(s) { const c = refineCost(s.id, s.g), q = s.g[0] + 1; if (!c || (q === 3 && this.smithing() < 10) || !Inv.pay(this.inv, c)) return false; s.g = refined(s.id, s.g); delete s.w; this.worked(''); this.announce(s, 'Worked up'); return true; }
  scrapGear(s) { const v = this.inv.slots.includes(s) ? this.inv : this.on, i = v.slots.indexOf(s); if (i < 0) return; v.slots[i] = null; this.kitN = this.kitCount(); const o = scrapOf(s.id, s.g), n = this.learnShapes(s); for (const k in o) this.give(k, o[k]); this.worked(n ? `${n} new shape${n > 1 ? 's' : ''} learned. Put ${n > 1 ? 'them' : 'it'} on another at any forge` : ''); }
  worked(t) { this.audio.play('metal', .7); this.shake = .05; this.earn('craft'); this.changed(); if (t) this.ui.toast(t, 'big'); this.holdNews(); }
  // ---- what the others see in your hands
  holdNews() { const N = this.net; if (!N?.ready) return; const L = this.wornLook(), h = `${key(this.held()?.slot)}|${key(this.shieldNow())}${Object.entries(L).map(([k, v]) => `|${k}:${v.id}.${v.q}`).join('')}`; if (h === N.held) return; N.held = h; N.send({ k: 'hold', h }); }
  wearFrom(s) { return s ? 1 - (s.w || 0) / lasts(ITEMS[s.id], s) : 1; }
};
export const readWorn = h => { const o = {}; for (const t of typeof h === 'string' ? h.split('|').slice(2) : []) { const m = /^(body|head|cloak):(\w+)\.([0-4])$/.exec(t); if (m && placeFor(m[2]) === { head: 0, body: 1, cloak: 2 }[m[1]]) o[m[1]] = { id: m[2], q: +m[3] }; } return o; };
export const readHold = h => (typeof h === 'string' ? h.split('|').slice(0, 2) : []).map(t => { const [id, q, look] = t.split('.'); return isGear(id) ? { id, g: [Math.min(4, Math.max(0, +q || 0)), 1, look || '---', ''] } : null; });
