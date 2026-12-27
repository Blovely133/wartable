// What the computer-controlled heroes do with a big field, beside standing in their own road: a way to a tower instead of a long walk, help for a tower in need, gold, runes, camps by their strength,
// the gathering before the cave, and a place between the trees to wait for the way home. bots.js asks this file. Nothing here draws, and all that is remembered stands in sim.plan as plain values.
import * as D from './data.js';
import { O, HOME, WAY, dist, hyp } from './sim.js';
import * as Ab from './abilities.js';
import { power, front } from './bots.js';
const { K, AIM, WALL, WAVE } = D;

/** What the bots go by on a big field. bend: a walk is so many times as long as the straight line. saves, rush: a way to a tower has to save so many seconds, less if a tower is in need. fall: paces a second by which somebody whose soldiers are gone gives way, instead of walking all the way back to the next ones. gap: so many paces they stay away from the first soldier or tower of the others.
    help: how far away, in seconds, somebody may be who is called to a tower: outer, second, inner, heart. brave: this part of what stands against them has to come together, or nobody is sent at all. gather: seconds the others get to come to the cave. near: they only set out if four of them can be there in so many seconds. felled: in so many seconds he has to fall. level: how much they have to have learnt before they go for him by themselves.
    press: they push together from the moment they are so many times as strong as the others, once they have grown so many levels on average; tire: from this minute on less and less will do, so much a minute; yield: they only give up once they are so much weaker than that; siege: so many seconds before a wall that does not fall are enough; bless: seconds for which they push in any case once Old Fenmaw is down. odds: what a hunt for somebody alone is worth, as a part of what they would bring. wary: against somebody so many times as strong as those who stand together here they do not walk on, for recall seconds after they were last seen. nerve: whoever gives way already takes them for so many times as strong as they are, or they would turn round at every step. spent: with less of their health than this they go home as soon as nobody is about. heal: with less health or less mana than this they do so before a push begins.
    toll: the most of their health a camp may cost them. income: whatever pays better than this part of a wave of soldiers, second for second, is worth leaving the road for */
export const ROAM = { bend: 1.25, saves: 4, rush: 1.5, fall: 1.5, gap: 15, help: [0, 9, 11, 16, 25, 30], brave: .7, gather: 26, near: 14, felled: 26, level: 7, toll: .45, income: .63, away: 2, press: 1.1, grown: 5.5, tire: [8, .02], yield: .25, siege: 100, bless: 70, odds: .4, wary: 1.3, nerve: 1.3, recall: 3, spent: .35, heal: [.5, .25] };
/** The power each hero clears a camp with, and from how far (its reach stands in data.js): at the middle of the beasts, round themselves (aim SELF), or at one of them (aim ENEMY). null: they have none, or not learnt it yet */
const SWEEP = { 0: 0, 1: 0, 2: 0, 5: 2, 6: 0, 7: 0, 8: 0, 9: 1, 10: 1, 11: 2, 12: 0 }, sweep = u => { const s = SWEEP[u.hero]; if (s === undefined || !u.ranks[s]) return null; const a = Ab.info(u, s); return { s, aim: a.aim, far: a.aim === AIM.SELF ? a.r ? a.r - .4 : 8 : a.range - .5 }; };

const secs = (u, p) => dist(u, p) * ROAM.bend / Math.max(1, u.speed());
/** their own Heart, as long as somebody stands before it who can hurt it: then nothing else counts. null: it is safe */
export const heart = (sim, t) => { const a = sim.plan[t].need && sim.plan[t].need[0]; return a && a.tier > 4 ? a : null; };
const easy = (sim, t) => t === 1 && sim.diff === 0;
/** a building the other side can have next */
const open = b => b.alive && !b.invuln && b.kind !== K.FOUNTAIN;
export const job = (sim, u) => { const J = sim.plan[u.team].jobs, j = J && J[u.slot]; return j && j.till > sim.time ? j : null; };
const drop = (sim, u) => { sim.plan[u.team].jobs[u.slot] = null; };

