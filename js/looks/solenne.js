// How the powers of Solenne look (a trial of the rings of air, not a finished look). L: the tools (kit.js).
export const look = L => ({
  tone: [, , [1.5, .45, .85]],
  cast: [, , ({ u, sec }) => { L.charge(u, { sec, down: .5, c: [1.5, .45, .85], part: [1, 1, .6] }); L.gather(u, { sec, c: [1.4, .5, .85], n: 12, r: 1, at: 'mouth' }); }],
  fx: { scream({ x, y, r, u }) {
    const p = L.ground(x, y), m = u ? L.hand(u, 'mouth') : p.clone().setY(p.y + 2), own = u && L.own(u), s = u ? Math.sin(u.face) : 0, c = u ? Math.cos(u.face) : 1; if (!L.board.inView(p, r)) return;
    L.air(p.x, p.y + .5, p.z, 0, 1, 0, { n: 3, gap: .09, r0: .5, r1: r, far: .1, sec: .60, g: own ? .6 : .85, c: [.95, .78, .82] }); L.air(m.x, m.y, m.z, s, -.02, c, { n: 5, gap: .07, r0: own ? 1.2 : .14, r1: own ? 1.5 : 2.3, far: r, sec: .62, g: own ? .75 : 1.25, flat: own, c: [1, .84, .92] });
    L.dust(p.x, p.y, p.z, { n: 16, r: 1.1, wide: 1.5, out: r * 1.5, life: 1.0, thick: .5, tall: .45 }); L.chips(p.x, p.y, p.z, { n: 26, r: r * .7, out: 2.5, up: 2.6, size: .10, life: 1.2 }); if (u === L.me) { L.buzz('right', .9, 260); L.buzz('left', .9, 260); }
  } },
});
