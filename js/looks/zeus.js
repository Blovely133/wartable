// How the powers of Zeus look (a trial of the frame, not a finished look). L: the tools (kit.js).
const BLUE = [.24, .50, 1.10], HOT = [.55, .85, 1.7];
/** on a flat screen: he draws the bolt up beside his head and flings it out */
export const hands = [{ at: .30, k: [[.14, [.44, -.02, -.36], [.20, .55, .80], [-.20, -.16, -.62], [.5, .6, -.6]], [.22, [.42, .10, -.26], [.10, .20, .97], [-.16, -.14, -.66], [.5, .6, -.6]], [.30, [.12, -.08, -.80], [-.05, .10, -.99], [-.34, -.36, -.42], [.4, .4, -.8]], [.52, [.11, -.10, -.76], [-.05, .20, -.97], [-.34, -.36, -.40], [.4, .4, -.8]], [.98]] }];
export const look = L => {
  /** one that falls on you comes down in front of you: there you see it, and it is not in your eyes */
  const front = (p, u) => { if (u && L.own(u)) { p.x += Math.sin(u.face) * 1.7; p.z += Math.cos(u.face) * 1.7; p.y = L.board.top(p.x, p.z); } return p; };
  const falls = [], fall = (p, sec, by, near) => { while (falls.length && L.now - falls[0].t > 1) falls.shift(); falls.push({ by, t: L.now, s: L.leader(p.x, L.board.top(p.x, p.z), p.z, { sec, h: L.board.fp ? 32 : 13, c: BLUE, w: near ? .018 : .04, g: near ? .7 : 1 }) }); };          // threads on their way down, each waiting for its stroke
  return {
    clear() { falls.length = 0; }, tone: [HOT, HOT, HOT, HOT],
    cast: [({ u, sec }) => { L.charge(u, { sec, down: .45, c: HOT, part: [.25, 1, 1] }); L.gather(u, { sec, c: HOT, n: 10, r: .9 }); L.sweep(u, { sec: sec + .1, c: HOT }); if (u === L.me) L.buzz('right', .4, sec * 1000); },
      ({ u, sec, at, ax, ay }) => { L.charge(u, { sec, down: .6, c: HOT, part: [.2, 1, 1] }); L.gather(u, { sec, c: HOT, n: 10, r: .9 }); const p = front(at ? L.body(at, 0, 0) : L.ground(ax, ay), at); if (L.board.inView(p, 4)) fall(p, sec + .22, u.id, at && L.own(at)); }],
    on: {
      // one jump of his chain: from whom, to whom, and how long the light is on its way. The rules hurt them in the moment it arrives
      arc([, , i, from, to, fx, fy, tx, ty, sec, by, mine]) { const go = () => {          // the first one leaves his hand: where it is in this picture
        const sim = L.S.sim, a = sim.byId(from), t = sim.byId(to), own = !i && a && L.own(a), A = !i && a ? L.hand(a, 'tip') : a ? L.body(a) : L.ground(fx, fy).setY(L.board.hAt(fx, fy) + 1.4), B = t ? L.body(t, sec) : L.ground(tx, ty).setY(L.board.hAt(tx, ty) + 1.4); if (!L.board.inView(B, 2)) return;
        L.run(A, B, { sec, own, c: BLUE, wild: .12, forks: i ? 2 : 1, g: 1 - i * .04 }); if (mine && !i) L.buzz('right', .7, 90);
        L.later(sec, () => { const hit = t && L.own(t), y = L.board.hAt(B.x, B.z); if (!hit) L.board.bolts.pool(B.x, y, B.z, L.now, .5, 2, 1.1, .5); L.light(B.x, B.y, B.z, { r: 4.5, c: HOT, hold: .1 }); if (t && t.alive) L.crawl(t); L.chips(B.x, B.y, B.z, { n: hit ? 3 : 6, r: .2, out: 2.6, up: 3, size: .07, c: [.7, .85, 1.2], thin: 3, hot: 2.4, life: .7 }); if (t === L.me) { L.buzz('right', .8, 110); L.buzz('left', .8, 110); } });
      }; i ? go() : L.later(0, go); } },
    zone: { thunderbolt({ x, y, first, on, mine, u }) { const p = L.ground(x, y); if (!L.board.inView(p, 4)) return; if (!u || !falls.some(f => f.by === u.id && L.now - f.t < 1)) fall(front(p.clone(), on), first, u ? u.id : -1, on && L.own(on)); L.board.mark(p, 1.7, first + .06, 2, [.45, .8, 1.4, .9], on ? on.id : -1); } },
    fx: { thunderbolt({ x, y, u }) {
      const k = falls.findIndex(f => L.now - f.t < 1 && (!u || f.by === u.id)), f = k < 0 ? null : falls.splice(k, 1)[0], me = L.me, hit = me && Math.hypot(me.x - x, me.y - y) < .3, p = front(L.ground(x, y), hit ? me : null); if (!L.board.inView(p, 4)) return;
      (f ? f.s : L.leader(p.x, p.y, p.z, { sec: .01, h: L.board.fp ? 32 : 13, c: BLUE, g: 0 })).hit(p.x, p.y, p.z, { g: hit ? .7 : 1 }); L.board.bolts.web(p.x, p.z, 2.4, 7, L.now + .02, .08, 1.2, .035, .8); L.board.bolts.pool(p.x, p.y, p.z, L.now, .5, 4.2, 2.6, hit ? .3 : .8); L.light(p.x, p.y + 1.6, p.z, { r: 7, c: HOT, hold: .1 }); const who = L.S.sim.heroes.find(h => h.alive && Math.hypot(h.x - x, h.y - y) < .3); if (who) L.crawl(who, { sec: .55, n: 3 }); L.chips(p.x, p.y, p.z, { n: 18, r: .5, out: 3.6, up: 6.5, size: .17, life: 1.7 }); L.chips(p.x, p.y, p.z, { n: 8, r: .3, out: 4, up: 5, size: .06, c: [.7, .85, 1.2], thin: 4, hot: 2.4, life: .8 }); L.dust(p.x, p.y, p.z, { n: 8, r: .5, wide: 1.2, out: 3, life: 1.2 }); L.air(p.x, p.y + .12, p.z, 0, 1, 0, { n: 1, r0: .3, r1: 3.4, far: .1, sec: .45, g: .8, c: [.55, .75, 1.1] }); L.feel(x, y, 180, hit ? 1 : .5);
      for (let i = 0; i < 3; i++) L.board.mark(L.ground(p.x + (Math.random() - .5) * i, p.z + (Math.random() - .5) * i), 2.1 - i * .5, 8 - i, 8, [.01, .01, .02, .8]);
    } },
  };
};
