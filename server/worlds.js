// Worlds that last. A room on Patch is only a doorway: it closes soon after the last player goes, and each new version of the game opens fresh ones.
// So the world itself is kept in the game's own shared data, which has no end date. The first player in makes a room that claims the world and loads it; the room writes it back every half minute, and when the last one leaves.
//   wd.<id>        public   the sign on the door: name, whether it is open, and the room it is running in, if any
//   wc.<id>.<0|1>.<n>       the world itself, in pieces. Two copies take turns, so a write cut short never spoils the good one
//   wa.<room code> public   which world a room is running, so old invites and a reload find it again
//   worlds         public   the list of open worlds, with who is inside
//   wo.<player>             the worlds somebody has made
export const STALE = 80000, BEAT = 30000, OWN = 5, LISTED = 120, PIECE = 100000;
const KEPT = ['seed', 'n', 'pc', 'gone', 'boats', 'bags', 'box', 'hp', 'ruin', 'shield', 'rest', 'home', 'wk', 'dead', 'peace', 'lock', 'T'];
export const tidyName = (s, by) => String(s || '').replace(/[\u0000-\u001f\u007f<>]/g, '').replace(/\s+/g, ' ').trim().slice(0, 24) || `${String(by || 'Viking').slice(0, 15)}'s world`;
export const isId = s => typeof s === 'string' && /^[A-Z0-9]{6}$/.test(s);
const on = m => Object.entries(m.P).filter(([, p]) => p.on), sec = (room, m) => Math.round((room.now() - m.t0) / 1000);
const mid = m => { const L = on(m).map(([, p]) => p.lv || 1).sort((a, b) => a - b); return L[L.length >> 1] || 0; };

// Everything worth keeping, with nobody in it
export function packWorld(room, m) { const o = { sec: sec(room, m), own: m.w.own }; for (const k of KEPT) if (m[k] !== undefined) o[k] = m[k]; o.P = {}; for (const id in m.P) { const { on: _, told, fell, lift, ...p } = m.P[id]; o.P[id] = p; } o.boats = {}; for (const b in m.boats) o.boats[b] = { ...m.boats[b], h: null, r: [] }; o.box = {}; for (const c in m.box) if (m.box[c].s?.some(Boolean)) o.box[c] = { s: m.box[c].s, by: null }; return JSON.stringify(o); }
// Time stands still in an empty world: nothing burns down or wears off while nobody is there
export function unpackWorld(room, m, text) { const o = JSON.parse(text); for (const k of KEPT) if (o[k] !== undefined) m[k] = o[k]; m.raids = []; m.vh = {}; m.P = o.P || {}; for (const id in m.P) m.P[id].on = 0; m.t0 = room.now() - (o.sec || 0) * 1000; m.w.own = o.own; }

