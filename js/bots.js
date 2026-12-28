// Team strategy plus individual decisions for the computer-controlled heroes.
import { K, HEROES, DO, SLAM, DASH, RUSH, FIST, CLAP, WINDS, wants, CLOCK, WALL } from './data.js';
import { O, HOME, dist, clamp } from './sim.js';
import * as Ab from './abilities.js';
import * as Roam from './roam.js';
export const power = u => (u.level + 3) * (.25 + .75 * u.hpf) * (1 + u.worth / 9000);
const R = HEROES.map(h => h.ps > 0);
/** how much of an ability's number a bot expects to land on somebody when it weighs up a fight: .7 unless it stands here. Shields, blinks and songs hurt nobody, a beam counts by the second */
const PUNCH = { 3: [.2, .2, .2, .2], 4: [1, 0, .7, 1.1], 5: [.7, 0, .7, .7], 7: [.7, .7, 0, .7], 8: [.7, 1.5, .4, 1.3], 9: [.7, 3, 0, .7], 10: [.8, 0, .3, 0], 11: [1, 0, 45, .5], 12: [1.1, .8, 1, 9] };
/** the next thing on their list as soon as they can pay for it. Into a full bag it goes for the cheapest one, see Sim.swap */
export function shop(sim, u) { let i; while ((i = wants(u)) >= 0 && sim.buy(u, i)); }
/** With the frog at somebody who is just out of reach: to finish them, or, for whoever shatters the ground around him, into the middle of two or more. Blades land beside them, throwers at three quarters of their throw */
function hop(sim, u, t, foes, kill) {
  if (!u.does.has('frog') || sim.frogNo(u)) return false; const d = dist(u, t), near = R[u.hero] ? u.rng * .75 : 1.8; if (d < near + 3.5 || d > near + DO.frog.far) return false;
  if (!kill && !(u.hero === 0 && u.hpf > .5 && Ab.ready(u, 3) && foes.filter(e => dist(e, t) < 5.5).length > 1)) return false; const k = (d - near) / d; return sim.jump(u, u.x + (t.x - u.x) * k, u.y + (t.y - u.y) * k);
}
export function front(sim, team, lane) { let f = 0; for (const u of sim.units) if (u.team === team && u.lane === lane && u.alive && u.isCreep) f = Math.max(f, u.prog); for (const b of sim.builds) if (b.team === team && b.lane === lane && b.alive && b.kind === K.TOWER) f = Math.max(f, sim.laneProg(lane, team, b.x, b.y) - 1); return Math.max(f, 34); }
/** how much a building of theirs is worth to whoever has just won a fight */
const PRIZE = { [K.TOWER]: 1, [K.RAX]: 1.5, [K.CORE]: 9 };
/** A won fight: at least two more of ours stand than of theirs. Together they take the nearest thing they can have before the others are back: the next building, or Old Fenmaw. null: nobody has won anything, or there is nothing they would manage in time */
function spoils(sim, t, theirs) {
  const up = sim.heroes.filter(h => h.alive && h.team === t && !h.retreat && h.hpf > .35), edge = up.length - theirs; if (edge < 2) return null; const gone = sim.heroes.filter(h => !h.alive && h.team !== t).map(h => h.respawn).sort((a, b) => a - b), hold = gone[Math.min(gone.length, edge - 1) - 1] || 0;
  const way = p => up.reduce((a, h) => a + dist(h, p), 0) / up.length, blows = e => up.reduce((a, h) => a + h.dmg / h.attackTime(), 0) * .85 / (1 + .06 * e.armor), was = sim.plan[t].goal; let best = null, bs = 0;
  for (const b of sim.builds) if (b.alive && !b.invuln && PRIZE[b.kind] && b.team !== t) { const need = Math.max(0, way(b) - 8) / 5.7 + b.hp / blows(b) / WALL[K.HERO] / (b.tier > 1 && !sim.creepsNear(b.x, b.y, t, 22) ? .4 : 1), s = PRIZE[b.kind] * (b.tier > 1 ? 1.2 : 1) * (b === was ? 1.4 : 1) / (need + 5); if (need < hold + dist(b, HOME[1 - t]) / 6 && s > bs) { bs = s; best = b; } }
  if (sim.boss && sim.time > CLOCK.hunt && up.length > 2) { const b = sim.boss, need = Math.max(0, way(b) - 4) / 5.7 + b.hp / blows(b), s = 1.6 * (b === was ? 1.4 : 1) / (need + 5); if (need < hold + 8 && s > bs) best = b; } return best;
}
/** the road that leads to a building of theirs: its own, or behind the barracks the one where we have come furthest */
function roadTo(sim, t, b) { if (b.lane >= 0) return b.lane; let best = 1, bs = -1; for (let l = 0; l < 3; l++) { const s = front(sim, t, l) / sim.laneLen[l].at(-1) + (sim.raxDown[1 - t][l] ? .3 : 0); if (s > bs) { bs = s; best = l; } } return best; }
export function strategy(sim) {
  for (let t = 0; t < 2; t++) {
    Roam.look(sim, t); let mine = 0, theirs = 0; for (const h of sim.heroes) if (h.alive) h.team === t ? mine++ : theirs++; let best = 1, bs = -1, danger = -1, dv = 0;
    for (let l = 0; l < 3; l++) {
      const L = sim.laneLen[l].at(-1), f = front(sim, t, l) / L, e = front(sim, 1 - t, l) / L; let foes = 0; for (const h of sim.heroes) if (h.alive && h.team !== t && sim.seen(h, t) && sim.laneProg(l, 1 - t, h.x, h.y) > L * .55 && dist(h, sim.laneAt(l, sim.laneProg(l, 0, h.x, h.y))) < 14) foes++;
      const s = f + (sim.raxDown[1 - t][l] ? -.1 : .12) + (l === 1 ? .05 : 0); if (s > bs) { bs = s; best = l; } if (e > .62 && e + foes * .1 > dv) { dv = e + foes * .1; danger = l; }
    }
    if (!Roam.siege(sim, t)) danger = -1; const p = sim.plan[t], siege = sim.builds.some(b => b.alive && b.team === t && b.tier > 2 && sim.time - b.lastHurt < 5), won = sim.time > CLOCK.spoils ? spoils(sim, t, theirs) : null, prize = siege && won && won.kind !== K.CORE ? null : won; p.goal = prize || (!siege && mine > theirs && p.goal && p.goal.alive && !p.goal.invuln && p.goal.hpf < .7 ? p.goal : null);
    if (p.goal) { p.mode = p.goal === sim.boss ? 'boss' : 'push'; if (p.mode === 'push') p.lane = roadTo(sim, t, p.goal); } else if (sim.time < CLOCK.lane) p.mode = 'lane'; else if (danger >= 0 && dv > .8) { p.mode = 'defend'; p.lane = danger; } else if (sim.boss && sim.time > CLOCK.hunt && mine >= 4 && theirs <= 3) p.mode = 'boss';
    else if (mine > theirs || sim.time > CLOCK.push && mine >= theirs || sim.time > CLOCK.all) { if (p.mode !== 'push' || bs > front(sim, t, p.lane) / sim.laneLen[p.lane].at(-1) + .25) p.lane = best; p.mode = 'push'; } else p.mode = 'lane';
    Roam.plan(sim, t); const now = p.mode === 'lane' ? '' : p.mode + p.lane + (p.goal ? p.goal.id : ''), held = now === p.now, at = p.at ?? -99; p.now = now; if (!now) p.told = '';
    if (t === sim.me && now !== p.told && now && (held && sim.time - at > 8 || p.mode === 'defend' || p.goal && p.goal.kind === K.CORE)) { const n = ['left', 'middle', 'right'][t ? 2 - p.lane : p.lane] + ' road', g = p.goal; p.told = now; const words = { push: g ? 'Fight won! Take the ' + (g.kind === K.CORE ? 'Heart' : g.kind === K.RAX ? 'barracks on the ' + n : g.tier > 3 ? 'tower at their Heart' : ['', 'first', 'second', 'third'][g.tier] + ' tower on the ' + n) : 'Your team is pushing the ' + n, defend: `Defend the ${n}!`, boss: 'Your team is hunting Old Fenmaw' }[p.mode]; if (words !== p.words || sim.time - at > 20) { p.words = words; p.at = sim.time; sim.ev('plan', words); } }
  }
}
function go(sim, u, x, y) { if (u.order === O.MOVE && Math.hypot(u.ox - x, u.oy - y) < 1.2) return; if (u.order !== O.MOVE && Math.hypot(u.x - x, u.y - y) < .8) return; sim.setMove(u, x, y); }
const toward = (sim, u, p, d) => { const l = Math.max(.01, dist(u, p)); go(sim, u, u.x + (p.x - u.x) / l * d, u.y + (p.y - u.y) / l * d); };
const away = (sim, u, p, d) => toward(sim, u, p, -d);
const hit = (u, t) => { if (u.order === O.ATTACK && u.target === t) return; u.order = O.ATTACK; u.target = t; u.path = null; };
function lead(sim, u, t, speed, extra = 0) { const tt = dist(u, t) / speed + .16 + extra, e = (u.team === 1 ? [2.6, 1.3, .5][sim.diff] : 1.3) * (t.stun > .3 || t.root > .3 ? .4 : 1); return { x: t.x + t.vx * tt * .85 + sim.rr(-e, e), y: t.y + t.vy * tt * .85 + sim.rr(-e, e), ahead: t }; }
const cast = (sim, u, s, p, t = null) => { if (!Ab.ready(u, s)) return false; const w = p.ahead ? ((Ab.info(u, s).point ?? .16) - .16) * .85 : 0; return Ab.request(sim, u, s, w ? p.x + p.ahead.vx * w : p.x, w ? p.y + p.ahead.vy * w : p.y, t) === ''; };          // lead() allows for .16 s until it leaves the hand. A power that takes longer is aimed further ahead
/** how far their jump goes by now */
const reach = u => Ab.info(u, DASH[u.hero]).range;
/** the place k paces from u, straight away from p */
const off = (u, p, k) => { const d = dist(u, p) || .01; return { x: u.x + (u.x - p.x) / d * k, y: u.y + (u.y - p.y) / d * k }; };
/** along the ground through t, unless a wood or a wall stands before them */
function charge(sim, u, t) { const v = RUSH[u.hero], p = lead(sim, u, t, v), d = dist(u, p) || .01; return Ab.run(sim, u, (p.x - u.x) / d, (p.y - u.y) / d, d, v).d > d - 2 && cast(sim, u, DASH[u.hero], p, t); }
/** nobody else of theirs stands on the line to t, or a rope thrown at t would bring home a creep */
const clear = (sim, u, t, w) => { const d = dist(u, t), x = (t.x - u.x) / d, y = (t.y - u.y) / d; for (const e of sim.near(u.x + x * d / 2, u.y + y * d / 2, d / 2)) { if (e.team === u.team || e === t || e.isBuilding) continue; const k = (e.x - u.x) * x + (e.y - u.y) * y; if (k > 0 && k < d && Math.abs((e.y - u.y) * x - (e.x - u.x) * y) < w + e.radius) return false; } return true; };
/** Gigi holds her ending back until somebody beside her is about to meet theirs. A friend already held needs no second one */
function rewrite(sim, u, foes) { if (u.hero !== 10 || !foes.length || !Ab.ready(u, 3)) return false; let n = 0; for (const h of sim.heroes) if (h.alive && h.team === u.team && dist(h, u) < 9.5 && h.graceT <= 0 && h.hpf < .36 && sim.time - h.lastHurtHero < 1.5) n += h.hpf < .22 || h === u ? 2 : 1; return n > 1 && cast(sim, u, 3, u); }
/** Zeus leaps roughly towards p, round whatever is in the way: the first few angles, whichever has room */
function leap(sim, u, p) { if (!Ab.ready(u, 2)) return false; const a = Math.atan2(p.y - u.y, p.x - u.x), L = dist(u, p); let best = null, bd = 2.9; for (const q of [0, .6, -.6, 1.2, -1.2]) { const s = Ab.leapSpot(sim, u, u.x + Math.cos(a + q) * L, u.y + Math.sin(a + q) * L), d = dist(u, s) - Math.abs(q) * 1.5; if (d > bd) { bd = d; best = s; } } return !!best && cast(sim, u, 2, best); }
/** Sky Chain on a wave: starts on the weakest creep in reach, once it would finish that one */
function spark(sim, u) { const k = Ab.val(u, 0) * (1 + u.spell); let c = null; for (const e of sim.near(u.x, u.y, 11)) if (e.isCreep && e.team !== u.team && sim.canHit(u, e) && (!c || e.hp < c.hp)) c = e; return !!c && c.hp < k * (1 - c.mres) && cast(sim, u, 0, c, c); }
/** The storm reaches everyone, so it waits for somebody it would finish, or for a fight that has already hurt most of them. He only counts those his team can see. */
function storm(sim, u) {
  if (u.hero !== 7 || !Ab.ready(u, 3)) return false; const k = Ab.val(u, 3) * (1 + u.spell); let kill = 0, hurt = 0;
  for (const e of sim.heroes) { if (!e.alive || e.team === u.team || !sim.seen(e, u.team)) continue; if (e.hp + e.shield < k * (1 - e.mres) * .92) kill++; else if (e.hpf < .6 && sim.time - e.lastHurtHero < 3) hurt++; }
  return (kill > 0 || hurt > 2) && sim.rnd() > (u.team === 1 ? [.93, .5, .2][sim.diff] : .5) && cast(sim, u, 3, u);
}
/** Rowan's stag finds its own way. All it needs is enough to leap at: two heroes in sight and a few creeps, or most of the other side */
function loose(sim, u) { if (u.hero !== 11 || !Ab.ready(u, 3) || u.mp < u.maxmp * .45) return false; let h = 0, n = 0; for (const e of sim.units) if (e.alive && e.team === 1 - u.team && !e.isBuilding && sim.canHit(u, e)) { n++; if (e.kind === K.HERO) h++; } return (h > 2 || h > 1 && n > 6) && sim.rnd() > (u.team === 1 ? [.93, .5, .2][sim.diff] : .5) && cast(sim, u, 3, u); }
/** Where the roots should bring him: behind a friend who fights far away and could use him, or else to the front of the road he belongs on. null: he is fine where he is. Against beginners he does not come to other people's fights */
function calling(sim, u, foes) {
  if (u.hero !== 11 || !Ab.ready(u, 1) || foes.length || sim.time - u.lastHurt < 2) return null;
  if (u.team === 0 || sim.diff) for (const a of sim.heroes) { if (a === u || !a.alive || a.team !== u.team || dist(a, u) < 28 || a.hpf < .35 || sim.time - a.lastHurtHero > 2) continue; let us = 1, them = 0; for (const h of sim.heroes) if (h.alive && dist(h, a) < 13) { if (h.team === u.team) us++; else if (sim.seen(h, u.team)) them++; } if (them && us >= them) return homeward(a, 4); }
  const p = sim.plan[u.team], l = p.mode === 'lane' ? u.blane : p.lane; if (p.mode === 'boss') return null; const at = sim.lanePos(l, u.team, Math.max(10, front(sim, u.team, l) - 7)); return dist(at, u) > 34 ? at : null;
}
/** has e anything to cast right now? */
const loaded = e => [0, 1, 2, 3].some(s => Ab.ready(e, s));
/** a living tower of theirs that would see somebody at p, unless creeps of team keep it busy */
const eye = (sim, p, team) => sim.builds.find(b => b.alive && b.team !== team && (b.kind === K.TOWER || b.kind === K.FOUNTAIN) && dist(b, p) < Ab.NIGHT.see + .5 && !sim.creepsNear(b.x, b.y, team, b.rng));
/** Whom Sable goes for: the weak and the lonely first, those near friends of Sable's rather than those among their own, and nobody a tower watches over unless it will be quick. How well it promises to go is left in u.hope: 1 is about even */
function prey(sim, u, foes, pals) {
  let best = null; u.hope = -9; for (const e of foes) {
    const cut = 1 - .06 * e.armor / (1 + .06 * e.armor), blow = u.dmg * (u.ranks[1] > 0 ? 1 + Ab.val(u, 1) : 1) * cut; let burst = blow * 3.5; if (Ab.ready(u, 0)) burst += blow + Ab.val(u, 0) * (1 - e.mres); if (Ab.ready(u, 2)) burst += Ab.val(u, 2) * (1 - e.mres); if (Ab.ready(u, 3)) burst += (Ab.val(u, 3) + Ab.val(u, 3, 'v2') * e.maxhp * .6) * (1 - e.mres);
    let w = burst / (e.hp + e.shield) - dist(e, u) * .02; for (const h of foes) if (h !== e && dist(h, e) < 8) w -= .3; for (const h of pals) if (h !== u && dist(h, e) < 9) w += .3; if (dist(e, HOME[e.team]) < 14 || e.graceT > 0) w -= 9; else if (eye(sim, e, u.team)) w -= .9;
    if (w > u.hope) { u.hope = w; best = e; }
  } return best;
}
/** Sable's hunt. They wait for the cloak, walk round to somebody's back and begin there, or step across the last few paces. Returns whether that is what they are about */
function stalk(sim, u, foes, pals, hpf) {
  if (u.hero !== 4 || !foes.length || u.team === 1 && sim.diff === 0 && (sim.time / 15 + u.slot | 0) % 3) return false; const t = prey(sim, u, foes, pals), hid = Ab.unseen(u); if (!t || u.hope < (hid ? .75 : .95) || hpf < .4 || u.hope < 1.6 && Roam.strong(sim, u, pals.reduce((a, h) => a + power(h), 0))) return false; const d = dist(u, t);
  if (!hid) { const wait = Ab.closing(sim, u) - u.quiet; if (d < 5.5 || wait > 2.6 || u.bare || foes.some(e => e.target === u && dist(e, u) < e.rng + 2)) return false; if (d < 9) away(sim, u, t, 3); else if (u.order !== O.IDLE) { u.order = O.IDLE; u.target = null; } return true; }
  const r = t.radius + 1.3, back = { x: t.x - Math.sin(t.face) * r, y: t.y - Math.cos(t.face) * r }; if (d < u.rng + t.radius && Ab.behind(u, t)) { hit(u, t); return true; } if (d < reach(u) * .45 && cast(sim, u, 0, t, t)) return true;
  if (d < 2.2 && dist(u, back) < 1) hit(u, t); else go(sim, u, back.x + t.vx * .25, back.y + t.vy * .25); return true;
}
/** Is this the moment for the smoke? With two inside who still have something to cast, or with the one at the end of your knives, so that you vanish in it as well */
const choke = (sim, u, t, foes) => { const r = Ab.info(u, 2).r - .8; return foes.filter(e => dist(e, u) < r && loaded(e)).length > 1 || dist(u, t) < 4 && (loaded(t) && t.hpf > .3 || u.hpf < .5); };
/** Old Fenmaw has lifted his fists: whoever minds the ring walks out of it and stays out until they have come down. The easy ones seldom do */
function duck(sim, u) {
  const b = sim.boss, d = b && b.slam > 0 ? dist(u, b) : 99, r = SLAM.r + .5; if (d > r + 3 || d > r && sim.inRange(u, b)) return false;
  if (Math.abs(u.duck) !== b.sn) u.duck = sim.rnd() < (u.team === 1 ? [.12, .5, .8][sim.diff] : .5) ? b.sn : -b.sn;
  if (u.duck < 0) return false; if (u.chan <= 0) go(sim, u, b.x + (u.x - b.x) / Math.max(.01, d) * r, b.y + (u.y - b.y) / Math.max(.01, d) * r); return true;
}
/** Between two great hands, or before a whirlwind: whoever minds such things walks out of there if there is time, and the clever ones use what carries them off. Whom the wind has just dropped it cannot lift again so soon, so they fight on. The easy ones seldom mind */
function dodge(sim, u) {
  let z = null, need = 0; for (const q of sim.zones) if (q.eff === 'clap' && !q.dead && q.src.team !== u.team && dist(q, u) < q.r + u.radius) { z = q; need = (q.r + u.radius - dist(q, u)) / u.speed() - q.next; } if (!z && u.calm <= sim.time) for (const h of sim.heroes) if (h.storm && h.team !== u.team && dist(h.storm, u) < 5.5) { z = h.storm; need = 3.6 - dist(z, u); }
  if (!z) return false; if (u.wary !== z) { u.wary = z; u.wit = sim.rnd() / (u.team === 1 ? [.12, .5, .8][sim.diff] : .5); } if (u.wit > 1) return false; const d = dist(z, u) || .01, k = DASH[u.hero], p = { x: u.x + (u.x - z.x) / d * 11, y: u.y + (u.y - z.y) / d * 11 };
  if (need > 0) { if (u.wit < .5 && k >= 0 && k !== 0 && u.hero !== 11 && (u.hero === 7 ? leap(sim, u, p) : u.hero === 12 ? flow(sim, u, p) : cast(sim, u, k, p))) return true; if (z.eff) return false; } if (u.chan <= 0) away(sim, u, z, z.eff ? z.r + 1.2 - d : 7); return true;
}
/** Along the ground roughly towards p: the first few ways, whichever has room and nobody of theirs in it. The wave always goes its whole way and would only bring them along; everybody else goes no farther than p, and only if it brings them nearer to it */
function flow(sim, u, p) {
  const s = DASH[u.hero], v = RUSH[u.hero], l = dist(u, p); if (!Ab.ready(u, s)) return false; const a = Math.atan2(p.y - u.y, p.x - u.x), R = v ? Math.min(reach(u), l) : reach(u); let best = null, bd = v ? 3 : 5;
  for (const q of [0, .5, -.5, 1, -1, 1.6, -1.6]) { const x = Math.cos(a + q), y = Math.sin(a + q); const w = Ab.run(sim, u, x, y, R, v).d; let d = v ? l - Math.hypot(u.x + x * w - p.x, u.y + y * w - p.y) : w - Math.abs(q) * 2.5; for (const e of sim.heroes) if (e.alive && e.team !== u.team && sim.seen(e, u.team)) { const k = (e.x - u.x) * x + (e.y - u.y) * y; if (k > 0 && k < R + 2 && Math.abs((e.y - u.y) * x - (e.x - u.x) * y) < 3) d -= 5; } if (d > bd) { bd = d; best = { x: u.x + x * R, y: u.y + y * R }; } } return !!best && cast(sim, u, s, best);
}
/** Four elements in the order in which they help each other: first the whirlwind, then what it can take in, then the clap, and the fist to where the hands have pushed them all together */
function elements(sim, u, t, foes, pals, cluster) {
  const s = u.storm, d = dist(u, t), on = (q, sec) => ({ x: q.x + q.vx * sec, y: q.y + q.vy * sec }), fist = q => .3 + dist(u, q) / FIST.speed; if (!s && d < 23 && (cluster >= 2 || t.hpf < .75 || t.stun > .4 || foes.length > pals.length) && cast(sim, u, 3, lead(sim, u, t, 999, WINDS.first))) return true;
  if (s && s.age > .3) { const l = dist(u, s), busy = foes.some(e => e.aloft > 0 || dist(e, s) < 4); if (!s.fire && l < 18 && cast(sim, u, 0, on(s, fist(s)))) return true; if (!s.stone && busy && l < 16 && cast(sim, u, 2, on(s, .5))) return true; if (!s.water && l < 11 && u.hpf > .35 && pals.some(a => a.hpf < .6 && dist(a, s) < 8) && cast(sim, u, 1, on(s, .3))) return true; }
  const z = sim.zones.find(z => z.eff === 'clap' && z.src === u && !z.dead); if (z && dist(z, t) < z.r && fist(z) > z.next && cast(sim, u, 0, z)) return true; if (d < 15.5 && t.aloft <= 0 && cast(sim, u, 2, lead(sim, u, t, 999, CLAP.up))) return true; if (d < 19 && (!z || t.stun > .2) && cast(sim, u, 0, lead(sim, u, t, FIST.speed))) return true;
  const w = pals.find(a => a !== u && a.hpf < .4 && sim.time - a.lastHurtHero < 1.5 && dist(a, u) < 11); return !!w && u.hpf > .5 && cast(sim, u, 1, w) || d > 2 && d < 10 && u.hpf > .6 && foes.length < 3 && t.hp < Ab.val(u, 1) * (1 + u.spell) * (1 - t.mres) + u.dmg && cast(sim, u, 1, t);
}
const homeward = (u, d) => { const h = HOME[u.team], l = Math.max(.01, dist(u, h)); return { x: u.x + (h.x - u.x) / l * d, y: u.y + (h.y - u.y) / l * d }; };

