// The mixer: which file plays, how loud, from where, and what gives way when too much happens at once.
// assets/sfx/list.json says which files there are. A name that is not in it stays silent, so a missing file never stops the game.

/** The balance of the whole game. Every file is made equally loud, so these numbers decide: [dB, least seconds between two, metres it carries before it starts to fade, how far the pitch wanders, dB the music steps back].
    A name can stand for a family: slash plays slash_a or slash_b, step_grass any of its four. */
export const MIX = {
  // attacks: letting go, and landing
  maul_swing: [-11, .10, 4.5, .05], maul_hit: [-8, .08, 5.5, .05], bow_shot: [-9, .07, 5, .04], arrow_hit: [-9, .06, 5, .05], ember_shot: [-10, .07, 5, .05], ember_hit: [-10, .06, 5, .05], tide_shot: [-10, .07, 5, .05], tide_hit: [-9, .06, 5, .05], slash: [-11, .06, 4.5, .05],
  dagger_throw: [-10, .06, 5, .04], dagger_hit: [-9, .05, 6, .035], dagger_draw: [-22, .10, 2, .03], spark_shot: [-9, .07, 5, .05], spark_hit: [-9, .06, 5, .06], bolt_throw: [-9, .07, 5.5, .04], bolt_hit: [-8, .06, 6, .04], hit_flesh: [-14, .07, 4, .07], hit_armor: [-16, .07, 4, .06], hit_crit: [-8, .10, 6, .03],
  // creeps, beasts, war machines
  creep_sword: [-18, .10, 3.5, .07], creep_magic: [-18, .12, 3.5, .06], creep_death_a: [-15, .12, 4, .06], creep_death_b: [-15, .12, 4, .06], siege_fire: [-9, .25, 7, .05], siege_hit: [-9, .20, 7, .06], boar_attack: [-14, .22, 4, .07], brute_attack: [-11, .25, 5, .06], brute_hit: [-9, .20, 5.5, .06], brute_death: [-7, .20, 7, .05], boar_death: [-12, .15, 5, .07], boss_claw: [-7, .25, 7, .05], boss_hit: [-6, .20, 7, .05], boss_lift: [-5, .50, 11, .02], boss_roar: [-1, 2, 16, .03, 3], boss_slam: [-3, .4, 10, .04, 4], boss_death: [0, 2, 16, .02, 4],
  beat: [-17, .5, 5, .01], tower_shot: [-9, .10, 8, .04], tower_hit: [-9, .09, 7, .05], tower_fall: [0, .5, 16, .04, 5], heart_fall: [2, 3, 40, 0, 9],
  // abilities
  shockwave: [-5, .1, 7, .03], bull_rush: [-6, .1, 6, .03], stoneskin: [-8, .1, 5, .03], worldbreaker: [1, .1, 11, .02, 5], piercing_shot: [-5, .1, 8, .03], tumble: [-10, .1, 4.5, .05], quickdraw: [-10, .1, 4.5, .03], arrow_rain: [-3, .42, 8, .06], fireball: [-7, .1, 6, .04], fireball_hit: [-3, .1, 8, .04], fire_pillar: [-3, .1, 8, .03], flicker: [-7, .1, 6, .03], meteor_call: [-4, .2, 12, .02], meteor_hit: [2, .2, 15, .02, 6],
  mend: [-6, .1, 6, .02], undertow: [-6, .1, 6, .04], bubble: [-9, .1, 5, .03], monsoon: [-7, 0, 8, 0], shadowstep: [-7, .1, 5, .03], veil: [-11, .1, 4.5, .02], knife_fan: [-7, .1, 6, .04], final_cut: [-3, .1, 7, .02, 3], cloak: [-10, .3, 4, .03], backstab: [-8, .12, 5, .05], smoke_bomb: [-4, .1, 7, .03], lurk: [-13, 1, 3, .08], thorn_note: [-8, .08, 6, .03], blink_out: [-9, .08, 6, .03], blink_in: [-9, .08, 6, .03], high_c: [-4, .1, 9, .02], crescendo: [0, .1, 11, .02, 5],
  sparkler: [-6, .1, 6, .04], fuse: [-8, .1, 6, .04], ground_shell: [-3, .1, 9, .04], fever: [-17, .1, 3, .05], grand_finale: [2, .1, 14, .02, 6], sky_chain: [-6, .1, 8, .04], thunderbolt: [-1, .1, 12, .03, 4], eagle_leap: [-7, .1, 6, .03], leap_land: [-5, .1, 7, .04], storm_call: [-3, .2, 14, .02], storm_strike: [2, .08, 16, .05, 6],
  flame_shot: [-10, .07, 5, .05], flame_hit: [-10, .06, 5, .05], ember_wave: [-6, .1, 7, .03], warmth: [-13, .18, 4.5, .04], hearth_light: [-6, .1, 7, .03], hearth: [-11, 0, 5, 0], firefly: [-8, .1, 6, .04], flare_on: [-2, .1, 11, .02, 4], solar_flare: [-5, 0, 10, 0],
  sea_shot: [-10, .07, 5, .05], sea_hit: [-9, .06, 5, .05], riptide: [-6, .1, 7, .04], riptide_pull: [-6, .1, 6, .04], pod: [-8, .1, 6, .03], deep_song: [-3, .1, 14, .02, 4], leviathan_rise: [-3, .2, 14, .02], leviathan: [2, .2, 16, .02, 6],
  page_shot: [-10, .07, 5, .05], page_hit: [-9, .06, 5, .05], foretell: [-8, .1, 6, .03], fate: [-4, .1, 8, .03], echoes: [-8, .1, 6, .02], echo_end: [-13, .1, 5, .04], revision: [-7, .1, 6, .03], rewrite: [-5, .1, 7, .04], golden_page: [-1, .1, 12, .02, 5], grace_end: [-13, .15, 5, .03],
  seed_shot: [-10, .07, 5, .05], seed_hit: [-10, .06, 5, .06], leaves: [-15, .1, 3, .04], bramble: [-5, .1, 7, .04], roots: [-10, 0, 7, 0], rootburst: [-5, .1, 8, .03], grove: [-4, .1, 9, .03], wither: [-17, .12, 4.5, .07], twig_hit: [-15, .1, 4, .07], stag_call: [-1, .1, 14, .02, 4], stag_hit: [-4, .1, 9, .04], stag_end: [-10, .1, 7, .03],
  // what the things from the shop do. The loud ones are the rare ones
  cord_leap: [-11, .10, 6.5, .05], maul_quake: [-6, .15, 7.5, .05], flint_load: [-15, .06, 3, .04], flint_strike: [-8, .08, 6, .05], frost_bite: [-15, .25, 4, .07], tome_burn: [-13, .25, 4.5, .07], quills: [-13, .15, 4.5, .07], idol_gulp: [-7, .2, 7, .02], candle_hold: [-5, .3, 9, .01, 3], boat_bell: [-6, .3, 14, .01], frog_spring: [-8, .2, 6.5, .03], crown_back: [-11, .2, 5, .01], chain_link: [-11, .2, 5, .02], chain_break: [-7, .2, 6, .03], owl_eyes: [-12, .3, 5, .02], heart_beat: [-10, .3, 4, .01], banner_flap: [-13, .3, 5, .05],
  coal_shot: [-8.5, .07, 5.5, .05], coal_hit: [-8, .06, 5.5, .05], drop_shot: [-9, .07, 5, .05], drop_hit: [-8, .06, 5.5, .05], rock_shot: [-9, .07, 5.5, .05], rock_hit: [-8, .06, 6, .05], gust_shot: [-9, .07, 5, .05], gust_hit: [-8, .06, 5.5, .05], coal_up: [-17, .3, 2, .05], drop_up: [-17, .3, 2, .05], rock_up: [-17, .3, 2, .05], gust_up: [-18, .3, 2, .05],
  furnace_breath: [-7, .1, 7, .03], furnace: [-7.5, .1, 9, .03, 3], furnace_fly: [-5, 0, 9, 0], furnace_burst: [-1, .1, 13, .03, 5], scorch: [-12, 0, 5, 0], bones_apart: [-6, .1, 6, .04], high_water: [-4.5, .1, 8, 0], wave_break: [-4, .1, 10, .03, 3], bones_click: [-5.5, .1, 5, .04], stone_hands: [-3, .1, 10, .03], slow_clap: [-.5, .1, 14, .02, 6], crumble: [-8, .1, 7, .04],
  winds_come: [0, .2, 14, .02, 4], winds: [-7, 0, 10, 0], winds_end: [-8, .2, 10, .02], winds_lift: [-8, .18, 7, .06], winds_drop: [-5, .12, 8, .06], winds_fire: [-12, 0, 9, 0], winds_water: [-12, 0, 9, 0], winds_stone: [-12, 0, 9, 0], storm_fire: [-7.5, .2, 13, .02, 4], storm_water: [-8, .2, 13, .02, 4], storm_stone: [-10, .2, 13, .02, 4],
  // the match around you
  gold: [-16, .35, 4, .10], buy: [-10, .1, 4, .03], level_up: [-9, .3, 4, 0], learn: [-10, .1, 4, .02], denied: [-13, .15, 3, .02], press: [-11, .04, 3, .02], touch: [-21, .05, 3, .03], war_horn: [-8, 2, 20, 0, 3], rune: [-10, .1, 6, .02], recall: [-13, 0, 5, 0], arrive: [-10, .1, 6, .02], respawn: [-10, .1, 6, .02], self_death: [-4, .5, 5, 0, 8], hero_kill: [-6, .2, 6, .01, 4], ally_death: [-11, .2, 6, .01],
  step_grass: [-23, .09, 2.5, .08], step_stone: [-23, .09, 2.5, .07], step_water: [-21, .09, 2.5, .08], amb_forest: [-22], amb_dusk: [-22], amb_river: [-19], amb_fountain: [-16],          // these four after being evened out by their average, not by their loudest bird
};
/** The beasts of the camps with a voice of their own (VOICE in vfx.js), and how much softer than the great ones each is: the small come in threes and fours. CRIES: what they say, [dB, least seconds between two, metres before it fades, how far the pitch wanders] */
export const VOICED = { barkram: 0, gloamcap: 0, hummock: 0, ramlet: -4, bramblehare: -4, cairnling: -4 }, CRIES = { notice: [-10, .1, 6, .03], blow: [-9, .15, 5.5, .05], blow_b: [-9, .15, 5.5, .05], deed: [-7, .3, 7, .03], hurt: [-14, .25, 4.5, .06], death: [-7, .15, 6.5, .04] };
for (const n in VOICED) for (const w in CRIES) { const [db, gap, m, wander] = CRIES[w]; MIX[n + '_' + w] = [db + VOICED[n], gap, VOICED[n] ? m * .75 : m, wander]; }
/** music, and how loud people talk: the herald, your own hero, everyone else */
const TUNE = { menu: -12, battle: -15, peril: -13, victory: -6, defeat: -6 }, TALK = { herald: -5, own: -6, other: -4 };
const REST = [-9, .06, 5, .04], NONE = {}, MOST = 26, NEAR3D = 6, FAINT = -44, amp = d => 10 ** (d / 20), clamp = (v, a, b) => v < a ? a : v > b ? b : v;
/** what is fetched first when it is not your own hero's */
const FIRST = [/^(press|touch|denied|hit_|step_|learn|war_horn)/, /^(creep|siege|tower|gold|buy|level|rune|recall|arrive|respawn|self|hero_k|ally|blink)/, /^(?!amb_)/, /./];

