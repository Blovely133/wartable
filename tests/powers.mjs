// The clock of all the powers, with no graphics: when each one leaves the hand, when it arrives, and that harm comes when one sees it: node tests/powers.mjs
import { readFileSync } from 'node:fs'; import { gunzipSync } from 'node:zlib'; import { Sim } from '../js/sim.js'; import { K, HEROES, AIM, TICK } from '../js/data.js'; import { info } from '../js/abilities.js';
const map = JSON.parse(readFileSync(new URL('../assets/map.json', import.meta.url))); let bad = 0; const ok = (n, v, x = '') => { console.log(v ? 'ok  ' : 'FAIL', n, x); if (!v) bad++; }, near = (a, b, e = .0501) => Math.abs(a - b) <= e, put = (e, x, y) => { e.x = e.px = x; e.y = e.py = y; return e; };
/** seconds from the press until it leaves, power by power. null: it is always there. The motions, the hands and the sounds are made for these numbers: whoever changes one here has to change them all */
const CLOCK = { garrun: [.35, .30, .10, .45], wrenna: [.35, .05, .05, .35], cindra: [.25, .35, .20, .30], maelis: [.20, .30, .20, .30], sable: [.25, null, .20, .20], solenne: [.25, .20, .10, .45], tamaya: [.35, .35, null, .30], zeus: [.20, .25, .10, .45], claudia: [.35, .25, .20, .25], marina: [.30, .20, .45, .40], gigi: [.20, .30, .20, .30], rowan: [.30, .20, .40, .40], bones: [.30, .15, .25, .35] };
// one hero on open ground, all others asleep far away, and as many boars as one likes
const fresh = (hero, rank = 1) => { const s = new Sim(map, { pick: hero, diff: 1, seed: 7, allBots: false, sight: 1.4 }), u = s.player; u.fp = true; put(u, 24, 24); s.waveT = 1e9; for (const h of s.heroes) if (h !== u) { put(h, h.team ? 40 + h.slot * 2 : -40 - h.slot * 2, h.team ? -34 : 34); Object.assign(h, { bot: false, stun: 99, hp: 5000, maxhp: 5000, hpr: 0, mres: 0 }); } u.level = 15; u.ranks = [rank, rank, rank, Math.min(3, rank)]; s.recalc(u); u.mp = u.maxmp = 5000; u.hp = u.maxhp = 5000; s.step(); s.vision(); s.events.length = 0; return [s, u, s.heroes.filter(h => h.team === 1), s.heroes.filter(h => h.team === 0 && h !== u)]; };
const foe = (s, x, y, hp = 9000) => { const e = put(s.neutral(K.BOAR, x, y, -3), x, y); e.maxhp = e.hp = hp; e.stun = 99; e.mres = 0; return e; };
const run = (s, n, f) => { const E = []; for (let i = 0; i < n; i++) { s.step(); for (const e of s.events) { e.at = s.time; E.push(e); } s.events.length = 0; f && f(i); } return E; };
/** casts, and says when what happened, counted from the picture in which the cast began */
const cast = (s, slot, x, y, id = -1, n = 40, f) => { let t0 = null; const u = s.player; s.cmds.push(['cast', slot, x, y, id]); const E = run(s, n, () => { if (t0 === null && u.castt >= 0) t0 = s.time; f && f(t0 === null ? -1 : s.time - t0); }), c = E.find(e => e[0] === 'castfx'); for (const e of E) e.t = e.at - (c ? c.at : 0); return E; };
/** the first trace of a power after the castfx: something on the ground, in the air, on a body */
const trace = (E, u) => E.find(e => e[0] === 'zone' && e[12] === u.id || e[0] === 'fx' && e[7] === u.id && e[1] !== 'fever' || e[0] === 'blink' && e[3] === u.id || ['arc', 'beam', 'rootwalk', 'stag', 'echo'].includes(e[0]) || e[0] === 'made');

