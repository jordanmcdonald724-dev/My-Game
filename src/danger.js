// Danger by area: the land round every old place has a level, and whatever lives there has grown up with it. Nothing is ever locked. The map shows
// it, and a word at the border does. Same place, same strength, for everybody: it hangs on where a beast lives, never on who is looking.
import { LANDMARKS } from './data.js';
export const MOST = 250, LEVELS = { SB01: 1, SB03: 3, SB02: 6, SB04: 10, WL03: 12, CF02: 15, WL01: 18, OI01: 20, WT01: 28, CF04: 30, RC01: 35, WL04: 40, M01: 45, KS01: 45, WL02: 50, OI02: 50, CF01: 55, CF03: 60, EF02: 65, EF03: 80, EF01: 95, OI04: 100, EF04: 120, OI03: 130, NH01: 150, NH02: 180, NH03: 200, FW01: 220, NH04: 250 };
export const SEATS = LANDMARKS.filter(l => LEVELS[l.id]);
// Whose land this is: the nearest old place's. Caves belong to the land above them
export function areaAt(x, z) { let b = SEATS[0], bd = 1e12; for (const l of SEATS) { const dx = (l.px ?? l.x) - x, dz = (l.pz ?? l.z) - z, d = dx * dx + dz * dz; if (d < bd) { bd = d; b = l; } } return b; }
export const levelOf = (x, z) => LEVELS[areaAt(x, z).id];
// How far along from the landing beach, 0, to the top of the mountains, 1
export const wild = lv => Math.min(1, Math.max(0, (lv - 1) / (MOST - 1)));
export const tougher = lv => 1 + .9 * wild(lv), fiercer = lv => 1 + .35 * wild(lv), pays = lv => 1 + .6 * Math.sqrt(wild(lv));
export const grown = (T, lv) => ({ ...T, hp: Math.round(T.hp * tougher(lv)), dmg: Math.round(T.dmg * fiercer(lv)) });
// What a level means to someone: 0 within reach, 1 harder than they are used to, 2 far beyond them
export const against = (lv, mine) => lv <= mine + 5 ? 0 : lv <= mine * 1.5 + 15 ? 1 : 2;
export const WORDS = ['', 'Harder than you are used to', 'Far beyond you. Go quietly, or go round'];
