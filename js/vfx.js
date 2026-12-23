// Turns what the simulation reports into sparks, light and rumble, and further down into sound. Same effects on the table and at life size.
import { K, HEROES, TEAM_NAME, TICK } from './data.js';
import { C } from './hud.js';
import { U } from './world.js';
import { HOP } from './field.js';
import { HOP_T } from './bolts.js';
import { AIR } from './abilities.js';
import { HOME, SPRING } from './sim.js';
const rnd = (a = 1, b) => b === undefined ? Math.random() * a : a + Math.random() * (b - a), HUE = { 2: [1.6, .6, .2], 4: [.8, .5, 1.6], 5: [1.7, .3, .75], 10: [.4, 1.5, .7] }, ZAP = [.4, .7, 1.4], PALE = [.75, .95, 1.25], DUST = [.33, .30, .27], FIRE = [1.6, .62, .16], SEA = [.4, .95, 1.25], INK = [.45, 1.4, .65], GILT = [1.5, 1.2, .5], WAY = new Float32Array(24);
// ---------------------------------------------------------------- which sound belongs to what. How loud each one is stands in sfx.js
/** by hero: what leaves the hand, and what lands. A blade only tells you what it struck */
const LETS = ['maul_swing', 'bow_shot', 'ember_shot', 'tide_shot', 'slash', 'dagger_throw', 'spark_shot', 'bolt_throw', 'flame_shot', 'sea_shot', 'page_shot'], LANDS = ['maul_hit', 'arrow_hit', 'ember_hit', 'tide_hit', '', 'dagger_hit', 'spark_hit', 'bolt_hit', 'flame_hit', 'sea_hit', 'page_hit'];
/** by kind: the same for everyone else, and how much louder it lands. A footman's one sound holds both the swing and the clack */
const KIND = { [K.MELEE]: ['creep_sword'], [K.RANGED]: ['creep_magic', 'hit_flesh', -8], [K.SIEGE]: ['siege_fire', 'siege_hit', 0], [K.BOAR]: ['boar_attack', 'hit_flesh', -3], [K.BRUTE]: ['brute_attack', 'hit_flesh', 1], [K.BOSS]: ['brute_attack', 'hit_armor', 4], [K.TOWER]: ['tower_shot', 'tower_hit', 0], [K.FOUNTAIN]: ['tower_shot', 'tower_hit', 0] };
/** by hero and ability: how a cast begins. Empty where the effect itself is heard a blink later */
const CAST = [['shockwave', '', '', 'maul_swing'], ['piercing_shot', '', '', 'bow_shot'], ['fireball', '', 'flicker', ''], ['', 'undertow', '', ''], ['shadowstep', '', '', ''], ['thorn_note', 'blink_out', '', ''], ['sparkler', '', '', ''], ['', '', '', 'storm_call'], ['ember_wave', '', '', ''], ['riptide', '', '', ''], ['', '', 'revision', '']];
/** effects as they strike: [sound, whose, dB, pitch, and what lies under it] */
const FX = { slamhit: ['maul_hit', 0, -6], slam: ['boss_slam'], worldbreaker: ['worldbreaker', 0], dash: ['bull_rush', 0], shield: ['stoneskin', 0], tumble: ['tumble', 1], quick: ['quickdraw', 1], arrowhit: ['arrow_hit', 1, -2], volley: ['arrow_rain', 1], fireball: ['fireball_hit', 2], pillar: ['fire_pillar', 2], meteor: ['meteor_hit', 2], tide: ['mend', 3], undertow: ['tide_hit', 3, 2], bubble: ['bubble', 3],
  slash: ['slash', 4, 4], veil: ['veil', 4], knives: ['knife_fan', 4], finalcut: ['final_cut', 4], thorn: ['thorn_note', 5, -7, 1.3], scream: ['high_c', 5], note: ['hit_flesh', 5], sing: ['crescendo', 5], sparkhit: ['spark_hit', 6, -2], shell: ['ground_shell', 6], fever: ['fever', 6], finale: ['grand_finale', 6, 0, 1, 'ground_shell'], chain: ['sky_chain', 7], thunderbolt: ['thunderbolt', 7], leap: ['eagle_leap', 7], leapland: ['leap_land', 7], stormstrike: ['storm_strike', 7],
  singe: ['flame_hit', 8, -2], warm: ['warmth', 8], firefly: ['firefly', 8], riptide: ['sea_hit', 9, 2], song: ['deep_song', 9], breach: ['leviathan', 9], echo: ['echoes', 10], echoend: ['echo_end', 10], rewrite: ['rewrite', 10], fate: ['fate', 10], grace: ['golden_page', 10], graceend: ['grace_end', 10] };