/** The beat of a heart is no file: two soft strokes of a deep drum, the second a little lower, as js/places.js lets it swell */
const beat = c => { const r = c.sampleRate, b = c.createBuffer(1, r * 1.3 | 0, r), d = b.getChannelData(0); for (const [at, f, k] of [[.10, 92, .8], [.68, 74, .6]]) { let p = 0; for (let i = 0, n = r * .6; i < n; i++) { const t = i / r, e = Math.min(1, t / .025) * Math.exp(-t * 9) * Math.min(1, (.6 - t) * 12); p += 6.28319 * f * (1 + .5 * Math.exp(-t * 26)) / r; d[(at * r | 0) + i] += k * e * (Math.sin(p) + .35 * Math.sin(2 * p) + .12 * Math.sin(3 * p)) * .6; } } return b; };
export class Sfx {
  constructor() {
    Object.assign(this, { list: null, jobs: [], busy: 0, pool: {}, last: {}, live: [], late: [], idle: [[], [], []], held: new Map(), beds: {}, words: {}, said: {}, lines: [], score: {}, tuneN: '', playing: null, ear: { x: 0, y: 0, z: 0 }, size: 1, roll: 1.15, vr: false, warm: 0, talkT: 0, mouth: 0, chat: 0, dk: { v: 0, t: 0 }, who: '', mine: [], muted: false }); try { this.muted = localStorage.getItem('wartable-mute') === '1'; } catch { }
    document.addEventListener('visibilitychange', () => { if (this.ctx && !this.vr && !this.muted) document.hidden ? this.ctx.suspend() : this.ctx.resume(); });
  }
  get now() { return this.ctx.currentTime; }
  /** Browsers only allow sound after a press, so this runs from the first one. */
  start() {
    if (this.muted) return; if (this.ctx) { if (this.ctx.state !== 'running') this.ctx.resume(); return; } const C = window.AudioContext || window.webkitAudioContext; if (!C) return; const c = this.ctx = new C(), bus = (to, v = 1) => { const g = c.createGain(); g.gain.value = v; g.connect(to); return g; };
    // Everything meets one fast limiter, so nothing ever clips. Chrome lifts what is quiet by 3.5 dB behind it, and the bus in front takes that back.
    const l = c.createDynamicsCompressor(); l.threshold.value = -8; l.knee.value = 6; l.ratio.value = 20; l.attack.value = .002; l.release.value = .16; l.connect(c.destination); this.out = bus(l, amp(-3.5)); this.fx = bus(this.out); this.voice = bus(this.out); this.bed = bus(this.out); this.amb = bus(this.bed); this.music = bus(this.bed); slow(c.listener); this.pool.beat = [{ b: beat(c), db: 0 }]; if (this.vr) this.warmUp(); this.fill();
  }
  mute(on) {
    this.muted = on; try { localStorage.setItem('wartable-mute', on ? '1' : '0'); } catch { } const c = this.ctx; if (!on) { this.start(); if (c) { this.out.gain.setTargetAtTime(amp(-3.5), c.currentTime, .05); this.fill(); } return; } if (!c) return;
    this.hush(); for (const e of [...this.live]) this.cut(e); this.out.gain.setTargetAtTime(0, c.currentTime, .02); setTimeout(() => { if (this.muted) c.suspend(); }, 150);          // a sleeping mixer costs nothing
  }