{ // every power leaves when the clock says, and tells everybody beforehand how long it will take
  const early = [], lies = [], none = [];
  for (const [h, H] of HEROES.entries()) for (let s = 0; s < 4; s++) {
    const at = CLOCK[H.key][s], a = H.ab[s]; if (at === null) { if (a.aim !== AIM.NONE && a.aim !== undefined && a.point !== undefined) lies.push(H.key + s + ' has a time but needs none'); continue; } if (a.point !== at) { early.push(`${H.key}${s} ${a.point} instead of ${at}`); continue; }
    const [S, u, foes, friends] = fresh(h), R = info(u, s).range || 5, d = Math.min(4, R - .5), e = foe(S, u.x + d, u.y); if (h === 11) put(foes[0], u.x + 9, u.y - 2); put(friends[0], u.x + 3, u.y + 1); const made = new Set(S.projs), units = S.units.length, x = a.aim === AIM.MAP ? -20 : u.x + d, y = a.aim === AIM.MAP ? 20 : u.y, mp = u.mp; let left = null; const E = cast(S, s, x, y, a.aim === AIM.ALLY ? friends[0].id : e.id, 20, t => { if (left === null && (S.projs.some(p => p.src === u && !p.attack && !made.has(p)) || S.units.length > units || u.shield > 0 || u.asT > 0 || u.beam || u.chanTo)) left = t; }), c = E.find(e => e[0] === 'castfx'), q = trace(E, u), t = Math.min(left ?? 9, q ? q.t : 9);
    if (!c || t > 5) none.push(H.key + s + (c ? '' : ' was not cast: ' + (E.find(e => e[0] === 'cast_try') || [])[2])); else { if (!near(t, at)) early.push(`${H.key}${s} left after ${t.toFixed(2)} instead of ${at}`); if (!near(c[7], at, .001)) lies.push(`${H.key}${s} says ${c[7]}`); if (!(a.aim === AIM.MAP) && u.mp >= mp) lies.push(H.key + s + ' cost nothing'); }
  }
  ok('every power has its own moment, and leaves in it', !early.length, early.join(', ')); ok('and says so when the hand goes up', !lies.length, lies.join(', ')); ok('each of them leaves a trace', !none.length, none.join(', '));
}

{ // Final Cut stays as it is: to everybody else he does it with the motion he has always done it with. His packed motions hold the other three powers, and none for it
  const b = gunzipSync(readFileSync(new URL('../assets/fp/casts/sable.bin.gz', import.meta.url))), have = Object.keys(JSON.parse(b.subarray(4, 4 + b.readUInt32LE(0)))), named = /sable: \['dag_stab', null, 'maul_slam', 'dag_stab'\]/.test(readFileSync(new URL('../js/actors.js', import.meta.url), 'utf8')); ok('Final Cut looks to others as it always has', have.join() === '0,1,2' && named, have.join());
}

{ // rings run outwards: each one is reached when the ring has got to him, wherever he has gone meanwhile
  for (const [h, s, v, r] of [[0, 3, 30, 7.5], [5, 2, 20, 6.4], [9, 2, 25, 9]]) {
    const [S, u] = fresh(h), D = [1.5, 3, 4.5, 6].map(d => [d, foe(S, u.x + d, u.y)]), out = foe(S, u.x - r - 1.6, u.y), at = CLOCK[HEROES[h].key][s], T = D.map(() => null), hurt = e => e.hp < e.maxhp || e.slowT > 0; cast(S, s, u.x, u.y, -1, 30, t => { D.forEach(([d, e], i) => { if (T[i] === null && hurt(e)) T[i] = t; }); });
    ok(`${HEROES[h].ab[s].name}: the ring runs ${v} paces a second, and nobody beyond its edge feels it`, T.every((t, i) => t !== null && near(t, at + D[i][0] / v, .0751)) && T[3] > T[0] && !hurt(out), T.map((t, i) => D[i][0] + ': ' + (t ?? 9).toFixed(2)).join(', '));
  }
  const [S, u] = fresh(5), e = foe(S, u.x + 5.5, u.y); cast(S, 2, u.x, u.y, -1, 20, t => { if (t > .11 && t < .2) put(e, u.x + 9, u.y); }); ok('whoever was inside when she screamed is hurt, also if he runs', e.hp < e.maxhp);
}

