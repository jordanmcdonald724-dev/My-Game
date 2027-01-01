// How far someone has come, and what a chest holds for them. A level is worked out from what you have done, never from doing one thing over and over, so an old save has the right one at once.
import { ITEMS, LANDMARKS } from './data.js'; import * as Inv from './inventory.js';
export const LEVELS = [[0, 'Castaway'], [40, 'Forager'], [110, 'Settler'], [200, 'Hunter'], [310, 'Smith'], [440, 'Seafarer'], [590, 'Warrior'], [760, 'Huskarl'], [950, 'Jarl'], [1170, 'Legend']];
export const DEEDS = [ // [what it is called, points each, how many so far, the most that count]
  ['Goals', 12, g => g.goal, 40], ['Places found', 8, g => g.found.length, 40], ['Secrets found', 25, g => Object.keys(g.flags).filter(k => k.startsWith('found.')).length, 12], ['Carved records read', 20, g => g.records().length, 6], ['Favours done', 15, g => g.stat.tasks || 0, 40], ['Different things made', 4, g => Object.keys(g.made).length, 40], ['Different things built', 4, g => Object.keys(g.built).length, 40], ['Kinds of fish caught', 5, g => Object.keys(g.best).length, 20],
  ['Raiders beaten', 4, g => g.stat.raiders || 0, 40], ['Wolves and boars', 2, g => (g.stat.wolves || 0) + (g.stat.boars || 0), 30], ['Notices filled', 4, g => g.stat.orders || 0, 25]];
export const points = g => DEEDS.reduce((n, [, each, f, most]) => n + each * Math.min(most, f(g) || 0), 0);
export const levelAt = p => { let n = 0; while (n < LEVELS.length && p >= LEVELS[n][0]) n++; return n; };
// Five bands of two levels. Nothing of a higher band is ever found by someone below it
const BANDS = [
  { silver: [6, 16], sure: [['bandage', 1]], pick: 3, from: [['torch_hand', 1], ['wood', 15], ['stone', 12], ['fibre', 12], ['roast_meat', 2], ['hide', 2], ['arrows', 8], ['rope', 2]], rare: 0, best: [] },
  { silver: [18, 40], sure: [['bandage', 2]], pick: 4, from: [['leather', 3], ['cloth', 3], ['iron_ore', 5], ['resin', 3], ['arrows', 15], ['rope', 4], ['stew', 2], ['amber', 1]], rare: .25, best: ['shield', 'bow', 'bone_rod'] },
  { silver: [40, 80], sure: [['bandage', 2]], pick: 4, from: [['iron_ingot', 4], ['nails', 20], ['sailcloth', 2], ['hardwood', 6], ['leather', 6], ['charcoal', 10], ['amber', 2], ['arm_ring', 1]], rare: .22, best: ['helmet', 'iron_spear', 'iron_pick', 'leather_set'] },
  { silver: [80, 140], sure: [['bandage', 3]], pick: 4, from: [['iron_ingot', 7], ['nails', 40], ['sailcloth', 4], ['hardwood', 12], ['amber', 3], ['arm_ring', 2]], rare: .32, best: ['iron_sword', 'mail_shirt', 'iron_axe', 'helmet'] },
  { silver: [140, 240], sure: [['bandage', 4]], pick: 4, from: [['iron_ingot', 12], ['nails', 60], ['sailcloth', 6], ['hardwood', 20], ['arm_ring', 3], ['brooch', 1]], rare: .45, best: ['plate_armour', 'iron_sword', 'mail_shirt'] }];
export const bandOf = lv => Math.min(BANDS.length - 1, Math.floor((lv - 1) / 2));
export function hoard(lv, rich = 1, rnd = Math.random) { const B = BANDS[bandOf(lv)], out = [['silver', Math.round((B.silver[0] + (B.silver[1] - B.silver[0]) * rnd()) * rich)], ...B.sure.map(q => [...q])], L = [...B.from]; for (let i = 0; i < B.pick && L.length; i++) { const [id, n] = L.splice(Math.floor(rnd() * L.length), 1)[0]; out.push([id, ITEMS[id].stack === 1 ? 1 : Math.max(1, Math.round(n * (.6 + rnd() * .6)))]); } if (rnd() < B.rare * rich) out.push([B.best[Math.floor(rnd() * B.best.length)], 1]); return out; }
// The old chests at the sites: iron and silver are thin for a newcomer, and someone further on finds a little more besides
const SCARCE = { iron_ore: 3, iron_ingot: 5, silver: 3, sailcloth: 3, nails: 4 };
export function chestful(loot, lv, rnd = Math.random) { const out = loot.map(([i, n]) => [i, SCARCE[i] > lv ? Math.max(1, Math.round(n * (.25 + .2 * (lv - 1)))) : n]); if (lv >= 3) out.push(...hoard(lv, .5, rnd).slice(0, 1), hoard(lv, .5, rnd)[2]); return out; }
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
