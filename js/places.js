// The places of the field: both hearts, both pools with their statues, the two caves, the waking stones of the camps, and towers and barracks as soon as their new bodies are packed.
// Shapes and paint come from tools/art/places.py (assets/fp/places.*). Nothing in here changes the match: all that one sees is read from its plain values (and a tower that falls gets `fallD` for js/vfx.js: which way it lies, in tenths of a radian).
//
//   D = await loadPlaces(get, tx, renderer)                    in loadField; get and tx as they stand there. Without a renderer the caller fills the two sheets himself: D.sheets.a and .b, as he does with tiles
//   P = new Places(D, { root, big: true, hAt, detail, faces })  on the field, in metres. hAt(x, y): height of the ground, all three in paces. detail: assets/detail.png. faces: `at` of world.json, which way the buildings look; without it they look along their lane as the packer worked it out
//       P.frame(sim, dt, { eye, fwd, quality })                every picture. quality 1 to .35: what goes first when a headset is slow is shafts, mist, steam and specks
//   T = new Places(D, { root: board, big: false, hAt, detail }) on the war table, in paces
//       T.frame(sim, dt, { focus, lim, near })                 focus { x, y } the middle of what is seen, lim how far one sees round it, near: close enough for the middle shapes
//       .has(b) -> true                                        this building of sim.builds, standing or fallen, is drawn in here: always hearts and pools (with their water and kerbs), towers and barracks once their bodies are packed
//       .on = (what, side, n, b) => {}                         for sounds: 'beat' (side), 'lost' (side, how many of the seven are gone), 'end' (side), 'wake' and 'sleep' (cave 0 or 1), 'open' and 'shut' (camp), 'ruin' (side, 1 or 2: the tower or barracks b loses a third)
//       .shot(b) -> THREE.Vector3                              where a shot of this pool or tower leaves
//       .tris, .calls, .little                                 what the last picture took: triangles, draws, and the small lights among them
//       .dispose()                                             before another view takes its place
//   solids(D) -> [{ what, side, x, y, r }]                     every circle nobody can walk through, in paces
//
// What is read of the match: builds[] { kind, team, x, y, hpf, alive, tier, arm, flash }, camps[] { live, t }, boss { slam, x, y }, bossT, den, time.
import { THREE, G, tableMat, FINISH, SOFT } from './gfx.js';
import { W, mat } from './world.js';
import { K, U } from './data.js';
import SIZES from './sizes.js';
import { Lists, Page, reads } from './herd.js';

const TAU = Math.PI * 2, clamp = (v, a, b) => v < a ? a : v > b ? b : v, ease = t => t * t * (3 - 2 * t), S = (a, b, v) => ease(clamp((v - a) / (b - a), 0, 1)), mix = (a, b, t) => a + (b - a) * t;
const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), rgb = h => [1, 3, 5].map(i => (parseInt(h.slice(i, i + 2), 16) / 255) ** 2.2), vec = h => V3(...rgb(h));
/** a number between 0 and 1 for every number, always the same */
const chance = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

// ---------------------------------------------------------------- opening the packed shapes (Bin in tools/art/places.py)
/** differences in planes of bytes: n points, k numbers each, the c-th times q[c] */
const open16 = (B, o, n, k, A, q) => { for (let c = 0; c < k; c++, o += 2 * n) { let v = 0; for (let i = 0; i < n; i++) { const z = B[o + i] | B[o + n + i] << 8; v = v + (z >>> 1 ^ -(z & 1)) << 16 >> 16; A[i * k + c] = v * q[c]; } } };
const open8 = (B, o, n, k, A, q, plain) => { for (let c = 0; c < k; c++, o += n) { let v = 0; for (let i = 0; i < n; i++) { v = v + B[o + i] & 255; A[i * k + c] = Math.min(plain ? 255 : 127, (plain ? v : v << 24 >> 24) * q[c]); } } };
const openI = (B, o, n) => { const I = new Uint16Array(n); let top = 0; for (let i = 0; i < n; i++) { const c = B[o + i] | B[o + n + i] << 8; I[i] = top - c; if (!c) top++; } return I; };
/** one packed shape as buffers for the graphics card. round: how it stands in the sun comes in eight bits, one for each direction the sun can have for it */
function open(B, d, round) {
  const n = d.n, p = new Int16Array(n * 4), nm = new Int8Array(n * 4), uv = new Uint16Array(n * 2), x = new Uint8Array(n * 4), total = d.lod.reduce((a, l) => Math.max(a, l[0] + l[1]), 0), q = round ? 1 : 4;
  open16(B, d.p, n, 4, p, [d.q, d.q, d.q, 1]); open8(B, d.nm, n, 4, nm, [2, 2, 2, 4]); open16(B, d.uv, n, 2, uv, [8, 8]); open8(B, d.x, n, 4, x, [1, 4, q, q], true);
  const ip = new THREE.InterleavedBuffer(p, 4), im = new THREE.InterleavedBuffer(nm, 4), at = (b, k, o, one) => new THREE.InterleavedBufferAttribute(b, k, o, one);
  return { d, p, a: { position: at(ip, 3, 0, true), aK: at(ip, 1, 3, false), nrm: at(im, 3, 0, true), aO: at(im, 1, 3, true), uv: new THREE.BufferAttribute(uv, 2, true), aX: new THREE.BufferAttribute(x, 4) }, i: new THREE.BufferAttribute(openI(B, d.i, total), 1) };
}
const ROUND = /^(stone|tower|rax|rubble)/, geo = (s, kind = THREE.BufferGeometry) => { const g = new kind(); for (const k in s.a) g.setAttribute(k, s.a[k]); g.setIndex(s.i); return g; };
export async function loadPlaces(get, tx, renderer) {
  const o = { array: true, aniso: 4 }, [json, bin, a, b] = await Promise.all([get('fp/places.json', 'json'), get('fp/places.bin'), tx('places.a', o), tx('places.b', o)]), B = new Uint8Array(bin), shapes = {};
  if (renderer) for (const t of [a, b]) { renderer.initTexture(t); await t.userData.fill?.(renderer); }
  for (const n in json.things) { const j = json.things[n]; shapes[n] = open(B, j.mesh, ROUND.test(n)); if (j.cracks) shapes[n + ' cracks'] = open(B, j.cracks); if (j.table) shapes[n + ' table'] = open(B, j.table); }
  return { json, shapes, sheets: { a, b }, life: new Life(json) };
}
/** every circle nobody walks through, in paces, for the rules and the tests. high: how high the stone stands there, in metres */
export function solids(D) {
  const J = D.json || D, r = [], put = (what, side, at, j) => { const c = Math.cos(at[2]), s = Math.sin(at[2]); (j.solid || []).forEach(([x, z, q], i) => r.push({ what, side, x: at[0] + (c * x + s * z) / U, y: at[1] + (c * z - s * x) / U, r: q / U, high: j.tall?.[i] ?? 9 })); };
  for (const i of [0, 1]) { put('heart', i, J.at.heart[i], J.things[i ? 'heart_moon' : 'heart_sun']); put('pool', i, J.at.pool[i], J.things[i ? 'pool_moon' : 'pool_sun']); if (J.at.cave[i]) put('cave', i, J.at.cave[i], J.things.cave); }
  for (const s of J.stones || []) r.push({ what: 'stone', side: +(s[0] > s[1]), x: s[0], y: s[1], r: s[2], high: 1.6 * s[4] }); return r;
}

