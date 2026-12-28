// What each ability does. Numbers come from data.js.
import { K, AIM, SAME, HEROES, DO, TICK, TALENTS, DASH, RUSH, LEAP, BOLT, FIST, SURGE, CLAP, WINDS } from './data.js';
import { O, HOME, F, dist } from './sim.js';
const PI = Math.PI;
/** a power as this very hero has it by now, see powers() */
export const info = (u, s) => u.ab[s];
export const val = (u, s, k = 'v') => info(u, s)[k][Math.max(0, u.ranks[s] - 1)];
/** what the talents they have add. u.tal holds one number for each level of TALENTS: -1 nothing chosen yet, 0 the left one, 1 the right one, 2 both */
export const talents = u => HEROES[u.hero].tal.flatMap((t, i) => t.filter((_, k) => u.tal[i] === k || u.tal[i] === 2).map(q => q[1]));
/** the level of TALENTS whose two talents wait to be chosen from, counted from 0, or -1 */
export const waiting = u => TALENTS.findIndex((l, i) => u.level >= l && u.tal[i] < 0);
/** A hero's four powers with what the talents add to them. A range with a number for every rank always tells the one that counts now */
export function powers(u) {
  const T = talents(u), m = HEROES[u.hero].might; u.ab = HEROES[u.hero].ab.map((a, s) => {
    const p = { ...a }; if (m) for (const k of a.much) p[k] = a[k].map(n => n * m < 10 ? +(n * m).toFixed(1) : Math.round(n * m)); for (const t of T) if (t.s === s) for (const k in t) if (k !== 's') { const least = k === 'cd' ? 1 : 0, put = v => Math.max(least, +(v + t[k]).toFixed(3)); p[k] = Array.isArray(p[k]) ? p[k].map(put) : put(p[k]); }
    if (Array.isArray(p.range)) { const far = p.range; Object.defineProperty(p, 'range', { enumerable: true, get: () => far[Math.max(0, u.ranks[s] - 1)] }); } return p;
  });
}
/** nobody can begin a power in an enemy's smoke. What had begun before still happens */
export const HUSH = 'No powers inside the smoke', ready = (u, s) => u.hush <= 0 && able(u, s);
const able = (u, s) => u.ranks[s] > 0 && u.cds[s] <= 0 && u.mp >= val(u, s, 'mana') && u.alive && info(u, s).aim !== AIM.PASSIVE;

