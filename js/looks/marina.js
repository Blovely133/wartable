// How the powers of Marina look (a trial of a bubble that covers nobody's view, not a finished look). L: the tools (kit.js).
export const look = L => ({
  fx: { song({ x, y, r, u }) {
    const p = L.ground(x, y); if (!L.board.inView(p, r)) return;
    L.shell(p.x, p.y + .2, p.z, { r0: .6, r1: r, sec: .6, life: 1.25, down: .6, tall: .62 }); L.air(p.x, p.y + .4, p.z, 0, 1, 0, { n: 2, gap: .34, r0: .5, r1: r, far: .1, sec: .8, g: .6, c: [.55, .88, 1] });
    if (u) for (const e of L.S.sim.near(x, y, r)) if (e.team !== u.team && !e.isBuilding) L.drip(e, { sec: 2 });
  } },
});
