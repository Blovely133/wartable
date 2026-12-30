// How Marina fights, and how her powers look and sound: the deep, and what lives in it. Her water is not Maelis' water: it is dark, heavy and cold, and something swims in it. What is bright is only the foam, and the light on the three points of her trident.
// She sways as on a deck and works like a fisher: throw, wait, haul. Every power is a call, and an answer from below.
import { U } from '../world.js';
const ME = 9, SPRAY = [.46, .64, .74], MIST = [.62, .74, .80], LAMP = [.30, .72, 1.30], AIR = [.60, .80, .90], WET = [.012, .035, .05, .55], SWELL = [.09, .24, .33], GRAVE = [.06, .16, .23];
/** what is solid of it has the surface of water: more.js paints that */
const WATERY = { c: [.06, .17, .27], hot: 7.5 };
const rnd = (a, b) => a + Math.random() * (b - a), clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, sm = (v, a = 0, b = 1) => { v = clamp((v - a) / (b - a)); return v * v * (3 - 2 * v); }, mix = (a, b, k) => a + (b - a) * k;
/** '' is silent here: it is played below, because it has to begin before what one sees arrives */
export const sound = { cast: ['', '', '', ''], fx: { song: [''], breach: [''] }, zone: { pod: [''], leviathan: [''] }, also: ['riptide', 'riptide_pull', 'pod', 'deep_song', 'leviathan_rise', 'leviathan'] };
/** on a flat screen: [seconds, right hand, where its weapon points, left hand, where it points], the last one: back at rest. hit: her two ordinary strikes, the thrust and the bucket */
export const hands = [
  { at: .3, k: [[.16, [.38, .04, -.48], [-.08, -.06, -.99], [-.12, -.1, -.66], [.7, .6, -.1]], [.24, [.39, .05, -.45], [-.08, -.06, -.99], [-.12, -.1, -.66], [.7, .6, -.1]], [.3, [.05, -.15, -.82], [-.02, -.08, -.99], [-.36, -.34, -.44], [-.1, .1, -1]], [.4, [.05, -.16, -.82], [-.02, -.08, -.99], [-.09, -.22, -.72], [0, -.1, -1]], [.62, [.05, -.16, -.82], [-.02, -.08, -.99], [-.09, -.22, -.72], [0, -.1, -1]], [1.05]] },
  { at: .2, k: [[.09, [-.10, -.34, -.50], [-.94, -.28, -.18], [-.34, -.32, -.46], [.45, .55, -.7]], [.145, [.06, -.37, -.60], [-.25, -.10, -.96], [-.34, -.31, -.48], [-.2, .5, -.6]], [.2, [.26, -.29, -.56], [.55, -.30, -.78], [-.34, -.28, -.52], [-.9, .3, 0]], [.32, [.44, -.26, -.5], [.72, -.1, .55], [-.26, .06, -.56], [-.95, .2, 0]], [.55, [.44, -.26, -.5], [.72, -.1, .55], [-.26, .07, -.56], [-.95, .2, 0]], [.95]] },
  { at: .45, k: [[.2, [.44, -.24, -.54], [.05, 1, -.04], [-.02, -.27, -.48], [.7, .7, 0]], [.45, [.48, -.22, -.54], [.16, 1, -.02], [-.02, -.25, -.46], [.7, .7, 0]], [.9, [.48, -.21, -.55], [.18, 1, -.02], [-.03, -.25, -.46], [.7, .7, 0]], [1.3, [.48, -.22, -.54], [.14, 1, -.02], [-.01, -.25, -.46], [.7, .7, 0]], [1.75]] },
  { at: .4, k: [[.22, [.42, -.26, -.46], [.16, -.62, .76], [.24, -.24, -.52], [.16, -.62, .76]], [.4, [.42, -.27, -.46], [.16, -.62, .76], [.24, -.25, -.52], [.16, -.62, .76]], [.8, [.4, -.04, -.5], [.1, .46, .88], [.26, -.1, -.54], [.1, .46, .88]], [1.2, [.17, .09, -.50], [0, .96, -.26], [.13, -.08, -.52], [0, .96, -.26]], [1.55, [.17, .07, -.55], [-.02, .6, -.8], [.13, -.08, -.50], [-.02, .6, -.8]], [1.75, [.19, -.30, -.62], [-.07, -.22, -.97], [-.42, -.12, -.48], [-.2, .5, .8]], [2.1, [.19, -.31, -.62], [-.07, -.22, -.97], [-.42, -.11, -.48], [-.2, .5, .8]], [2.55]] },
];
hands.hit = [
  [[.11, [.36, -.20, -.40], [-.10, .06, -.99], [-.04, -.24, -.62], [.6, .4, -.5]], [.21, [.38, -.18, -.30], [-.11, .03, -.99], [-.03, -.24, -.60], [.6, .4, -.5]], [.32, [.12, -.25, -.86], [-.02, -.01, -1], [-.10, -.30, -.70], [.4, .3, -.8]], [.43, [.12, -.26, -.86], [-.02, -.02, -1], [-.40, -.30, -.50], [-.3, .4, -.8]], [.56, [.28, -.32, -.66], [.04, .55, -.83], [-.34, -.33, -.48], [.3, .5, -.8]], [.84]],
  [[.12, [.46, -.42, -.40], [.34, -.62, -.62], [.16, -.40, -.52], [.4, .2, -.8]], [.21, [.48, -.44, -.32], [.44, -.72, -.36], [.18, -.42, -.48], [.4, .2, -.8]], [.32, [.22, -.27, -.72], [-.12, .16, -.98], [-.02, -.38, -.54], [.3, .3, -.9]], [.43, [.27, -.06, -.62], [-.20, .90, -.40], [-.30, -.34, -.48], [.3, .5, -.8]], [.58, [.38, -.22, -.58], [.06, .97, -.24], [-.30, -.33, -.50], [.4, .5, -.7]], [.86]],
];
/** the hook has caught somebody: both fists to the left hip */
const second = [[.2, [-.14, -.23, -.5], [.55, .1, -.83], [-.33, -.27, -.42], [.55, .1, -.83]], [.5, [-.15, -.24, -.48], [.55, .1, -.83], [-.34, -.28, -.42], [.55, .1, -.83]], [.9]];
/** what leaves the three points: a trident of water, three heavy drops beside each other whose strands run together into one shaft */
const TRIDENT = { spin: .35, from: .55, rings: { every: 2.2, r0: .2, r1: 1, sec: .32, g: .65, c: AIR } };
const HIT = { bits: 3, dust: 0 };
const HARPOON = { spin: 1.4, from: .7, tail: [['surf', { w: .34, len: 2.8, at: .2 }]], wake: { kind: 'surf', n: 5, open: .5, w: .17, len: 2, some: 1, at: .55 }, rings: { every: 1.5, r0: .2, r1: 1.05, sec: .34, g: .85, c: AIR } };
export const look = L => {
  const B = L.board, v = L.ground(0, 0).clone(), w = v.clone(), both = (k, ms) => { L.buzz('right', k, ms); L.buzz('left', k, ms); }, high = e => B.fp ? B.tall(e) : 2.4;
  /** two ways across d */
  const across = d => { const h = Math.hypot(d[0], d[2]); return h < .02 ? [1, 0, 0, 0, 0, 1] : [d[2] / h, 0, -d[0] / h, -d[1] * d[0] / h, h, -d[1] * d[2] / h]; };
  /** one strand of her water in this picture: dark and heavy, with lace of foam on it. some: below 1 it comes apart into drops */
  const flow = (x, y, z, dx, dy, dz, { w = .2, len = 2, some = 1, seed = 0, kind = 'surf' } = {}) => L.band(kind, x, y, z, dx, dy, dz, { w, len, some, seed });
  /** a lump of it round (x, y, z), w paces to every side. (dx, dy, dz): any way across one's sight */
  const lump = (x, y, z, dx, dy, dz, w, o) => { const l = w / (Math.hypot(dx, dy, dz) || 1); flow(x - dx * l, y - dy * l, z - dz * l, dx, dy, dz, { ...o, w, len: 2 * w }); };
  /** where it breaks: heavy lumps that swell, sink and come apart. w: how wide one of them gets */
  const burst = (x, y, z, w, sec, n, kind) => L.plop(x, y, z, { w, sec, n, kind });
  /** drops that stay behind what flies along d, between a and b paces behind p */
  const trail = (p, d, k, s, n, a, b) => { const [ax, ay, az, bx, by, bz] = across(d); for (let i = 0; i < n; i++) { const f = a + (b - a) * ((i + .5) / n + .08 * Math.sin(s.way * 2 + i * 5)), A = s.seed * 6.28 + i * 2.4, r = (.16 + .20 * f / b) * k, c = Math.cos(A) * r, q = Math.sin(A) * r; if (f < s.way) lump(p.x - d[0] * f + ax * c + bx * q, p.y - d[1] * f + ay * c + by * q - .05 * f * f, p.z - d[2] * f + az * c + bz * q, ax, ay + .01, az, (.17 - .02 * i) * k, { seed: s.seed + i * .21, some: 1 - .3 * i / n }); } };
  /** the three prongs of her ordinary strike in this picture (nearer than three paces to somebody's own eyes only the strands: a heavy drop there is a dark block), the strands behind them that run together, and three that stand off like the water off a bow: those have a shape from behind and from before too. s: what missile() knows of it */
  const TRI = { ...TRIDENT, body(p, d, k, roll, s) {
    const [ax, ay, az, bx, by, bz] = across(d), c = Math.cos(roll), n = Math.sin(roll), X = ax * c + bx * n, Y = ay * c + by * n, Z = az * c + bz * n, E = bx * c - ax * n, F = by * c - ay * n, G = bz * c - az * n, t = L.now - s.born, len = Math.min(s.way * .85, 3.7 * k), open = 1 + .10 * Math.sin(t * 22), eye = B.eye, far = L.inside && eye ? Math.hypot(p.x - eye.x, p.y - eye.y, p.z - eye.z) : 99, body = .72 * sm(far, 3, 4.6), kind = far < 2.7 ? 'bead' : 'surf', thin = .55 + .45 * sm(far, 1.4, 4);
    for (const i of [0, -1, 1]) { const o = i * .34 * k * open, f = (i ? -.34 : .30) * k, px = p.x + X * o + d[0] * f, py = p.y + Y * o + d[1] * f, pz = p.z + Z * o + d[2] * f; if (body > .05) { L.solid('drop', px, py, pz, X * i * .12 - d[0], Y * i * .12 - d[1], Z * i * .12 - d[2], { size: (i ? .95 : 1.35) * k * body, thick: i ? .92 : .86, ...WATERY, roll: roll * 2 + i }); lump(px, py, pz, X + E * i * .5, Y + F * i * .5, Z + G * i * .5, (i ? .27 : .36) * k * body * 1.3, { seed: s.seed + i * .37 }); } if (len > .15) flow(px - d[0] * .1 * k, py - d[1] * .1 * k, pz - d[2] * .1 * k, -d[0] * len - X * o * 1.1, -d[1] * len - Y * o * 1.1, -d[2] * len - Z * o * 1.1, { w: (i ? .24 : .34) * k * thin, len, seed: s.seed + i * .4, kind }); }
    if (len > .3) for (let i = 0; i < 3; i++) { const a = t * 5 + i * 2.094, u = Math.cos(a), q = Math.sin(a), x = X * u + E * q, y = Y * u + F * q, z = Z * u + G * q; flow(p.x + x * .22 * k, p.y + y * .22 * k, p.z + z * .22 * k, x * .62 - d[0] * .8, y * .62 - d[1] * .8, z * .62 - d[2] * .8, { w: .16 * k * thin, len: Math.min(len, 2 * k), seed: s.seed + i, kind }); }
    if (far > 3) trail(p, d, k, s, 4, 2.6, 5);
  } };
  /** the harpoon: a long barbed head of dark water, and what it tears along with it */
  const HOOK = { ...HARPOON, body(p, d, k, roll, s) { const [ax, ay, az, bx, by, bz] = across(d); L.solid('spear', p.x, p.y, p.z, d[0], d[1], d[2], { size: 2.4 * k, thick: 1.2, ...WATERY, roll }); lump(p.x + d[0] * .45 * k, p.y + d[1] * .45 * k, p.z + d[2] * .45 * k, ax, ay, az, .34 * k, { seed: s.seed }); lump(p.x - d[0] * .3 * k, p.y - d[1] * .3 * k, p.z - d[2] * .3 * k, bx, by, bz, .42 * k, { seed: s.seed + .6 }); trail(p, d, k, s, 5, 1.6, 4.4); } };
  /** the ground there shines wet for a while. Under your own feet it stays light */
  const wet = (x, z, r, sec, k = 1) => { const b = L.bare(x, z, r); B.mark(L.ground(x, z).clone(), r * (.6 + .4 * b), sec, 8, [WET[0], WET[1], WET[2], WET[3] * k * (.35 + .65 * b)]); };
  /** water that is thrown up at one spot: strands, drops and a little mist. k: how much */
  const splash = (x, y, z, k = 1, low = .1) => { L.gush(x, y - .2 + low, z, { n: 3 + 4 * k, r: .15 + .15 * k, out: 1.3 + .9 * k, up: 3 + 1.6 * k, w: .15 + .09 * k, len: .8 + .5 * k, sec: .46 + .16 * k }); burst(x, y - .1, z, .24 + .22 * k, .42, 2); L.chips(x, y, z, { n: 4 + 4 * k, r: .2 + .2 * k, out: 2.4 + k, up: 4 + 1.6 * k, size: .10, c: SPRAY, thin: 1, life: 1.1 }); L.dust(x, y, z, { n: 1 + k, r: .2, wide: .8 + .4 * k, out: 1, up: .9, life: .6, c: MIST, thick: .34 }); };
  /** what gathers between the points of her trident: a drop of the deep that trembles there, with smaller ones that swim round it. g: how much of it is there */
  const bead = (u, g) => {
    const a = B.fp && B.live.get(u.id), m = a && a.ch.meta; if (!m || !m.grip || g < .03) return; const own = L.own(u), t = L.now + u.id; L.hand(u, 'tip', v); a.point(a.ch.weapon, m.grip, w).multiplyScalar(1 / U); w.subVectors(v, w).normalize(); const s = g * (own ? .165 : .30), q = across([w.x, w.y, w.z]), f = .06 * s, kind = own ? 'bead' : 'surf', b = 1 + .06 * Math.sin(t * 7);
    lump(v.x + w.x * f, v.y + w.y * f, v.z + w.z * f, q[0] + q[3], q[1] + q[4], q[2] + q[5], s * .50 * b, { seed: .3, kind }); lump(v.x + w.x * s * .55, v.y + w.y * s * .55, v.z + w.z * s * .55, q[0] - q[3], q[1] - q[4], q[2] - q[5], s * .27 / b, { seed: .7, kind });
    for (let i = 0; i < 3; i++) { const A = t * 4.6 + i * 2.094, c = Math.cos(A), n = Math.sin(A), r = s * .60, X = q[0] * c + q[3] * n, Y = q[1] * c + q[4] * n, Z = q[2] * c + q[5] * n, h = s * .35 * Math.sin(t * 2.3 + i * 2); lump(v.x + X * r + w.x * h, v.y + Y * r + w.y * h, v.z + Z * r + w.z * h, q[0] * n - q[3] * c, q[1] * n - q[4] * c, q[2] * n - q[5] * c, (.20 - .03 * i) * s, { seed: i * .31, kind }); }
  };
  /** a strand of water behind the points while they sweep, for `sec`: it hangs where they have passed, and throws drops outwards */
  const strand = (u, sec, k = 1) => {
    if (!B.fp) return; const P = []; let n = 0; const own = L.own(u); L.during(sec + .16, (t, j, dt) => {
      if (t < sec) { L.hand(u, 'tip', v); P.push([v.x, v.y, v.z, L.now]); } while (P.length && L.now - P[0][3] > .16) P.shift(); for (let i = P.length - 1; i > 0; i -= 2) { const p = P[i], q = P[Math.max(0, i - 3)], l = Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]); if (l > .08) flow(p[0], p[1], p[2], q[0] - p[0], q[1] - p[1], q[2] - p[2], { w: (own ? .10 : .25) * k, len: l * 1.7, some: 1 - (L.now - p[3]) / .16, seed: i * .17, kind: own ? 'bead' : 'surf' }); }
      if (t < sec && P.length > 1 && (n += dt) > .03) { n = 0; const p = P[P.length - 1], q = P[P.length - 2], s = 1 / Math.max(.004, p[3] - q[3]), x = (p[0] - q[0]) * s, z = (p[2] - q[2]) * s; if (Math.hypot(x, z) > 2) L.chips(p[0], p[1], p[2], { n: 2, r: .1, out: 2.6, up: 1.6, size: own ? .05 : .09, c: SPRAY, thin: 1.1, dir: [x, z], fan: .5, life: .8 }); }
    });
  };
  // ---------------------------------------------------------------- the rope
  const lines = new Map();          // whose rope is out, by their number
  /** the rope lets go: it falls to the ground as water between A and E */
  const spill = (A, E) => { const n = Math.min(9, 2 + Math.round(A.distanceTo(E) * .8)); for (let i = 1; i <= n; i++) { const k = i / n; L.chips(mix(A.x, E.x, k), mix(A.y, E.y, k), mix(A.z, E.z, k), { n: 2, r: .12, out: .6, up: .5, size: .09, c: SPRAY, thin: 1, life: 1 }); } };
  /** a rope as thick as a wrist out of her left hand to wherever end(E) says, as long as it says so: tongues of dark water that run along it, away from her, or back to her when she hauls */
  const rope = (u, end, haul = false) => { const A = v.clone(), E = v.clone(), me = { off: false }; let gone = -1, d = 0, out = false; lines.set(u.id, me); L.during(4, t => { if (me.off) return false; const on = gone < 0 && end(E, t); if (on) out = true; else if (gone < 0) { if (!out) return false; gone = t; spill(A, E); } const k = gone < 0 ? 1 : 1 - (t - gone) / .16; if (k <= 0) { if (lines.get(u.id) === me) lines.delete(u.id); return false; } L.hand(u, 'L', A);
    const own = L.own(u), x = E.x - A.x, y = E.y - A.y, z = E.z - A.z, D = Math.hypot(x, y, z), n = clamp(Math.ceil(D / 1.4), 2, 12), low = Math.min(.7, D * .06) * (haul ? .4 : 1), T = L.now * 3.2, N = Math.floor(T), go = T - N, at = s => [A.x + x * s, A.y + y * s - 4 * low * s * (1 - s) + .07 * Math.sin(s * D * 1.7 - L.now * 14) * Math.sin(s * 3.14), A.z + z * s];
    if (D > .3) for (let i = -2; i < n; i++) { const f = haul ? 1 - go : go, a = clamp((i + f) / n), b = clamp((i + f + 1.9) / n); if (b - a < .03) continue; const p = at(haul ? a : b), q = at(haul ? b : a), X = q[0] - p[0], Y = q[1] - p[1], Z = q[2] - p[2]; flow(p[0], p[1], p[2], X, Y, Z, { w: (own ? mix(.045, .17, sm((a + b) / 2 * D, .3, 4.5)) : B.fp ? .18 : .24) * k, len: Math.hypot(X, Y, Z) * 1.15, some: k, seed: (((haul ? i + N : i - N) % 7) + 7) % 7 * .23, kind: own ? 'bead' : 'surf' }); } if (gone < 0 && t > d) { d = t + .06; const q = rnd(.1, .95); L.chips(mix(A.x, E.x, q), mix(A.y, E.y, q) - .1, mix(A.z, E.z, q), { n: 1, r: .05, out: .3, up: .2, size: .07, c: SPRAY, thin: 1, life: .9 }); } }); };
  /** two turns of dark water round somebody who hangs on her rope: they snap shut, and fall off as drops */
  const coil = (e, sec) => { const own = L.own(e); let d = 0; L.during(sec, t => { if (!e.alive) return false; const p = L.body(e, 0, 0, v), H = high(e), q = (1.45 - .45 * sm(t, 0, .10)) * (own ? 1.35 : B.fp ? 1 : 1.4); for (const [h, n] of own ? [[.44, 1]] : [[.42, 1], [.56, -1]]) for (let i = 0; i < 3; i++) L.solid('hoop', p.x, p.y + H * h, p.z, .20 * n, 1, .12, { size: 1.3 * q, ...WATERY, roll: t * 8 * n + i * 2.094 }); if (t > d) { d = t + .05; L.chips(p.x, p.y + H * .45, p.z, { n: 2, r: .5, out: 1.4, up: 1.2, size: .08, c: SPRAY, thin: 1, life: .8 }); } }); };
  // ---------------------------------------------------------------- whales
  /** a whale on a round of r paces about (x, y, z), its nose at the angle a */
  const round = (x, y, z, r, a, len, vis, n) => { if (vis > .01) B.spells.put(B.spells.whales, x, y, z, 1, r, 0, 1, 0, a, len, vis, n); };
  /** a whale that leaps from a to b, h paces high, its nose at the share s of that way */
  const leap = (a, b, h, s, len, vis, n) => { if (vis > .01) B.spells.put(B.spells.whales, a[0], a[1], a[2], 0, b[0], b[1], b[2], h, s, len, vis, n); };
  /** Three small ones that circle her as long as the rules let them. Every .7 of a second it hurts: then the one that is nearest dives, comes out of the ground before an enemy and goes over him */
  const swim = (u, r, first, life, team) => {
    const S = L.S.sim, a0 = rnd(0, 6.28), T = 1.9, R = r * .82, own = () => L.own(u), W = [0, 1, 2].map(i => ({ i, up: .02 + i * .15, said: -1, to: null })), at = (o, t) => a0 + o.i * 2.094 + t * T, base = v.clone(), foes = () => S.near(u.x, u.y, r).filter(e => e.team !== team && e.alive && !e.isBuilding).sort((a, b) => Math.hypot(a.x - u.x, a.y - u.y) - Math.hypot(b.x - u.x, b.y - u.y)); let beat = first, chosen = false, rip = .25;
    const spot = (p, a) => [p.x + Math.cos(a) * R, p.z + Math.sin(a) * R], puff = (p, a, k) => { const [X, Z] = spot(p, a); splash(X, B.top(X, Z) + .1, Z, k, .35); wet(X, Z, .8, 2.4, .8); };
    const strike = () => { // it hurts now, in this picture
      const E = foes(), o = W.find(o => o.to && !o.to.over), m = L.me; if (o) o.to.over = true; const big = o && E.includes(o.to.e) ? o.to.e : E[0]; for (const f of E) { if (f === m) both(.6, 90); const mine = L.own(f), dx = f.x - u.x, dz = f.y - u.y, l = Math.hypot(dx, dz) || 1, s = mine ? 1.7 : 0, X = f.x - dx / l * s, Z = f.y - dz / l * s; if (f === big) { splash(X, B.hAt(X, Z) + (mine ? .7 : .9), Z, mine ? .5 : 1.15); wet(f.x, f.y, .9, 2.2); L.drip(f, { sec: .8, c: SPRAY }); L.play('sea_hit', u, f.x, f.y, 1, { at: f }); if (u === m) L.buzz('left', .3, 60); } else L.gush(X, B.hAt(X, Z) + .3, Z, { n: 4, out: 1.6, up: 3.2, w: .17, len: .8, sec: .5 }); }
    };
    B.spells.start(t => {
      if (!u.alive || t > life + .5) return false; const p = L.body(u, 0, 0, base), m = L.me, seen = !m || m.team === team || S.seen(u, m.team);
      if (!chosen && beat - t < .40 && beat < life + .02) { chosen = true; const e = foes()[0], q = e && Math.atan2(e.y - p.z, e.x - p.x), far = o => { const d = q - at(o, t); return Math.abs(Math.atan2(Math.sin(d), Math.cos(d))); }, o = e && W.filter(o => !o.to).sort((a, b) => far(a) - far(b))[0]; if (o) { const deep = t < o.up + .42; o.to = { t: beat, e, over: false, out: false, deep, side: L.own(e) ? 1.5 : 0 }; if (seen && !deep) puff(p, at(o, t), .4); L.play('sea_shot', u, e.x, e.y, -4, { at: e, land: beat - t, rate: .75 }); } }
      if (t >= beat) { if (beat < life + .02) strike(); beat += .7; chosen = false; } if (!seen) return true; if (t > rip && t < life - .6) { rip = t + 1.2; B.mark(L.ground(p.x, p.z).clone(), r * .85, 1.15, 4, [.40, .56, .64, own() ? .22 : .42], u.id); }
      for (const o of W) {
        const a = at(o, t), y = p.y + 1.30 + .22 * (o.i - 1) + .12 * Math.sin(t * 2.1 + o.i * 2), d = o.to; let dive = 0;
        if (d) { // down, out again two paces before him, over him, and into the ground behind him
          const e = d.e, k = t - d.t, l = Math.hypot(e.x - p.x, e.y - p.z) || 1, dx = (e.x - p.x) / l, dz = (e.y - p.z) / l, X = e.x - dz * d.side, Z = e.y + dx * d.side, g = B.hAt(e.x, e.y), s = .60 + k * 2.1; if (k > .62) { o.to = null; o.up = t + .05; o.said = -1; continue; }
          if (!d.out && s > .12) { d.out = true; splash(X - dx * 1.9, g + .1, Z - dz * 1.9, .45, .4); } if (s > 0) leap([X - dx * 2.1, g - .7, Z - dz * 2.1], [X + dx * 1.5, g - .7, Z + dz * 1.5], B.fp ? 3.4 : 3, s, 2.4, .97, o.i * 2.1); if (!d.in && s > 1.02) { d.in = true; splash(X + dx * 1.4, g + .1, Z + dz * 1.4, .5, .4); wet(X + dx * 1.4, Z + dz * 1.4, .8, 2); } dive = d.deep ? 1 : sm(t, d.t - .40, d.t - .22); if (dive >= 1) continue;
        }
        const down = life - .45 + o.i * .15, z = Math.max(dive, sm(t, down, down + .32)), k = sm(t, o.up, o.up + .42); if (t < o.up || z >= 1) continue; if (o.said < 0) { o.said = t; if (down - t > .5) { puff(p, a, .55); L.play('sea_shot', u, ...spot(p, a), -6, { rate: .7 }); } } if (t > down && !o.end) { o.end = true; puff(p, a + .3, .55); }
        round(p.x, y - 2.1 * (1 - k) - 2.4 * z * z, p.z, own() ? R * 1.05 : R, a, B.fp ? 2.35 : 2.6, .97, o.i * 2.1); const [X, Z] = spot(p, a - .5); if (Math.random() < .10 && k >= 1) L.chips(X, y - .1, Z, { n: 1, r: .1, out: .4, up: .3, size: .065, c: SPRAY, thin: 1, life: 1 });
        if (Math.sin(t * 1.5 + o.i * 2.4) > .985 && t > (o.blow || 0) && k >= 1) { o.blow = t + 1.5; const [X, Z] = spot(p, a - .12); L.dust(X, y + .45, Z, { n: 2, r: .04, wide: .55, out: .25, up: 1.7, life: .7, c: MIST, thick: .4, tall: 1.4 }); }
      } return true;
    });
  };
  return {
    tone: [LAMP, LAMP, LAMP, LAMP],
    struck: s => {
      const own = s.own, k = s.k * L.tamed(s) * (s.crit ? 1.25 : 1), f = own ? 1.8 : 0, x = s.x - s.dx * f, y = s.y - (own ? .25 : 0), z = s.z - s.dz * f, kind = own ? 'bead' : 'surf'; L.land(s, HIT); burst(x, y, z, own ? .34 : .78 * k, own ? .40 : .44, 3, kind);
      L.gush(x, y, z, { n: own ? 8 : s.k < 1 ? 4 : 10, r: .15 * k, out: own ? 2.4 : 4.3 * k, up: own ? 2.9 : 4 * k, w: own ? .18 : .33 * k, len: own ? .8 : 1.4 * k, sec: own ? .54 : .62, dir: [-s.dx, -s.dz], fan: 2.3, kind }); if (own || s.k < 1 || s.e.isBuilding) return;
      L.gush(s.x, s.y, s.z, { n: 4, out: 6 * k, up: 2, w: .22 * k, len: 1.6 * k, sec: .46, dir: [s.dx, s.dz], fan: .5 }); L.dust(s.x, s.y, s.z, { n: 2, r: .15, wide: 1.1 * k, out: 1, up: .3, life: .5, c: MIST, thick: .36, tall: .9 }); if (s.e.alive) L.drip(s.e, { sec: .9, every: .09, c: SPRAY, size: .11 }); wet(s.x + s.dx * .5, s.z + s.dz * .5, .75, 2.2, .8);
    },
    shot: {
      39(q, x, y, z, dt) {
        const fresh = !q.look, b = q.src && q.src.an & 1; if (fresh) q.look = Object.assign(L.leave(q, x, y, z, TRI), { roll: b ? 1.35 : .12 });          // out of the thrust they lie beside each other, out of the bucket one above the other
        L.missile(q, x, y, z, dt, TRI); if (!fresh || !B.fp) return; const s = q.look; L.gush(x, y, z, { n: 5, out: 3, up: 1.6, w: L.own(q.src) ? .06 : .15, len: .9, sec: .34, dir: [s.d[0], s.d[2]], fan: 1.2, kind: L.own(q.src) ? 'bead' : 'surf' }); L.air(x, y, z, ...s.d, { n: 1, r0: .15, r1: 1, far: 1.1, sec: .28, g: .7, c: AIR });
      },
      /** the harpoon, and the rope that hangs between it and her left hand from the first picture on */
      28(q, x, y, z, dt) {
        const fresh = !q.look; L.missile(q, x, y, z, dt, HOOK); const s = q.look; if (!fresh) return; if (q.src) rope(q.src, E => { if (L.now - s.t > .12) return false; E.set(s.x - s.d[0] * .5, s.y - s.d[1] * .5, s.z - s.d[2] * .5); return true; });
        if (B.fp) { L.gush(x, y, z, { n: 7, out: 3.6, up: 2, w: L.own(q.src) ? .11 : .22, len: 1.1, sec: .40, dir: [s.d[0], s.d[2]], fan: 1.3 }); L.air(x, y, z, ...s.d, { n: 2, gap: .05, r0: .2, r1: 1.4, far: 1.6, sec: .34, g: .8, c: AIR }); } if (q.src === L.me) L.buzz('right', .8, 90);
      },
    },
    cast: [
      // Riptide: the water runs together on the points while she aims
      ({ u, sec, x, y }) => { L.charge(u, { sec, down: .40, most: .8, c: LAMP, part: [.2, .1, 1] }); L.during(sec, (t, k) => bead(u, .5 + .9 * k)); L.play('riptide', u, x, y, 0, { land: sec }); if (u === L.me) L.buzz('right', .4, 250); },
      // Pod: one low sweep of the trident round herself, and what she calls comes up
      ({ u, sec, x, y }) => { L.charge(u, { sec, down: .45, most: .8, c: LAMP, part: [.7, .1, 1] }); L.later(.04, () => strand(u, .34, 1.2)); L.play('pod', u, x, y, 0); if (u === L.me) L.buzz('left', .5, 120); },
      // Deep Song: she bows, opens herself and sings. At first the water comes to her from all sides
      ({ u, sec, x, y }) => { L.charge(u, { sec, down: .5, most: .75, c: LAMP, part: [.8, .1, .8] }); L.play('deep_song', u, x, y, 0, { land: sec + .05 }); L.swell(u.x, u.y, { r0: 2.2, r1: .4, sec, h: .22, c: GRAVE, calm: true }); if (u === L.me) for (const t of [0, .3, .6]) L.later(t, () => both(.3, 280)); },
      // Leviathan: she reaches far down behind her, and draws with the points what comes over her
      ({ u }) => { L.charge(u, { sec: 1.2, down: .55, most: .9, c: LAMP, part: [.4, .2, 1] }); L.during(1.3, t => bead(u, 1.5 * sm(t, 0, .4) * (1 - sm(t, 1.0, 1.3)))); L.later(.36, () => strand(u, .95, 1.3)); if (u === L.me) for (let i = 0; i < 8; i++) L.later(i * .2, () => both(.1 + i * .06, 190)); },
    ],
    on: {
      /** the hook has caught: the rope goes taut, and she hauls him through the ground like a boat */
      drag([, id, from, sec]) {
        const S = L.S.sim, e = S.byId(id), u = S.byId(from), me = L.me; if (!e || !u) return; const own = L.own(e), ms = Math.min(390, sec * 1000), old = lines.get(u.id); if (old) old.off = true; if (u === me) { L.buzz('left', .8, ms); L.buzz('right', .4, ms); L.hands(second); } if (e === me) both(.9, ms); L.act(u, 'marina0b'); if (!B.inView(L.body(e, 0, 0, v), 4)) return;
        coil(e, sec + .3); rope(u, (E, t) => { if (t > sec || !e.alive) return false; L.body(e, 0, .5, E); if (own) { const x = u.x - E.x, z = u.y - E.z, l = Math.hypot(x, z) || 1; E.x += x / l * .8; E.z += z / l * .8; E.y -= .25; } return true; }, true);
        let d = 0, m = 0; L.during(sec, t => {
          const p = L.body(e, 0, 0, v), x = u.x - p.x, z = u.y - p.z, l = Math.hypot(x, z) || 1, X = x / l, Z = z / l, f = own ? 1.7 : .6, px = p.x, pz = p.z, y = B.top(px + X * f, pz + Z * f), go = Math.min(1, t * 9); for (const s of [1, -1]) for (const [a, h, q] of [[1.5, .55, 1], [.7, 1.1, .7]]) flow(px + X * f, y - .05, pz + Z * f, Z * s * a - X * .8, h, -X * s * a - Z * .8, { w: (own ? .15 : .30) * q, len: (own ? .8 : 1.7) * go, some: 1 - sm(t, sec - .08, sec) * .8, seed: s * .4 + q });
          if (t < d) return; d = t + .03;
          L.chips(px + X * f, y + .1, pz + Z * f, { n: 3, r: .3, out: 2.8, up: 3.4, size: .09, c: SPRAY, thin: 1, dir: [X, Z], fan: 1.3, life: .8 }); if (t > m) { m = t + .07; L.dust(px - X * .3, B.top(px, pz), pz - Z * .3, { n: 1, r: .1, wide: 1.1, out: .7, up: .5, life: .7, c: MIST, thick: .36 }); wet(px, pz, .75, 3); }
        });
      },
    },
    zone: {
      /** the ground round her becomes water, and three of them come up out of it. A collar of the deep lies round her neck: when it is used up, it falls off */
      pod({ x, y, r, first, life, on, team, u }) {
        u ||= on; if (!u) return; const p = L.ground(x, y).clone(), own = L.own(u); L.mark(x, y, r, life, team, [.34, .62, .76], { fill: false, on: on || u }); L.swell(x, y, { r0: .4, r1: r, sec: .42, h: .30, c: SWELL }); wet(x, y, r * .8, 1.6, .8); swim(u, r, first, life, team); if (!own) splash(p.x, p.y + .2, p.z, .8, .3);
        const c = L.wear(u, 'drop', { n: 9, sec: life, where: 'breast', out: .07, size: .25, thick: 1.6, ...WATERY, keep: WATERY.hot, rise: .28, mine: 0, going: e => e.shield > 0 }); if (own && B.fp) { const T = v.clone(); L.during(life, t => { if (c.over) return false; const g = sm(t, .15, .45); if (g < .05) return; const b = B.live.get(u.id), J = b && b.ch.human && b.ch.J; if (!J) return; for (const j of [8, 12]) { const o = j * 3; b.point(j, [J[o], J[o + 1], J[o + 2]], T).multiplyScalar(1 / U); b.point(j, [J[o + 3], J[o + 4], J[o + 5]], v).multiplyScalar(1 / U); /* elbow and wrist */ const x = T.x - v.x, y = T.y - v.y, z = T.z - v.z, l = Math.hypot(x, y, z) || 1, q = across([x / l, y / l, z / l]); for (let i = 0; i < 4; i++) { const A = t * (j === 8 ? 2.4 : -2.4) + i * 1.571, a = Math.cos(A), n = Math.sin(A), X = q[0] * a + q[3] * n, Y = q[1] * a + q[4] * n, Z = q[2] * a + q[5] * n; lump(v.x + x / l * .10 + X * .13, v.y + y / l * .10 + Y * .13, v.z + z / l * .10 + Z * .13, X, Y, Z, (.070 - .008 * i) * g, { seed: i * .31 + .1, kind: 'bead' }); } } }); } L.during(life, t => { if (t < .1 || !c.over) return; const q = L.body(u, 0, .62, v); if (own) L.drip(u, { sec: .6, c: SPRAY }); else splash(q.x, q.y, q.z, .8, -.3); if (u === L.me) both(.5, 90); return false; });
      },
      /** the great one breaks out of the ground behind her, goes over her with the same bow as the trident, and falls on them. Its shadow runs along below it and grows on the place */
      leviathan({ x, y, r, first, cx, cy, team, u }) {
        L.mark(x, y, r, first, team, [.30, .58, .78]); let dx = x - cx, dz = y - cy, d = Math.hypot(dx, dz); if (d < .5) { dx = u ? Math.sin(u.face) : 1; dz = u ? Math.cos(u.face) : 0; d = 1; } dx /= d; dz /= d; const D = Math.max(15, d + 7), a = [x - dx * D, 0, y - dz * D], b = [x, B.hAt(x, y) - 1, y], H = B.fp ? 8.2 : 6.5, N = B.fp ? 11.5 : 9, big = Math.hypot(D, 2 * H), out = L.ground(a[0], a[2]).clone(), P = [0, 0, 0], at = s => { P[0] = mix(a[0], b[0], s); P[1] = mix(a[1], b[1], s) + 4 * H * s * (1 - s); P[2] = mix(a[2], b[2], s); return P; }; a[1] = B.hAt(a[0], a[2]) - 1.4;
        L.play('leviathan_rise', u, x, y, 0, { land: first, wide: true }); L.later(first - .05, () => L.play('leviathan', u, x, y, 0, { wide: true, land: .05 }));
        L.later(.05, () => { L.chips(out.x, out.y, out.z, { n: 14, r: 1.4, out: 5, up: 8.5, size: .42, thin: 1.1, life: 2 }); L.gush(out.x, out.y - .3, out.z, { n: 7, r: 1.2, out: 2.6, up: 9.5, w: .68, len: 3.4, sec: 1.05 }); burst(out.x, out.y + .4, out.z, 1.5, .6, 2); L.chips(out.x, out.y, out.z, { n: 12, r: 1.2, out: 4, up: 9, size: .15, c: SPRAY, thin: 1.1, life: 1.6 }); L.dust(out.x, out.y, out.z, { n: 4, r: 1.2, wide: 2, out: 2.4, up: 1, life: 1.1, c: MIST, thick: .36 }); L.swell(out.x, out.z, { r0: .8, r1: 5, sec: .6, h: .9, c: SWELL }); wet(out.x, out.z, 2.4, 4); });
        let n = 0; B.spells.start(t => { // its nose reaches the place in the moment in which it strikes
          const s = (t - .02) / first * 1.02, k = s - N * .5 / big; if (s > 1.02 + N / big * 1.15) return false; leap(a, b, H, s, N, .99 * sm(t, 0, .10) * (1 - sm(s, 1.02 + N / big * .8, 1.02 + N / big * 1.12)), 0); if (k > 0 && k < 1.1) { const q = at(Math.min(1, k)), g = B.hAt(q[0], q[2]), f = 1 - clamp((q[1] - g) / (H + 1)); B.decal(q[0], g, q[2], 2.6 + 1.6 * f, [.01, .02, .035, (.34 + .34 * f) * (.35 + .65 * L.bare(q[0], q[2], 3))], 0, 0, .05); }
          if (t > n && s < 1.05) { n = t + (B.fp ? .13 : .08); const f = clamp(s - rnd(0, N / big)), q = at(f); if (f > .03 && L.bare(q[0], q[2], 5) > .8) { L.chips(q[0] + rnd(-.8, .8), q[1] - .6, q[2] + rnd(-.8, .8), { n: 2, r: .5, out: .7, up: .4, size: .15, c: SPRAY, thin: 1.1, life: 1.5 }); if (Math.random() < (B.fp ? .4 : .5)) { const X = q[0] + rnd(-.7, .7), Y = q[1] - .6, Z = q[2] + rnd(-.7, .7), c = rnd(0, 9); L.during(.46, (t, j) => flow(X, Y - 5 * t * t - 1.4 * t, Z, 0, 1, 0, { w: .30, len: .7 + 1.8 * j, some: 1 - sm(j, .3, 1), seed: c })); } } }
          return true; });
      },
    },
    fx: {
      /** the harpoon has struck somebody */
      riptide({ x, y, a, b, u }) {
        const S = L.S.sim, e = S.near(x, y, .8).sort((p, q) => Math.hypot(p.x - x, p.y - y) - Math.hypot(q.x - x, q.y - y))[0], own = !!e && L.own(e), l = Math.hypot(a - x, b - y) || 1, dx = (a - x) / l, dz = (b - y) / l, p = own ? L.body(e, 0, .5, v).clone() : L.ground(x, y).clone().setY(B.hAt(x, y) + (e ? high(e) * .55 : 1.3)); if (own) { p.x += dx * 1.7; p.z += dz * 1.7; } if (!B.inView(p, 1.4)) return;
        const kind = own ? 'bead' : 'surf'; burst(p.x, p.y, p.z, own ? .22 : .85, own ? .34 : .52, own ? 2 : 4, kind); L.gush(p.x, p.y, p.z, { n: own ? 7 : 12, r: .2, out: own ? 2.2 : 4.4, up: own ? 2.4 : 4.4, w: own ? .11 : .32, len: own ? .7 : 1.6, sec: own ? .46 : .74, dir: [dx, dz], fan: 2, kind }); if (!own) L.gush(p.x, p.y, p.z, { n: 5, out: 6.5, up: 2, w: .26, len: 1.9, sec: .5, dir: [-dx, -dz], fan: .5 }); L.chips(p.x, p.y, p.z, { n: own ? 7 : 18, r: .25, out: 4.4, up: 5, size: own ? .055 : .11, c: SPRAY, thin: 1, life: 1.2 }); L.air(p.x, p.y, p.z, dx, .001, dz, { n: 1, r0: .2, r1: own ? 1 : 1.9, far: .4, sec: .36, g: .5, c: AIR }); if (!own) L.dust(p.x, p.y, p.z, { n: 3, r: .2, wide: 1.2, out: 1.2, up: .4, life: .6, c: MIST, thick: .38, tall: .9 }); wet(x, y, 1.1, 3);
        if (e && e.alive) L.drip(e, { sec: 1.6, c: SPRAY }); if (u === L.me) L.buzz('right', .7, 90); if (e && e === L.me) both(.7, 100);
      },
      /** Deep Song: a low dark swell runs out from her over the ground. Friends get lighter, enemies heavier, and whoever hides drips all over */
      song({ x, y, r, u }) {
        const p = L.ground(x, y).clone(); if (!B.inView(p, r)) return; const S = L.S.sim, team = u ? u.team : 0, me = L.me, own = !!u && L.own(u); L.swell(x, y, { r0: .5, r1: r + .3, sec: r / 23, h: .66, c: SWELL, calm: .3 }); L.later(.62, () => L.swell(x, y, { r0: .8, r1: r * .92, sec: 1.05, h: .26, c: GRAVE, calm: .6 }));
        B.mark(p, r, 1.4, 1, [.42, .62, .72, own ? .35 : .5]); L.gust(x, y, r, r / 25, 1, .8);
        for (let i = 0; i < 14; i++) { const q = (i + rnd(0, .8)) / 14 * 6.283, f = rnd(.35, .95) * r, X = x + Math.cos(q) * f, Z = y + Math.sin(q) * f; L.later(f / 25, () => { const g = B.top(X, Z); L.gush(X, g, Z, { n: 2, r: .15, out: 1.8, up: 3.4, w: .17, len: .8, sec: .5, dir: [Math.cos(q), Math.sin(q)], fan: .5 }); if (i % 3 === 0) L.chips(X, g, Z, { n: 3, r: .3, out: 1.6, up: 3, size: .09, c: SPRAY, thin: 1, dir: [Math.cos(q), Math.sin(q)], fan: .6, life: .9 }); }); }
        for (const e of S.near(x, y, r)) {
          if (e.isBuilding || !e.alive) continue; const d = Math.hypot(e.x - x, e.y - y) / 25, hid = e.invis > 0; if (e.team === team) { if (!e.kind || L.much(e.x, e.y) > .6) L.later(d, () => { if (!e.alive) return; L.sign(e, 'heal', 1, u); if (e === me) both(.3, 300); }); continue; }
          L.later(d + .03, () => { if (!e.alive) return; const q = L.ground(e.x, e.y, v); L.sign(e, 'slow', 2.9, u); if (!L.own(e)) { L.gush(q.x, q.y + .1, q.z, { n: 7, r: .4, out: 1.1, up: 4.2, w: .21, len: 1.1, sec: .62 }); L.chips(q.x, q.y + .1, q.z, { n: 5, r: .4, out: 1.8, up: 3.4, size: .09, c: SPRAY, thin: 1, life: 1 }); } L.drip(e, { sec: hid ? 3 : 1.4, every: hid ? .03 : .06, c: SPRAY }); if (e === me) both(.5, 200); });
        }
      },
      /** Leviathan strikes: a crown of water three paces high runs outwards, the rim breaks up, and the water runs back */
      breach({ x, y, r, u }) {
        const p = L.ground(x, y).clone(); if (!B.inView(p, r)) return; const me = L.me, k = L.bare(x, y, 2.5), near = k < 1; L.swell(x, y, { r0: 1.5, r1: r + .8, sec: .50, h: 1.05 * (.4 + .6 * k), c: SWELL, calm: 1.3 }); if (!near) L.later(.26, () => L.swell(x, y, { r0: 1, r1: r, sec: .66, h: .6, c: GRAVE, calm: .7 })); L.later(.90, () => L.swell(x, y, { r0: r, r1: 1.4, sec: .95, h: .30, c: GRAVE, calm: .5 }));
        L.gush(p.x, p.y - .3, p.z, { n: near ? 5 : 9, r: near ? 3.4 : 2.2, out: 3.4, up: near ? 6 : 9.5, w: near ? .46 : .84, len: near ? 2.3 : 3.7, sec: 1.1 }); L.later(.09, () => L.gush(p.x, p.y - .3, p.z, { n: near ? 3 : 7, r: 3.9, out: 3.2, up: 6, w: near ? .36 : .58, len: 2.3, sec: .85 })); if (!near) { L.gush(p.x, p.y - .3, p.z, { n: 4, r: .7, out: 1.1, up: 12.5, w: .98, len: 4.2, sec: 1.25 }); burst(p.x, p.y + .5, p.z, 2.0, .6, 3); }
        L.chips(p.x, p.y, p.z, { n: near ? 14 : 28, r: r * .45, out: 6.5, up: 9, size: near ? .085 : .17, c: SPRAY, thin: 1.1, life: 1.7 }); L.chips(p.x, p.y, p.z, { n: 12, r: r * .7, out: 4, up: 6.5, size: near ? .13 : .30, thin: 1.1, life: 1.8 }); L.dust(p.x, p.y, p.z, { n: near ? 3 : 6, r: r * .5, wide: 2.3, out: 3.2, up: .8, life: 1, c: MIST, thick: .38 }); wet(x, y, r * .62, 5, .8); if (!near) B.mark(p, 2.6, 5, 10, [.02, .03, .04, .7]); L.gust(x, y, r * 2, .5, 1, 1);
        if (u === me) both(1, 300); if (me && me !== u && Math.hypot(me.x - x, me.y - y) < r + me.radius && me.team !== (u ? u.team : -1)) both(1, 320); else L.feel(x, y, 260, .8);
      },
    },
    frame() { L.next(ME, (u, g) => bead(u, g), { at: 'tip', late: .20, sec: .34 }); },
    clear() { lines.clear(); },
  };
};