// ---------------------------------------------------------------- how the places live. No drawing in here: the field and the war table read the same numbers
const swell = (t, a, b) => t <= a || t >= b ? 0 : Math.sin(Math.PI * (t - a) / (b - a)) ** 2;
/** a beat: two soft swells within 1.2 s, then rest. t: seconds since it began */
export const beat = t => swell(t, 0, .62) + swell(t, .58, 1.2) * .8;
/** seconds from beat to beat: calm, below a third of its life, in the last seventh. Never faster */
export const PACE = hpf => hpf > 1 / 3 ? 3.2 : hpf > 1 / 7 ? 2.2 : 1.5;
const I4 = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1], PARTS = 20, eye4 = () => { const m = new Float32Array(PARTS * 16); for (let i = 0; i < PARTS; i++) m.set(I4, i * 16); return m; };
const M1 = new THREE.Matrix4(), M2 = new THREE.Matrix4(), Q1 = new THREE.Quaternion(), Q2 = new THREE.Quaternion(), T1 = V3(), T2 = V3(), T3 = V3(), E1 = new THREE.Euler();
/** piece k turns by q round the point p, grows s-fold and moves by t */
const place = (pm, k, p, q, s, t) => { T1.set(s, s, s); M1.compose(T2.set(0, 0, 0), q, T1); T3.set(p[0], p[1], p[2]).applyMatrix4(M1); M1.elements[12] = p[0] + t.x - T3.x; M1.elements[13] = p[1] + t.y - T3.y; M1.elements[14] = p[2] + t.z - T3.z; pm.set(M1.elements, k * 16); };
/** how long the end of a heart takes until nothing moves any more */
export const END = 8;
class Heart {
  constructor(j, at, side) {
    Object.assign(this, { j, side, at, pm: eye4(), pl: new Float32Array(PARTS).fill(1), first: true, t: chance(side + 3) * 9, tb: side ? 1.4 : 0, b: 0, end: -1, dead: false, hp: 1, seen: 0, dust: [], crack: [0, 0], lost: new Float32Array(8).fill(-1), grey: 0, own: 1, ring: -1, ground: 1, run: -1, low: 0 });
    this.c = j.sockets?.heart || [0, 3.78, 0]; this.home = j.sockets?.heart_home || this.c; this.ball = { p: this.c.slice(), r: .735, light: 1 }; this.dir = {}; let lo = 9, hi = 0;
    for (let k = 1; k < 8; k++) { const p = this.pivot(k); lo = Math.min(lo, p[1]); hi = Math.max(hi, p[1]); } for (let k = 1; k < 8; k++) { const p = this.pivot(k), d = V3(p[0] - this.c[0], p[1] - this.c[1], 0).normalize(); this.dir[k] = d; d.late = .15 + .1 * (1 - (p[1] - lo) / Math.max(hi - lo, .1)); }
    this.turn = {}; if (j.home) for (const k in j.home) { const t = j.home[k].turn; this.turn[k] = new THREE.Quaternion().setFromRotationMatrix(M1.set(t[0][0], t[0][1], t[0][2], 0, t[1][0], t[1][1], t[1][2], 0, t[2][0], t[2][1], t[2][2], 0, 0, 0, 0, 1)); }
  }
  pivot(k) { return this.j.pivots?.[k] || this.c; }
  /** dust where a piece bursts. big: half its size */
  burst(p, big, life = 1.7) { this.dust.push({ p, big, t: 0, life, side: this.side, seed: this.dust.length * 7 + (this.t * 10 | 0) }); if (this.dust.length > 14) this.dust.shift(); }
  /** hpf: 0 to 1, alive: it stands */
  step(dt, hpf, alive, on) {
    const { j, side, pm, pl, ball } = this, sun = !side, now = this.t += dt; this.hp = alive ? hpf : 0; const gone = alive ? Math.min(6, Math.floor((1 - hpf) * 7 + 1e-6)) : 7;
    if (this.first) { this.first = false; for (let k = 1; k <= gone && alive; k++) this.lost[k] = 9; this.crack = [+(hpf <= 2 / 3), +(hpf <= 1 / 3)]; if (!alive) { this.end = 99; this.dead = true; } }
    if (!alive && !this.dead) { this.dead = true; this.end = 0; on('end', side, 7); } if (alive && this.dead) { this.dead = false; this.end = -1; this.lost.fill(-1); this.grey = 0; } if (this.end >= 0) this.end += dt; const e = this.end;
    // the beat. Its pace changes only between two beats, so none is ever cut short
    this.tb += dt; if (this.tb >= (this.every ||= PACE(hpf))) { this.tb -= this.every; this.every = PACE(hpf); if (e < 0) on('beat', side, 0); } const tb = this.tb, calm = e < 0 ? 1 : 1 - S(0, .4, e), B = l => beat(tb - l) * calm;
    this.low += ((alive && hpf < 1 / 3 ? 1 : 0) - this.low) * Math.min(1, dt * .7); for (const i of [0, 1]) this.crack[i] = Math.max(this.crack[i], Math.min(1, alive && hpf <= [2 / 3, 1 / 3][i] || !alive ? this.crack[i] + dt / 1.6 : 0));
    // light of its own: breathes with the ball by a seventh, goes out within the end
    const light = e < 0 ? 1 : mix(1 + .15 * swell(e, 0, 1.6), 0, S(1.2, 2.2, e)), b0 = this.b = B(sun ? 0 : .95); this.own = light; ball.light = light * (.93 + .14 * b0); pl.fill(light * (.93 + .14 * b0)); this.grey = e < 0 ? 0 : S(1.3, 2.4, e);
    // the ball
    ball.p = this.c.slice(); ball.p[1] += .03 * Math.sin(now * TAU / 5) * calm; ball.r = .735 * (1 + .05 * b0); this.ring = e < 0 ? (sun ? tb - .55 : tb) / 1.2 : -1; if (this.ring > 1) this.ring = -1; this.ground = light; this.run = e < 0 ? -1 : e - 2;
    // pieces that are lost: 0 to .8 s the light goes out, then it comes loose, sinks, and bursts 2.4 m above the ground
    for (let k = 1; k < 8; k++) {
      if (k <= gone && alive) { if (this.lost[k] < 0) { this.lost[k] = 0; on('lost', side, gone); } else this.lost[k] += dt; } else if (alive && this.lost[k] >= 0 && hpf > 1 - (k - .15) / 7) this.lost[k] = -1;
      const l = this.lost[k], p = this.pivot(k), t = T2.set(0, 0, 0).clone(), w = 6 + 2.6 * chance(k * 3 + side); let s = 1, q = Q1.identity(), glow = 1; t.y = (sun ? .024 : .05) * Math.sin(now * TAU / w + k * 1.7) * calm; if (!sun) q.setFromAxisAngle(T3.set(.35, .25, .9).normalize(), .052 * Math.sin(now * TAU / (w + 1) + k)); const out_ = B(sun ? this.dir[k].late : 1.15) * (sun ? .15 : -.17); t.addScaledVector(this.dir[k], out_);
      if (l >= 0 && e < 0) { glow = 1 - S(0, .9, l); const f = Math.max(0, l - .9), drop = Math.min(.9 * f * f, Math.max(0, (j.bits?.[k]?.[1] ?? p[1]) - 2.4)); t.y -= drop; t.addScaledVector(this.dir[k], sun ? .25 * S(0, 1, f) : .2 * S(0, 1, f)); q.multiply(Q2.setFromAxisAngle(T3.set(.2, 0, k & 1 ? -1 : 1).normalize(), .32 * S(0, 1.6, f))); const full = f > 0 && drop >= Math.max(0, (j.bits?.[k]?.[1] ?? p[1]) - 2.4) - .001; if (full && !(this.gone_ ||= {})[k]) { this.gone_[k] = l; if (l < 9) this.burst([(j.bits?.[k]?.[0] ?? p[0]) + t.x, 2.4, (j.bits?.[k]?.[2] ?? 0) + t.z], j.bits?.[k]?.[3] || .6); } s = this.gone_?.[k] !== undefined ? 1 - S(0, .18, l - this.gone_[k]) : 1; if (l >= 9) s = 0; }
      else { if (this.gone_) delete this.gone_[k]; if (e >= 0) [s, glow] = sun ? this.rayEnds(k, e, t, q, p) : this.shellEnds(k, e, t, q, p); }
      pl[k] = pl[0] * glow; place(pm, k, p, q, s, t);
    }
    if (sun) this.sunMoves(now, e, B); else this.moonMoves(now, e, B); for (const d of this.dust) d.t += dt; while (this.dust.length && this.dust[0].t > this.dust[0].life) this.dust.shift(); ball.light = Math.max(0, ball.light); return this;
  }
  /** the last breath of a ray: lost ones shine once more, then all drop one after the other */
  rayEnds(k, e, t, q, p) { const was = this.lost[k] >= 0, back = was ? S(0, .8, e) : 1, f = Math.max(0, e - 2.3 - .12 * k), top = Math.max(0, (this.j.bits?.[k]?.[1] ?? p[1]) - 2.4), drop = Math.min(1.1 * f * f, top); t.y -= drop; q.multiply(Q2.setFromAxisAngle(T3.set(.2, 0, k & 1 ? -1 : 1).normalize(), .4 * S(0, 1.4, f))); const at = 2.3 + .12 * k + Math.sqrt(top / 1.1); this.once(k, e, at, () => this.burst([(this.j.bits?.[k]?.[0] ?? p[0]) + t.x, 2.4, 0], .7)); return [back * (1 - S(at, at + .2, e)), was ? back : 1]; }
  /** the shells of the moon fly home, and for one breath it is whole. Then each goes with the part of the ball it lies on */
  shellEnds(k, e, t, q, p) { const h = this.j.home?.[k], was = this.lost[k] >= 0, back = was ? S(0, .7, e) : 1, f = S(.1, 1.15, e); if (h) { q.slerp(this.turn[k], f); t.set(mix(t.x, h.home[0] - h.now[0], f), mix(t.y, h.home[1] - h.now[1], f), mix(t.z, h.home[2] - h.now[2], f)); } return [back, 1]; }
  once(k, e, at, f) { if (e >= at && e < at + 1 && !(this.did ||= {})[k]) { this.did[k] = 1; f(); } }
  sunMoves(now, e, B) {
    const { pm, pl, ball, j } = this, c = this.c, q = Q1; q.setFromAxisAngle(T3.set(0, 0, 1), -now * TAU / 40); const shut = e < 0 ? 1 : 1 - S(1.3, 2.1, e); place(pm, 8, c, q, (1 + .055 * B(.08)) * Math.max(shut, .001), T2.set(0, ball.p[1] - c[1], 0).clone());
    if (e < 0) { for (let k = 11; k < 16; k++) pm.set(I4, k * 16); pm.set(I4, 160); return; } ball.r = mix(ball.r, .13, S(1.2, 2, e)); ball.light = mix(ball.light, 1.1, S(1.2, 2, e));          // the ball becomes a star
    const up = Math.max(0, e - 2.6); ball.p[1] = c[1] + .9 * up * up + .2 * up; ball.r = mix(ball.r, .3, S(2.6, 4, e)) * (1 - S(5.2, 7.6, e)); ball.light *= 1 - S(5.2, 7.4, e);
    for (let k = 11; k < 16; k++) { const f = j.fall?.[k - 10]; if (!f || f.stays) { pm.set(I4, k * 16); continue; } const o = f.out, a = Math.max(0, e - 2.6 - .08 * (k - 11)), lean = 1.15 * Math.min(1, .42 * a * a), sink = Math.min(f.middle[1] - .9, 1.5 * a * a), away = 1.5 * S(.2, 2.6, a), at = 4.5 + .17 * (k - 11), s = 1 - S(at, at + .35, e), t = V3(o[0] * away, -sink, o[2] * 2.2 * away); T3.set(o[2], 0, -o[0]).normalize(); if (T3.lengthSq() < .1) T3.set(1, 0, 0); q.setFromAxisAngle(T3, lean); this.once(k, e, at, () => this.burst([f.middle[0] + t.x, f.middle[1] + t.y, t.z], 1.1, 2)); place(pm, k, f.middle, q, Math.max(s, .001), t); }
    pm.copyWithin(160, 192, 208); pl[11] = Math.max(pl[0], .35 * S(2.6, 4, e));          // the leaves up there fall with part 2; one ember stays in the broken crown
  }
  moonMoves(now, e, B) {
    const { pm, pl, ball, j } = this, q = Q1; if (e < 0) { for (let k = 11; k < 20; k++) pm.set(I4, k * 16); return; } const f = S(.1, 1.1, e), h = this.home; ball.p = [mix(ball.p[0], h[0], f), mix(ball.p[1], h[1], f), mix(ball.p[2], h[2], f)]; ball.r *= 1 - S(1.2, 2, e);
    const out_ = { 11: [-1, .35], 12: [-.9, -.3], 13: [0, 0], 14: [.15, 1], 15: [1, .15] };
    for (let k = 11; k < 16; k++) { const p = j.fall_pivots?.[k - 10] || [0, 2, 0], [x, z] = out_[k], a = Math.max(0, e - 2.6 - .07 * (k - 11)), deep = k === 13, lean = deep ? 0 : 1.2 * Math.min(1, .38 * a * a), sink = deep ? 1.1 * S(0, 2.2, a) : Math.min(Math.max(p[1] - .75, 0), 1.35 * a * a), away = deep ? 0 : 1.25 * S(.2, 2.4, a), at = 4.6 + .16 * (k - 11), s = deep || k === 15 ? 1 : 1 - S(at, at + .4, e); q.setFromAxisAngle(T3.set(z, 0, -x || .01).normalize(), lean); const t = V3(x * away, -sink, z * away); if (s < 1 || e < at) this.once(k, e, at, () => s < 1 && this.burst([p[0] + t.x, .9, t.z], 1.2, 2)); place(pm, k, p, q, Math.max(s, .001), t); }
    if (e > 2.5) for (let k = 1; k < 8; k++) { const w = j.with?.[k] || 14; M1.fromArray(pm, k * 16); M2.fromArray(pm, w * 16).multiply(M1); pm.set(M2.elements, k * 16); pl[k] = 0; }
    const feet = ['left', 'right', 'small_left', 'small_right']; for (let i = 0; i < 4; i++) { const p = j.horn_feet?.[feet[i]] || [0, 0, 0], a = Math.max(0, e - 3.8 - .1 * i), stays = i === 0, lean = stays ? .1 * S(0, 1.5, a) : 1.35 * Math.min(1, .5 * a * a), at = 5.5 + .1 * i, s = stays ? 1 : 1 - S(at, at + .35, e), n = Math.hypot(p[0], p[2]) || 1; q.setFromAxisAngle(T3.set(p[2] / n, 0, -p[0] / n), lean); if (!stays) this.once(16 + i, e, at, () => this.burst([p[0] * 1.35, .6, p[2] * 1.35], 1, 2)); place(pm, 16 + i, p, q, Math.max(s, .001), T2.set(0, 0, 0)); }
  }
}
class Pool {
  constructor(j, at, side) { Object.assign(this, { j, side, at, pm: eye4(), pl: new Float32Array(PARTS).fill(1), first: true, t: chance(side + 8) * 9, end: -1, dry: 0, grey: 0, light: 1, wing: 0, bow: 0 }); this.c = j.sockets?.light || [0, 5.6, -2.7]; this.ball = { p: this.c.slice(), r: j.ball?.r || .35, light: 1 }; }
  /** alive: the heart of its side stands */
  step(dt, alive) {
    const { pm, pl, side, j } = this, now = this.t += dt; if (!alive && this.end < 0) this.end = this.first ? 99 : 0; if (alive) this.end = -1; this.first = false; if (this.end >= 0) this.end += dt; const e = this.end, out_ = e < 0 ? 0 : 1; this.dry = S(0, 3, e) * out_; this.grey = S(1, 5, e) * out_; const c = this.c, t = V3();
    if (!side) { const sink = S(.3, 4, e) * out_, low = (j.sockets?.rim?.[1] ?? 4.9) - .12; t.y = .07 * Math.sin(now * TAU / 5) * (1 - sink) - (c[1] - low) * sink; this.light = 1 - S(1, 4, e) * out_; place(pm, 8, c, Q1.setFromAxisAngle(T3.set(0, 0, 1), -now * TAU / 40), 1 - .45 * sink, t); }
    else { const f = e < 0 ? 0 : Math.min(1, (e / 1.5) ** 2), down = (c[1] + .1) * f; t.y = -down; this.light = 1 - S(.6, 1.9, e) * out_; place(pm, 8, c, Q1.setFromAxisAngle(T3.set(0, 0, 1), .035 * Math.sin(now * TAU / 8) + 1.1 * f), 1, t); const shut = S(0, 4, e) * out_; this.wing = .035 * Math.sin(now * TAU / 8) * (1 - shut) - .44 * shut; this.bow = .62 * shut; }
    this.ball.p = [c[0], c[1] + t.y, c[2]]; this.ball.r = (j.ball?.r || .35) * (1 - .4 * (side ? 0 : S(.3, 4, e) * out_)); this.ball.light = this.light; const l = this.light * (.95 + .05 * Math.sin(now * 1.1)); pl.fill(l); pl[0] = l; return this;
  }
}
class Cave {
  constructor(j, at, i) { Object.assign(this, { j, i, at, pm: eye4(), pl: new Float32Array(PARTS), first: true, t: i * 2.3, eyes: 0, fire: 0, slam: 0, stone: 1, dust: [], home: false }); }
  /** here: this is the cave he lives in (or comes back to next). alive: he is there. wait: seconds until he is back */
  step(dt, here, alive, wait, slam, on) {
    const now = this.t += dt, home = here && alive, want = home ? 1 : here ? S(30, 0, wait) * .85 : 0, go = (v, w, up, down) => v + clamp(w - v, -dt / down, dt / up);
    if (this.first) { this.first = false; this.eyes = this.fire = want; this.stone = want > .5 || here ? 1 : 0; } if (home !== this.home) { if (!home && this.fire > .5) { const p = this.j.sockets?.embers || [0, 3.2, -5]; this.dust.push({ p, big: .8, t: 0, life: 1.8, side: 2, seed: 3 }); this.stone = 0; } on(home ? 'wake' : 'sleep', this.i, 0); this.home = home; }
    this.fire = go(this.fire, want, 1.5, 2.6); this.eyes = go(this.eyes, this.eyes > want && this.fire > .15 ? this.eyes : want, 1.5, 1.6); this.stone = go(this.stone, want > .02 ? 1 : this.stone, 6, 1); this.slam = go(this.slam, slam, .12, .5); for (const d of this.dust) d.t += dt; while (this.dust.length && this.dust[0].t > this.dust[0].life) this.dust.shift();
    const f = this.fire * (1 + .12 * Math.sin(now * TAU / 5)); this.pl.fill(f); this.pl[1] = this.fire * (1 + .14 * Math.sin(now * TAU / 5 + 1)); this.glow = f; place(this.pm, 1, this.j.pivots?.[1] || [0, 3.2, -4.8], Q1.identity(), Math.max(.001, ease(this.stone)), T2.set(0, 0, 0)); return this;
  }
}
/** the almonds of light of one camp: open while its beasts are alive, shut within 1.5 s when the last one falls, and opening slowly in the last ten seconds before the next ones can come */
class Camp { constructor() { this.open = 0; this.first = true; } step(dt, c, on, i) { const want = c.live > 0 ? 1 : c.t < 10 ? S(10, 0, c.t) * .9 : 0; if (this.first) { this.first = false; this.open = want; this.was = c.live > 0; } this.open += clamp(want - this.open, -dt / 1.5, dt / 1.5); if (c.live > 0 !== this.was) { this.was = c.live > 0; on(this.was ? 'open' : 'shut', i, 0); } return this.open; } }
/** a slow blink every 9 to 14 s, each stone in its own time: 1 open, 0 shut */
export const blink = (t, i) => { const every = 9 + 5 * chance(i * 5 + 1), q = (t + 17 * chance(i * 7)) % every; return 1 - swell(q, 0, .9); };
/** a hit lights a building up for a moment. The match already lets that happen less than twice a second; this only takes its hard edges off */
const hitBy = (v, b, dt) => v + clamp(Math.max(0, b?.flash || 0) - v, -dt / .35, dt / .06);
/** what a tower or barracks shows of its life: 0 to 2 thirds lost, eased, which part is just breaking off (broke: 1 or 2, and since when), and how long it has been lying there */
class House { constructor() { this.crack = this.flash = 0; this.fell = -1; this.first = true; } step(dt, b, on) { this.flash = hitBy(this.flash, b, dt); const hp = clamp(b.hpf ?? 1, 0, 1), want = !b.alive ? 2 : hp > 2 / 3 ? 0 : hp > 1 / 3 ? 1 : 2; if (this.first) { this.first = false; this.crack = this.told = want; if (!b.alive) this.fell = 99; } if (want > this.told && b.alive) on('ruin', b.team, want, b); this.told = want; const was = this.crack; this.crack = want < this.crack ? want : Math.min(want, this.crack + dt / 1.4); if (b.alive && this.crack > was) for (const k of [1, 2]) if (was < k - .15 && this.crack >= k - .15) this.broke = { k, t: 0 }; if (this.broke && (this.broke.t += dt) > 1.7) this.broke = null; this.fell = b.alive ? -1 : this.fell < 0 ? 0 : this.fell + dt; } }
/** every place of the match, stepped once for each picture however many views ask */
export class Life {
  constructor(J) { this.J = J; this.views = []; this.on = (...a) => { for (const v of this.views) v.on(...a); }; this.other = 0; this.fresh(null); }
  fresh(sim) { const { J } = this, T = J.things; this.sim = sim; this.hearts = ['heart_sun', 'heart_moon'].map((n, i) => new Heart(T[n], J.at.heart[i], i)); this.pools = ['pool_sun', 'pool_moon'].map((n, i) => new Pool(T[n], J.at.pool[i], i)); this.caves = J.at.cave.map((a, i) => new Cave(T.cave, a, i)); this.camps = []; this.houses = new Map(); this.t = 0; }
  /** who: the view that asks. The first one to ask leads; if it no longer asks, the next one takes over */
  step(dt, sim, who) {
    if (this.lead && who !== this.lead && ++this.other < 2) return this; this.lead = who; this.other = 0; if (sim !== this.sim) this.fresh(sim); dt = Math.min(dt, .1); this.t += dt; const { on } = this, core = [null, null];
    for (const b of sim.builds) { if (b.kind === K.CORE) core[b.team] = b; else if (b.kind === K.TOWER || b.kind === K.RAX) { let h = this.houses.get(b); if (!h) this.houses.set(b, h = new House()); h.step(dt, b, on); } }
    for (const i of [0, 1]) { const b = core[i], up = b ? !!b.alive : true; this.hearts[i].flash = hitBy(this.hearts[i].flash || 0, b, dt); this.hearts[i].step(dt, b ? clamp(b.hpf ?? 1, 0, 1) : 1, up, on); this.pools[i].step(dt, up); }
    const boss = sim.boss && sim.boss.alive !== false ? sim.boss : null, near = c => boss ? Math.hypot(boss.x - c.at[0], boss.y - c.at[1]) : 0, den = sim.den ?? (this.caves.length > 1 && near(this.caves[1]) < near(this.caves[0]) ? 1 : 0); this.caves.forEach((c, i) => c.step(dt, i === den, !!boss, sim.bossT ?? 99, i === den && boss && boss.slam > 0 ? clamp(1 - boss.slam / .9, 0, 1) : 0, on));
    (sim.camps || []).forEach((c, i) => (this.camps[i] ||= new Camp()).step(dt, c, on, i)); return this;
  }
}