  // ---------------------------------------------------------------- files
  /** Four at a time: what your hands and feet do, then the fight, then the rest, then voices, and music last of all. Effects may come before the first press, so even that one is heard. */
  async fill() {
    if (this.muted) return; if (!this.list) { this.list = { sfx: {}, music: {}, voice: {} }; let L = null; for (let i = 0; i < 4 && !L; i++) { if (i) await new Promise(r => setTimeout(r, 900 * i)); L = await fetch(at('list.json'), { cache: 'no-cache' }).then(r => r.ok ? r.json() : null).catch(() => null); } Object.assign(this.list, L); const { sfx, voice } = this.list, music = this.list.music = Object.fromEntries(Object.entries(this.list.music).map(([n, e]) => [n.replace(/^music_/, ''), e])), J = this.jobs;
      for (const n in sfx) { const k = sfx[n].n || 1; for (let i = 0; i < k; i++) J.push({ k: 'sfx', n, i, f: k > 1 ? `${n}_${i + 1}` : n }); } for (const w in voice) for (const l in voice[w]) J.push({ k: 'voice', n: w, id: w + '_' + l, f: `voice/${w}_${l}` }); for (const n in music) J.push({ k: 'music', n, f: 'music_' + n }); this.rank(); }
    for (let i = this.busy; i < 4; i++) this.work();
  }
  async work() {
    this.busy++; while (!this.muted && this.jobs.length && (this.ctx || this.jobs[0].r < 6)) { const j = this.jobs.shift(); try {
      const r = await fetch(at(j.f + '.mp3')); if (!r.ok) throw r.status; const a = await r.arrayBuffer(); if (j.k === 'music') { this.score[j.n] = a; continue; } const quiet = j.k === 'voice' || j.n.startsWith('amb_'), b = await decode(a, quiet ? 32000 : 48000); if (j.k === 'voice') { this.words[j.id] = b; continue; }
      const { db = 0, loop } = this.list.sfx[j.n], t = { b, db, loop }, f = j.n.replace(/_(\d|[a-z])$/, ''); (this.pool[j.n] ||= []).push(t); if (f !== j.n && !this.list.sfx[f] /* what has a file of its own is no family */) (this.pool[f] ||= []).push(t); const L = this.late; this.late = []; for (const l of L) this.play(...l);
    } catch { if (!j.again) { j.again = true; this.jobs.push(j); } } }          // one more try at the very end
    this.busy--;
  }
  rank() { const own = n => this.mine.findIndex(m => n === m || n.startsWith(m + '_')); for (const j of this.jobs) { const o = j.k === 'sfx' ? own(j.n) : -1; j.r = j.k === 'music' ? 9 : j.k === 'voice' ? j.n === 'herald' || j.n === this.who ? 5 : 6 : (o >= 0 ? (o < 2 ? 0 : 1) : FIRST.findIndex(q => q.test(j.n)) + (o < 0 ? .5 : 0)) + j.i * .1; } this.jobs.sort((a, b) => a.r - b.r); }
  /** who you are: key, and the names of your own sounds, the attack first. They jump the queue */
  hero(who, mine) { this.who = who; this.mine = mine; this.rank(); }