/** how long u stands still and walks if they take the way to the best of their own towers to q, and which one that is */
function lift(sim, u, q) {
  let best = null, bt = 1e9; for (const b of sim.builds) {
    if (b.kind !== K.TOWER || !b.alive || b.team !== u.team) continue; const w = dist(b, q) * ROAM.bend / Math.max(1, u.speed()); if (w + 3 >= bt) continue; let n = 0; for (const x of sim.ways) if (x.id === b.id && x.who !== u.id && sim.time - x.at < WAY.with) n++;
    const T = WAY.tower[Math.min(n, 4)] + w; if (T < bt) { bt = T; best = b; }
  } return [bt, best];
}
/** Before a long walk to q: the way to one of their own towers, if it is free and saves enough. True once they stand still for it */
export function ride(sim, u, q, hurry = false) {
  if (hurry && heart(sim, u.team) && home(sim, u, q)) return true;
  if (u.outAt > sim.time || u.root > 0 || u.chan > 0 || !sim.wave || easy(sim, u.team) || !hurry && dist(u, HOME[u.team]) > 45) return false; const walk = secs(u, q); if (walk < 8) return false;          // on the field they keep it for when it matters
  for (const e of sim.heroes) if (e.alive && e.team !== u.team && dist(e, u) < 12 && sim.seen(e, u.team)) return false; const [T, b] = lift(sim, u, q); return !!b && T + (hurry ? ROAM.rush : ROAM.saves) < walk && sim.toTower(u, b.x, b.y);
}
/** The Heart is in need: home by Recall, which has no pause, if that is quicker than walking and than any tower */
function home(sim, u, q) {
  const h = HOME[u.team], T = WAY.home + dist(h, q) * ROAM.bend / Math.max(1, u.speed()); if (u.root > 0 || u.chan > 0 || easy(sim, u.team) || dist(u, h) < 45 || T + ROAM.rush > secs(u, q) || u.outAt <= sim.time && lift(sim, u, q)[0] < T || sim.heroes.some(e => e.alive && e.team !== u.team && dist(e, u) < 12 && sim.seen(e, u.team))) return false; sim.startRecall(u); return true;
}
/** Their soldiers are gone and the next ones far behind: they stay where the fight was and give way slowly. l: the road, stand: where they would stand without this */
export function hold(sim, u, l, stand) {
  const p = sim.plan[u.team], q = p.drive, j = job(sim, u); if (p.mode === 'defend' && heart(sim, u.team)) return Math.min(stand, 10);          // close before the Heart, not where the soldiers of the road stand
  if (j && j.what === 'help') return Math.min(stand, sim.laneProg(l, u.team, j.x, j.y) + 3);          // called to a tower: before that one, however far out their soldiers are
  const theirs = sim.laneLen[l].at(-1) - front(sim, 1 - u.team, l) - ROAM.gap; if (q && !q.go && q.lane === l && p.mode === 'push' && !p.goal) return Math.min(gate(sim, u.team, q), Math.max(stand, theirs));          // they gather before the wall, and do not wait for the soldiers far behind it
  const far = p.far ? p.far[l] - 6 : 0; if (far <= stand || u.hpf < .5) return stand; return Math.max(stand, Math.min(far, theirs));
}
/** spots: where each of theirs was seen last, and when */
export function spot(sim, t, h) { const S = sim.plan[t].spots ||= [], s = S[h.slot] ||= { x: 0, y: 0, at: 0, pw: 0 }; s.x = h.x; s.y = h.y; s.at = sim.time; s.pw = power(h); }
/** What those bring together who were seen near u during the last seconds: somebody who has just gone out of sight is not gone. And what friends bring. Both fade out with the distance, so that nobody changes their mind because somebody has taken one step */
const fade = (d, full, none) => d < full ? 1 : d > none ? 0 : (none - d) / (none - full), weight = (sim, u) => { const S = sim.plan[u.team].spots; let E = 0; if (S) for (const s of S) if (s && sim.time - s.at <= ROAM.recall) E += s.pw * fade(dist(s, u), 17, 21); return E; };
export function friends(sim, u, pa) { if (easy(sim, u.team)) return pa; let S = 0; for (const h of sim.heroes) if (h.alive && h.team === u.team) S += power(h) * fade(dist(h, u), 12, 18); return S; }
/** p.careful: until when somebody who has given way stays careful, by seat. They only turn round again when it stands clearly better, not at every step of a friend or of theirs */
const careful = (sim, u) => { const T = sim.plan[u.team].careful; return !!T && T[u.slot] > sim.time; }, mind = (sim, u) => { (sim.plan[u.team].careful ||= [0, 0, 0, 0, 0])[u.slot] = sim.time + ROAM.recall; };
/** what stands against u, pe: those within sight, or everybody who was there a moment ago. p.chase: whom somebody is after, by seat, and where that was */
export function count(sim, u, pe, foes) { if (!foes.length || easy(sim, u.team)) return pe; const h = HOME[u.team], t = u.target; if (u.order === O.ATTACK && t && t.kind === K.HERO && sim.seen(t, u.team)) (sim.plan[u.team].chase ||= [null, null, null, null, null])[u.slot] = { x: t.x, y: t.y, till: sim.time + 1.5 }; if (u.order === O.MOVE && hyp(u.ox - h.x, u.oy - h.y) < dist(u, h) - 2) mind(sim, u); return Math.max(pe, weight(sim, u)) * (careful(sim, u) ? ROAM.nerve : 1); }
/** too many of them about for Sable's hunt */
export const strong = (sim, u, pa) => !easy(sim, u.team) && weight(sim, u) >= pa * ROAM.wary;
/** p.burnt: what has just driven somebody off, by seat: a tower, a cloud. For sec seconds they do not go back to within r of it */
export function burn(sim, u, b, r, sec) { (sim.plan[u.team].burnt ||= [null, null, null, null, null])[u.slot] = { x: b.x, y: b.y, r, till: sim.time + sec }; }
/** Stronger ones stand between them and wherever they were going, or did a moment ago: they keep out of reach, strike what comes to them and wait for the way to be free, instead of running to and fro before them */
export function wary(sim, u, pa, foes) {
  const B = sim.plan[u.team].burnt, q = B && B[u.slot]; if (q && q.till > sim.time) { const d = dist(u, q) || 1; if (d < q.r) step(sim, u, u.x + (u.x - q.x) / d * (q.r + 1 - d), u.y + (u.y - q.y) / d * (q.r + 1 - d)); else if (!pick(sim, u)) rest(u); return true; }
  const S = sim.plan[u.team].spots; if (!S || easy(sim, u.team)) return false; const c = sim.plan[u.team].chase, w = c && c[u.slot]; if (w && w.till > sim.time && !foes.length && dist(w, u) > 1.5) { step(sim, u, w.x, w.y); return true; }          // whom they were after has just gone behind a tree: they look there first
  let n = null, bd = careful(sim, u) ? 18 : 14; for (const s of S) { if (!s || sim.time - s.at > ROAM.recall) continue; const d = dist(s, u); if (d < bd) { bd = d; n = s; } } if (!n || weight(sim, u) < pa * (careful(sim, u) ? 1 : ROAM.wary)) return false; mind(sim, u);
  if (pick(sim, u)) return true; if (bd < 11.5) { const h = HOME[u.team], l = dist(u, h) || 1, a = u.x - n.x, b = u.y - n.y, k = hyp(a, b) || 1; step(sim, u, u.x + a / k * 2.5 + (h.x - u.x) / l * 2.5, u.y + b / k * 2.5 + (h.y - u.y) / l * 2.5); } else rest(u); return true;
}
/** they strike the weakest soldier in reach. True: there is one */
function pick(sim, u) { let c = null; for (const e of sim.near(u.x, u.y, u.rng + 1)) if (e.isCreep && e.team === 1 - u.team && sim.canHit(u, e) && (!c || e.hp < c.hp)) c = e; if (!c) return false; if (u.order !== O.ATTACK || u.target !== c) { u.order = O.ATTACK; u.target = c; u.path = null; } return true; }
const rest = u => { if (u.order === O.MOVE) { u.order = O.IDLE; u.path = null; } };
/** Hurt or empty, nobody about and nothing on hand that cannot wait: they go home before the next thing begins, instead of coming to it with half their health */
export function spent(sim, u, foes) { const p = sim.plan[u.team]; if (u.hpf > ROAM.spent && u.mp > u.maxmp * .15 || foes.length || p.goal || p.drive && p.drive.go || p.meet && p.meet.go || sim.time - u.lastHurt < 4 || dist(u, HOME[u.team]) < 50 || easy(sim, u.team)) return false; u.retreat = true; return true; }
/** Somebody was after them a moment ago: the nearest place between the trees (the hidden ways and rooms of the map), where nobody sees them wait for the way home. Never one that lies nearer than 19 paces to somebody just seen: they would turn round at its edge again. null: none near, or they stand in it */
export function nook(sim, u) {
  const H = sim.map.hidden; if (!H || sim.time - u.lastHurtHero > 9) return null; let best = null, bd = 13; const S = (sim.plan[u.team].spots || []).filter(s => s && sim.time - s.at < 6);
  for (const h of H) { const L = h.line, n = L.length; for (let i = 1; i < (h.kind === 'room' ? n : n - 1); i++) { const d = hyp(L[i][0] - u.x, L[i][1] - u.y); if (d < bd && S.every(s => hyp(s.x - L[i][0], s.y - L[i][1]) > 19) && (d < 2 || sim.clearLine(u.x, u.y, L[i][0], L[i][1]))) { bd = d; best = { x: L[i][0], y: L[i][1] }; } } }
  return best && bd > 1.4 ? best : null;
}

