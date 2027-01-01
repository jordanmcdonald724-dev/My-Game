// Shared by the game's pages and its server on Patch: limits, teams and the small binary updates.
export const MAX = 64, TEAM_FULL = 12, TEAM_GOAL = 8, NEAR = 420, KEEP = 5; // minutes an empty room waits. The world itself is kept for good (worlds.js)
// A fallen team mate: seconds to reach them, fewer when another player did it, seconds of holding, and the health they get up with
export const RESCUE = { time: 90, foe: 45, hold: 4, hp: 35 };
export const TEAMS = [['Raven', 0x3a4a63], ['Bear', 0x7a3b26], ['Elk', 0x4f6138], ['Wolf', 0x7c7f86], ['Boar', 0x8a6a2c], ['Seal', 0x2f6a6e], ['Eagle', 0xa89a7a], ['Fox', 0xa8552a]];
export const LIMIT = { pieces: 2600, teamPieces: 330, teamChests: 20, gone: 3500, bags: 250, boats: 120, teamBoats: 14, teamHorses: 12 }, MOUNTS = { horse_bay: 8, horse_grey: 14, horse_pied: 8 }; // horses, and the stacks their saddlebags hold
export const KINDS = ['foundation', 'floor', 'stairs', 'wall', 'halfwall', 'window', 'doorway', 'door', 'roof', 'ridge', 'post', 'beam', 'ladder', 'paling', 'gate', 'torch', 'net', 'gable', 'campfire', 'chest', 'workbench', 'bed', 'stockade', 'stockgate', 'kiln', 'forge', 'tanning', 'carpenter', 'sailmaker', 'dock', 'moorpost', 'shipyard'], BOATS = { faering: 12, longship: 48, rowboat: 6, warship: 72 }, SEATS = { faering: 3, longship: 6, rowboat: 3, warship: 12 };
export const TOOLS = ['', 'axe', 'ironaxe', 'pick', 'spear', 'knife', 'rod', 'hammer', 'sword', 'bow', 'ironpick', 'ironspear', 'club', 'torch'], ACTS = ['', 'chop', 'thrust', 'gather', 'eat', 'shoot'];
// The player's person, as numbers: man or woman, face, skin, hair, its colour, beard, outfit, two dyes, headgear, cloak. Each is below its limit
export const AVATAR = [2, 256, 8, 8, 12, 8, 8, 16, 16, 8, 16];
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
export const TOUGH = { door: 320, doorway: 700, wall: 700, halfwall: 420, window: 600, roof: 420, ridge: 600, gable: 260, floor: 600, stairs: 360, post: 420, beam: 300, ladder: 160, paling: 220, gate: 300, torch: 60, net: 160, campfire: 200, chest: 260, workbench: 260, stockade: 1500, stockgate: 900, kiln: 700, forge: 900, tanning: 160, carpenter: 260, sailmaker: 220, dock: 500, moorpost: 300, shipyard: 900 }; // foundations and beds can't be broken
// Who may fight whom: the lower of two is at least half the other's level, or they are within 50. It always holds both ways
export const most = l => Math.max(l + 50, l * 2), least = l => Math.max(1, Math.min(l - 50, Math.ceil(l / 2))), fair = (a, b) => Math.max(a, b) <= most(Math.min(a, b));
export const RAID = { warn: 180, last: 1200, shield: 7200, rest: 1200, settle: 1200, newcomer: 1200, wake: 15, mend: 250 };
export const SAFE = [[-724, 692, 48], [180, 820, 42], [-222, 572, 126], [964, -1156, 126], [-1128, -688, 126], [-848, -1100, 32], [1800, -806, 30], [-960, 1652, 30], [-628, -1455, 30]]; // the landing, the market and the people's homes: no fighting, no building
export const safeAt = (x, z) => SAFE.some(([a, b, r]) => Math.hypot(a - x, b - z) < r);
// Raiders carry off at most half of every stack
export const share = s => { const take = [], keep = []; for (const x of s) if (x) { const n = Math.ceil(x[1] / 2), k = x[1] - n; take.push([x[0], n]); if (k) keep.push([x[0], k]); } return [take, keep]; };
// ---- workshops: what each makes, in batches that take time. Seconds are at the usual pace of the day; sleeping counts
export const STATION = { kiln: 'Charcoal kiln', forge: 'Forge', tanning: 'Tanning frame', carpenter: 'Carpenter\'s bench', sailmaker: 'Loom', shipyard: 'Shipyard' };
export const WORKS = { charcoal: { st: 'kiln', cost: { wood: 4 }, out: 'charcoal', n: 2, dur: 20 }, iron_ingot: { st: 'forge', cost: { iron_ore: 2, charcoal: 1 }, out: 'iron_ingot', n: 1, dur: 15 }, nails: { st: 'forge', cost: { iron_ingot: 1 }, out: 'nails', n: 10, dur: 8 }, leather: { st: 'tanning', cost: { hide: 2 }, out: 'leather', n: 1, dur: 30 }, planks: { st: 'carpenter', cost: { wood: 4 }, out: 'planks', n: 4, dur: 10 }, cloth: { st: 'sailmaker', cost: { fibre: 6 }, out: 'cloth', n: 1, dur: 12 }, sailcloth: { st: 'sailmaker', cost: { cloth: 2, resin: 1 }, out: 'sailcloth', n: 1, dur: 15 },
  hull_rowboat: { st: 'shipyard', ship: 1, cost: { planks: 10, rope: 2 }, out: 'rowboat', n: 1, dur: 15 }, hull_warship: { st: 'shipyard', ship: 1, cost: { planks: 160, hardwood: 48, nails: 120, rope: 30, sailcloth: 16 }, out: 'warship', n: 1, dur: 240 },
  hull_faering: { st: 'shipyard', ship: 1, cost: { planks: 24, rope: 6, sailcloth: 2 }, out: 'faering', n: 1, dur: 40 }, hull_longship: { st: 'shipyard', ship: 1, cost: { planks: 80, hardwood: 24, nails: 60, rope: 16, sailcloth: 8 }, out: 'longship', n: 1, dur: 120 } };
export const BATCH = 10, FIXED = /^[A-Z]{2}\d\d\.(kiln|forge|tanning|carpenter|sailmaker|shipyard)\d$/; // a team has its own place at every old workshop
// The other way round: seconds since the world began, from the day and the hour. Nights run faster than days
export const seconds = (day, h) => (day - 1) * DAY - OFF + (h < 5.5 ? -DAY + 34 * 60 + (h + 4.5) * DARK : h < 19.5 ? (h - 5.5) * LIGHT : 34 * 60 + (h - 19.5) * DARK);
export const MOB = 10; // bytes for one raider or animal, after three for its group
