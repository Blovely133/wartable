// How the powers of Zeus look and sound: he commands, and the sky obeys. A heavy old king with few, large gestures. The light is the storm's; he only shows it the way.
// All his lightning speaks one language: a dim thread shows where, one bright stroke comes, small arcs and black ground remain. Never a second bright moment. Three thicknesses, so nobody takes one for the other: chain, bolt, storm.
import { U } from '../world.js';
const BLUE = [.24, .50, 1.10], DEEP = [.20, .32, .80], WHITE = [.72, .92, 1.30], HOT = [.55, .85, 1.7], SPARK = [.7, .85, 1.2], AIR = [.55, .75, 1.1], CLOUD = [.15, .17, .23], SOOT = [.01, .01, .02, .7], CRACKED = [.03, .025, .025, .9], BURN = [.115, .11, .125], SPOT = new Float32Array(3), rnd = (a, b) => a + Math.random() * (b - a), sm = (v, a = 0, b = 1) => { v = Math.min(1, Math.max(0, (v - a) / (b - a))); return v * v * (3 - 2 * v); };
/** '' is silent here: the chain, the bolt and the storm are played below, because they have to begin before what one sees arrives */
export const sound = { cast: ['', '', 'eagle_leap', ''], fx: { thunderbolt: [''], leapland: ['leap_land', 7, 0, 1, 'maul_hit'], stormstrike: [''] } };
/** on a flat screen: [seconds, right hand, where its weapon points, left hand, where it points], the last one: back at rest */
export const hands = [
  { at: .20, k: [[.09, [.40, -.25, -.42], [-.14, .24, -.96], [-.12, -.10, -.66], [.5, .8, -.1]], [.14, [.42, -.25, -.38], [-.14, .24, -.96], [-.12, -.10, -.66], [.5, .8, -.1]], [.20, [.17, -.17, -.76], [-.08, .30, -.95], [-.36, -.36, -.42], [.4, .4, -.8]], [.50, [.175, -.17, -.74], [-.08, .32, -.94], [-.36, -.36, -.42], [.4, .4, -.8]], [.95]] },
  { at: .25, k: [[.16, [.32, .16, -.50], [.04, .99, -.06], [-.15, -.13, -.70], [.6, .7, 0]], [.38, [.32, .17, -.50], [.04, .99, -.06], [-.15, -.12, -.70], [.6, .7, 0]], [.46, [.22, -.26, -.66], [.05, -.3, -.95], [-.38, -.34, -.44], [.4, .4, -.8]], [.70, [.22, -.27, -.65], [.05, -.3, -.95], [-.38, -.34, -.44], [.4, .4, -.8]], [1]] },
  { at: .10, k: [[.06, [.40, -.30, -.38], [.1, -.3, .9], [-.40, -.30, -.38], [-.1, -.3, .9]], [.14, [.30, .14, -.60], [0, .35, -.94], [-.44, -.28, -.44], [.2, .2, .9]], [.55, [.30, .15, -.60], [0, .35, -.94], [-.44, -.28, -.44], [.2, .2, .9]], [.62, [.14, -.33, -.66], [0, -.86, -.5], [-.46, -.16, -.48], [-.2, .3, -.9]], [.85, [.14, -.33, -.66], [0, -.86, -.5], [-.46, -.16, -.48], [-.2, .3, -.9]], [1.2]] },
  { at: .45, k: [[.14, [.17, -.25, -.50], [-1, .04, -.06], [-.17, -.25, -.50], [-1, .04, -.06]], [.32, [.18, -.26, -.50], [-1, .04, -.06], [-.18, -.26, -.50], [-1, .04, -.06]], [.45, [.42, .19, -.52], [.25, 1, -.1], [-.44, .17, -.52], [-.5, .8, -.2]], [.68, [.42, .20, -.52], [.25, 1, -.1], [-.44, .18, -.52], [-.5, .8, -.2]], [.75, [.44, -.25, -.56], [.1, -.5, -.85], [-.44, -.25, -.56], [-.1, -.5, -.85]], [1.1, [.44, -.26, -.55], [.1, -.5, -.85], [-.44, -.26, -.55], [-.1, -.5, -.85]], [1.45]] },
];
/** his ordinary throw: the bolt itself (thrown.js), twice as large as life, in a tail of storm-blue with a white heart: dark at its rim, so it stands out before the sky and before the wood. It splits the air into hard blue slivers, and where it lands it bursts: slivers, burnt crumbs, a short light, and arcs that run over whoever it struck */
const DART = { from: .7, spin: .8, wake: { kind: 'edge', n: 5, open: .37, w: .11, len: 3.1, some: .85, c: [.50, .74, 1.10], at: .2, turn: 1.3, rough: 1.2 }, rings: { every: 2.4, r0: .1, r1: .8, sec: .26, g: .7, c: AIR }, lost: () => { } };
const STROKE = { star: ['edge', { n: 11, len: 2.05, w: .10, sec: .30, low: -.5, some: .95, c: [.50, .76, 1.15], out: .30 }], chips: { n: 9, c: [.10, .09, .09], thin: 1.4, size: .16 }, bits: 4, dust: 1, ring: { r1: 1.5, g: .8, c: AIR }, light: [BLUE, .5, 3], more: (s, p, k, L) => { if (s.own) { L.star(p.x, p.y, p.z, 'ink', { n: 5, len: 1.05, w: .15, sec: .36, low: -.4, out: .15, c: DEEP, k: 1.1 }); return; } L.star(p.x, p.y, p.z, 'ink', { n: 6, len: 1.65 * k, w: .26 * k, sec: .52, low: -.5, out: .2, c: DEEP, k: 1.1 }); L.cloud(p.x, p.y, p.z, { n: 2, w: .36 * k, out: .22 * k, sec: .72, some: .62, c: BURN }); L.chips(p.x, p.y, p.z, { n: 6, r: .15, out: 1.5, up: 1.6, size: .055, c: SPARK, thin: 3.4, hot: 2.4, life: .95 }); if (s.e.alive && !s.e.isBuilding) L.crawl(s.e, L.tamed(s) < .8 ? { sec: .5, n: 1, every: .16 } : { sec: .66, n: 2, every: .11 }); } };
export const look = L => {
  const B = L.board, M = L.ground(0, 0).clone(), sky = (fp, table) => B.fp ? fp : table, both = (k, ms) => { L.buzz('right', k, ms); L.buzz('left', k, ms); };
  /** where a leg of the chain ends on somebody, `sec` from now. On you: before your breast, on the side it comes from. No light ends behind anybody's own eyes */
  const end = (t, sec, from) => { const p = L.body(t, sec); if (L.own(t)) { const x = from.x - p.x, z = from.z - p.z, l = Math.hypot(x, z) || 1; p.x += x / l * .9; p.z += z / l * .9; p.y -= .35; } return p; };
  /** what falls on you comes down 1.7 paces in front of you, thread, stroke, cracks and soot: in your view, and not in your eyes */
  const front = (p, u) => { if (u && L.own(u)) { p.x += Math.sin(u.face) * 1.7; p.z += Math.cos(u.face) * 1.7; } p.y = B.top(p.x, p.z); return p; };
  /** a dark cloud closes h paces over (x, z), and until `t1` something in it glows */
  const cloud = (x, z, h, o, s, t1) => { if (!B.fp) return; const y = B.hAt(x, z) + h, C = [...BLUE, 0]; L.dust(x, y, z, { up: 0, tall: .42, life: 1.4, ...o }); L.during(t1 + .15, a => { C[3] = .5 * Math.min(1, a / .15) * Math.min(1, (t1 + .15 - a) / .15); B.glow(x + .3 * Math.sin(a * 20), y - .3, z, s, C); }); };
  /** the ground where it struck: cracks of light for a moment, then soot, dark cracks and a little smoke */
  const struck = (p, r, n, smoke, stay) => { B.bolts.web(p.x, p.z, r, n, L.now + .02, .09, 1.2, .04, .85); const b = L.bare(p.x, p.z, 2), at = k => k + (1 - k) * b, dim = (c, k) => [c[0], c[1], c[2], c[3] * at(k)]; B.mark(p.clone(), 2 * at(.55), stay * at(.5), 8, dim(SOOT, .45)); B.mark(p.clone(), 1.8 * at(.75), stay * at(.5), 10, dim(CRACKED, .6)); for (let i = 0; i < 3; i++) L.later(.15 + i * .1, () => L.dust(p.x + rnd(-.3, .3), p.y, p.z + rnd(-.3, .3), { n: 1, r: .1, wide: .45, out: .12, up: 1, life: smoke, c: [.30, .31, .34], thick: .3, tall: 1.2 })); };
  const at = (x, y) => L.S.sim.heroes.find(h => h.alive && Math.hypot(h.x - x, h.y - y) < .3);
  /** the threads that are on their way down: whose, or over whom */
  const falls = new Map(), hangs = (key, u, sec, o) => { const p = front(L.body(u, sec, 0), u); falls.set(key, { t: L.now, s: L.leader(p.x, p.y, p.z, { sec, c: BLUE, wild: 1.6, ...o }) }); return p; }, thread = (key, p) => { const f = falls.get(key); falls.delete(key); return f && L.now - f.t < 1.2 ? f.s : L.leader(p.x, p.y, p.z, { sec: .01, h: sky(34, 14), g: 0 }); };
  /** whom the storm goes for, and how much smoke and dust each of them gets: there is only so much for all of them together */
  const under = u => L.S.sim.heroes.filter(e => e.alive && e.team !== u.team && L.much(e.x, e.y) > .4), known = (e, team) => L.foe(team) || L.S.sim.seen(e, team), share = (n, all) => Math.min(n, Math.ceil(all / Math.max(1, crowd)));
  /** is he coming down on you? Then you see half of what flies past, or it would flicker */
  const close = (x, y, u) => B.fp && L.me && L.me !== u && Math.hypot(L.me.x - x, L.me.y - y) < 4;
  /** strokes that jump off (x, y, z), n of them, each l paces long: to all sides, or only against the way (dx, dz) */
  const jump = (x, y, z, n, l, w, life, dx = 0, dz = 0) => { if (!B.bolts.fork) return; for (let i = 0; i < n; i++) { const a = (i + rnd(0, .8)) / n * 6.283; SPOT[0] = x; SPOT[1] = y; SPOT[2] = z; B.bolts.fork(SPOT, 0, Math.cos(a) - dx * .9, rnd(-.9, .8), Math.sin(a) - dz * .9, l * rnd(.65, 1.15), L.now, life, w, 1, BLUE, 0, true); } };
  /** the bolt in the air: what it is itself, and the light that trails behind it */
  const BOLT = { ...DART, body(p, d, k, roll, s) {
    if (B.fp && B.thrown) B.thrown.fly('zeus', M.copy(p).multiplyScalar(U), ...d, L.now - s.born, 1 + 1.35 * k); const len = Math.min(s.way * .9, 3.6 * k); if (len < .3) return;
    L.band('ink', p.x + d[0] * .4 * k, p.y + d[1] * .4 * k, p.z + d[2] * .4 * k, -d[0], -d[1], -d[2], { w: .42 * k, len: len + .4, seed: s.seed, c: DEEP, k: 1.1 }); L.band('edge', p.x + d[0] * .7 * k, p.y + d[1] * .7 * k, p.z + d[2] * .7 * k, -d[0], -d[1], -d[2], { w: .145 * k, len, some: .95, seed: s.seed + .3, c: WHITE });
  } };
  let leg = -1, crowd = 1;
  return {
    struck: s => { L.land(s, STROKE); if (s.k < 1) return; const f = s.own ? 1.9 : 0; jump(s.x - s.dx * f, s.y - (s.own ? .3 : 0), s.z - s.dz * f, s.own ? 4 : L.tamed(s) < .8 ? 3 : 6, s.own ? 1.15 : 2.2 * L.tamed(s) * (s.crit ? 1.25 : 1), s.own ? .032 : .058, .28, s.dx, s.dz); },
    shot: { 8: (q, x, y, z, dt) => { L.missile(q, x, y, z, dt, BOLT); const s = q.look; if (!s || !B.fp || !B.thrown) return false; if (L.now > (s.jump || 0) && s.way > 1) { s.jump = L.now + .05; jump(x, y, z, 2, 1.1, .028, .10); } if (!s.last || Math.hypot(x - s.last[0], y - s.last[1], z - s.last[2]) > .8) { if (s.last) B.bolts.trail(...s.last, x, y, z); s.last = [x, y, z]; } return true; } },
    tone: [HOT, HOT, HOT, HOT], clear() { falls.clear(); },
    cast: [
      // Sky Chain: the bolt is levelled at the hip like a spear, then thrust at the first of them
      ({ u, sec, x, y, at }) => { L.charge(u, { sec, down: .45, c: HOT, part: [.25, 1, 1] }); L.gather(u, { sec, n: 10, r: .9, c: HOT }); L.later(sec - .06, () => L.sweep(u, { sec: .12, life: .12, w: .35, g: .6, c: HOT })); L.play('bolt_throw', u, x, y, -4, { at, land: sec }); if (u === L.me) L.buzz('right', .4, 200); },
      // Thunderbolt: he stands like a mast. High over the enemy a small cloud closes, and a thread feels its way down out of it
      ({ u, sec, x, y, at }) => { L.charge(u, { sec: .42, down: .40, c: HOT, part: [.2, 1, 1] }); L.gather(u, { sec, n: 10, r: .9, c: HOT }); L.play('bolt_throw', u, x, y, -4, { at, land: sec, rate: .8 }); if (u === L.me) L.buzz('right', .4, 250); if (!at) return;
        const own = L.own(at), p = hangs(u.id, at, sec + .20, { h: sky(32, 13), w: own ? .018 : .03, g: .35, forks: 4 }); cloud(p.x, p.z, 9.5, { n: 5, r: .9, wide: 2.2, out: .45, c: CLOUD, thick: .58, from: .55 }, 1.5, .30); if (at === L.me) L.buzz('left', .3, 200); },
      // Eagle's Leap: he crouches, and it crackles at his heels
      ({ u, sec }) => { L.charge(u, { sec, down: .55, c: HOT, part: [.4, 1, 1] }); L.later(0, () => L.crawl(u, { sec: .6, n: 2 })); if (u === L.me) both(.35, 60); },
      // Storm of Olympus: bowed, the bolt level across his belt in both fists. Over every enemy hero a cloud begins to turn
      ({ u, sec, x, y }) => { L.charge(u, { sec, down: .45, c: HOT, part: [1, 1, 1] }); L.gather(u, { sec, n: 14, r: 1.2, c: HOT }); L.play('storm_call', u, x, y, 0, { land: sec + .30, wide: true }); if (u === L.me) [.2, .3, .45].forEach((k, i) => L.later(i * .15, () => both(k, 150)));
        const E = under(u); crowd = E.length; for (const e of E) if (known(e, u.team)) { const p = front(L.body(e, 0, 0), e); cloud(p.x, p.z, 11, { n: share(6, 15), r: 1.6, wide: 3.1, out: .6, life: 1.6, c: CLOUD.map(v => v * 1.55), thick: .42, from: .5 }, 2.2, .30); } }],
    on: {
      /** the chain sets out for the next one: the event says where from, to whom, and how long it takes. After the first of them it gathers on his body for a moment before it runs on */
      arc([, , i, from, to, fx, fy, tx, ty, sec, by, mine]) {
        const sim = L.S.sim, me = sim.byId(by), go = () => { const a = sim.byId(from), t = sim.byId(to); if (!t) return; const b = L.body(t, sec), P = !i && a ? L.hand(a, 'tip') : a ? end(a, 0, b) : L.ground(fx, fy).setY(B.hAt(fx, fy) + 1.4), Q = end(t, sec, P), own = !!a && L.own(a) || L.own(t); if (!B.inView(Q, 2)) return;
          L.run(P, Q, i ? { t: L.now + .07, sec: sec - .07, hold: .05, life: .32, w: .11, wild: .17, bow: .12, forks: 3, g: 1 - .05 * i, own, c: BLUE } : { sec, hold: .08, life: .32, w: .10, wild: .24, bow: .17, forks: 4, own, c: BLUE }); };
        leg = L.now; i ? go() : L.later(0, go); L.play('bolt_hit', me, tx, ty, -i, { at: sim.byId(to), land: sec + .01, rate: 1.06 ** i }); if (mine && !i) L.buzz('right', .7, 90); },
    },
    zone: {
      thunderbolt({ x, y, first, on, team, u }) { L.mark(x, y, 1.4, first + .06, team, BLUE, { on }); L.later(first - .07, () => L.play('thunderbolt', u, on ? on.x : x, on ? on.y : y, 0, { at: on })); },
      storm({ x, y, first, u, team }) {
        const sim = L.S.sim, g = B.top(x, y); L.later(0, () => { const a = u ? L.hand(u, 'tip') : L.ground(x, y).setY(g + 3); B.bolts.call(a.x, a.y, a.z, sky(26, 12), .20); }); B.bolts.gather(x, g, y, first + 1.5, sky(25, 12)); L.later(first - .06, () => { for (const e of sim.heroes) if (e.alive && e.team !== team) L.play('storm_strike', u, e.x, e.y, 0, { at: e, wide: true }); });
        for (const e of sim.heroes) if (e.alive && e.team !== team && known(e, team)) { hangs('storm' + e.id, e, first, { h: sky(40, 15), w: L.own(e) ? .02 : .045, g: .4, forks: 6 }); L.mark(e.x, e.y, 2, first + .02, team, BLUE, { on: e }); }
      },
    },
    fx: {
      /** the light has arrived on the b-th of them */
      arc({ x, y, a, b, u }) {
        const t = L.S.sim.byId(a), own = t && L.own(t), p = t ? L.body(t) : L.ground(x, y).setY(B.hAt(x, y) + 1.4), now = L.now; if (!own) B.bolts.pool(x, B.top(x, y), y, now, .40, 1.9, .9, .55); L.light(p.x, p.y, p.z, { r: 4.5, c: HOT, hold: .06, life: .35 }); if (t && t.alive) L.crawl(t, { sec: .45, n: 2, every: .10 }); L.chips(p.x, p.y, p.z, { n: own ? 3 : 6, r: .2, out: 2.6, up: 3, size: .07, c: SPARK, thin: 3, hot: 2.4, life: .7 }); if (t === L.me) both(.8, 110);
        L.later(0, () => { if (leg === now) return; B.bolts.web(x, y, 1.2, 4, now + .05, .06, .5, .03, .6); L.play('maul_hit', u, x, y, -8, { rate: .8 }); });          // it did not find another one: it goes into the ground, with a low knock
      },
      thunderbolt({ x, y, u }) {
        const who = at(x, y), own = L.own(who), p = front(L.ground(x, y), who); thread(u ? u.id : -1, p).hit(p.x, p.y, p.z, { w: own ? .05 : .11, wide: 1, g: own ? .7 : 1, hold: .08, life: .42, forks: 5 }); struck(p, 2.4, 7, 1.5, 7); if (!own) B.bolts.pool(p.x, p.y, p.z, L.now, .5, 4.2, 2.6, .8); L.light(p.x, p.y + 1.6, p.z, { r: 7, c: HOT, hold: .1 });
        L.chips(p.x, p.y, p.z, { n: 18, r: .5, out: 3.6, up: 6.5, size: .17, life: 1.7 }); L.chips(p.x, p.y, p.z, { n: 8, r: .3, out: 4, up: 5, size: .06, c: SPARK, thin: 4, hot: 2.4, life: .8 }); L.dust(p.x, p.y, p.z, { n: 8, r: .5, wide: 1.2, out: 3, life: 1.2 }); L.air(p.x, p.y + .12, p.z, 0, 1, 0, { n: 1, r0: .3, r1: 3.4, far: .1, sec: .45, g: .8, c: AIR });
        if (who) { L.crawl(who, { sec: .6, n: 3 }); L.sign(who, 'stun', 2, u); } L.feel(x, y, 180, who === L.me ? 1 : .5); if (u === L.me) L.buzz('right', .9, 140);
      },
      /** he is off, and from this picture on the ring shows where he will land */
      leap({ x, y, r, a, b, u }) {
        const p = L.ground(x, y), q = L.ground(a, b), team = u ? u.team : -1, on = close(a, b, u); L.mark(a, b, r, .46, team, BLUE); L.dust(p.x, p.y, p.z, { n: 7, r: .5, wide: 1.2, out: 4, life: 1 }); L.chips(p.x, p.y, p.z, { n: 10, r: .6, out: 2.5, up: 5, size: .14 }); L.air(p.x, p.y + .1, p.z, 0, 1, 0, { n: on ? 1 : 2, r0: .4, r1: 2.8, far: .1, sec: .4, g: on ? .35 : .7, c: AIR });
        if (L.own(u)) { for (const at of ['L', 'R']) L.sweep(u, { sec: .4, at, w: .25, g: .4, c: HOT }); const l = Math.hypot(a - x, b - y) || 1, d = [(a - x) / l, (b - y) / l]; L.during(.46, (t, k) => { const some = 1 - sm(k, .8, 1); L.rush(d, t, { kind: 'edge', n: 9, w: .08, len: 1.8, c: [.50, .76, 1.15], some, seed: 2, v: 3.4 }); L.rush(d, t, { kind: 'ink', n: 7, w: .19, len: 2.2, c: DEEP, k: 1.1, some, seed: 6, v: 3 }); }); } else if (!on) B.bolts.arc(p.x, p.y + 1.3, p.z, q.x, q.y + 1.3, q.z, 2.2, L.now + .05, .45); if (u === L.me) both(.6, 90);          // the light under his feet is not for the eyes of whoever he comes down on
      },
      /** down on one knee, fist and bolt in the ground: ten cracks of light, and a wall of dust that starts far enough from him not to hide him */
      leapland({ x, y, r, u }) {
        const p = L.ground(x, y), own = L.own(u), on = close(x, y, u); B.bolts.web(x, y, r, 10, L.now, .16, .55, .05, .9); if (!on) L.later(.10, () => B.bolts.web(x, y, r, 5, L.now, .2, .35, .022, .4)); if (!own) B.bolts.pool(x, p.y, y, L.now, .34, 4, 2.4, .5); L.light(x, p.y + 1, y, { r: 6, c: HOT, hold: .06, life: .4 }); B.mark(p.clone(), 1.8, 5, 8, [.02, .02, .03, .55]); B.mark(p.clone(), 2.6, 6, 10, CRACKED);
        L.dust(x, p.y, y, { n: on ? 7 : 14, r: .9, wide: 1.3, out: 6.5, up: .2, life: 1, thick: on ? .4 : .55 }); L.chips(x, p.y, y, { n: on ? 7 : 16, r: .9, out: 3.5, up: 5.5, size: .16 }); L.air(x, p.y + .12, y, 0, 1, 0, { n: 1, r0: .6, r1: 3.6, far: .1, sec: .22, g: on ? .5 : .9, c: AIR }); L.feel(x, y, 150, .6); if (!u) return; if (own) { const X = x + Math.sin(u.face) * 2.9, Z = y + Math.cos(u.face) * 2.9, Y = B.top(X, Z) + .35, from = [Math.sin(u.face), Math.cos(u.face)]; L.star(X, Y, Z, 'dust', { n: 8, len: 1.6, w: .32, sec: .50, low: .02, out: .5, from, c: L.soil(X, Z).map(v => v * .62), k: .9 }); L.star(X, Y, Z, 'edge', { n: 7, len: 1.5, w: .09, sec: .32, low: .05, out: .4, from, c: [.50, .76, 1.15] }); }
        L.act(u, 'zeus2b'); for (const e of L.S.sim.units) if (e.slowT > 0 && e.team !== u.team && Math.hypot(e.x - x, e.y - y) < r + e.radius) L.sign(e, 'slow', 1.4, u); if (u === L.me) both(.9, 150);
      },
      /** all of them in the same picture: a doubled stroke, half as thick again as a Thunderbolt */
      stormstrike({ x, y, u }) {
        const who = at(x, y), own = L.own(who), p = front(L.ground(x, y), who), near = L.much(x, y) > .4, k = crowd > 2 ? .65 : 1; if (!B.inView(p, 10)) return; thread(who ? 'storm' + who.id : '', p).hit(p.x, p.y, p.z, own ? { w: .06, wide: 1, g: .65, hold: .08, life: .45, forks: 4 } : { w: .15, wide: 1.4 * k, g: 1, hold: .10, life: .50, forks: 6 });
        if (u === L.me) both(1, 260); if (!own) B.bolts.pool(p.x, p.y, p.z, L.now, .55, 5 * k, 3 * k, .9); if (!near) return;          // from far away one sees the strokes and nothing else: five of them at once are a lot of light to draw
        if (!own) L.leader(p.x + .3, p.y, p.z - .2, { sec: .01, h: sky(40, 15), g: 0 }).hit(p.x + .3, p.y, p.z - .2, { w: .05, g: .6, wide: 0, forks: 0 }); struck(p, 3, share(9, 24), 1.4, 8); L.light(p.x, p.y + 1.6, p.z, { r: 9, c: HOT, hold: .12, life: .55 });
        L.chips(p.x, p.y, p.z, { n: 22, r: .7, out: 4.5, up: 7.5, size: .19, life: 1.8 }); L.dust(p.x, p.y, p.z, { n: share(8, 14), r: .8, wide: 1.4, out: 4.5, life: 1.2 }); if (who) L.crawl(who, { sec: .9, n: 2, every: .10 }); L.feel(x, y, 260, who === L.me ? 1 : .6); if (who === L.me) both(1, 260);
      },
    },
  };
};