// ---------------------------------------------------------------- what the side does together, every 2.5 seconds
/** Looks round before the plan is made: how far each road was fought over, and which buildings are in need */
export function look(sim, t) {
  const p = sim.plan[t], far = p.far ||= [0, 0, 0], jobs = p.jobs ||= [null, null, null, null, null]; for (let l = 0; l < 3; l++) far[l] = Math.max(front(sim, t, l), far[l] - 2.5 * ROAM.fall); p.need = [];
  for (const b of sim.builds) {
    if (b.team !== t || !open(b)) continue; let foes = 0, fp = 0, n = 0, here = 0, hp = 0; for (const h of sim.heroes) { if (!h.alive || dist(h, b) > 17) continue; if (h.team === t) { if (!h.retreat) { here++; hp += power(h); } } else if (sim.seen(h, t)) { foes++; fp += power(h); } }
    for (const c of sim.near(b.x, b.y, 14)) if (c.isCreep && c.team !== t) n++; if (foes || n > 3 || n && sim.time - b.lastHurt < 3) p.need.push({ id: b.id, x: b.x, y: b.y, lane: b.lane, tier: b.kind === K.CORE ? 5 : b.tier, foes, fp, n, here, hp, hurt: sim.time - b.lastHurt });
  } p.need.sort((a, b) => b.tier - a.tier || b.foes - a.foes);
  for (let i = 0; i < 5; i++) { const j = jobs[i]; if (j && j.till <= sim.time) jobs[i] = null; }
}
/** Do all of them have to come home? Only if two or more of theirs stand before an inner building, or one of theirs or three soldiers at the open Heart */
export function siege(sim, t) { return sim.plan[t].need.some(a => a.tier > 2 && a.foes > 1 || a.tier > 4 && (a.foes > 0 || a.n > 2)); }

