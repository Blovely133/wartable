// Small WebAudio mixer: positional one-shots on the board, flat interface sounds, looping music.
const NAMES = ['arrow', 'blade', 'blink', 'bolt', 'boom', 'buy', 'click', 'death', 'defeat', 'error', 'fall', 'fire', 'gold', 'heal', 'hit', 'horn', 'hover', 'kill', 'level', 'order', 'recall', 'rune', 'shield', 'slam', 'tower', 'victory', 'water', 'scream', 'crescendo', 'fuse', 'firework'];
export class Sfx {
  constructor() { this.buf = {}; this.last = {}; this.live = 0; this.muted = false; try { this.muted = localStorage.getItem('wartable-mute') === '1'; } catch { } }
  /** Browsers only allow sound after a press, so this runs from the first one. */
  start() {
    if (this.ctx) { if (this.ctx.state === 'suspended') this.ctx.resume(); return; } const C = window.AudioContext || window.webkitAudioContext; if (!C) return; const c = this.ctx = new C(); this.out = c.createGain(); this.out.gain.value = this.muted ? 0 : 1; const lim = c.createDynamicsCompressor(); lim.threshold.value = -10; this.out.connect(lim).connect(c.destination);
    const get = async n => { const r = await fetch(new URL(`../assets/sfx/${n}.mp3`, import.meta.url)); return c.decodeAudioData(await r.arrayBuffer()); }; for (const n of NAMES) get(n).then(b => this.buf[n] = b).catch(() => 0);
    get('music').then(b => { const s = c.createBufferSource(), g = c.createGain(); s.buffer = b; s.loop = true; s.loopEnd = 64; g.gain.value = .15; s.connect(g).connect(this.out); s.start(); }).catch(() => 0);
  }
  mute(on) { this.muted = on; if (this.out) this.out.gain.value = on ? 0 : 1; try { localStorage.setItem('wartable-mute', on ? '1' : '0'); } catch { } }
  play(n, db, gap, pos, rate = 1) {
    const c = this.ctx, b = this.buf[n]; if (!c || !b || this.muted || this.live > 18) return; const t = c.currentTime, k = (pos ? '' : 'ui') + n; if (t - (this.last[k] ?? -9) < gap) return; this.last[k] = t; const s = c.createBufferSource(), g = c.createGain(); s.buffer = b; s.playbackRate.value = rate; g.gain.value = 10 ** (db / 20); s.connect(g); let end = g;
    if (pos) { const p = c.createPanner(); p.panningModel = 'equalpower'; p.refDistance = this.ref || 1.4; p.rolloffFactor = this.roll || .9; p.positionX ? (p.positionX.value = pos.x, p.positionY.value = pos.y, p.positionZ.value = pos.z) : p.setPosition(pos.x, pos.y, pos.z); g.connect(p); end = p; } end.connect(this.out); this.live++; s.onended = () => { this.live--; end.disconnect(); }; s.start();
  }
  /** life size (true) or table size */
  room(big) { this.ref = big ? 4.5 : 1.4; this.roll = big ? 1.15 : .9; }
  /** a soft footfall made on the spot: low thump plus a little grit */
  foot(pos, wet = false, own = true) {
    const c = this.ctx; if (!c || this.muted || this.live > 16) return; const t = c.currentTime, n = c.sampleRate * .11 | 0; if (!this.grit) { this.grit = c.createBuffer(1, n, c.sampleRate); const d = this.grit.getChannelData(0); for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * Math.exp(-i / n * 5); }
    const s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain(), o = c.createOscillator(), h = c.createGain(); s.buffer = this.grit; s.playbackRate.value = .8 + Math.random() * .4; f.type = 'bandpass'; f.frequency.value = wet ? 1500 : 620; f.Q.value = .7; g.gain.value = own ? .085 : .05; o.frequency.setValueAtTime(105, t); o.frequency.exponentialRampToValueAtTime(46, t + .07); h.gain.setValueAtTime(own ? .10 : .06, t); h.gain.exponentialRampToValueAtTime(.001, t + .09); s.connect(f).connect(g); o.connect(h).connect(g); g.connect(this.out); this.live++; s.onended = () => { this.live--; g.disconnect(); }; s.start(); o.start(); o.stop(t + .1);
  }
  at(n, pos, db = 0, gap = .05) { this.play(n, db - 4, gap, pos, .92 + Math.random() * .16); }
  ui(n, db = 0) { this.play(n, db - 6, .04, null); }
  listen(m) { const c = this.ctx; if (!c) return; const L = c.listener, e = m.elements; if (L.positionX) { L.positionX.value = e[12]; L.positionY.value = e[13]; L.positionZ.value = e[14]; L.forwardX.value = -e[8]; L.forwardY.value = -e[9]; L.forwardZ.value = -e[10]; L.upX.value = e[4]; L.upY.value = e[5]; L.upZ.value = e[6]; } else { L.setPosition(e[12], e[13], e[14]); L.setOrientation(-e[8], -e[9], -e[10], e[4], e[5], e[6]); } }
}
