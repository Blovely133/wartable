// How Gigi fights, and how her powers look and sound: she corrects the text. The fight is a book, and she has read it. Her stuff is cream paper, black ink that runs, and a little gold leaf; paper is matter: it has edges, it flutters and tears. Only her likenesses are of green glass, and the writing that winds itself round things is green, or gold where it helps.
// Small, exact, quick, a little like a teacher: a finger up, a page under the nose, one stroke of the pen. No words anywhere: lines of a script that does not exist.
import { U } from '../world.js';
const ME = 10, PAPER = [.80, .74, .60], INK = [.045, .04, .055], WETINK = [.07, .06, .09], BLACK = [.21, .18, .28], POOL = [.012, .010, .018, .74], CREAM = [.92, .87, .74], GOLD = [1.40, 1.0, .42], GILT = [1.24, .88, .34], LEAF = [.86, .62, .22], GREEN = [.34, .86, .46], AIR = [.88, .86, .76];
/** paper lets light through: it is never as dark as a stone, not even on the side that is turned away from the sun. The same for gold leaf, and for ink there is no light at all */
const SHEET = { c: [.68, .61, .465], hot: 9.75, glow: [.66, .58, .42] }, BLANK = { ...SHEET, hot: 9 }, SCRAP = { c: [.55, .49, .37], hot: 9.75, glow: [.54, .47, .34] }, WORN = { ...SCRAP, hot: 9 }, GOLDEN = { c: [.90, .62, .20], hot: 9.65, glow: [1, .64, .16] };
const rnd = (a, b) => a + Math.random() * (b - a), clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, sm = (v, a = 0, b = 1) => { v = clamp((v - a) / (b - a)); return v * v * (3 - 2 * v); }, mix = (a, b, k) => a + (b - a) * k;
/** '' is silent here: it is played below, because it has to begin before what one sees arrives */
export const sound = { cast: ['', '', '', ''], fx: { echo: [''], rewrite: [''], grace: [''], graceend: [''] }, zone: { foretell: [''] }, also: ['foretell', 'echoes', 'revision', 'rewrite', 'golden_page', 'grace_end'] };
/** on a flat screen: [seconds, right hand, where its weapon points, left hand, where it points], the last one: back at rest. hit: her two ordinary strikes, the torn page and the pen */
export const hands = [
  { at: .2, k: [[.1, [.14, -.38, -.52], [-.05, .9, .4], [-.03, -.14, -.44], [.6, .7, -.2]], [.15, [.14, -.38, -.52], [-.05, .9, .4], [-.01, -.14, -.44], [.6, .7, -.2]], [.2, [.28, -.52, -.8], [-.05, .97, -.24], [-.27, .1, -.48], [.2, .2, 1]], [.52, [.28, -.52, -.8], [-.05, .97, -.24], [-.27, .11, -.48], [.2, .2, 1]], [.92]] },
  { at: .3, k: [[.13, [.34, -.34, -.54], [-.3, .95, -.05], [-.5, -.16, -.56], [-.3, .9, -.1]], [.18, [.34, -.34, -.54], [-.3, .95, -.05], [-.5, -.16, -.56], [-.3, .9, -.1]], [.3, [.52, -.3, -.58], [.55, .8, -.1], [-.18, -.02, -.5], [.6, .7, -.1]], [.62, [.52, -.3, -.58], [.55, .8, -.1], [-.18, -.02, -.5], [.6, .7, -.1]], [1]] },
  { at: .2, k: [[.1, [.34, -.3, -.52], [.3, .95, 0], [-.34, -.16, -.5], [-.3, .95, 0]], [.14, [.34, -.3, -.52], [.3, .95, 0], [-.34, -.16, -.5], [-.3, .95, 0]], [.2, [.06, -.36, -.5], [0, 1, -.05], [-.04, -.2, -.48], [0, 1, -.05]], [.3, [.06, -.37, -.5], [0, 1, -.05], [-.04, -.21, -.48], [0, 1, -.05]], [.44, [.16, -.44, -.56], [-.1, .95, .2], [-.14, -.28, -.5], [0, 1, -.05]], [.8]] },
  { at: .3, k: [[.16, [.42, -.5, -.66], [.05, 1, -.05], [.3, .04, -.5], [.7, .5, -.3]], [.21, [.42, -.5, -.66], [.05, 1, -.05], [.31, .04, -.5], [.7, .5, -.3]], [.3, [.42, -.5, -.66], [.05, 1, -.05], [-.22, .03, -.66], [.5, .8, -.2]], [.38, [.42, -.5, -.66], [.05, 1, -.05], [-.5, 0, -.52], [-.5, .8, .1]], [.74, [.42, -.5, -.66], [.05, 1, -.05], [-.5, -.01, -.52], [-.5, .8, .1]], [1.15]] },
];
hands.hit = [
  [[.11, [.20, -.44, -.58], [-.02, .96, .24], [.02, -.26, -.50], [.6, .4, -.5]], [.21, [.24, -.45, -.56], [-.02, .96, .24], [.13, -.12, -.40], [.4, .8, .2]], [.32, [.40, -.56, -.72], [.10, .98, -.10], [-.17, -.13, -.76], [-.2, .1, -1]], [.43, [.42, -.60, -.75], [.12, .98, -.14], [-.48, -.14, -.52], [-.9, .2, -.4]], [.60, [.42, -.63, -.78], [.12, .98, -.14], [-.36, -.30, -.50], [.1, .5, -.8]], [.84]],
  [[.11, [.14, -.46, -.54], [-.02, .92, .36], [-.04, -.30, -.50], [.4, -.2, -.9]], [.21, [.26, -.52, -.62], [0, .96, .2], [-.36, .10, -.36], [.1, .9, .3]], [.32, [.40, -.60, -.74], [.10, .98, -.10], [-.14, -.10, -.78], [.1, .05, -1]], [.43, [.42, -.62, -.77], [.12, .98, -.14], [-.03, -.32, -.62], [.3, -.6, -.7]], [.60, [.42, -.63, -.78], [.12, .98, -.14], [-.24, -.34, -.52], [.4, .3, -.8]], [.86]],
];
/** the first strike: a page she has torn out and flung flat. It spins, drips ink and sheds scraps */
const BLADE = { spin: 2.4, from: .6, tail: [['ink', { w: .16, len: 2.6, some: .95, at: .25 }]], wake: { kind: 'ink', n: 3, open: .24, w: .10, len: 2.4, some: .95, at: .05, r: .36 }, rings: { every: 1.8, r0: .2, r1: .85, sec: .30, g: .7, c: AIR }, shed: { every: .075, c: PAPER, size: .13, thin: .8, out: 1.5, up: .8, life: .9 } };
/** the second: a line of ink off the tip of her finger */
const LASH = { spin: 1.1, from: .6, tail: [['ink', { w: .22, len: 3.8, at: .1 }], ['edge', { w: .030, len: 3.0, some: .75, c: CREAM, at: .4 }]], wake: { kind: 'ink', n: 4, open: .34, w: .13, len: 2.2, some: .95, at: .1 }, rings: { every: 1.8, r0: .15, r1: .75, sec: .30, g: .7, c: AIR }, shed: { every: .035, c: WETINK, size: .14, thin: 1.6, out: 1.2, up: .7, life: .8 } };
/** what her likenesses throw: smaller, with a green rim, so nobody takes them for her */
const GLASS = { body: [['drop', { size: .80, thick: 1, c: WETINK, hot: .5, glow: GREEN }]], spin: 1.1, from: .7, tail: [['ink', { w: .15, len: 2.4, at: .1 }]], wake: { kind: 'edge', n: 3, open: .30, w: .035, len: 1.6, some: .8, c: GREEN, at: .1 }, shed: { every: .07, c: WETINK, size: .10, thin: 1.6, life: .6 } };
const HIT = { star: ['ink', { n: 7, len: 1.75, w: .15, sec: .28, low: -.6, out: .3 }], chips: { n: 11, c: WETINK, thin: 1.5, size: .16, out: 3.6, up: 4.2, life: 1 }, bits: 3, dust: 0, ring: { r1: 1.4, g: .75, c: AIR } }, HURT = { ...HIT, ring: null };
export const look = L => {
  const B = L.board, v = L.ground(0, 0).clone(), w = v.clone(), both = (k, ms) => { L.buzz('right', k, ms); L.buzz('left', k, ms); }, high = e => B.fp ? B.tall(e) : 2.4;
  const puddle = (x, z, r, sec, k = 1) => { const b = L.bare(x, z, r); B.mark(L.ground(x, z).clone(), r * (.5 + .5 * b), sec, 8, [POOL[0], POOL[1], POOL[2], POOL[3] * k * (.35 + .65 * b)]); };
  /** a sheet of paper in this picture. Close to somebody's eyes it gets small and is gone */
  const sheet = (x, y, z, nx, ny, nz, size, roll = 0, of = SHEET) => { if (B.fp) size *= sm(Math.hypot(x - B.eye.x, y - B.eye.y, z - B.eye.z), .9, 2.2); if (size > .02) L.solid('page', x, y, z, nx, ny, nz, { size, roll, ...of }); };
  /** ink that is thrown: blots that fly like stones and come apart. blot: it bursts where it strikes */
  const ink = (x, y, z, o) => L.gush(x, y, z, { g: 12, c: BLACK, k: 1.1, ...o }), blot = (x, y, z, w, sec, n = 3, kind = 'surf') => L.plop(x, y, z, { w, sec, n, kind, c: BLACK, k: 1.1 });
  /** n scraps of paper that fly off (x, y, z), slow down in the air and come down swinging from side to side */
  const flutter = (x, y, z, { n = 6, out = 2.2, up = 2.6, size = .30, sec = 1.6, dir = null, of = SCRAP, r = .1 } = {}) => {
    n = Math.ceil(n * L.much(x, z)); const S = Array.from({ length: n }, (_, i) => { const a = dir ? Math.atan2(dir[1], dir[0]) + rnd(-1, 1) : (i + rnd(0, .8)) / n * 6.283, o = out * rnd(.4, 1.25), X = x + Math.cos(a) * r, Z = z + Math.sin(a) * r; return { x: X, y, z: Z, g: B.top(X, Z) + .05, vx: Math.cos(a) * o, vy: up * rnd(.4, 1.2), vz: Math.sin(a) * o, s: size * rnd(.6, 1.2), p: rnd(0, 6.28), w: rnd(1.4, 2.8) * (i & 1 ? 1 : -1), t: sec * rnd(.65, 1) }; });
    L.during(sec, (t, k, dt) => { const q = Math.min(1, dt * 3.4); for (const s of S) { if (t > s.t) continue; s.vx -= s.vx * q; s.vz -= s.vz * q; s.vy += (-1.7 - s.vy) * q; const on = s.y > s.g; if (on) { s.x += (s.vx + Math.sin(t * 5 + s.p) * .7) * dt; s.z += (s.vz + Math.cos(t * 4.3 + s.p) * .7) * dt; s.y = Math.max(s.g, s.y + s.vy * dt); s.a = s.p + t * s.w + .7 * Math.sin(t * 3.4 + s.p * 3); } sheet(s.x, s.y, s.z, on ? Math.cos(s.a) * .9 : .06, 1, on ? Math.sin(s.a) * .9 : .04, s.s * (1 - sm(t, s.t - .25, s.t)), (s.a || 0) * .7, of); } });
  };
  /** one stroke of a dry pen through (x, y, z), across the way (dx, dz): it is drawn in no time, and then it runs down */
  const stroke = (x, y, z, dx, dz, len, wide, sec) => {
    const h = Math.hypot(dx, dz) || 1, s = Math.random() < .5 ? 1 : -1, X = dz / h * s, Z = -dx / h * s, q = rnd(0, 9), D = Array.from({ length: 5 }, (_, i) => [(i + rnd(.1, .9)) / 5, rnd(.5, 1.3), rnd(.7, 1.3)]);
    L.during(sec, (t, k) => {
      const go = sm(t, 0, .08), some = 1 - k ** 3; if (t < .24) L.band('edge', x - X * len * .52, y + .24 * len - .62 * wide, z - Z * len * .52, X, -.44, Z, { w: wide * .30, len: len * 1.18 * go, some: 1 - (t / .24) ** 2, seed: q, c: CREAM }); for (const [o, w, l] of [[0, 1, 1], [.80, .32, .84], [-.72, .24, .70]]) L.band('ink', x - X * len * .5, y + .22 * len + o * wide, z - Z * len * .5, X, -.44, Z, { w: wide * w, len: Math.max(.05, len * 1.1 * l * go), some, seed: q + o });
      if (t > .07) for (const [f, l, w] of D) { const g = Math.min(1, (t - .07) * 3) * l * len * .20; L.band('ink', x + X * len * (f - .5), y + .44 * len * (.5 - f) - g, z + Z * len * (f - .5), 0, 1, 0, { w: wide * .22 * w, len: g + .05, some, seed: q + f }); }
    });
  };
  /** a page in the air, with three lines on it. n: which way its face looks, roll: how far it has turned in its own plane */
  const written = (x, y, z, nx, ny, nz, size, roll, lines = 3, old = false) => {
    const l = Math.hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l; sheet(x, y, z, nx, ny, nz, size, roll, old ? lines ? WORN : SCRAP : lines ? BLANK : SHEET); if (!B.fp || !lines) return; let ax = nz, az = -nx; const h = Math.hypot(ax, az) || .01; ax /= h; az /= h; const bx = ny * az, by = nz * ax - nx * az, bz = -ny * ax, c = Math.cos(roll), s = Math.sin(roll), X = [ax * c + bx * s, by * s, az * c + bz * s], Y = [-ax * s + bx * c, by * c, -az * s + bz * c], f = ((B.eye.x - x) * nx + (B.eye.y - y) * ny + (B.eye.z - z) * nz > 0 ? 1 : -1) * .05 * size;
    for (let i = 0; i < lines; i++) { const o = (i - (lines - 1) / 2) * .27 * size, r = .27 * size * (i === lines - 1 ? .6 : 1); L.band('ink', x + Y[0] * o - X[0] * .27 * size + nx * f, y + Y[1] * o - X[1] * .27 * size + ny * f, z + Y[2] * o - X[2] * .27 * size + nz * f, X[0], X[1], X[2], { w: .045 * size, len: r * 2, seed: i * 1.7 }); }
  };
  const TORN = { ...BLADE, body: (p, d, k, roll) => { const h = Math.hypot(d[0], d[2]) || .01, X = d[2] / h, Z = -d[0] / h; written(p.x, p.y, p.z, -d[0] * .62 + X * .46, .78, -d[2] * .62 + Z * .46, 1.30 * k, roll); } };
  /** the lash pulls torn slips along */
  const LINE = { ...LASH, body: (p, d, k, roll, s) => {
    L.solid('drop', p.x, p.y, p.z, -d[0], -d[1], -d[2], { size: 1.75 * k, thick: .46, c: WETINK, hot: 7.5, glow: BLACK, roll }); L.solid('drop', p.x + d[0] * 1.15 * k, p.y + d[1] * 1.15 * k, p.z + d[2] * 1.15 * k, -d[0], -d[1], -d[2], { size: .62 * k, thick: .52, c: WETINK, hot: 7.5, glow: BLACK, roll });
    for (let i = 0; i < 4; i++) { const f = (.55 + i * .55) * k, a = roll * 1.2 + i * 2.2, h = Math.hypot(d[0], d[2]) || .01, c = Math.cos(a) * .30 * k; if (s.way > f + .3) written(p.x - d[0] * f + d[2] / h * c, p.y - d[1] * f + Math.sin(a) * .30 * k, p.z - d[2] * f - d[0] / h * c, Math.cos(a * 1.6), .55 + .4 * Math.sin(a * 1.1), Math.sin(a * 1.6), (.76 - .08 * i) * k, a * 1.7, i & 1 ? 0 : 2, true); }
  } };
  /** what she throws leaves her left hand, wherever it is drawn just then; it bends over to its way within a few paces. In a headset it comes out of the book: there both hands are your own */
  const thrown = (q, x, y, z, dt, o) => {
    let s = q.look; const first = !s; if (first) { let dx = 0, dy = 0, dz = 0; if (B.fp && q.src && !(L.own(q.src) && L.S.xr)) { L.hand(q.src, 'L', v); dx = v.x - x; dy = v.y - y; dz = v.z - z; if (Math.hypot(dx, dy, dz) > 3) dx = dy = dz = 0; } s = q.look = Object.assign(L.leave(q, x + dx, y + dy, z + dz, o), { off: [dx, dy, dz] }); if (q.src && q.src.an & 1) s.roll = 0; }
    const k = Math.exp(-3.2 * s.way / 3); L.missile(q, x + s.off[0] * k, y + s.off[1] * k, z + s.off[2] * k, dt, o); return first;
  };
  /** which way whoever is looking has it to their right, at (x, z) */
  const right = (x, z) => { const dx = x - B.eye.x, dz = z - B.eye.z, l = Math.hypot(dx, dz) || 1; return [-dz / l, dx / l]; };
  /** motes of gold that rise along somebody who has been healed */
  const motes = e => { let n = 0; L.during(1, t => { if (!e.alive || t < n) return; n = t + .05; const p = L.body(e, 0, 0, v), H = high(e); for (let i = 0; i < 2; i++) { const q = rnd(0, 6.28), r = L.own(e) ? .9 : rnd(.35, .6); B.spark(p.x + Math.cos(q) * r, p.y + rnd(.05, H * .5), p.z + Math.sin(q) * r, 0, rnd(1.6, 2.4), 0, rnd(.6, .9), .20, [1.2, .86, .36]); } }); };
  let left = null;          // where somebody has just gone from, and who
  return {
    tone: [GOLD, GREEN, GREEN, GOLD],
    struck: s => {
      const own = s.own, f = own ? 2.3 : 0, x = s.x - s.dx * f, y = s.y - (own ? .2 : 0), z = s.z - s.dz * f, dir = [-s.dx, -s.dz], T = L.tamed(s), page = !own && s.k >= 1 && T > .75 && !(s.u && (s.u.echo || s.u.an & 1)), k = s.k * T * (s.crit ? 1.25 : 1) * (page || s.k < 1 ? 1 : 1.12); L.land(s, own ? HURT : HIT); ink(x, y, z, { n: own ? 7 : s.k < 1 ? 4 : 11, out: own ? 2.3 : 4 * k, up: own ? 2.6 : 3.6 * k, w: own ? .13 : .28 * k, len: own ? .8 : 1.45 * k, sec: own ? .5 : .66, dir, fan: 2.2, kind: own ? 'bead' : 'surf' }); L.later(page ? .15 : 0, () => blot(x, y, z, own ? .17 : .48 * k, own ? .30 : .42, own ? 2 : 3, own ? 'bead' : 'surf'));
      if (page) L.during(.17, t => written(s.x - s.dx * .45, s.y + .05, s.z - s.dz * .45, -s.dx, .12, -s.dz, 1.45 * k * (1.06 - .5 * t), .30, 3));          // the page slaps flat against him, then it tears
      L.later(page ? .15 : 0, () => flutter(x, y + .1, z, { n: own ? 4 : s.k < 1 || T < .9 || s.u && s.u.echo ? 3 : 7, out: own ? 2.4 : 4.2 * T, up: 3.2, size: own ? .30 : .58 * k, r: .22, dir }));
      if (!own && s.k >= 1) L.later(page ? .12 : 0, () => { L.star(x, y, z, 'dust', { n: 6, len: 1.75 * k, w: .34 * k, sec: .27, low: -.5, some: .95, c: CREAM, k: .95, out: .30 }); L.star(x, y, z, 'edge', { n: 8, len: 1.95 * k, w: .085 * k, sec: .27, low: -.6, some: .9, c: GILT, k: .9, out: .40 }); });
      if (s.vis < 0 || s.e.isBuilding) return; if (!own) stroke(s.x, s.y, s.z, s.dx, s.dz, 2.3 * k, .13 * k, .42); if (s.k >= 1 && !own) puddle(s.x + s.dx * .4, s.z + s.dz * .4, .55, 2.2);
      if (s.e.alive) L.drip(s.e, { sec: .8, every: .10, c: WETINK, size: .10 });
    },
    shot: {
      40(q, x, y, z, dt) {
        const o = q.src && q.src.echo ? GLASS : q.src && (q.look ? q.look.ink : q.src.an & 1) ? LINE : TORN, first = thrown(q, x, y, z, dt, o), s = q.look; if (!first) return; s.ink = o === LINE; if (!B.fp || o === GLASS) return; const own = L.own(q.src); if (s.ink) L.star(s.x, s.y, s.z, 'ink', { n: 5, len: own ? .55 : 1, w: .10, sec: .24, low: -.6, from: [s.d[0], s.d[2]] }); else flutter(s.x, s.y, s.z, { n: own ? 2 : 4, out: 1.6, up: 1.4, size: own ? .13 : .20, dir: [s.d[0], s.d[2]] }); L.air(s.x, s.y, s.z, ...s.d, { n: 1, r0: .12, r1: .9, far: 1.1, sec: .28, g: .7, c: AIR });
      },
    },
    cast: [
      // Foretell: she reads it with a finger, then holds it out to him
      ({ u, sec, x, y, at }) => { L.charge(u, { sec, down: .45, most: .7, c: GOLD, part: [.5, .1, 1] }); L.play('foretell', u, x, y, 0, { land: sec, at }); if (u === L.me) L.buzz('left', .35, 160); },
      // Echoes: one to the left, two to the right
      ({ u, sec, x, y }) => { L.charge(u, { sec, down: .45, most: .8, c: GREEN, part: [1, .3, 1] }); L.play('echoes', u, x, y, 0, { land: sec }); if (u === L.me) { L.later(.13, () => L.buzz('left', .4, 50)); L.later(.30, () => L.buzz('right', .4, 50)); } },
      // Revision: the book is clapped shut before her face
      ({ u, sec, x, y }) => { L.charge(u, { sec, down: .35, most: .7, c: GOLD, part: [.3, .3, 1] }); L.play('revision', u, x, y, 0, { land: sec }); if (u === L.me) L.later(sec, () => both(.6, 50)); },
      // Not the Ending: the finger is set far out on the right, and drawn to the left before everybody's eyes. The stroke stays in the air as a thread of gold
      ({ u, sec, x, y }) => {
        L.charge(u, { sec, down: .55, most: .9, c: GOLD, part: [1, .1, .5] }); L.play('golden_page', u, x, y, 0, { land: sec + .03 }); if (u === L.me) L.buzz('left', .4, 320); if (!B.fp) return;
        const own = L.own(u), f = [Math.sin(u.face), Math.cos(u.face)], r = [-f[1], f[0]], half = own ? 2.1 : 1.5, far = own ? 3 : 1.15; L.during(1.05, t => {
          if (t < .20) return; const len = half * 2 * sm(t, .20, .38), p = L.body(u, 0, 0, v), y = p.y + high(u) * (own ? 1.06 : .92), X = p.x + f[0] * far + r[0] * half, Z = p.z + f[1] * far + r[1] * half, thin = 1 - sm(t, .62, 1.05); if (len < .06 || thin < .03) return; const hx = X - r[0] * len, hz = Z - r[1] * len, hy = y + .10 * len;
          for (const [kind, a, c] of [['ink', .19, null], ['vane', .15, GILT]]) L.band(kind, hx, hy, hz, r[0], -.10, r[1], { w: a * (own ? 1 : 1.3) * thin, len, seed: u.id * .7 + .2, c }); /* leaf gold on wet ink */ if (t < .40) { L.chips(hx, hy, hz, { n: 1, r: .05, out: .6, up: .4, size: .09, c: LEAF, thin: .8, hot: .8, life: .8 }); B.glow(hx, hy, hz, .26, [1.4, 1, .42, .8]); } else if (Math.random() < .3) { const q = Math.random(); L.chips(X - r[0] * len * q, y + .10 * len * q, Z - r[1] * len * q, { n: 1, r: 0, out: .2, up: .1, size: .07, c: LEAF, thin: .8, hot: .8, life: .9 }); }
        });
      },
    ],
    /** the place she leaves, and the place where she looks over the edge of her book. The pages take their quarter of a second, however far it is */
    blink({ u, x, y, back }) {
      if (!back) { left = { id: u.id, x, y }; const p = L.ground(x, y); if (!L.own(u)) { ink(p.x, p.y + 1.3, p.z, { n: 8, out: 2.6, up: 3, w: .17, len: 1.4, sec: .55 }); flutter(p.x, p.y + 1.4, p.z, { n: 6, out: 2.4, up: 2.2, size: .42 }); } return; }
      const own = L.own(u), g = left, p = L.ground(x, y).clone(), a = g && g.id === u.id ? L.ground(g.x, g.y).clone() : p.clone(), d = a.distanceTo(p), f = [Math.sin(u.face), Math.cos(u.face)], H = high(u); if (d > .5) for (let i = 0; i < 7; i++) { const q = i * 2.4, s = v.set(a.x + Math.cos(q) * .4, a.y + H * (.25 + .09 * i), a.z + Math.sin(q) * .4).clone(), k = i & 1 ? 1 : -1, e = w.set(p.x + f[1] * k * (own ? 1 + .1 * i : .5 + .1 * i), p.y + H * (own ? .34 + .07 * i : .25 + .09 * i), p.z - f[0] * k * (own ? 1 + .1 * i : .5 + .1 * i)).clone(); if (own) { e.x += f[0] * 2.8; e.z += f[1] * 2.8; } L.fly('page', s, e, { t: L.now + i * .012, sec: .25, up: .25 + d * .035, spin: 1.3 * k, tumble: 1.6, size: own ? .40 : .56, ...SHEET, then: () => { if (i < 5) flutter(e.x, e.y, e.z, { n: 1, out: .9, up: .8, size: own ? .34 : .46, sec: 1.7 }); } }); }
      if (!own) L.later(.24, () => L.star(p.x, p.y + 1.2, p.z, 'ink', { n: 5, len: 1, w: .15, sec: .30, low: 0 }));
    },
    zone: {
      /** the page leaves the book and stays open beside his head. Three lines are written on it, wetter with every wound he gets meanwhile; then it claps shut */
      foretell({ x, y, first, on: e, u }) {
        if (!e) return; const own = L.own(e), T = [1, 1.9, 2.55], from = u ? (B.fp ? L.hand(u, 'tip') : L.body(u, 0, .7)).clone() : null, at = v.clone(); let side = null, turn = null, done = 0; if (e === L.me) L.buzz('left', .3, 120);
        const large = () => own ? .30 : B.fp ? clamp(Math.hypot(at.x - B.eye.x, at.z - B.eye.z) * .10, .75, 1.9) : 1.7;
        const place = dt => { const p = L.body(e, 0, 0, w), H = high(e); if (own) { const a = Math.atan2(Math.sin(e.face), Math.cos(e.face)); if (turn === null) turn = a; turn += Math.atan2(Math.sin(a - turn), Math.cos(a - turn)) * Math.min(1, dt * 5); const q = turn + .56; return at.set(p.x + Math.sin(q) * 1.8, p.y + H * .84 + .42, p.z + Math.cos(q) * 1.8); } const r = right(p.x, p.z); if (!side) side = r; side[0] += (r[0] - side[0]) * Math.min(1, dt * 6); side[1] += (r[1] - side[1]) * Math.min(1, dt * 6); const o = large() * .72 + .35 + e.radius * .6; return at.set(p.x + side[0] * o, p.y + H * (B.fp ? 1.02 : 1.35) + large() * .35 + .06 * Math.sin(L.now * 2.1), p.z + side[1] * o); };
        if (from) L.during(.16, (t, k, dt) => { const p = place(dt), q = k * k * (3 - 2 * k); written(mix(from.x, p.x, q), mix(from.y, p.y, q) + .5 * Math.sin(q * 3.14), mix(from.z, p.z, q), Math.cos(t * 26), .5, Math.sin(t * 26), mix(own ? .3 : .5, large() * 1.7, q), t * 20, 0); });
        B.spells.start((t => { let was = 0; return t => {
          const dt = Math.max(0, t - was); was = t; if (!e.alive || t > .3 && !e.fate) return false; if (!L.sees(e)) { done = T.filter(s => t >= s).length; return true; } const p = place(dt), far = Math.hypot(p.x - B.eye.x, p.z - B.eye.z), size = large(), wet = e.fate ? clamp((e.fate.taken || 0) / (e.maxhp * .30)) : 0, shut = 1 - sm(t, first - .20, first - .02); let lines = 0; for (const [i, s] of T.entries()) { lines += sm(t, s, s + .32); if (t >= s && done <= i) { done = i + 1; L.play('page_hit', u, e.x, e.y, -4, { at: e, rate: 1 - .06 * i }); if (e === L.me) L.buzz('left', .3, 40); L.chips(p.x, p.y, p.z, { n: 2 + i, r: size * .4, out: .5, up: .3, size: own ? .05 : .10, c: WETINK, thin: 1.6, life: .8 }); } }
          if (t > .13) B.spells.put(B.spells.pages, p.x, p.y, p.z, size, lines, sm(t, .13, .17) * (1 - sm(far, 20, 24)), wet, shut); if (wet > .15 && Math.random() < dt * 7 * wet) L.chips(p.x + rnd(-.3, .3) * size, p.y - size * .8, p.z, { n: 1, r: .1, out: .1, up: 0, size: own ? .05 : .11, c: WETINK, thin: 1.8, life: .9 }); return true; }; })());
      },
      /** where she stood hangs a figure of ink, and writing that winds itself faster and closer round it, until it bursts */
      afterimage({ x, y, r, first, team, u }) {
        const p = L.ground(x, y).clone(), g = B.hAt(x, y), k = L.bare(x, y, 1); L.mark(x, y, r, first, team, [.46, .62, .44]); if (u) L.still(u.id, first, [.03, .04, .034], -.22); puddle(x, y, 1.15, first + .3, .9); L.play('revision', u, x, y, -8, { rate: .7 }); L.later(first - .27, () => L.play('rewrite', u, x, y, 0, { land: .27, wide: u === L.me }));
        B.spells.start(t => { if (t > first) return false; const q = t / first, f = sm(t, first * .70, first), v = sm(t, 0, .12) * (.55 + .45 * k); for (const [i, [h, R]] of [[.45, 1.0], [1.05, .82], [1.62, .92], [2.15, .62]].entries()) B.spells.writing(x, g + h * (B.fp ? 1 : 1.2), y, R * (1 + .18 * Math.sin(t * 6 + i) * (1 - f) - .34 * f), .30, (i & 1 ? -1 : 1) * (t * 1.6 + q * q * q * 9) + i * 2, v); return true; });
        let n = 0; L.during(first, t => { if (t < n) return; n = t + .11 - .07 * t / first; const q = rnd(0, 6.28); L.chips(x + Math.cos(q) * .6, g + rnd(.4, 2.2), y + Math.sin(q) * .6, { n: 1, r: .1, out: .6, up: .5, size: .13, c: WETINK, thin: 1.6, life: 1 }); });
      },
    },
    fx: {
      /** the page claps shut: a black stroke goes through him, the ink splashes, scraps of paper fall */
      fate({ x, y, a, u }) {
        const S = L.S.sim, e = S.near(x, y, .8).sort((p, q) => Math.hypot(p.x - x, p.y - y) - Math.hypot(q.x - x, q.y - y))[0], own = e && L.own(e), p = L.ground(x, y).clone(), H = e ? high(e) : 2.4; if (!B.inView(p, 2)) return; const k = 1 + .35 * clamp((a || 0) / 500); let dx = x - B.eye.x, dz = y - B.eye.z, X = x, Z = y; if (own) { dx = Math.sin(e.face); dz = Math.cos(e.face); X += dx * 2.3; Z += dz * 2.3; } const Y = p.y + H * (own ? .52 : .56);
        stroke(X, Y, Z, dx, dz, own ? 1.7 : 4.8 * k, own ? .09 : .23 * k, .62); ink(X, Y, Z, { n: own ? 8 : 15, out: own ? 2.4 : 5, up: own ? 2.6 : 5.4, w: own ? .13 : .34, len: own ? .8 : 2 * k, sec: own ? .55 : .85, kind: own ? 'bead' : 'surf' }); blot(X, Y, Z, own ? .20 : .72 * k, own ? .34 : .50, own ? 2 : 4, own ? 'bead' : 'surf'); L.star(X, Y, Z, 'ink', { n: 5, len: own ? .7 : 1.9, w: own ? .08 : .16, sec: .24, low: -.4, out: .3 }); if (!own) { const r = right(x, y); flutter(x + r[0] * 1.3, Y + .6, y + r[1] * 1.3, { n: 7, out: 2, up: 2.4, size: .5, sec: 2 }); } L.chips(X, Y, Z, { n: own ? 6 : 20, r: .25, out: 4, up: 4.6, size: .19, c: WETINK, thin: 1.5, life: 1.2 }); flutter(X, Y + (own ? 0 : .5), Z, { n: own ? 4 : 10, out: 3, up: 3.2, size: own ? .24 : .5, sec: 1.9 }); L.air(X, Y, Z, 0, 1, .001, { n: 1, r0: .3, r1: own ? 1 : 2.3, far: 0, sec: .34, g: .8, c: AIR }); puddle(x, y, own ? .8 : 1.5, 3); for (const q of own ? [] : [.4, 2.5, 4.4]) puddle(x + Math.cos(q) * 1.35, y + Math.sin(q) * 1.35, .55, 2.6);
        if (e && e === L.me) both(1, 160); if (u === L.me) L.buzz('left', .35, 40);
      },
      /** one of her likenesses: a shape cut out of paper unfolds beside her, and falls off a figure of green glass */
      echo({ x, y, u }) {
        const p = L.ground(x, y).clone(); if (!B.inView(p, 2)) return; const face = u ? u.face : 0, own = u && L.own(u), s = u && (x - u.x) * Math.cos(face) - (y - u.y) * Math.sin(face) > 0 ? 1 : -1, H = B.fp ? 1.32 : 1.6, size = (own ? 2.0 : 1.9) * (B.fp ? 1 : 1.2); if (own) flutter(p.x, p.y + .9, p.z, { n: 3, out: 1.8, up: 2.2, size: .36, sec: 1.4, r: .5 }); else L.during(.36, t => { const q = sm(t, 0, .20) - .8 * sm(t, .26, .36), a = face + (1 - q) * 1.5 * s; written(p.x, p.y + .15 + H * (.2 + .8 * q), p.z, Math.sin(a), .10, Math.cos(a), size * (.25 + .75 * q), (1 - q) * .8 * s, 0); });
        L.later(.29, () => { if (own) return; flutter(p.x, p.y + H, p.z, { n: 8, out: 2.2, up: 1.6, size: .52, sec: 1.7, r: .4 }); L.star(p.x, p.y + H, p.z, 'edge', { n: 7, len: 1.2, w: .045, sec: .26, low: -.6, c: GREEN }); }); puddle(x, y, .8, 1.4, .8); L.star(p.x, p.y + .15, p.z, 'ink', { n: 6, len: 1.1, w: .18, sec: .36, low: .1 });
      },
      /** it folds up flat again and falls to the ground as a sheet */
      echoend({ x, y }) {
        const p = L.ground(x, y).clone(); if (!B.inView(p, 2)) return; const a = rnd(0, 6.28), k = .4 + .6 * L.bare(x, y, 1); L.star(p.x, p.y + 1.2, p.z, 'edge', { n: 7, len: 1.1, w: .045, sec: .24, low: -.5, c: GREEN }); L.during(1.7, t => { const q = sm(t, .05, .62), y1 = 1.30 * (1 - q * q) + .05; sheet(p.x + Math.sin(a) * q * .7, p.y + y1, p.z + Math.cos(a) * q * .7, Math.sin(a) * (1 - q) + .04, .08 + q, Math.cos(a) * (1 - q) + .1 * Math.sin(t * 9) * (1 - q), 2.3 * k * (1 - sm(t, 1.4, 1.7)), a + t * (1 - q)); }); flutter(p.x, p.y + 1.4, p.z, { n: 4, out: 1.6, up: 1.4, size: .36 * k }); puddle(x, y, .7, 2, .7);
      },
      /** what she left behind bursts: ink and pages, as far as the ring */
      rewrite({ x, y, r, u }) {
        const p = L.ground(x, y).clone(); if (!B.inView(p, r)) return; const me = L.me, k = L.bare(x, y, 1.5), team = u ? u.team : -1; ink(p.x, p.y + 1.1, p.z, { n: k < 1 ? 9 : 17, r: .3, out: 6.6 * (.5 + .5 * k), up: 6.4, w: .34, len: 2.5 * (.4 + .6 * k), sec: .95 }); blot(p.x, p.y + 1.1, p.z, .84 * (.5 + .5 * k), .55, 5); L.star(p.x, p.y + 1.1, p.z, 'ink', { n: 7, len: 2.6 * (.4 + .6 * k), w: .17, sec: .26, low: -.25, out: .8 }); L.star(p.x, p.y + 1.1, p.z, 'edge', { n: 9, len: 2.4 * (.4 + .6 * k), w: .05, sec: .30, low: -.3, out: .8, c: CREAM }); L.chips(p.x, p.y + .8, p.z, { n: k < 1 ? 14 : 30, r: .5, out: 6, up: 5.6, size: .22, c: WETINK, thin: 1.5, life: 1.4 }); flutter(p.x, p.y + 1.2, p.z, { n: k < 1 ? 7 : 15, out: 6.5, up: 3.4, size: .32 + .28 * k, sec: 2.1, r: .4 }); L.air(p.x, p.y + .25, p.z, 0, 1, .001, { n: 1, r0: .5, r1: r * 1.05, far: .1, sec: .40, g: .85, c: AIR });
        puddle(x, y, 1.6, 3.2); for (let i = 0; i < 6; i++) { const q = (i + rnd(-.3, .3)) / 6 * 6.283, f = r * rnd(.55, .88), X = x + Math.cos(q) * f, Z = y + Math.sin(q) * f; if (!me || L.bare(X, Z, .6) > .3) L.later(.10 + .12 * i / 6, () => puddle(X, Z, rnd(.5, .85), 3)); } L.gust(x, y, r * 1.4, .35, 1, .7);
        for (const e of L.S.sim.near(x, y, r)) if (e.team !== team && !e.isBuilding && e.alive) { L.sign(e, 'slow', 1.6, u); if (!L.own(e)) { const q = L.body(e, 0, .5, v); ink(q.x, q.y, q.z, { n: 6, out: 2.4, up: 2.8, w: .22, len: 1.1, sec: .5 }); } L.drip(e, { sec: 1.5, c: WETINK }); if (e === me) both(.8, 120); } if (u === me) L.buzz('left', .4, 60);
      },
      /** the thread winds itself round every friend: as long as it holds, nobody falls */
      grace({ x, y, r, u }) {
        const S = L.S.sim, me = L.me, team = u ? u.team : -1, a = u ? (B.fp ? L.body(u, 0, .92) : L.body(u, 0, .8)).clone() : L.ground(x, y).clone(); L.mark(x, y, r, .9, u ? team : me ? me.team : 0, [.86, .66, .28], { fill: false }); if (u === me) both(.4, 300);
        for (const e of S.heroes) if (e.alive && e.team === team && e.graceT > 0 && Math.hypot(e.x - x, e.y - y) <= r + 1) {
          const own = L.own(e), T = e.graceT, d = Math.hypot(e.x - x, e.y - y), late = .02 + .22 * Math.min(1, d / r), b = L.body(e, late, .62).clone(); if (e !== u) L.fly('page', a, b, { sec: late, up: .3 + d * .04, spin: 2, tumble: 1, size: .55, ...GOLDEN });
          L.later(late, () => { if (!e.alive) return; if (e === me && e !== u) both(.3, 250); L.sign(e, 'grace', T, u); if (own) for (const [kind, w, c, k] of [['ink', .15, null, 1], ['vane', .12, GILT, 1]]) L.belt(e, T, { kind, w, c, k, n: 6, h: .95, r: 2.4, turn: .35, some: .95, going: () => e.graceT > 0 }); if (!own) L.star(b.x, b.y, b.z, 'edge', { n: 6, len: 1.2, w: .05, sec: .28, low: -.4, c: [1, .80, .36] });
            if (!own) B.spells.start(t => { const q = L.body(e, 0, 0, w), far = B.fp ? Math.hypot(q.x - B.eye.x, q.z - B.eye.z) : 0, size = B.fp ? clamp(far * .062, .52, 1.15) : 1.1, open = sm(t, 0, .12) * (1 - sm(t, T - .20, T - .02)); if (!e.alive || e.graceT <= 0 || t > T) return false; if (L.sees(e)) B.spells.put(B.spells.pages, q.x, q.y + high(e) * 1.12 + size + .05 * Math.sin(t * 2.4), q.z, size, 3 + sm(t, .12, .34), 1 - sm(far, 24, 30), -1, open); return true; });
            let was = e.hp, next = 0; L.during(T + .3, () => { if (!e.alive || e.graceT <= 0) return false; const q = L.body(e, 0, 0, v), H = high(e), o = own ? 1.5 : 0;
              if (e.hp <= was - 1 && e.hp < e.maxhp * .08 && L.now > next) { next = L.now + .5; const X = q.x + Math.sin(e.face) * o, Z = q.z + Math.cos(e.face) * o; L.star(X, q.y + H * .6, Z, 'edge', { n: own ? 4 : 8, len: own ? .7 : 1.3, w: .05, sec: .30, low: -.4, c: [1, .80, .36] }); flutter(X, q.y + H * .6, Z, { n: own ? 2 : 4, out: 3, up: 3, size: .20, of: GOLDEN, sec: 1.2 }); L.play('page_hit', u, e.x, e.y, 6, { at: e, rate: 1.5 }); if (e === me) both(.8, 90); } was = e.hp; }); });
          L.later(Math.max(0, T - .27), () => { if (e.alive && e.graceT > 0 && e.graceT < .6) L.play('grace_end', u, e.x, e.y, 0, { at: e }); });
        }
      },
      /** two golden pages clap shut over him, and it has healed him */
      graceend({ x, y }) {
        const S = L.S.sim, e = S.heroes.find(h => h.alive && Math.hypot(h.x - x, h.y - y) < .4), own = e && L.own(e), p = L.ground(x, y).clone(), H = e ? high(e) : 2.4; if (!B.inView(p, 2)) return; if (!own) L.during(.36, t => { const q = e ? L.body(e, 0, 0, v) : p, r = right(q.x, q.z), k = sm(t, .04, .24), o = .62 * (1 - k) + .03, f = 1 - sm(t, .27, .36); for (const s of [1, -1]) L.solid('page', q.x + r[0] * o * s, q.y + H * .60, q.z + r[1] * o * s, r[0] * s * k - r[1] * (1 - k), .05, r[1] * s * k + r[0] * (1 - k), { size: 1.7 * f, ...GOLDEN }); });
        L.later(own ? 0 : .22, () => { if (e && e.alive) motes(e); if (!own) { L.star(p.x, p.y + H * .6, p.z, 'edge', { n: 8, len: 1.5, w: .05, sec: .30, low: -.2, c: [1, .80, .36] }); flutter(p.x, p.y + H * .7, p.z, { n: 6, out: 2, up: 2.4, size: .24, of: GOLDEN, sec: 1.6 }); } if (e === L.me) both(.35, 200); });
      },
    },
    frame() {
      // the next page lifts itself out of the open book
      L.next(ME, (u, g, p, d, own) => { const a = B.fp && B.live.get(u.id), m = a && a.ch.meta; if (!m || !m.grip || u.echo) return; a.point(a.ch.weapon, m.grip, w).multiplyScalar(1 / U); w.subVectors(p, w).normalize(); const s = own ? .25 : .50, o = s * (-.42 + .52 * g), t = L.now * 3 + u.id, X = d[2], Z = -d[0], i = .16 * Math.sin(t) * g; const n = [p.x + w.x * o, p.y + w.y * o, p.z + w.z * o, d[0] + X * i, -w.y * .1 + .12 * Math.sin(t * 1.7), d[2] + Z * i], q = .10 * Math.sin(t * .8); if (own) L.solid('page', ...n, { size: s, ...SHEET, roll: q }); else sheet(...n, s, q); }, { at: 'tip', late: .16, sec: .30 });
    },
  };
};