/** mana already promised to the abilities under way, apart from slot s */
const owed = (u, s) => { let m = 0; if ((u.castt >= 0 || u.fp && u.order === O.CAST) && u.cslot >= 0 && u.cslot !== s) m += val(u, u.cslot, 'mana'); for (const q of u.next) if (q.s !== s) m += val(u, q.s, 'mana'); return m; };
/** the ability becomes what the hero is doing now */
export function begin(u, q) { if (u.wind >= 0) { u.wind = -1; u.cd = 0; } Object.assign(u, { order: O.CAST, cslot: q.s, ox: q.x, oy: q.y, target: q.t, path: null }); }          // a throw that never left the hand is not held against you
/** somebody leans on a wood and points into it: a jump of no paces at all costs them nothing */
export const SHUT = 'No way through there';
/** Returns '' when accepted, otherwise why it was refused. */
export function request(sim, u, s, x, y, t) {
  const a = info(u, s); if (a.aim === AIM.PASSIVE) return a.name + ' is always on'; if (u.ranks[s] <= 0) return 'Not learned yet'; if (u.hush > 0) return HUSH; if (u.cds[s] > 0) return 'On cooldown'; if (u.mp - owed(u, s) < val(u, s, 'mana')) return 'Not enough mana';
  if (a.aim === AIM.ENEMY && (!t || t.team === u.team || t.isBuilding || !sim.canHit(u, t))) return 'Needs an enemy'; if (a.aim === AIM.ALLY && (!t || t.team !== u.team || t.kind !== K.HERO)) t = u; if (u.fp && a.aim === AIM.ENEMY && dist(u, t) > a.range + t.radius + .6) return 'Too far away'; if (u.fp && a.aim === AIM.ALLY && dist(u, t) > a.range + 1) t = u; if (u.fp && s === DASH[u.hero] && (rushes(u.hero, s) || u.hero === 7) && way(sim, u, x, y, t).d < 1) return SHUT; if (u.fp && (a.aim === AIM.POINT || a.aim === AIM.DIR && s === DASH[u.hero] && u.hero !== BONES)) { const l = Math.hypot(x - u.x, y - u.y); if (l > a.range) { x = u.x + (x - u.x) * a.range / l; y = u.y + (y - u.y) * a.range / l; } }
  if (a.aim === AIM.MAP) ({ x, y } = rootSpot(sim, u, x, y)); if (s === 3 && u.hero === ROWAN && !quarry(sim, u, u.x, u.y)) return 'Nobody in sight'; if (u.chan > 0) sim.stay(u); const q = { s, x, y, t }, i = u.next.findIndex(n => n.s === s);
  // One at a time: a press while another ability winds up, or waits for your feet to touch down, takes its turn after it. Asking again for the same one only moves its aim
  if (u.castt >= 0 && u.cslot === s) { u.cx = x; u.cy = y; u.ct = t; } else if (i >= 0) u.next[i] = q; else if (u.castt >= 0 || u.next.length || u.fp && u.order === O.CAST && u.cslot !== s) u.next.push(q); else begin(u, q); return '';
}
export function approach(sim, u) {
  const s = u.cslot, a = info(u, s); if (!ready(u, s)) { if (u.hush > 0 && u.player) sim.ev('cast_try', s, HUSH); u.order = O.IDLE; return; } const unit = a.aim === AIM.ENEMY || a.aim === AIM.ALLY;
  if (unit) { if (!u.target || !u.target.alive || a.aim === AIM.ENEMY && !sim.canHit(u, u.target)) { u.order = O.IDLE; return; } u.ox = u.target.x; u.oy = u.target.y; }
  const d = Math.hypot(u.ox - u.x, u.oy - u.y); if (a.aim !== AIM.DIR && a.aim !== AIM.SELF && a.aim !== AIM.MAP && d > a.range + (u.fp ? 2.5 : .4)) { if (u.fp) { u.order = O.IDLE; return; } sim.walkTo(u, u.ox, u.oy); return; } if (a.aim !== AIM.SELF && d > .05 && !u.fp) u.face = PI / 2 - Math.atan2(u.oy - u.y, u.ox - u.x);
  u.castp = +(Math.max(1, Math.round((a.point ?? .2) / TICK)) * TICK).toFixed(2); u.castt = u.castp - .01; u.cx = u.ox; u.cy = u.oy; u.ct = u.target;          // from here on it keeps its own aim, so an order given meanwhile cannot bend it
  u.cn++; u.cs2 = s; u.act = 10; u.actLen = 10.55; sim.ev('castfx', u.x, u.y, u.hero, s, u.player, u.id, u.castp, u.cx, u.cy, u.ct ? u.ct.id : -1);          // 10+ marks a cast animation. The event: where, who, which power, yours or not, their id, seconds until it leaves, where to and at whom
}
function area(sim, u, x, y, r, dmg, stun = 0, slow = 0, slowT = 0) { for (const e of sim.near(x, y, r)) { if (e.team === u.team || e.isBuilding || sim.spared(u, e)) continue; if (stun) sim.stunUnit(e, stun); if (slow) sim.slowUnit(e, slow, slowT); sim.damage(u, e, dmg * (1 + u.spell), 1); } }
/** help or harm that runs outwards from u, `speed` paces a second: whoever stands within r now is reached when the ring gets that far, wherever he has got to by then */
function ring(sim, u, r, speed, f) { const { x, y } = u; for (const e of sim.near(x, y, r)) if (!e.isBuilding) sim.wait(u, Math.hypot(e.x - x, e.y - y) / speed, () => { if (e.alive) f(e); }); }
function shot(sim, u, eff, dx, dy, a, speed, dmg, pierce, vis, v2 = 0, r = a.r, grow = 0) { const x = u.x + dx * .8, y = u.y + dy * .8, h = sim.hAt(x, y) + 1.1, wide = r + grow * a.range, end = eff === 'fireball' ? 0 : Math.min(r, a.run ?? r) + grow * a.range, p = { x, y, px: x, py: y, h, ph: h, dx, dy, left: a.range + end, end, wide, r, speed, dmg, pierce, eff, src: u, team: u.team, vis, v2, grow, back: .8, hit: new Set(), dead: false, tgt: null }; sim.projs.push(p); return p; }          // back: in its first tick it also takes whoever stands between it and the caster. end: so far does it run out after its range, getting narrower from wide to nothing: r, or run where the power says so (what bursts does not)
/** follow: the unit it stays with. The event ends with whose it is (team, and whether the player cast it) and where the caster stood */
function zone(sim, u, eff, x, y, r, first, every, life, v, v2 = 0, follow = null) { const z = { x, y, r, t: 0, next: first, every, life, eff, src: u, v, v2, follow, dead: false }; sim.zones.push(z); sim.ev('zone', eff, x, y, r, first, life, follow ? follow.id : -1, u.team, u.player, u.x, u.y, u.id); return z; }
/** fx: what it looks like when he runs into somebody. A dash hurts and stuns only if its caster says so afterwards */
const dash = (u, dx, dy, d, speed, fx = 'slamhit') => { u.dashT = d / speed; u.dvx = dx * speed; u.dvy = dy * speed; u.dashHit = new Set(); u.dashStun = 0; u.dashFx = fx; };
/** is this the power with which that hero runs along the ground, to the place they point at? The skeleton's wave always goes its whole way */
export const rushes = (h, s) => !!RUSH[h] && DASH[h] === s;
/** how far the jump a goes if u points l paces away: that far, but 3 paces at least. A charge goes on behind the enemy t it is aimed at, or somebody who flees would never be met. give: a place so little out of reach is reached all the same */
export const howFar = (a, l, u, t, give = 0) => Math.max(Math.min(a.range, Math.max(3, l, a.through && t && t.alive && t.team !== u.team && !t.isBuilding ? dist(u, t) + a.through : 0)), l <= a.range + give ? l : 0);
/** That much is given to people. Their hand lets go, the jump winds up, and meanwhile they may walk away from the mark they saw: they come down there all the same */
const STRAY = 2;
/** off they go, the way run() has found: a hair less than that, or rounding could put them into the wall behind it */
const off = (u, dx, dy, { d, sec }, fx) => { dash(u, dx, dy, d, Math.max(0, d - 1e-6) / sec, fx); u.dashT = sec - .01; };
/** How far aside somebody turns at the most who runs along the ground or leaps, and in which steps, as angles. most: 0 would let them go straight on only, whatever stands there */
const ASIDE = { most: PI / 4, step: PI / 45 };
/** how far the line from u along the angle a is open, l paces at the most, less a hand's breadth before the wall. Every square it touches counts, not only those in which half a tick ends, or the mark would jump to and fro with every tremble of a hand */
const open = (sim, u, a, l) => {
  const x = Math.cos(a), y = Math.sin(a), X = 1 / Math.max(1e-9, Math.abs(x)), Y = 1 / Math.max(1e-9, Math.abs(y)); let i = Math.floor(u.x), j = Math.floor(u.y), s = (x > 0 ? i + 1 - u.x : u.x - i) * X, t = (y > 0 ? j + 1 - u.y : u.y - j) * Y;
  for (;;) { const d = Math.min(s, t); if (!(d < l)) return l; if (s < t) { i += x > 0 ? 1 : -1; s += X; } else { j += y > 0 ? 1 : -1; t += Y; } if (sim.solid(i + .5, j + .5)) return Math.max(0, d - .3); }
};
/** The way of a run along the ground or a leap towards (ax, ay): straight on, or past the trees and walls that stand before that place, whichever comes nearest to it. t: the enemy it is aimed at. keep: the way they were shown last, or only its side. It holds until another one is clearly better, or a mark would flit from one side of a tree to the other. { x, y: which way, d: how far, sec: how long, side: 0 straight on, 1 or -1 past something } */
export function way(sim, u, ax, ay, t = null, keep = 0, give = 0) {
  const L = Math.hypot(ax - u.x, ay - u.y), a = L < .05 ? PI / 2 - u.face : Math.atan2(ay - u.y, ax - u.x), far = howFar(info(u, DASH[u.hero]), L, u, t, give), at = Math.min(far, Math.max(3, L)), v = RUSH[u.hero], kept = keep.side ?? keep, bonus = side => side && side === kept ? 2.5 : 0; let best, least = 1e9;
  const look = (b, side) => { const x = Math.cos(b), y = Math.sin(b), clear = kept && !side ? Math.min(open(sim, u, b - .02, far), open(sim, u, b, far), open(sim, u, b + .02, far)) : open(sim, u, b, far), go = l => v ? run(sim, u, x, y, Math.min(l, clear), v) : run(sim, u, x, y, Math.min(l, clear), LEAP.speed, LEAP.least), w = Math.abs(b - a), k = at * Math.cos(w); let q = go(far); while (q.d > 0 && tight(sim, u.x + x * q.d, u.y + y * q.d)) q = go(q.d - .6); const c = Math.hypot(at * Math.sin(w), k - Math.min(k, q.d)) + w - bonus(side) + (bonus(side) && !(x * keep.x + y * keep.y > .9999) ? 1 : 0); if (c < least) { least = c; best = { ...q, x, y, side }; } };          // c: how far from the place the way passes, or ends
  look(a, 0); if (least > .7) for (const side of [1, -1]) for (let i = 1; ; i++) { const b = (Math.round(a / ASIDE.step) + side * i) * ASIDE.step, w = Math.abs(b - a); if (w > ASIDE.most || at * Math.sin(w) + w - bonus(side) >= least) break; look(b, side); } return best;
}
/** along the ground towards (ax, ay) */
const rush = (sim, u, ax, ay, t, fx) => { const q = way(sim, u, ax, ay, t, 0, u.fp ? STRAY : 0); off(u, q.x, q.y, q, fx); return q; };
/** hurled or dragged, for t seconds at (vx, vy): whatever they were doing is over */
const fling = (e, vx, vy, t) => { if (e.wave > 0 || e.aloft > 0) return; e.knockT = t; e.dvx = vx; e.dvy = vy; e.wind = e.castt = -1; e.dashT = e.dashDmg = 0; e.leap = null; };
/** Lightning that jumps to the nearest enemy it has not touched yet. first: seconds from the hand to the first of them, hop: from each to the next, weaker: what is left of it each time */
export const ARC = { first: .1, hop: .25, weaker: .93 };
/** A spark that leaps to the nearest enemy it has not touched yet, n of them at most, all in one moment and none weaker than the one before. by: the thing of the shop it comes from. One event carries its whole path: whoever carries that, then everyone struck, in order */
export function chain(sim, u, t, n, gap, dmg, by) {
  const path = [[u.x, u.y]], hit = new Set(); while (t) { path.push([t.x, t.y]); hit.add(t.id); sim.damage(u, t, dmg, 1, false, by); let next = null, bd = 1e9; if (hit.size < n) for (const e of sim.near(t.x, t.y, gap)) { if (e.team === u.team || e.isBuilding || hit.has(e.id) || !sim.canHit(u, e)) continue; const d = dist(e, t); if (d < bd) { bd = d; next = e; } } t = next; } sim.ev('chain', path, u.player, by);
}

