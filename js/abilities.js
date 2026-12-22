// What each ability does. Numbers come from data.js.
import { K, AIM, HEROES } from './data.js';
import { O, dist } from './sim.js';
const PI = Math.PI;
export const info = (u, s) => HEROES[u.hero].ab[s];
export const val = (u, s, k = 'v') => info(u, s)[k][Math.max(0, u.ranks[s] - 1)];
export const ready = (u, s) => u.ranks[s] > 0 && u.cds[s] <= 0 && u.mp >= val(u, s, 'mana') && u.alive && info(u, s).aim !== AIM.PASSIVE;

/** Returns '' when accepted, otherwise why it was refused. */
export function request(sim, u, s, x, y, t) {
  const a = info(u, s); if (a.aim === AIM.PASSIVE) return a.name + ' is always on'; if (u.ranks[s] <= 0) return 'Not learned yet'; if (u.cds[s] > 0) return 'On cooldown'; if (u.mp < val(u, s, 'mana')) return 'Not enough mana';
  if (a.aim === AIM.ENEMY && (!t || t.team === u.team || t.isBuilding || !sim.canHit(u, t))) return 'Needs an enemy'; if (a.aim === AIM.ALLY && (!t || t.team !== u.team || t.kind !== K.HERO)) t = u; if (u.fp && a.aim === AIM.ENEMY && dist(u, t) > a.range + t.radius + .6) return 'Too far away'; if (u.fp && a.aim === AIM.ALLY && dist(u, t) > a.range + 1) t = u; if (u.fp && a.aim === AIM.POINT) { const l = Math.hypot(x - u.x, y - u.y); if (l > a.range) { x = u.x + (x - u.x) * a.range / l; y = u.y + (y - u.y) * a.range / l; } }
  Object.assign(u, { order: O.CAST, cslot: s, ox: x, oy: y, target: t, wind: -1, path: null }); return '';
}
export function approach(sim, u) {
  const s = u.cslot, a = info(u, s); if (!ready(u, s)) { u.order = O.IDLE; return; } const unit = a.aim === AIM.ENEMY || a.aim === AIM.ALLY;
  if (unit) { if (!u.target || !u.target.alive || a.aim === AIM.ENEMY && !sim.canHit(u, u.target)) { u.order = O.IDLE; return; } u.ox = u.target.x; u.oy = u.target.y; }
  const d = Math.hypot(u.ox - u.x, u.oy - u.y); if (a.aim !== AIM.DIR && a.aim !== AIM.SELF && d > a.range + (u.fp ? 2.5 : .4)) { if (u.fp) { u.order = O.IDLE; return; } sim.walkTo(u, u.ox, u.oy); return; } if (a.aim !== AIM.SELF && d > .05 && !u.fp) u.face = PI / 2 - Math.atan2(u.oy - u.y, u.ox - u.x);
  u.castt = .16; u.cn++; u.cs2 = s; u.act = 10; u.actLen = 10.55; sim.ev('castfx', u.x, u.y, u.hero, s, u.player);          // 10+ marks a cast animation
}
function area(sim, u, x, y, r, dmg, stun = 0, slow = 0, slowT = 0) { for (const e of sim.near(x, y, r)) { if (e.team === u.team || e.isBuilding) continue; if (stun) sim.stunUnit(e, stun); if (slow) sim.slowUnit(e, slow, slowT); sim.damage(u, e, dmg * (1 + u.spell), 1); } }
function shot(sim, u, eff, dx, dy, a, speed, dmg, pierce, vis, v2 = 0, r = a.r, grow = 0) { const x = u.x + dx * .8, y = u.y + dy * .8, h = sim.hAt(x, y) + 1.1; sim.projs.push({ x, y, px: x, py: y, h, ph: h, dx, dy, left: a.range, r, speed, dmg, pierce, eff, src: u, team: u.team, vis, v2, grow, hit: new Set(), dead: false, tgt: null }); }
function zone(sim, u, eff, x, y, r, first, every, life, v, v2 = 0, follow = false) { sim.zones.push({ x, y, r, t: 0, next: first, every, life, eff, src: u, v, v2, follow, dead: false }); sim.ev('zone', eff, x, y, r, first, life, follow ? u.id : -1); }
const dash = (u, dx, dy, d, speed) => { u.dashT = d / speed; u.dvx = dx * speed; u.dvy = dy * speed; u.dashHit = new Set(); };
const blink = (sim, u, x, y) => { sim.ev('blink', u.x, u.y); const p = sim.openNear(x, y); u.x = u.px = p.x; u.y = u.py = p.y; sim.ev('blink', u.x, u.y); };

