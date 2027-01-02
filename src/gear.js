// What makes one sword different from the next. A weapon in a slot carries g: [quality, level, look, marks, name]. Look is a few letters, one for
// each part it is made of; marks are letters from MARKS; name is a number in NAMES, on heirlooms only. All of it is saved, so lists only ever grow.
import { wild, MOST } from './danger.js';
export const QUALITY = ['Plain', 'Good', 'Fine', 'Masterly', 'Heirloom'], HITS = [1, 1.08, 1.16, 1.25, 1.35], LASTS = [1, 1.25, 1.5, 2, 3], MARKN = [0, 0, 1, 2, 3], INK = ['#b9b2a4', '#e8e4da', '#8fc98a', '#86b4e8', '#eebb55'];
export const KIND = { iron_sword: 'sword', barrow_blade: 'sword', war_axe: 'axe', iron_mace: 'mace', iron_dagger: 'dagger', iron_spear: 'spear', bow: 'bow', shield: 'shield', leather_set: 'leather', mail_shirt: 'mail', lamellar: 'lamellar', plate_armour: 'plate', war_harness: 'harness', helmet: 'helmet', fur_cloak: 'cloak' };
const WORN = ['leather', 'mail', 'lamellar', 'plate', 'harness', 'helmet', 'cloak'], BASE = { bow: 'hardwood', shield: 'hardwood', leather: 'leather', cloak: 'hide' };
// Where a thing is worn: on the head, on the body, over the shoulders, or as a charm
export const PLACES = ['Head', 'Body', 'Cloak', 'Charm'], placeFor = id => id === 'helmet' ? 0 : id === 'fur_cloak' || id === 'great_pelt' ? 2 : id === 'grave_ring' ? 3 : ['leather', 'mail', 'lamellar', 'plate', 'harness'].includes(KIND[id]) ? 1 : -1, isArms = id => id in KIND && !WORN.includes(KIND[id]);
// The parts each quality is made of, in the order the letters come in
export const LOOKS = {
  sword: [['1478', '67', '25'], ['12478', '467', '256'], ['12478', '124567', '2456'], ['1237', '13567', '13567'], ['1237', '12567', '13567']],
  axe: [['478', 'ls', '0'], ['12478', 'ls', '01'], ['12478', 'ls', '12'], ['12478', 'ls', '12'], ['1247', 'ls', '123']],
  mace: [['28', '', '01'], ['1278', '', '123'], ['13678', '', '123'], ['13678', '', '234'], ['1367', '', '46']],
  dagger: [['24', '25', '34'], ['1234', '2345', '345'], ['1234', '12345', '1345'], ['1234', '12345', '1245'], ['1234', '12345', '12']],
  spear: [['45', 'ls', '0'], ['145', 'ls', '012'], ['1256', 'ls', '123'], ['1256', 'l', '123'], ['1267', 'l', '123']],
  bow: [['1', '', ''], ['1', '', ''], ['2', '', ''], ['2', '', ''], ['3', '', '']],
  shield: [['0', 'abcdef', ''], ['12', 'abcdef', ''], ['1234', 'abcdef', ''], ['2345', 'abcdef', ''], ['345', 'abcdef', '']], ...Object.fromEntries(WORN.map(k => [k, Array(5).fill(['-', '', ''])])) };
// Small, honest advantages: [name, what it does, which kinds]
export const MARKS = {
  k: ['Keen', '10% harder against animals', 'sword axe spear dagger bow'], g: ['Grim', '20% harder against the dead', 'sword axe mace spear'], b: ['Balanced', 'Swinging it costs a third less breath', 'sword axe mace dagger spear'], s: ['Quick', 'Swings 10% faster', 'sword axe mace dagger'],
  l: ['Long', 'Reaches 25 centimetres further', 'sword axe spear'], h: ['Heavy', 'Raiders\u2019 shields stop less of it', 'sword axe mace'], w: ['Well made', 'Wears half as fast', 'sword axe mace spear dagger bow shield leather mail lamellar plate harness helmet'], e: ['Easy to draw', 'Ready to shoot 15% sooner', 'bow'], f: ['Far-shooting', 'Arrows fly 15% faster', 'bow'], r: ['Braced', 'Blocking a blow costs 15% less breath', 'shield'], t: ['Light', 'Dodging costs 10% less', 'shield dagger leather mail lamellar plate harness helmet cloak'],
  p: ['Padded', 'Takes another 4% off every blow', 'leather mail lamellar plate harness helmet'], c: ['Fur-lined', 'Keeps the cold off', 'leather mail lamellar plate harness helmet'], q: ['Quiet', 'You are noticed from 8% less far', 'leather cloak'], d: ['Waxed', 'Rain runs off it', 'leather cloak'] };