async function wake(room, mem) { // claim the world for this room, and load it
  const D = room.shared, now = room.now(); let m = mem(room), w = m.w; const nw = w.nw;
  if (nw) { // a new one. It takes this room's code for its own, so the first code anybody hears stays right for good
    const id = room.code; let full = false; await D.update('wo.' + w.own, L => { L = Array.isArray(L) ? L : []; full = L.length >= OWN && !L.includes(id); return full || L.includes(id) ? undefined : [...L, id]; }); if (full) return 'full';
    let mine = false; await D.update('wd.' + id, W => { mine = !W; return W ? undefined : { v: 1, id, name: nw.name, by: nw.by, open: nw.open, ...(nw.peace ? { peace: 1 } : {}), room: room.code, at: now, ver: 0, n: 0, made: now }; }, { public: true }); if (!mine) { await D.update('wo.' + w.own, L => (L || []).filter(x => x !== id)); return 'again'; }
    m = mem(room); w = m.w; Object.assign(w, { id, name: nw.name, by: nw.by, open: nw.open, ver: 0 }); delete w.nw; if (nw.peace) m.peace = 1;
  } else {
    let W = null, other = null, none = false; await D.update('wd.' + w.id, q => { other = null; none = !q; if (!q) return undefined; if (q.room && q.room !== room.code && now - q.at < STALE) { other = q.room; return undefined; } return W = { ...q, room: room.code, at: now }; }, { public: true });
    if (none) return 'none'; if (other) return 'busy'; m = mem(room); w = m.w;
    if (W.n && !(m.v && w.ver === W.ver && w.had)) { const L = []; for (let i = 0; i < W.n; i++) L.push((await D.get(`wc.${w.id}.${W.ver % 2}.${i}`))?.t); if (L.some(s => typeof s !== 'string')) { console.error('world unreadable', w.id, W.ver); return 'broken'; } m = mem(room); w = m.w; unpackWorld(room, m, L.join('')); } else if (w.sec !== undefined) m.t0 = room.now() - w.sec * 1000;
    Object.assign(w, { name: W.name, by: W.by, open: W.open, ver: W.ver }); if (W.peace) m.peace = 1;
  }
  w.had = 1; if (room.code !== w.id) { await D.set('wa.' + room.code, w.id, { public: true }); const old = []; await D.update('wd.' + w.id, q => { old.length = 0; if (!q) return undefined; const L = [...(q.al || []).filter(c => c !== room.code), room.code]; old.push(...L.splice(0, Math.max(0, L.length - 6))); return { ...q, al: L }; }, { public: true }); for (const c of old) await D.set('wa.' + c, null); }
  return '';
}
// Write it down. With nobody left, let go of it too, so the next to come can claim it at once
export async function keep(room, mem) {
  let m = mem(room), w = m.w; if (!w?.held || (w.busy && room.now() - w.busy < 20000)) { if (w) w.more = 1; return; } const D = room.shared, go = !on(m).length, ver = w.ver + 1, text = packWorld(room, m), n = Math.ceil(text.length / PIECE), id = w.id; w.busy = room.now(); w.more = 0; w.sec = sec(room, m); if (go) w.held = 0;
  let kept = null, ok = false; try { const W = await D.get('wd.' + id); if (W && W.room === room.code) { for (let i = 0; i < n; i++) await D.set(`wc.${id}.${ver % 2}.${i}`, { t: text.slice(i * PIECE, (i + 1) * PIECE) }); /* in an object: Patch gives a bare text that reads as JSON back parsed */ const at = room.now(), day = 1 + Math.floor(mem(room).w.sec / 2880); await D.update('wd.' + id, q => { ok = !!q && q.room === room.code; return ok ? kept = { ...q, ver, n, at, day, room: go ? null : room.code } : undefined; }, { public: true }); } } catch (e) { console.warn('world not kept', id, e?.code || e?.message); m = mem(room); m.w.busy = 0; if (go) m.w.held = 1; await room.timer('world', 5000); return; }
  m = mem(room); w = m.w; w.busy = 0; if (!ok) { w.held = 0; console.warn('another room has this world', id); room.send({ k: 'go', id }); return; } w.ver = ver; await post(room, mem); if (w.wait && Object.keys(w.wait).length) return arrive(room, mem); if (w.more && w.held) return keep(room, mem);
}
// The list everybody sees: open worlds only
export async function post(room, mem, gone) { const m = mem(room), w = m.w; if (!w?.id) return; const id = w.id, L = on(m), row = gone || !w.open ? null : { name: w.name, by: w.by, ...(m.peace ? { peace: 1 } : {}), n: L.length, lv: mid(m) || w.lv || 1, who: L.slice(0, 8).map(([, p]) => [p.n, p.lv || 1]), day: 1 + Math.floor((w.held ? sec(room, m) : w.sec || 0) / 2880), at: room.now() }; if (L.length) w.lv = mid(m);
  await room.shared.update('worlds', A => { const o = { ...A }; if (row) o[id] = row; else if (o[id]) delete o[id]; else return undefined; const K = Object.keys(o); if (K.length > LISTED) K.sort((a, b) => o[a].at - o[b].at).slice(0, K.length - LISTED).forEach(k => delete o[k]); return o; }, { public: true }); }