// ---------------------------------------------------------------- shaders
/** what differs between the field (metres, sunlight, haze, shadows) and the war table (paces, the light of the room, cut off round), so that all that follows serves both */
const FIELD = [/* glsl */`vec3 world(vec3 p){ return p; } vec3 dir(vec3 n){ return n; } float unit(){ return 1.; } float fade(vec3 o){ return 1.; } float known(vec3 o){ return 1.; }
`, /* glsl */`float sunAt(vec3 w){ return texture2D(lightMap, mapUv(w)).r * dyn(w, .001); } void cut(vec3 w){ } vec3 day(float y){ return skyCol * .95 + keyCol * (.35 + .25 * y); }
`], ROOM = /* glsl */`#define TABLE
#define eye cameraPosition
const vec3 keyCol = vec3(1.12,1.02,.86), skyCol = vec3(.44,.49,.56), gndCol = vec3(.23,.225,.25);
`, TABLE = [ROOM + /* glsl */`uniform float fogR; vec3 world(vec3 p){ return (modelMatrix * vec4(p, 1.)).xyz; } vec3 dir(vec3 n){ return normalize(mat3(modelMatrix) * n); } float unit(){ return length(modelMatrix[0].xyz); } float fade(vec3 o){ return tableFade(world(o), .04); } float known(vec3 o){ return smoothstep(.3, .8, texture2D(fogMap, o.xz / (2. * fogR) + .5).r); }
`, ROOM + FINISH + /* glsl */`vec3 air(vec3 c, vec3 w){ return c; } float dyn(vec3 w, float b){ return 1.; } float sunAt(vec3 w){ return 1.; } void cut(vec3 w){ if (clip.w > 0. && distance(w.xz, clip.xz) > clip.w) discard; } vec3 day(float y){ return litBy(vec3(0., 1., 0.)) * (.8 + .12 * y); }
`], HEX = /* glsl */`vec3 hex(float r, float g, float b){ return pow(vec3(r, g, b) / 255., vec3(2.2)); }
/** what is laid over the picture softly is mixed in the colours of the screen: mixed before that, everything faint comes out pale and with hard edges. shown: a colour as the screen has it; laid: back again, for the last step of the shader */
vec3 shown(vec3 c){ return pow(max(c, 0.), vec3(1. / 2.2)); } vec3 laid(vec3 c){ return pow(max(c, 0.), vec3(2.2)); }
`, NOISE = HEX + /* glsl */`uniform sampler2D detail; float D(vec2 p){ return clamp((texture2D(detail, p).r - .5) * 2.2 + .5, 0., 1.); } float B(vec2 p){ return clamp((textureLod(detail, p, 3.).r - .5) * 5. + .5, 0., 1.); }
`;
/** vF: how high it lies (the foot of everything is darker), how much of itself stands in the way of the sun, its own light, how open it lies. vD: 0 on Sunreach's side, 1 on Duskmere's. vK: 0 in the fog of the war table */
const HEAD = /* glsl */`attribute vec3 nrm; attribute float aK, aO; attribute vec4 aX;
#ifdef FLOCK
float uS; vec3 uC;
#elif !defined(LONE)
uniform float uS; uniform vec3 uC;
#endif
varying vec3 vW, vN; varying vec2 vU; flat varying float vL; varying vec4 vF; varying vec2 vD;
vec3 yaw(vec3 p, float a){ float s = sin(a), c = cos(a); return vec3(c * p.x + s * p.z, p.y, c * p.z - s * p.x); }
vec3 sway(vec3 p, float w, float o){ return p + w * vec3(sin(time * 1.31 - p.y * 1.7 + o) * .025, 0., sin(time * 2.09 + p.x * 1.9 - p.y * 1.5 + o) * .06); }
`;
/** All single numbers of a thing that stands alone lie in one list, for the graphics card is told a list with one order, and single numbers one by one. View.bundle fills it; whoever draws only cracks (CRACK) still gets them one by one */
const BUNDLE = /* glsl */`
#ifdef LONE
uniform vec4 nums[11];
#define lamp nums[0]
#define pair nums[1]
#define bend nums[2]
#define at nums[3]
#define wave nums[4]
#define lampC nums[5].xyz
#define grey nums[5].w
#define pairX nums[6].xyz
#define uS nums[6].w
#define pairC nums[7].xyz
#define hit nums[7].w
#define hue nums[8].xyz
#define uC nums[9].xyz
#define which vec2(nums[8].w, nums[9].w)
#define big nums[10].xyz
#endif
`;
/** a thing that stands alone, with pieces that move: pm how, pl how bright their own light is. big: how large a metre is here along the ground and up. wave: a ring that brightens what it passes. bend: how far the raven's wings are raised and his head is bowed, and where he stands (y, z) */
const ONE = BUNDLE + HEAD + /* glsl */`uniform mat4 pm[${PARTS}]; uniform float pl[${PARTS}];
#ifndef LONE
uniform vec4 at, wave, bend; uniform vec2 which; uniform vec3 big;
#endif
void main(){ int k = int(aK + .5); vec3 p = position * uS + uC, n = mat3(pm[k]) * nrm; vF = vec4(smoothstep(-.3, 4.6, p.y), dot(aX.zw, which) / 252., pl[k], aO); if (wave.w > 0.) { float d = (distance(p, wave.xyz) - wave.w) / 1.1; vF.z *= 1. + .22 * exp(-d * d); }
  if (bend.x != 0. && k == 0) { vec3 q = p - vec3(0., bend.zw); float m = q.x < 0. ? -1. : 1., f = smoothstep(.45, .75, q.z), a = bend.x * m * smoothstep(.6, 1.4, abs(q.x)) * smoothstep(1.7, 2.2, q.y) * (1. - f), b = bend.y * smoothstep(3.6, 4.3, q.y) * max(smoothstep(.85, .55, abs(q.x)), f), s = sin(a), c = cos(a); vec2 r = vec2(q.x - .65 * m, q.y - 3.5); q.xy = vec2(c * r.x - s * r.y + .65 * m, s * r.x + c * r.y + 3.5); n.xy = vec2(c * n.x - s * n.y, s * n.x + c * n.y);
    s = sin(b); c = cos(b); r = vec2(q.y - 3.7, q.z - .4); q.yz = vec2(c * r.x - s * r.y + 3.7, s * r.x + c * r.y + .4); n.yz = vec2(c * n.y - s * n.z, s * n.y + c * n.z); p = q + vec3(0., bend.zw); }
  p = (pm[k] * vec4(sway(p, aX.y / 252., at.x), 1.)).xyz; p = yaw(p, at.w) * big.xyx + at.xyz; vD = vec2(smoothstep(-2., 2., (p.x - p.z) * .7071 * big.z), known(at.xyz)); vW = world(p); vN = dir(yaw(n, at.w)); vU = uv; vL = aX.x; gl_Position = projectionMatrix * viewMatrix * vec4(vW, 1.); }`;
/** many copies of one thing. iA: x y z turn, iB: size, light of its own, lean, paint (v moved so far), iD: how far it is damaged (0 to 2 thirds), strength 1 to 4, how it falls, how hard it was just hit. Whatever falls turns about the edge of its foot (barracks about their middle): which way in tenths of a radian, behind the point how far */
const MANY = HEAD + /* glsl */`flat varying vec4 vI;
/* k: the part of its thing that a point belongs to. FLOCK: all things in one shape, see oneShape below */
#ifdef FLOCK
vec4 pivot; ${reads('iA', 'iB', 'iD')}
float whose(){ int a = int(aK + .5), q = a / 16; mine(q); vec4 c = texelFetch(herd, ivec2(32 + q, ROW), 0); uC = c.xyz; uS = c.w; pivot = texelFetch(herd, ivec2(64 + q, ROW), 0); return float(a - 16 * q); }
#else
attribute vec4 iA, iB, iD; uniform vec4 pivot; float whose(){ return floor(aK + .5); }
#endif
void main(){ float k = whose(); vec3 p = position * uS + uC, n = nrm; vF = vec4(smoothstep(-.3, 4.6, p.y), 1., iB.y, aO); p = sway(p, aX.y / 252., iA.x); vI = iD;
  if (k == 8.) { float a = time * .55 + iA.x; p = yaw(p - pivot.xyz, a) + pivot.xyz; n = yaw(n, a); p.y += sin(time * 1.2 + iA.z) * .05; } if ((k == 1. && iD.x > .98) || (k == 2. && iD.x > 1.98) || (k >= 4. && k <= 6. && (pivot.w > .5 ? iD.y != k - 2. : iD.y < k - 2.5))) p = vec3(0., -99., 0.);
#ifndef TABLE
  float az = (atan(keyDir.x, keyDir.z) - iA.w) * 1.2732395, i0 = floor(az), b = aX.z + .5; vF.y = mix(step(1., mod(b / exp2(mod(i0, 8.)), 2.)), step(1., mod(b / exp2(mod(i0 + 1., 8.)), 2.)), az - i0);
#endif
  p.x += p.y * iB.z; p = yaw(p, iA.w); n = yaw(n, iA.w); 
  if (iD.z > 0.) { float td = floor(iD.z) * .1, tl = fract(iD.z) * 1.6, c = cos(tl), s = sin(tl); vec3 d = vec3(cos(td), 0., sin(td)); float a = dot(p, d) - (pivot.w > .5 ? 0. : .75), m = dot(n, d); p = vec3(p.x, p.y * c - a * s, p.z) + d * (a * (c - 1.) + p.y * s); n = vec3(n.x, n.y * c - m * s, n.z) + d * (m * (c - 1.) + n.y * s); }
  vD = vec2(0., known(iA.xyz)); vW = world(p * iB.x * fade(iA.xyz) + iA.xyz); vN = dir(n); vU = uv + vec2(0., iB.w); vL = aX.x; gl_Position = projectionMatrix * viewMatrix * vec4(vW, 1.); }`;