export const NAMES = { sword: ['Nameless', 'Winter\u2019s Word', 'Ravenwing', 'Long Silence', 'Grey Oath', 'Hearthkeeper', 'Tidecutter', 'The Last Toll', 'Leg-Biter\u2019s Sister', 'Saltbrand'], axe: ['Fetterbreaker', 'Woodgrief', 'Red Ledger', 'Gatewarmer', 'Old Argument', 'Thawbringer', 'Hel\u2019s Doorstep', 'The Divider'], mace: ['Helmbane', 'The Judge', 'Stone\u2019s Cousin', 'Bellringer', 'Doorknock'], dagger: ['Whisper', 'Wren', 'The Small Debt', 'Needle of Skuld', 'Afterthought'], spear: ['Gate of Ash', 'Heronstrike', 'First Across', 'The Long Arm', 'Sunpin'], bow: ['Hornsong', 'Far Crow', 'Quiet Weather', 'The Elk\u2019s Regret'], shield: ['Shore Wall', 'Seven Winters', 'Nine Nights', 'The Patient One'], leather: ['Old Hide', 'Marten\u2019s Coat', 'The Quiet Year'], mail: ['Ringsong', 'Grey Rain', 'Hundred Sleeves'], lamellar: ['Scales of Holmgard', 'Fish-Skin', 'The Long Road Home'], plate: ['Ironshore', 'Dawn Wall', 'The Unbent'], harness: ['Last Stand', 'Harald\u2019s Debt', 'Nineteen Dents'], helmet: ['Battle Boar', 'Owl-Eyes', 'The Open Gate'], cloak: ['Winter\u2019s Back', 'Bear-Sark', 'First Snow'] };
const pick = (s, r) => s[Math.min(s.length - 1, Math.floor(r() * s.length))];
export const isGear = id => id in KIND;
export const lookOf = (id, q, r = Math.random) => LOOKS[KIND[id]][q].map(s => s ? pick(s, r) : '-').join('');
export function marksFor(id, n, had = '', r = Math.random) { const L = Object.keys(MARKS).filter(k => MARKS[k][2].split(' ').includes(KIND[id]) && !had.includes(k)); while (had.length < n && L.length) had += L.splice(Math.floor(r() * L.length), 1)[0]; return had; }
export function forgeGear(id, q, lv, r = Math.random, name) { const g = [q, Math.min(MOST, Math.max(1, Math.round(lv))), id === 'war_axe' && name === 0 ? 'r--' : lookOf(id, q, r), marksFor(id, MARKN[q], '', r)]; if (q === 4) g.push(name ?? 1 + Math.floor(r() * (NAMES[KIND[id]].length - 1))); return g; }
// ---- what it is worth in a hand. Nobody gets more out of a weapon than 25 levels above their own
export const AHEAD = 25, useful = (g, mine) => Math.min(g[1], mine + AHEAD);
export const strength = (g, mine = MOST) => g ? HITS[g[0]] * (1 + .4 * wild(useful(g, mine))) : 1;
// How much of a blow comes through. Better work stops a little more, and armour of the land stands up to the land's blows
const STOPS = [1, .98, .96, .94, .92]; export const lets = (I, s, mine = MOST) => { const v = I.armour || I.helm || 1, g = s?.g; return g ? v * STOPS[g[0]] * (has(s, 'p') ? .96 : 1) / (I.armour ? 1 + .25 * wild(useful(g, mine)) : 1) : v; };
export const has = (s, m) => !!s?.g?.[3]?.includes(m);
export const lasts = (I, s) => I.dur && I.dur * (s?.g ? LASTS[s.g[0]] : 1);
export const title = (I, s) => !s?.g ? I.name : s.g[0] === 4 ? NAMES[KIND[s.id]][s.g[4] ?? 1] || 'Heirloom' : `${QUALITY[s.g[0]]} ${I.name[0].toLowerCase()}${I.name.slice(1)}`;
// ---- finding it: what the land holds, by its level. Each find below masterly makes the next a little likelier to be one
const ODDS = [[150, [10, 35, 38, 15, 2]], [80, [25, 42, 26, 6.5, .5]], [30, [50, 38, 11, 1, 0]], [0, [78, 20, 2, 0, 0]]];
export function findQuality(lv, dry = 0, luck = 0, r = Math.random, lift = 0) { const W = [...ODDS.find(([n]) => lv >= n)[1]], more = (lv >= 30 ? dry * .6 : dry * .15) + luck * .06; W[3] += more; if (lv >= 80) W[4] += more * .12; W[0] = Math.max(0, W[0] - more); let x = r() * W.reduce((a, b) => a + b, 0), q = 0; while (q < 4 && (x -= W[q]) >= 0) q++; return Math.min(lift ? 3 : 4, q + lift) === 3 && q === 4 ? 4 : Math.min(4, Math.max(q, Math.min(3, q + lift))); }
// Made by hand: better with every rank in Smithing. Masterly needs ten of them, and nobody can make an heirloom
export function madeQuality(ranks, r = Math.random) { const k = Math.min(1, ranks / 20), x = r(); return x < (ranks >= 10 ? .1 + .15 * (k - .5) * 2 : 0) ? 3 : x < .12 + .4 * k ? 2 : x < .7 + .3 * k ? 1 : 0; }
// ---- at the forge: bringing one up to your level, and working it up to the next quality
const plus = (o, k, n) => { if (n > 0) o[k] = (o[k] || 0) + n; return o; }, base = id => BASE[KIND[id]] || 'iron_ingot';
export const raiseTo = (g, mine) => Math.min(MOST, mine);
export function raiseCost(id, g, mine) { const to = raiseTo(g, mine), d = to - g[1]; if (d < 1) return null; const c = {}; plus(c, base(id), 1 + Math.ceil(d / 25)); plus(c, 'leather', Math.ceil(d / 60)); if (to > 80) plus(c, 'nails', 10); if (to > 150) plus(c, 'grave_iron', Math.ceil((to - Math.max(150, g[1])) / 50)); return c; }
export function refineCost(id, g) { const m = base(id), c = [{ leather: 1 }, { leather: 2, charcoal: 6, amber: 1 }, { leather: 3, charcoal: 12, grave_iron: 2, arm_ring: 1 }][g[0]]; return c ? plus({ ...c }, m, [3, 6, 10][g[0]]) : null; }
// The look stays, as far as the better quality allows; the marks it has stay, and it gains what it lacks
export const refined = (id, g, r = Math.random) => { const q = g[0] + 1, L = LOOKS[KIND[id]][q], look = [...g[2]].map((c, i) => L[i] && !L[i].includes(c) ? pick(L[i], r) : c).join(''); return [q, g[1], look, marksFor(id, MARKN[q], g[3], r)]; };
export const scrapOf = (id, g) => { const o = {}; plus(o, base(id) === 'hardwood' ? 'wood' : base(id), [1, 2, 3, 5, 8][g[0]]); plus(o, 'leather', g[0] ? 1 : 0); plus(o, 'amber', g[0] === 2 ? 1 : 0); plus(o, 'arm_ring', g[0] > 2 ? 1 : 0); return o; };
// ---- what it will fetch in silver: what it is, how well made, for what land, and how worn (1 is whole)
const WORTH = { iron_sword: 22, barrow_blade: 90, war_axe: 22, iron_mace: 18, iron_dagger: 10, iron_spear: 14, bow: 8, shield: 7, leather_set: 12, mail_shirt: 34, lamellar: 44, plate_armour: 52, war_harness: 70, helmet: 20, fur_cloak: 24 }, FINER = [.6, 1, 1.8, 3.5, 8];
export const worthOf = (id, g, whole = 1) => Math.max(1, Math.round((WORTH[id] || 8) * FINER[g[0]] * (1 + 2 * (g[1] - 1) / (MOST - 1)) * (.4 + .6 * Math.max(0, Math.min(1, whole)))));
// ---- shapes: every letter a part can have, what each part is called, and what anybody can make without having seen it
export const PARTS = { sword: ['Blade', 'Guard', 'Grip'], axe: ['Head', 'Haft', 'Band'], mace: ['Head', '', 'Ring'], dagger: ['Blade', 'Guard', 'Grip'], spear: ['Head', 'Shaft', 'Collar'], bow: ['Bow', '', ''], shield: ['Pattern', 'Colours', ''] };
export const SHAPES = Object.fromEntries(Object.keys(PARTS).map(k => [k, [0, 1, 2].map(i => [...new Set(LOOKS[k].map(L => L[i]).join(''))].sort().join(''))])), PLAINLY = Object.fromEntries(Object.keys(PARTS).map(k => [k, LOOKS[k][0]]));
// What a smith asks to change that many parts of it
export const reshapeCost = (id, n) => n < 1 ? null : BASE[KIND[id]] === 'hardwood' ? { wood: 2 * n, leather: n } : { iron_ingot: n, leather: n, charcoal: 2 * n };
// A mark goes over from one piece to another of its kind, if the work is fine enough to hold it. out: which to give up when there is no room
export const MOVING = { leather: 2, charcoal: 4, amber: 1 };
export function takes(g, m, out) { if (!MARKS[m] || g[3].includes(m) || !MARKN[g[0]]) return null; let had = g[3]; if (had.length >= MARKN[g[0]]) { if (!out || !had.includes(out)) return null; had = had.replace(out, ''); } return [g[0], g[1], g[2], had + m, ...g.slice(4)]; }
// Whatever was read from a file or sent by somebody else, only what makes sense is kept
export function soundGear(id, g) { if (!isGear(id) || !Array.isArray(g)) return null; const q = g[0], lv = g[1]; if (!Number.isInteger(q) || q < 0 || q > 4 || !Number.isInteger(lv) || lv < 1 || lv > MOST) return null; const look = typeof g[2] === 'string' && /^[\w-]{3}$/.test(g[2]) ? g[2] : lookOf(id, q), m = typeof g[3] === 'string' ? [...new Set(g[3])].filter(k => MARKS[k]).slice(0, MARKN[q]).join('') : ''; return [q, lv, look, m, ...(q === 4 ? [Number.isInteger(g[4]) && NAMES[KIND[id]][g[4]] ? g[4] : 1] : [])]; }