/** how long a leap of d paces takes, in whole ticks: the farther, the longer, or nobody could follow it with their eyes */
export const air = d => Math.max(Math.round(LEAP.least / TICK), Math.round(d / LEAP.speed / TICK)) * TICK;
/** Where a leap towards a spot comes down: 3 paces away or more, and on this side of the first wall, like any other dash, or past it (way). The bots choose with it, and it is shown while you aim. */
export function leapSpot(sim, u, ax, ay, keep, give) {
  const w = way(sim, u, ax, ay, null, keep, give); return { ...w, way: w, dx: w.x, dy: w.y, x: u.x + w.x * w.d, y: u.y + w.y * w.d };
}
/** the end of a leap: called when the dash behind it runs out */
export function land(sim, u) { const { v, slow, r } = u.leap; u.leap = null; sim.fx('leapland', u.x, u.y, r); area(sim, u, u.x, u.y, r, v, 0, SAME.leap.slow, slow); }
/** the place l paces behind somebody. Where a wood or a wall fills it, the nearest one round them from which a blade gets through */
const back = (sim, t, l) => { for (const q of [0, .5, -.5, 1, -1, 1.5, -1.5, 2, -2, 2.6, -2.6, 3.14]) { const x = t.x - Math.sin(t.face + q) * l, y = t.y - Math.cos(t.face + q) * l; if (!sim.solid(x, y) && sim.clearLine(t.x, t.y, x, y)) return { x, y }; } return { x: t.x - Math.sin(t.face) * l, y: t.y - Math.cos(t.face) * l }; };
export const blink = (sim, u, x, y) => { sim.ev('blink', u.x, u.y, u.id, 0); const p = ground(sim, x, y); u.x = u.px = p.x; u.y = u.py = p.y; sim.ev('blink', u.x, u.y, u.id, 1); };

// ---------------------------------------------------------------- Sable's night
/** how much faster they walk unseen, how soon the smoke hides them, how far a tower sees everything, and where the rear 140 degrees of somebody begin. near, hear: from how far the one they are after sees something shimmer (by difficulty) and hears something */
export const NIGHT = { ms: .12, smoke: .5, see: 12, rear: Math.cos(PI * 11 / 18), near: [9, 5, 5], hear: 8 };
/** nobody of the other side sees them */
export const unseen = u => u.invis > 0 && !u.bare;
/** Every tick while a power winds up: one that is meant for an enemy keeps to the place where they were last seen */
export const lastSeen = u => { const t = u.ct; if (t && info(u, u.cslot).aim === AIM.ENEMY && !unseen(t)) { u.cx = t.x; u.cy = t.y; } };
/** a blow or a power gives them away, and the cloak has to close all over again */
export const uncover = u => { u.invis = u.quiet = 0; };
/** how plainly the player makes out an enemy whom nobody sees: 0 not at all, 1 as well as it gets. It only depends on how near they are, so it comes and goes softly and never blinks */
export const shimmer = (sim, u) => { const p = sim.player; if (!p || !p.alive || !u.alive || u.team === p.team || !unseen(u)) return 0; const R = NIGHT.near[sim.diff] ?? 5; return Math.min(1, Math.max(0, (R - dist(u, p)) / (R * .45))); };
export const behind = (u, t) => { const x = u.x - t.x, y = u.y - t.y; return x * Math.sin(t.face) + y * Math.cos(t.face) < NIGHT.rear * Math.hypot(x, y); };
/** what a blow of Sable's counts for: more from behind, except on walls */
export function stab(sim, u, t) { if (u.ranks[1] <= 0 || t.isBuilding || !behind(u, t)) return 1; const l = dist(u, t) || 1; sim.fx('stab', t.x + (u.x - t.x) / l * t.radius, t.y + (u.y - t.y) / l * t.radius, 1, t.id, t.face); return 1 + val(u, 1); }
/** A person's blade that finds nobody it could aim at still cuts somebody unseen who stands right before it, just as a thrown one would */
export const brush = (sim, u) => sim.heroes.find(e => e.team !== u.team && e.alive && unseen(e) && sim.inRange(u, e, .3) && Math.cos(Math.atan2(e.x - u.x, e.y - u.y) - u.face) > .6) || null;
/** seconds without a blow or a power until the cloak has closed. An enemy's takes twice as long on the easiest level */
export const closing = (sim, u) => (u.haze > 0 ? NIGHT.smoke : u.ranks[1] > 0 ? val(u, 1, 'v2') : Infinity) * (u.team === 1 && sim.diff === 0 ? 2 : 1);
/** Every tick of Sable's life. Once closed, in the smoke too, the cloak stays closed until they strike or cast: being hurt does not open it. Whoever has not learned it yet is only gone as long as the smoke is round them */
export function cloak(sim, u) {
  u.bare = sim.watched(u); u.quiet += TICK; if (u.quiet < closing(sim, u) - 1e-6) return; if (u.invis <= 0) sim.fx('cloak', u.x, u.y, 1, u.id, +sim.seen(u, 1 - u.team)); u.quiet = 99; u.invis = Math.max(u.invis, .12);
  if (u.ranks[1] > 0 && !u.bare) sim.heal(u, u.maxhp * val(u, 1, 'v3') * TICK);
}

/** how far the cloak has closed, for its picture on the belt: 1 is unseen, -1 means that a tower or the fountain looks on and sees through it. null: there is no cloak to speak of */
export const veiled = (sim, u) => u.hero !== 4 || !u.alive || u.ranks[1] <= 0 && u.haze <= 0 && u.invis <= 0 ? null : u.bare ? -1 : u.invis > 0 ? 1 : Math.min(.99, u.quiet / closing(sim, u));

// ---------------------------------------------------------------- Rowan's grove
const ROWAN = 11;
/** how long his trees stay awake, from how far they still come back to him, how long the way through the roots takes, how far it keeps from the enemy's fountain, how many paces the stag covers in a second, and how long it takes shape and rears up before its first leap. bat: seconds from one blow of a tree to the next, grow: how much harder every leap of the stag is */
export const GROVE = { life: 40, stray: 18, walk: 3, shy: 15, stag: 46, rear: .5, grow: 1.06, bat: 1 };
/** where the roots come up when he points at a spot: on open ground, and never in the water of the enemy's fountain */
export function rootSpot(sim, u, x, y) { const h = HOME[1 - u.team]; if (Math.hypot(x - h.x, y - h.y) < GROVE.shy) { const k = 1 - (GROVE.shy + .5) / Math.hypot(h.x, h.y); x = h.x * k; y = h.y * k; } return sim.openNear(x, y); }
/** whom the stag goes for from a spot: the nearest enemy his side can see and it has not touched yet, however far away. Beasts and walls are none of its business */
export function quarry(sim, u, x, y, hit) { let best = null, bd = 1e9; for (const e of sim.units) { if (!e.alive || e.team !== 1 - u.team || e.isBuilding || hit && hit.has(e.id) || !sim.canHit(u, e)) continue; const d = Math.hypot(e.x - x, e.y - y); if (d < bd) { bd = d; best = e; } } return best; }
/** the trees that are awake and his, within r paces of him */
export const grove = (sim, u, r = 1e9) => sim.units.filter(p => p.alive && p.pet === u && dist(p, u) <= r);
/** He steps out of the ground at the other end, and the trees that stood beside him with him. Only now it costs him anything: whoever is stopped on the way has lost nothing but time */
export function arrive(sim, u, w) {
  const near = grove(sim, u, 6); if (u.mp < val(u, 1, 'mana')) return; u.mp -= val(u, 1, 'mana'); u.cds[1] = val(u, 1, 'cd') * (1 - u.cdr); load(sim, u); const ox = u.x, oy = u.y; blink(sim, u, w.x, w.y);
  for (const p of near) { const q = sim.openNear(u.x + p.x - ox, u.y + p.y - oy); Object.assign(p, { x: q.x, y: q.y, px: q.x, py: q.y, path: null, target: null, think: 0 }); } sim.ev('walked', u.id, u.x, u.y, near.length);
}

