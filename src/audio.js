// Wind, sea, rain and fire are synthesised; hits, steps and tools are samples.
import { clamp } from './world.js';
const FILES = ['page', 'chop', 'cloth', 'creak', 'step_rock', 'step_grass', 'step_snow', 'step_wood', 'swing', 'metal', 'thud', 'build', 'mine', 'hit', 'bell'];
export class Audio {
  constructor(set) { this.set = set; this.buf = {}; this.raw = {}; for (const f of FILES) fetch(`./sfx/${f}.ogg`).then(r => r.arrayBuffer()).then(b => { this.raw[f] = b; if (this.ctx) this.dec(f); }).catch(() => { }); }
  dec(f) { this.ctx.decodeAudioData(this.raw[f].slice(0)).then(b => this.buf[f] = b).catch(() => { }); }
  start() {
    if (this.ctx) { if (this.ctx.state === 'suspended') this.ctx.resume(); return; } const C = window.AudioContext || window.webkitAudioContext; if (!C) return; const c = this.ctx = new C(); this.master = c.createGain(); const lim = c.createDynamicsCompressor(); lim.threshold.value = -12; this.master.connect(lim); lim.connect(c.destination); this.fx = c.createGain(); this.am = c.createGain(); this.fx.connect(this.master); this.am.connect(this.master); this.volume();
    for (const f in this.raw) this.dec(f);
    const n = c.createBuffer(1, c.sampleRate * 4, c.sampleRate), d = n.getChannelData(0); let b = 0; for (let i = 0; i < d.length; i++) { const w = Math.random() * 2 - 1; b = (b + .02 * w) / 1.02; d[i] = b * 3.2 + w * .12; } this.noise = n;
    const loop = (type, f, q) => { const s = c.createBufferSource(); s.buffer = n; s.loop = true; const fl = c.createBiquadFilter(); fl.type = type; fl.frequency.value = f; fl.Q.value = q; const g = c.createGain(); g.gain.value = 0; s.connect(fl).connect(g).connect(this.am); s.start(0, Math.random() * 3); return { g: g.gain, f: fl.frequency }; };
    this.wind = loop('bandpass', 380, .7); this.sea = loop('lowpass', 520, .3); this.rain = loop('highpass', 2600, .2); this.fire = loop('bandpass', 900, .6); this.rush = loop('lowpass', 900, .2);
    this.music = new window.Audio('./sfx/music.ogg'); this.music.loop = true; this.music.volume = 0; this.music.play().catch(() => { });
  }
  volume() { if (this.master) { this.master.gain.value = this.set.vol; this.fx.gain.value = this.set.sfx; this.am.gain.value = this.set.amb; } }
  play(n, v = 1, rate = 1, vary = .1) { const c = this.ctx, b = this.buf[n]; if (!c || !b || c.state !== 'running') return; const s = c.createBufferSource(), g = c.createGain(); s.buffer = b; s.playbackRate.value = rate * (1 + (Math.random() - .5) * 2 * vary); g.gain.value = v; s.connect(g).connect(this.fx); s.start(); }
  splash(v = .5) { const c = this.ctx; if (!c || c.state !== 'running') return; const s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain(), t = c.currentTime; s.buffer = this.noise; f.type = 'bandpass'; f.frequency.setValueAtTime(1500, t); f.frequency.exponentialRampToValueAtTime(350, t + .5); g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(.001, t + .6); s.connect(f).connect(g).connect(this.fx); s.start(t, Math.random() * 3, .7); }
  tone(f0, f1, d, v = .3, type = 'sawtooth') { const c = this.ctx; if (!c || c.state !== 'running') return; const o = c.createOscillator(), f = c.createBiquadFilter(), g = c.createGain(), t = c.currentTime; o.type = type; o.frequency.setValueAtTime(f0, t); o.frequency.linearRampToValueAtTime(f1, t + d); f.type = 'lowpass'; f.frequency.value = f0 * 4; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + d * .2); g.gain.exponentialRampToValueAtTime(.001, t + d); o.connect(f).connect(g).connect(this.fx); o.start(t); o.stop(t + d); }
  horn() { this.tone(110, 116, 2.6, .28); this.tone(164, 174, 2.6, .16); this.tone(220, 232, 2.6, .07); }
  growl(f = 90) { this.tone(f, f * .55, .7, .35); }
  update(s) { if (!this.ctx) return; const t = this.ctx.currentTime, k = (p, v) => p.setTargetAtTime(v, t, .4), q = s.paused ? .25 : 1; const gust = .75 + .35 * Math.sin(t * .37) + .2 * Math.sin(t * 1.13); k(this.wind.g, clamp(.012 + s.wind * .011 * gust + s.alt * .0009, 0, .3) * q); k(this.wind.f, 260 + s.wind * 26 * gust); k(this.sea.g, s.shore * (.16 + .08 * Math.sin(t * .8)) * q); k(this.rain.g, s.rain * .13 * q); k(this.fire.g, s.fire * (.1 + Math.random() * .08) * q); k(this.rush.g, s.rush * .22 * q); if (this.music) this.music.volume = clamp(this.set.music * this.set.vol * (s.paused ? .5 : 1) * .5); }
}