  // ---------------------------------------------------------------- one sound
  /** pos: where in the world, or nothing for a sound in your own ears. o: { own: yours, so it is never dropped, rate, gap, wait: seconds it may come late when its file is still on the way,
      land: its loudest moment falls then, by starting late or skipping ahead. by: it is over by then. crowd: the first letters of all who make a crowd with it } */
  play(n, db = 0, pos = null, o = NONE) {
    const c = this.ctx; if (!c || this.muted) return; const t = c.currentTime, m = MIX[n] || REST, T = this.pool[n]; if (!T) { const u = o.until || o.wait && t + o.wait; if (u > t) this.late.push([n, db, pos, { ...o, until: u }]); return; }
    const own = !pos || o.own, L = this.last[n] ||= { t: -9, v: 0, i: -1 }, E = this.ear; let lv = m[0] + db, d = 0, v = lv; if (pos) { d = Math.hypot(pos.x - E.x, pos.y - E.y, pos.z - E.z); const r = m[2] * this.size; lv -= 1.2 * Math.max(0, d / r - 5); v = lv + 20 * Math.log10(r / (r + this.roll * Math.max(0, d - r))); if (!(v >= FAINT)) return; }          // nor anything whose place makes no sense. Past five times its reach a sound dies away faster, so the other lanes stay out of your ears
    if (t - L.t < (o.gap ?? m[1]) && v < L.v + 4) return;          // not twice at once, unless the new one is much nearer
    if (o.crowd) { let q = 1; for (const e of this.live) if (t < e.t + e.d * .8 && e.n.startsWith(o.crowd)) q += 10 ** ((e.v - v) / 10); q = 10 * Math.log10(q); lv -= q; v -= q; }          // each finds the others sounding and is softer by what they already give: four together are 2 or 3 dB louder than one, not 6
    if (this.live.length >= MOST) { let q = null, w = 1e9; for (const e of this.live) if (!e.own) { const s = e.v - 14 * (t - e.t) / e.d; if (s < w) { w = s; q = e; } } if (q && (own || w < v)) this.cut(q); else if (!own) return; }
    let i = Math.random() * T.length | 0; if (i === L.i && T.length > 1) i = (i + 1) % T.length; L.t = t; L.v = v; L.i = i; const k = T[i], rate = (o.rate || 1) * (1 + (Math.random() * 2 - 1) * m[3]); let wait = 0, from = 0; const mark = o.land ?? o.by; if (mark !== undefined) { const h = loud(k)[0] / rate; if (h > mark) from = (h - mark) * rate; else if (o.by === undefined) wait = mark - h; }
    const near = !!pos && this.vr && this.warm && t > this.warm && d < 14 && this.live3d() < NEAR3D, q = this.chain(pos ? near ? 2 : 1 : 0), G = q.g.gain, lvl = amp(lv + k.db - (near ? 3.5 : 0)), s = c.createBufferSource(), a = t + wait; s.buffer = k.b; s.playbackRate.value = rate; G.cancelScheduledValues(0); G.setValueAtTime(from ? 0 : lvl, t); if (from) G.linearRampToValueAtTime(lvl, t + .006); if (o.by !== undefined) G.setTargetAtTime(0, t + o.by, .05);
    if (pos) { q.f.frequency.value = this.size === 1 && d > 9 ? clamp(16000 * 9 / d, 1700, 16000) : c.sampleRate / 2; q.p.refDistance = m[2] * this.size; q.p.rolloffFactor = this.roll; put(q.p, pos); } s.connect(q.g);
    const e = { n, s, g: q.g, v, own, near, t: a, d: Math.min(o.by ?? 99, (k.b.duration - from) / rate) }; this.live.push(e); s.onended = () => { s.disconnect(); this.idle[q.kind].push(q); this.gone(e); }; s.start(a, from); if (o.by !== undefined) s.stop(t + o.by + .35); if (m[4] && v > -18) this.duck(-m[4], Math.min(2.2, e.d * .6));
  }
  /** What a sound goes through: a level, and if it has a place also a filter and a direction. They are kept and used again, because making them costs far more than playing.
      kind: 0 in your ears, 1 somewhere, 2 somewhere and really in 3D */
  chain(kind) { return this.idle[kind].pop() || this.make(kind); }
  make(kind) { const c = this.ctx, g = c.createGain(), q = { kind, g }; if (kind) { const f = q.f = c.createBiquadFilter(); f.type = 'lowpass'; f.Q.value = .5; q.p = this.panner(this.ear, 1, kind === 2); g.connect(f).connect(q.p).connect(this.fx); } else g.connect(this.fx); return q; }
  gone(e) { const i = this.live.indexOf(e); if (i >= 0) this.live.splice(i, 1); }
  cut(e, s = .03) { const t = this.now, g = e.g.gain; g.cancelScheduledValues(t); g.setTargetAtTime(0, t, s / 3); e.s.stop(t + s * 2); this.gone(e); }
  live3d() { let n = 0; for (const e of this.live) if (e.near) n++; return n; }
  at(n, pos, db = 0, gap) { this.play(n, db, pos, gap === undefined ? NONE : { gap }); }
  ui(n, db = 0) { this.play(n, db); }
  /** a footfall. ground: grass, stone or water (true also means water). light: in boots, they sound lighter */
  foot(pos, ground = 'grass', own = true, light = false) { this.play('step_' + (ground === true ? 'water' : ground || 'grass'), own ? 2 : -3, own ? null : pos, light ? { rate: 1.12 } : undefined); }

