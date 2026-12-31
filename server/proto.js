// Shared by the game's pages and its server on Patch: limits, teams and the small binary updates.
export const MAX = 64, TEAM_FULL = 12, TEAM_GOAL = 8, NEAR = 420, KEEP = 1440;
export const TEAMS = [['Raven', 0x3a4a63], ['Bear', 0x7a3b26], ['Elk', 0x4f6138], ['Wolf', 0x7c7f86], ['Boar', 0x8a6a2c], ['Seal', 0x2f6a6e], ['Eagle', 0xa89a7a], ['Fox', 0xa8552a]];
export const LIMIT = { pieces: 2600, teamPieces: 330, teamChests: 20, gone: 3500, bags: 250, boats: 120, teamBoats: 14 };
export const KINDS = ['foundation', 'floor', 'stairs', 'wall', 'halfwall', 'window', 'doorway', 'door', 'roof', 'ridge', 'post', 'beam', 'ladder', 'paling', 'gate', 'torch', 'net', 'gable', 'campfire', 'chest', 'workbench', 'bed', 'stockade', 'stockgate', 'kiln', 'forge', 'tanning', 'carpenter', 'sailmaker', 'dock'], BOATS = { faering: 12, longship: 48 }, SEATS = { faering: 3, longship: 16 };
export const TOOLS = ['', 'axe', 'ironaxe', 'pick', 'spear', 'knife', 'rod', 'hammer', 'sword', 'bow', 'ironpick', 'ironspear', 'club', 'torch'], ACTS = ['', 'chop', 'thrust', 'gather', 'eat', 'shoot'];
export const SIZE = 17, F = { air: 1, swim: 2, dead: 4, crouch: 8, block: 16, pilot: 32, rider: 64, fish: 128 };
const u24 = (d, o, v) => { v = Math.max(0, Math.min(16777215, Math.round((v + 3000) * 1000))); d.setUint8(o, v >> 16); d.setUint16(o + 1, v & 65535); }, g24 = (d, o) => ((d.getUint8(o) << 16) + d.getUint16(o + 1)) / 1000 - 3000, TAU = Math.PI * 2;
export function pack(d, o, s) { d.setUint8(o, s.i); d.setUint8(o + 1, s.f); u24(d, o + 2, s.x); u24(d, o + 5, s.z); d.setUint16(o + 8, Math.max(0, Math.min(65535, Math.round((s.y + 20) * 100)))); d.setUint16(o + 10, Math.round((((s.yaw % TAU) + TAU) % TAU) / TAU * 65535)); d.setUint8(o + 12, s.tool); d.setUint8(o + 13, s.act); d.setUint16(o + 14, s.boat); d.setUint8(o + 16, s.ex); }
export function unpack(d, o) { return { i: d.getUint8(o), f: d.getUint8(o + 1), x: g24(d, o + 2), z: g24(d, o + 5), y: d.getUint16(o + 8) / 100 - 20, yaw: d.getUint16(o + 10) / 65535 * TAU, tool: d.getUint8(o + 12), act: d.getUint8(o + 13), boat: d.getUint16(o + 14), ex: d.getUint8(o + 16) }; }
// Everyone's clock: 34 minutes of light and 14 of dark, from eight in the morning on day 1
const LIGHT = 34 * 60 / 14, DARK = 14 * 60 / 10, DAY = 48 * 60, OFF = 2.5 * LIGHT;
export function clock(sec) { const s = sec + OFF, day = Math.floor(s / DAY), r = s - day * DAY; const h = r < 34 * 60 ? 5.5 + r / LIGHT : 19.5 + (r - 34 * 60) / DARK; return h >= 24 ? { day: day + 2, time: h - 24 } : { day: day + 1, time: h }; }
export const hash = (a, b) => { let h = Math.imul(a ^ 0x9e3779b9, 1274126177) ^ Math.imul(b + 77, 668265263); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
export function weather(sec, seed) { const n = Math.floor(sec / 170), r = n < 2 ? .9 : hash(n, seed); return { storm: r < .12 ? .6 + hash(n, seed + 1) * .2 : r < .4 ? .2 + hash(n, seed + 1) * .2 : 0, fog: r > .92 && n > 2 ? .7 : 0, wind: hash(n, seed + 2) * 6.28, force: 5 + hash(n, seed + 3) * 5 }; }
// ---- fighting between teams. Damage and reach by what is in hand; how much a piece can take before it breaks
export const WEAPON = { '': [5, 2.6], knife: [10, 2.7], axe: [14, 3], ironaxe: [22, 3], pick: [14, 3], rod: [4, 3], spear: [24, 3.9], sword: [32, 3.2], ironpick: [18, 3], ironspear: [30, 3.9], club: [18, 3], bow: [30, 95] };
export const TOUGH = { door: 320, doorway: 700, wall: 700, halfwall: 420, window: 600, roof: 420, ridge: 600, gable: 260, floor: 600, stairs: 360, post: 420, beam: 300, ladder: 160, paling: 220, gate: 300, torch: 60, net: 160, campfire: 200, chest: 260, workbench: 260, stockade: 1500, stockgate: 900, kiln: 700, forge: 900, tanning: 160, carpenter: 260, sailmaker: 220, dock: 500 }; // foundations and beds can't be broken
export const RAID = { warn: 180, last: 1200, shield: 7200, rest: 1200, settle: 1200, newcomer: 1200, wake: 15, mend: 250 };
export const SAFE = [[-450, 620, 48], [-640, 606, 42], [-286, 584, 78], [-140, -745, 88], [-1000, -620, 84], [-1168, -580, 32], [1337, -696, 30], [-960, 1652, 30], [141, -1204, 30]]; // the landing, the market and the people's homes: no fighting, no building
export const safeAt = (x, z) => SAFE.some(([a, b, r]) => Math.hypot(a - x, b - z) < r);
// Raiders carry off at most half of every stack
export const share = s => { const take = [], keep = []; for (const x of s) if (x) { const n = Math.ceil(x[1] / 2), k = x[1] - n; take.push([x[0], n]); if (k) keep.push([x[0], k]); } return [take, keep]; };
// ---- workshops: what each makes, in batches that take time. Seconds are at the usual pace of the day; sleeping counts
export const STATION = { kiln: 'Charcoal kiln', forge: 'Forge', tanning: 'Tanning frame', carpenter: 'Carpenter\'s bench', sailmaker: 'Loom' };
export const WORKS = { charcoal: { st: 'kiln', cost: { wood: 4 }, out: 'charcoal', n: 2, dur: 20 }, iron_ingot: { st: 'forge', cost: { iron_ore: 2, charcoal: 1 }, out: 'iron_ingot', n: 1, dur: 15 }, nails: { st: 'forge', cost: { iron_ingot: 1 }, out: 'nails', n: 10, dur: 8 }, leather: { st: 'tanning', cost: { hide: 2 }, out: 'leather', n: 1, dur: 30 }, planks: { st: 'carpenter', cost: { wood: 4 }, out: 'planks', n: 4, dur: 10 }, cloth: { st: 'sailmaker', cost: { fibre: 6 }, out: 'cloth', n: 1, dur: 12 }, sailcloth: { st: 'sailmaker', cost: { cloth: 2, resin: 1 }, out: 'sailcloth', n: 1, dur: 15 } };
export const BATCH = 10, FIXED = /^[A-Z]{2}\d\d\.(kiln|forge|tanning|carpenter|sailmaker)\d$/; // a team has its own place at every old workshop
// The other way round: seconds since the world began, from the day and the hour. Nights run faster than days
export const seconds = (day, h) => (day - 1) * DAY - OFF + (h < 5.5 ? -DAY + 34 * 60 + (h + 4.5) * DARK : h < 19.5 ? (h - 5.5) * LIGHT : 34 * 60 + (h - 19.5) * DARK);
export const MOB = 10; // bytes for one raider or animal, after three for its group