{ // what leaves the hand is on its way even if its owner falls, and what has not left yet never comes
  const dead = (h, s, kill) => { const [S, u] = fresh(h), e = foe(S, u.x + 4, u.y), E = cast(S, s, u.x + 4, u.y, e.id, 40, t => { if (u.alive && t >= kill - 1e-6) S.kill(null, u); }); return [e.hp < e.maxhp, trace(E, u)]; };
  ok('he falls after it has left: it still arrives', [[0, 3, .50], [5, 2, .15], [5, 3, .50], [6, 3, .35], [7, 0, .25], [7, 1, .30]].every(q => dead(...q)[0])); ok('he falls before: nothing comes', [[0, 3, .30], [5, 3, .30], [7, 1, .15], [7, 3, .30]].every(q => { const r = dead(...q); return !r[0] && !r[1]; }));
  const [S, u] = fresh(5), e = foe(S, u.x + 4, u.y), mp = u.mp, E = cast(S, 3, u.x + 4, u.y, -1, 20, t => { if (t > .2 && t < .3) S.stunUnit(u, .3); }); ok('a stun breaks it off, and it has cost nothing', e.hp === e.maxhp && u.cds[3] <= 0 && u.mp >= mp && !trace(E, u));
  { const [S, u] = fresh(6), e = foe(S, u.x + 6, u.y, 300); cast(S, 3, e.x, e.y, e.id, 40, t => { if (t > .4 && e.alive) S.kill(null, e); }); ok('a rocket on its way to somebody who falls meanwhile hurts nobody', !e.alive && S.time > 0); }
}

{ // from the moment it leaves to the moment it is felt
  const felt = (h, s, d, side = 0) => { const [S, u] = fresh(h, 4), e = foe(S, u.x + d, u.y + side); let T = null; cast(S, s, e.x, e.y, e.id, 90, t => { if (T === null && e.hp < e.maxhp) T = t; }); return T; }, W = [['Thorn Note at 6 paces', 5, 0, 6, .55], ['Crescendo at 8 paces', 5, 3, 8, .87], ['Sky Chain', 7, 0, 6, .30], ['Thunderbolt', 7, 1, 8, .45], ["Eagle's Leap", 7, 2, 8, .55], ['Grand Finale', 6, 3, 9, .55], ['Shadowstep', 4, 0, 6, .35], ['Final Cut', 4, 3, 2.5, .30], ['Shockwave at 6 paces', 0, 0, 6, .65], ['Piercing Shot at 8 paces', 1, 0, 8, .56], ['Fireball at 8 paces', 2, 0, 8, .63], ['Cinder Pillar', 2, 1, 8, .95], ['Starfall', 2, 3, 8, 1.55], ['Rain of Arrows', 1, 3, 8, .70], ['Undertow at 8 paces', 3, 1, 8, .68], ['Sparkler Line at 8 paces', 6, 0, 8, .73], ['Ground Shell', 6, 1, 8, .90], ['Ember Wave at 8 paces', 8, 0, 8, .77], ['Riptide at 8 paces', 9, 0, 8, .66], ['Leviathan', 9, 3, 8, 1.75], ['Foretell', 10, 0, 8, 3.20], ['Bramble Ring', 11, 0, 8, .60]];
  const R = W.map(([n, h, s, d, t]) => [n, t, felt(h, s, d)]), off = R.filter(([, t, T]) => T === null || Math.abs(T - t) > .101); ok('they arrive when the book says', !off.length, off.map(([n, t, T]) => `${n} ${T === null ? 'never' : T.toFixed(2)} instead of ${t}`).join(', ') || R.slice(0, 4).map(([n, , T]) => n + ' ' + T.toFixed(2)).join(', '));
}