/** After the plan: who helps where, who fetches what, and whether they gather before the cave */
export function plan(sim, t) {
  const p = sim.plan[t], us = sim.heroes.filter(h => h.team === t && h.alive), them = sim.heroes.filter(h => h.team !== t && h.alive), near = (h, r) => them.some(e => dist(e, h) < r && sim.seen(e, t)); let S = 0, E = 0; for (const h of us) S += power(h); for (const h of them) E += power(h);
  p.edge = S / Math.max(1, E); if (p.mode === 'defend') { const a = p.need.find(a => a.tier > 2 && a.foes); if (a && a.lane >= 0) p.lane = a.lane; }
  if (p.mode === 'defend') p.drive = p.meet = null; else if (!cavern(sim, t, p, us, them)) press(sim, t, p, us, them, near); aid(sim, t, p, us, near); if (p.mode === 'defend' || p.mode === 'boss' || p.goal) { for (let i = 0; i < 5; i++) if (p.jobs[i] && p.jobs[i].what !== 'help') p.jobs[i] = null; } else errands(sim, t, p, us, them, near);
}
/** what a side could bring if it came together now. Whoever is up again in a moment counts a little, whoever is hurt a little less: it says who is ahead, not who has just been hit */
const might = (sim, t) => sim.heroes.reduce((s, h) => h.team !== t ? s : s + (h.level + 3) * (1 + h.worth / 9000) * (h.alive ? .5 + .5 * h.hpf : h.respawn < 9 ? .35 : 0), 0);
/** The stronger side pushes together, the weaker one keeps to its roads. Later in a match less and less of an edge will do, or it would never end. Whoever has begun goes on: a push takes a minute, and most of that is the way there.
    p.drive: the building it is about, the road, since when, whether enough of them are together to go on (go), and when that wall was last worth it (hot) */