/** On the field it is lit like all its buildings (BUILDS in field.js), with three things more: the shade a thing throws on itself lies on its points, the lights that hang in it fall on its stones (lamp, and pair: two small ones left and right of the middle), and polished, dull and glowing lie in this order in the fourth number of the paint, dull in the middle. On the table like its houses (HOUSES in diorama.js) */
const FRAG = BUNDLE + /* glsl */`uniform sampler2DArray paint; uniform float calm;
#ifndef LONE
uniform float grey, hit; uniform vec4 lamp; uniform vec3 lampC, hue;
#endif
varying vec3 vW, vN; varying vec2 vU; flat varying float vL; varying vec4 vF; varying vec2 vD;
#ifdef CROWD
flat varying vec4 vI;
#endif
#if defined(PAIR) && !defined(LONE)
uniform vec4 pair; uniform vec3 pairX, pairC;
#endif
void main(){ cut(vW); vec4 t = texture(paint, vec3(vU, vL)); vec3 N = normalize(vN), c = t.rgb; float sp = max(1. - 2. * t.a, 0.), gl = max(2. * t.a - 1., 0.); if (!gl_FrontFacing) N = -N;
#ifdef BOTH
  vec2 rk = vL > 3.5 ? vec2(.9, 1.32) : vec2(1.); c *= mix(vec3(1.044,1.,.873) * rk.x, vec3(.375,.414,.612) * rk.y, vD.x);          /* the rock outside (places_rock.py, sheets 4 and 5): its sunny half stands in the full sun, its dusky half in its own shade */
#endif
#ifdef INSIDE
  if (!gl_FrontFacing) { c = vec3(.0123,.0123,.0185); gl = sp = 0.; }
#endif
  const vec3 LU = vec3(.3,.59,.11); vec3 a0 = c, own = (a0 * 1.13 - dot(a0, LU) * .13) * 1.98 * hue * vF.z;
#ifdef TABLE
  if (!gl_FrontFacing) c *= .4; vec3 o = c * litBy(N) * (.34 + .74 * vF.w) * 1.05 * mix(DIM, vec3(1.), vD.y); o = mix(o, vec3(dot(o, LU)) * .8, grey * .7); o = mix(o, own * 1.1, gl); float ht = hit;
#ifdef CROWD
  ht = vI.w;
#endif
  gl_FragColor = vec4(finish(mix(o, vec3(1.5,1.35,1.2), smoothstep(.35, 1., ht) * .22)), 1.);
#else
  vec3 V = normalize(eye - vW); float nl = max(dot(N, keyDir), 0.), li = texture2D(lightMap, mapUv(vW + vec3(keyDir.x, 0., keyDir.z) * 1.6)).r, sh = dyn(vW + N * .03, .002) * vF.y * mix(.35 + .65 * li, 1., smoothstep(1., 4., vW.y));
  /* a wall that goes by close to you is evened out while you move, but only what is broader than a hand (copy 3 of its picture): joints and veins stay, see BUILDS */
  float ev = calm * (1. - gl) * smoothstep(3.6, 1.8, distance(vW, eye)); if (ev > .01) { const vec3 lu = vec3(.2126,.7152,.0722); c *= clamp(pow(dot(textureLod(paint, vec3(.5, .5, vL), 10.).rgb, lu) / max(dot(textureLod(paint, vec3(vU, vL), 3.).rgb, lu), .01), ev), .45, 2.); }
  c = mix(vec3(dot(c, LU)), c, .76 * (1. - .7 * grey)) * mix(vec3(.68,.64,.6), vec3(1.06), vF.x) * (1. - .25 * grey); vec3 l = lamp.xyz - vW; float ld = dot(l, l), lk = max(dot(N, l) / sqrt(ld + .01) * .75 + .25, 0.); vec3 o = c * (mix(gndCol, skyCol, N.y * .5 + .5) * (.36 + .86 * vF.w) * 1.05 + keyCol * nl * sh * (.6 + .46 * vF.w) + lampC * lk * (.35 + .65 * vF.w) / (1. + ld * lamp.w));
#ifdef PAIR
  vec3 l1 = pair.xyz + pairX - vW, l2 = pair.xyz - pairX - vW; vec2 q2 = vec2(dot(l1, l1), dot(l2, l2)), k2 = max(vec2(dot(N, l1), dot(N, l2)) / sqrt(q2 + .01) * .8 + .2, 0.) / (1. + q2 * pair.w); o += c * pairC * (k2.x + k2.y) * (.3 + .7 * vF.w);
#endif
  float nh = max(dot(N, normalize(keyDir + V)), 0.), nv = max(dot(N, V), 0.); o += pow(nh, mix(9., 60., sp)) * sp * sh * mix(vec3(1.), c * 2.4, .65) * keyCol * 1.3 + pow(1. - nv, 3.) * vec3(.30,.36,.52) * (.05 + c * .7) * (N.y * .5 + .5); gl_FragColor = vec4(finish(air(mix(o, own + c * .1, gl), vW)), 1.);
#endif
}`;
/** cracks: strips of dark a finger above the stone, uv.x across, uv.y along, the ember only where they are widest. open: how far those from two thirds and those from one third of its life on are open. Kind 0 is always there and is only light */
const CRACK = /* glsl */`uniform vec3 deep, warm, hot; varying vec3 vW, vN; varying vec2 vU; flat varying float vL; varying vec4 vF; varying vec2 vD;
#ifdef CROWD
flat varying vec4 vI;
#else
uniform vec2 open;
#endif
void main(){ cut(vW);
#ifdef CROWD
  vec2 op = vec2(clamp(vI.x, 0., 1.), clamp(vI.x - 1., 0., 1.));
#else
  vec2 op = open;
#endif
  float w = vL < .5 ? 1. : vL < 1.5 ? op.y : op.x, y = clamp(vU.y, 0., 1.), e = abs(vU.x * 2. - 1.), body = sin(y * 3.1416), wide = (.25 + .75 * body) * (.82 + .18 * sin(y * 41. + vW.x * 17.)) * w, a = smoothstep(wide, wide - .28, e) * step(.01, w); if (a < .02) discard;
  float in_ = smoothstep(.62, .95, body) * smoothstep(.55 * wide, .1, e) * min(1., vF.z); vec3 c = deep * (skyCol * 1.1 + keyCol * .25) + mix(warm, hot, in_) * in_ * .9; if (vL < .5) { c = mix(warm, hot, smoothstep(.5, .0, e)) * vF.z; a *= .75; } gl_FragColor = vec4(finish(air(c, vW)), a); }`;
/** a ball of quiet light: slow darker bands, the bright core at most a quarter wide and a little below the middle, no white spot. iA: place, radius. iB: side, light, nothing, how low the life is */
const BALL = [/* glsl */`attribute vec4 iA, iB; varying vec3 vN, vW; flat varying vec4 vI; void main(){ vN = position; vI = iB; vW = world(position * iA.w * fade(iA.xyz) + iA.xyz); gl_Position = projectionMatrix * viewMatrix * vec4(vW, 1.); }`, NOISE + /* glsl */`varying vec3 vN, vW; flat varying vec4 vI;
void main(){ cut(vW); vec3 V = normalize(eye - vW), N = normalize(vN), q = N; float t = time * .05; q.xz = mat2(cos(t), sin(t), -sin(t), cos(t)) * q.xz; float n = D(q.xy * .30 + vec2(time * .006, time * .004) + q.z * .17), m = D(q.zy * .55 - vec2(time * .004, 0.)), d = max(dot(N, V), 0.), k = clamp(d * .86 + (n - .5) * .30, 0., 1.); bool moon = vI.x > .5;
  vec3 up = normalize(vec3(0., 1., 0.) - V * V.y + 1e-4); float h = dot(N, up), core = .92 * pow(smoothstep(.50, 0., length(vec2(length(N - V * dot(N, V) - up * h), h + .10))), 1.8) * step(0., dot(N, V)), band = smoothstep(.24, .0, abs(fract(q.y * 1.35 + (n - .5) * .5 + .2) - .5)) * smoothstep(.2, .8, m) * .34;
  vec3 e = moon ? hex(75., 42., 134.) : hex(196., 106., 28.), b = moon ? hex(143., 99., 214.) : hex(240., 166., 58.), c = moon ? hex(220., 200., 255.) : hex(255., 230., 174.), w = moon ? hex(92., 58., 160.) : hex(168., 82., 26.); b = mix(b, moon ? hex(110., 80., 170.) : hex(200., 110., 34.), vI.w); c = mix(c, b, vI.w * .5);
  vec3 o = mix(mix(e, b, smoothstep(.12, .62, k)), w, band * (1. - core)); o = mix(o, c, core) * vI.y;
#ifndef TABLE
  o = mix(o, finish(haze(vW)), clamp(1. - exp(-pow(distance(vW, eye) * fogAmt * .55, 1.35)), 0., .5));
#endif
  gl_FragColor = vec4(o, 1.); }`];
/** Everything small one can see through, in one drawing. iP: place, half its width. iQ: half its height, kind, chance, turn. iC: colour and strength.
 *  kinds: 0 a soft dot, 1 a flame (iC.r: side), 2 a cloud of dust, mist or steam, 3 a shaft of light (turn: its streaks go up or down), 4 the almond of light in a stone (iC: side, how open), 5 a drop, 6 a soft spot lying on the ground */
const CARD = [/* glsl */`attribute vec4 iP, iQ, iC; varying vec2 vQ; flat varying vec4 vI, vC; varying vec3 vW; void main(){ float k = iQ.y, m = unit(); vec3 o = world(iP.xyz), f = eye - o; float d = length(f); f /= max(d, .01); vec3 u = vec3(0., 1., 0.), r = normalize(vec3(f.z, 0., -f.x) + vec3(1e-4, 0., 0.)); if (k < .5 || (k > 1.5 && k < 2.5)) u = normalize(cross(f, r)); if (k > 3.5 && k < 4.5) r = dir(vec3(cos(iQ.w), 0., -sin(iQ.w))); if (k > 5.5) { r = dir(vec3(1., 0., 0.)); u = dir(vec3(0., 0., 1.)); }
  vC = iC; vI = iQ; vQ = position.xy; if (k > 1.5 && k < 2.5) { float a = iQ.w; vec3 r0 = r; r = r * cos(a) + u * sin(a); u = u * cos(a) - r0 * sin(a); }
#ifndef TABLE
  if (k > 1.5 && k < 2.5) vC.a *= smoothstep(.7, 2., d); else if (k < .5) vC.a *= smoothstep(.25, .9, d);
#endif
  vC.a *= fade(iP.xyz); vW = o + (r * position.x * iP.w + u * position.y * iQ.x) * m; if (k > 3.5 && k < 4.5) vW += f * .02 * m; gl_Position = projectionMatrix * viewMatrix * vec4(vW, 1.); }`, NOISE + /* glsl */`varying vec2 vQ; flat varying vec4 vI, vC; varying vec3 vW;
void main(){ float k = vI.y, d = length(vQ), s = vI.z; vec4 o = vec4(0.);
  if (k < .5) { float a = pow(max(0., 1. - d), 1.5) * vC.a; o = vec4(shown(vC.rgb) * a, a * .35); }
  else if (k < 1.5) { vec2 p = vQ; float y = p.y * .5 + .5, n = D(vec2(p.x * .10 + s, y * .22 - time * .32)) - .5, m = D(vec2(p.x * .23 - s, y * .4 - time * .47)) - .5; p.x += (n * .7 + m * .3) * y * 1.1 + sin(time * 1.1 + s * 20.) * .10 * y; float w = .62 * pow(1. - y, .62) * smoothstep(0., .16, y), q = abs(p.x) / max(w, .01), a = smoothstep(1., .55, q) * smoothstep(1., .80, y + m * .2), h = (1. - q * q) * (1. - y * .75); bool dk = vC.r > .5; vec3 f = mix(mix(dk ? hex(44., 28., 64.) : hex(138., 47., 12.), dk ? hex(143., 99., 214.) : hex(224., 138., 42.), smoothstep(.12, .5, h)), dk ? hex(220., 200., 255.) : hex(255., 217., 138.), smoothstep(.55, .95, h)); a *= vC.a; o = vec4(shown(f) * a, a * .85); }
  else if (k < 2.5) { float n = B(vQ * .10 + s), m = D(vQ * .31 - s * 1.7), a = smoothstep(1., .15, d) * smoothstep(.12, .76, n * .62 + m * .16 + .3 * (1. - d)) * vC.a; o = vec4(shown(finish(air(vC.rgb * day(vQ.y), vW))) * a, a); }
  else if (k < 3.5) { float x = 1. - vQ.x * vQ.x, y = vQ.y * .5 + .5, st = D(vec2(vQ.x * .35 + s, vW.y * .021 - time * .042 * vI.w)), a = x * x * smoothstep(0., .22, y) * pow(1. - y, 1.4) * (.55 + .9 * st) * vC.a; o = vec4(shown(vC.rgb) * a, 0.); }
  else if (k < 4.5) { float n = D(vQ * .22 + s + time * vec2(.012, .020)), h = max(1. - pow(abs(vQ.x), 1.7), 0.) * vC.g, e = h - abs(vQ.y); if (e < 0.) discard; bool dk = vC.r > .5; float low = clamp(.5 - .5 * vQ.y / max(h, .01), 0., 1.), q = clamp(low * .8 + n * .35, 0., 1.), al = smoothstep(0., .16, e) * .97 * vC.a; vec3 f = mix(mix(dk ? hex(11., 47., 51.) : hex(74., 36., 9.), dk ? hex(31., 111., 112.) : hex(168., 100., 30.), smoothstep(.10, .55, q)), dk ? hex(127., 201., 187.) : hex(232., 180., 88.), smoothstep(.60, 1.05, q)); o = vec4(shown(f) * al, al); }
  else if (k < 5.5) { float a = smoothstep(1., .2, abs(vQ.x)) * smoothstep(1., .1, abs(vQ.y)) * vC.a; o = vec4(shown(vC.rgb) * a, a * .5); }
  else { float a = pow(max(0., 1. - d), 1.6) * vC.a; o = vec4(shown(vC.rgb) * a, 0.); }
  if (max(o.a, max(o.r, max(o.g, o.b))) < .002) discard; gl_FragColor = vec4(laid(o.rgb), o.a); }`];