{ // what runs along the ground hurts with a flat front, and yet it reaches as far as it always has: these are the farthest boars the old circle got to
  const OLD = [[0, 0, 15.25], [1, 0, 21.5], [2, 0, 20], [3, 1, 16.5], [5, 3, 19.75], [6, 0, 18.5], [8, 0, 16.5], [9, 0, 14.5]], off = [];
  for (const [h, s, far] of OLD) { let d = far - 3, last = 0; for (; d < far + 2; d += .25) { const [S, u] = fresh(h, 3), e = foe(S, u.x + d, u.y); S.near(u.x + d / 2, u.y, d / 2 + 2).forEach(o => { if (o !== e && o !== u) put(o, -40, 40); }); cast(S, s, u.x + 8, u.y, -1, 55); if (e.hp < e.maxhp) last = d; } if (Math.abs(last - far) > .8) off.push(`${HEROES[h].ab[s].name} ${last} instead of ${far}`); }
  ok('waves reach as far as before', !off.length, off.join(', '));
}

{ // Solenne: the thorn and the wall
  const [S, u] = fresh(5, 4), e = foe(S, u.x + 6, u.y), E = cast(S, 0, e.x, e.y, e.id, 150), T = E.filter(q => q[0] === 'fx' && q[1] === 'thorn'), N = E.filter(q => q[0] === 'fx' && q[1] === 'sting'); ok('the thorn stings six times, a second apart', T.length === 1 && T[0][5] === e.id && N.length === 6 && N.every((q, i) => near(q.at - T[0].at, i + 1, .0501)), N.map(q => (q.at - T[0].at).toFixed(2)).join(' ')); ok('every sting says whom, by whom, and which is the last', N.every((q, i) => q[5] === e.id && q[7] === u.id && !!q[6] === (i === 5)));
  { const [S, u] = fresh(5, 4), W = []; cast(S, 3, u.x + 8, u.y, -1, 40, () => { for (const p of S.projs) if (p.eff === 'crescendo') W.push([p.x - u.x, p.r]); }); const at = d => W.reduce((a, b) => Math.abs(b[0] - d) < Math.abs(a[0] - d) ? b : a)[1]; ok('the wall gets wider as it goes: 2.1, 2.6, 3.4 to each side at 4, 8, 15 paces', near(at(4), 2.1, .18) && near(at(8), 2.6, .18) && near(at(15), 3.4, .18), [4, 8, 15].map(d => at(d).toFixed(2)).join(' ')); const v = (W.at(-1)[0] - W[0][0]) / ((W.length - 1) * TICK); ok('and runs 19 paces a second', near(v, 19, .3), v.toFixed(1)); }
  { const [S, u, foes] = fresh(5, 4), a = put(foes[0], u.x + 5, u.y), b = put(foes[1], u.x + 5, u.y + 4.5), x = a.x; a.stun = b.stun = 0; cast(S, 3, u.x + 8, u.y, -1, 40); ok('it hurls back whoever is under it, and nobody beside it', a.x - x > 3 && b.hp === b.maxhp, (a.x - x).toFixed(1) + ' paces'); }
}

{ // whoever runs goes on running while the hand is up, only slower
  const way = busy => { const [S, u] = fresh(7), e = foe(S, u.x + 9, u.y), y = u.y; let d = null, n = 0; if (busy) S.cmds.push(['cast', 3, 0, 0, -1]); run(S, 1); for (let i = 0; i < 8; i++) { if (!busy || u.castt >= 0) n++; S.glide(u, 0, u.speed(), TICK); run(S, 1); } d = (u.y - y) / n; return [d, n]; }, [a, n] = way(true), [b] = way(false); ok('nobody is nailed to the ground by a power, but it slows them down', n > 6 && a > b * .5 && a < b * .7, `${(a / b * 100).toFixed(0)} % as fast`);
}
console.log(bad ? bad + ' failed' : 'all good'); process.exit(bad ? 1 : 0);
