// What a chest holds, by the level of whoever opens it, and the hidden chambers
import { ITEMS, LANDMARKS } from './data.js'; import * as Inv from './inventory.js';
// Five bands, each from the level in STARTS. Nothing of a higher band is ever found by someone below it
const BANDS = [
  { silver: [6, 16], sure: [['bandage', 1]], pick: 3, from: [['torch_hand', 1], ['wood', 15], ['stone', 12], ['fibre', 12], ['roast_meat', 2], ['hide', 2], ['arrows', 8], ['rope', 2]], rare: 0, best: [] },
  { silver: [18, 40], sure: [['bandage', 2]], pick: 4, from: [['leather', 3], ['cloth', 3], ['iron_ore', 5], ['resin', 3], ['arrows', 15], ['rope', 4], ['stew', 2], ['amber', 1]], rare: .25, best: ['shield', 'bow', 'bone_rod'] },
  { silver: [40, 80], sure: [['bandage', 2]], pick: 4, from: [['iron_ingot', 4], ['nails', 20], ['sailcloth', 2], ['hardwood', 6], ['leather', 6], ['charcoal', 10], ['amber', 2], ['arm_ring', 1]], rare: .22, best: ['helmet', 'iron_spear', 'iron_pick', 'leather_set'] },
  { silver: [80, 140], gold: [0, 1], sure: [['bandage', 3]], pick: 4, from: [['iron_ingot', 7], ['nails', 40], ['sailcloth', 4], ['hardwood', 12], ['amber', 3], ['arm_ring', 2]], rare: .32, best: ['iron_sword', 'mail_shirt', 'iron_axe', 'helmet'] },
  { silver: [140, 240], gold: [1, 3], sure: [['bandage', 4]], pick: 4, from: [['iron_ingot', 12], ['nails', 60], ['sailcloth', 6], ['hardwood', 20], ['arm_ring', 3], ['brooch', 1]], rare: .45, best: ['plate_armour', 'iron_sword', 'mail_shirt'] }];
export const STARTS = [1, 15, 50, 120, 250], bandOf = lv => STARTS.findLastIndex(n => lv >= n);
export function hoard(lv, rich = 1, rnd = Math.random, luck = 0) { const B = BANDS[bandOf(lv)], out = [['silver', Math.round((B.silver[0] + (B.silver[1] - B.silver[0]) * rnd()) * rich * (1 + luck * .02))], ...B.sure.map(q => [...q])], L = [...B.from]; if (B.gold) { const n = Math.round((B.gold[0] + (B.gold[1] - B.gold[0]) * rnd()) * rich); if (n > 0) out.push(['gold', n]); } const most = B.pick - (out.some(q => q[0] === 'gold') ? 1 : 0); for (let i = 0; i < most && L.length; i++) { const [id, n] = L.splice(Math.floor(rnd() * L.length), 1)[0]; out.push([id, ITEMS[id].stack === 1 ? 1 : Math.max(1, Math.round(n * (.6 + rnd() * .6)))]); } if (rnd() < B.rare * rich * (1 + luck * .01)) out.push([B.best[Math.floor(rnd() * B.best.length)], 1]); return out; }
// The old chests at the sites: iron and silver are thin for a newcomer, and someone further on finds a little more besides
const SCARCE = { iron_ore: 15, iron_ingot: 50, silver: 15, sailcloth: 15, nails: 30 };
export function chestful(loot, lv, rnd = Math.random, luck = 0) { const out = loot.map(([i, n]) => [i, SCARCE[i] > lv ? Math.max(1, Math.round(n * Math.min(1, .25 + .05 * (lv - 1)))) : n]); if (lv >= 15) { const H = hoard(lv, .5, rnd, luck); out.push(H[0], H[2]); } return out; }
// Chambers nobody tells you about. wall: how far in the false wall stands. need: what it takes to get through
export const SECRETS = [
  { id: 'H1', cave: 'NH04', name: 'The Miners\' Hoard', wall: 27.2, at: 47, rich: 1.2, need: 'mine', say: 'The last face was never worked out. It was walled up.' },
  { id: 'H2', cave: 'CV01', name: 'The Sleeper\'s Chamber', wall: 14.4, at: 27, rich: 1, say: 'Someone was laid to rest here, a long way from any road.' },
  { id: 'H3', cave: 'CV02', name: 'The Smugglers\' Room', wall: 26.2, at: 43, rich: 1.1, need: 'mine', say: 'What the harbour never counted ended up here.' },
  { id: 'H4', cave: 'CV03', name: 'Behind the Falls', at: 22, rich: 1.15, say: 'You can hear nothing in here but water.' },
  { id: 'H5', cave: 'CV04', name: 'The Raven\'s Cleft', wall: 6.6, at: 21, rich: 1.3, need: 'mine', say: 'Black feathers, and a door of stones built from the outside.' },
  { id: 'H6', cave: 'CV05', name: 'The Winter Hall', wall: 6.6, at: 21, rich: 1.3, need: 'mine', say: 'A hall for the dark months, in case the dark months did not end.' }];
export const REFILL = 5; // days until a hidden chest holds something again
export const fill = list => { const v = Inv.makeInv(8); for (const [i, n] of list) if (i) Inv.add(v, i, n, ITEMS); return v; };
export const siteOf = id => LANDMARKS.find(l => l.id === id) || SECRETS.find(s => s.id === id);
export const HOARDED = [...new Set(BANDS.flatMap(b => [...b.from.map(q => q[0]), ...b.best, ...b.sure.map(q => q[0])]))];