/** the ground round a heart: a pool of its light, grooves (sun: seven from the foot to the edge, moon: two long cracks), the ring that runs after each beat, and the cracks of light of its end. q: metres from its middle, in its own frame */
const COURT = [/* glsl */`attribute vec2 q; varying vec2 vQ; varying vec3 vW; void main(){ vQ = q; vW = position; gl_Position = projectionMatrix * viewMatrix * vec4(vW, 1.); gl_Position.z -= .0009 * gl_Position.w; }`, NOISE + /* glsl */`uniform float side, ring, light, run; uniform vec3 hue; varying vec2 vQ; varying vec3 vW;
float rays(float a, float n){ return abs(sin((fract(a * n / 6.2831853) - .5) * 6.2831853 / n)); }
void main(){ float r = length(vQ), an = atan(vQ.x, vQ.y), n = D(vQ * .11) - .5; bool moon = side > .5; vec3 a = (moon ? vec3(143., 99., 214.) : vec3(232., 176., 84.)) / 255., teal = vec3(127., 201., 187.) / 255., o = a * exp(-pow(max(r - 2.4, 0.) / 2.7, 1.5)) * (.75 + n * .3) * light * .16;
  float px = .012 + distance(vW, eye) * .0016, foot = smoothstep(3.1, 3.5, r) * smoothstep(7.6, 7., r), g; if (moon) { float w = an + (B(vec2(r * .030, .3)) - .5) * .36 + (B(vec2(r * .11, .3)) - .5) * .04; g = r * min(abs(sin(w - .52)) + step(cos(w - .52), 0.) * 9., abs(sin(w + 2.1)) + step(cos(w + 2.1), 0.) * 9.); } else g = r * rays(an, 7.);
  o += (moon ? mix(vec3(31., 111., 112.) / 255., teal, .35) * .5 : vec3(196., 124., 44.) / 255. * .46) * (smoothstep(.085 + px, .015, g) * .65 + smoothstep(.42, 0., g) * .22) * (.35 + .65 * smoothstep(.25, .7, D(vQ * .19 + .4))) * foot * light;
  if (ring >= 0.) { float w = (r - (moon ? mix(7.6, 3., ring) : mix(3., 7.6, ring))) / .34; o += (moon ? teal : a) * exp(-w * w) * sin(clamp(ring, 0., 1.) * 3.1416) * .16; }
  if (run > 0.) { float reach = mix(3., 10., clamp(run / .75, 0., 1.)), w = an + (B(vec2(r * .030, .7)) - .5) * .52 + (B(vec2(r * .13, .7)) - .5) * .07, k = r * rays(w, 9.) - .05 * smoothstep(10., 3., r); o += (moon ? vec3(95., 170., 158.) : vec3(226., 154., 66.)) / 255. * (smoothstep(.07 + px, 0., k) * .54 + smoothstep(.55, 0., k) * .24) * smoothstep(reach, reach - 1.4, r) * smoothstep(2.8, 3.4, r) * smoothstep(5., 1.2, run); }
  vec2 fb = vec2(abs(vQ.x) - 1.7, vQ.y - 2.9); o += a * exp(-dot(fb, fb) * .9) * .11 * min(light * 2., 1.) * (.9 + .2 * n);
  gl_FragColor = vec4(laid(o * hue * exp(-distance(vW, eye) * .012) * smoothstep(10.6, 9.4, r)), 0.); }`];
/** what lies in the frame of a place without being packed: water and falls */
const LOCAL = /* glsl */`uniform vec4 at; uniform vec3 big; varying vec3 vW; varying vec2 vQ; void main(){ vQ = position.xz; float s = sin(at.w), c = cos(at.w); vW = world(vec3(c * position.x + s * position.z, position.y, c * position.z - s * position.x) * big.xyx + at.xyz); gl_Position = projectionMatrix * viewMatrix * vec4(vW, 1.); }`;
/** water of a pool: clear at the kerb and denser in the middle. Sun: rings run outward from the statue's foot and a warm oval lies before it. Dusk: rings run inward, over a third of it a few broad slow veins (never thin and bright: that looks like lightning), a lilac oval. dull: 1 when its heart has fallen, then it is plain grey-blue water */
const WATER = [LOCAL, NOISE + /* glsl */`uniform float side, dull, foot; varying vec3 vW; varying vec2 vQ;
void main(){ cut(vW); vec2 q = vQ, f = q - vec2(0., foot), n = normalize(f + 1e-3); bool moon = side > .5; float t = time, r = length(q), rs = length(f), a = D(q * .13 + t * vec2(.011, -.008)), b = D(q * .17 - t * vec2(.009, .012)), c = D(q * .47 + t * vec2(-.021, .017)), w = sin(rs * 6.283 + (moon ? 1. : -1.) * t * 5.03 + (a - .5) * 2.4) * smoothstep(1.5, 2.3, rs) * exp(-(rs - 1.6) * .36), on = 1. - dull, sh = sunAt(vW);
  vec3 N = normalize(vec3((a - .5) * .10 + (c - .5) * .07 + n.x * w * .08, 1., (b - .5) * .10 + (c - .5) * .07 + n.y * w * .08)), V = normalize(eye - vW), R = reflect(-V, N); R.y = abs(R.y); float fr = .03 + .9 * pow(1. - max(dot(N, V), 0.), 5.), hi = smoothstep(0., .5, R.y);
  vec3 sk = moon ? mix(vec3(.17,.15,.20), vec3(.075,.085,.14), hi) : mix(vec3(.66,.44,.28), vec3(.20,.34,.46), hi), o; float al; vec2 e = (q - vec2(0., foot + 2.2)) / vec2(1.7, 1.25); float oval = exp(-dot(e, e)) * (1. + .08 * sin(t * .55)) * on, g = abs(B(q * .046 + t * vec2(.0031, -.0024)) - B(q * .057 + .31 - t * vec2(.0026, .0035))) + (a - .5) * .10;
  if (moon) { float vein = (smoothstep(.34, 0., g) * .6 + smoothstep(.11, 0., g) * .4) * smoothstep(.38, .70, B(q * .024 + .17 + t * .0012)) * on; o = mix(hex(24., 22., 38.), hex(58., 66., 78.), dull) * (.5 + .5 * sh) + mix(hex(92., 82., 134.), hex(178., 164., 212.), vein * .7) * vein * .34 + hex(185., 164., 230.) * (oval * .10 + smoothstep(.70, 1., w * .5 + .5) * exp(-(rs - 1.6) * .3) * .06 * on); al = mix(.46, .72, smoothstep(5., 2., r)) + .18 * vein; }
  else { float line = (smoothstep(.55, .95, w * .5 + .5) + smoothstep(.10, 0., g) * smoothstep(.30, .70, c)) * .45 * (.35 + .65 * on); o = mix(hex(111., 165., 156.), hex(96., 112., 120.), dull) * (.35 + .45 * sh); o = mix(o, hex(207., 228., 218.) * (.45 + .75 * sh), line * .55) + hex(232., 180., 88.) * oval * .22; al = mix(.18, .38, smoothstep(5., 2., r)) + .30 * line + .12 * oval; }
  o = mix(o, sk, fr) + (moon ? vec3(.40, .40, .52) : keyCol * 1.2) * pow(max(dot(N, normalize(keyDir + V)), 0.), 210.) * sh; gl_FragColor = vec4(finish(air(o, vW)), clamp(al + fr * .5, 0., .95)); }`];
/** falls of light: threads 1.4 m long that tear apart as they drop. fu: metres along the bent sheet, metres below the lip, how deep it falls, 0 at its edges and 1 in its middle. dry: 0 runs, 1 has run dry from the top. wing: the feathers they run off move. A thread passes a place 1.25 times a second */
const FALL = ['attribute vec4 fu; uniform float wing; varying vec4 vP; ' + LOCAL.replace('vQ = position.xz;', 'vQ = position.xz; vP = fu;').replace('position.y,', 'position.y + wing * (abs(position.x) - .65) * (1. - fu.y / fu.z),'), NOISE + /* glsl */`uniform float side, dry; varying vec3 vW; varying vec4 vP;
void main(){ cut(vW); bool moon = side > .5; float v = vP.y / vP.z, y = vP.y - time * (moon ? 1.45 : 1.75), h = D(vec2(vP.x * 1.1, y * .022)) * .6 + D(vec2(vP.x * 2.7 + .37, y * .036)) * .4, soft = smoothstep(0., .30 + .45 * v, vP.w + (h - .5) * .5) * smoothstep(dry * 1.15 - .1, dry * 1.15, v + .001), thread = smoothstep(.34 + .10 * v, .72, h), al = soft * (mix(.24 + .16 * (1. - v), .86, thread) * smoothstep(0., .04, v) + smoothstep(.90, 1., v) * .25); if (al < .02) discard;
  vec3 c = mix(mix(moon ? hex(120., 108., 160.) : hex(118., 150., 142.), moon ? hex(222., 214., 238.) : hex(224., 238., 230.), thread), moon ? hex(214., 200., 244.) : hex(236., 190., 104.), (1. - smoothstep(0., .34, v)) * .75) * (.57 + .46 * dyn(vW, .001)); gl_FragColor = vec4(finish(air(c, vW)), min(al, .86)); }`];
/** the hearth under Old Fenmaw: flat cracked basalt. fill: its cracks fill with light from the edge to the middle while he draws up for the slam */
const HEARTH = [COURT[0], HEX + /* glsl */`uniform sampler2D detail; uniform float fill, fire; varying vec2 vQ; varying vec3 vW; vec2 h2(vec2 p){ p = vec2(dot(p, vec2(127.1,311.7)), dot(p, vec2(269.5,183.3))); return fract(sin(p) * 43758.5453); }
void main(){ float r = length(vQ), a = 9., b = 9., id = 0.; vec2 p = vQ * 1.75, c = floor(p), f = p - c; for (int j = -1; j < 2; j++) for (int i = -1; i < 2; i++) { vec2 g = vec2(float(i), float(j)), h = h2(c + g); float d = length(g + h * .85 - f); if (d < a) { b = a; a = d; id = h.x; } else if (d < b) b = d; } float edge = 2.1 + (texture2D(detail, vQ * .12).r - .5) * 1.1, in_ = smoothstep(edge, edge - .55, r), gap = b - a;
  vec3 s = mix(hex(42., 38., 40.), hex(58., 52., 54.), id) * (.5 + texture2D(detail, vQ * .8).r) * (mix(gndCol, skyCol, .9) + keyCol * .62 * sunAt(vW)); float crack = smoothstep(.11, .02, gap), e = crack * max(smoothstep(1.35, .35, r) * fire * .55, smoothstep(2.1 * (1. - fill) - .15, 2.1 * (1. - fill) + .35, r) * step(.001, fill)); vec3 o = finish(air(mix(s, s * .25, crack * (1. - e)), vW)); gl_FragColor = vec4(mix(o, mix(hex(168., 68., 26.), hex(255., 176., 96.), e * .7), e * .9), in_); }`];

