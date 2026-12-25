// What each ability does. Numbers come from data.js.
import { K, AIM, HEROES, TICK, TALENTS } from './data.js';
import { O, HOME, dist } from './sim.js';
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
  const T = talents(u); u.ab = HEROES[u.hero].ab.map((a, s) => {
    const p = { ...a }; for (const t of T) if (t.s === s) for (const k in t) if (k !== 's') { const least = k === 'cd' ? 1 : 0, put = v => Math.max(least, +(v + t[k]).toFixed(3)); p[k] = Array.isArray(p[k]) ? p[k].map(put) : put(p[k]); }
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
/** Returns '' when accepted, otherwise why it was refused. */
export function request(sim, u, s, x, y, t) {
  const a = info(u, s); if (a.aim === AIM.PASSIVE) return a.name + ' is always on'; if (u.ranks[s] <= 0) return 'Not learned yet'; if (u.hush > 0) return HUSH; if (u.cds[s] > 0) return 'On cooldown'; if (u.mp - owed(u, s) < val(u, s, 'mana')) return 'Not enough mana';
  if (a.aim === AIM.ENEMY && (!t || t.team === u.team || t.isBuilding || !sim.canHit(u, t))) return 'Needs an enemy'; if (a.aim === AIM.ALLY && (!t || t.team !== u.team || t.kind !== K.HERO)) t = u; if (u.fp && a.aim === AIM.ENEMY && dist(u, t) > a.range + t.radius + .6) return 'Too far away'; if (u.fp && a.aim === AIM.ALLY && dist(u, t) > a.range + 1) t = u; if (u.fp && a.aim === AIM.POINT) { const l = Math.hypot(x - u.x, y - u.y); if (l > a.range) { x = u.x + (x - u.x) * a.range / l; y = u.y + (y - u.y) * a.range / l; } }
  if (a.aim === AIM.MAP) ({ x, y } = rootSpot(sim, u, x, y)); if (s === 3 && u.hero === ROWAN && !quarry(sim, u, u.x, u.y)) return 'Nobody in sight'; if (u.chan > 0) sim.stay(u); const q = { s, x, y, t }, i = u.next.findIndex(n => n.s === s);
  // One at a time: a press while another ability winds up, or waits for your feet to touch down, takes its turn after it. Asking again for the same one only moves its aim
  if (u.castt >= 0 && u.cslot === s) { u.cx = x; u.cy = y; u.ct = t; } else if (i >= 0) u.next[i] = q; else if (u.castt >= 0 || u.next.length || u.fp && u.order === O.CAST && u.cslot !== s) u.next.push(q); else begin(u, q); return '';
}
export function approach(sim, u) {
  const s = u.cslot, a = info(u, s); if (!ready(u, s)) { if (u.hush > 0 && u.player) sim.ev('cast_try', s, HUSH); u.order = O.IDLE; return; } const unit = a.aim === AIM.ENEMY || a.aim === AIM.ALLY;
  if (unit) { if (!u.target || !u.target.alive || a.aim === AIM.ENEMY && !sim.canHit(u, u.target)) { u.order = O.IDLE; return; } u.ox = u.target.x; u.oy = u.target.y; }
  const d = Math.hypot(u.ox - u.x, u.oy - u.y); if (a.aim !== AIM.DIR && a.aim !== AIM.SELF && a.aim !== AIM.MAP && d > a.range + (u.fp ? 2.5 : .4)) { if (u.fp) { u.order = O.IDLE; return; } sim.walkTo(u, u.ox, u.oy); return; } if (a.aim !== AIM.SELF && d > .05 && !u.fp) u.face = PI / 2 - Math.atan2(u.oy - u.y, u.ox - u.x);
  u.castt = .16; u.cx = u.ox; u.cy = u.oy; u.ct = u.target;          // from here on it keeps its own aim, so an order given meanwhile cannot bend it
  u.cn++; u.cs2 = s; u.act = 10; u.actLen = 10.55; sim.ev('castfx', u.x, u.y, u.hero, s, u.player);          // 10+ marks a cast animation
}
function area(sim, u, x, y, r, dmg, stun = 0, slow = 0, slowT = 0) { for (const e of sim.near(x, y, r)) { if (e.team === u.team || e.isBuilding) continue; if (stun) sim.stunUnit(e, stun); if (slow) sim.slowUnit(e, slow, slowT); sim.damage(u, e, dmg * (1 + u.spell), 1); } }
function shot(sim, u, eff, dx, dy, a, speed, dmg, pierce, vis, v2 = 0, r = a.r, grow = 0) { const x = u.x + dx * .8, y = u.y + dy * .8, h = sim.hAt(x, y) + 1.1, p = { x, y, px: x, py: y, h, ph: h, dx, dy, left: a.range, r, speed, dmg, pierce, eff, src: u, team: u.team, vis, v2, grow, hit: new Set(), dead: false, tgt: null }; sim.projs.push(p); return p; }
/** follow: the unit it stays with. The event ends with whose it is (team, and whether the player cast it) and where the caster stood */
function zone(sim, u, eff, x, y, r, first, every, life, v, v2 = 0, follow = null) { const z = { x, y, r, t: 0, next: first, every, life, eff, src: u, v, v2, follow, dead: false }; sim.zones.push(z); sim.ev('zone', eff, x, y, r, first, life, follow ? follow.id : -1, u.team, u.player, u.x, u.y); return z; }
/** fx: what it looks like when he runs into somebody. A dash hurts and stuns only if its caster says so afterwards */
const dash = (u, dx, dy, d, speed, fx = 'slamhit') => { u.dashT = d / speed; u.dvx = dx * speed; u.dvy = dy * speed; u.dashHit = new Set(); u.dashStun = 0; u.dashFx = fx; };
/** hurled or dragged, for t seconds at (vx, vy): whatever they were doing is over */
const fling = (e, vx, vy, t) => { e.knockT = t; e.dvx = vx; e.dvy = vy; e.wind = e.castt = -1; e.dashT = e.dashDmg = 0; e.leap = null; };
/** Lightning that jumps to the nearest enemy it has not touched yet, n of them at most, a little weaker each time. One event carries its whole path: the caster, then everyone struck, in order. */
function chain(sim, u, t, n, gap, dmg) {
  const path = [[u.x, u.y]], hit = new Set(); while (t) { path.push([t.x, t.y]); hit.add(t.id); sim.damage(u, t, dmg, 1); dmg *= .93; let next = null, bd = 1e9; if (hit.size < n) for (const e of sim.near(t.x, t.y, gap)) { if (e.team === u.team || e.isBuilding || hit.has(e.id) || !sim.canHit(u, e)) continue; const d = dist(e, t); if (d < bd) { bd = d; next = e; } } t = next; } sim.ev('chain', path, u.player);
}
export const AIR = .45, HOPS = Math.round(AIR / TICK);          // every leap takes this long, near or far
/** Where a leap towards a spot comes down: 3 paces away or more, and on this side of the first wall, like any other dash. The bots choose with it, and it can be shown while you aim. */
export function leapSpot(sim, u, ax, ay) {
  const L = Math.hypot(ax - u.x, ay - u.y) || 1, d = Math.min(info(u, 2).range, Math.max(3, L)) / HOPS / L; for (let n = HOPS; n > 0; n--) { const dx = (ax - u.x) * d * n / HOPS, dy = (ay - u.y) * d * n / HOPS; let i = 1; while (i <= HOPS && !sim.solid(u.x + dx * i, u.y + dy * i)) i++; if (i > HOPS) return { x: u.x + dx * HOPS, y: u.y + dy * HOPS }; } return { x: u.x, y: u.y };
}
/** the end of a leap: called when the dash behind it runs out */
export function land(sim, u) { const { v, slow, r } = u.leap; u.leap = null; sim.fx('leapland', u.x, u.y, r); area(sim, u, u.x, u.y, r, v, 0, .35, slow); }
/** the place l paces behind somebody. Where a wood or a wall fills it, the nearest one round them from which a blade gets through */
const back = (sim, t, l) => { for (const q of [0, .5, -.5, 1, -1, 1.5, -1.5]) { const x = t.x - Math.sin(t.face + q) * l, y = t.y - Math.cos(t.face + q) * l; if (!sim.solid(x, y) && sim.clearLine(t.x, t.y, x, y)) return { x, y }; } return { x: t.x - Math.sin(t.face) * l, y: t.y - Math.cos(t.face) * l }; };
const blink = (sim, u, x, y) => { sim.ev('blink', u.x, u.y); const p = sim.openNear(x, y); u.x = u.px = p.x; u.y = u.py = p.y; sim.ev('blink', u.x, u.y); };

// ---------------------------------------------------------------- Sable's night
/** how much faster they walk unseen, how soon the smoke hides them, how far a tower sees everything, and where the rear 140 degrees of somebody begin. near, hear: from how far the one they are after sees something shimmer (by difficulty) and hears something */
export const NIGHT = { ms: .12, smoke: .5, see: 12, rear: Math.cos(PI * 11 / 18), near: [9, 5, 5], hear: 8 };
/** nobody of the other side sees them */
export const unseen = u => u.invis > 0 && !u.bare;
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
/** how long his trees stay awake, from how far they still come back to him, how long the way through the roots takes, how far it keeps from the enemy's fountain, how many paces the stag covers in a second, and how long it takes shape and rears up before its first leap */
export const GROVE = { life: 40, stray: 18, walk: 3, shy: 15, stag: 46, rear: .7, grow: 1.06 };
/** where the roots come up when he points at a spot: on open ground, and never in the water of the enemy's fountain */
export function rootSpot(sim, u, x, y) { const h = HOME[1 - u.team]; if (Math.hypot(x - h.x, y - h.y) < GROVE.shy) { const k = 1 - (GROVE.shy + .5) / Math.hypot(h.x, h.y); x = h.x * k; y = h.y * k; } return sim.openNear(x, y); }
/** whom the stag goes for from a spot: the nearest enemy his side can see and it has not touched yet, however far away. Beasts and walls are none of its business */
export function quarry(sim, u, x, y, hit) { let best = null, bd = 1e9; for (const e of sim.units) { if (!e.alive || e.team !== 1 - u.team || e.isBuilding || hit && hit.has(e.id) || !sim.canHit(u, e)) continue; const d = Math.hypot(e.x - x, e.y - y); if (d < bd) { bd = d; best = e; } } return best; }
/** the trees that are awake and his, within r paces of him */
export const grove = (sim, u, r = 1e9) => sim.units.filter(p => p.alive && p.pet === u && dist(p, u) <= r);
/** He steps out of the ground at the other end, and the trees that stood beside him with him. Only now it costs him anything: whoever is stopped on the way has lost nothing but time */
export function arrive(sim, u, w) {
  const near = grove(sim, u, 6); if (u.mp < val(u, 1, 'mana')) return; u.mp -= val(u, 1, 'mana'); u.cds[1] = val(u, 1, 'cd') * (1 - u.cdr); const ox = u.x, oy = u.y; blink(sim, u, w.x, w.y);
  for (const p of near) { const q = sim.openNear(u.x + p.x - ox, u.y + p.y - oy); Object.assign(p, { x: q.x, y: q.y, px: q.x, py: q.y, path: null, target: null, think: 0 }); } sim.ev('walked', u.id, u.x, u.y, near.length);
}

export function fire(sim, u, s, ax, ay, t) {
  if (s < 0 || !able(u, s)) return; const a = info(u, s); if (a.aim === AIM.ENEMY && (!(t && t.alive) || dist(u, t) > a.range + t.radius + 4)) return;          // they fell, or came home, while you wound up: it costs you nothing
  const v = val(u, s), key = HEROES[u.hero].key + s, amp = 1 + u.spell; u.mp -= val(u, s, 'mana'); u.cds[s] = val(u, s, 'cd') * (1 - u.cdr);
  let L = Math.hypot(ax - u.x, ay - u.y), dx = (ax - u.x) / L, dy = (ay - u.y) / L; if (L < .05) { const q = PI / 2 - u.face; dx = Math.cos(q); dy = Math.sin(q); } uncover(u); const hop = Math.min(a.range, Math.max(3, L));
  if (u.hero === 6 && u.ranks[2] > 0) { u.fever = Math.min(3, u.fever + 1); u.feverT = 9; sim.fx('fever', u.x, u.y, u.fever); }
  switch (key) {
    case 'garrun0': shot(sim, u, 'shockwave', dx, dy, a, 22, v, true, 20); break;
    case 'garrun1': dash(u, dx, dy, a.range, 24); u.dashDmg = v * amp; u.dashStun = val(u, s, 'v2'); sim.fx('dash', u.x, u.y, 1.5); break;
    case 'garrun2': u.shield = v; u.shieldT = 6; sim.fx('shield', u.x, u.y, 1.8); break;
    case 'garrun3': area(sim, u, u.x, u.y, a.r, v, val(u, s, 'v2')); sim.fx('worldbreaker', u.x, u.y, a.r); break;
    case 'wrenna0': shot(sim, u, 'pierce', dx, dy, a, 38, v, true, 21); break;
    case 'wrenna1': dash(u, dx, dy, hop, 20); u.nextBonus = v; sim.fx('tumble', u.x, u.y); break;
    case 'wrenna2': u.asT = 5; u.asB = v; sim.fx('quick', u.x, u.y, 1.4); break;
    case 'wrenna3': zone(sim, u, 'arrows', ax, ay, a.r, .35, .5, 2.5, v); break;
    case 'cindra0': shot(sim, u, 'fireball', dx, dy, a, 24, v, false, 22, 0, .8); break;
    case 'cindra1': zone(sim, u, 'pillar', ax, ay, a.r, .6, 9, .65, v, val(u, s, 'v2')); break;
    case 'cindra2': { const fx = u.x, fy = u.y; blink(sim, u, u.x + dx * hop, u.y + dy * hop); zone(sim, u, 'burn', fx, fy, a.r, .2, .5, 2.6, v); break; }
    case 'cindra3': zone(sim, u, 'starfall', ax, ay, a.r, 1.25, 9, 1.3, v); break;
    case 'maelis0': sim.fx('tide', ax, ay, a.r); for (const e of sim.near(ax, ay, a.r)) if (e.team === u.team && !e.isBuilding) { sim.heal(e, v * amp); sim.ev('heal', e.x, e.y, v * amp | 0); } break;
    case 'maelis1': shot(sim, u, 'undertow', dx, dy, a, 21, v, false, 23, val(u, s, 'v2')); break;
    case 'maelis2': { const w = t && t.alive ? t : u; w.shield = v * (1 + u.spell * .5); w.shieldT = 5; w.haste = w.hasteT > 5 ? Math.max(w.haste, .18) : .18; w.hasteT = Math.max(w.hasteT, 5); sim.fx('bubble', w.x, w.y, 1.8); break; }
    case 'maelis3': zone(sim, u, 'monsoon', u.x, u.y, a.r, 0, .5, 6, v, 0, u); break;
    case 'sable0': if (t && t.alive) { const p = back(sim, t, t.radius + 1.2); blink(sim, u, p.x, p.y); u.face = u.pface = PI / 2 - Math.atan2(t.y - u.y, t.x - u.x); sim.ev('faced', u.id, t.id, u.x, u.y, t.x, t.y); sim.damage(u, t, u.dmg * stab(sim, u, t), 0, true); sim.damage(u, t, v * amp, 1); sim.slowUnit(t, .35, 1.2); sim.fx('slash', t.x, t.y, 1.6); u.target = t.alive ? t : null; u.cd = Math.min(u.cd, u.fp ? 0 : .2); u.order = O.ATTACK; } break;
    case 'sable2': zone(sim, u, 'smoke', u.x, u.y, a.r, .2, .1, .2 + val(u, s, 'v2'), v, val(u, s, 'v3')); break;
    case 'sable3': if (t && t.alive) { const d = (v + val(u, s, 'v2') * (t.maxhp - t.hp)) * amp; sim.fx('finalcut', t.x, t.y, 2.2); sim.damage(u, t, d, 1); if (!t.alive && t.kind === K.HERO) u.cds[3] = 1; else if (t.alive) u.target = t; } break;
    case 'solenne0': if (t && t.alive) { const h = sim.hAt(u.x, u.y) + 1.7; sim.projs.push({ x: u.x, y: u.y, px: u.x, py: u.y, h, ph: h, tgt: t, src: u, team: u.team, speed: 24, dmg: v, v2: val(u, s, 'v2'), eff: 'thorn', vis: 24, attack: false, dead: false }); } break;
    case 'solenne1': blink(sim, u, u.x + dx * hop, u.y + dy * hop); break;
    case 'solenne2': area(sim, u, u.x, u.y, a.r, v); sim.fx('scream', u.x, u.y, a.r); break;
    case 'solenne3': shot(sim, u, 'crescendo', dx, dy, a, 20, v, true, 25, 0, 1.6, (a.r - 1.6) / a.range); sim.fx('sing', u.x, u.y, 2); break;
    case 'tamaya0': shot(sim, u, 'sparkler', dx, dy, a, 23, v, true, 26); break;
    case 'tamaya1': zone(sim, u, 'shell', ax, ay, a.r, .55, 9, .6, v, val(u, s, 'v2')); break;
    case 'tamaya3': if (t && t.alive) { sim.fx('finale', t.x, t.y, 3, u.x, u.y); sim.damage(u, t, v * amp, 1); if (t.alive) u.target = t; } break;
    case 'zeus0': if (t && t.alive) { chain(sim, u, t, val(u, s, 'v2'), a.r, v * amp); if (t.alive) u.target = t; } break;
    case 'zeus1': if (t && t.alive) zone(sim, u, 'thunderbolt', t.x, t.y, a.r, .22, 9, .3, v, val(u, s, 'v2'), t); break;
    case 'zeus2': { const p = leapSpot(sim, u, u.x + dx * hop, u.y + dy * hop), d = dist(u, p); dash(u, dx, dy, d, d / AIR); u.dashT = AIR - .01; u.leap = { v, slow: val(u, s, 'v2'), r: a.r }; u.leapAt = sim.time; sim.fx('leap', u.x, u.y, a.r, p.x, p.y); break; }
    case 'zeus3': zone(sim, u, 'storm', u.x, u.y, 0, .52, 9, .6, v); break;
    case 'claudia0': shot(sim, u, 'embers', dx, dy, a, 19, v, true, 27, val(u, s, 'v2')).both = true; break;
    case 'claudia1': zone(sim, u, 'hearth', ax, ay, a.r, .3, .5, 6, v, val(u, s, 'v2')); break;
    case 'claudia2': dash(u, dx, dy, a.range, 26, 'singe'); u.dashDmg = v * amp; sim.fx('firefly', u.x, u.y, 1.5, u.x + dx * a.range, u.y + dy * a.range); break;
    case 'claudia3': { const q = Math.atan2(dy, dx); u.beam = { t: val(u, s, 'v2'), next: .2, a: q, pa: q, x: u.x + dx * a.range, y: u.y + dy * a.range, len: a.range, r: a.r, v: v * .2 * amp }; sim.ev('beam', u.id, u.x, u.y, u.beam.t, u.player); break; }
    case 'marina0': shot(sim, u, 'riptide', dx, dy, a, 22, v, false, 28); break;
    case 'marina1': u.shield = Math.max(u.shield, val(u, s, 'v2')); u.shieldT = 7; zone(sim, u, 'pod', u.x, u.y, a.r, .35, .7, 7, v, 0, u); break;
    case 'marina2': sim.fx('song', u.x, u.y, a.r); sim.reveal(u.team, u.x, u.y, a.r + 3, 3); for (const e of sim.near(u.x, u.y, a.r)) { if (e.isBuilding) continue; if (e.team === u.team) { sim.heal(e, v * amp); sim.ev('heal', e.x, e.y, v * amp | 0); } else { uncover(e); sim.slowUnit(e, .35, val(u, s, 'v2')); } } break;
    case 'marina3': zone(sim, u, 'leviathan', ax, ay, a.r, 1.35, 9, 1.4, v, val(u, s, 'v2')); break;
    case 'gigi0': if (t && t.alive) { t.fate = zone(sim, u, 'foretell', t.x, t.y, 1.3, 3, 9, 3.1, v, val(u, s, 'v2'), t); t.fate.taken = 0; } break;
    case 'gigi1': for (const k of [-1, 1]) sim.echo(u, k, v, 8); break;
    case 'gigi2': { const fx = u.x, fy = u.y; blink(sim, u, u.x + dx * hop, u.y + dy * hop); zone(sim, u, 'afterimage', fx, fy, a.r, 1.1, 9, 1.15, v, val(u, s, 'v2')); break; }
    case 'gigi3': sim.fx('grace', u.x, u.y, a.r); for (const h of sim.heroes) if (h.alive && h.team === u.team && dist(h, u) <= a.r) { h.graceT = val(u, s, 'v2'); h.graceV = v * amp; } break;
    case 'rowan0': zone(sim, u, 'bramble', ax, ay, a.r, .3, 99, .3 + val(u, s, 'v2'), v); break;
    case 'rowan1': u.mp += val(u, s, 'mana'); u.cds[s] = 0; Object.assign(u, { order: O.CHANNEL, chan: GROVE.walk, chanTo: { x: ax, y: ay }, target: null, wind: -1, fpAt: -9 }); sim.ev('rootwalk', u.id, u.x, u.y, ax, ay, GROVE.walk); break;
    // the ones beside him are as good as new, and as many wake as are missing. Those he sent away go on until their time is up
    case 'rowan2': { const old = grove(sim, u, GROVE.stray), free = [0, 1, 2, 3, 4].filter(i => !old.some(p => p.side === i)); for (const p of old) { p.maxhp = p.hp = val(u, s, 'v3'); p.dmg = val(u, s, 'v2'); p.life = GROVE.life; sim.fx('sprout', p.x, p.y, 1, p.id); } for (let i = old.length; i < v; i++) sim.sprout(u, free.shift() ?? i, val(u, s, 'v2'), val(u, s, 'v3')); sim.fx('grove', u.x, u.y, 4); break; }
    case 'rowan3': sim.stag(u, v * amp, val(u, s, 'v2')); break;
  }
}
export function projHit(sim, p, e) {
  const u = p.src, amp = 1 + u.spell;
  switch (p.eff) {
    case 'shockwave': sim.damage(u, e, p.dmg * amp, 1); sim.slowUnit(e, .35, 2); sim.fx('slamhit', e.x, e.y, 1.2); break;
    case 'pierce': sim.damage(u, e, p.dmg * amp, 1); sim.fx('arrowhit', e.x, e.y); break;
    case 'fireball': area(sim, u, p.x, p.y, 3, p.dmg); sim.fx('fireball', p.x, p.y, 3); break;
    case 'undertow': if (!e.isBuilding) e.root = Math.max(e.root, p.v2 * (e.kind === K.BOSS ? .4 : 1)); sim.damage(u, e, p.dmg * amp, 1); sim.fx('undertow', e.x, e.y, 1.6, p.v2); break;
    case 'thorn': sim.slowUnit(e, .4, 3); (e.dots ||= []).push({ t: 6.05, next: 1, dmg: p.v2 * amp, src: u }); sim.damage(u, e, p.dmg * amp, 1); sim.fx('thorn', e.x, e.y); break;
    case 'crescendo': sim.damage(u, e, p.dmg * amp, 1); if (e.alive && e.kind !== K.BOSS) fling(e, p.dx * 13, p.dy * 13, .35); sim.fx('note', e.x, e.y); break;
    case 'embers': if (e.team === u.team) { sim.heal(e, p.v2 * amp); sim.ev('heal', e.x, e.y, p.v2 * amp | 0); sim.fx('warm', e.x, e.y); } else { sim.damage(u, e, p.dmg * amp, 1); sim.fx('singe', e.x, e.y); } break;
    // reeled in to an arm's length in front of her, faster the further it is
    case 'riptide': { const d = dist(u, e), L = d - 2.2 - e.radius * .5, n = Math.round(Math.min(.5, .15 + L / 28) / TICK); sim.damage(u, e, p.dmg * amp, 1); if (e.alive) { if (L > .3 && e.kind !== K.BOSS) { fling(e, (u.x - e.x) / d * L / (n * TICK), (u.y - e.y) / d * L / (n * TICK), n * TICK - .01); sim.ev('drag', e.id, u.id, n * TICK); } sim.slowUnit(e, .3, n * TICK + 1.2); } sim.fx('riptide', e.x, e.y, 1.4, u.x, u.y); break; }
    case 'sparkler': sim.damage(u, e, p.dmg * amp, 1); sim.fx('sparkhit', e.x, e.y); break;
  }
}
export function zoneHit(sim, z) {
  const u = z.src;
  switch (z.eff) {
    case 'arrows': area(sim, u, z.x, z.y, z.r, z.v, 0, .3, .7); sim.fx('volley', z.x, z.y, z.r); break;
    case 'pillar': area(sim, u, z.x, z.y, z.r, z.v, z.v2); sim.fx('pillar', z.x, z.y, z.r); break;
    case 'shell': area(sim, u, z.x, z.y, z.r, z.v, z.v2); sim.fx('shell', z.x, z.y, z.r); break;
    // the thorns are up: whoever stands inside now is caught
    case 'bramble': z.held = new Set(sim.near(z.x, z.y, z.r).filter(e => e.team !== u.team && !e.isBuilding && e.kind !== K.BOSS && dist(e, z) <= z.r).map(e => e.id)); area(sim, u, z.x, z.y, z.r - .3, z.v); sim.fx('bramble', z.x, z.y, z.r, z.held.size); break;
    // it bursts once, and then it hangs there. A slowness that is stronger than its own runs out by itself
    case 'smoke': if (!z.burst) { z.burst = true; const c = sim.near(z.x, z.y, z.r).filter(e => e.kind === K.HERO && e.team !== u.team && dist(e, z) <= z.r && sim.seen(e, u.team)).map(e => e.id); area(sim, u, z.x, z.y, z.r, z.v); sim.fx('smoke', z.x, z.y, z.r); sim.ev('smoked', u.id, ...c); } for (const e of sim.near(z.x, z.y, z.r)) { if (e.isBuilding || dist(e, z) > z.r) continue; if (e === u) e.haze = .15; else if (e.team !== u.team) { if (e.kind === K.HERO) e.hush = .15; if (e.slowT <= 0 || e.slowP <= z.v2) sim.slowUnit(e, z.v2, .2); } } break;
    case 'burn': area(sim, u, z.x, z.y, z.r, z.v); break;
    // the bolt comes down on its mark wherever that has got to, and the spot stays lit even if there is nobody left to hit
    case 'thunderbolt': { const t = z.follow; sim.fx('thunderbolt', z.x, z.y, z.r); sim.reveal(u.team, z.x, z.y, 6, 3); if (t.alive) { sim.stunUnit(t, z.v2); sim.damage(u, t, z.v * (1 + u.spell), 1); } break; }
    case 'storm': for (const e of sim.heroes) if (e.alive && e.team !== u.team) { sim.fx('stormstrike', e.x, e.y, 2, +e.player); sim.damage(u, e, z.v * (1 + u.spell), 1); } break;
    case 'starfall': area(sim, u, z.x, z.y, z.r, z.v, .4); sim.fx('meteor', z.x, z.y, z.r); break;
    case 'hearth': for (const e of sim.near(z.x, z.y, z.r)) { if (e.isBuilding) continue; if (e.team === u.team) sim.heal(e, z.v2 * .5 * (1 + u.spell)); else sim.damage(u, e, z.v * .5 * (1 + u.spell), 1); } break;
    case 'pod': area(sim, u, z.x, z.y, z.r, z.v, 0, .25, .8); break;
    case 'leviathan': area(sim, u, z.x, z.y, z.r, z.v, z.v2); sim.fx('breach', z.x, z.y, z.r); break;
    case 'afterimage': area(sim, u, z.x, z.y, z.r, z.v, 0, .35, z.v2); sim.fx('rewrite', z.x, z.y, z.r); break;
    // what they lost in the meantime comes back at them undiminished: their armour against magic has had its say already
    case 'foretell': { const t = z.follow; t.fate = null; sim.fx('fate', t.x, t.y, 2, z.taken | 0); sim.damage(u, t, z.v * (1 + u.spell) + z.v2 * z.taken / (1 - t.mres), 1); break; }
    case 'monsoon': for (const e of sim.near(z.x, z.y, z.r)) { if (e.isBuilding) continue; if (e.team === u.team) sim.heal(e, z.v * .5 * (1 + u.spell)); else { sim.damage(u, e, z.v * .5 * (1 + u.spell), 1); sim.slowUnit(e, .35, .7); } }
  }
}