function press(sim, t, p, us, them, near) {
  const ratio = p.ratio = might(sim, t) / Math.max(1, might(sim, 1 - t)), need = ROAM.press - Math.max(0, sim.time / 60 - ROAM.tire[0]) * ROAM.tire[1], q = p.drive; if (p.goal) { if (q) q.hot = sim.time; return; } if (easy(sim, t) && sim.time < 600) { p.drive = null; p.mode = 'lane'; return; }
  if (q) {
    const b = sim.builds.find(b => b.id === q.id); if (b && b.alive && sim.time - b.lastHurt < 3) q.hot = sim.time; const tired = ratio < need - ROAM.yield && sim.time > (p.blest || 0) || us.length < them.length - 1 || us.filter(h => !h.retreat).length < 3;
    if (tired || sim.time - q.hot > ROAM.siege) { p.drive = null; p.rest = sim.time + (tired ? 12 : 25); } else if (!b || !open(b)) { p.drive = null; }
  }
  const up = us.filter(h => !h.retreat && h.hpf > .4).length, can = us.reduce((s, h) => s + h.level, 0) >= ROAM.grown * us.length && us.length >= them.length && up > Math.min(3, them.length); if (!p.drive && can && sim.time > (p.rest || 0) && (ratio > need || sim.time < (p.blest || 0))) { const b = next(sim, t, p, us); if (b) { p.drive = { id: b.id, lane: b.road, at: sim.time, hot: sim.time, go: false }; if (!q) for (const h of us) if (h.bot && (h.hpf < ROAM.heal[0] || h.mp < h.maxmp * ROAM.heal[1]) && !near(h, 17)) h.retreat = true; } }          // whoever is hurt or empty goes home first and comes back by a tower
  const d = p.drive; if (!d) { p.mode = 'lane'; return; } p.mode = 'push'; p.lane = d.lane; const g = sim.lanePos(d.lane, t, gate(sim, t, d)), b = sim.builds.find(b => b.id === d.id), n = us.filter(h => !h.retreat && (dist(h, g) < 24 || dist(h, b) < 20)).length, foes = them.filter(e => dist(e, b) < 22 && sim.seen(e, t)).length; d.go = d.go ? n > 1 && n >= foes : n > 3 || n >= us.length || n > 2 && n > foes && sim.time - d.at > 28;
}
/** how far along the road they come before they are together: out of reach of the tower they are about, and the farther from it the deeper it stands in their land */
const gate = (sim, t, d) => { const b = sim.builds.find(b => b.id === d.id); return b ? sim.laneProg(d.lane, t, b.x, b.y) - (b.lane < 0 ? 38 : b.tier > 2 ? 32 : 20) : 0; };
/** what is worth most for the time it takes: the way there from our front and the blows it needs. What stands farther in is worth more */
const VALUE = { 1: 1, 2: 1.25, 3: 1.6 };
function next(sim, t, p, us) {
  const dps = us.reduce((s, h) => s + h.dmg / h.attackTime(), 0) * (WALL[K.HERO] ?? 1) * .5 || 1; let deep = 1, dv = -1, best = null, bs = 0; for (let l = 0; l < 3; l++) { const v = p.far[l] / sim.laneLen[l].at(-1) + (sim.raxDown[1 - t][l] ? 1 : 0); if (v > dv) { dv = v; deep = l; } }
  for (const b of sim.builds) { if (b.team === t || !open(b)) continue; const road = b.lane >= 0 ? b.lane : deep, v = b.kind === K.CORE ? 9 : b.kind === K.RAX ? 1.9 : b.lane < 0 ? 2.6 : VALUE[b.tier] || 1, s = v / (Math.max(0, sim.laneProg(road, t, b.x, b.y) - p.far[road]) / 5.2 + b.hp * (1 + .06 * b.armor) / dps + 12) * (p.drive && road === p.lane ? 1.3 : 1); if (s > bs) { bs = s; best = { id: b.id, road }; } } return best;
}
/** a tower in need: as many as it takes come to it, those who are there soonest, and nobody if all who could come are too few */
function aid(sim, t, p, us, near) {
  for (const j of p.jobs) if (j && j.what === 'help' && !p.need.some(a => a.id === j.id)) j.till = 0; if (p.mode === 'defend') return;
  for (const a of p.need) {
    const calls = us.filter(h => p.jobs[h.slot] && p.jobs[h.slot].what === 'help' && p.jobs[h.slot].id === a.id && p.jobs[h.slot].till > sim.time); for (const h of calls) p.jobs[h.slot].till = sim.time + 6; let got = a.hp + (a.tier < 5 ? .5 * (a.fp / Math.max(1, a.foes) || 10) : 0) + calls.reduce((s, h) => s + (dist(h, a) > 17 ? power(h) : 0), 0);
    const want = a.foes ? a.fp * 1.05 : a.here ? 0 : a.n > 3 ? 1 : 0; if (got >= want && (a.here || calls.length || a.foes)) continue; if (easy(sim, t) && calls.length) continue;
    const can = []; for (const h of us) { if (!h.bot || h.retreat || h.hpf < .55 || h.chan > 0 || calls.includes(h) || dist(h, a) < 17 || near(h, 13)) continue; const j = p.jobs[h.slot]; if (j && j.what === 'help' && j.till > sim.time) continue; const busy = (p.drive || p.meet || p.goal) && a.tier < 3, w = Math.min(secs(h, a), !busy && h.outAt <= sim.time && !easy(sim, t) ? lift(sim, h, a)[0] : 99); if (w < (busy ? 6 : ROAM.help[a.tier] * (a.foes ? 1 : 1.4))) can.push([w + (h.blane === a.lane ? -3 : 0), h]); }
    can.sort((x, y) => x[0] - y[0]); if (a.foes && got + can.reduce((s, [, h]) => s + power(h), 0) < ROAM.brave * want && a.tier < 3) continue;
    for (const [, h] of can) { if (got >= want && want > 1 || want === 1 && calls.length) break; got += power(h); calls.push(h); p.jobs[h.slot] = { what: 'help', id: a.id, lane: a.lane >= 0 ? a.lane : near1(sim, t, a), x: a.x, y: a.y, till: sim.time + 9 }; }
  }
}
const near1 = (sim, t, a) => { let best = 1, bd = 1e9; for (let l = 0; l < 3; l++) { const e = front(sim, 1 - t, l) / sim.laneLen[l].at(-1); if (1 - e < bd) { bd = 1 - e; best = l; } } return best; };

