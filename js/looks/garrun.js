// How the powers of Garrun look (a trial of stones and of the hook for missiles, not a finished look). L: the tools (kit.js).
export const look = L => ({
  // his wave: the ground breaks open where it passes, on both sides of the way it takes
  shot: { 20(q, x, y, z, dt) {
    q.gone = (q.gone || 0) + dt; const d = Math.hypot(q.dx, q.dy) || 1, X = q.dx / d, Z = q.dy / d; while (q.gone > .028) { q.gone -= .028; const s = (Math.random() - .5) * 2 * q.r, a = x - Z * s, b = z + X * s, k = 1 - Math.abs(s) / q.r * .45; L.spikes(a, b, { n: 1, r: .1, size: .85 * k, thin: 1.5, lean: .5, life: .9 }); if (Math.random() < .7) L.chips(a, L.board.hAt(a, b), b, { n: 2, out: 2.6, up: 5.5, size: .13, dir: [X, Z], fan: 1.4, life: 1.1 }); if (Math.random() < .35) L.dust(a, L.board.hAt(a, b), b, { n: 1, r: .1, wide: 1.5, out: 1.2, life: .9, tall: .6 }); }
  } },
});