export function fire(sim, u, s, ax, ay, t) {
  if (s < 0 || !ready(u, s)) return; const a = info(u, s), v = val(u, s), key = HEROES[u.hero].key + s, amp = 1 + u.spell; u.mp -= val(u, s, 'mana'); u.cds[s] = val(u, s, 'cd') * (1 - u.cdr);
  let L = Math.hypot(ax - u.x, ay - u.y), dx = (ax - u.x) / L, dy = (ay - u.y) / L; if (L < .05) { const q = PI / 2 - u.face; dx = Math.cos(q); dy = Math.sin(q); } if (key !== 'sable1') u.invis = 0; const hop = Math.min(a.range, Math.max(3, L));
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
    case 'maelis2': { const w = t || u; w.shield = v * (1 + u.spell * .5); w.shieldT = 5; w.haste = w.hasteT > 5 ? Math.max(w.haste, .18) : .18; w.hasteT = Math.max(w.hasteT, 5); sim.fx('bubble', w.x, w.y, 1.8); break; }
    case 'maelis3': zone(sim, u, 'monsoon', u.x, u.y, a.r, 0, .5, 6, v, 0, true); break;
    case 'sable0': if (t && t.alive) { const l = Math.max(.01, dist(u, t)), ex = (t.x - u.x) / l, ey = (t.y - u.y) / l; blink(sim, u, t.x + ex * (t.radius + 1.2), t.y + ey * (t.radius + 1.2)); u.face = u.pface = PI / 2 - Math.atan2(t.y - u.y, t.x - u.x); sim.damage(u, t, u.dmg, 0, true); sim.damage(u, t, v * amp, 1); sim.slowUnit(t, .35, 1.2); sim.fx('slash', t.x, t.y, 1.6); u.target = t.alive ? t : null; u.cd = Math.min(u.cd, .2); u.order = O.ATTACK; } break;
    case 'sable1': u.invis = val(u, s, 'v2'); u.invisBonus = v; u.hasteT = u.invis; u.haste = .25; sim.fx('veil', u.x, u.y, 1.5); break;
    case 'sable2': area(sim, u, u.x, u.y, a.r, v, 0, .35, 1.8); sim.fx('knives', u.x, u.y, a.r); break;
    case 'sable3': if (t && t.alive) { const d = (v + val(u, s, 'v2') * (t.maxhp - t.hp)) * amp; sim.fx('finalcut', t.x, t.y, 2.2); sim.damage(u, t, d, 1); if (!t.alive && t.kind === K.HERO) u.cds[3] = 1; else if (t.alive) u.target = t; } break;
    case 'solenne0': if (t && t.alive) { const h = sim.hAt(u.x, u.y) + 1.7; sim.projs.push({ x: u.x, y: u.y, px: u.x, py: u.y, h, ph: h, tgt: t, src: u, team: u.team, speed: 24, dmg: v, v2: val(u, s, 'v2'), eff: 'thorn', vis: 24, attack: false, dead: false }); } break;
    case 'solenne1': blink(sim, u, u.x + dx * hop, u.y + dy * hop); break;
    case 'solenne2': area(sim, u, u.x, u.y, a.r, v); sim.fx('scream', u.x, u.y, a.r); break;
    case 'solenne3': shot(sim, u, 'crescendo', dx, dy, a, 20, v, true, 25, 0, 1.6, (a.r - 1.6) / a.range); sim.fx('sing', u.x, u.y, 2); break;
    case 'tamaya0': shot(sim, u, 'sparkler', dx, dy, a, 23, v, true, 26); break;
    case 'tamaya1': zone(sim, u, 'shell', ax, ay, a.r, .55, 9, .6, v, val(u, s, 'v2')); break;
    case 'tamaya3': if (t && t.alive) { sim.fx('finale', t.x, t.y, 3, u.x, u.y); sim.damage(u, t, v * amp, 1); if (t.alive) u.target = t; } break;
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
    case 'crescendo': sim.damage(u, e, p.dmg * amp, 1); if (e.alive && e.kind !== K.BOSS) { e.knockT = .35; e.dvx = p.dx * 13; e.dvy = p.dy * 13; e.wind = e.castt = -1; } sim.fx('note', e.x, e.y); break;
    case 'sparkler': sim.damage(u, e, p.dmg * amp, 1); sim.fx('sparkhit', e.x, e.y); break;
  }
}
export function zoneHit(sim, z) {
  const u = z.src;
  switch (z.eff) {
    case 'arrows': area(sim, u, z.x, z.y, z.r, z.v, 0, .3, .7); sim.fx('volley', z.x, z.y, z.r); break;
    case 'pillar': area(sim, u, z.x, z.y, z.r, z.v, z.v2); sim.fx('pillar', z.x, z.y, z.r); break;
    case 'shell': area(sim, u, z.x, z.y, z.r, z.v, z.v2); sim.fx('shell', z.x, z.y, z.r); break;
    case 'burn': area(sim, u, z.x, z.y, z.r, z.v); break;
    case 'starfall': area(sim, u, z.x, z.y, z.r, z.v, .4); sim.fx('meteor', z.x, z.y, z.r); break;
    case 'monsoon': for (const e of sim.near(z.x, z.y, z.r)) { if (e.isBuilding) continue; if (e.team === u.team) sim.heal(e, z.v * .5 * (1 + u.spell)); else { sim.damage(u, e, z.v * .5 * (1 + u.spell), 1); sim.slowUnit(e, .35, .7); } }
  }
}