/** a power of whoever carries a flint loads one more bolt for their next blow */
const load = (sim, u) => { if (!u.does.has('flint')) return; const F = DO.flint; u.sparks = Math.min(F.most, (sim.time < u.sparkT ? u.sparks : 0) + 1); u.sparkT = sim.time + F.t; sim.did('loaded', u, null, u.sparks); };
// ---------------------------------------------------------------- the four elements
const BONES = 12, NAMES = ['fire', 'water', 'earth', 'air'], might = u => HEROES[u.hero].might;
/** The bolt that just left his hand takes the element whose turn it is, and the next one gets ready. False: this is somebody else */
export function charge(sim, u, x, y) { if (u.hero !== BONES) return false; const p = sim.projs.at(-1); p.elem = u.elem; p.vis = 30 + u.elem; u.elem = u.elem + 1 & 3; sim.ev('shot', x, y, u.kind, u.hero, u.player, p.elem); return true; }
/** what a bolt does to somebody besides the blow (d). Walls and your own feel nothing of it */
export function touch(sim, u, t, d, elem) {
  if (t.isBuilding || t.team === u.team) return; const sip = d * BOLT.drink; d *= might(u); sim.by = u; sim.fx('bolt' + NAMES[elem], t.x, t.y, 1, t.id);
  if (elem === 0) { if (t.alive) (t.dots ||= []).push({ t: BOLT.sec + .05, next: 1, dmg: d * BOLT.burn / BOLT.sec, src: u, fx: 'smoulder', by: 'bolt' }); } else if (elem === 1) { sim.heal(u, sip); if (u.player) sim.ev('heal', u.x, u.y, sip | 0); } else if (elem === 2) { if (t.alive) sim.stunUnit(t, BOLT.jolt); } else gust(sim, u, t, d * BOLT.leap, BOLT.n, new Set([t.id])); sim.by = null;
}
/** The wind in a bolt goes on to the nearest enemy who has not felt it yet, n more of them at most. It wakes no beasts that were left alone */
function gust(sim, u, o, dmg, n, hit) {
  if (n <= 0) return; let t = null, bd = BOLT.hop; for (const e of sim.near(o.x, o.y, BOLT.hop)) { if (e.team === u.team || e.team === 2 && o.team !== 2 || e.isBuilding || hit.has(e.id) || !sim.canHit(u, e)) continue; const d = dist(e, o); if (d < bd) { bd = d; t = e; } } if (!t) return; hit.add(t.id);
  const h = sim.hAt(o.x, o.y) + 1.2 + o.high; sim.projs.push({ x: o.x, y: o.y, px: o.x, py: o.y, h, ph: h, tgt: t, src: u, team: u.team, speed: BOLT.gust, dmg, n: n - 1, hit, from: o.id, eff: 'gust', vis: 33, elem: 3, attack: false, dead: false });
}
/** behind the fist the ground catches fire, one patch after the other. lit: how far from its start the next one is */
export function trail(sim, p) { const far = info(p.src, 0).range - p.left; sim.by = p.src; for (; p.lit <= far; p.lit += FIST.gap) { const x = p.x - p.dx * (far - p.lit), y = p.y - p.dy * (far - p.lit); if (Math.abs(x) < F.H - 2 && Math.abs(y) < F.H - 2) zone(sim, p.src, 'scorch', x, y, p.r, 0, .1, FIST.burn, p.v2).hot = p.hot; } feed(sim, p.src, 'fire', p.x, p.y, p.r); sim.by = null; }
/** how far the wave gets before the first wall, and how long that takes, in whole ticks. Whoever else runs along the ground, or leaps, asks with their own speed and their own shortest time */
export function run(sim, u, dx, dy, far, speed = SURGE.speed, least = SURGE.least) { for (let d = far; d > 0; d -= .6) { const n = Math.max(Math.round(least / TICK), Math.round(d / speed / TICK)); let i = 1; while (i <= 2 * n && !sim.solid(u.x + dx * d * i / n / 2, u.y + dy * d * i / n / 2)) i++; if (i > 2 * n) return { d, sec: n * TICK }; } return { d: 0, sec: least }; }
/** Every tick of High Water. Enemies in its way are hurt once and go where it goes, unless a wall stops them; friends are healed once */
export function wash(sim, u) {
  const a = info(u, 1), amp = 1 + u.spell, dx = u.dvx * TICK, dy = u.dvy * TICK, step = Math.hypot(dx, dy); u.wave = Math.max(0, u.dashT); sim.by = u; feed(sim, u, 'water', u.x, u.y, a.r);
  for (const e of sim.near(u.x, u.y, a.r)) {
    if (e === u || e.isBuilding || e.wave > 0 || sim.spared(u, e, u.dashHit)) continue; const first = !u.dashHit.has(e.id); if (first) { u.dashHit.add(e.id); e.tow = 0; sim.fx('washed', e.x, e.y, 1, e.id); }
    if (e.team === u.team) { if (first) { sim.heal(e, val(u, 1, 'v2') * amp); sim.ev('heal', e.x, e.y, val(u, 1, 'v2') * amp | 0); } continue; } if (first) sim.damage(u, e, val(u, 1) * amp, 1); if (!e.alive) continue;
    sim.slowUnit(e, SURGE.slow, SURGE.slowT); if (e.kind === K.BOSS || e.aloft > 0 || person(e) && e.tow + step > SURGE.tow + .01) continue; if (e.chan > 0) sim.stay(e, 1); fling(e, 0, 0, 2 * TICK - .01); e.path = null; e.stray = true; if (!sim.solid(e.x + dx, e.y + dy) && !sim.solid(e.x + dx / 2, e.y + dy / 2)) { e.x += dx; e.y += dy; e.tow += step; }
  } sim.by = null;
}
/** pushed straight towards the middle, or as far as there is room */
function shove(sim, e, z) { const d = dist(e, z), far = d - CLAP.left; if (far <= 0) { fling(e, 0, 0, CLAP.shove - .01); return; } const dx = (z.x - e.x) / d, dy = (z.y - e.y) / d; let k = 0; while (k < far && !sim.solid(e.x + dx * Math.min(far, k + .4), e.y + dy * Math.min(far, k + .4))) k = Math.min(far, k + .4); fling(e, dx * k / CLAP.shove, dy * k / CLAP.shove, CLAP.shove - .01); }

