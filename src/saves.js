// Worlds in local storage. Each of the three has a main save, the one before it, and five rotating autosaves.
// Every write is checked before it replaces anything, and damaged saves are kept.
export const VERSION = 5, WORLD = 'southern-bay-1', SLOTS = 3, AUTOS = 5, OLD = 'viking-survival.save';
export const key = n => 'viking-survival.w' + n;
const names = n => [[key(n), 'Saved'], [key(n) + '.backup', 'Save before that'], ...Array.from({ length: AUTOS }, (_, i) => [key(n) + '.auto' + i, 'Autosave'])];
export function checksum(t) { let h = 2166136261; for (let i = 0; i < t.length; i++) { h ^= t.charCodeAt(i); h = Math.imul(h, 16777619); } return (h >>> 0).toString(16); }
export const encode = d => { const body = JSON.stringify(d); return JSON.stringify({ v: VERSION, world: WORLD, sum: checksum(body), body }); };
// Older versions are upgraded one step at a time
const UPGRADE = { 1: d => ({ ...d, bags: d.bags || [], unknown: d.unknown || [] }),
  2: d => { const M = { hut: 'SB02', quarry: 'OI01', tower: 'OI02', keep: 'OI03', ruin: 'M01', farm: 'WL01', hof: 'WL04', barrow: 'EF03', tarn: 'EF01', summit: 'NH03' }; return { ...d, found: (d.found || []).map(i => M[i] || i), caches: Object.fromEntries(Object.entries(d.caches || {}).map(([k, v]) => [M[k] || k, v])), read: [], pins: [], flags: d.built?.faering ? { boat: 1 } : {}, goal: 0, gone: (d.gone || []).map(([i, v]) => [i, i[0] < '5' ? 1e9 : v]) }; }, // the ten landmarks became sites; goals are worked out afresh
  3: d => ({ name: 'My first world', difficulty: 'standard', at: 0, where: 'Southern Bay', ...d }),
  4: d => ({ ...d, goal: 0, folk: {}, best: {}, sold: { day: 0, n: {} } }) }; // worlds have names and difficulty
export function decode(text) {
  let o; try { o = JSON.parse(text); } catch { throw new Error('The save file is not readable.'); }
  if (!o || typeof o.body !== 'string') throw new Error('The save file is incomplete.');
  if (checksum(o.body) !== o.sum) throw new Error('The save file is damaged.');
  if (o.world !== WORLD) throw new Error('The save belongs to a different world.');
  if (o.v > VERSION) throw new Error('The save was made by a newer version of the game.');
  let d = JSON.parse(o.body); for (let v = o.v; v < VERSION; v++) { if (!UPGRADE[v]) throw new Error('The save is too old to open.'); d = UPGRADE[v](d); } return d;
}
const open = (store, k) => { const t = store.getItem(k); if (!t) return null; try { return { text: t, data: decode(t) }; } catch (e) { return { text: t, error: e.message }; } };
export function write(store, n, data, auto) {
  const text = encode(data); decode(text); // never store what can't be read back
  let k = key(n); if (auto) { let best = Infinity; for (let i = 0; i < AUTOS; i++) { const o = open(store, key(n) + '.auto' + i), at = o?.data ? o.data.at : o ? 0 : -1; if (at < best) { best = at; k = key(n) + '.auto' + i; } } }
  else { const old = open(store, k); if (old?.data) put(store, n, k + '.backup', old.text); } put(store, n, k, text);
}
function put(store, n, k, text) { // when the browser is full, this world's oldest autosave makes room
  for (let i = 0; i <= AUTOS; i++) { try { store.setItem(k, text); if (store.getItem(k) === text) return; } catch { } store.removeItem(key(n) + '.pic'); let old = null, at = Infinity; for (let j = 0; j < AUTOS; j++) { const a = key(n) + '.auto' + j, o = a !== k && open(store, a); if (o && (o.data?.at ?? 0) < at) { at = o.data?.at ?? 0; old = a; } } if (!old) break; store.removeItem(old); } throw new Error('The browser did not keep the save.');
}
// Every good save of a world, newest first
export const all = (store, n) => names(n).map(([k, kind], i) => { const o = open(store, k); return o?.data ? { key: k, kind, at: o.data.at || 0, day: o.data.day, data: o.data, i } : null; }).filter(Boolean).sort((a, b) => b.at - a.at || a.i - b.i);
// { data, note }: the newest good save, or the one asked for. A damaged main save is copied aside and mentioned.
export function read(store, n, k) {
  if (!n) return { data: null, note: null }; const L = all(store, n), main = open(store, key(n)); let note = null; if (main?.error && !k) { store.setItem(key(n) + '.damaged', main.text); note = main.error; }
  const o = k ? L.find(x => x.key === k) : L[0]; if (o) return { data: o.data, note: note && note + ' An older save was loaded; the damaged file was kept.' }; return { data: null, note: note ? note + ' It was kept, not deleted.' : null };
}
export function info(store, n) { const o = all(store, n)[0]; if (o) { const d = o.data, m = Math.round((d.played || 0) / 60); return { n, name: d.name, day: d.day, at: o.at, difficulty: d.difficulty, where: d.where, pic: store.getItem(key(n) + '.pic') || '', hours: m < 60 ? m + ' min' : (m / 60).toFixed(1) + ' h' }; } return names(n).some(([k]) => store.getItem(k)) || store.getItem(key(n) + '.damaged') ? { n, name: 'World ' + n, damaged: true } : null; }
export function latest(store) { let b = 0, at = -1; for (let n = 1; n <= SLOTS; n++) { const w = info(store, n); if (w && !w.damaged && w.at >= at) { at = w.at; b = n; } } return b; }
export function remove(store, n) { for (const [k] of names(n)) store.removeItem(k); store.removeItem(key(n) + '.damaged'); store.removeItem(key(n) + '.pic'); }
// Versions before 0.4 kept a single save: move it into the first free world
export function adopt(store) { if (!store.getItem(OLD) && !store.getItem(OLD + '.backup')) return 0; for (let n = 1; n <= SLOTS; n++) if (!info(store, n)) { for (const x of ['', '.backup', '.damaged']) { const t = store.getItem(OLD + x); if (t) { store.setItem(key(n) + x, t); if (store.getItem(key(n) + x) === t) store.removeItem(OLD + x); } } return n; } return 0; }