// ---------------------------------------------------------------- drawing
/** Stones, towers, barracks and rubble with all their levels in one shape: so one call draws them all, for either view (js/herd.js). Behind its part (aK) every point knows its list, sixteen for each. of: where each level of each thing lies; far: how far it reaches from its foot, also while it falls */
const oneShape = D => D.one ||= (() => {
  const P = [], N = [], T = [], X = [], I = [], of = {}; let v = 0, q = 0; for (const n in D.json.things) { if (!ROUND.test(n)) continue; const s = D.shapes[n], a = s.a, p = a.position.data.array, m = a.nrm.data.array, t = a.uv.array, x = a.aX.array;
    of[n] = s.d.lod.map(([from, count]) => { const slot = new Map(), first = I.length; let far = 0; for (let i = from; i < from + count; i++) { const k = s.i.array[i]; let j = slot.get(k); if (j === undefined) { slot.set(k, j = v++); P.push(p[k * 4], p[k * 4 + 1], p[k * 4 + 2], p[k * 4 + 3] + 16 * q); for (let c = 0; c < 4; c++) { N.push(m[k * 4 + c]); X.push(x[k * 4 + c]); } T.push(t[k * 2], t[k * 2 + 1]); far = Math.max(far, Math.hypot(...[0, 1, 2].map(c => p[k * 4 + c] / 32767 * s.d.s + s.d.c[c]))); } I.push(j); } return { q: q++, first, count, far: far * 1.25 + 1.5 }; }); }
  const g = new THREE.InstancedBufferGeometry(), ip = new THREE.InterleavedBuffer(new Int16Array(P), 4), im = new THREE.InterleavedBuffer(new Int8Array(N), 4), at = (b, k, o, one) => new THREE.InterleavedBufferAttribute(b, k, o, one); g.setAttribute('position', at(ip, 3, 0, true)); g.setAttribute('aK', at(ip, 1, 3, false)); g.setAttribute('nrm', at(im, 3, 0, true)); g.setAttribute('aO', at(im, 1, 3, true)); g.setAttribute('uv', new THREE.BufferAttribute(new Uint16Array(T), 2, true)); g.setAttribute('aX', new THREE.BufferAttribute(new Uint8Array(X), 4)); g.setIndex(new THREE.BufferAttribute(v > 65535 ? new Uint32Array(I) : new Uint16Array(I), 1)); return { g, of };
})();
const put4 = (A, i, v, w) => { A[i] = v.x; A[i + 1] = v.y; A[i + 2] = v.z; A[i + 3] = w; };
/** a list of copies that is written anew for every picture */
class Copies {
  constructor(g, m, cap, names, root, order) { this.cap = cap; this.n = this.count = 0; this.w = names.length * 4; this.b = new THREE.InstancedInterleavedBuffer(new Float32Array(cap * this.w), this.w).setUsage(THREE.DynamicDrawUsage); names.forEach((n, i) => g.setAttribute(n, new THREE.InterleavedBufferAttribute(this.b, 4, i * 4))); g.instanceCount = 0; const o = this.o = new THREE.Mesh(g, m); o.frustumCulled = o.matrixAutoUpdate = o.visible = false; o.renderOrder = order; root.add(o); }
  add(...v) { if (this.n < this.cap) this.b.array.set(v, this.n++ * this.w); }
  flush() { this.count = this.n; this.o.geometry.instanceCount = this.n; this.o.visible = this.n > 0; if (this.n) { this.b.clearUpdateRanges(); this.b.addUpdateRange(0, this.n * this.w); this.b.needsUpdate = true; } this.n = 0; return this.count; }
}
const C = Object.fromEntries(Object.entries({ amber: '#e8b458', gold: '#d8a050', teal: '#5fa79c', lilac: '#a884d8', pale: '#d9d0ea', foam: '#dfeae6', shaft: '#e8c48a', mist: '#6b6a80', steam: '#d2d3cd', eye: '#ff9a40', ember: '#a8441a', spark: '#ffb060', dustSun: '#a79c88', dustMoon: '#7b7782', dustCave: '#a08a6c', smoke: '#4a4644', chipSun: '#7d7565', chipMoon: '#4d5164' }).map(([k, v]) => [k, rgb(v)])), DUST = [C.dustSun, C.dustMoon, C.dustCave];
/** patches of light and dark, if nobody hands over assets/detail.png */
const noise = () => { const n = 64, A = new Uint8Array(n * n * 4); for (let i = 0; i < n * n; i++) { let v = 0; for (const [k, a] of [[4, .5], [8, .3], [16, .2]]) { const x = (i % n) / n * k, y = (i / n | 0) / n * k, X = x | 0, Y = y | 0, g = (p, q) => chance((p % k) * 17 + (q % k) * 131 + k), fx = ease(x - X), fy = ease(y - Y); v += a * mix(mix(g(X, Y), g(X + 1, Y), fx), mix(g(X, Y + 1), g(X + 1, Y + 1), fx), fy); } A.fill(128 + (v - .5) * 110, i * 4, i * 4 + 4); } const t = new THREE.DataTexture(A, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t; };
const TMP = Array.from({ length: 8 }, () => V3()); let turn = 0; const SEE = { transparent: true, depthWrite: false, side: THREE.DoubleSide }, BOTH = { side: THREE.DoubleSide }, HN = ['heart_sun', 'heart_moon'], PN = ['pool_sun', 'pool_moon'];
/** What both views have in common: the same places, the same life, the same small lights. A record o of a place: x y z r where it stands in this view, wide and tall how large a metre is there, d how far the eye is from it, lod which shape was drawn last */
class View {
  constructor(D, { root, hAt, detail, faces, page }, table) {
    const J = D.json; Object.assign(this, { D, J, life: D.life, hAt, table, on: () => 0, quality: 1, time: 0, tris: 0, calls: 0, eye: V3(), fwd: V3(0, 0, -1) }); D.life.views.push(this); this.turn = {}; for (const [, x, z, r] of faces || []) this.turn[x + '_' + z] = r; this.root = new THREE.Group(); this.root.matrixAutoUpdate = false; root.add(this.root); this.noise = { value: detail || D.detail || noise() };
    const T = SIZES.table, one = table ? 1 / U : 1, house = table ? T.house : 1, heart = table ? T.heart : 1, at = J.at, cave = table && D.shapes['cave table'] ? 'cave table' : 'cave'; this.size = house;
    this.hearts = HN.map((n, i) => { const o = this.spot(at.heart[i], heart, heart, .01); this.body(o, n, 0, table ? {} : i ? { INSIDE: 1, PAIR: 1 } : { PAIR: 1 }, i ? '#8f63d6' : '#f0a63a'); if (!table) { const k = J.things[n].sockets || {}; this.two(o, ...(i ? [k.flame_left, k.flame_right] : [k['fire 1'], k['fire 2']]), .2, .85); this.crack(o, n, i); this.court(o, i); } return o; });
    this.pools = PN.map((n, i) => { const o = this.spot(at.pool[i], one, house, .015); this.body(o, n, 0, table ? {} : { PAIR: 1 }, i ? '#b9a4e6' : '#f0a63a'); if (!table) { const k = J.things[n].sockets || {}; this.two(o, k.fall_l, k.fall_r, -.9, .4, i ? .35 : .9); } this.water(o, J.things[n], i); return o; });
    this.caves = at.cave.map((a, i) => { const o = this.spot(a, one, house, 0); this.body(o, cave, i, { BOTH: 1 }, '#d8742a'); if (!table) this.hearth(o); return o; });
    this.balls = [0, 1].map(k => { const s = new THREE.SphereGeometry(1, k ? 14 : 30, k ? 9 : 20), g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', s.attributes.position); g.index = s.index; return Object.assign(this.copies(g, 'ball', BALL, { detail: this.noise }, 4, ['iA', 'iB'], -1.5), { tri: s.index.count / 3 }); });
    const q = new THREE.PlaneGeometry(2, 2), g = new THREE.InstancedBufferGeometry(); g.index = q.index; g.setAttribute('position', q.attributes.position); this.cards = this.copies(g, 'card', CARD, { detail: this.noise }, 420, ['iP', 'iQ', 'iC'], 2, { ...SEE, ...SOFT });
    this.many = {}; this.lists = new Lists(page || new Page(1), 3, 1, { all: table }); const all = []; for (const n in J.things) if (ROUND.test(n)) this.crowd(n, all); if (all.length) this.lists.mesh(this.root, oneShape(D).g, this.mat('many', [MANY, FRAG], { ...this.uniforms({ d: { s: 1, c: [0, 0, 0] } }, D.sheets.b), herd: { value: this.lists.page.data } }, { ...BOTH, defines: { CROWD: 1, FLOCK: 1, ROW: this.lists.row } }), [[0, all]], -2); this.settle();
  }
  /** a view that is not needed any more: call this before a new one takes its place */
  dispose() { const v = this.life.views, i = v.indexOf(this); if (i >= 0) v.splice(i, 1); this.lists.page.data.dispose(); this.root.removeFromParent(); for (const o of this.root.children) { o.geometry.dispose(); o.material.dispose(); } }
  /** one material for this view */
  mat(name, [vs, fs], u, params = {}) { return this.table ? tableMat('table ' + name, TABLE[0] + vs, TABLE[1] + fs, { fogR: { value: this.J.half || 100 }, ...u }, { piece: false, params }) : mat('place ' + name, FIELD[0] + vs, FIELD[1] + fs, u, params); }
  mesh(g, m, order) { const o = new THREE.Mesh(g, m); o.frustumCulled = o.matrixAutoUpdate = o.visible = false; o.renderOrder = order; this.root.add(o); return o; }
  /** a mesh that belongs to the place o. flat: it lies on the ground, its points are where they are drawn */
  lone(o, g, m, order, flat) { const q = this.mesh(g, m, order); if (o.room) { if (flat) { g.computeBoundingSphere(); g.boundingSphere.radius += .5; } else g.boundingSphere = o.room; q.frustumCulled = true; } return q; }
  copies(g, name, sh, u, cap, names, order, params) { return new Copies(g, this.mat(name, sh, u, params), cap, names, this.root, order); }
  /** height of the ground in the lengths of this view, at a place in paces */
  ground(x, y) { return this.hAt(x, y) * (this.table ? 1 : U); }
  spot([x, z, r], wide, tall, up) { const k = this.table ? 1 : U; return { x: x * k, y: this.ground(x, z) + up, z: z * k, r, wide, tall, d: 0, lod: -1 }; }
  /** from the frame of a place (metres, front +z) to this view. One of eight vectors that are used again and again */
  to(o, x, y, z) { const c = Math.cos(o.r), s = Math.sin(o.r); return TMP[turn = turn + 1 & 7].set((c * x + s * z) * o.wide + o.x, y * o.tall + o.y, (c * z - s * x) * o.wide + o.z); }
  uniforms(s, sheet, light) { return { uS: { value: s.d.s }, uC: { value: V3(...s.d.c) }, paint: { value: sheet }, grey: { value: 0 }, hit: { value: 0 }, lamp: { value: new THREE.Vector4(0, -99, 0, 9) }, lampC: { value: V3() }, pair: { value: new THREE.Vector4(0, -99, 0, 9) }, pairX: { value: V3() }, pairC: { value: V3() }, bend: { value: new THREE.Vector4() }, hue: { value: V3(1, 1, 1) } }; }
  body(o, n, second, defines, light) {
    const s = o.shape = this.D.shapes[n]; o.u = { ...this.uniforms(s, this.D.sheets[/^(heart|pool)/.test(n) ? 'a' : 'b']), pm: { value: null }, pl: { value: null }, at: { value: new THREE.Vector4(o.x, o.y, o.z, o.r) }, big: { value: V3(o.wide, o.tall, this.table ? U : 1) }, which: { value: new THREE.Vector2(+!second, +!!second) }, wave: { value: new THREE.Vector4() } }; o.glow = vec(light);
    // a ball round all of it, with two and a half metres for what moves: wings, stones that come loose. three.js leaves out whatever has its ball beside the view of both eyes
    if (!this.table) { const p = s.a.position.data.array, q = [0, 1, 2].map(k => s.d.c[k]), m = s.d.s / 32767; let lo = 1e9, hi = -1e9, r = 0; for (let i = 1; i < p.length; i += 4) { lo = Math.min(lo, p[i]); hi = Math.max(hi, p[i]); } const mid = (lo + hi) / 2; for (let i = 0; i < p.length; i += 4) r = Math.max(r, Math.hypot((p[i] * m + q[0]) * o.wide, (p[i + 1] - mid) * m * o.tall, (p[i + 2] * m + q[2]) * o.wide)); o.room = new THREE.Sphere(V3(o.x, o.y + (mid * m + q[1]) * o.tall, o.z), r + 2.5); }
    o.body = this.lone(o, geo(s), this.mat(defines.BOTH ? 'cave' : defines.INSIDE ? 'moon' : 'one', [ONE, FRAG], { nums: { value: o.nums = new Float32Array(44) }, paint: o.u.paint, pm: o.u.pm, pl: o.u.pl }, { ...BOTH, defines: { ...defines, LONE: 1 } }), -2);
  }
  /** the numbers of a thing in the order of BUNDLE */
  bundle(o) { const u = o.u, A = o.nums, w = u.which.value; put4(A, 0, u.lamp.value, u.lamp.value.w); put4(A, 4, u.pair.value, u.pair.value.w); put4(A, 8, u.bend.value, u.bend.value.w); put4(A, 12, u.at.value, u.at.value.w); put4(A, 16, u.wave.value, u.wave.value.w); put4(A, 20, u.lampC.value, u.grey.value); put4(A, 24, u.pairX.value, u.uS.value); put4(A, 28, u.pairC.value, u.hit.value); put4(A, 32, u.hue.value, w.x); put4(A, 36, u.uC.value, w.y); put4(A, 40, u.big.value, 0); }
  /** where the pair of small lights hangs: at a and b, up higher, out to the front of them. fall: how quickly they get weaker */
  two(o, a, b, up, fall, out = .35) { if (!a || !b) return; const u = o.u, p = this.to(o, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + up, (a[2] + b[2]) / 2 + out).clone(), q = this.to(o, a[0], a[1] + up, a[2] + out); u.pairX.value.copy(q).sub(p); u.pair.value.set(p.x, p.y, p.z, fall); }
  crack(o, n, side) { const s = this.D.shapes[n + ' cracks']; if (!s) return; const c = side ? ['#1d1a2c', '#1f6f70', '#7fc9bb'] : ['#2a211a', '#a8441a', '#ffb060']; o.crackLods = s.d.lod; o.cracks = this.lone(o, geo(s), this.mat('crack', [ONE, CRACK], { ...o.u, uS: { value: s.d.s }, uC: { value: V3(...s.d.c) }, open: { value: new THREE.Vector2() }, deep: { value: vec(c[0]) }, warm: { value: vec(c[1]) }, hot: { value: vec(c[2]) } }, { ...SEE, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 }), .2); }
  /** a round piece of ground with rings of points at R, laid on the ground of the field */
  disc(o, x0, z0, R, n, up) { const P = [], Q = [], I = []; for (const r of R) for (let i = 0; i < n; i++) { const x = r * Math.sin(i / n * TAU), z = r * Math.cos(i / n * TAU), w = this.to(o, x0 + x, 0, z0 + z); P.push(w.x, this.ground(w.x / U, w.z / U) + up, w.z); Q.push(x, z); } for (let j = 0; j + 1 < R.length; j++) for (let i = 0; i < n; i++) { const a = j * n + i, b = j * n + (i + 1) % n; I.push(a, a + n, b, b, a + n, b + n); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('q', new THREE.Float32BufferAttribute(Q, 2)); g.setIndex(I); return g; }
  court(o, side) { o.court = this.lone(o, this.disc(o, 0, 0, [2.6, 3, 3.5, 4.2, 5, 5.8, 6.6, 7.4, 8.4, 9.5, 10.7], 64, .035), this.mat('court', COURT, { detail: this.noise, side: { value: side }, ring: { value: -1 }, light: { value: 1 }, run: { value: -1 }, hue: o.u.hue }, { ...SEE, ...SOFT }), .95, true); }
  hearth(o) { const p = this.J.things.cave.sockets?.hearth || [0, 0, -1.05]; o.pit = this.lone(o, this.disc(o, p[0], p[2], [0, .6, 1.2, 1.8, 2.4], 20, .02), this.mat('hearth', HEARTH, { detail: this.noise, fill: { value: 0 }, fire: { value: 0 } }, { transparent: true, depthWrite: false }), .8, true); }
  water(o, j, side) {
    const w = new THREE.CircleGeometry(j.water?.r || 5.4, 72), at = { at: o.u.at, big: o.u.big, detail: this.noise, side: { value: side } }; w.rotateX(-Math.PI / 2); w.translate(0, j.water?.y || .112, 0); o.wet = this.lone(o, w, this.mat('water', WATER, { ...at, dull: { value: 0 }, foot: { value: j.statue?.foot?.[2] ?? -3 } }, SEE), 1);
    // a fall is a bent sheet: it begins round fall_r and fall_l and goes outward as it drops (x = x0 + throw t, y = y0 - 4.905 t t). strips: where it runs off single feathers, x y z and how wide
    const F = j.falls, k = j.sockets; if (!F) return; const P = [], T = [], I = [], thin = F.strips, n = thin ? 6 : 14, rows = thin ? 5 : 9, D2R = Math.PI / 180;
    for (const [a, r0, m] of thin ? thin.map(([x, y, z, r], i) => [[x, y, z], r, Math.sign(x) * (1 + i * .37)]) : [[k.fall_r, F.r, 1], [k.fall_l, F.r, -1]]) {
      const o = P.length / 3, face = F.face * Math.sign(m), high = a[1] - F.foot, end = Math.sqrt(high / 4.905), dx = Math.sin(face * D2R) * F.throw, dz = Math.cos(face * D2R) * F.throw;
      for (let r = 0; r <= rows; r++) { const t = end * Math.sqrt(r / rows), y = a[1] - 4.905 * t * t, q = r0 * (thin ? .5 + .5 * Math.min(1, 2 * r / rows) : 1 + .35 * r / rows); for (let i = 0; i <= n; i++) { const an = (face + (i / n - .5) * F.sweep) * D2R; P.push(a[0] + q * Math.sin(an) + dx * t, y, a[2] + q * Math.cos(an) + dz * t); T.push(i / n * r0 * F.sweep * D2R + m, a[1] - y, high, 1 - Math.abs(2 * i / n - 1)); } }
      for (let r = 0; r < rows; r++) for (let i = 0; i < n; i++) { const q = o + r * (n + 1) + i; I.push(q, q + n + 1, q + 1, q + 1, q + n + 1, q + n + 2); }
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('fu', new THREE.Float32BufferAttribute(T, 4)); g.setIndex(I); o.fall = this.lone(o, g, this.mat('fall', FALL, { ...at, dry: { value: 0 }, wing: { value: 0 } }, SEE), 1.1); o.fall.tri = I.length / 3;
  }
  /** many copies of one thing, one list for each distance. all: every stretch of the one shape that is drawn */
  crowd(n, all) {
    const s = this.D.shapes[n], j = this.J.things[n], c = this.table ? null : this.D.shapes[n + ' cracks'], cap = n === 'stone' ? 48 : n.startsWith('rubble') ? 24 : 16, names = ['iA', 'iB', 'iD'], piv = { value: new THREE.Vector4(...(j.pivots?.[8] || [0, 0, 0]), +n.startsWith('rax')) }, dusk = n.endsWith('dusk');
    this.many[n] = { j, tri: s.d.lod.map(l => l[1] / 3), lod: oneShape(this.D).of[n].map(l => { const f = this.lists.flock(cap); f.at.push(l.q); f.far = l.far; this.lists.note(32 + l.q, ...s.d.c, s.d.s); this.lists.note(64 + l.q, ...piv.value); all.push({ flock: f, first: l.first, count: l.count }); return f; }), crack: c && new Copies(geo(c, THREE.InstancedBufferGeometry), this.mat('ruin', [MANY, CRACK], { uS: { value: c.d.s }, uC: { value: V3(...c.d.c) }, pivot: piv, deep: { value: vec(dusk ? '#1d1a2c' : '#2a211a') }, warm: { value: vec(dusk ? '#1f6f70' : '#a8441a') }, hot: { value: vec(dusk ? '#7fc9bb' : '#ffb060') } }, { ...SEE, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2, defines: { CROWD: 1 } }), cap, names, this.root, .2) };
  }
  /** the waking stones stand where the map says, or else where the packer found room for them */
  settle(list = this.J.stones || []) {
    const j = this.J.things.stone, l = j?.sockets?.light || [.03, 1.16, .31], k = this.size; this.stones = list.map(([x, z, , r, s, camp, lean = 0], i) => { let lo = 1e9; for (let a = 0; a < 6; a++) lo = Math.min(lo, this.ground(x + Math.sin(a) * .5 * s, z + Math.cos(a) * .5 * s)); const o = { ...this.spot([x, z, r], k * s, k * s, 0), y: lo - .05 * s * k, s: s * k, camp, lean, side: +(x > z), i }; o.eyeAt = this.to(o, l[0] + l[1] * lean, l[1], l[2] + .03).clone(); const g = this.to(o, 0, 0, 1.15), c = this.table ? 1 : 1 / U; o.at = V3(g.x, this.ground(g.x * c, g.z * c) + .05 * k, g.z); o.half = [(j?.light?.wide || .6) * s * k / 2, (j?.light?.high || .35) * s * k / 2]; return o; });
  }
  name(b) { return (b.kind === K.TOWER ? 'tower_' : 'rax_') + (b.team ? 'dusk' : 'sun'); }
  has(b) { return b.kind === K.CORE || b.kind === K.FOUNTAIN || (b.kind === K.TOWER || b.kind === K.RAX) && !!this.many[this.name(b)]; }
  /** where a shot of this pool or tower leaves */
  shot(b) { if (b.kind === K.FOUNTAIN) return this.to(this.pools[b.team], ...this.life.pools[b.team].ball.p).clone(); const j = this.many[this.name(b)]?.j, k = this.table ? 1 : U; return V3(b.x * k, this.ground(b.x, b.y) + (j?.sockets?.shot?.[1] ?? 4) * this.strength(b) * this.size, b.y * k); }
  /** towers of all four strengths have the same body: the stronger ones stand a little taller and wear more */
  strength(b) { return b.kind === K.TOWER ? [1, 1, 1.03, 1.07, 1.12][b.tier || 1] || 1 : 1; }
  /** which way a building looks: as the painted world says (at: the list of world.json), else along its lane as the packer worked it out, else to the middle of the field */
  facing(b) { const known = this.faces ||= new WeakMap(); let r = known.get(b); if (r === undefined) { const n = b.x + '_' + b.y; known.set(b, r = this.turn[n] ?? this.J.turn?.[n] ?? Math.atan2(-b.x, -b.y)); } return r; }

  /** draws everything for this picture. level(o, r, near, middle) of the view says which shape a place gets, -1 when it is out of sight */
  paint(sim, dt) {
    const L = this.life.step(dt, sim, this), t = this.time += dt, q = this.quality, table = this.table; this.tris = this.calls = 0;
    const show = (o, r, near, middle, life) => { const l = this.level(o, r, near, middle), on = o.body.visible = l >= 0; if (!on) return false; const e = o.shape.d.lod, k = Math.min(l, e.length - 1); if (o.lod !== k) { o.lod = k; o.body.geometry.setDrawRange(e[k][0], e[k][1]); } o.u.pm.value = life.pm; o.u.pl.value = life.pl; this.tris += e[k][1] / 3; this.calls++; return true; };
    const ball = (o, b, side, low) => { if (b.r < .01 || b.light < .01) return; const w = this.to(o, ...b.p); this.balls[+(o.d > 30)].add(w.x, w.y, w.z, b.r * o.tall * (o.lod > 1 ? 1.33 : 1), side, b.light, 0, low); };
    this.hearts.forEach((o, i) => {
      const h = L.hearts[i], u = o.u, on = show(o, 10, 28 * q, Math.max(35, 62 * q), h), end = h.end; /* when it falls, its pieces go wherever they like */ if (o.room) { o.body.frustumCulled = end < 0; if (o.cracks) o.cracks.frustumCulled = end < 0; } if (o.cracks) { const e = o.crackLods, n = h.crack[1] > .01 ? 2 : h.crack[0] > .01 ? 1 : 0, all = e[n][0] + e[n][1]; o.cracks.visible = on && o.d < 40 && end < 7 && all > 0; if (o.cracks.visible) { o.cracks.geometry.setDrawRange(0, all); o.cracks.material.uniforms.open.value.set(h.crack[0], h.crack[1]); this.calls++; this.tris += all / 3; } }
      if (o.court) { o.court.visible = on && o.d < 45; if (o.court.visible) { const c = o.court.material.uniforms; c.ring.value = h.ring; c.light.value = h.own * (.93 + .14 * h.b); c.run.value = h.run; this.calls++; this.tris += 1280; } } if (!on) return;
      u.grey.value = h.grey; u.hit.value = h.flash || 0; const w = this.to(o, ...h.ball.p); u.lamp.value.set(w.x, w.y, w.z, i ? .15 : .28); u.lampC.value.copy(o.glow).multiplyScalar((i ? 3 : 1.1) * h.ball.light * Math.min(1, h.ball.r / .735) * (1 - S(2.6, 4, end))); u.pairC.value.copy(o.glow).multiplyScalar(.75 * (end < 0 ? 1 + .05 * Math.sin(t * 1.3) : 1 - S(1, 2, end))); u.hue.value.set(1, 1 - .32 * h.low * (1 - i) - .1 * h.low * i, 1 - .45 * h.low * (1 - i));
      if (i) u.wave.value.set(...h.ball.p, end < 0 && h.tb > .5 && h.tb < 1.9 ? mix(7, .2, (h.tb - .5) / 1.4) : 0);          // the light of the moon's cracks runs inward with the beat
      ball(o, h.ball, i, h.low); if (!i && end > 1.2 && end < 7.6) { const p = h.ball.p, l = Math.min(1, h.ball.light) * S(1.2, 2.2, end), up = S(2.9, 3.8, end); this.card(o, this.to(o, ...p), 1.3, 1.3, 0, 0, 0, C.amber, .62 * l); this.card(o, this.to(o, ...p), .42, .42, 0, 0, 0, C.pale, .7 * l); for (let n = 1; n < 6; n++) this.card(o, this.to(o, p[0], p[1] - .42 * n * up, p[2]), .46 - .05 * n, .5, 0, 0, 0, C.gold, .34 * l * up * (1 - n / 6)); }
      if (o.d < 60) this.fires(o, h, t); if (o.d < 30) this.specks(o, h, t); this.dust(o, h.dust); if (!table) this.beam(o, h, t);
    });
    this.pools.forEach((o, i) => { const p = L.pools[i], u = o.u, on = show(o, 9, 26 * q, 60 * q, p); o.wet.visible = on; if (o.fall) o.fall.visible = on && p.dry < 1; if (!on) return; this.calls += 1 + (o.fall?.visible ? 1 : 0); this.tris += 72 + (o.fall?.visible ? o.fall.tri : 0); const w = this.to(o, ...p.ball.p); o.wet.material.uniforms.dull.value = p.grey; if (o.fall) { o.fall.material.uniforms.dry.value = p.dry; o.fall.material.uniforms.wing.value = p.wing; } if (i) u.bend.value.set(p.wing, p.bow, (p.j.statue?.foot?.[1] ?? .25) - .12, p.j.statue?.foot?.[2] ?? -3.28); u.lamp.value.set(w.x, w.y, w.z, .4); u.lampC.value.copy(o.glow).multiplyScalar((i ? 1.2 : 2) * p.light); u.pairC.value.copy(o.glow).multiplyScalar((i ? .5 : 1.45) * p.light * (1 - p.dry)); if (!i) ball(o, p.ball, 0, 0); if (o.d < 30) this.drops(o, p, i, t); });
    this.caves.forEach((o, i) => { const c = L.caves[i], u = o.u, on = show(o, 13, 30 * q, 66 * q, c); if (o.pit) o.pit.visible = on && o.d < 40; if (!on) return; if (o.of !== c && !table) { o.of = c; (c.j.loose || []).forEach(([x, z], k) => { const w = this.to(o, x, 0, z); place(c.pm, 11 + k, [x, 0, z], Q1.identity(), 1, T2.set(0, this.ground(w.x / U, w.z / U) - o.y, 0)); }); } const e = c.j.sockets?.embers || [0, 3.2, -5], w = this.to(o, e[0], e[1] + .4, e[2]); u.lamp.value.set(w.x, w.y, w.z, .35); u.lampC.value.copy(o.glow).multiplyScalar(.9 * c.fire); if (o.pit?.visible) { o.pit.material.uniforms.fill.value = c.slam; o.pit.material.uniforms.fire.value = c.glow; this.calls++; this.tris += 160; } this.lair(o, c, t); this.dust(o, c.dust); }); for (const L of [this.hearts, this.pools, this.caves]) for (const o of L) if (o.body.visible) this.bundle(o);
    this.wake(t); this.towers(sim, t); for (const b of this.balls) { const n = b.flush(); if (n) { this.calls++; this.tris += n * b.tri; } } const n = this.cards.flush(); if (n) { this.calls++; this.tris += n * 2; } this.little = n;
  }
  /** half sizes in metres */
  card(o, w, rx, ry, kind, seed, own, c, a) { this.cards.add(w.x, w.y, w.z, rx * o.wide, ry * o.tall, kind, seed, own, c[0], c[1], c[2], a); }
  fires(o, h, t) { const k = h.j.sockets || {}, up = h.end < 0 ? 1 : 1 - S(1, 2, h.end); if (up > .01) (h.side ? [k.flame_left, k.flame_right] : [k['fire 1'], k['fire 2']]).forEach((p, i) => p && this.card(o, this.to(o, p[0], p[1] + .21 * up, p[2]), .2, .24 * up, 1, i * .37 + h.side * .2, 0, [h.side, 0, 0], .95 * (1 + .06 * Math.sin(t * 1.3 + i)))); }
  /** twelve specks: gold ones rise at the sun, violet ones sink at the moon. Where a heart has fallen they sink on both sides, for twenty seconds */
  specks(o, h, t) { const n = Math.round(12 * clamp((this.quality - .45) / .4, 0, 1)), late = S(4, 6, h.end) * (1 - S(20, 26, h.end)), on = h.end < 0 ? 1 : late || 1 - S(.8, 2, h.end), high = 7.5; for (let i = 0; i < n && on > .01; i++) { const s = i * 9 + h.side * 100, y = (t * (.45 + .3 * chance(s)) + chance(s + 1) * high) % high, a = chance(s + 2) * TAU + t * .05, r = 3.4 + 1.6 * chance(s + 3); this.card(o, this.to(o, Math.sin(a) * r, .4 + (h.side || late ? high - y : y), Math.cos(a) * r), .045, .045, 0, 0, 0, h.side ? C.lilac : C.gold, on * .9 * S(0, .9, y) * S(high, high - 1.2, y)); } }
  /** a shaft of light over a living heart, for eyes that are far away: it is gone long before one could stand in it. Mist round the foot of the moon */
  beam(o, h, t) {
    const q = this.quality, a = S(17.5, 30, o.d) * clamp((q - .7) / .2, 0, 1) * (h.end < 0 ? 1 : 1 - S(.5, 2, h.end)); if (a > .01) this.card(o, this.to(o, h.c[0], 37, 0), 1.4, 33, 3, h.side * .3, h.side ? -1 : 1, h.side ? C.lilac : C.shaft, .15 * a);
    if (h.side && o.d < 26 && q > .65 && h.end < 2) for (let i = 0; i < 6; i++) { const an = i / 6 * TAU + .4 + t * .02, r = 4.6 + 1.3 * chance(i); this.card(o, this.to(o, Math.sin(an) * r, .45 + .2 * chance(i + 5), Math.cos(an) * r), 1.5, .4, 2, i * .21, 0, C.mist, .16 * S(26, 18, o.d) * (1 - S(1, 2, h.end))); }
  }
  dust(o, list) { const n = this.table ? 5 : Math.round(16 * clamp(this.quality, .5, 1)); for (const d of list) { const k = d.t / d.life, grow = ease(Math.min(1, k * 1.6)); for (let i = 0; i < n; i++) { const s = d.seed * 31 + i * 7, a = chance(s) * TAU, r = d.big * (.35 + 1.1 * grow * (.4 + .6 * chance(s + 2))), w = this.to(o, d.p[0] + Math.sin(a) * r, Math.max(.15, d.p[1] + (chance(s + 1) * 1.6 - .6) * r * .7 - 1.5 * k * k), d.p[2] + Math.cos(a) * r), big = d.big * (.35 + .55 * k) * (.7 + .6 * chance(s + 3)); this.card(o, w, big, big, 2, chance(s + 4), k * (chance(s) - .5), DUST[d.side], .62 * S(0, .06, k) * (1 - S(.35, 1, k))); if (i % 3 === 0) this.card(o, w, .05, .05, 0, 0, 0, d.side === 1 ? C.lilac : C.amber, .8 * (1 - S(.3, .9, k))); } } }
  /** where the falls meet the water, and what rises or sinks over it */
  drops(o, p, side, t) {
    const j = p.j, k = j.sockets || {}, on = 1 - p.dry, c = side ? C.pale : C.foam, wy = j.water?.y || .11; if (!j.falls || on < .02) return; [k.foot_r, k.foot_l].forEach((a, i) => { if (!a) return; this.card(o, this.to(o, a[0], wy + .03, a[2]), .75, .75 * o.wide / o.tall, 6, 0, 0, c, .24 * on); for (let n = 0; n < 5; n++) { const s = n * 5 + i * 40 + side * 90, y = (t * .9 + chance(s)) % 1, an = chance(s + 1) * TAU, r = .15 + .45 * y; this.card(o, this.to(o, a[0] + Math.sin(an) * r, wy + .9 * y * (1 - y) * (.5 + chance(s + 2)), a[2] + Math.cos(an) * r), .03, .035, 5, 0, 0, c, .8 * on * S(0, .15, y) * S(1, .7, y)); } });
    if (side) for (let n = 0; n < 3; n++) { const c0 = p.c, y = (t * .28 + n / 3 + chance(n + 70) * .2) % 1; this.card(o, this.to(o, c0[0] + [-.42, .08, .40][n], mix(c0[1] - [.30, .55, .32][n], wy, y), c0[2]), .03, .08, 5, 0, 0, c, .75 * p.light * S(0, .05, y) * S(1, .98, y)); }
    if (this.quality > .5) for (let n = 0, high = side ? 4.2 : (k.spark?.[1] ?? 5) - .3; n < 8; n++) { const s = n * 3 + 200 + side * 50, y = (t * .5 + chance(s) * high) % high, a = chance(s + 1) * TAU + t * .1, r = side ? 1.2 + 2 * chance(s + 2) : .5 + 1.4 * (1 - y / high); this.card(o, this.to(o, Math.sin(a) * r, .3 + (side ? high - y : y), (j.statue?.foot?.[2] ?? -3) + Math.cos(a) * r + (side ? 1.2 : .4)), .035, .035, 0, 0, 0, side ? C.lilac : C.gold, .8 * p.light * S(0, .6, y) * S(high, high - .7, y)); }
  }
  /** what tells whether Old Fenmaw is at home: the eyes of the skull, the steam over it, the embers in his nest */
  lair(o, c, t) {
    const k = c.j.sockets || {}, e = c.eyes, tab = this.table, far = S(20, 60, o.d); if (e > .02) for (const p of (tab && c.j.table_eyes || k.eyes || [])) { const w = this.to(o, p[0], p[1] + .02, p[2] + .06); this.card(o, w, .30 + .22 * far, .22 + .16 * far, 0, 0, 0, C.eye, 1.1 * e * (1 + .08 * Math.sin(t * .9))); this.card(o, w, .85 + .5 * far, .7 + .4 * far, 0, 0, 0, C.ember, .55 * e); }
    if (e > .02 && this.quality > .55 && o.d > 3 && !tab) for (let i = 0; i < 5; i++) { const y = (t * .16 + i / 5) % 1; this.card(o, this.to(o, (chance(i) - .5) * 1.4 + .3 * Math.sin(t * .4 + i), 7.1 + 3.4 * y, 9.2 - .5 * y), .55 + 1.1 * y, .5 + y, 2, i * .27, t * .05 + i, C.steam, .15 * e * S(0, .15, y) * S(1, .4, y)); }
    if (c.fire > .02 && (o.d < 34 || tab)) { const [x, y0, z] = k.embers || [0, 3.2, -5.1]; this.card(o, this.to(o, x, y0, z), 1.1, .8, 0, 0, 0, C.ember, .5 * c.glow); if (!tab) for (let i = 0; i < 4; i++) { const y = (t * .22 + i / 4) % 1; this.card(o, this.to(o, x + (chance(i + 9) - .5) * 1.4, y0 + 2.1 * y, z + .5 * (chance(i + 4) - .5)), .03, .03, 0, 0, 0, C.spark, .9 * c.fire * S(0, .2, y) * S(1, .6, y)); } }
  }
  /** the waking stones */
  wake(t) {
    const m = this.many.stone, L = this.life.camps, q = this.quality; if (!m) return; const dv = this.J.things.stone.paints?.dusk?.[1] ?? .25; for (const o of this.stones) { const l = Math.min(this.level(o, 4, 11 * (.5 + .5 * q), 24 * (.5 + .5 * q)), m.lod.length - 1); if (l < 0) continue; m.lod[l].add(o.x, o.y, o.z, o.r, o.s, 0, o.lean, o.side ? dv : 0, 0, 1, 0, 0); this.tris += m.tri[l]; const open = L[o.camp]?.open ?? 0, w = open * mix(1, blink(t, o.i), open); if (w < .02) continue;
      const big = 1 + S(18, 40, o.d) * .8, e = o.eyeAt, c = o.side ? C.teal : C.amber; this.cards.add(e.x, e.y, e.z, o.half[0] * big, o.half[1] * big, 4, chance(o.i), o.r, o.side, w, 0, 1); if (o.d > 26) continue; const g = o.at; this.cards.add(g.x, g.y, g.z, 1.05 * o.s, .85 * o.s, 6, 0, 0, c[0], c[1], c[2], .17 * w);
      if (q > .5) for (let i = 0; i < 2; i++) { const z = o.i * 3 + i, a = t * (.08 + .05 * chance(z)) + chance(z + 1) * TAU, r = 1.1 + .7 * chance(z + 2); this.card(o, this.to(o, Math.sin(a) * r, .7 + .5 * Math.sin(t * .31 + z) + .3, Math.cos(a) * r), .03, .03, 0, 0, 0, o.side ? C.teal : C.gold, .8 * open); } }
    for (const c of m.lod) if (c.flush()) this.calls++;
  }
  /** which way a tower falls, in tenths of a radian: past you, more away than aside, for nothing may fall into your eyes. On the war table outwards, away from those who struck it down */
  away(o, b) { return Math.round((this.table ? Math.atan2(b.y, b.x) + TAU : Math.atan2(o.z - this.eye.z, o.x - this.eye.x) + 1 + TAU) % TAU * 10); }
  /** towers and barracks: damage in steps, thin smoke, and at the end a tower topples, barracks lean and sink, and both leave rubble */
  towers(sim, t) {
    const k = this.table ? 1 : U, q = this.quality, near = .5 + .5 * q, size = this.size; for (const b of sim.builds) { if (b.kind !== K.TOWER && b.kind !== K.RAX) continue; const m = this.many[this.name(b)], h = this.life.houses.get(b); if (!m || !h) continue; const s = this.strength(b), o = this.tmp ||= { x: .5, y: .5, z: .5, r: .5, wide: .5, tall: .5, d: .5 }; o.x = b.x * k; o.z = b.y * k; o.r = this.facing(b); o.wide = o.tall = s * size; let l = this.level(o, 6, 13 * near, 32 * near); if (l < 0) continue; if (l > 1 && (this.table || o.d > 55 * near)) l = 3; o.y = this.ground(b.x, b.y);
      const hp = clamp(b.hpf ?? 1, 0, 1), rax = b.kind === K.RAX, put = (c, down, tl, own) => { const i = Math.min(l, c.lod.length - 1); c.lod[i].add(o.x, o.y - down * size, o.z, o.r, o.wide, own, 0, 0, h.crack, rax ? (b.arm || 1) + 1 : b.tier || 1, tl, h.flash); this.tris += c.tri[i]; }, f = h.fell;
      const w = h.broke, br = w && f < 0 && o.d < 60 && m.j.breaks?.[w.k]; if (br) { const z = w.t / 1.7, tone = DUST[b.team], fade = S(0, .08, z) * (1 - S(.35, 1, z));          // dust and a few stones where a part breaks off
        for (let i = 0; i < 7; i++) { const a = i / 7 * TAU + chance(i), r = .25 + .75 * ease(Math.min(1, z * 1.5)) * (.6 + .6 * chance(i + 3)); this.card(o, this.to(o, br[0] + Math.sin(a) * r, br[1] + .5 * chance(i + 5) - 1.5 * z * z, br[2] + Math.cos(a) * r), .34 + .55 * z, .30 + .5 * z, 2, chance(i + 9), z * .6, tone, .6 * fade); }
        for (let i = 0; i < 5; i++) { const y = br[1] + .2 - 4.9 * w.t * w.t * (.7 + .3 * chance(i + 20)), l = Math.hypot(br[0], br[2]) || 1, out = .3 + w.t * (.5 + .7 * chance(i + 30)), a = (chance(i + 40) - .5) * 1.6; if (y > .05) this.card(o, this.to(o, br[0] * (1 + out * .5 / l) + a * out, y, br[2] * (1 + out * .5 / l) - a * out * .4), .07 + .05 * chance(i), .06 + .05 * chance(i + 1), 2, chance(i + 50), w.t * 4, C[b.team ? 'chipMoon' : 'chipSun'], 1); } }
      if (f < 0) { put(m, 0, 0, (.45 + .55 * clamp(hp * 3, 0, 1)) * (.93 + .07 * Math.sin(t * 1.3 + b.x))); if (m.crack && h.crack > .01 && o.d < 30) { m.crack.add(o.x, o.y, o.z, o.r, o.wide, .6, 0, 0, h.crack, 1, 0, 0); this.tris += m.crack.o.geometry.index.count / 3; } if (h.crack > .5 && q > .5 && !this.table && o.d < 60) for (let i = 0; i < 3; i++) { const y = (t * .13 + i / 3 + chance(b.x)) % 1, c = .10 * h.crack * S(0, .15, y) * S(1, .4, y); this.card(o, this.to(o, .5 * (chance(i + b.x) - .5) + .8 * y, 2.6 + 3.4 * y, .4 * chance(i)), .3 + .8 * y, .3 + .8 * y, 2, i * .31, t * .06 + i, C.smoke, c); } }
      else {
        const key = this.table ? 'wayT' : 'way', way = h[key] ??= this.away(o, b); if (!this.table) b.fallD = way; /* js/vfx.js asks for it */ if (f < (rax ? 1.5 : 2.3)) put(m, rax ? f * f * 2.6 : Math.max(0, f - 1.5) ** 2 * 3, way + (rax ? Math.min(.42, f * f * .28) : Math.min(1.5, .06 * (Math.exp(3.4 * f) - 1))) / 1.6, 0);
        if (!rax && f > .9 && f < 3.4) for (let i = 0, n = this.table ? 3 : 7, x = Math.cos(way * .1) * o.wide, y = Math.sin(way * .1) * o.wide; i < n; i++) { const z = (f - .9) / 2.5, r = 1.2 + 3.6 * i / (n - 1), a = (chance(i + 60) - .5) * 1.6 * ease(Math.min(1, z * 2)); this.cards.add(o.x + x * r - y * a, o.y + (.3 + .9 * chance(i + 61) * ease(z)) * o.tall, o.z + y * r + x * a, (.45 + .95 * z) * o.wide, (.40 + .8 * z) * o.tall, 2, chance(i + 62), z * .5, ...DUST[b.team], .6 * S(0, .08, z) * (1 - S(.3, 1, z))); }          // it strikes the ground: dust along the whole of it
        if (f > .35) { const r = this.many[b.team ? 'rubble_dusk' : 'rubble_sun']; if (r) { o.wide *= rax ? 1.4 : 1; put(r, Math.max(0, .9 - f) * .8, 0, .3); } } if (f < 3.2) for (let i = 0, n = this.table ? 5 : 14; i < n; i++) { const z = f / 3.2, a = i / n * TAU + chance(i), r = (.8 + 1.7 * ease(Math.min(1, z * 1.5))) * (.6 + .6 * chance(i + 3)); this.card(o, this.to(o, Math.sin(a) * r, .35 + 1.2 * chance(i + 5) * ease(z), Math.cos(a) * r), .7 + .8 * z, .6 + .7 * z, 2, chance(i + 9), z * .6, DUST[b.team], .55 * S(0, .10, z) * (1 - S(.35, 1, z))); } }
      if (f < 0) h.way = h.wayT = undefined; }
    for (const n in this.many) if (n !== 'stone') { const m = this.many[n]; for (const c of m.lod) if (c.flush()) this.calls++; if (m.crack?.flush()) this.calls++; }
  }
}
class OnField extends View {
  constructor(D, o) { super(D, o, false); }
  /** what is behind you is not drawn. Everything is seen a little earlier than it could be */
  level(o, r, near, middle) { const dx = o.x - this.eye.x, dz = o.z - this.eye.z, d = o.d = Math.hypot(dx, dz), f = this.fwd; return d < 10 + r || dx * f.x + dz * f.z > d * .22 - r ? d < near ? 0 : d < middle ? 1 : 2 : -1; }
  frame(sim, dt, { eye, fwd, quality = 1 }) { this.eye.copy(eye); this.fwd.set(fwd.x, 0, fwd.z); if (this.fwd.lengthSq() < .05) this.fwd.set(0, 0, 0); else this.fwd.normalize(); this.quality = quality; this.paint(sim, dt); }
}
class OnTable extends View {
  constructor(D, o) { super(D, o, true); this.focus = { x: 0, y: 0 }; this.lim = 60; }
  level(o, r) { o.d = this.near ? 45 : 99; return Math.hypot(o.x - this.focus.x, o.z - this.focus.y) < this.lim + r * 1.5 ? this.near ? 1 : 2 : -1; }
  frame(sim, dt, { focus, lim, near }) { this.focus = focus; this.lim = lim; this.near = near; this.paint(sim, dt); }
}
/** the places on the field (big) or on the war table */
export class Places { constructor(D, o) { return o.big === false ? new OnTable(D, o) : new OnField(D, o); } }
