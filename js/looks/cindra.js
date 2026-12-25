// How the powers of Cindra look (a trial of fire that stands and of somebody who burns, not a finished look). L: the tools (kit.js).
export const look = L => ({
  fx: { fireball({ x, y, r, u }) {
    const p = L.ground(x, y), hot = [1.6, .55, .14]; if (!L.board.inView(p, r)) return;
    L.shell(p.x, p.y + .6, p.z, { r0: .4, r1: r * .95, sec: .22, life: .45, down: .32, c: hot }); L.flames(p.x, p.y, p.z, { n: 7, r: r * .45, w: .46, h: 1.3, life: 1 }); L.light(p.x, p.y + 1, p.z, { r: 5.5, c: hot, hold: .05, life: .6 });
    L.chips(p.x, p.y + .3, p.z, { n: 14, out: 5, up: 6, size: .07, c: [1, .36, .08], hot: 2.4, thin: 2.2, life: 1.1 }); L.chips(p.x, p.y, p.z, { n: 10, r: .8, out: 3, up: 4.5, size: .13 }); L.dust(p.x, p.y + .2, p.z, { n: 4, r: .6, wide: 1.1, out: 2.2, up: .9, life: 1.3, c: [.34, .30, .27], thick: .4 }); L.board.mark(p, r * .42, 7, 8, [.01, .01, .01, .6]);
    if (u) for (const e of L.S.sim.near(x, y, r)) if (e.team !== u.team && !e.isBuilding) L.burn(e, { sec: 1.2 });
  } },
});