/** what warns you on the ground first: [sound, whose, dB, pitch, over the moment it strikes] */
const WARN = { pillar: ['ember_shot', 2, 0, .6], burn: ['ember_hit', 2, -4, .8], starfall: ['meteor_call', 2, 0, 1, true], shell: ['fuse', 6, 0, 1, true], monsoon: ['monsoon', 3], hearth: ['hearth_light', 8], pod: ['pod', 9], leviathan: ['leviathan_rise', 9, 0, 1, true], foretell: ['foretell', 10] };
/** what sounds for as long as it goes on: [sound, whose] */
const LASTS = { beam: ['solar_flare', 8], hearth: ['hearth', 8] };
export const HEARD = { LETS, LANDS, KIND, CAST, FX, WARN, LASTS };
/** hook: { moved(fadeFirst), tip(x, y), own(x, y), hueAt(x, y), held(), blow() } tells the effects about the hero you are standing in */
export function makeVfx({ board, S, say, buzz, sfx, refuse, hook }) {
const nameOf = id => { const u = S.sim.heroes.find(h => h.id === id); return u ? u.name : 'A tower'; };
function events(ev) {
  heard(ev); for (const e of ev) switch (e[0]) {
    case 'hit': { const p = board.at(e[1], e[2], 1.3); if (board.inView(p, 0)) { if (e[6] === K.HERO && e[7] === 7) zap(p, e[4] ? 5 : 3, 5); board.burst(p, e[4] ? 7 : 3, 4, .28, e[4] ? .5 : .3, e[4] ? [1.8, .5, .2] : [1.5, 1.1, .6]); } if (e[5]) me.ps ? buzz('right', .25, 20) : buzz(hook.blow(), .9, 70); break; }
    case 'swing': if (e[5]) { S.learnt.shot = 1; buzz(hook.blow(), .35, 45); } break; case 'shot': if (e[5]) { S.learnt.shot = 1; buzz('right', .6, 40); } break;
    case 'stick': { const p = board.at(e[1], e[2]); p.y = e[3]; if (e[4] === 7) zap(p, 3, 3); board.burst(p, 5, 1.6, .35, .16, [.75, .58, .36], 7, .8); board.fp && board.thrown.stick(HEROES[e[4]].key, p.clone().multiplyScalar(U), e[5], e[7], e[6]); break; }
    case 'clink': { const p = board.at(e[1], e[2]); p.y = e[3]; board.burst(p, 8, 3.4, .3, .18, [1.4, 1.2, .8], 9, .5, 1); if (live) say('Something still protects it', C.dust, 1.2); break; }
    case 'num': if (live && !hook.own(e[1], e[2])) board.text(board.at(e[1], e[2]), e[3], [[1, .9, .7], [.6, .45, 1], [1, .25, .15]][e[4]], e[3] < 150 ? 1 : 1.35); break;
    case 'gold': board.text(board.at(e[1], e[2], .8), '+' + e[3], [1, .75, .2], 1.1); buzz('left', .2, 20); break; case 'heal': board.text(board.at(e[1], e[2]), '+' + e[3], [.3, 1, .5]); break; case 'deny': board.text(board.at(e[1], e[2]), 'Denied', [.7, .6, 1]); break;
    case 'level': { const p = board.at(e[1], e[2]); board.mark(p, 2.6, .8, 4, [1, .85, .35]); board.burst(p, 10, 3, .8, .45, [1.5, 1.2, .4], 1, 1.6); if (e[4] && live) buzz('left', .5, 120); break; }
    case 'hero_death': { const p = board.at(e[1], e[2], 1.2); board.burst(p, 22, 6, .9, .7, e[5] === 0 ? [1.4, .35, .25] : [.9, .5, 1.5]); board.mark(board.at(e[1], e[2]), 4, .8, 4, [1, .3, .2]); if (!live) break; if (e[3] === me.id) { say('You were slain by ' + nameOf(e[4]), C.red); buzz('right', 1, 350); buzz('left', 1, 350); S.aim = -1; } else if (e[4] === me.id) { say('You defeated ' + nameOf(e[3]), C.green); buzz('right', 1, 200); } else say(`${nameOf(e[4])} defeated ${nameOf(e[3])}`, e[5] === 0 ? C.sun : C.dusk, 2.4); break; }
    case 'fall': { board.burst(board.at(e[1], e[2], 1.5), 40, 9, 1.3, 1.1, e[4] === 0 ? [1.3, .8, .4] : [.5, 1.2, 1.2]); board.mark(board.at(e[1], e[2]), 7, 1.2, 4, [1, .8, .5]); if (live && e[3] !== K.CORE) say(`${e[4] === 0 ? 'Your' : 'An enemy'} ${e[3] === K.TOWER ? 'tower has' : 'barracks has'} fallen`, e[4] === 0 ? C.red : C.sun, 4); break; }
    case 'wave': if (live && e[1] === 1) say('The battle begins'); break; case 'boss_up': if (live) say('Old Fenmaw stirs in the river', '#c8e86a', 4); break; case 'boss': if (live) say(TEAM_NAME[e[3]] + ' slew Old Fenmaw', '#c8e86a', 4); break; case 'runes': if (live) say('Runes glow in the river', C.aqua); break;
    case 'rune': board.burst(board.at(e[1], e[2], 1), 16, 4, .8, .5, [[.4, .8, 1.6], [1.7, .4, .2], [.4, 1.5, .5]][e[3]], 2); if (e[4]) say(['Haste: run', 'Fury: double damage', 'Renewal: health and mana'][e[3]], C.aqua); break; case 'plan': if (live) say(e[1], C.sun, 4); break;
    case 'recalled': if (live && me && e[1] === me.id) { S.follow = true; hook.moved(true); } break; case 'cast_try': if (e[2]) refuse(e[2]); break; case 'blink': { const p = board.at(e[1], e[2]), c = HUE[hook.hueAt(e[1], e[2])] || [.9, .6, 1.5], q = board.at(e[1], e[2], 1.2), own = hook.own(e[1], e[2]); board.burst(own ? board.at(e[1], e[2], .3) : q, own ? 8 : 16, 4.2, .55, own ? .26 : .42, c, own ? 3 : 1, own ? .4 : .8, 1); board.mark(p, 2.4, .45, 4, c); if (board.fp) { board.dome(p, 2.1, .42, c.map(v => v * .9), 1, .7); for (let i = 0; i < 16; i++) { const a = i * .3927; board.spark(p.x + Math.cos(a) * 1.1, p.y + .1, p.z + Math.sin(a) * 1.1, 0, rnd(3, 8), 0, rnd(.3, .6), .34, c, 0, 2, 2); } } break; }
    case 'castfx': { const t = hook.tip(e[1], e[2]); board.burst(t || board.at(e[1], e[2], 1.6), t ? 9 : 6, 2.4, .4, t ? .3 : .4, HEROES[e[3]].color, 0, 1, t ? 1 : 0); break; } case 'chain': chainFx(e[1], e[2]); break;
    // Claudia's beam, for as long as the rules let it shine, and Marina's rope
    case 'beam': board.spells.beam(S.sim, e[1]); if (e[5]) buzz(S.castHand, .4, e[4] * 1000); break; case 'drag': board.spells.rope(S.sim, e[1], e[2], e[3]); if (me && e[1] === me.id) { hook.dragged(e[3]); buzz('right', .8, e[3] * 1000); buzz('left', .8, e[3] * 1000); } break; case 'zone': zoneFx(e); break; case 'fx': fx(e[1], e[2], e[3], e[4], e[5], e[6]);
  }
}
function zoneFx([, n, x, y, r, first, life, id, team, mine, cx, cy]) {
  const p = board.at(x, y); switch (n) { case 'arrows': board.mark(p, r, life + .3, 2, [.75, 1, .35, .8]); break; case 'pillar': board.mark(p, r, first, 2, [1, .45, .12]); break; case 'burn': board.mark(p, r, life, 7, [1, .4, .1]); break; case 'starfall': board.mark(p, r, first, 2, [1, .32, .1]); board.meteors.push({ p, t: 0, life: first }); break; case 'monsoon': board.mark(p, r, life, 6, [.3, .85, 1, .8], id); break; case 'shell': board.mark(p, r, first, 2, [.4, 1, .7]); break; case 'thunderbolt': board.mark(p, r + .3, first + .06, 2, [.45, .8, 1.4, .9], id); zap(p, 4, 2.4, 3); if (me && id === me.id) buzz('left', .3, 200); break; case 'storm': gather(p, first, team, mine); break;
    case 'hearth': board.mark(p, r, life, 1, [1, .55, .16, .95]); board.mark(p, r * .9, life, 5, [1, .72, .3, .5]); board.mark(p, r * 1.1, life, 0, [1, .30, .04, .95]); board.spells.hearth(x, y, life); board.burst(p, 12, 3, .7, .5, FIRE, 3); break;
    case 'pod': board.mark(p, r, life, 5, [.35, .85, 1, .55], id); board.spells.pod(S.sim, id, r, life); board.burst(board.at(x, y, .6), 14, 3.4, .7, .45, SEA, 8, .9); break;
    case 'leviathan': board.mark(p, r, first, 2, [.3, .8, 1, .9]); board.spells.leap(cx, cy, x, y, first); if (me && Math.hypot(me.x - cx, me.y - cy) < .5) { buzz('left', .4, 500); buzz('right', .4, 500); } break;
    case 'afterimage': { board.mark(p, r, first, 2, [.4, 1, .55, .75]); board.spells.still(x, y, first); const g = S.sim.heroes.find(h => h.hero === 10 && Math.hypot(h.px - x, h.py - y) < .6) || S.sim.heroes.find(h => h.hero === 10 && h.team === team); g && hook.still(g.id, first); break; }
    case 'foretell': board.spells.fate(S.sim, id, first); board.burst(board.at(x, y, 1.6), 10, 2.6, .6, .36, INK, 2, .8, 1); if (me && id === me.id) buzz('left', .3, 200); }
}
const FW = [[1.7, .35, .85], [1.7, 1.3, .3], [.35, 1.6, 1], [.5, .8, 1.7]];
function firework(p, r, n = 34) { for (let i = 0; i < n; i++) { const a = rnd(6.283), z = rnd(-1, 1), q = Math.sqrt(1 - z * z), s = r * rnd(2.2, 2.9), c = FW[i % 4]; board.spark(p.x, p.y, p.z, Math.cos(a) * q * s, z * s, Math.sin(a) * q * s, rnd(.5, .95), .62, c, 5, 1); } board.spark(p.x, p.y, p.z, 0, 0, 0, .18, r * 1.4, [1.5, 1.3, 1.1]); }
function fx(n, x, y, r, a, b) {
  const p = board.at(x, y), up = (h, dx = 0, dy = 0) => board.at(x + dx, y + dy, h); if (!board.inView(p, r)) return; const ring = (f, i) => { const q = i * f; return [Math.cos(q), Math.sin(q)]; };
  switch (n) {
    case 'slamhit': board.burst(p, 9, 4, .5, .5, [.9, .7, .45], 13); break;
    case 'slam': case 'worldbreaker': board.fp && board.dome(p, r * 1.05, .55, [1.1, .7, .3], 2); board.mark(p, r * 1.1, .7, 4, [1, .75, .4]); board.mark(p, r * .6, .5, 4, [1, .95, .8]); buzz('right', .8, 150); for (let i = 0; i < 22; i++) { const [c, s] = ring(.2856, i), k = r * rnd(.4, .95), q = up(0, c * k, s * k); board.spark(q.x, q.y, q.z, c * 2, rnd(5, 10), s * 2, .8, .8, [.85, .65, .4], 16); } break;
    case 'dash': board.burst(p, 10, 3, .5, .9, [.6, .5, .38], 3); break; case 'tumble': board.burst(p, 8, 3, .4, .7, [.6, .75, .4], 3); break; case 'quick': board.mark(p, 1.8, .5, 4, [.8, 1, .4]); break; case 'shield': case 'bubble': board.fp && board.dome(p, r * 1.5, .7, [.35, .8, 1], 1, .5); board.mark(p, r, .5, 4, [.5, .9, 1]); board.burst(up(1), 10, 2.5, .6, .4, [.5, 1, 1.3], 0); break;
    case 'volley': for (let i = 0; i < 12; i++) { const q = rnd(6.283), k = Math.sqrt(rnd()) * r, w = up(9 + rnd(3), Math.cos(q) * k, Math.sin(q) * k); board.spark(w.x, w.y, w.z, 1.5, -34, .5, .28, .42, [1.1, 1.3, .6], 0, 2, 4.5); } board.burst(p, 6, r, .3, .4, [.8, .7, .4]); break; case 'arrowhit': board.burst(up(1), 6, 4, .3, .4, [1, 1.4, .6]); break;
    case 'fireball': board.fp && board.dome(p, r * 1.05, .38, [1.5, .55, .15], 2, .3); board.burst(up(.8), 20, 6.5, .55, 1.2, [1.6, .5, .12], 6); board.mark(p, r, .45, 4, [1, .55, .2]); break;
    case 'pillar': for (let i = 0; i < 26; i++) { const q = rnd(6.283), k = rnd() * r * .7, w = up(.3, Math.cos(q) * k, Math.sin(q) * k); board.spark(w.x, w.y, w.z, 0, rnd(7, 15), 0, rnd(.4, .8), 1.3, [1.6, .55, .12], 4); } board.mark(p, r, .5, 4, [1, .6, .25]); break;
    case 'meteor': board.fp && board.dome(p, r * 1.3, .7, [1.6, .6, .18], 2, .2); board.burst(up(1), 44, 11, 1, 1.7, [1.6, .5, .12], 12, .8); board.mark(p, r * 1.25, .8, 4, [1, .6, .25]); board.mark(p, r, 2, 7, [1, .4, .1]); buzz('right', 1, 250); buzz('left', 1, 250); break;
    case 'tide': board.fp && board.dome(p, r, .8, [.25, 1, .85], 1); board.mark(p, r, .8, 4, [.35, 1, .9]); board.mark(p, r * .6, .6, 4, [.7, 1, .95]); board.burst(p, 22, 4.5, .8, .6, [.3, 1.2, 1.1], 7, 1.2); break; case 'undertow': board.mark(p, 2, Math.max(.6, a), 6, [.3, .95, 1]); board.burst(p, 12, 3, .6, .6, [.3, 1.1, 1.2], 9, 1.2); break;
    case 'slash': board.burst(up(1.3), 12, 6, .35, .55, [1.1, .8, 1.6]); break; case 'veil': board.burst(up(.6), 16, 1.6, .9, 1.2, [.28, .16, .5], -.6); break;
    case 'knives': board.fp && board.dome(p, r, .3, [.8, .75, 1.2], 1, .3); for (let i = 0; i < 18; i++) { const [c, s] = ring(.349, i), w = up(1.2, c, s); board.spark(w.x, w.y, w.z, c * r * 4.2, 0, s * r * 4.2, .24, .42, [1.1, 1.2, 1.5], 0, 2, 3); } board.mark(p, r, .4, 4, [.85, .8, 1]); break;
    case 'finalcut': board.mark(p, 3, .5, 4, [1, .25, .35]); board.burst(up(1.2), 24, 8, .5, .7, [1.7, .3, .45]); break;
    // Solenne
    case 'thorn': board.burst(up(1.2), 9, 4, .4, .5, [1.5, .3, .8], 4, .6, 1); break; case 'sting': board.burst(up(1.1), 3, 2, .4, .4, [.5, 1.3, .3], 2); break; case 'note': board.burst(up(1), 8, 5, .4, .5, [1.6, .5, 1], 4, .5, 1); break;
    case 'scream': if (board.fp) { board.dome(p, r * 1.05, .55, [1.5, .3, .75], 0, .1); setTimeout(() => board.dome(p, r * .95, .5, [1.3, .55, .95], 0, .1), 90); } for (let i = 0; i < 3; i++) board.mark(p, r * (1 - i * .22), .55 + i * .12, 4, [[1, .25, .6], [1, .5, .8], [1, .85, .95]][i]); for (let i = 0; i < 26; i++) { const [c, s] = ring(.2417, i), w = up(1.5, c, s); board.fp ? board.spark(w.x, w.y, w.z, c * r * 2.4, rnd(-.6, 1.4), s * r * 2.4, .34, .26, i % 2 ? [1.1, .2, .55] : [1.1, .6, .9], 0, 2, 4) : board.spark(w.x, w.y, w.z, c * r * 2.4, rnd(-.5, .8), s * r * 2.4, .38, .7, i % 2 ? [1.6, .3, .8] : [1.6, .9, 1.3], 0, 2, 1.6); } buzz('right', .7, 120); break;
    case 'sing': board.fp && board.dome(p, 3.2, .5, [1.4, .4, .9], 0, .2); board.mark(p, 2.6, .5, 4, [1, .4, .75]); buzz('right', 1, 200); buzz('left', 1, 200); break;
    // Zeus
    case 'thunderbolt': strike(p, false); break; case 'stormstrike': strike(p, true); break;
    case 'leap': { const L = board.bolts, q = board.at(a, b); board.mark(p, 2.8, .5, 4, [.5, .8, 1.4]); board.mark(p, 1.6, .35, 4, [.55, .8, 1.3, .3]); board.burst(p, 7, 3.2, .55, .8, DUST, 5); zap(p, 5, 6, 1.5); if (!hook.own(x, y)) L.arc(p.x, p.y + 1.3, p.z, q.x, q.y + 1.3, q.z, HOP, L.now + TICK, AIR); if (me && me.hero === 7 && here(x, y)) { buzz('right', .6, 90); buzz('left', .6, 90); } break; }
    case 'leapland': { const L = board.bolts, t = L.when(), g = L.dim; L.web(p.x, p.z, r, 10, t, .16, .42, .05, .9 * g); if (!hook.own(x, y)) L.pool(p.x, p.y, p.z, t, .34, r * 1.15, 2.4, .5 * g); L.at(t, () => { board.mark(p, r * 1.1, .4, 4, [.5, .8, 1.5]); board.mark(p, r * .6, .3, 4, [.55, .8, 1.3, .3]); board.burst(p, 8 * g, 4.5, .5, .9, DUST, 9, .5); zap(p, 6 * g, 7); }); if (me && me.hero === 7 && here(x, y)) { buzz('right', .9, 150); buzz('left', .9, 150); } break; }
    // Claudia
    case 'singe': board.burst(up(1), 7, 3.6, .45, .42, FIRE, 3, .7); break; case 'warm': board.burst(up(.5), 9, 1.6, .9, .34, [1.5, .95, .4], -2, .9); board.mark(p, 1.6, .5, 4, [1, .75, .35, .7]); break; case 'sunhit': board.burst(up(1.1), 4, 3.4, .4, .36, FIRE, 2, .6); break;
    case 'firefly': board.burst(up(1), 14, 3, .6, .32, [1.5, .95, .3], 1, .7); board.mark(p, 1.8, .45, 4, [1, .7, .3]); break;
    // Marina
    case 'riptide': board.burst(up(1.1), 14, 4.2, .5, .42, SEA, 10, .7); board.mark(p, 1.8, .5, 4, [.4, .9, 1]); buzz('right', me && me.hero === 9 && here(a, b) ? .7 : 0, 90); break;
    case 'song': board.fp && board.dome(p, r, 1.3, [.16, .52, .85], 1, .06); for (let i = 0; i < 3; i++) board.mark(p, r * (1 - i * .24), .9 + i * .28, 4, [[.3, .8, 1], [.5, .95, 1], [.8, 1, 1]][i]); board.spells.song(x, y); for (let i = 0; i < 18; i++) { const [c, s] = ring(.349, i), w = up(.4, c * 2, s * 2); board.spark(w.x, w.y, w.z, c * r * .55, rnd(.8, 2), s * r * .55, 1.3, .34, i % 3 ? SEA : [.8, 1.1, 1.2], 1); } if (me && me.hero === 9 && here(x, y)) { buzz('right', .5, 300); buzz('left', .5, 300); } break;
    case 'breach': board.fp && board.dome(p, r * 1.1, .8, [.18, .55, .85], 2, .15); board.mark(p, r * 1.2, .9, 4, [.45, .9, 1]); board.mark(p, r * .7, .6, 4, [.85, 1, 1]); for (let i = 0; i < 40; i++) { const q = rnd(6.283), k = Math.sqrt(rnd()) * r * .6, w = up(.3, Math.cos(q) * k, Math.sin(q) * k); board.spark(w.x, w.y, w.z, Math.cos(q) * rnd(1, 5), rnd(6, 15), Math.sin(q) * rnd(1, 5), rnd(.7, 1.3), rnd(.4, .9), i % 4 ? [.3, .75, 1] : [.75, 1, 1.1], 17); } buzz('right', 1, 260); buzz('left', 1, 260); break;
    // Gigi
    case 'echo': board.burst(up(1), 16, 2.6, .7, .4, INK, 0, .8); board.mark(p, 1.7, .5, 4, [.4, 1, .6]); break; case 'echoend': board.burst(up(1), 12, 2.2, .7, .34, INK, -2, .7); break;
    case 'rewrite': board.fp && board.dome(p, r * 1.05, .5, [.22, .85, .42], 1, .15); board.mark(p, r, .55, 4, [.45, 1, .6]); for (let i = 0; i < 24; i++) { const [c, s] = ring(.2618, i), w = up(rnd(.3, 1.9), c * .8, s * .8); board.spark(w.x, w.y, w.z, c * r * 2, rnd(-.5, 1.5), s * r * 2, .45, .34, i % 3 ? INK : GILT, 2, 2, 2.2); } break;
    case 'fate': board.fp && board.dome(up(1), 2.1, .5, [.25, .9, .45], 1, .1); board.burst(up(1.3), 22, 5, .7, .46, INK, 5, .6); board.burst(up(1.8), 8, 3, .8, .4, GILT, 3, .8, 1); board.mark(p, 2.2, .5, 4, [.5, 1, .6]); if (me && here(x, y)) { buzz('right', .8, 160); buzz('left', .8, 160); } break;
    case 'grace': board.fp && board.dome(p, r, 1.1, [.42, .62, .22], 1, .05); board.mark(p, r, 1, 4, [1, .85, .4]); board.mark(p, r * .7, .8, 4, [.5, 1, .6]); for (let i = 0; i < 26; i++) { const [c, s] = ring(.2417, i), w = up(.3, c * 1.5, s * 1.5); board.spark(w.x, w.y, w.z, c * r * .6, rnd(1, 3.5), s * r * .6, rnd(.9, 1.4), .36, i % 2 ? GILT : INK, 1.5); } if (me && me.hero === 10 && here(x, y)) { buzz('right', .8, 350); buzz('left', .8, 350); } break;
    case 'graceend': board.mark(p, 2, .6, 4, [1, .85, .45]); board.burst(up(.4), 14, 2, .9, .36, GILT, -1.5, .9); break;
    // Tamaya
    case 'sparkhit': board.burst(up(1), 7, 5, .4, .5, FW[rnd(4) | 0], 7, .7, 1); break; case 'fever': board.mark(p, 1.4 + r * .5, .5, 4, [.4, 1.3, .9]); break; case 'shell': firework(up(1.6), r, 30); for (let i = 0; i < 16; i++) { const w = up(.3, rnd(-1, 1), rnd(-1, 1)); board.spark(w.x, w.y, w.z, rnd(-2, 2), rnd(8, 14), rnd(-2, 2), .55, .6, FW[i % 4], 14, 2, 1.2); } board.mark(p, r, .5, 4, [.6, 1, .8]); buzz('right', .5, 90); break;
    case 'finale': { const q = board.at(a, b, 2.2), e = up(1.6); for (let i = 0; i < 22; i++) { const k = i / 21; board.spark(q.x + (e.x - q.x) * k, q.y + (e.y - q.y) * k + Math.sin(k * 3.14) * 1.4, q.z + (e.z - q.z) * k, rnd(-.6, .6), rnd(.8), rnd(-.6, .6), .3 + k * .25, .75, FW[i % 4], 2, 1); } board.fp && board.dome(board.at(x, y, 1.4), 4.6, .6, [1.5, .7, .9], 2, .15); firework(up(2.2), 5, 60); firework(up(4.2, .8, -.6), 3.2, 26); board.mark(p, 4.5, .8, 4, [1, .6, .8]); board.mark(p, 3, .6, 4, [1, .95, .7]); buzz('right', 1, 260); buzz('left', 1, 260); }
  }
}
// ---------------------------------------------------------------- Zeus. Every stroke asks the bolts when it may light up, so a crowd of them still reads as one soft brightening
/** a few streaks that jump off whatever is charged */
function zap(p, n, sp, up = 4) { for (let i = 0; i < n; i++) { const a = rnd(6.283), s = sp * rnd(.4, 1); board.spark(p.x, p.y + .15, p.z, Math.cos(a) * s, rnd(.3, 1) * up, Math.sin(a) * s, rnd(.22, .42), rnd(.14, .24), i % 3 ? ZAP : PALE, 9, 2, 1.4); } }
/** lightning that jumps from one to the next. path: where he stands, then everyone it strikes */
function chainFx(path, mine) {
  const n = Math.min(8, path.length), [x, y] = path[0]; if (!path.some(q => board.inView({ x: q[0], z: q[1] }, 1))) return; const L = board.bolts, t = L.when(), g = L.dim, z = board.fp && S.sim.heroes.find(h => h.hero === 7 && Math.hypot(h.x - x, h.y - y) < 1), a = z && board.live.get(z.id), tip = hook.tip(x, y), from = tip || (a ? a.tip(board.at(x, y)).multiplyScalar(1 / U) : board.at(x, y, 2.3));
  for (let i = 0; i < n; i++) { const q = i ? board.at(path[i][0], path[i][1], 1.55) : from; WAY[i * 3] = q.x; WAY[i * 3 + 1] = q.y; WAY[i * 3 + 2] = q.z; if (!i) continue; const T = t + HOP_T * i, own = hook.own(q.x, q.z); L.at(T, () => zap(q, own ? 1 : 3 * g, 4, 3)); if (!own) L.pool(q.x, q.y - 1.5, q.z, T, .36, 1.9, 1.5, .55 * g); if (me && Math.hypot(q.x - me.x, q.z - me.y) < .3) { buzz('right', .8, 110); buzz('left', .8, 110); } }
  L.chain(WAY, n, t, Math.sqrt(g), !!tip); if (mine) buzz('right', .55, 90);
}
/** A bolt out of the sky, taller when it is his storm. One that falls on you comes down a pace in front of you, where you can see it and it is not in your eyes */
function strike(p, tall) {
  const L = board.bolts, own = hook.own(p.x, p.z), hit = me && Math.hypot(p.x - me.x, p.z - me.y) < .3, t = L.when(.03), g = L.dim, T = t + .06; if (own && head) { const e = head.elements, l = Math.hypot(e[8], e[10]) || 1; p = board.at(p.x - e[8] / l * 1.4, p.z - e[10] / l * 1.4); } L.sky(p.x, p.y, p.z, t, board.fp ? tall ? 46 : 32 : tall ? 18 : 13, own ? .12 : .34, Math.sqrt(g)); L.web(p.x, p.z, tall ? 3 : 2.4, 7, T, .08, 1.2, .035, .8 * g); if (!own) L.pool(p.x, p.y, p.z, T - .03, .42, tall ? 5 : 4.2, 3.2, g);
  L.at(T, () => { zap(p, 5 * g, 8, 6); if (g > .6) board.burst(p, 3, 3, .5, .8, DUST, 6); for (let i = 0; i < 3; i++) board.mark(board.at(p.x + rnd(-.5, .5) * i, p.z + rnd(-.5, .5) * i), 2.1 - i * .5, 8 - i, 8, [.01, .01, .02, .8]); });
  const k = hit ? 1 : me && me.hero === 7 && S.sim.time - mineT < 2 ? .8 : 0; if (k) { buzz('right', k, 180); buzz('left', k, 180); }
}
/** the sky answers him: the ground darkens round him, a glow rolls about, and a thread of light climbs from his hand */
function gather(p, first, team, mine) {
  const L = board.bolts; if (live && !mine) say('Zeus calls down the storm', team === 0 ? C.sun : C.dusk, 2.4); if (mine) { buzz('right', .35, 480); buzz('left', .35, 480); } if (!board.inView(p, 10)) return;
  L.gather(p.x, p.y, p.z, first + 1.5, board.fp ? 25 : 12); const a = hook.tip(p.x, p.z) || board.at(p.x, p.z, 2.6); L.call(a.x, a.y, a.z, board.fp ? 34 : 14, first - .1);
}
// ---------------------------------------------------------------- what you hear
let me = null, head = null, live = false, inside = false, lift = 0, sim = null, who = -1, beat = 0, mineT = -9, kills = [], blood = false, danger = 0, quip = 0, empty = 0, soak = false, bathed = 0; const walk = new Float32Array(16);
const to = (x, y, h = 1) => board.at(x, y, h).applyMatrix4(board.matrixWorld), here = (x, y) => !!me && Math.hypot(me.x - x, me.y - y) < .8, far = (x, y) => Math.hypot(x * U - sfx.ear.x, y * U - sfx.ear.z), close = (x, y, r) => board.fp ? far(x, y) < r : board.inView({ x, z: y }, 0), after = (s, f) => { const m = S.sim; setTimeout(() => S.sim === m && f(), s * 1000); };
const herald = (line, late) => sfx.say('herald', line, null, { late }), says = (line, o) => sfx.say(HEROES[me.hero].key, line, null, o), nearby = (h, line) => { if (h && h !== me && close(h.x, h.y, 22)) sfx.say(HEROES[h.hero].key, line, to(h.x, h.y, 1.7)); };
/** what is underfoot: the river bed or a fountain, the paving of the two bases, or grass and packed earth */
const ground = (x, y) => board.hAt(x, y) < -.7 || HOME.some(q => { const d = Math.hypot(x - q.x, y - q.y); return d < SPRING && d > 3.3; }) ? 'water' : Math.min(Math.hypot(x + 50, y - 50), Math.hypot(x - 50, y + 50)) < 17 ? 'stone' : 'grass';
/** my: yours, so a little louder and never dropped. While you look out of your own eyes, what happens where you stand has no direction. o.wide: heard on the war table even when it is out of sight */
function put(n, x, y, db = 0, my = false, o) {
  if (!n) return; if (my) { o = { ...o, own: true }; db += 4; if (inside && Math.hypot(me.x - x, me.y - y) < 1.9) { sfx.play(n, db, null, o); return; } } if (!board.fp && !board.inView({ x, z: y }, 1)) { if (!o || !o.wide) return; db -= 8; } sfx.play(n, db + lift, to(x, y), o);
}
/** does a blow ring or thud: walls, machines, Garrun, and anyone who has bought enough plate */
const plated = (kind, x, y) => kind >= K.TOWER || kind === K.SIEGE || kind === K.BOSS || kind === K.HERO && S.sim.heroes.some(h => (h.hero === 0 || h.armor > 10) && Math.hypot(h.x - x, h.y - y) < .8);
/** one pass over what happened in this tick */
function heard(ev) {
  me = S.sim.player; live = S.state === 'play'; inside = !!me && hook.own(me.x, me.y); lift = (S.state === 'menu' ? -9 : 0) + (board.fp ? 0 : Math.max(-10, Math.min(0, 20 * Math.log10(board.zoom / .04) - 2))); const now = S.sim.time;
  for (let i = 0; i < ev.length; i++) { const e = ev[i], x = e[1], y = e[2]; switch (e[0]) {
    case 'swing': case 'shot': { const h = e[3] === K.HERO, my = h && (e[5] || me && me.hero === e[4] && here(x, y)), n = h ? LETS[e[4]] : KIND[e[3]][0]; if (e[0] === 'swing') { put(n, x, y, 0, my, { land: my ? Math.max(.02, me.wind) : .32, rate: e[3] === K.BOSS ? .75 : 1 }); break; } if (my) empty = 1; put(n, my ? me.x : x, my ? me.y : y, 0, my); break; }
    case 'hit': { const h = e[6] === K.HERO, my = e[5] || e[9], k = KIND[e[6]]; if (h) put(LANDS[e[7]], x, y, 0, my); else if (k && k[1]) put(k[1], x, y, k[2], my); if (e[4]) put('hit_crit', x, y, 0, my); if (my || h && !LANDS[e[7]]) put(plated(e[8], x, y) ? 'hit_armor' : 'hit_flesh', x, y, e[9] ? 3 : h && !LANDS[e[7]] ? 5 : 0, my); break; }
    case 'stick': put(LANDS[e[4]], x, y, -11, true); break; case 'clink': put('hit_armor', x, y, 3, true); break;
    // a cast is heard at its loudest as it leaves, .16 s after it begins
    case 'castfx': { const h = e[3], s = e[4], my = e[5] || me && me.hero === h && here(x, y); if (my) mineT = now; put((CAST[h] || [])[s], x, y, 0, my, h === 7 ? { by: .66, wide: true } : { land: .16 }); if (!live) break; if (s === 3) my ? says('ult', { must: true, first: true, late: 1.2 }) : nearby(S.sim.heroes.find(u => u.hero === h && Math.hypot(u.x - x, u.y - y) < 1), 'ult'); else if (my && now > quip && Math.random() < .2) { quip = now + 25; says('cast'); } break; }
    case 'zone': case 'fx': { const z = e[0] === 'zone', r = (z ? WARN : FX)[e[1]], my = z ? !!e[9] : !!me && !!r && me.hero === r[1] && now - mineT < 4; if (!r || e[1] === 'monsoon') break; put(r[0], e[2], e[3], r[2] || 0, my, { rate: r[3] || 1, by: z && r[4] ? e[5] : undefined, land: e[1] === 'sing' ? .6 : undefined }); if (!z && r[4]) put(r[4], e[2], e[3], -4, my); break; }
    case 'chain': { const q = e[1][1] || e[1][0]; put(FX.chain[0], q[0], q[1], 0, e[2]); break; }
    case 'beam': put('flare_on', e[2], e[3], 0, e[5]); break; case 'drag': { const a = S.sim.byId(e[1]), b = S.sim.byId(e[2]); if (a) put('riptide_pull', a.x, a.y, 0, !!me && (a === me || b === me)); break; }
    // twice in a row: where they left and where they are now. The cast already made the first half's sound, except on the way home
    case 'blink': { const off = ev[i + 1] && ev[i + 1][0] === 'blink', n = ev[off ? i + 2 : i + 1], home = n && n[0] === 'recalled'; if (off) { if (home && !(me && n[1] === me.id)) put('blink_out', x, y, -6); } else if (home || hook.hueAt(x, y) !== 10) put(home ? 'arrive' : 'blink_in', x, y, 0, here(x, y)); break; }
    case 'die': { const k = e[3]; if (k === K.BOSS) put('boss_death', x, y, 0, false, { own: true, wide: true }); else if (k === K.SIEGE) put('siege_hit', x, y, -3, false, { rate: .85 }); else put(e[4] === 0 ? 'creep_death_a' : 'creep_death_b', x, y, k === K.BRUTE ? 3 : 0, false, { rate: k === K.BRUTE ? .7 : k === K.BOAR ? .85 : 1 }); break; }
    case 'hero_death': { if (!live) break; const v = S.sim.heroes.find(h => h.id === e[3]), one = !blood && e[4] >= 0; if (one) blood = true;
      if (v === me) { sfx.play('self_death'); says('death', { must: true, first: true, late: 1.5 }); if (one) herald('first', 5); herald('fallen', 6); break; } nearby(v, 'death');
      if (e[4] === me.id) { kills = kills.filter(t => now - t < 10); kills.push(now); const n = kills.length; sfx.play('hero_kill', 2); herald(n > 2 ? 'triple' : n > 1 ? 'double' : one ? 'first' : 'slain', 4); says('kill', { must: n < 2, late: 6 }); break; }
      sfx.play(e[5] === 0 ? 'hero_kill' : 'ally_death', e[5] === 0 ? -8 : -2); if (one) herald('first', 5); if (e[5] === 0 && now > quip && close(x, y, 14)) { quip = now + 25; says('taunt', { late: 4 }); } break; }
    case 'fall': put(e[3] === K.CORE ? 'heart_fall' : 'tower_fall', x, y, 0, false, { own: true, wide: true, rate: e[3] === K.RAX ? .86 : 1, land: e[3] === K.CORE ? .15 : undefined }); if (live && e[3] === K.TOWER) herald(e[4] === 0 ? 'tower_ours' : 'tower_theirs', 5); else if (live && e[3] === K.RAX) sfx.play('war_horn', -3); break;
    case 'wave': if (live && e[1] === 1) { sfx.play('war_horn', -2); after(1.1, () => herald('begin')); } break;
    case 'boss_up': { const b = S.sim.boss; if (b) put('boss_roar', b.x, b.y, 0, false, { own: true, wide: true }); if (live) after(1.4, () => herald('boss', 5)); break; } case 'boss': if (live && e[3] === 0) sfx.play('war_horn', -3); break;
    case 'runes': for (const r of S.sim.runes) put('rune', r.x, r.y, -5, false, { rate: .8, gap: 0 }); break; case 'rune': put('rune', x, y, 0, e[4]); break; case 'respawn': me && e[3] === me.id ? sfx.play('respawn', 3, null, { land: .35 }) : put('respawn', x, y, -5); break;
    case 'level': if (e[4] && live) sfx.play('level_up'); break; case 'gold': sfx.play('gold', Math.min(5, (e[3] - 80) / 70), null, { rate: e[3] > 240 ? .86 : 1 }); break; case 'ui': sfx.ui({ error: 'denied', level: 'learn' }[e[1]] || e[1]); break;
    // the Heart breaks first, then the music, then the words
    case 'win': { if (S.state === 'menu') break; const w = e[1] === 0; sfx.tune('', 1.5); after(1.8, () => sfx.tune(w ? 'victory' : 'defeat')); after(2.6, () => { herald(w ? 'victory' : 'defeat', 5); if (w) says('win', { must: true, late: 9 }); }); }
  } }
  // the fountain at home: you feel, hear and read that it heals you, and when it is done
  if (me && live) { const well = me.hpf > .995 && me.mp > me.maxmp * .995; if (!me.alive || !me.bath) soak = false; else if (soak && well) { soak = false; say('Healed', C.green, 1.4); } else if (!soak && (me.hpf < .97 || me.mp < me.maxmp * .97)) { soak = true; S.learnt.bath = 1; if (now > bathed) { bathed = now + 12; sfx.play('mend', -6); say('The fountain heals you', C.aqua, 2); buzz('right', .25, 220); buzz('left', .25, 220); } } }
  // other heroes' feet: a soft step for every stride they really take. Somebody you cannot see gives nothing away
  if (board.fp) S.sim.heroes.forEach((h, i) => { const d = Math.hypot(h.x - h.px, h.y - h.py); if (h === me || !h.alive || h.invis > 0 || d > 1.5 || (walk[i] += d) < 1.35) return; walk[i] = 0; if (far(h.x, h.y) < 9.5) sfx.foot(to(h.x, h.y, .1), ground(h.x, h.y), false); });
}
/** a new match: nothing of the old one goes on */
function fresh() { sim = S.sim; me = sim.player; sfx.hush(); kills = []; blood = soak = false; danger = quip = empty = bathed = 0; mineT = -9; walk.fill(0); if (S.state !== 'play') return; sfx.play('war_horn', 0, null, { wait: 1.5 }); after(1.5, () => says('start', { must: true, late: 5 })); }
/** once a frame, paused or not: where your ears are, and everything that lasts longer than a moment. m: the head */
function hear(m) {
  head = m; sfx.listen(m); if (S.sim !== sim) fresh(); if (empty) { const h = hook.held(); if (empty === 1 && h < .5) empty = 2; else if (empty === 2 && h >= .5) { empty = 0; if (me && me.hero === 5) sfx.play('dagger_draw'); } }          // the next dagger comes to hand
  if (S.time < beat) return; beat = S.time + .1; const still = S.state === 'pause', run = !still && S.sim.winner < 0, on = still ? .5 : 1, now = S.sim.time, e = m.elements; sfx.headset(S.xr); sfx.calm(still); if (S.hero !== who) { who = S.hero; sfx.hero(HEROES[who].key, [LETS[who], LANDS[who], who === 5 && 'dagger_draw', ...(CAST[who] || []), ...[...Object.values(FX), ...Object.values(WARN), ...Object.values(LASTS)].filter(r => r[1] === who).map(r => r[0])].filter(Boolean)); }
  // as long as its owner does it: somebody on the way home, the storm over Maelis
  for (const h of S.sim.heroes) { const own = h === me, ear = own && inside, a = 'home' + h.id, b = 'rain' + h.id; if (run && h.alive && h.chan > 0 && (own || close(h.x, h.y, 25))) sfx.hold(a, 'recall', own ? 4 : -3, ear ? null : to(h.x, h.y), 3.5 - h.chan, 3.5); else sfx.release(a, .12); if (run && S.sim.zones.some(z => z.eff === 'monsoon' && z.src === h && !z.dead) && (own || close(h.x, h.y, 45))) sfx.hold(b, 'monsoon', own ? 2 : 0, ear ? null : to(h.x, h.y)); else sfx.release(b, .5);
    // Claudia's beam, and the fire she lit, which stays where it is
    const f = 'sun' + h.id, g = 'fire' + h.id, z = run && h.hero === 8 && S.sim.zones.find(z => z.eff === 'hearth' && z.src === h && !z.dead); if (run && h.alive && h.beam && (own || close(h.x, h.y, 60))) sfx.hold(f, LASTS.beam[0], own ? 2 : 0, ear ? null : to(h.x, h.y)); else sfx.release(f, .3); if (z && close(z.x, z.y, 30)) sfx.hold(g, LASTS.hearth[0], own ? 2 : 0, to(z.x, z.y, .4)); else sfx.release(g, .6); }
  // the wood you stand in, the river along x = z a little up and down stream of you, the fountain at home. The war table only hints at it
  const fp = board.fp, X = fp ? e[12] : board.focus.x * U, Z = fp ? e[14] : board.focus.y * U, s = (X - Z) * .7071, t = Math.max(0, Math.min(1, (s + 7) / 14)), dusk = t * t * (3 - 2 * t), k = on * (fp ? 1 : .2), c = (X + Z) / 2, side = s < 0 ? -1 : 1, F = 55 * U * side; sfx.surround('amb_forest', k * (1 - dusk)); sfx.surround('amb_dusk', k * dusk);
  for (const d of [-4, 4]) sfx.surround('amb_river', fp && Math.abs(s) < 26 ? on : 0, { x: c + d, y: -.5, z: c + d }, 'river' + d); sfx.surround('amb_fountain', fp && Math.hypot(X - F, Z + F) < 20 ? on : 0, { x: F, y: 1.2, z: -F });
  // drums once a base is open or your own Heart is under attack
  if (S.sim.builds.some(b => b.tier > 2 && !b.alive)) danger = 1e9; else if (now - S.sim.core[0].lastHurt < 1) danger = now + 20; if (S.state !== 'over') sfx.tune(S.state === 'menu' ? 'menu' : now < danger ? 'peril' : 'battle');
}
return { events, hear, ground };
}
