// How the powers of Solenne look and sound: she sings and cuts. Two things and no third: her voice, which one sees as bent air, and her blades of black glass.
// Every power begins with a breath one can see. Rings that lie flat are the scream round her, arches that stand are the wall before her, one black thorn on a thread is the note. Her own hands and her figure stay as they are.
import { U } from '../world.js';
const AIR = [.95, .78, .82], MOUTH = [1, .84, .92], GLASS = [.06, .04, .055], SHARD = [.17, .11, .15], RED = [.80, .08, .22], HAND = [1.5, .45, .85], BREATH = [1.4, .5, .85], CLOTH = [.10, .07, .09], BLOOD = [.24, .015, .035], EDGE = [1.4, .3, .5], GLINT = [1.3, .28, .5, .8], P = new Float32Array(39), rnd = (a, b) => a + Math.random() * (b - a), sm = (v, a = 0, b = 1) => { v = Math.min(1, Math.max(0, (v - a) / (b - a))); return v * v * (3 - 2 * v); };
/** the breath, the scream and the wall are played below, because they begin with her and not with what they do */
export const sound = { cast: ['thorn_note', 'blink_out', '', ''], fx: { thorn: ['dagger_hit', 5, 0, 1.25, 'hit_flesh'], scream: [''], sing: [''] }, also: ['high_c', 'crescendo', 'leap_land'] };
/** on a flat screen: [seconds, right hand, where its blade points, left hand, where it points], the last one: back at rest */
export const hands = [
  { at: .25, k: [[.10, [.42, -.33, -.44], [.1, -.35, -.9], [-.06, -.13, -.34], [.8, .5, -.2]], [.20, [.42, -.33, -.44], [.1, -.35, -.9], [-.05, -.12, -.33], [.8, .5, -.2]], [.25, [.44, -.34, -.44], [.1, -.35, -.9], [-.12, -.11, -.80], [.9, .3, -.1]], [.55, [.44, -.34, -.44], [.1, -.35, -.9], [-.13, -.12, -.78], [.9, .3, -.1]], [.90]] },
  { at: .20, k: [[.07, [.02, -.20, -.44], [-.5, .85, 0], [-.04, -.23, -.42], [.6, .8, 0]], [.20, [.46, -.20, -.50], [.4, .88, -.2], [-.46, -.20, -.50], [-.3, .8, -.5]], [.42, [.47, -.20, -.50], [.4, .88, -.2], [-.47, -.20, -.50], [-.3, .8, -.5]], [.72]] },
  { at: .10, k: [[.05, [.13, -.13, -.42], [-.2, .95, -.1], [-.13, -.13, -.42], [.2, .95, -.1]], [.12, [.40, -.26, -.52], [.92, -.1, -.38], [-.40, -.26, -.52], [-.92, -.1, -.38]], [.42, [.41, -.25, -.52], [.92, -.1, -.38], [-.41, -.25, -.52], [-.92, -.1, -.38]], [.82]] },
  { at: .45, k: [[.16, [.40, -.21, -.44], [.3, .3, .9], [-.40, -.21, -.44], [-.3, .3, .9]], [.40, [.42, -.20, -.42], [.3, .3, .9], [-.42, -.20, -.42], [-.3, .3, .9]], [.45, [.30, -.20, -.80], [.5, .5, -.7], [-.30, -.20, -.80], [-.5, .5, -.7]], [.85, [.31, -.21, -.78], [.5, .5, -.7], [-.31, -.21, -.78], [-.5, .5, -.7]], [1.30]] },
];
/** her ordinary throw: three of her own knives (thrown.js), that turn over and round each other. Behind each of them the air is cut open in a strip of red and black, and the three strips are twisted into one rope. Where they land there is a cross of two cuts, black glass breaks, and the knives stay in it for a moment */
const CUTS = [1.45, .10, .22], KNIFE = { from: .7, spin: 1.5, rings: { every: 2.2, r0: .2, r1: .8, sec: .28, g: .5, c: AIR }, shed: { every: .06, c: GLASS, size: .11, thin: 2.6, out: 1, up: .6, life: .7 }, lost: () => { } };
const CUT = { star: ['ink', { n: 8, len: 2.0, w: .20, sec: .36, low: -.5, some: 1, c: CUTS, out: .25 }], chips: { n: 11, c: GLASS, thin: 2.6, size: .19 }, bits: 4, dust: 0, ring: { r1: 1.2, g: .8, c: AIR } };
export const look = L => {
  const B = L.board, V = () => L.ground(0, 0).clone(), a = V(), b = V(), from = V(), ways = new WeakMap(), barbs = new Map(), both = (k, ms) => { L.buzz('right', k, ms); L.buzz('left', k, ms); };
  /** a hair-thin line of black glass with a red heart, that trembles like a string */
  const thread = (p, q, w, g, life, drift = .1) => { for (let i = 0; i <= 12; i++) { const k = i / 12; P[i * 3] = p.x + (q.x - p.x) * k; P[i * 3 + 1] = p.y + (q.y - p.y) * k; P[i * 3 + 2] = p.z + (q.z - p.z) * k; } B.bolts.strip(P, 0, 1, L.now, 0, life, w, w, g, g, 0, drift, RED, 0, true, true); };
  /** three knives that turn round each other, a third of a pace off their way, and the strips behind them: red on black, so they stand out before the sky and before the wood */
  const THREE = { ...KNIFE, body(p, d, k, roll, s) {
    const h = Math.hypot(d[0], d[2]) || .01, X = d[2] / h, Z = -d[0] / h, x = -d[1] * d[0] / h, y = h, z = -d[1] * d[2] / h, on = B.fp && B.thrown, at = (f, w, o) => { const c = Math.cos(w) * o, n = Math.sin(w) * o; o = [p.x + X * c + x * n - d[0] * f, p.y + y * n - d[1] * f, p.z + Z * c + z * n - d[2] * f]; return o; };
    for (let i = 0; i < 3; i++) {
      const w = roll + i * 2.094, R = .30 * k; if (on) { const q = at(0, w, R); B.thrown.fly('solenne', a.set(...q).multiplyScalar(U), ...d, L.now - s.born + i * .08, 2.2 * k); }
      for (let j = 0; j < 4; j++) { const f = (.08 + j * .66) * k; if (s.way < f + .25) break; const u = at(f, w - f * 1.5, R * (1 + .16 * f)), t = Math.min(f + .95 * k, s.way), e = at(t, w - t * 1.5, R * (1 + .16 * t)), v = [e[0] - u[0], e[1] - u[1], e[2] - u[2]], o = { len: Math.hypot(...v), some: 1 - j * .10, seed: s.seed + i * .3 + j * .13 }, g = (.17 - .022 * j) * k; L.band('ink', ...u, ...v, { ...o, w: g }); L.band('ink', ...u, ...v, { ...o, w: g * .44, c: CUTS }); }
    }
  } };
  /** a cross of two cuts, through whoever has been struck, across the way of the knives */
  const cross = (x, y, z, dx, dz, len, w, sec) => { const h = Math.hypot(dx, dz) || 1, X = dz / h, Z = -dx / h, q = rnd(0, 9); L.during(sec, (t, k) => { for (const i of [1, -1]) { const go = Math.min(1, Math.max(0, t - (i < 0 ? .04 : 0)) / .05), v = [X * i, -.62, Z * i], l = len * go; if (go <= 0) continue; for (const [g, c] of [[1, null], [.48, CUTS]]) L.band('ink', x - v[0] * len * .43, y - v[1] * len * .43, z - v[2] * len * .43, ...v, { w: w * g * (1 - k * k), len: l, some: 1, seed: q + i, c }); } }); };
  /** a strip of the red and black that hangs on everything she cuts and sings: ink outside, and inside it, half as wide, her red. w: half its width */
  const strip = (x, y, z, dx, dy, dz, w, o) => { L.band('ink', x, y, z, dx, dy, dz, { ...o, w }); L.band('ink', x, y, z, dx, dy, dz, { ...o, w: w * .44, c: CUTS }); };
  /** torn strips that fly outwards with a wave of her voice, v paces a second and `far` paces at most. F: [which way x, z, how far up, how fast, how late, a number of its own], from (x, y, z) */
  const torn = (x, y, z, F, v, far, sec, w, from = .6) => L.during(sec, t => { for (const [c, s, up, k, late, seed] of F) { const R = Math.min(far, v * k * (t - late)); if (R < from) continue; const X = x + c * R, Z = z + s * R, l = Math.min(2.8, (R - from) * .8 + .3); strip(X, Math.max(y + up * R, B.top(X, Z) + .25), Z, -c, -up * .6 + .10 * Math.sin(seed * 9 + t * 11), -s, w * (.75 + .5 * seed), { len: l, some: 1 - sm(t, sec - .22, sec), seed }); } });
  /** the knives stay in it: in a body as long as it stands, in a wall where they struck */
  const stuck = (s, sec) => { if (!B.fp || !B.thrown) return; const e = s.e, moves = !e.isBuilding, f = moves ? L.body(e, 0, 0, a) : a.set(0, 0, 0), K = Array.from({ length: 3 }, (_, i) => { const w = i * 2.094 + rnd(0, 1.5), r = moves ? .16 : .32; return [s.x - f.x + Math.cos(w) * r * s.dz, s.y - f.y + Math.sin(w) * r * 1.3, s.z - f.z - Math.cos(w) * r * s.dx, rnd(-.28, .28), rnd(-.30, .10)]; }); L.during(sec, t => { if (moves && !e.alive) return false; const g = moves ? L.body(e, 0, 0, b) : b.set(0, 0, 0); for (const [x, y, z, u, v] of K) B.thrown.stand('solenne', a.set(g.x + x + s.dx * .1, g.y + y, g.z + z + s.dz * .1).multiplyScalar(U), s.dx + u * s.dz, s.dy + v, s.dz - u * s.dx, 1.35, Math.min(1, (sec - t) / .25)); }); };
  /** the slit in the curtain: upright, black with a red rim, both ends a point */
  const slit = p => { for (const e of [-1, 1]) { for (let i = 0; i <= 12; i++) { const k = i / 12; P[i * 3] = p.x + (i ? rnd(-.04, .04) : 0); P[i * 3 + 1] = p.y + 1.45 + 1.38 * k * e; P[i * 3 + 2] = p.z + (i ? rnd(-.04, .04) : 0); } B.bolts.strip(P, 0, 1, L.now, 0, .22, .17, .01, .8, .8, 0, .02, RED, .08, true); } };
  /** where it goes in. On you it breaks loose an arm's length in front of your breast, not under your eyes */
  const breast = t => { const p = L.body(t, 0, .7); if (L.own(t)) { p.x += Math.sin(t.face) * .9; p.z += Math.cos(t.face) * .9; p.y -= .3; } return p; };
  const splinters = (p, n, o) => L.chips(p.x, p.y, p.z, { n, r: .1, out: 2, up: 2.5, size: .06, c: GLASS, thin: 3, ...o });
  return {
    tone: [HAND, HAND, HAND, HAND], clear() { barbs.clear(); },
    cast: [
      // Thorn Note: a sip of breath, the claw at her throat draws something thin and dark out of her mouth
      ({ u, sec }) => { L.charge(u, { sec, down: .30, most: .8, c: HAND, part: [1, .1, .2] }); L.gather(u, { sec: .20, n: 7, r: .6, size: .04, c: BREATH, at: 'mouth' }); L.wings(u, .7, .6); if (!L.own(u)) L.later(.10, () => L.during(.12, () => thread(L.hand(u, 'mouth', a), L.hand(u, 'L', b), .012, .8, .08))); if (u === L.me) { L.buzz('left', .5, 40); L.later(sec, () => L.buzz('left', .7, 60)); } },
      // Stage Exit: arms crossed, wings shut, three small dark clouds round her knees
      ({ u, sec }) => { L.charge(u, { sec, down: .30, most: .6, c: HAND }); L.wings(u, 0, .22); if (!L.own(u)) L.later(.06, () => { const p = L.ground(u.x, u.y); L.dust(p.x, p.y, p.z, { n: 3, r: .5, wide: .7, out: .4, up: .8, life: .6, c: CLOTH, thick: .4 }); }); if (u === L.me) both(.3, 60); },
      // High C: a gasp, and the wings are open
      ({ u, sec, x, y }) => { L.charge(u, { sec, down: .50, c: HAND, part: [1, 1, .6] }); L.gather(u, { sec, n: 12, r: 1, c: BREATH, at: 'mouth' }); L.wings(u, 1, .7); L.play('high_c', u, x, y, L.foe(u.team) ? 3 : 0, { by: .52 }); },
      // Crescendo: the longest breath of the game. Light and grass bend towards her mouth, the wings are shut
      ({ u, sec, x, y }) => { L.charge(u, { sec, down: .50, c: HAND, part: [1, 1, .8] }); L.gather(u, { sec: sec - .03, n: 16, r: 1.6, size: .045, c: BREATH, at: 'mouth' }); L.wings(u, 0, sec); L.gust(u.x, u.y, 3, sec - .03, -1); L.play('crescendo', u, x, y, L.foe(u.team) ? 3 : 0, { land: sec }); if (u === L.me) [.15, .3, .5].forEach((k, i) => L.later(i * .15, () => both(k, 150))); }],
    fx: {
      /** it goes in and stays: a black thorn in his breast for as long as it stings, two taut black threads round his shins for as long as he is slowed */
      thorn({ x, y, a: id, u }) {
        const t = L.S.sim.byId(id), p = t ? breast(t) : L.ground(x, y); splinters(p, 5); L.dust(p.x, p.y, p.z, { n: 2, r: .1, wide: .5, out: .8, life: .5, c: GLASS, thick: .4 }); if (!t || !t.alive) return;
        if (u) { const own = L.own(t), X = u.x - t.x, Z = u.y - t.y, l = Math.hypot(X, Z) || 1, q = L.body(t, 0, .7), f = own ? 2.2 : .15, x = q.x + X / l * f, y = q.y - (own ? .15 : 0), z = q.z + Z / l * f; cross(x, y, z, -X / l, -Z / l, own ? 1.5 : 3.4, own ? .10 : .24, own ? .26 : .36); L.star(x, y, z, 'ink', { n: 7, len: own ? .9 : 1.7, w: own ? .09 : .17, sec: .34, low: -.5, some: 1, c: CUTS, out: .25 }); if (!own) splinters(q.set(x, y, z), 10, { out: 3.4, up: 3, size: .17, thin: 2.6 }); }
        barbs.set(id, L.wear(t, 'barb', { n: 1, sec: 6.2, where: 'breast', way: u && L.side(t, u.x, u.y), into: true, size: .55, c: GLASS, hot: .5, glow: EDGE })); L.sign(t, 'slow', 3, u); if (t === L.me) both(.7, 90);
      },
      /** once a second it jerks in the wound, and at the last time it bursts */
      sting({ x, y, a: id, b: last, u }) {
        const t = L.S.sim.byId(id), w = barbs.get(id), me = L.me, p = t ? !L.own(t) && w && w.at || breast(t) : L.ground(x, y); w?.pull(); splinters(p, 2, { c: BLOOD, size: .07, thin: 1.6, up: 1, out: .8, life: .9 }); if (last) { splinters(p, 6); w?.off(); barbs.delete(id); } if (t && t === me) L.buzz('left', .4, 40);
        if (me && (t === me || u === me || Math.hypot(me.x - x, me.y - y) < 8)) L.play('thorn_note', u, x, y, -16, { at: t, rate: 1.5 });
      },
      /** three torn rings of air that lie flat, at the knee, the breast and over the heads, and run at the pace at which they hurt, and with them a dozen strips of red and black out of her mouth. The one on the ground is the truth */
      scream({ x, y, r, u }) {
        const p = L.ground(x, y), g = p.y, X = p.x, Z = p.z, sec = r / 20; [[.15, 1, 0], [1.5, .8, .04], [3.2, .6, .08]].forEach(([h, k, t]) => L.later(t, () => L.air(X, g + h, Z, 0, 1, 0, { n: 1, r0: .6, r1: r, far: 0, sec, even: true, g: k * .8, c: AIR })));
        { const own = u && L.own(u), y = u && B.fp ? L.body(u, 0, own ? .60 : .82).y : g + 1.6, f = u ? Math.atan2(Math.cos(u.face), Math.sin(u.face)) : 0, n = 13, F = Array.from({ length: n }, (_, i) => { const e = (i + rnd(.15, .85)) / n * 2 - 1, a = f + (own ? Math.sign(e) * Math.abs(e) ** 1.7 : e) * 3.1416; return [Math.cos(a), Math.sin(a), rnd(own ? -.14 : -.18, own ? .02 : .12), rnd(.86, 1.05), rnd(0, .05), Math.random()]; }); torn(X, y, Z, F, 20, r, sec + .22, own ? .105 : .19, own ? 1.7 : .5); }
        if (u && !L.own(u)) L.later(0, () => { const m = L.hand(u, 'mouth', a); L.air(m.x, m.y, m.z, Math.sin(u.face), 0, Math.cos(u.face), { n: 1, r0: .14, r1: 1.1, far: 1.2, sec: .22, g: 1, c: MOUTH }); }); L.gust(X, Z, r, sec); if (u === L.me) both(.9, 260);
        for (const R of [2, 4, 6]) L.later(R / 20, () => { L.dust(X, g, Z, { n: 6, r: R, wide: 1, out: 2.4, life: .8, thick: .45, tall: .4 }); for (let i = 0; i < 6; i++) { const q = Math.random() * 6.28, x = X + Math.cos(q) * R, z = Z + Math.sin(q) * R; L.chips(x, B.top(x, z), z, { n: 2, r: .2, out: 2.5, up: 2.6, size: .10, life: 1.2, dir: [Math.cos(q), Math.sin(q)], fan: .5, c: [.42, .40, .20] }); } });
        // whoever it passes flinches: a splinter of light at each ear
        if (u) for (const e of L.S.sim.units) { const d = Math.hypot(e.x - x, e.y - y); if (e.alive && e.team !== u.team && !e.isBuilding && d < r) L.later(d / 20, () => { const q = L.body(e, 0, .9, a); splinters(q, 2, { r: .15, out: 1.5, up: 1, size: .05, c: AIR, hot: .6, life: .4 }); if (e === L.me) both(.7, 120); }); }
      },
      /** three torn arches of bent air, standing on the ground one behind the other, walk away from her and get wider and higher, and strips of red and black run along with the first. Two for whoever they come over and for herself: more in a third of a second would flicker */
      sing({ x, y, u }) {
        const f = u ? u.face : 0, dx = Math.sin(f), dz = Math.cos(f), p = L.ground(x, y), m = L.me, X = m ? m.x - x : 99, Z = m ? m.y - y : 99, along = X * dx + Z * dz, [n, gap] = !B.fp || !m ? [3, .14] : u === m || along > 0 && along < 20 && Math.abs(X * dz - Z * dx) < 5 ? [2, .17] : [3, .14]; L.air(x + dx, p.y + .05, y + dz, dx, 0, dz, { n, gap, r0: 1.6, r1: 3.8, far: 17.9, sec: .97, even: true, half: true, g: 1.0, c: AIR }); if (u) L.wings(u, 1, .8);
        if (B.fp) { const own = u && L.own(u), h = p.y + (own ? 1.35 : 1.7), F = Array.from({ length: 9 }, (_, i) => { const e = (i + rnd(.2, .8)) / 9 * 2 - 1, w = e * .15 + Math.sign(e) * (own ? .035 : .01), c = Math.cos(w), s = Math.sin(w); return [dx * c - dz * s, dz * c + dx * s, rnd(-.03, .10), rnd(.88, 1.02), rnd(0, .06), Math.random()]; }); torn(p.x + dx, h, p.z + dz, F, 19, 15, .95, own ? .12 : .20, own ? 1.8 : .6); } if (u === L.me) both(1, 260);
        for (const [t, d, n, r] of [[.79, 15.5, 5, 2.8], [.94, 18, 4, 1.2]]) L.later(t, () => { const X = x + dx * d, Z = y + dz * d; L.dust(X, B.top(X, Z), Z, { n, r, wide: 1.8, out: 3, life: 1, thick: .55 }); });          // after fifteen paces it breaks: it gets narrower, and what is left of it is a bank of dust
      },
      /** he is hurled away from her, with dust behind him */
      note({ x, y, u }) {
        const p = L.ground(x, y), t = L.S.sim.units.find(e => e.alive && e.knockT > 0 && Math.hypot(e.x - x, e.y - y) < .8), dir = u ? [Math.sin(u.face), Math.cos(u.face)] : null; L.dust(p.x, p.y, p.z, { n: 4, r: .3, wide: 1, out: 2.5, life: .9 }); L.chips(p.x, p.y, p.z, { n: 6, out: 3.5, up: 4, size: .12, dir, fan: .8 });
        if (!t) return; let next = 0; L.during(.35, k => { if (k < next) return; next = k + .09; const q = L.body(t, 0, 0, a); L.dust(q.x, q.y, q.z, { n: 1, r: .2, wide: .8, out: .6, life: .7 }); }); L.later(.35, () => L.play('leap_land', u, t.x, t.y, -8)); if (t === L.me) both(1, 300);
      },
    },
    struck: s => {
      L.land(s, CUT); const k = s.k * L.tamed(s) * (s.crit ? 1.25 : 1), own = s.own, f = own ? 2.2 : 0; if (s.k < 1) return; cross(s.x - s.dx * f, s.y - (own ? .15 : 0), s.z - s.dz * f, s.dx, s.dz, own ? 1.5 : 4.3 * k, own ? .10 : .28 * k, own ? .24 : .32); if (own) return;
      if (!s.e.isBuilding) L.chips(s.x, s.y, s.z, { n: 6, r: .12, out: 2.6, up: 3, size: .14, c: BLOOD, thin: 1.5, dir: [s.dx, s.dz], fan: .9 }); stuck(s, s.e.isBuilding ? 1.3 : .85);
    },
    shot: {
      6: (q, x, y, z, dt) => { L.missile(q, x, y, z, dt, THREE); return !!(B.fp && B.thrown); },          // on the war table her knife is the small one of old, with the strips behind it
      /** the thorn leaves the claw, wherever that is, and flies straight to where it goes in. It turns twice a second round its length, and behind it hangs a trembling line. Close to somebody's eyes it does not look bigger than from 1.7 paces */
      24(q, x, y, z, dt) {
        let s = ways.get(q); if (!s) { ways.set(q, s = { t: 0, n: 0, x, y, z, vx: 0, vy: 0, vz: 1 }); if (q.src) { const h = L.hand(q.src, 'L', a); s.dx = h.x - x; s.dy = h.y - y; s.dz = h.z - z; if (Math.hypot(s.dx, s.dy, s.dz) > 3) s.dx = s.dy = s.dz = 0; s.x = x + s.dx; s.y = y + s.dy; s.z = z + s.dz; } else s.dx = s.dy = s.dz = 0; }
        if (!s.D) s.D = q.tgt ? Math.max(1, Math.hypot(q.tgt.x - s.x, q.tgt.y - s.z)) : 0; s.t += dt; const k = s.D ? Math.min(1, Math.max(0, Math.hypot(q.tgt ? q.tgt.x - x : 0, q.tgt ? q.tgt.y - z : 0) / s.D)) : Math.max(0, 1 - s.t / .3), X = x + s.dx * k, Y = y + s.dy * k, Z = z + s.dz * k, on = q.tgt && L.own(q.tgt), m = B.fp ? (on ? 1.35 : 1) * Math.min(1, Math.hypot(X - B.eye.x, Y - B.eye.y, Z - B.eye.z) / 1.7) : 2.2, ex = X - s.x, ey = Y - s.y, ez = Z - s.z, d = Math.hypot(ex, ey, ez); if (d > .01) { s.vx = ex / d; s.vy = ey / d; s.vz = ez / d; } if (on) B.glow(X, Y, Z, .42, GLINT);
        s.way ??= 0; s.seed ??= Math.random(); s.P ??= []; const was = s.P[s.P.length - 1]; if (!was || Math.hypot(X - was[0], Y - was[1], Z - was[2]) > .02) { if (was) s.way += Math.hypot(X - was[0], Y - was[1], Z - was[2]); s.P.push([X, Y, Z]); } const old = s.P[Math.max(0, s.P.length - 6)], h = Math.hypot(X - old[0], Y - old[1], Z - old[2]) || 1, D = [(X - old[0]) / h, (Y - old[1]) / h, (Z - old[2]) / h], w0 = Math.hypot(D[0], D[2]) || .01, A = [D[2] / w0, 0, -D[0] / w0], U_ = [-D[1] * D[0] / w0, w0, -D[1] * D[2] / w0], at = (f, w) => { const r = (.15 + .10 * f) * Math.min(1, m), c = Math.cos(w) * r, n = Math.sin(w) * r; return [X + A[0] * c + U_[0] * n - D[0] * f, Y + U_[1] * n - D[1] * f, Z + A[2] * c + U_[2] * n - D[2] * f]; };
        if (B.fp) for (let i = 0; i < 2; i++) for (let j = 0; j < 4; j++) { const f = .1 + j * .75; if (s.way < f + .2) break; const w = s.t * 12.6 + i * 3.14, e = Math.min(f + 1.05, s.way), v = at(f, w - f * 1.4), z = at(e, w - e * 1.4); strip(...v, z[0] - v[0], z[1] - v[1], z[2] - v[2], (.21 - .03 * j) * Math.min(1, m), { len: Math.hypot(z[0] - v[0], z[1] - v[1], z[2] - v[2]), some: 1 - j * .1, seed: s.seed + i * .3 + j * .13 }); }
        L.solid('barb', X, Y, Z, s.vx, s.vy, s.vz, { size: .9 * m * (B.fp ? q.src && L.own(q.src) ? .62 + .93 * sm(s.way, .6, 3.2) : 1.55 : 1), thick: .82, c: SHARD, hot: Math.max(.6, 1.2 - 1.5 * s.t), glow: EDGE, roll: s.t * 12.6 }); L.under(q.team, X, Z);
        if (s.t - s.n > .03) { a.set(s.x, s.y, s.z); b.set(X, Y, Z); thread(a, b, .018 * m, 1, .55); thread(a, b, .04 * m, 1.5, .13, 0); s.n = s.t; s.x = X; s.y = Y; s.z = Z; }
      },
      /** the front of the wall, where it hurts: splinters of black glass ride in it, and at both edges it tears the ground open */
      25(q, x, y, z) {
        let s = ways.get(q); if (!s) ways.set(q, s = { t: 0, m: 0, n: 0, near: 1e9, felt: false, born: L.now, S: Array.from({ length: 11 }, (_, i) => [.22 + (i + rnd(.1, .9)) * .245, rnd(.42, .95), rnd(.7, 1.15), rnd(0, 6), rnd(-4, 4), rnd(-.7, .2)]) }); const n = L.now, g = B.top(x, z), r = q.r, me = L.me, T = n - s.born, k = Math.min(1, T / .1, .2 + q.left / 1.5); L.under(q.team, x, z, r);
        for (const [a, R, size, roll, spin, f] of s.S) { const c = Math.cos(a) * R * r, X = x - q.dy * c + q.dx * f, Z = z + q.dx * c + q.dy * f, w = .22 * Math.sin(roll + T * 7); if (me && me !== q.src && Math.hypot(me.x - X, me.y - Z) < 1.2) continue; L.solid('spear', X, g + .2 + Math.sin(a) * R * r, Z, q.dx - q.dy * w, .5 * w, q.dy + q.dx * w, { size: size * k, thick: .9, c: SHARD, hot: .75, glow: EDGE, roll: roll + spin * T }); const l = Math.min(2.3, T * 15) * k; if (B.fp && l > .3) strip(X - q.dx * .3, g + .2 + Math.sin(a) * R * r, Z - q.dy * .3, -q.dx + q.dy * w * .6, -.18 * w, -q.dy - q.dx * w * .6, .125 * k, { len: l, some: .95, seed: roll }); }
        if (n - s.t > .04) {
          s.t = n;
          for (const e of [-1, 1]) { const X = x - q.dy * r * e, Z = z + q.dx * r * e, h = B.top(X, Z); L.chips(X, h, Z, { n: 2 + s.n % 2, out: 3, up: 5, size: .22, dir: [-q.dy * e, q.dx * e], fan: .7 }); if (s.n % 2) L.dust(X, h, Z, { n: 1, r: .1, wide: 1.9, out: 1.4, life: 1, thick: .7 }); } s.n++;
        }
        if (n - s.m > 1.6 / 19) { s.m = n; for (const e of [-1, 1]) B.mark(L.ground(x - q.dy * r * e, z + q.dx * r * e).clone(), .7, 2.5, 8, [.05, .04, .03, .5]); }
        if (me && me !== q.src && !s.felt) { const d = Math.hypot(me.x - x, me.y - z); if (d > s.near && d < 14) { s.felt = true; L.feel(x, z, 200, .4); } s.near = d; }
      },
    },
    /** Out of her own eyes it is a curtain that is torn open: strips of it whip aside three to five paces ahead, left and right, and the middle stays free. A thin dark line on the ground shows whoever looks closely where she went */
    blink({ u, x, y, back }) {
      const own = L.own(u), p = L.ground(x, y); if (!back) { from.copy(p); if (own) return; slit(p); L.chips(p.x, p.y + 1, p.z, { n: 9, r: .4, out: 1.8, up: 2.5, size: .13, c: GLASS, thin: 3, life: .9 }); L.dust(p.x, p.y, p.z, { n: 4, r: .4, wide: .9, out: 1.2, life: .8, c: CLOTH, thick: .4 }); return; }
      for (let i = 0; i <= 12; i++) { const k = i / 12, X = from.x + (p.x - from.x) * k, Z = from.z + (p.z - from.z) * k; P[i * 3] = X; P[i * 3 + 1] = B.top(X, Z) + .06; P[i * 3 + 2] = Z; } B.bolts.strip(P, 0, 1, L.now, .10, .35, .07, .07, .45, .45, 0, .03, RED, 0, true); if (u === L.me) both(.8, 90);
      if (own) { L.air(p.x, p.y + .1, p.z, 0, 1, 0, { n: 1, r0: .3, r1: 1.2, far: 0, sec: .3, g: .5, c: AIR }); L.chips(p.x, p.y, p.z, { n: 4, r: 1.2, out: 1.8, up: 2.5, size: .10, c: GLASS, thin: 3, life: .5 }); L.later(.04, () => L.wings(u, 1, .5)); if (!B.fp) return;
        const F = Array.from({ length: 6 }, (_, i) => [i & 1 ? 1 : -1, 3 + i * .34, rnd(.75, 1), rnd(2.0, 2.9), Math.random()]), l = Math.hypot(p.x - from.x, p.z - from.z), d = l > .4 ? [(p.x - from.x) / l, (p.z - from.z) / l] : [Math.sin(u.face), Math.cos(u.face)];
        L.during(.40, (t, k) => { const f = u.face, X = Math.sin(f), Z = Math.cos(f), q = L.body(u, 0, 0, a), go = 1 - (1 - k) ** 2.6; for (const [e, far, wide, tall, seed] of F) { const o = e * (.75 + 2.5 * go * wide), x = q.x + X * far + Z * o, z = q.z + Z * far - X * o, y = B.top(x, z) + .15; strip(x, y + tall, z, -Z * e * .9 * go, -1, X * e * .9 * go, .17, { len: tall * 1.05, some: 1 - sm(k, .45, 1), seed }); } L.rush(d, .06 + t, { kind: 'ink', n: 7, w: .13, len: 1.8, c: CUTS, some: 1 - k, seed: 4, v: 3.2 }); }); return; }
      const q = p.clone(); L.later(.04, () => { slit(q); L.wings(u, 1, .5); });
    },
  };
};