  // ---------------------------------------------------------------- where things are
  /** life size (true) or table size */
  room(big) { if (this.size === (big ? 1 : .3)) return; this.size = big ? 1 : .3; this.roll = big ? 1.15 : .9; for (const k of this.held.keys()) this.release(k); }
  panner(pos, ref, near) { const p = this.ctx.createPanner(); slow(p); p.panningModel = near ? 'HRTF' : 'equalpower'; p.refDistance = ref; p.rolloffFactor = this.roll; put(p, pos); return p; }
  /** In a headset the few sounds nearest to you come from their real direction, above and behind included. The browser needs a moment before it can do that. */
  headset(on) { if (on === this.vr) return; this.vr = on; if (!this.ctx) return; if (!this.muted) this.ctx.resume(); if (on && !this.warm) this.warmUp(); }
  /** the headset is off your head: nothing sounds until you put it back on */
  sleep(on) { if (this.ctx && !this.muted) on ? this.ctx.suspend() : this.ctx.resume(); }
  warmUp() { for (let i = 0; i < NEAR3D; i++) this.idle[2].push(this.make(2)); this.warm = this.now + 1.5; }
  listen(m) {
    const c = this.ctx; if (!c || this.muted) return; const L = c.listener, e = m.elements, E = this.ear, t = c.currentTime; E.x = e[12]; E.y = e[13]; E.z = e[14]; if (L.positionX) { put(L, E); L.forwardX.value = -e[8]; L.forwardY.value = -e[9]; L.forwardZ.value = -e[10]; L.upX.value = e[4]; L.upY.value = e[5]; L.upZ.value = e[6]; } else { L.setPosition(e[12], e[13], e[14]); L.setOrientation(-e[8], -e[9], -e[10], e[4], e[5], e[6]); }
    if (this.lines.length && t > this.talkT) { this.talkT = t + .1; this.talk(); }
  }

