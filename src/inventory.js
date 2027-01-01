// Slot inventories. Pure functions with no drawing or saving, so tests/ can check every transaction.
// A slot is null or { id, n }, with w added on a tool that has seen use: how many blows it has taken. Every change either happens completely or not at all.
import { soundGear, LASTS } from './gear.js';
// Coins live in a player's purse, not in a slot, so a full pack never turns money away. One gold is worth a hundred silver, and a purse holds a million silver's worth of both together. Chests and sacks keep coins in slots like anything else.
export const COIN = { silver: 1, gold: 100 }, PURSE = 1000000;
// what a slot carries besides its name and number: wear, and for weapons what makes them their own
export const own = s => !!(s.w || s.g), extra = s => ({ ...(s.w ? { w: s.w } : {}), ...(s.g ? { g: s.g } : {}) }), row = s => s.g ? [s.id, s.n, s.w || 0, s.g] : s.w ? [s.id, s.n, s.w] : [s.id, s.n];
export const makeInv = (cap, purse) => ({ cap, slots: Array(cap).fill(null), ...(purse ? { purse: { silver: 0, gold: 0 } } : {}) });
export const worth = inv => inv.purse ? inv.purse.silver + inv.purse.gold * COIN.gold : inv.slots.reduce((a, s) => a + (s && COIN[s.id] ? s.n * COIN[s.id] : 0), 0);
// What a purse can pay counts its gold too: buying with gold gives change in silver
export const count = (inv, id) => inv.purse && COIN[id] ? id === 'silver' ? worth(inv) : inv.purse[id] : inv.slots.reduce((a, s) => a + (s && s.id === id ? s.n : 0), 0);
export const used = inv => inv.slots.filter(Boolean).length;
export const clone = inv => ({ cap: inv.cap, slots: inv.slots.map(s => s && { ...s }), ...(inv.purse ? { purse: { ...inv.purse } } : {}) });
const commit = (inv, from) => { if (from.purse) inv.purse = from.purse; inv.slots.splice(0, inv.slots.length, ...from.slots); };
export const space = (inv, id, defs) => inv.purse && COIN[id] ? Math.max(0, Math.floor((PURSE - worth(inv)) / COIN[id])) : inv.slots.reduce((a, s) => a + (!s ? defs[id].stack : s.id === id ? defs[id].stack - s.n : 0), 0);
function fill(inv, id, n, defs) { if (inv.purse && COIN[id]) { const k = Math.min(n, space(inv, id, defs)); inv.purse[id] += k; return n - k; } const max = defs[id].stack; for (const s of inv.slots) if (n && s && s.id === id && s.n < max) { const k = Math.min(n, max - s.n); s.n += k; n -= k; } for (let i = 0; i < inv.cap && n; i++) if (!inv.slots[i]) { const k = Math.min(n, max); inv.slots[i] = { id, n: k }; n -= k; } return n; }
function drain(inv, id, n) { if (inv.purse && COIN[id]) { const P = inv.purse; if (id === 'silver' && n > P.silver) { const g = Math.min(P.gold, Math.ceil((n - P.silver) / COIN.gold)); P.gold -= g; P.silver += g * COIN.gold; } const k = Math.min(n, P[id]); P[id] -= k; return n - k; } const L = []; for (let i = inv.cap - 1; i >= 0; i--) if (inv.slots[i]?.id === id) L.push(i); L.sort((a, b) => dear(inv.slots[a]) - dear(inv.slots[b])); /* the least of them goes first */ for (const i of L) { if (!n) break; const s = inv.slots[i], k = Math.min(n, s.n); s.n -= k; n -= k; if (!s.n) inv.slots[i] = null; } return n; }
const dear = s => s.g ? 1 + s.g[0] * 1000 + s.g[1] : 0;
export function add(inv, id, n, defs) { if (!defs[id] || !Number.isInteger(n) || n <= 0) return false; const c = clone(inv); if (fill(c, id, n, defs)) return false; commit(inv, c); return true; }
export function remove(inv, id, n) { if (!Number.isInteger(n) || n <= 0 || count(inv, id) < n) return false; const c = clone(inv); drain(c, id, n); commit(inv, c); return true; }
export const canAfford = (inv, cost) => Object.entries(cost).every(([id, n]) => count(inv, id) >= n);
export function pay(inv, cost) { if (!canAfford(inv, cost)) return false; for (const id in cost) drain(inv, id, cost[id]); return true; }
// Charge and deliver as one step: { ok, why }
export function craft(inv, recipe, defs, stations = {}) {
  if (recipe.station && !stations[recipe.station]) return { ok: false, why: 'station' };
  if (!canAfford(inv, recipe.cost)) return { ok: false, why: 'materials' };
  const c = clone(inv); for (const id in recipe.cost) drain(c, id, recipe.cost[id]);
  if (fill(c, recipe.out, recipe.n || 1, defs)) return { ok: false, why: 'space' };
  commit(inv, c); return { ok: true };
}
// Move n from a slot to another container. Reports how many moved; the rest stays where it was.
export function transfer(from, i, to, n, defs) { const s = from.slots[i]; if (!s || from === to) return 0; const k = Math.min(n ?? s.n, s.n, space(to, s.id, defs)); if (k <= 0) return 0; if (own(s)) { const j = to.slots.indexOf(null); if (j < 0) return 0; to.slots[j] = s; from.slots[i] = null; return 1; } fill(to, s.id, k, defs); s.n -= k; if (!s.n) from.slots[i] = null; return k; }
// Put a stack on a slot: fills an empty slot, combines equal stacks, or swaps. half moves half.
export function place(from, i, to, j, defs, half) {
  if (from === to && i === j) return false; const a = from.slots[i], b = to.slots[j]; if (!a) return false; const n = half ? Math.ceil(a.n / 2) : a.n;
  if (to.purse && COIN[a.id]) { const k = Math.min(n, space(to, a.id, defs)); if (!k) return false; fill(to, a.id, k, defs); a.n -= k; if (!a.n) from.slots[i] = null; return true; }
  if (from.purse && b && COIN[b.id]) { if (half || space(from, b.id, defs) < b.n) return false; fill(from, b.id, b.n, defs); to.slots[j] = a; from.slots[i] = null; return true; }
  if (!b) { to.slots[j] = { id: a.id, n, ...extra(a) }; a.n -= n; if (!a.n) from.slots[i] = null; return true; }
  if (b.id === a.id && defs[a.id].stack > 1) { const k = Math.min(n, defs[a.id].stack - b.n); if (!k) return false; b.n += k; a.n -= k; if (!a.n) from.slots[i] = null; return true; }
  if (half) return false; from.slots[i] = b; to.slots[j] = a; return true;
}
export function split(inv, i) { const s = inv.slots[i], j = inv.slots.indexOf(null); if (!s || s.n < 2 || j < 0) return false; const k = Math.floor(s.n / 2); s.n -= k; inv.slots[j] = { id: s.id, n: k }; return true; }
export function takeSlot(inv, i, n) { const s = inv.slots[i]; if (!s) return null; const k = Math.min(n ?? s.n, s.n); s.n -= k; if (!s.n) inv.slots[i] = null; return { id: s.id, n: k, ...extra(s) }; }
// Put a stack down whole, keeping its wear
export function put(inv, s, defs) { if (!own(s)) return add(inv, s.id, s.n, defs); const j = inv.slots.indexOf(null); if (j < 0) return false; inv.slots[j] = { ...s }; return true; }
// Coins out of the purse, into a chest. Silver here means the silver itself, never broken gold
export function stow(inv, id, n, to, defs) { const k = Math.min(n, inv.purse?.[id] || 0, space(to, id, defs)); if (k <= 0 || fill(to, id, k, defs)) return 0; inv.purse[id] -= k; return k; }
// The money changer: a hundred silver for a gold piece, or back again
export function change(inv, id, n) { const P = inv.purse; if (!P || !Number.isInteger(n) || n <= 0) return 0; if (id === 'gold') { const k = Math.min(n, Math.floor(P.silver / COIN.gold)); P.silver -= k * COIN.gold; P.gold += k; return k; } const k = Math.min(n, P.gold); P.gold -= k; P.silver += k * COIN.gold; return k; }
export const coins = inv => Object.entries(inv.purse || {}).filter(([, n]) => n > 0).map(([id, n]) => ({ id, n }));
// Loading: keep known items, set unknown ones aside instead of deleting them
export function restore(raw, cap, defs, unknown = [], purse) { const inv = makeInv(cap, purse); (raw || []).forEach((s, i) => { if (!s) return; const [id, n, w, g0] = s; if (!defs[id] || !Number.isInteger(n) || n <= 0) { unknown.push(s); return; } if (purse && COIN[id]) { const left = fill(inv, id, n, defs); if (left) unknown.push([id, left]); return; } if (i < cap && n <= defs[id].stack) { const g = soundGear(id, g0); inv.slots[i] = { id, n, ...(w > 0 && defs[id].dur ? { w: Math.min(w, defs[id].dur * (g ? LASTS[g[0]] : 1)) } : {}), ...(g ? { g } : {}) }; } else { const left = fill(inv, id, n, defs); if (left) unknown.push([id, left]); } }); return inv; }
export const pack = inv => [...inv.slots.map(s => s && row(s)), ...coins(inv).map(s => [s.id, s.n])];
// Swap several things for several others in one step: a sale, a purchase or a finished task
export function exchange(inv, out, into, defs) { if (!canAfford(inv, out)) return false; const c = clone(inv); for (const i in out) drain(c, i, out[i]); for (const i in into) if (fill(c, i, into[i], defs)) return false; commit(inv, c); return true; }
