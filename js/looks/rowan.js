// How Rowan fights and how his powers look: everything grows, and it comes out of the ground. Bark, thorns, roots and moss; where it is alive, amber sap glows in the cracks. Nothing of his is made of light, but for the stag.
import { TICK } from '../data.js';
const ME = 11, BARK = [.30, .22, .14], PITH = [.50, .38, .24], AMBER = [1.50, .85, .25], TWIG = [.80, .53, .26], ROOT = [.62, .45, .27], CREEPER = [-.30, -.26, -.66], EARTH = [.40, .31, .21], TORN = [.66, .72, .50], SOIL = [.38, .29, .20], MOSS = [.29, .32, .15], GREY = [.44, .41, .36], CRACK = [.15, .11, .07, .75], BIRCH = [.88, .83, .70], PALE = [.86, .87, .74], RED = [1.5, .34, .16], RING = [.80, .70, .36], SAP = [1.20, .62, .15], rnd = (a, b) => a + Math.random() * (b - a), clamp = v => v < 0 ? 0 : v > 1 ? 1 : v, sm = (v, a = 0, b = 1) => { v = clamp((v - a) / (b - a)); return v * v * (3 - 2 * v); };
/** on a flat screen. hit: the staff whipped over the shoulder, and the staff rammed into the ground */
export const hands = Object.assign([
  { at: .3, k: [[.16, [.16, .06, -.52], [0, 1, -.03], [.12, -.2, -.52], [0, 1, -.03]], [.22, [.16, .07, -.52], [0, 1, -.03], [.12, -.19, -.52], [0, 1, -.03]], [.3, [.13, -.22, -.56], [0, 1, -.03], [.08, -.34, -.54], [0, 1, -.03]], [.42, [.06, -.23, -.58], [0, 1, -.03], [.16, -.33, -.52], [0, 1, -.03]], [.66, [.06, -.23, -.58], [0, 1, -.03], [.16, -.33, -.52], [0, 1, -.03]], [1.05]] },
  { at: .2, k: [[.2, [.5, -.28, -.6], [.06, 1, 0], [-.4, -.28, -.56], [-.3, 0, -1]], [.5, [.5, -.29, -.6], [.06, 1, 0], [-.41, -.3, -.56], [-.3, 0, -1]], [1.7, [.49, -.28, -.6], [.03, 1, 0], [-.41, -.31, -.56], [-.3, 0, -1]], [3.2, [.5, -.29, -.6], [.06, 1, 0], [-.41, -.3, -.56], [-.3, 0, -1]], [3.6]], n: 'root', till: 3.2 },
  { at: .4, k: [[.16, [.4, -.3, -.58], [.2, 1, -.1], [-.34, -.32, -.5], [.45, .55, -.7]], [.26, [.4, -.34, -.62], [.1, 1, -.1], [-.36, -.3, -.58], [-.9, .3, .2]], [.4, [.42, -.16, -.62], [.1, 1, -.1], [-.4, -.14, -.6], [-.9, .3, .2]], [.56, [.44, -.03, -.6], [.1, 1, -.1], [-.42, -.01, -.58], [-.9, .3, .2]], [.86, [.44, -.02, -.6], [.1, 1, -.1], [-.42, 0, -.58], [-.9, .3, .2]], [1.3]] },
  { at: .4, k: [[.2, [.36, -.3, -.56], [.1, .95, -.3], [-.34, -.28, -.54], [-.1, .2, -1]], [.4, [.28, .08, -.48], [0, .86, -.5], [-.28, .1, -.48], [.5, .1, -.8]], [.78, [.28, .09, -.47], [0, .86, -.5], [-.28, .11, -.47], [.5, .1, -.8]], [.9, [.22, -.24, -.74], [.05, .6, -.8], [-.22, -.22, -.74], [.5, .1, -.8]], [1.15, [.22, -.25, -.74], [.05, .6, -.8], [-.22, -.23, -.74], [.5, .1, -.8]], [1.6]] },
], { hit: [
  [[.13, [.45, -.20, -.36], [.12, .72, .68], [-.24, -.28, -.54], [.5, .7, -.4]], [.23, [.40, -.10, -.50], [.04, .99, -.02], [-.30, -.34, -.46], [.5, .7, -.4]], [.32, [.25, -.36, -.76], [-.04, .26, -.96], [-.38, -.48, -.30], [.4, .5, -.7]], [.43, [.22, -.46, -.74], [-.03, .05, -1], [-.38, -.48, -.30], [.4, .5, -.7]], [.62, [.32, -.50, -.76], [.04, .66, -.72], [-.33, -.40, -.42], [.45, .55, -.7]], [.90]],
  [[.13, [.31, -.22, -.60], [.03, 1, -.05], [.10, -.42, -.56], [0, 1, -.05]], [.21, [.31, -.20, -.60], [.03, 1, -.05], [.10, -.40, -.56], [0, 1, -.05]], [.32, [.29, -.56, -.64], [.02, 1, -.07], [.09, -.70, -.58], [0, 1, -.07]], [.39, [.29, -.51, -.64], [.02, 1, -.07], [.09, -.66, -.58], [0, 1, -.07]], [.47, [.29, -.54, -.64], [.02, 1, -.07], [.09, -.69, -.58], [0, 1, -.07]], [.62, [.36, -.52, -.70], [.06, .98, -.12], [-.16, -.44, -.54], [.3, .8, -.5]], [.92]],
] });
export const look = L => {
  const B = L.board, low = new WeakMap(), known = new WeakSet(), herd = new Map(), P = L.ground(0, 0).clone(), Q = P.clone(), both = (k, ms) => { L.buzz('right', k, ms); L.buzz('left', k, ms); };
  /** may one see what happens there? What the rules do not show, the looks do not give away */
  const open = (team, x, y) => { const m = L.me; return !m || m.team === team || L.S.sim.seen({ team, isBuilding: false, invis: 0, x, y }, m.team); };
  /** in the river nothing cracks */
  const wet = (x, z) => B.hAt(x, z) < -.7;
  /** where the foot of his staff stands: a step before him, to his right */
  const foot = u => { const p = L.body(u, 0, 0, Q), s = Math.sin(u.face), c = Math.cos(u.face); return [p.x + s * .8 - c * .3, p.z + c * .8 + s * .3]; };
  /** the ground jumps where something heavy strikes it or comes out of it */
  const burst = (x, z, k = 1, crack = 1.25, o = {}) => { const g = L.ground(x, z); L.dust(g.x, g.y, g.z, { n: Math.round(5 * k), r: .35 * k, wide: 1.1 * Math.sqrt(k), out: 2.2 * k, up: .35, life: .9 }); L.chips(g.x, g.y, g.z, { n: Math.round(8 * k), r: .35 * k, out: 2.6, up: 4.4, size: .20, c: SOIL, ...o }); if (crack && !wet(x, z)) B.mark(g, crack, 1.7, 10, CRACK); };
  /** a crack runs through the ground from (ax, az) to (bx, bz) in `sec`. Thorns break out of it one after the other and sink back */
  const crack = (ax, az, bx, bz, sec, { n = 12, size = .95, life = .65, bits = 3, dust = 1 } = {}) => {
    const X = bx - ax, Z = bz - az, l = Math.hypot(X, Z); if (l < .6) return; const dx = X / l, dz = Z / l; n = Math.min(n, Math.ceil(l * 1.4));
    const T = Array.from({ length: n }, (_, i) => { const k = (i + rnd(.3, .8)) / n, e = i & 1 ? 1 : -1, o = rnd(.05, .35) * e, x = ax + X * k - dz * o, z = az + Z * k + dx * o; return [x, L.ground(x, z, Q).y, z, k * sec, e * rnd(.25, .65), size * rnd(.55, 1.1) * (.5 + .5 * L.bare(x, z)), rnd(-.5, .5)]; });
    for (let i = 0; i <= n; i += 2) { const k = i / n, o = Math.sin(i * 1.7) * .2, x = ax + X * k - dz * o, z = az + Z * k + dx * o; L.later(sec * k, () => { const g = L.ground(x, z); if (!wet(x, z)) B.mark(g, .9, 1.5, 10, CRACK); L.chips(g.x, g.y, g.z, { n: bits, r: .25, out: 1.7, up: 3.4, size: .16, c: SOIL }); if (B.fp && dust) L.dust(g.x, g.y, g.z, { n: 1, r: .1, wide: .9, out: .5, up: .4, life: .7, thick: .5 }); }); }
    L.during(sec + life + .05, t => { for (const [x, y, z, late, lean, h, turn] of T) { const a = t - late, up = sm(a, 0, .07) * (1 - sm(a, life - .25, life)); if (a <= 0 || up <= .01) continue; const D = [dx * .35 - dz * lean, 1, dz * .35 + dx * lean], q = Math.hypot(...D), o = h * (up - .56) / q; L.solid('thorn', x + D[0] * o, y + D[1] * o, z + D[2] * o, ...D, { size: h, thick: 1.5, c: BARK, hot: .8 * (1 - sm(a, 0, .5)), glow: AMBER, roll: 3.14 + turn }); } });
  };
  /** The cage: fourteen claws of bark, higher than a man, out of a hedge of brambles. They come out of the ground one after the other, clockwise, each with a kick of earth, stand apart for a moment and snap shut together. At the end they crack, let go and sink. Whoever is inside sees between them and over them */
  const cage = (x, y, r, first, life, team, from) => {
    const S = B.spells, N = 14, foe = +L.foe(team), big = B.fp ? 1 : .62, m = L.me, away = L.inside && m ? Math.hypot(m.x - x, m.y - y) : 99, inside = away < r + 2.4; if (!S.grow) return; const D = B.fp ? 1 : .8, to = m ? Math.atan2(m.y - y, m.x - x) : 0, low = a => away > r && away < r + 5 ? .5 + .5 * sm(Math.abs(Math.atan2(Math.sin(a - to), Math.cos(a - to))), .35, 1.1) : 1;          // you stand outside: what grows between your eyes and whoever is in it is half as high
    const T = S.grow(x, y, Array.from({ length: N }, (_, i) => [from + i / N * 6.283 + rnd(-.08, .08), rnd(-.10, .10), r + .28, r + .28, rnd(2.9, 3.8) * big * (inside ? .70 : 1), rnd(.20, .27) * D * (inside ? .62 : 1), 2, 0])); T.forEach((v, i) => { v.puff = i & 1; v.late = .02 + (first - .07) * i / N; v.dry = rnd(0, .28); v.reach = rnd(.95, 1.35); v.H = v.h = v.h * low(v.a) + .35 * big; v.y0 -= .35 * big; v.y1 -= .35 * big; });
    const H = S.grow(x, y, [...Array.from({ length: 12 }, (_, i) => [i / 12 * 6.283 + rnd(-.1, .1), (i & 1 ? -1 : 1) * rnd(.62, .85), r + rnd(-.10, .14), r + rnd(-.10, .14), rnd(1.0, 1.55) * (inside ? .64 : 1), rnd(.095, .135) * (inside ? .82 : 1), 0, rnd(0, .08)]), ...Array.from({ length: 9 }, (_, i) => [i / 9 * 6.283 + rnd(-.15, .15), (i & 1 ? 1 : -1) * rnd(.85, 1.1), r + rnd(-.24, -.04), r + rnd(.06, .30), rnd(.55, .9) * (inside ? .7 : 1), rnd(.07, .095) * (inside ? .85 : 1), 0, rnd(0, .06)])]); for (const v of H) { const k = low(v.a + v.w / 2); v.h *= k; v.k *= .5 + .5 * k; }
    S.start(t => {
      if (t > life + .8) return false; const snap = sm(t, first - .03, first + .05), after = t - first - .05, shut = snap * (1 + (after > 0 ? .30 * Math.exp(-after * 8) * Math.sin(after * 38) : 0)), sink = 1 - sm(t, life, life + .5);
      for (const v of T) {
        const a = t - v.late; if (a <= 0) continue; const X = x + Math.cos(v.a) * v.r0, Z = y + Math.sin(v.a) * v.r0; if (!v.said) { v.said = 1; const g = L.ground(X, Z); L.chips(g.x, g.y, g.z, { n: 5, r: .25, out: 2.2, up: 5.4, size: .24, c: SOIL }); if (v.puff) L.dust(g.x, g.y, g.z, { n: 2, r: .15, wide: 1.1, out: .7, up: .9, life: .75, thick: .6 }); if (B.fp && !wet(X, Z)) L.slabs(X, Z, { n: 2, r: .24, size: .27, lean: .62, life: life - t + .1, sec: .08, c: L.soil(X, Z).map(k => k * (away < r + 5 ? 1.1 : .82)), thick: 1.5 }); }
        const down = sm(t, life + v.dry, life + v.dry + .38); if (down >= 1) continue; if (down > 0 && v.said === 1) { v.said = 2; const g = L.ground(X, Z); L.chips(g.x, g.y + 1.1, g.z, { n: 4, r: .3, out: 1.1, up: 1.4, size: .22, c: GREY, thin: 1.8 }); L.dust(g.x, g.y, g.z, { n: 1, r: .1, wide: .9, out: .4, up: .3, life: .7, thick: .4 }); }
        v.r1 = v.r0 + .30 - (.30 + v.reach) * shut; v.h = v.H * (1 + .10 * Math.exp(-a * 11) * Math.sin(a * 36)) * (1 - .10 * shut) * (1 - .85 * down); S.vine(x, y, v, sm(a, 0, .10) * (1 - .5 * down), foe);
      }
      for (const v of H) S.vine(x, y, v, sm(t, first - .20 + v.late, first + .04 + v.late * .6) * sink, foe); return true;
    });
  };
  /** The young tree splits open and he stands in it: its trunk falls apart to all sides like the leaves of a bud. Out of his own eyes it lies low and further out */
  const split = (u, x, z, foe) => {
    const S = B.spells, E = B.eye, own = L.own(u) || L.inside && !!E && Math.hypot(E.x - x, E.z - z) < 4, g = L.ground(x, z).clone(), big = B.fp ? 1 : .62, h = own ? 1.15 : 3.9; burst(x, z, 1.4, 1.9); L.gust(x, z, 6, .35, 1); S.shed?.(own ? 14 : 26, x, g.y + (own ? .6 : 2.8) * big, z, 5.5, 2.4, 2.2, .05, .5, 1.2); L.chips(g.x, g.y + (own ? .4 : 1.6) * big, g.z, { n: own ? 6 : 14, r: own ? 1.6 : .4, out: 5, up: own ? 2 : 3.6, size: .28, c: PITH, thin: 3.4 }); if (!S.grow) return;
    const T = S.grow(x, z, Array.from({ length: 10 }, (_, i) => [i * .6283 + rnd(-.18, .18), rnd(-.25, .25), own ? 1.5 : .30, own ? 1.7 : .32, h * rnd(.85, 1.1) * big, rnd(.24, .34) * (own ? .6 : 1), 2, 0])); for (const v of T) { v.H = v.h; v.v = rnd(.85, 1.15); v.out = rnd(2.4, 3.3); v.R = v.r1; }
    S.start(t => { if (t > 1.7) return false; const sink = 1 - sm(t, 1.15, 1.7); for (const v of T) { const f = t * v.v / .42, k = Math.min(1, f), e = k * k, back = f > 1 ? .10 * Math.exp(-(f - 1) * 3.5) * Math.abs(Math.sin((f - 1) * 6)) : 0; v.r1 = v.R + v.out * (e - back); v.h = Math.max(.12, v.H * Math.sqrt(Math.max(0, 1 - (.97 * e - back) ** 2))); if (f > 1 && !v.said) { v.said = 1; const X = x + Math.cos(v.a) * v.r1 * .8, Z = z + Math.sin(v.a) * v.r1 * .8, q = L.ground(X, Z, Q); L.dust(q.x, q.y, q.z, { n: 1, r: .2, wide: 1.0, out: .8, up: .35, life: .7, thick: .5 }); } S.vine(x, z, v, sink, +foe); } return true; });
  };
  /** Where he wants to go a young tree grows as long as he waits: roots that creep together and wind round each other, branches, a crown. Its sap is amber for his own side and red for the others. It splits when he comes, and dries out when he is held back */
  const sapling = (u, tx, tz, sec) => {
    const S = B.spells; if (!S.grow) return; const sim = L.S.sim, foe = L.foe(u.team), glow = foe ? RED : AMBER, big = B.fp ? 1 : .6, y = B.hAt(tx, tz), ring = (n, f) => S.grow(tx, tz, Array.from({ length: n }, (_, i) => f(i * 6.283 / n + rnd(-.25, .25))));
    const trunk = [...ring(7, a => [a, rnd(1.2, 1.9), rnd(1.7, 2.5), rnd(.10, .22), rnd(2.7, 3.7) * big, rnd(.32, .42), 1, rnd(0, .06)]), ...ring(6, a => [a, rnd(-.5, .5), rnd(2.4, 3.2), rnd(.9, 1.3), rnd(.25, .5) * big, rnd(.13, .18), 1, rnd(0, .1)])], twigs = ring(10, a => [a, rnd(-.8, .8), .12, rnd(1.2, 2.2) * big, rnd(.8, 1.7) * big, rnd(.10, .14), 2, 0]); for (const v of twigs) { v.from = rnd(.30, .66); v.y0 = v.y1 = y + 4.9 * big * v.from; }
    const crown = twigs.flatMap(v => [.42, .58, .72, .84, .94, 1.04, 1.10].map(t => { const a = v.a + v.w * t, R = v.r1 * t * t + .1; return [tx + Math.cos(a) * R + rnd(-.35, .35), v.y0 + v.h * t + rnd(-.3, .35), tz + Math.sin(a) * R + rnd(-.35, .35), Math.random(), rnd(.62, .98) * (B.fp ? 1 : .8), rnd(0, .22), v.from, rnd(0, 6)]; })); for (let i = 0; i < 22; i++) { const a = rnd(0, 6.28), h = rnd(0, 1), R = (1 - .55 * h) * rnd(.15, .85); crown.push([tx + Math.cos(a) * R * big, y + (2.9 + 1.9 * h) * big, tz + Math.sin(a) * R * big, Math.random(), rnd(.55, .9) * (B.fp ? 1 : .8), rnd(0, .22), .50 + .12 * h, rnd(0, 6)]); }
    let off = -1, there = false, k = 0, see = 0, last = 0, room = -1; S.start(t => {
      const v = sim.byId(u.id), on = off < 0 && v && v.alive && v.chanTo && Math.hypot(v.chanTo.x - tx, v.chanTo.y - tz) < .01, dt = t - last; last = t; see = clamp(see + (open(u.team, tx, tz) ? dt : -dt) * 5); if (on) k = clamp(1 - (v.chan - B.alpha * TICK) / sec); else if (off < 0) { off = t; there = !!v && v.alive && Math.hypot(v.x - tx, v.y - tz) < 2; if (see > .3 && !there) S.shed(20, tx, y + 3 * big, tz, 1.4, .4, 2.4, .8, 1, 1.3); if (see > .3 && there) split(v, tx, tz, foe); }
      if (there && L.own(sim.byId(u.id))) return false; const down = off < 0 ? 1 : 1 - (t - off) / (there ? .12 : .8); if (down <= 0) return false; const h = 1 - (1 - k) ** 1.8, E = B.eye, far = L.inside && E ? sm(Math.hypot(E.x - tx, E.z - tz), 2.0, 5.0) : 1; room = room < 0 ? far : room + (far - room) * Math.min(1, dt * 9);          // whoever stands there has the roots round his feet and no trunk before his eyes: it grows up when he has gone
      trunk.forEach((v, i) => { v.H ??= v.h; v.h = i < 7 ? v.H * (.26 + .74 * room) : v.H; S.vine(tx, tz, v, sm(h, v.late, .82 + v.late) * down * see, +foe); }); if (room > .05) for (const v of twigs) S.vine(tx, tz, v, sm(h, v.from + .02, v.from + .22) * down * see * room, +foe);
      for (const [x, Y, z, s, size, hue, from, q] of crown) { const g = sm(h, from + .06, from + .24) * down * see * room; if (g > .05) S.put(S.leaves, x + .05 * Math.sin(t * 1.7 + q), Y, z + .05 * Math.cos(t * 1.4 + q), 1 + .35 * Math.sin(t * .9 + q), 0, 0, 0, 1e4, s, size * g, foe ? .5 + hue * 2 : hue, 0); }
      for (let i = 0; i < 3; i++) { const o = .5 + i * .95; if (room > .5 && h * 4.4 > o + .6) B.glow(tx + .12 * Math.sin(i * 2 + 1), y + o * big, tz + .12 * Math.cos(i * 2 + 1), .55 * big, [...glow, .42 * see * down * (.75 + .25 * Math.sin(t * 2.6 + i))]); } return true;
    });
  };
  /** out of his own eyes: roots stand up round him like a nest, as high as his breast, while he waits. He sees over them */
  const nest = (u, x, z, sec) => {
    const S = B.spells; if (!S.grow || !L.own(u)) return; const V = S.grow(x, z, Array.from({ length: 9 }, (_, i) => [i * .6981 + rnd(-.14, .14), (i & 1 ? 1 : -1) * rnd(.6, 1.2), rnd(2.9, 3.6), rnd(1.9, 2.3), rnd(.75, 1.15), rnd(.09, .13), 1, rnd(0, .15)])), tips = V.flatMap(v => [.80, .97].map(t => [v, t, Math.random(), rnd(.17, .27), rnd(0, .25), rnd(0, 6)])); let off = -1, k = 0;
    S.start(t => { const on = off < 0 && u.alive && u.chan > 0 && u.chanTo; if (on) k = clamp(1 - u.chan / sec); else if (off < 0 && t > .1) off = t; const q = off < 0 ? 1 : 1 - (t - off) / .6; if (q <= 0) return false; for (const v of V) S.vine(x, z, v, sm(k, v.late, .8 + v.late) * q); for (const [v, e, s, size, hue, w] of tips) { const g = sm(k, .55 * e + v.late, .55 * e + .30 + v.late) * q; if (g < .05) continue; const a = v.a + v.w * e, u = sm(e, .30, 1); S.put(S.leaves, x + Math.cos(a) * v.r1, v.y1 + v.h * u * (.35 + .65 * u) + .06, z + Math.sin(a) * v.r1, 1 + .3 * Math.sin(t * 1.2 + w), 0, 0, 0, 1e4, s, size * g, hue, 0); } return true; });
  };
  /** splinters of pale bark whirl together into the shape of the stag */
  const form = (p, yaw) => {
    const [x, y, z] = p, fx = Math.sin(yaw), fz = Math.cos(yaw), N = B.fp ? 32 : 14, S = Array.from({ length: N }, () => [rnd(0, 6.28), rnd(2.0, 3.8), rnd(-1.3, 2.4), rnd(.6, 1.35), rnd(5, 7.5), rnd(0, .14), rnd(-1.5, 1.9)]); burst(x, z, 1.1, 1.4);
    L.during(.46, t => { for (const [a, r, h, n, w, late, o] of S) { const k = clamp((t - late) / .33); if (k <= 0 || k >= 1) continue; const e = 1 - k * k, q = a + w * t, R = .35 + r * e, X = x + fx * o * k + Math.cos(q) * R, Z = z + fz * o * k + Math.sin(q) * R, Y = y + h * (.75 + .25 * k) - .35 * e, E = B.eye, far = L.inside && E ? sm(Math.hypot(X - E.x, Y - E.y, Z - E.z), 1.5, 3.2) : 1; if (far > .05) L.solid('thorn', X, Y, Z, -Math.sin(q), .35, Math.cos(q), { size: n * (B.fp ? 1 : 1.3) * sm(k, 0, .15) * (1 - .4 * k) * far, thick: .80, c: BIRCH, roll: a }); } });
    if (B.fp) for (const [t, h, r] of [[0, -.7, 3.0], [.13, .3, 2.6], [.26, 1.3, 2.1]]) L.later(t, () => L.arcs.add(L.now + .55, x, y + h, z, L.now, rnd(0, 6.28), 5.2, r, .28, ...PALE, .42, 1, Math.random(), .27, rnd(-.12, .12)));
  };
  /** how the stag strikes: with its antlers and all its weight */
  const HORNS = { star: ['dust', { n: 6, len: 2.6, w: .55, sec: .5, low: -.4, some: .9, c: [.70, .66, .52], out: .4 }], chips: { n: 14, c: BIRCH, thin: 3.0, size: .26, out: 3.6, up: 4.4 }, bits: 7, dust: 1,
    more: (s, p, k) => { if (!s.own) L.star(p.x, p.y, p.z, 'fire', { n: 5, len: 1.4 * k, w: .34 * k, sec: .24, low: -.4, some: .8, c: [1.0, .90, .55], k: .9, out: .15 }); B.spells.shed?.(s.own ? 4 : 10, p.x, p.y - (s.own ? .6 : 0), p.z, 3.2, 2.6, 1.4, .35, .7, .5); } }, STRUCK = { ...HORNS, star: ['dust', { ...HORNS.star[1], n: 4, len: 2.4, w: .45, c: [.52, .47, .37] }], chips: { ...HORNS.chips, n: 7, c: [.50, .44, .34], size: .24 }, bits: 4 };
  /** three hooks round a thorn: they stand off it backwards, so that from behind one sees a star that turns, and from before a claw that opens */
  const hooks = (x, y, z, d, k, roll, o) => {
    const h = Math.hypot(d[0], d[2]) || .01, ax = d[2] / h, az = -d[0] / h, bx = -d[1] * d[0] / h, bz = -d[1] * d[2] / h, { n = 3, size = 1.25, thick = 1.7, open = .95, at = -.18, out = .30, hot = .5, c = BARK } = o || {};
    for (let i = 0; i < n; i++) { const a = roll + i * 6.283 / n, u = Math.cos(a), v = Math.sin(a), X = ax * u + bx * v, Y = h * v, Z = az * u + bz * v, q = Math.cos(open), s = Math.sin(open), D = [X * s - d[0] * q, Y * s - d[1] * q, Z * s - d[2] * q], r = out * k; L.solid('thorn', x + d[0] * at * k + X * r + D[0] * size * k * .3, y + d[1] * at * k + Y * r + D[1] * size * k * .3, z + d[2] * at * k + Z * r + D[2] * size * k * .3, ...D, { size: size * k, thick, c, hot, glow: AMBER, roll: a }); }
  };
  /** the thorn itself: as long as he is broad, bark outside, sap in its cracks. A runner still hangs on it, moss and bark flake off it, leaves stay behind on its way */
  const SPUR = { size: 1.9, thick: 1.7, c: BARK, hot: .95, glow: AMBER }, THORN = { body: (p, d, k, roll) => { L.solid('thorn', p.x, p.y, p.z, ...d, { ...SPUR, size: SPUR.size * k, roll }); hooks(p.x, p.y, p.z, d, k, roll); }, spin: 1.5, from: .32,
    tail: [['ink', { w: .30, len: 3.6, some: 1, at: .5, c: TWIG }], ['wind', { w: .52, len: 4.2, some: 1, at: .4, c: CREEPER }], ['dust', { w: .34, len: 2.8, some: .6, at: 1, c: EARTH }]], wake: { kind: 'ink', n: 4, open: .40, w: .095, len: 3.0, some: 1, c: ROOT, at: .30, turn: .5 }, shed: { every: .045, size: .10, c: PITH, thin: 2.4, out: 1.1, up: .8 }, rings: { every: 2.4, r0: .15, r1: .7, sec: .32, g: .45, c: TORN } };
  const HIT = { star: ['ink', { n: 13, len: 2.1, w: .20, sec: .42, low: -.7, some: 1, c: ROOT, out: .40 }], chips: { n: 10, c: PITH, thin: 3.2, size: .34, out: 4, up: 4 }, bits: 4, dust: .8,
    more: (s, p, k) => {
      L.star(p.x, p.y, p.z, 'fire', { n: s.own ? 4 : 6, len: (s.own ? .7 : .95) * k, w: (s.own ? .09 : .40) * k, sec: s.own ? .22 : .32, low: -.6, some: 1, c: SAP, k: .85, out: s.own ? .16 : .08 });
      if (!s.own) L.star(p.x, p.y, p.z, 'dust', { n: 4, len: 1.5 * k, w: .34 * k, sec: .46, low: -.2, some: .8, c: EARTH, from: [-s.dx, -s.dz], out: .2 }); L.chips(p.x, p.y, p.z, { n: Math.round(4 * k), r: .08, out: 2.2, up: 3, size: .10, c: [.62, .34, .10], thin: 1, hot: .9, dir: [-s.dx, -s.dz], fan: 1.5 }); B.spells.shed?.(Math.round(4 * k), p.x, p.y, p.z, 2.6, 2.2, 1.2, .1, .75, .4);
      if (!s.own && s.e.alive && !s.e.isBuilding && s.k >= 1) L.wear(s.e, 'thorn', { n: 3, sec: 1.4, where: 'breast', way: L.side(s.e, s.e.x - s.dx, s.e.y - s.dz), into: true, size: .62, thick: 1.8, c: BARK, hot: .7, glow: AMBER });
      if (s.crit) { const g = L.ground(s.e.x, s.e.y); L.spikes(g.x, g.z, { n: 6, r: s.own ? 1.6 : .8, size: .15, thin: 5, lean: .4, c: BARK, life: 1.1 }); L.dust(g.x, g.y, g.z, { n: 3, r: .4, wide: .8, out: 1.4, up: .3, life: .7 }); }
    } };
  return {
    tone: [[.62, .46, .20], [.62, .46, .20], [.62, .46, .20], [.80, .78, .60]],
    cast: [
      // Bramble Ring: the staff is lifted, rammed into the ground and turned like a key
      ({ u, sec }) => {
        L.charge(u, { sec, down: .6, most: 1, c: AMBER, part: [.25, .25, 1] }); if (u === L.me) { L.later(.10, () => both(.25, 60)); L.later(sec, () => both(.8, 100)); }
        L.later(sec, () => { const [x, z] = foot(u); burst(x, z, 1.1, 1.3); L.gust(x, z, 4.5, .28, 1); });
      },
      // Rootwalk: the staff stands beside him, his palm lies on the ground, and the ground answers
      ({ u, sec }) => { L.charge(u, { sec: sec + .4, down: 2.6, most: .9, c: AMBER, part: [.8, .2, 1] }); if (u === L.me) L.later(sec, () => both(.35, 90)); L.later(sec, () => { const [x, z] = foot(u); burst(x, z, .8, 1.1); }); },
      // Wake the Grove: one stamp. The ground jumps, and cracks run from his hoof to all sides
      ({ u, sec }) => {
        L.charge(u, { sec, down: .8, most: 1, c: AMBER, part: [1, .6, 1] }); if (u === L.me) { L.later(.26, () => both(.7, 90)); L.later(sec, () => both(.4, 140)); }
        L.later(.26, () => { const p = L.body(u, 0, 0, Q), X = p.x, Z = p.z, own = L.own(u); burst(X, Z, 1.4, 1.8); L.gust(X, Z, 6, .35, 1); for (let i = 0; i < 5; i++) { const a = -u.face + 1.571 + (i + .5) * 1.2566 + rnd(-.2, .2), c = Math.cos(a), s = Math.sin(a), n = own ? 1.6 : .7; crack(X + c * n, Z + s * n, X + c * (n + 2.6), Z + s * (n + 2.6), .12, { n: 4, size: .75, life: .55, bits: 1, dust: 0 }); } });
      },
      // White Stag: he crouches, rears up like a stag, and comes down when it leaps
      ({ u, sec }) => {
        L.charge(u, { sec, down: .8, most: 1, c: [1.1, 1.02, .70], part: [1, 1, 1] }); L.gust(u.x, u.y, 6, sec - .02, -1); if (u === L.me) [.2, .35, .5].forEach((k, i) => L.later(.08 + i * .11, () => both(k, 70)));
        L.later(sec, () => { L.gust(u.x, u.y, 7, .4, 1); burst(u.x, u.y, .9, 1.2); }); L.later(.92, () => { if (u.alive && open(u.team, u.x, u.y)) { const [x, z] = foot(u); burst(x, z, 1.0, 1.2); } });
      }],
    zone: {
      bramble({ x, y, r, first, life, team, cx, cy, u }) {
        const l = Math.hypot(cx - x, cy - y) || 1, dx = (cx - x) / l, dy = (cy - y) / l, m = L.me; L.mark(x, y, r, first + .05, team, RING); L.mark(x, y, r, life, team, RING, { fill: false });
        if (u && l > r + 1) { const [ax, az] = foot(u); L.later(0, () => crack(ax, az, x + dx * r, y + dy * r, .15)); } L.play('rootburst', u, x, y, -8); cage(x, y, r, first, life, team, Math.atan2(dy, dx)); if (m && Math.hypot(m.x - x, m.y - y) < r) L.buzz('left', .4, Math.min(390, first * 1000));
      } },
    fx: {
      /** the cage is shut: what stood in it is torn */
      bramble({ x, y, r, a, u }) {
        const sim = L.S.sim, m = L.me, g = L.ground(x, y); L.gust(x, y, r + 2.5, .3, -1); B.spells.shed?.(10, x, g.y + .5, y, r * 1.5, 2.4, 1.7, .05, .45, r);
        for (const e of sim.units) if (e.alive && !e.isBuilding && (!u || e.team !== u.team) && Math.hypot(e.x - x, e.y - y) <= r + .2) { const p = L.body(e, 0, .45, P); if (L.own(e)) { L.chips(p.x, p.y, p.z, { n: 5, r: .5, out: 2, up: 2.5, size: .13, c: PITH, thin: 2.6 }); continue; } L.star(p.x, p.y, p.z, 'ink', { n: 9, len: 1.9, w: .13, sec: .40, low: .1, some: 1, c: ROOT, out: .3 }); L.chips(p.x, p.y, p.z, { n: 7, r: .2, out: 3, up: 4, size: .22, c: PITH, thin: 3 }); const f = B.fp && B.live.get(e.id); if (f) f.jolt?.(rnd(-1, 1), rnd(-1, 1), .2); }
        if (m && Math.hypot(m.x - x, m.y - y) < r + .3) both(a ? .7 : .4, 160);
      },
      /** the ground breaks open and one of his trees climbs out of it. Whoever was there already is filled with sap again */
      sprout({ x, y, a, u }) {
        const pet = L.S.sim.byId(a), old = pet && known.has(pet); if (pet) known.add(pet); if (pet && !old && L.foe(pet.team)) L.mark(x, y, 1.25, 1.1, pet.team, RING, { fill: false, on: pet });
        if (old) { L.charge(pet, { sec: .3, down: .9, most: 1, c: AMBER, part: [1, 1, 1] }); L.during(.6, t => { if (!pet.alive) return false; if (Math.random() < .4) { const p = L.body(pet, 0, rnd(.1, .8), P); L.chips(p.x, p.y, p.z, { n: 1, r: .5, out: .4, up: 1.8, size: .10, c: [.62, .34, .10], thin: 1, hot: 1, life: .8 }); } }); B.spells.shed?.(4, x, B.hAt(x, y) + 2, y, 1.2, 1, 1.6, .05, .4, .8); return; }
        if (u) { const l = Math.hypot(x - u.x, y - u.y) || 1, n = Math.min(l * .5, L.own(u) ? 1.6 : .7); crack(u.x + (x - u.x) / l * n, u.y + (y - u.y) / l * n, x, y, .06, { n: 3, size: .7, life: .5, bits: 1, dust: 0 }); }
        const g = L.ground(x, y).clone(); B.spells.sprout?.(x, y); const m = L.me, f = L.inside && m ? sm(Math.hypot(m.x - x, m.y - y), 2, 6.5) : 1, soil = (wet(x, y) ? [.40, .35, .28] : L.soil(x, y)).map((v, i) => v * .9 + (SOIL[i] - v * .9) * f); burst(x, y, .6 + .4 * f, 1.2 + .7 * f, { n: 3 + Math.round(3 * f), up: 3.2 + 2.4 * f, size: .16 + .14 * f, r: .6, c: soil }); L.slabs(x, y, { n: 3 + Math.round(3 * f), r: .7 + .3 * f, size: .22 + .36 * f, lean: .6 + .5 * f, life: 1.0, sec: .10, c: soil, thick: 1.25 });
        L.later(.50, () => { const p = pet && pet.alive ? L.body(pet, 0, .6, P) : P.set(g.x, g.y + 1.6, g.z); L.chips(p.x, p.y, p.z, { n: 3, r: .6, out: 2.0, up: 1.6, size: .20, c: soil }); L.dust(p.x, p.y - .6, p.z, { n: 1, r: .5, wide: .9, out: 1.2, up: .1, life: .7, thick: .45 }); B.spells.shed?.(5, p.x, p.y + .5, p.z, 1.8, .8, 1.6, .05, .35, .7); });
      },
      grove({ x, y, r, u }) { const g = L.ground(x, y); L.gust(x, y, 7.5, .4, 1); L.dust(g.x, g.y, g.z, { n: 9, r: 1.6, wide: 1.5, out: 5.5, up: .3, life: 1.0 }); if (u && u === L.me) both(.5, 200); },
      /** it strikes with its antlers and touches the ground: dust, splinters of bark, torn earth */
      stag({ x, y, a, b, u }) {
        const sim = L.S.sim, e = sim.byId(a) || sim.corpses.find(c => c.id === a); let d = [0, 1], w = 9; for (const h of herd.values()) { const l = Math.hypot(h.p[0] - x, h.p[2] - y); if (l < w) { w = l; d = h.d; h.hits++; } } const own = e && L.own(e);
        if (e) { L.land({ e, x, y: B.hAt(x, y) + (B.fp ? B.tall(e) * .55 : 1.4), z: y, dx: d[0], dy: -.2, dz: d[1], own, k: 1.45 }, own ? STRUCK : HORNS); const f = B.fp && !own && B.live.get(e.id); if (f) f.jolt?.(d[0], d[1], .34); }
        burst(x - d[0] * (own ? 2.2 : .6), y - d[1] * (own ? 2.2 : .6), 1.2, 1.5, { dir: [-d[0], -d[1]], fan: 1.4 }); B.spells.shed?.(own ? 4 : 7, x, B.hAt(x, y) + (own ? .5 : 1.2), y, 3.4, 3, 1.6, .28, .5); if (b) L.buzz('left', .4, 60); else if (e && e === L.me) both(.8, 150);
      },
      /** its last stroke is done: it falls into leaves and pale splinters */
      stagend({ x, y }) { const g = L.ground(x, y), m = L.me, f = L.inside && m ? sm(Math.hypot(m.x - x, m.y - y), 1.5, 5) : 1; B.spells.shed?.(8 + Math.round(12 * f), x, g.y + .7 + 1.1 * f, y, 2.6, 2.8, 2.4, .25, .5, 1.1); L.chips(g.x, g.y + .5 + .9 * f, g.z, { n: 6 + Math.round(10 * f), r: 1.6 - .7 * f, out: 2.4, up: 3, size: .17 + .09 * f, c: BIRCH.map((v, i) => [.52, .46, .36][i] + (v - [.52, .46, .36][i]) * f), thin: 3 }); L.dust(g.x, g.y, g.z, { n: 5, r: .6, wide: 1.3, out: 2, up: .4, life: 1 }); L.air(g.x, g.y + .3, g.z, 0, 1, 0, { n: 1, r0: .5, r1: 3.2, far: .4, sec: .5, g: .6, c: PALE, flat: true }); } },
    on: {
      /** Rootwalk has begun. Both ends grow as before (spells.js). New: thorns on his own arms, a nest of roots before his own eyes, and a young tree where he wants to go */
      rootwalk(e) {
        const sim = L.S.sim, [, id, x, z, tx, tz, sec] = e, u = sim.byId(id); B.spells.rootwalk?.(sim, id, tx, tz, sec, [u && L.own(u) ? 5 : 9, 4]); if (!u) return; const wait = q => q.chan > 0 && open(q.team, q.x, q.y);
        L.later(.02, () => L.act(u, 'rowan1b', .2)); L.wear(u, 'thorn', { n: 6, sec: sec + .1, where: 'arms', rise: 2.4, size: .5, thick: .7, c: [.38, .28, .18], hot: .4, glow: AMBER, going: wait }); nest(u, x, z, sec); sapling(u, tx, tz, sec); if (u === L.me) for (let i = 0; i < 9; i++) L.later(.1 + i * sec / 9, () => { if (u.chan > 0) both(.10 + .045 * i, 200); });
      } },
    /** gone here, there there: the ground closes over him with a kick of earth. The tree at the other end splits by itself */
    blink({ u, x, y }) { if (!open(u.team, x, y)) return; const near = L.own(u) && Math.hypot(u.x - x, u.y - y) < 2; if (!near) burst(x, y, 1.4, 1.7); B.spells.shed?.(8, x, B.hAt(x, y) + .6, y, 3.4, 2.6, 1.8, .05, .45); },
    shot: { 41: (q, x, y, z, dt) => {
      // the second strike rams the staff into the ground, and the thorn comes up out of the earth before him. Out of one's own real hand it always leaves the head of the staff
      const u = q.src; if (!q.look) { const up = B.fp && u && u.an & 1 && !(L.own(u) && L.S.xr); if (up) { low.set(q, L.now); P.set(x, B.top(x, z), z); L.chips(x, P.y, z, { n: 9, r: .25, out: 1.8, up: 4.2, size: .17 }); L.dust(x, P.y, z, { n: 3, r: .15, wide: .8, out: 1, up: .5, life: .7 }); L.spikes(x, z, { n: 4, r: .5, size: .12, thin: 4.5, lean: .5, c: BARK, life: .55 }); } }
      const t = low.get(q); if (t !== undefined) { const g = B.top(x, z) + .1; y = g + Math.max(0, y - g) * sm((L.now - t + .015) / .15); } L.missile(q, x, y, z, dt, THORN); const s = q.look; if (B.fp) { s.leaf ??= .6; if (s.way > s.leaf) { s.leaf += 1.3; B.spells.shed?.(1, x, y, z, .5, .5, 1.3, .1, 0, .1); } }
    } },
    struck: s => { L.land(s, HIT); if (s.e.isBuilding) L.stay(s, { body: ['thorn', SPUR], small: .9, deep: .32, stay: 1.8 }); },
    stick: s => L.stay(s, { body: ['thorn', SPUR], small: .9, deep: .32, stay: 2.6 }),
    /** the sap rises in the head of the staff while he draws back. At the second strike its foot hits the ground */
    swing: ({ u, sec, own }) => {
      L.charge(u, { sec, down: .30, most: 1, c: AMBER, part: [0, .15, 1] });
      if (B.fp && u.an & 1 && !(own && L.S.xr)) L.later(sec, () => { const p = L.body(u, 0, 0, P), X = p.x + Math.sin(u.face) * .75, Z = p.z + Math.cos(u.face) * .75, g = L.ground(X, Z); L.dust(g.x, g.y, g.z, { n: 4, r: .2, wide: .8, out: 1.8, up: .25, life: .7 }); L.chips(g.x, g.y, g.z, { n: 6, r: .2, out: 2, up: 2.6, size: .12 }); B.mark(g, .9, .5, 10, [.16, .11, .07, .6]); });
    },
    frame(dt, sim) {
      // the white stag: earth flies from under its hooves when it leaps, and torn air and pale threads stay behind it. More of them with every stroke
      const run = B.spells.run; for (const id of herd.keys()) if (!sim.stags.some(g => g.id === id)) herd.delete(id);
      if (run) for (const g of sim.stags) {
        const s = run.get(g.id), p = s && s.at; if (!p || s.see < .3) continue; let h = herd.get(g.id); if (!h) { const y = s.yaw || 0; herd.set(g.id, h = { p: p.slice(), d: [Math.sin(y), Math.cos(y)], up: false, way: 0, t: -9, hits: 0, seed: Math.random() }); form(p, y); continue; }
        const x = p[0] - h.p[0], y = p[1] - h.p[1], z = p[2] - h.p[2], l = Math.hypot(x, y, z), f = Math.hypot(x, z), air = g.k > 0 && !(g.wait > 0); if (f > .05) h.d = [x / f, z / f]; const [dx, dz] = h.d;
        if (air && !h.up) { h.way = h.leaf = 0; const X = p[0] - dx * 1.2, Z = p[2] - dz * 1.2; if (!(L.own(g.src) && Math.hypot(X - B.eye.x, Z - B.eye.z) < 2)) burst(X, Z, 1.2, 1.4, { n: 12, dir: [-dx, -dz], fan: .7, out: 5.5, up: 4.6, size: .24 }); L.gust(X, Z, 4, .25, 1); } if (air || l > .1) h.t = L.now; h.up = air; h.way += l; h.p = p.slice(); const q = 1 - (L.now - h.t) / .22; if (q <= 0 || l < .02 || h.way < .8) continue;
        const u = [-x / l, -y / l, -z / l], n = Math.min(9 + h.hits * .5, h.way), big = B.fp ? 1 : 1.3, m = (o, up) => [p[0] - dz * o, p[1] + up, p[2] + dx * o]; L.band('wind', ...m(0, .1), ...u, { w: (1.0 + .05 * h.hits) * big, len: n, some: .8 * q, seed: h.seed, c: PALE }); L.band('dust', ...m(0, -.9), u[0], u[1] + .06, u[2], { w: .75 * big, len: n * .75, some: .8 * q, seed: h.seed + .4, c: [.56, .50, .38] });
        if (h.way > (h.leaf || 0)) { h.leaf = h.way + .9; B.spells.shed?.(2, p[0], p[1] + .3, p[2], 1.6, 1.2, 1.5, .30, .62, .9); const g = L.ground(p[0], p[2], Q); L.dust(g.x, g.y, g.z, { n: 1, r: .3, wide: 1.1, out: 1, up: .4, life: .8, thick: .6 }); }
      }
      // the next one grows out of the head of the staff like the point of a spear, and the sap below it brightens as it ripens
      if (B.fp) L.next(ME, (u, g, p, d, own) => { L.hand(u, 'R', P); const x = p.x - P.x, y = p.y - P.y, z = p.z - P.z, l = Math.hypot(x, y, z) || 1, n = .66 * g, o = n * .42 - .10; L.solid('thorn', p.x + x / l * o, p.y + y / l * o, p.z + z / l * o, x, y, z, { size: n, thick: 1.05, c: BARK, hot: .4 + .5 * g, glow: AMBER, roll: .6 }); B.glow(p.x - x / l * .18, p.y - y / l * .18, p.z - z / l * .18, own ? .2 : .3, [AMBER[0], AMBER[1], AMBER[2], .30 * g]); }, { at: 'tip', late: .22, sec: .42 });
    },
    clear() { herd.clear(); },
  };
};