  // ---------------------------------------------------------------- long sounds
  /** Something that lasts as long as its owner: call it again to move it, release it by the same key. from: seconds into it. span: how long it has to last. If it has swelled and gone well before that, it comes once more and swells into the end */
  hold(key, n, db = 0, pos = null, from = 0, span = 0) {
    const c = this.ctx, o = this.held.get(key); if (o) { if (o.p && pos) put(o.p, pos); return; } const T = this.pool[n]; if (!c || this.muted || !T) return; const k = T[Math.random() * T.length | 0], m = MIX[n] || REST, t = c.currentTime, g = c.createGain(), p = pos && this.panner(pos, m[2] * this.size), q = [], late = span - from - loud(k)[1];
    const go = (at, off) => { const s = c.createBufferSource(); s.buffer = k.b; if (k.loop) { s.loop = true; s.loopStart = .25; s.loopEnd = .25 + k.loop; } s.connect(g); s.start(at, off); q.push(s); }; g.gain.value = 0; g.gain.setTargetAtTime(amp(m[0] + db + k.db), t, .06); (p ? g.connect(p) : g).connect(this.fx); this.held.set(key, { q, g, p });
    if (k.loop || from < k.b.duration) go(t, k.loop ? from ? .25 + from % k.loop : Math.max(.25, loud(k)[0]) : from); if (late > .8) go(t + late, 0); if (q.length) q[q.length - 1].onended = () => (p || g).disconnect();
  }
  release(key, s = .25) { const e = this.held.get(key); if (!e) return; this.held.delete(key); const t = this.now; e.g.gain.cancelScheduledValues(t); e.g.gain.setTargetAtTime(0, t, s / 3); for (const x of e.q) x.stop(t + s * 2); }
  /** the match is over or a new one begins: nothing old goes on sounding or waits to be said */
  hush() { for (const k of this.held.keys()) this.release(k, .1); this.lines = []; this.late = []; this.said = {}; }
  /** The place you stand in: v is how strongly you hear it, 0 to 1. Slow, so walking from one wood into the other is never a cut. */
  surround(n, v, pos, id = n) {
    const c = this.ctx; if (!c || this.muted) return; const t = c.currentTime; let e = this.beds[id]; if (!e) { const T = this.pool[n]; if (v < .02 || !T) return; const k = T[0], s = c.createBufferSource(), g = c.createGain(), p = pos && this.panner(pos, 5); s.buffer = k.b; s.loop = true; s.loopStart = .25; s.loopEnd = .25 + (k.loop || k.b.duration - .5); g.gain.value = 0; s.connect(g); (p ? g.connect(p) : g).connect(this.amb); s.onended = () => (p || g).disconnect(); s.start(t, .25 + Math.random() * (s.loopEnd - .25)); e = this.beds[id] = { s, g, p, a: amp(MIX[n][0] + even(k)), v: 0, off: 0 }; }
    if (pos) put(e.p, pos); if (Math.abs(v - e.v) > .02 || v === 0 && e.v) { e.v = v; e.g.gain.cancelScheduledValues(t); e.g.gain.setTargetAtTime(v * e.a, t, 1.1); e.off = v ? 0 : t + 6; } if (e.off && t > e.off) { e.s.stop(); delete this.beds[id]; }
  }
  /** menu, battle and peril cross-fade and go round. victory and defeat play once. '' is silence */
  async tune(n, s = 4) {
    const c = this.ctx; if (!c || this.muted || n === this.tuneN || n && !this.score[n] && this.list.music[n]) return; if (!this.score[n]) n = ''; this.tuneN = n; const b = n && await decode(this.score[n].slice(0), 32000).catch(() => null), old = this.playing; if (this.tuneN !== n) return;          // only the one being heard is unpacked: a long piece fills 40 MB
    const t = c.currentTime; if (old) { this.playing = null; old.g.gain.cancelScheduledValues(t); old.g.gain.setTargetAtTime(0, t, s / 3.5); old.s.stop(t + s * 1.6); } if (!b) return; const { loop, db = 0 } = this.list.music[n], q = c.createBufferSource(), g = c.createGain(); q.buffer = b; if (loop) { q.loop = true; q.loopStart = .25; q.loopEnd = .25 + loop; }
    g.gain.value = 0; g.gain.setTargetAtTime(amp(TUNE[n] + db), t, loop ? s / 3.5 : .02); q.connect(g).connect(this.music); q.onended = () => g.disconnect(); q.start(t, loop ? .25 : 0); this.playing = { s: q, g, n };
  }
  /** a paused game hums on quietly */
  calm(on) { if (this.ctx && on !== this.isCalm) { this.isCalm = on; this.music.gain.setTargetAtTime(on ? .45 : 1, this.now, .4); } }
  /** music and surroundings step back for a voice or a big moment */
  duck(db, s) { const t = this.now, D = this.dk, g = this.bed.gain; if (t < D.t) { db = Math.min(db, D.v); s = Math.max(s, D.t - t); } D.v = db; D.t = t + s; g.cancelScheduledValues(t); g.setTargetAtTime(amp(db), t, .09); g.setTargetAtTime(1, t + s, .5); }