export function think(sim, u) {
  const core = Roam.heart(sim, u.team); if (u.order === O.CAST || u.dashT > 0 || u.chanTo || u.to || core && u.chan > 0) return;
  while (Ab.waiting(u) >= 0) sim.gift(u, sim.rnd() * 2 | 0); while (u.points > 0) { const used = u.ranks.reduce((a, b) => a + b); if (used >= 15 || !sim.rankUp(u, HEROES[u.hero].skills[used])) { if (![3, 0, 1, 2].some(s => sim.rankUp(u, s))) break; } }
  if (duck(sim, u) || dodge(sim, u)) return; if (sim.tick % 40 < 5) shop(sim, u); if (!sim.wave && sim.waveT > 18 - u.slot * .7) return; const foes = [], pals = []; let pe = 0, pa = 0;
  for (const h of sim.heroes) { if (!h.alive) continue; const d = dist(h, u); if (h.team === u.team) { if (d < 15) { pals.push(h); pa += power(h); } } else if (d < 17 && sim.seen(h, u.team) && !(core && d > 6 && dist(h, core) > 25)) { foes.push(h); pe += power(h); Roam.spot(sim, u.team, h); } }
  let danger = null; for (const b of sim.builds) if (b.alive && b.team !== u.team && (b.kind === K.TOWER || b.kind === K.FOUNTAIN) && dist(b, u) < b.rng + 2.5) danger = b; const hpf = u.hpf, mpf = u.mp / u.maxmp, home = HOME[u.team]; pa = Roam.friends(sim, u, pa); pe = Roam.count(sim, u, pe, foes);
  if (u.retreat && hpf > .88 && mpf > .55) u.retreat = false; if (hpf < .27 || hpf < .42 && pe > pa * 1.1 || mpf < .08 && hpf < .55) u.retreat = true; if (u.graceT > .9 && foes.length) u.retreat = false; const close = foes.filter(e => dist(e, u) < 9); if (u.chan <= 0 && (storm(sim, u) || rewrite(sim, u, close) || loose(sim, u))) return;
  if (u.retreat) { if (u.chan > 0) return; if (close.length && escape(sim, u, close[0])) return; if (!foes.length && !danger && sim.time - u.lastHurt > 2.5 && dist(u, home) > 34) { const n = Roam.nook(sim, u); if (n) go(sim, u, n.x, n.y); else sim.startRecall(u); return; } go(sim, u, home.x, home.y); return; }
  if (danger && danger.target === u && hpf < .75) { Roam.burn(sim, u, danger, danger.rng + 3, 3); go(sim, u, home.x, home.y); return; } const far = calling(sim, u, foes); if (far && cast(sim, u, 1, far)) return;
  if (u.hero === 4 && u.bare && danger && pals.length < 3 && !foes.some(e => e.hpf < .3) && eye(sim, u, u.team)) { Roam.burn(sim, u, danger, danger.rng + 3, 3); go(sim, u, home.x, home.y); return; } if (stalk(sim, u, foes, pals, hpf)) return;
  if (u.hush > 0 && R[u.hero] && !(u.team === 1 && sim.diff === 0) && [0, 1, 2, 3].some(s => u.ranks[s] > 0 && u.cds[s] <= 0)) { const z = sim.zones.find(z => z.eff === 'smoke' && z.src.team !== u.team && dist(z, u) <= z.r + u.radius); if (z) { Roam.burn(sim, u, z, z.r + 1.5, 1); const l = dist(u, z) || 1; go(sim, u, z.x + (u.x - z.x) / l * (z.r + 1.5), z.y + (u.y - z.y) / l * (z.r + 1.5)); return; } }
  let t = null, bs = 1e9; for (const e of foes) { const s = e.hp * (1 + e.armor * .04) + dist(e, u) * 55; if (s < bs) { bs = s; t = e; } }
  if (t) {
    let burst = u.dmg * 3; const pu = PUNCH[u.hero]; for (let s = 0; s < 4; s++) if (Ab.ready(u, s)) burst += Ab.val(u, s) * (pu ? pu[s] : .7); let kill = t.hp < burst * .85, bold = sim.plan[u.team].mode === 'push' ? .8 : .92; if (dist(t, HOME[t.team]) < 13) { bold = 9; kill = false; }
    let cover = false; for (const b of sim.builds) if (b.alive && b.team !== u.team && b.kind === K.TOWER && dist(b, t) < b.rng + .5 && (hpf < .75 && sim.plan[u.team].mode === 'lane' || !sim.creepsNear(b.x, b.y, u.team, b.rng))) cover = true;
    if ((pa > pe * bold || kill && hpf > .4) && (!cover || kill && hpf > .6 || pa > pe * 2.2)) { if (hop(sim, u, t, foes, kill) || combat(sim, u, t, foes, pals)) return; if (R[u.hero] && dist(u, t) < u.rng * .55 && t.rng < 4 && u.cd > .3) { away(sim, u, t, 4); return; } if (dist(u, t) < (u.order === O.ATTACK && u.target === t ? 17 : 15)) { hit(u, t); return; } }
    else if (pe > pa * 1.35 && close.length) { if ((u.hero === 3 || u.hero === 12) && combat(sim, u, t, foes, pals)) return; go(sim, u, home.x, home.y); return; }
    else if (dist(u, t) < 14 && mpf > .55 && !cover && poke(sim, u, t)) return;
  }
  for (const r of sim.runes) if (r.kind >= 0 && dist(u, r) < 15 && foes.length <= pals.length) { go(sim, u, r.x, r.y); return; }
  if (Roam.wary(sim, u, pa, foes) || Roam.spent(sim, u, foes)) return; const p = sim.plan[u.team], j = Roam.job(sim, u), help = j && j.what === 'help'; if (p.mode === 'boss' && !help && Roam.cave(sim, u, p)) return; if (j && !help && Roam.errand(sim, u, j)) return;
  lane(sim, u, help ? j.lane : p.mode === 'lane' ? u.blane : p.lane, help ? 'defend' : p.mode, foes, pals, mpf);
}
function escape(sim, u, e) {
  const h = homeward(u, DASH[u.hero] < 0 ? 11 : Math.min(dist(u, HOME[u.team]), reach(u))), d = dist(u, e); if (u.does.has('frog')) { const far = homeward(u, DO.frog.far); if (sim.jump(u, far.x, far.y)) return true; }
  switch (u.hero) {
    case 0: return cast(sim, u, 2, u) || d < 7 && cast(sim, u, 3, u) || flow(sim, u, h);
    case 1: return flow(sim, u, h);
    case 2: return cast(sim, u, 2, h) || d < 7 && cast(sim, u, 1, lead(sim, u, e, 99, .55));
    case 3: return cast(sim, u, 2, u, u) || cast(sim, u, 0, u) || cast(sim, u, 1, lead(sim, u, e, 21));
    case 4: return !Ab.unseen(u) && cast(sim, u, 2, u);
    case 5: return cast(sim, u, 1, h) || cast(sim, u, 0, e, e);
    case 6: return d < 8 && cast(sim, u, 1, lead(sim, u, e, 99, .5));
    case 7: return leap(sim, u, h) || d < 12 && cast(sim, u, 1, e, e);
    case 8: return flow(sim, u, h) || d < 6 && cast(sim, u, 1, u);
    case 9: return cast(sim, u, 1, u) || d < 8.5 && cast(sim, u, 2, u);
    case 10: return cast(sim, u, 2, h) || cast(sim, u, 1, u);
    case 11: return d < 9 && cast(sim, u, 0, lead(sim, u, e, 999, .3)) || cast(sim, u, 2, u);
    case 12: return flow(sim, u, h) || d < 13 && cast(sim, u, 2, lead(sim, u, e, 999, CLAP.up));
  }
}
function poke(sim, u, t) {
  const d = dist(u, t);
  switch (u.hero) { case 0: return d < 11 && cast(sim, u, 0, lead(sim, u, t, 22)); case 1: return cast(sim, u, 0, lead(sim, u, t, 38)); case 2: return cast(sim, u, 0, lead(sim, u, t, 24)); case 3: return d < 12 && cast(sim, u, 1, lead(sim, u, t, 21)); case 5: return d < 10.5 && cast(sim, u, 0, t, t); case 6: return d < 13 && cast(sim, u, 0, lead(sim, u, t, 23));
    case 7: if (d < 11.5) return cast(sim, u, 0, t, t); for (const c of sim.near(t.x, t.y, 5)) if (c.isCreep && c.team !== u.team && dist(c, u) < 11) return cast(sim, u, 0, c, c);          // or off a creep beside them
    case 8: return d < 13 && cast(sim, u, 0, lead(sim, u, t, 19)); case 10: return d < 11 && cast(sim, u, 0, t, t); case 11: return d < 10.5 && cast(sim, u, 0, lead(sim, u, t, 999, .3)); case 12: return d < 18 && cast(sim, u, 0, lead(sim, u, t, FIST.speed)); }
  return false;
}
function combat(sim, u, t, foes, pals) {
  if (u.team === 1 && sim.diff === 0 && sim.rnd() < .6) return false; const d = dist(u, t), cluster = foes.filter(e => dist(e, t) < 5.5).length, close = foes.filter(e => dist(e, u) < 6.5).length;
  switch (u.hero) {
    case 0: return (close >= 2 || close === 1 && t.hpf < .6) && cast(sim, u, 3, u) || d > 3 && d < reach(u) - 2 && charge(sim, u, t) || d < 10.5 && cast(sim, u, 0, lead(sim, u, t, 22)) || d < 7 && u.hpf < .8 && cast(sim, u, 2, u);
    case 1: return d < 17 && (cluster >= 2 || t.stun > .4 || t.root > .4 || t.hpf < .5) && cast(sim, u, 3, { x: t.x + t.vx * .5, y: t.y + t.vy * .5 }) || d < u.rng + 1 && cast(sim, u, 2, u) || cast(sim, u, 0, lead(sim, u, t, 38)) || d < 4 && t.rng < 4 && flow(sim, u, off(u, t, u.rng - 1 - d));
    case 2: return (cluster >= 2 || t.hpf < .65 || t.stun > .5) && cast(sim, u, 3, lead(sim, u, t, 999, t.stun < .8 ? 1 : 0)) || d < 13 && cast(sim, u, 1, lead(sim, u, t, 999, .55)) || d < 15 && cast(sim, u, 0, lead(sim, u, t, 24));
    case 3: { let w = null; for (const a of pals) if (a.hpf < .68 && (!w || a.hpf < w.hpf)) w = a; return (close >= 2 || foes.length >= 2 && w) && cast(sim, u, 3, u) || w && cast(sim, u, 2, w, w) || w && cast(sim, u, 0, w) || d < 13 && cast(sim, u, 1, lead(sim, u, t, 21)); }
    case 4: { if (d < 5 && Ab.ready(u, 3)) { const ex = (Ab.val(u, 3) + Ab.val(u, 3, 'v2') * (t.maxhp - t.hp)) * (1 - t.mres); if (ex > t.hp && cast(sim, u, 3, t, t)) return true; } if (choke(sim, u, t, foes) && cast(sim, u, 2, u) || d > 2.8 && d < reach(u) && cast(sim, u, 0, t, t)) return true;
      if (t.target !== u && d < 4 && u.cd > .3 && !Ab.behind(u, t)) { const r = t.radius + 1.3; go(sim, u, t.x - Math.sin(t.face) * r, t.y - Math.cos(t.face) * r); return true; } return false; }          // while the blade comes back, round to their back
    case 5: return d < 13 && (cluster >= 2 || t.hpf < .6) && cast(sim, u, 3, lead(sim, u, t, 20)) || close >= 1 && d < 6 && cast(sim, u, 2, u) || d < 10.5 && cast(sim, u, 0, t, t) || d > 6 && d < reach(u) - 1 && Ab.ready(u, 2) && u.hpf > .5 && u.mp > Ab.val(u, 2, 'mana') + 60 && cast(sim, u, 1, { x: t.x + (u.x - t.x) / d * 3, y: t.y + (u.y - t.y) / d * 3 });
    case 6: { if (Ab.ready(u, 3)) { const k = Ab.val(u, 3) * (1 + u.spell) * (1 - t.mres); if ((k > t.hp * .95 || t.stun > .6 && t.hpf < .8) && d < 12 && cast(sim, u, 3, t, t)) return true; } return d < 12.5 && cast(sim, u, 1, lead(sim, u, t, 999, .5)) || d < 13.5 && cast(sim, u, 0, lead(sim, u, t, 23)); }
    case 7: return t.rng < 4 && d < 4 && u.hpf < .75 && leap(sim, u, off(u, t, 12)) || d < 13 && cast(sim, u, 1, t, t) || d < 11.5 && cast(sim, u, 0, t, t) || d > 4 && d < reach(u) + 1.5 && u.hpf > .6 && t.hp < Ab.val(u, 2) * 1.4 && leap(sim, u, t);
    case 8: { let w = null; for (const a of pals) if (a.hpf < .6 && dist(a, u) < 10 && (!w || a.hpf < w.hpf)) w = a; return d < 13 && (cluster >= 2 || t.hpf < .7 || t.stun > .5 || t.root > .5) && cast(sim, u, 3, t) || w && cast(sim, u, 1, w) || d < 10 && cast(sim, u, 1, lead(sim, u, t, 999)) || d < 13 && cast(sim, u, 0, lead(sim, u, t, 19)) || t.rng < 4 && d < 3.5 && u.hpf < .7 && flow(sim, u, off(u, t, 9)) || d < reach(u) - 3 && t.hp < Ab.val(u, 2) * 1.3 && u.hpf > .5 && charge(sim, u, t); }
    case 9: { const hurt = pals.filter(a => a.hpf < .7 && dist(a, u) < 9).length; return d < 16.5 && (cluster >= 2 || t.hpf < .75 || t.slowT > .6 || t.stun > .5) && cast(sim, u, 3, lead(sim, u, t, 999, t.slowT > .6 ? .5 : .9)) || d > 4 && d < 12.5 && clear(sim, u, t, 1.1) && cast(sim, u, 0, lead(sim, u, t, 22)) || d < 5 && cast(sim, u, 1, u) || (hurt >= 2 || hurt && close || close >= 2 || u.hpf < .6) && cast(sim, u, 2, u); }
    case 10: return d < 11 && cast(sim, u, 0, t, t) || d < 10 && cast(sim, u, 1, u) || t.rng < 4 && d < 3.8 && u.hpf < .75 && cast(sim, u, 2, off(u, t, u.rng - 1 - d));
    case 11: return d < 11.5 && cast(sim, u, 2, u) || d < 11 && t.stun < .3 && t.root < .3 && cast(sim, u, 0, lead(sim, u, t, 999, .3));          // first his trees, then the thorns that keep somebody in front of them
    case 12: return elements(sim, u, t, foes, pals, cluster);
  }
  return false;
}
function lane(sim, u, l, mode, foes, pals, mpf) {
  const L = sim.laneLen[l].at(-1), f = front(sim, u.team, l), push = mode !== 'lane', g = push && sim.plan[u.team].goal, goal = g && g.isBuilding && g.alive && !g.invuln ? g : null, dare = !!goal && u.hpf > .45 && pals.length > 2 && (goal.tier < 2 || sim.creepsNear(goal.x, goal.y, u.team, 15)); let best = null, bs = 1e9, pack = 0, mx = 0, my = 0;          // dare: at least three of us go for their building at once, so nobody waits for creeps to go first
  for (const e of sim.near(u.x, u.y, u.rng + (push ? 7 : 5))) {
    if (e.team === u.team || e.team === 2 || e.kind === K.HERO || e.kind === K.FOUNTAIN || !sim.canHit(u, e) || dist(e, u) > u.rng + 2 && !(u.order === O.ATTACK && u.target === e) && !sim.clearLine(u.x, u.y, e.x, e.y)) continue; let s = 1e9;
    if (e.isBuilding) { if (sim.creepsNear(e.x, e.y, u.team, e.rng) && e.target !== u) s = push ? 500 : 900; else if (e === goal && dare) s = 600; } else { pack++; mx += e.x; my += e.y; const m = 1 - .06 * e.armor / (1 + .06 * e.armor); if (e.hp < u.dmg * m * 1.12) s = e.hp * .2; else if (push || e.hp < u.dmg * m * 3.5 || u.level > 7 || sim.time > 100 && (u.order === O.ATTACK && u.target === e && u.cd < .3 || sim.rnd() < .45)) s = 300 + e.hp; }
    if (s < bs) { bs = s; best = e; }
  }
  if (pack >= 3 && mpf > (push ? .4 : .65)) { const m = { x: mx / pack, y: my / pack }, d = dist(u, m); if (u.hero === 0 && d < 9 && cast(sim, u, 0, m) || u.hero === 1 && cast(sim, u, 0, m) || u.hero === 2 && d < 13 && cast(sim, u, 0, m) || u.hero === 4 && !foes.length && u.ranks[2] > 2 && d < 3 && cast(sim, u, 2, u) || u.hero === 5 && d < 5 && cast(sim, u, 2, u) || u.hero === 6 && d < 12 && cast(sim, u, 0, m) || u.hero === 8 && d < 11 && cast(sim, u, 0, m) || u.hero === 9 && d < 4.5 && u.hpf > .5 && cast(sim, u, 1, u) || u.hero === 10 && d < 10 && cast(sim, u, 1, u) || u.hero === 11 && d < 12 && cast(sim, u, 2, u) || u.hero === 12 && d < 16 && cast(sim, u, 0, m)) return; }
  if (u.hero === 7 && pack >= 2 && mpf > (push ? .35 : .5) && Ab.ready(u, 0) && spark(sim, u)) return;
  if (u.hero === 3 && mpf > .5) for (const a of pals) if (a.hpf < .6 && a !== u && cast(sim, u, 0, a)) return;
  if (u.hero === 8 && mpf > .5) for (const a of pals) if (a.hpf < .6 && dist(a, u) < 10 && cast(sim, u, 1, a)) return; if (u.hero === 9 && mpf > .5 && pals.some(a => a.hpf < .6 && dist(a, u) < 9) && cast(sim, u, 2, u)) return;
  let stand = Roam.hold(sim, u, l, f - (u.rng < 4 ? 2 : 6)); if (goal) { const gp = Math.min(L, sim.laneProg(l, u.team, goal.x, goal.y)); stand = dare ? Math.max(stand, gp - Math.min(6, u.rng * .7)) : Math.max(stand, gp - goal.rng - 3); } for (const b of sim.builds) if (b.alive && b.team !== u.team && b.kind === K.TOWER && !(b === goal && dare)) { const bp = sim.laneProg(l, u.team, b.x, b.y); if (dist(b, sim.lanePos(l, u.team, bp)) < 10 && stand > bp - b.rng - 1.5 && !sim.creepsNear(b.x, b.y, u.team, b.rng - 2)) stand = Math.min(stand, bp - b.rng - 2.5); }
  if (push && !goal) for (const h of sim.heroes) if (h !== u && h.team === u.team && h.alive && !h.retreat && h.does.has('banner') && dist(h, u) < 40) { const a = sim.laneProg(l, u.team, h.x, h.y); if (dist(h, sim.lanePos(l, u.team, a)) < 14) stand = Math.min(stand, a + DO.banner.r * .7); }          // nobody runs further ahead of a banner than it reaches, if it goes along the same road. One in the woods made them turn round and round where it was 40 paces away
  if (u.hero === 11 && best && best.isBuilding && mpf > .4 && cast(sim, u, 2, u)) return; if (best && bs < 1e8) { hit(u, best); return; } const sp = sim.lanePos(l, u.team, clamp(stand, 10, L)), q = { x: sp.x + Math.cos(u.slot * 1.3) * 1.6, y: sp.y + Math.sin(u.slot * 1.3) * 1.6 };
  if (stand > L - 12 && push) for (const b of sim.builds) if (b.alive && b.team !== u.team && !b.invuln && b.kind !== K.FOUNTAIN && dist(b, u) < 24) { hit(u, b); return; }
  if (dist(u, q) > 1.5) { if (!Roam.ride(sim, u, q, mode === 'defend')) go(sim, u, q.x, q.y); } else if (u.order === O.MOVE) u.order = O.IDLE;
}
