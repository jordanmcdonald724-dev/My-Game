// Who may use the development tools: the owner, and whoever the owner has named. Patch's server says who somebody is and keeps the list; this page only asks.
export const ROLES = { owner: 'Owner', admin: 'Admin', mod: 'Moderator' };
export const roleIn = (L, id) => !L || !id ? '' : L.o === id ? 'owner' : L.a?.includes(id) ? 'admin' : L.m?.includes(id) ? 'mod' : '';
export const Staff = Base => class extends Base {
  get mayDev() { return this.home_ || !!this.role; }
  // asked when the game opens, and again whenever it may have changed
  async askRole() { let r = ''; try { const P = window.patch, me = await P?.getPlayer?.(); if (me?.id && P.shared) r = roleIn(await P.shared.get('staff'), me.id); } catch (e) { console.warn('role', e?.code || e?.message); } this.setRole(r); return r; }
  setRole(r) { const was = this.role; this.role = ROLES[r] ? r : ''; this.set.dev = this.mayDev && !!this.devWant; if (was !== this.role) { this.applySettings(); if (this.ui?.panel === 'dev' && !this.mayDev) this.ui.close(); else if (this.ui?.panel === 'settings') this.ui.draw(); } }
  wantDev(on) { this.devWant = on; this.set.dev = this.mayDev && on; try { this.store.setItem('viking-survival.tools', on ? '1' : ''); } catch { /* not kept */ } this.applySettings(); }
  // A word with the server: in the world you are in, or in a small empty one opened for the purpose
  staffSay(q) { return this.askServer('staff', q); }
  async askServer(what, q) { const P = window.patch; if (!P?.rooms) throw new Error('This works on patch.gg, signed in.'); let room = this.net?.ready ? this.net.room : null, own = !room; if (own) room = await P.rooms.create({ max: 1, listed: false, keep: 0 }); try { return await new Promise((done, fail) => { const t = setTimeout(() => { off(); fail(new Error('The server did not answer. Try again.')); }, 9000), hear = m => { if (m?.k !== what) return; clearTimeout(t); off(); m.no ? fail(new Error(m.no)) : done(m); }, off = () => room.off?.('message', hear); room.on('message', hear); try { room.send({ k: what, ...q }); } catch (e) { clearTimeout(t); off(); fail(e); } }); } finally { if (own) try { room.leave(); } catch { /* it is gone */ } } }
};