  // ---------------------------------------------------------------- voices
  /** who says which line. With a place it is said there and then, by somebody near you. Without one it is said in your ear: the herald and your own hero take turns, and a line that waited too long is dropped.
      o: { late: how many seconds it may wait, must: said even if somebody spoke a moment ago, first: before anything else that waits }. The same line is never said twice in a row */
  say(who, key, pos = null, o = NONE) {
    const c = this.ctx; if (!c || this.muted) return; const t = c.currentTime, id = who + '_' + key, w = this.list && this.list.voice[who]?.[key]; if (!w || t < (this.said[id] || 0) || who !== 'herald' && !o.must && t < this.chat) return; this.said[id] = t + (w.s || 2) + 3; if (who !== 'herald') this.chat = t + (w.s || 2) + 4;
    if (pos) { if (this.words[id]) this.speak(this.words[id], TALK.other, pos); return; } const l = { id, who, until: t + (o.late || 3) }; o.first ? this.lines.unshift(l) : this.lines.push(l); this.talk();
  }
  talk() { const t = this.now; if (t < this.mouth) return; this.lines = this.lines.filter(l => l.until > t); const i = this.lines.findIndex(l => this.words[l.id]); if (i < 0) return; const l = this.lines.splice(i, 1)[0], b = this.words[l.id]; this.mouth = t + b.duration + .15; this.speak(b, l.who === 'herald' ? TALK.herald : TALK.own); }
  speak(b, db, pos) { const c = this.ctx, s = c.createBufferSource(), g = c.createGain(), p = pos && this.panner(pos, 6 * this.size); s.buffer = b; g.gain.value = amp(db); s.connect(g); (p ? g.connect(p) : g).connect(this.voice); s.onended = () => (p || g).disconnect(); s.start(); this.duck(pos ? -3 : -6, b.duration); }
}
const at = f => new URL('../assets/sfx/' + f, import.meta.url), put = (p, v) => { if (p.positionX) { p.positionX.value = v.x; p.positionY.value = v.y; p.positionZ.value = v.z; } else p.setPosition(v.x, v.y, v.z); };
/** Works before the first press and off the main thread. At 32000 a second nobody misses anything in voices, wind or music behind a fight, and it takes a third less memory. */
const decode = (a, rate) => { const O = window.OfflineAudioContext || window.webkitOfflineAudioContext; let c; try { c = new O(1, 1, rate); } catch { c = new O(1, 1, 48000); } return c.decodeAudioData(a); };
/** Places are read once per block of sound, not once per sample: with the head moving every frame that would cost every panner dearly. */
const slow = p => { for (const k of ['positionX', 'positionY', 'positionZ', 'forwardX', 'forwardY', 'forwardZ', 'upX', 'upY', 'upZ', 'orientationX', 'orientationY', 'orientationZ']) try { if (p[k]) p[k].automationRate = 'k-rate'; } catch { } };
/** seconds into a take where it hits, and where it stops being loud: the first moment near its loudest, and the last */
const loud = k => { if (k.h) return k.h; const x = k.b.getChannelData(0), w = k.b.sampleRate * .005 | 0, E = []; let m = 0; for (let i = 0; i + w <= x.length; i += w) { let s = 0; for (let j = 0; j < w; j += 2) s += x[i + j] * x[i + j]; E.push(s); if (s > m) m = s; } let a = -1, b = 0; E.forEach((s, i) => { if (a < 0 && s >= m * .5) a = i; if (s >= m * .25) b = i; }); return k.h = [Math.max(0, a) * .005, b * .005]; };
/** dB that bring a bed to the same average loudness as every other */
const even = k => { const x = k.b.getChannelData(0); let s = 1e-9, c = 1; for (let i = 0; i < x.length; i += 3) { s += x[i] * x[i]; c++; } return clamp(-21.5 - 10 * Math.log10(s / c), -12, 12); };