/** nowhere for u to end a jump: too deep among the trees or too close to a wall to stand there, or off the field. They would be pushed away from it at once, and not come to a stand where the mark was */
const tight = (sim, x, y) => Math.abs(x) > F.H - 3.1 || Math.abs(y) > F.H - 3.1 || sim.wall(x, y, [0, 0, 0]) > .36;
/** Open ground somebody can also walk away from: single free spots between trees do not count */
export function ground(sim, x, y) { const E = F.H - 3.6; x = Math.max(-E, Math.min(E, x)); y = Math.max(-E, Math.min(E, y)); for (let r = 0; r < 14; r++) for (let i = 0; i < (r ? 12 : 1); i++) { const q = i * PI / 6, X = x + Math.cos(q) * r * .6, Y = y + Math.sin(q) * r * .6; if (!sim.solid(X, Y) && !(sim.solid(X - 1, Y) && sim.solid(X + 1, Y) && sim.solid(X, Y - 1) && sim.solid(X, Y + 1))) return { x: X, y: Y }; } return sim.openNear(x, y); }
/** the whirlwind stays on the map and away from their fountain, so nobody is caught in there */
function keep(u, q) { const E = F.H - 3, h = HOME[1 - u.team], d = Math.hypot(q.x - h.x, q.y - h.y), R = WINDS.shy; if (d < R) { const k = R / (d || 1), on = v => Math.sqrt(R * R - (E - Math.abs(v)) ** 2); q.x = h.x + (d ? q.x - h.x : -h.x / F.H) * k; q.y = h.y + (d ? q.y - h.y : -h.y / F.H) * k; if (Math.abs(q.x) > E) q.y = h.y + Math.sign(q.y - h.y || -h.y) * on(h.x); else if (Math.abs(q.y) > E) q.x = h.x + Math.sign(q.x - h.x || -h.x) * on(h.y); } q.x = Math.max(-E, Math.min(E, q.x)); q.y = Math.max(-E, Math.min(E, q.y)); }
/** does a person play this one? Whoever does must never be moved about by the wind: it holds them where they are, and it slows them where it would pull others in */
const person = e => e.fp || e.player && !e.bot;
/** his whirlwind takes in what comes near its middle, each element once */
function feed(sim, u, what, x, y, r) { const s = u.storm; if (!s || s[what] || Math.hypot(s.x - x, s.y - y) > r + WINDS.eye) return; s[what] = sim.time; sim.fx('storm' + what, s.x, s.y, s.r); }
/** it is over. Whoever is still in the air falls now */
function lull(sim, u) { u.storm.t = 0; sim.ev('windsend', u.id, u.storm.x, u.storm.y); u.storm = null; }
/** whom a whirlwind goes for when nobody points the way: the nearest hero his side can see, rather one it may lift */
export function mark(sim, u, s) { let t = null, bd = 1e9; for (const h of sim.heroes) { if (h.team === u.team || h.bath || !sim.canHit(u, h)) continue; const d = dist(h, s) + (h.aloft > 0 || h.calm > sim.time ? 9 : 0); if (d < bd) { bd = d; t = h; } } return t; }
/** Every tick of a whirlwind, also when he has fallen: then it finds its own way */
export function blow(sim, u) {
  const s = u.storm, W = WINDS; s.px = s.x; s.py = s.y; s.age += TICK; s.t -= TICK; if (s.t <= 1e-6) { lull(sim, u); return; }
  if (u.bot || !u.alive) { const t = mark(sim, u, s); if (t) { s.tx = t.x; s.ty = t.y; } } else { const d = Math.hypot(s.tx - u.x, s.ty - u.y); if (d > W.leash) { s.tx = u.x + (s.tx - u.x) * W.leash / d; s.ty = u.y + (s.ty - u.y) * W.leash / d; } }
  const dx = s.tx - s.x, dy = s.ty - s.y, L = Math.hypot(dx, dy), v = Math.min(W.speed, L * 6) / (L || 1), ax = dx * v - s.vx, ay = dy * v - s.vy, m = Math.min(1, W.haste * TICK / (Math.hypot(ax, ay) || 1)); s.vx += ax * m; s.vy += ay * m; s.x += s.vx * TICK; s.y += s.vy * TICK; keep(u, s);
  if (s.age < W.first - 1e-6 || sim.winner >= 0) return; const bite = (s.next -= TICK) <= 1e-6; if (bite) s.next += .5; sim.by = u;
  for (const e of sim.near(s.x, s.y, s.r)) {
    if (e.isBuilding || e.wave > 0) continue; if (e.team === u.team) { if (bite && s.water) sim.heal(e, s.v * W.water * .5); continue; } if (sim.spared(u, e, s)) continue; if (bite) sim.damage(u, e, s.v * .5 * (s.fire ? W.fire : 1), 1);
    if (!e.alive || e.kind === K.BOSS || e.bath || e.aloft > 0 || e.dashT > 0 || e.knockT > 0) continue; const d = dist(e, s);
    if (d < W.eye && sim.time >= e.calm) hoist(sim, u, s, e); else if (person(e)) sim.slowUnit(e, W.hold, .15); else if (d > .3) { const k = Math.min(d, W.draw * (2 - d / s.r) * TICK) / d, x = e.x + (s.x - e.x) * k, y = e.y + (s.y - e.y) * k; if (!sim.solid(x, y)) { e.x = x; e.y = y; } else if (!sim.solid(x, e.y)) e.x = x; else if (!sim.solid(e.x, y)) e.y = y; }
  } sim.by = null;
}
/** up they go. Whatever they were doing is over, and nobody stays hidden in there */
function hoist(sim, u, s, e) { const sec = WINDS.up + WINDS.down; uncover(e); if (e.chan > 0) sim.stay(e, 1); Object.assign(e, { aloft: sec + TICK, gale: { src: u, s, x: s.x, y: s.y, r: dist(e, s), n: 0 }, spin: Math.atan2(e.y - s.y, e.x - s.x), wind: -1, castt: -1, dashDmg: 0, leap: null, roar: 0, path: null, stray: true }); sim.fx('lifted', e.x, e.y, sec, e.id); }
/** Every tick in the air: round the middle of the wind that holds them, then out of it and down, always on ground they can leave again. A person in a headset is only held where they stand */
export function whirl(sim, e) {
  const W = WINDS, g = e.gale, s = g.s, held = person(e); uncover(e);
  if (!g.n && (s.t <= 0 || e.aloft <= W.down + 1e-6)) { e.aloft = Math.min(e.aloft, W.down); g.n = g.left = Math.max(1, Math.round(e.aloft / TICK)); g.high = e.high; g.stone = s.stone; g.dmg = s.fall * (s.fire ? W.fire : 1); const q = e.spin + .9, p = ground(sim, g.x + Math.cos(q) * W.far, g.y + Math.sin(q) * W.far); e.dvx = (p.x - e.x) / g.n; e.dvy = (p.y - e.y) / g.n; }
  e.aloft -= TICK; if (!g.n) { g.x = s.x; g.y = s.y; e.spin += W.spin * TICK; if (held) return; g.r += Math.max(-.12, Math.min(.12, W.ring - g.r)); const E = F.H - 2; e.x = Math.max(-E, Math.min(E, s.x + Math.cos(e.spin) * g.r)); e.y = Math.max(-E, Math.min(E, s.y + Math.sin(e.spin) * g.r)); e.high = Math.min(W.high, e.high + W.high * TICK / .3); return; }
  g.left--; if (!held) { e.x += e.dvx; e.y += e.dvy; const k = 1 - g.left / g.n; e.high = g.high * (1 - k * k); } if (g.left > 0) return;
  e.aloft = 0; e.high = 0; e.gale = null; e.calm = sim.time + W.calm; e.path = null; sim.by = g.src; sim.fx('dropped', e.x, e.y, 1.6, e.id, +!!g.stone); if (g.stone) sim.stunUnit(e, W.stone); sim.damage(g.src, e, g.dmg, 1); sim.by = null;
}
/** whoever dies up there comes down all the same */
export function sink(sim, e) { e.phigh = e.high; e.high = Math.max(0, e.high - WINDS.high * TICK / WINDS.down); if (e.phigh > 0 && e.high <= 0) sim.fx('dropped', e.x, e.y, 1.6, e.id, 0); }

