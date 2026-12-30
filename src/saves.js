// Versioned local saves: checked before they replace anything, with a backup, and damaged files are kept.
export const VERSION = 3, WORLD = 'southern-bay-1', KEY = 'viking-survival.save', BACKUP = KEY + '.backup', BROKEN = KEY + '.damaged';
export function checksum(t) { let h = 2166136261; for (let i = 0; i < t.length; i++) { h ^= t.charCodeAt(i); h = Math.imul(h, 16777619); } return (h >>> 0).toString(16); }
export const encode = d => { const body = JSON.stringify(d); return JSON.stringify({ v: VERSION, world: WORLD, sum: checksum(body), body }); };
// Older versions are upgraded one step at a time
const UPGRADE = { 1: d => ({ ...d, bags: d.bags || [], unknown: d.unknown || [] }),
  2: d => { const M = { hut: 'SB02', quarry: 'OI01', tower: 'OI02', keep: 'OI03', ruin: 'M01', farm: 'WL01', hof: 'WL04', barrow: 'EF03', tarn: 'EF01', summit: 'NH03' }; return { ...d, found: (d.found || []).map(i => M[i] || i), caches: Object.fromEntries(Object.entries(d.caches || {}).map(([k, v]) => [M[k] || k, v])), read: [], pins: [], flags: d.built?.faering ? { boat: 1 } : {}, goal: 0, gone: (d.gone || []).map(([i, v]) => [i, i[0] < '5' ? 1e9 : v]) }; } }; // the ten landmarks became sites; goals are worked out afresh
export function decode(text) {
  let o; try { o = JSON.parse(text); } catch { throw new Error('The save file is not readable.'); }
  if (!o || typeof o.body !== 'string') throw new Error('The save file is incomplete.');
  if (checksum(o.body) !== o.sum) throw new Error('The save file is damaged.');
  if (o.world !== WORLD) throw new Error('The save belongs to a different world.');
  if (o.v > VERSION) throw new Error('The save was made by a newer version of the game.');
  let d = JSON.parse(o.body); for (let v = o.v; v < VERSION; v++) { if (!UPGRADE[v]) throw new Error('The save is too old to open.'); d = UPGRADE[v](d); } return d;
}
export function write(store, data) {
  const text = encode(data); decode(text); // never store what can't be read back
  const old = store.getItem(KEY); let good = false; if (old) try { decode(old); good = true; } catch { }
  if (good) store.setItem(BACKUP, old); store.setItem(KEY, text); if (store.getItem(KEY) !== text) throw new Error('The browser did not keep the save.');
}
export const exists = store => { try { return !!(store.getItem(KEY) || store.getItem(BACKUP)); } catch { return false; } };
// { data, note }. A damaged save is moved aside and the backup is used.
export function read(store) {
  const t = store.getItem(KEY); let why = null; if (t) try { return { data: decode(t), note: null }; } catch (e) { why = e.message; store.setItem(BROKEN, t); }
  const b = store.getItem(BACKUP); if (b) try { return { data: decode(b), note: (why || 'The save was missing.') + ' Your backup was loaded; the damaged file was kept.' }; } catch (e) { why = why || e.message; }
  return { data: null, note: why ? why + ' It was kept, not deleted.' : null };
}
export function clearSave(store) { const t = store.getItem(KEY); if (t) store.setItem(BACKUP, t); store.removeItem(KEY); }