// Somebody is at the door. True: come in now. Otherwise they wait until the world is ready
export function atDoor(room, mem, player) { const d = room.data || {}, m = mem(room); if (!m.w) { if (!room.shared || !(d.nw || isId(d.w))) return true; m.w = d.nw ? { nw: { name: tidyName(d.name, player.name), by: String(player.name || 'Viking').slice(0, 24), open: d.open ? 1 : 0, peace: d.peace ? 1 : 0 }, own: player.id } : { id: d.w }; } if (m.w.held) return true; (m.w.wait ||= {})[player.id] = player.name; return false; }
let letIn = null; export const onReady = f => { letIn = f; };
export async function arrive(room, mem) {
  let m = mem(room), w = m.w; const now = room.now(); if (w.held || (w.busy && now - w.busy < 20000) || (w.load && now - w.load < 15000)) return; w.load = now; let why; try { why = await wake(room, mem); } catch (e) { console.warn('world not opened', e?.code || e?.message); why = 'again'; }
  m = mem(room); w = m.w; w.load = 0; const L = Object.entries(w.wait || {}); w.wait = {}; if (why) { const l = why === 'full' ? await room.shared.get('wo.' + w.own) : undefined; for (const [id] of L) room.send({ k: 'go', id: w.id || null, why, ...(l ? { l } : {}) }, { to: id }); return; }
  w.held = 1; await room.timer('world', BEAT); for (const [id, name] of L) await letIn(room, { id, name }); await post(room, mem);
}
export async function onTimer(room, name, mem) { const m = mem(room); if (!m.w) return; if (name === 'post') { if (m.w.held) await post(room, mem); return; } if (name !== 'world' || !m.w.held) return; if (on(m).length) await room.timer('world', BEAT); await keep(room, mem); }
// What its maker may do. Opened from the menu, from a room that is no world at all
export async function worldly(room, mem, id, q) {
  const D = room.shared, say = o => room.send({ k: 'world', ...o }, { to: id }); if (!D) return say({ no: 'Worlds cannot be reached' }); const mine = await D.get('wo.' + id) || [];
  if (q.do === 'mine') return say({ l: mine }); const w0 = mem(room).w, wid = q.id || w0?.id; if (!isId(wid) || !mine.includes(wid)) return say({ no: 'Only the one who made this world can do that' });
  if (q.do === 'set') { const ch = {}; if (typeof q.name === 'string') ch.name = tidyName(q.name); if (q.open === 0 || q.open === 1) ch.open = q.open; const W = await D.update('wd.' + wid, o => o ? { ...o, ...ch } : undefined, { public: true }); const w = mem(room).w; if (w?.id === wid) { Object.assign(w, ch); room.send({ k: 'sign', name: w.name, open: w.open }); await post(room, mem); } return say({ ok: 1, name: W?.name, open: W?.open }); }
  if (q.do === 'del') { let busy = false, n = 0, al = []; await D.update('wd.' + wid, o => { busy = !!o?.room && room.now() - o.at < STALE; if (!o || busy) return undefined; al = o.al || []; n = o.n || 0; return { ...o, room: '------', at: room.now() }; }, { public: true }); if (busy) return say({ no: 'Somebody is in that world. It can be removed when it is empty' }); await D.update('worlds', o => { if (!o?.[wid]) return undefined; const A = { ...o }; delete A[wid]; return A; }, { public: true }); await D.update('wo.' + id, L => (L || []).filter(x => x !== wid)); for (const s of [0, 1]) for (let i = 0; i < n + 2; i++) await D.set(`wc.${wid}.${s}.${i}`, null); for (const c of al) await D.set('wa.' + c, null); await D.set('wd.' + wid, null); return say({ ok: 1, gone: wid }); }
}