export const fire = (sim, u, s, ax, ay, t) => { sim.by = u; cast(sim, u, s, ax, ay, t); sim.by = null; }, projHit = (sim, p, e) => { sim.by = p.src; struck(sim, p, e); sim.by = null; }, zoneHit = (sim, z) => { sim.by = z.src; works(sim, z); sim.by = null; };          // whatever is reported in the meantime is theirs
function cast(sim, u, s, ax, ay, t) {
  if (s < 0 || !able(u, s)) return; const a = info(u, s); if (a.aim === AIM.ENEMY && (!(t && t.alive && t.wave <= 0) || dist(u, t) > a.range + t.radius + 4)) return;          // they fell, or came home, while you wound up: it costs you nothing
  const v = val(u, s), key = HEROES[u.hero].key + s, amp = 1 + u.spell; u.mp -= val(u, s, 'mana'); u.cds[s] = val(u, s, 'cd') * (1 - u.cdr); u.foughtAt = sim.time;
  if (key !== 'rowan1') load(sim, u);
  let L = Math.hypot(ax - u.x, ay - u.y), dx = (ax - u.x) / L, dy = (ay - u.y) / L; if (L < .05) { const q = PI / 2 - u.face; dx = Math.cos(q); dy = Math.sin(q); } uncover(u); const give = u.fp ? STRAY : 0, hop = howFar(a, L, u, t, give);
  if (u.hero === 6 && u.ranks[2] > 0) { u.fever = Math.min(SAME.fever.most, u.fever + 1); u.feverT = SAME.fever.life; sim.fx('fever', u.x, u.y, u.fever); }
  switch (key) {
    case 'garrun0': shot(sim, u, 'shockwave', dx, dy, a, 20, v, true, 20); break;
    case 'garrun1': rush(sim, u, ax, ay, t); u.dashDmg = v * amp; u.dashStun = val(u, s, 'v2'); sim.fx('dash', u.x, u.y, 1.5); break;
    case 'garrun2': u.shield = v; u.shieldT = SAME.stoneskin.life; sim.fx('shield', u.x, u.y, 1.8); break;
    case 'garrun3': { const stun = val(u, s, 'v2'); sim.fx('worldbreaker', u.x, u.y, a.r); ring(sim, u, a.r, 30, e => { if (e.team === u.team || sim.spared(u, e)) return; sim.stunUnit(e, stun); sim.damage(u, e, v * amp, 1); }); break; }
    case 'wrenna0': shot(sim, u, 'pierce', dx, dy, a, 38, v, true, 21); break;
    case 'wrenna1': rush(sim, u, ax, ay, t); u.nextBonus = v; sim.fx('tumble', u.x, u.y); break;
    case 'wrenna2': u.asT = SAME.quickdraw.life; u.asB = v; sim.fx('quick', u.x, u.y, 1.4); break;
    case 'wrenna3': zone(sim, u, 'arrows', ax, ay, a.r, SAME.arrows.first, SAME.arrows.every, SAME.arrows.life, v); break;
    case 'cindra0': shot(sim, u, 'fireball', dx, dy, a, 21, v, false, 22, 0, 1.1).burst = a.r; break;
    case 'cindra1': zone(sim, u, 'pillar', ax, ay, a.r, SAME.pillar.first, 9, SAME.pillar.life, v, val(u, s, 'v2')); break;
    case 'cindra2': { const fx = u.x, fy = u.y; blink(sim, u, u.x + dx * hop, u.y + dy * hop); zone(sim, u, 'burn', fx, fy, a.r, SAME.burn.first, SAME.burn.every, SAME.burn.life, v); break; }
    case 'cindra3': zone(sim, u, 'starfall', ax, ay, a.r, SAME.starfall.first, 9, SAME.starfall.life, v); break;
    case 'maelis0': sim.fx('tide', ax, ay, a.r); for (const e of sim.near(ax, ay, a.r)) if (e.team === u.team && !e.isBuilding) { sim.heal(e, v * amp); sim.ev('heal', e.x, e.y, v * amp | 0); } break;
    case 'maelis1': shot(sim, u, 'undertow', dx, dy, a, 21, v, false, 23, val(u, s, 'v2')); break;
    case 'maelis2': { const w = t && t.alive ? t : u; const q = SAME.bubble; w.shield = v * (1 + u.spell * q.spell); w.shieldT = q.life; w.haste = w.hasteT > q.life ? Math.max(w.haste, q.haste) : q.haste; w.hasteT = Math.max(w.hasteT, q.life); sim.fx('bubble', w.x, w.y, 1.8); break; }
    case 'maelis3': zone(sim, u, 'monsoon', u.x, u.y, a.r, SAME.monsoon.first, SAME.monsoon.every, SAME.monsoon.life, v, 0, u); break;
    case 'sable0': if (t && unseen(t)) { blink(sim, u, ax, ay); u.target = null; } /* they vanished meanwhile: Sable stands where they stood, and nothing tells where they are now */ else if (t && t.alive) { const p = back(sim, t, t.radius + 1.2); blink(sim, u, p.x, p.y); u.face = u.pface = PI / 2 - Math.atan2(t.y - u.y, t.x - u.x); sim.ev('faced', u.id, t.id, u.x, u.y, t.x, t.y); const more = stab(sim, u, t), hit = u.dmg; u.target = t; u.cd = Math.min(u.cd, u.fp ? 0 : .2); u.order = O.ATTACK; sim.wait(u, .1, () => { if (!t.alive) return; if (!sim.spared(u, t)) { sim.damage(u, t, hit * more, 0, true); sim.damage(u, t, v * amp, 1); sim.slowUnit(t, SAME.shadowstep.slow, SAME.shadowstep.slowT); } sim.fx('slash', t.x, t.y, 1.6); if (!t.alive && u.target === t) u.target = null; }); } break;
    case 'sable2': zone(sim, u, 'smoke', u.x, u.y, a.r, .2, .1, .2 + val(u, s, 'v2'), v, val(u, s, 'v3')); break;
    case 'sable3': if (t && t.alive) { const d = (v + val(u, s, 'v2') * (t.maxhp - t.hp)) * amp; sim.fx('finalcut', t.x, t.y, 2.2); if (!sim.spared(u, t)) sim.damage(u, t, d, 1); if (!t.alive && t.kind === K.HERO) u.cds[3] = SAME.finalcut.again; else if (t.alive) u.target = t; } break;
    case 'solenne0': if (t && t.alive) { const h = sim.hAt(u.x, u.y) + 1.7; sim.projs.push({ x: u.x, y: u.y, px: u.x, py: u.y, h, ph: h, tgt: t, src: u, team: u.team, speed: 20, dmg: v, v2: val(u, s, 'v2'), eff: 'thorn', vis: 24, attack: false, dead: false }); } break;
    case 'solenne1': blink(sim, u, u.x + dx * hop, u.y + dy * hop); break;
    case 'solenne2': sim.fx('scream', u.x, u.y, a.r); ring(sim, u, a.r, 20, e => { if (e.team !== u.team && !sim.spared(u, e)) sim.damage(u, e, v * amp, 1); }); break;
    case 'solenne3': shot(sim, u, 'crescendo', dx, dy, a, 19, v, true, 25, 0, SAME.crescendo.from, (a.r - SAME.crescendo.from) / a.range); sim.fx('sing', u.x, u.y, 2); break;
    case 'tamaya0': shot(sim, u, 'sparkler', dx, dy, a, 21, v, true, 26); break;
    case 'tamaya1': zone(sim, u, 'shell', ax, ay, a.r, SAME.shell.first, 9, SAME.shell.life, v, val(u, s, 'v2')); break;
    case 'tamaya3': if (t && t.alive) { sim.fx('finale', t.x, t.y, 3, u.x, u.y); u.target = t; sim.wait(u, .25, () => { if (!t.alive) return; sim.fx('finalehit', t.x, t.y, 3, t.id); if (!sim.spared(u, t)) sim.damage(u, t, v * amp, 1); }); } break;
    case 'zeus0': if (t && t.alive) { sim.arc(u, t, val(u, s, 'v2'), a.r, v * amp); u.target = t; } break;
    case 'zeus1': if (t && t.alive) zone(sim, u, 'thunderbolt', t.x, t.y, a.r, .2, 9, .28, v, val(u, s, 'v2'), t); break;
    case 'zeus2': { const p = leapSpot(sim, u, u.x + dx * hop, u.y + dy * hop, 0, give); off(u, p.dx, p.dy, p); u.leapT = p.sec; u.leap = { v, slow: val(u, s, 'v2'), r: a.r }; u.leapAt = sim.time; sim.fx('leap', u.x, u.y, a.r, p.x, p.y); break; }
    case 'zeus3': zone(sim, u, 'storm', u.x, u.y, 0, SAME.storm.first, 9, SAME.storm.life, v); break;
    case 'claudia0': shot(sim, u, 'embers', dx, dy, a, 19, v, true, 27, val(u, s, 'v2')).both = true; break;
    case 'claudia1': zone(sim, u, 'hearth', ax, ay, a.r, SAME.hearth.first, SAME.hearth.every, SAME.hearth.life, v, val(u, s, 'v2')); break;
    case 'claudia2': { const { x, y, d } = rush(sim, u, ax, ay, t, 'singe'); u.dashDmg = v * amp; sim.fx('firefly', u.x, u.y, 1.5, u.x + x * d, u.y + y * d); break; }
    case 'claudia3': { const q = Math.atan2(dy, dx); u.beam = { t: val(u, s, 'v2'), next: SAME.flare.every, a: q, pa: q, x: u.x + dx * a.range, y: u.y + dy * a.range, len: a.range, r: a.r, v: v * SAME.flare.every * amp }; sim.ev('beam', u.id, u.x, u.y, u.beam.t, u.player); break; }
    case 'marina0': shot(sim, u, 'riptide', dx, dy, a, 22, v, false, 28); break;
    case 'marina1': u.shield = Math.max(u.shield, val(u, s, 'v2')); u.shieldT = SAME.pod.life; zone(sim, u, 'pod', u.x, u.y, a.r, SAME.pod.first, SAME.pod.every, SAME.pod.life, v, 0, u); break;
    case 'marina2': sim.fx('song', u.x, u.y, a.r); sim.reveal(u.team, u.x, u.y, a.r + 3, 3); { const slow = val(u, s, 'v2'); ring(sim, u, a.r, 25, e => { if (e.team === u.team) { sim.heal(e, v * amp); sim.ev('heal', e.x, e.y, v * amp | 0); } else if (!sim.spared(u, e)) { uncover(e); sim.slowUnit(e, SAME.song.slow, slow); } }); } break;
    case 'marina3': zone(sim, u, 'leviathan', ax, ay, a.r, SAME.leviathan.first, 9, SAME.leviathan.life, v, val(u, s, 'v2')); break;
    case 'gigi0': if (t && t.alive && !sim.spared(u, t)) { t.fate = zone(sim, u, 'foretell', t.x, t.y, 1.3, SAME.foretell.first, 9, SAME.foretell.life, v, val(u, s, 'v2'), t); t.fate.taken = 0; } break;
    case 'gigi1': for (const k of SAME.echoes.sides) sim.echo(u, k, v, SAME.echoes.life); break;
    case 'gigi2': { const fx = u.x, fy = u.y; blink(sim, u, u.x + dx * hop, u.y + dy * hop); zone(sim, u, 'afterimage', fx, fy, a.r, SAME.afterimage.first, 9, SAME.afterimage.life, v, val(u, s, 'v2')); break; }
    case 'gigi3': sim.fx('grace', u.x, u.y, a.r); for (const h of sim.heroes) if (h.alive && h.team === u.team && dist(h, u) <= a.r) sim.hold(h, val(u, s, 'v2'), v * amp); break;
    case 'rowan0': zone(sim, u, 'bramble', ax, ay, a.r, .3, 99, .3 + val(u, s, 'v2'), v); break;
    case 'rowan1': u.mp += val(u, s, 'mana'); u.cds[s] = 0; Object.assign(u, { order: O.CHANNEL, chan: GROVE.walk, chanT: GROVE.walk, chanTo: { x: ax, y: ay }, target: null, wind: -1, fpAt: -9 }); sim.ev('rootwalk', u.id, u.x, u.y, ax, ay, GROVE.walk); break;
    // the ones beside him are as good as new, and as many wake as are missing. Those he sent away go on until their time is up
    case 'rowan2': { const old = grove(sim, u, GROVE.stray), free = [0, 1, 2, 3, 4].filter(i => !old.some(p => p.side === i)); for (const p of old) { p.maxhp = p.hp = val(u, s, 'v3'); p.dmg = val(u, s, 'v2'); p.life = GROVE.life; sim.fx('sprout', p.x, p.y, 1, p.id); } for (let i = old.length; i < v; i++) sim.sprout(u, free.shift() ?? i, val(u, s, 'v2'), val(u, s, 'v3')); sim.fx('grove', u.x, u.y, 4); break; }
    case 'rowan3': sim.stag(u, v * amp, val(u, s, 'v2')); break;
    case 'bones0': Object.assign(shot(sim, u, 'furnace', dx, dy, a, FIST.speed, v, true, 29, val(u, s, 'v2')), { lit: 1.5, hot: new Map(), round: true, left: a.range, end: 0 }); break;
    case 'bones1': { const { d, sec } = run(sim, u, dx, dy, a.range); dash(u, dx, dy, d, d / sec); u.dashT = sec - .01; u.wave = sec; u.root = u.slowT = 0; u.dots = null; sim.heal(u, val(u, s, 'v2') * amp); sim.ev('heal', u.x, u.y, val(u, s, 'v2') * amp | 0); sim.ev('surge', u.id, u.x, u.y, u.x + dx * d, u.y + dy * d, sec); break; }
    case 'bones2': zone(sim, u, 'clap', ax, ay, a.r, CLAP.up, 9, CLAP.up + .05, v, val(u, s, 'v2')); break;
    case 'bones3': { if (u.storm) lull(sim, u); const W = WINDS, life = W.first + val(u, s, 'v2'), q = u.storm = { x: ax, y: ay, px: ax, py: ay, vx: 0, vy: 0, tx: ax, ty: ay, t: life, life, age: 0, next: .5, r: a.r, v: v * amp, fall: val(u, s, 'v3') * amp, fire: 0, water: 0, stone: 0 }; keep(u, q); q.px = q.x; q.py = q.y; sim.ev('zone', 'winds', q.x, q.y, a.r, W.first, life, -1, u.team, u.player, u.x, u.y, u.id); break; }
  }
}
function struck(sim, p, e) {
  const u = p.src, amp = 1 + u.spell; if (e && !/^(fireball|furnace|gust)$/.test(p.eff) && sim.spared(u, e)) return;
  switch (p.eff) {
    case 'shockwave': sim.damage(u, e, p.dmg * amp, 1); sim.slowUnit(e, SAME.shockwave.slow, SAME.shockwave.slowT); sim.fx('slamhit', e.x, e.y, 1.2); break;
    case 'pierce': sim.damage(u, e, p.dmg * amp, 1); sim.fx('arrowhit', e.x, e.y); break;
    case 'fireball': area(sim, u, p.x, p.y, p.burst, p.dmg); sim.fx('fireball', p.x, p.y, p.burst); break;
    case 'undertow': if (!e.isBuilding && e.wave <= 0) e.root = Math.max(e.root, p.v2 * (e.kind === K.BOSS ? .4 : 1)); sim.damage(u, e, p.dmg * amp, 1); sim.fx('undertow', e.x, e.y, 1.6, p.v2); break;
    case 'thorn': sim.slowUnit(e, SAME.thorn.slow, SAME.thorn.slowT); (e.dots ||= []).push({ t: SAME.thorn.stings + .05, next: 1, dmg: p.v2 * amp, src: u }); sim.damage(u, e, p.dmg * amp, 1); sim.fx('thorn', e.x, e.y, 1, e.id); break;
    case 'crescendo': sim.damage(u, e, p.dmg * amp, 1); if (e.alive && e.kind !== K.BOSS) fling(e, p.dx * SAME.crescendo.hurl, p.dy * SAME.crescendo.hurl, SAME.crescendo.hurlT); sim.fx('note', e.x, e.y); break;
    case 'embers': if (e.team === u.team) { sim.heal(e, p.v2 * amp); sim.ev('heal', e.x, e.y, p.v2 * amp | 0); sim.fx('warm', e.x, e.y); } else { sim.damage(u, e, p.dmg * amp, 1); sim.fx('singe', e.x, e.y); } break;
    // reeled in to an arm's length in front of her, faster the further it is
    case 'riptide': { const d = dist(u, e), L = d - 2.2 - e.radius * .5, n = Math.round(Math.min(.5, .15 + L / 28) / TICK); sim.damage(u, e, p.dmg * amp, 1); if (e.alive) { if (L > .3 && e.kind !== K.BOSS) { fling(e, (u.x - e.x) / d * L / (n * TICK), (u.y - e.y) / d * L / (n * TICK), n * TICK - .01); sim.ev('drag', e.id, u.id, n * TICK); } sim.slowUnit(e, SAME.riptide.slow, n * TICK + SAME.riptide.slowT); } sim.fx('riptide', e.x, e.y, 1.4, u.x, u.y); break; }
    case 'sparkler': sim.damage(u, e, p.dmg * amp, 1); sim.fx('sparkhit', e.x, e.y); break;
    case 'gust': sim.damage(u, e, p.dmg, 0); sim.fx('boltair', e.x, e.y, 1, e.id, p.from); gust(sim, u, e, p.dmg, p.n, p.hit); break;
    // through whoever is no hero. On the first hero, or where its way ends, it bursts for everybody it has not touched yet
    case 'furnace': { if (p.lit < 0) break; const sear = e => { if (sim.spared(u, e, p.hot)) return; sim.damage(u, e, p.dmg * amp, 1); sim.fx('boltfire', e.x, e.y, 1, e.id); }; if (e) { sear(e); if (e.kind !== K.HERO) break; } p.lit = -1; p.dead = true; sim.fx('furnace', p.x, p.y, FIST.burst); for (const o of sim.near(p.x, p.y, FIST.burst)) if (o.team !== u.team && !o.isBuilding && !p.hit.has(o.id)) sear(o); break; }
  }
}
function works(sim, z) {
  const u = z.src;
  switch (z.eff) {
    case 'arrows': area(sim, u, z.x, z.y, z.r, z.v, 0, SAME.arrows.slow, SAME.arrows.slowT); sim.fx('volley', z.x, z.y, z.r); break;
    case 'pillar': area(sim, u, z.x, z.y, z.r, z.v, z.v2); sim.fx('pillar', z.x, z.y, z.r); break;
    case 'shell': area(sim, u, z.x, z.y, z.r, z.v, z.v2); sim.fx('shell', z.x, z.y, z.r); break;
    // the thorns are up: whoever stands inside now is caught
    case 'bramble': z.held = new Set(sim.near(z.x, z.y, z.r).filter(e => e.team !== u.team && !e.isBuilding && e.kind !== K.BOSS && dist(e, z) <= z.r && !sim.spared(u, e)).map(e => e.id)); area(sim, u, z.x, z.y, z.r - .3, z.v); sim.fx('bramble', z.x, z.y, z.r, z.held.size); break;
    // it bursts once, and then it hangs there. An enemy is in it as soon as it touches them, for the knives as for the silence; its owner has to stand in it to vanish. A slowness that is stronger than its own runs out by itself
    case 'smoke': if (!z.burst) { z.burst = true; const c = sim.near(z.x, z.y, z.r).filter(e => e.kind === K.HERO && e.team !== u.team && sim.seen(e, u.team)).map(e => e.id); area(sim, u, z.x, z.y, z.r, z.v); sim.fx('smoke', z.x, z.y, z.r); sim.ev('smoked', u.id, ...c); } for (const e of sim.near(z.x, z.y, z.r)) { if (e.isBuilding) continue; if (e === u) { if (dist(e, z) <= z.r) e.haze = .15; } else if (e.team !== u.team && !sim.spared(u, e)) { if (e.kind === K.HERO && e.wave <= 0) e.hush = .15; if (e.slowT <= 0 || e.slowP <= z.v2) sim.slowUnit(e, z.v2, .2); } } break;
    case 'burn': area(sim, u, z.x, z.y, z.r, z.v); break;
    // the bolt comes down on its mark wherever that has got to, and the spot stays lit even if there is nobody left to hit
    case 'thunderbolt': { const t = z.follow; sim.fx('thunderbolt', z.x, z.y, z.r); sim.reveal(u.team, z.x, z.y, SAME.thunderbolt.see, SAME.thunderbolt.seeT); if (t.alive && !sim.spared(u, t)) { sim.stunUnit(t, z.v2); sim.damage(u, t, z.v * (1 + u.spell), 1); } break; }
    case 'storm': for (const e of sim.heroes) if (e.alive && e.team !== u.team) { sim.fx('stormstrike', e.x, e.y, 2, +e.player); if (!sim.spared(u, e)) sim.damage(u, e, z.v * (1 + u.spell), 1); } break;
    case 'starfall': area(sim, u, z.x, z.y, z.r, z.v, SAME.starfall.stun); sim.fx('meteor', z.x, z.y, z.r); break;
    case 'hearth': for (const e of sim.near(z.x, z.y, z.r)) { if (e.isBuilding) continue; if (e.team === u.team) sim.heal(e, z.v2 * .5 * (1 + u.spell)); else if (!sim.spared(u, e)) sim.damage(u, e, z.v * .5 * (1 + u.spell), 1); } break;
    case 'pod': area(sim, u, z.x, z.y, z.r, z.v, 0, SAME.pod.slow, SAME.pod.slowT); break;
    case 'leviathan': area(sim, u, z.x, z.y, z.r, z.v, z.v2); sim.fx('breach', z.x, z.y, z.r); break;
    case 'afterimage': area(sim, u, z.x, z.y, z.r, z.v, 0, SAME.afterimage.slow, z.v2); sim.fx('rewrite', z.x, z.y, z.r); break;
    // what they lost in the meantime comes back at them undiminished: their armour against magic has had its say already
    case 'foretell': { const t = z.follow; t.fate = null; sim.fx('fate', t.x, t.y, 2, z.taken | 0); sim.damage(u, t, z.v * (1 + u.spell) + z.v2 * z.taken / (1 - t.mres), 1); break; }
    // one trail of fire is many patches, but nobody burns on two of them at once
    case 'scorch': for (const e of sim.near(z.x, z.y, z.r)) if (e.team !== u.team && !e.isBuilding && !(sim.time - z.hot.get(e.id) < .5 - 1e-6) && !sim.spared(u, e, z.hot)) { z.hot.set(e.id, sim.time); sim.damage(u, e, z.v * .5 * (1 + u.spell), 1); } break;
    case 'clap': sim.fx('clap', z.x, z.y, z.r); for (const e of sim.near(z.x, z.y, z.r)) if (e.team !== u.team && !e.isBuilding && !sim.spared(u, e)) { sim.stunUnit(e, z.v2); sim.damage(u, e, z.v * (1 + u.spell), 1); if (e.alive && e.kind !== K.BOSS) shove(sim, e, z); } feed(sim, u, 'stone', z.x, z.y, z.r); break;
    case 'monsoon': for (const e of sim.near(z.x, z.y, z.r)) { if (e.isBuilding) continue; if (e.team === u.team) sim.heal(e, z.v * .5 * (1 + u.spell)); else if (!sim.spared(u, e)) { sim.damage(u, e, z.v * .5 * (1 + u.spell), 1); sim.slowUnit(e, SAME.monsoon.slow, SAME.monsoon.slowT); } }
  }
}