/** Old Fenmaw: they go for him once they are strong enough to fell him in time, or have four up against three or fewer, gather outside his cave and walk in together. Whoever stands before a wall does not leave it for him, and whoever has set out sees it through.
    p.meet: the place, since when, and whether they are inside (go). True: that is what they are about */
function cavern(sim, t, p, us, them) {
  const b = sim.boss; if (us.some(h => h.blessT > 115)) p.blest = sim.time + ROAM.bless; if (!b || p.goal && p.goal !== b) { p.meet = null; if (p.mode === 'boss') p.mode = 'lane'; return false; }
  const up = us.filter(h => !h.retreat && h.hpf > .5), fell = H => b.hp * (1 + .06 * b.armor) / Math.max(1, H.reduce((s, h) => s + h.dmg / h.attackTime(), 0)), lev = us.reduce((s, h) => s + h.level, 0) / Math.max(1, us.length), no = () => { p.meet = null; if (p.mode === 'boss') p.mode = 'lane'; if (p.goal === b) p.goal = null; return false; };
  if (!p.meet) {
    if (sim.time < (p.shy || 0) || p.drive && p.drive.go && !p.goal || fell(up) > ROAM.felled * (p.goal ? 1.3 : 1) || !(p.mode === 'boss' || !easy(sim, t) && !(p.drive && sim.time - p.drive.at > 5) && up.length > 3 && up.length >= them.length && lev >= ROAM.level && p.edge > .95 && !p.need.some(a => a.foes > 1 || a.tier > 2))) return no();
    const l = hyp(b.hx, b.hy) || 1, x = b.hx * (1 - 21 / l), y = b.hy * (1 - 21 / l), way = up.map(h => Math.min(secs(h, { x, y }), h.outAt <= sim.time && !easy(sim, t) ? lift(sim, h, { x, y })[0] : 99)).sort((a, b) => a - b); if (!(way[Math.min(3, way.length - 1)] < ROAM.near)) return no();
    p.meet = { x, y, at: sim.time, go: false }; p.drive = null;
  }
  p.mode = 'boss'; const m = p.meet, come = us.filter(h => h.hpf > .3 && (m.go ? dist(h, b) < 32 : dist(h, m) < 9)); if (!m.go && come.length > 1 && fell(come) < ROAM.felled * 1.1 && (come.length > 3 || sim.time - m.at > 9 || come.length >= up.length)) m.go = true;
  if (us.length < them.length - 1 || (m.go ? fell(come) > ROAM.felled * 1.6 && b.hpf > .4 : sim.time - m.at > ROAM.gather)) { p.shy = sim.time + 45; return no(); } return true;
}
/** the gathering and the fight in the cave, for one of them. False: it is none of their business */
export function cave(sim, u, p) {
  const b = sim.boss, m = p.meet; if (!b || !m || u.hpf < (b.hpf < .4 ? .25 : .45)) return false; const d = dist(u, b); if (m.go && hyp(u.x - b.hx, u.y - b.hy) > 8) { const a = Math.atan2(-b.hy, -b.hx) + (u.slot - 2) * .42; step(sim, u, b.hx + Math.cos(a) * 5, b.hy + Math.sin(a) * 5); return true; }          // all the way in and side by side: whoever strikes him from the mouth draws him out, and he goes back and heals
  if (d < 9) { if (u.hero === 3 && u.hpf < .7 && Ab.ready(u, 0)) Ab.request(sim, u, 0, u.x, u.y, null); if (u.order !== O.ATTACK || u.target !== b) { u.order = O.ATTACK; u.target = b; u.path = null; } return true; }
  if (m.go) { step(sim, u, b.x + (u.x - b.x) / d * 3, b.y + (u.y - b.y) / d * 3); return true; } const a = u.slot * 1.26, q = { x: m.x + Math.cos(a) * 2.6, y: m.y + Math.sin(a) * 2.6 }; if (dist(u, q) > 1.6) { if (!ride(sim, u, q, true)) step(sim, u, q.x, q.y); } else if (u.order === O.MOVE) u.order = O.IDLE; return true;
}
const step = (sim, u, x, y) => { if (u.order === O.MOVE && hyp(u.ox - x, u.oy - y) < 1.2) return; sim.setMove(u, x, y); };

/** how long these heroes need for the beasts of a camp, and which part of the health they have now that costs them */
function brawl(sim, c, i, H) {
  const B = []; for (const e of sim.near(c.x, c.y, 9)) if (e.camp === i) B.push(e); B.sort((a, b) => a.hp - b.hp); let dps = 0, area = 0, hp = 0, cut = 0, bite = 0, T = 0, hurt = 0;
  for (const u of H) { dps += u.dmg / u.attackTime() * (1 + u.crit * .8); hp += u.hp; cut += (1 + u.ls * 2) * (1 + .06 * u.armor); const q = sweep(u); if (q && u.mp > u.maxmp * .45) area += Ab.val(u, q.s) * (1 + u.spell); } for (const b of B) bite += b.dmg / b.bat;
  for (const b of B) { const w = Math.max(.6, Math.max(b.hp * .15, b.hp - area * (1 - b.mres)) * (1 + .06 * b.armor) / dps); T += w; hurt += bite * w; bite -= b.dmg / b.bat; } return [T, hurt * H.length / cut / hp, B];
}
/** Gold, runes and camps, for whoever is not needed in their road just now */
function errands(sim, t, p, us, them, near) {
  const J = p.jobs, [wg, wx] = WAVE(sim.time / 60), wave = wg + .4 * wx, road1 = ROAM.income * wave / (D.CLOCK ? D.CLOCK.wave : 26); for (const h of us)          /* what a wave is worth, in gold */ { const j = J[h.slot]; if (!j || j.what === 'help') continue; if (h.retreat || j.what === 'camp' && (!sim.camps[j.i].live || h.hpf < .35) || (j.what === 'gold' || j.what === 'rune') && sim.runes[j.i].kind < 0 && sim.runeT > 6 || j.what === 'hunt' && !sim.heroes[j.i].alive) J[h.slot] = null; }
  if (!sim.wave) return; let out = J.filter(j => j && j.what !== 'help').length; const most = sim.time < 150 ? 1 : ROAM.away + (them.length < us.length ? 1 : 0); if (out >= most) return;
  // meet: seconds until the soldiers of a road meet, 0 while they fight. crew: how many of us stand in it
  const meet = [0, 1, 2].map(l => { let a = 24, b = 24; for (const u of sim.units) if (u.isCreep && u.alive && u.lane === l) u.team === t ? a = Math.max(a, u.prog) : b = Math.max(b, u.prog); return Math.max(0, sim.laneLen[l].at(-1) - a - b) / 10.4; }), road = h => p.mode === 'lane' ? h.blane : p.lane, crew = l => us.filter(h => road(h) === l && !h.retreat && !(J[h.slot])).length;
  const free = us.filter(h => h.bot && !J[h.slot] && !h.retreat && h.chan <= 0 && h.hpf > .5 && dist(h, HOME[t]) > 30 && sim.time - h.lastHurtHero > 3 && !near(h, 17)), taken = new Set(J.filter(j => j && j.what !== 'help').map(j => j.what + j.i)), O = [];
  for (const h of free) {
    const l = road(h), alone = crew(l) < 2, spare = meet[l], worth = road1 / Math.max(1, crew(l)) * (p.mode === 'lane' ? 1 : .7), at = sim.lanePos(l, t, Math.max(34, p.far[l] - 6)), offer = (what, i, x, y, v, work) => { const w = secs(h, { x, y }); if (w + work > (p.drive ? 6 : 26) || sim.under(sim.peril[t], h.x, h.y, x, y) > 3) return; const back = dist(at, { x, y }) * ROAM.bend / Math.max(1, h.speed()); if (alone && w + work + back * .5 > spare + 5) return; const s = v / (w + work + 3); if (s > worth) O.push([s, h, { what, i, x, y, till: sim.time + w * 1.6 + work * 1.7 + 6 }]); };
    sim.runes.forEach((r, i) => {
      if (dist(r, HOME[1 - t]) < 60 && p.edge < 1.2) return; const w = secs(h, r); if (r.gold) { if (r.kind >= 0 || sim.runeT < w && sim.runeN % 2 === 0) offer('gold', i, r.x, r.y, 5 * (r.v || 60), 0); }
      else if (r.kind >= 0 || sim.runeT < w && sim.runeN > 0) offer('rune', i, r.x, r.y, wave * (r.kind === 2 || r.kind < 0 ? .15 + .42 * (1 - Math.min(h.hpf, h.mp / h.maxmp)) : .26), 0);
    });
    if (h.level >= 3 && h.hpf > .6) sim.camps.forEach((c, i) => {
      if (!c.live || c.saw[t] === 0 || dist(c, h) > 45 || dist(c, HOME[1 - t]) < 75 && p.edge < 1.25 || them.some(e => dist(e, c) < 18 && sim.seen(e, t))) return; const [T, cost, B] = brawl(sim, c, i, [h]); if (cost > ROAM.toll || T > 22) return; let v = 0; for (const b of B) v += b.goldB + .4 * b.xpB; offer('camp', i, c.x, c.y, v * (1 - cost * .5), T);
    });
  }
  for (const e of them) {          // somebody of theirs alone, far from their towers: whoever is free comes at them out of the woods, if they are stronger together
    if (!sim.seen(e, t) || dist(e, HOME[1 - t]) < 75 || them.some(o => o !== e && dist(o, e) < 14) || sim.builds.some(b => b.alive && b.team !== t && b.kind === K.TOWER && dist(b, e) < 15)) continue; const by = us.filter(h => !h.retreat && dist(h, e) < 16).reduce((s, h) => s + power(h), 0), i = sim.heroes.indexOf(e);
    for (const h of free) { const w = secs(h, e); if (w > (p.drive ? 4 : 8) || sim.under(sim.peril[t], h.x, h.y, e.x, e.y) > 3 || h.hpf < .7 || h.mp < h.maxmp * .4 || by + power(h) < 1.2 * power(e)) continue; const l = road(h); if (crew(l) < 2 && w > meet[l] + 4) continue; O.push([ROAM.odds * (200 + 40 * e.level) / (w + 4), h, { what: 'hunt', i, x: e.x, y: e.y, via: veil(sim, h, e), leg: 0, till: sim.time + w * 1.4 + 4 }]); }
  }
  O.sort((a, b) => b[0] - a[0]); for (const [, h, j] of O) { if (out >= most) break; if (J[h.slot] || taken.has(j.what + j.i)) continue; J[h.slot] = j; taken.add(j.what + j.i); out++; }
}
/** a hidden way that leads from u towards e and is hardly longer than the open one: its places, in the order in which u walks them. null: there is none */
function veil(sim, u, e) {
  let best = null, bd = dist(u, e) * 1.3 + 5; for (const h of sim.map.hidden || []) { if (h.kind !== 'way') continue; const L = h.line, A = L[0], B = L[L.length - 1]; for (const [a, b, back] of [[A, B, 0], [B, A, 1]]) { const out = hyp(b[0] - e.x, b[1] - e.y); if (out > 17) continue; let n = hyp(a[0] - u.x, a[1] - u.y) + out; for (let i = 1; i < L.length; i++) n += hyp(L[i][0] - L[i - 1][0], L[i][1] - L[i - 1][1]); if (n < bd) { bd = n; best = back ? [...L].reverse() : L; } } } return best;
}
/** one step of an errand. False: there is nothing left to do */
export function errand(sim, u, j) {
  if (j.what === 'camp') return camp(sim, u, j); if (j.what === 'hunt') return hunt(sim, u, j); const r = sim.runes[j.i]; if (r.kind < 0 && dist(u, r) < 2 && sim.runeT > 6) { drop(sim, u); return false; } if (dist(u, r) > .7) step(sim, u, r.x, r.y); return true;
}
/** Into the camp by its mouth, never at it through the trees. First the weakest beast, and the power that strikes them all while there are two or more */
function camp(sim, u, j) {
  const c = sim.camps[j.i]; let e = null, n = 0, x = 0, y = 0, mad = false; for (const b of sim.near(c.x, c.y, c.leash + 4)) { if (b.camp !== j.i || !b.alive) continue; n++; x += b.x; y += b.y; if (b.target === u) mad = true; if (!e || b.hp + dist(b, u) * 30 < e.hp + dist(e, u) * 30) e = b; }
  if (!e) { drop(sim, u); return false; } const door = { x: c.x + c.ox * 7.5, y: c.y + c.oy * 7.5 }, d = dist(u, e); if (!mad && !(sim.clearLine(u.x, u.y, e.x, e.y) && (u.x - c.x) * c.ox + (u.y - c.y) * c.oy > 0 && dist(u, c) < 11)) { step(sim, u, door.x, door.y); return true; }
  const q = sweep(u); if (q && n > 1 && Ab.ready(u, q.s) && u.mp > u.maxmp * .4) { const m = q.aim === AIM.ENEMY ? e : { x: x / n, y: y / n }, at = q.aim === AIM.SELF ? u : m; if (dist(u, m) < q.far && Ab.request(sim, u, q.s, at.x, at.y, q.aim === AIM.ENEMY ? e : null) === '') return true; }
  if (d > u.rng + 1 && !sim.clearLine(u.x, u.y, e.x, e.y) && !mad) { step(sim, u, door.x, door.y); return true; } if (u.order !== O.ATTACK || u.target !== e) { u.order = O.ATTACK; u.target = e; u.path = null; } return true;
}
/** After somebody who is alone, through the woods if a hidden way leads there. Once they stand before each other bots.js decides how the fight goes */
function hunt(sim, u, j) {
  const e = sim.heroes[j.i]; if (!e.alive) { drop(sim, u); return false; } if (sim.seen(e, u.team)) { j.x = e.x; j.y = e.y; } if (j.via) { while (j.leg < j.via.length && hyp(j.via[j.leg][0] - u.x, j.via[j.leg][1] - u.y) < 1.8) j.leg++; if (j.leg < j.via.length) { step(sim, u, j.via[j.leg][0], j.via[j.leg][1]); return true; } }
  if (dist(u, j) < 2) { drop(sim, u); return false; } step(sim, u, j.x, j.y); return true;
}
