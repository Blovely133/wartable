// Full bot matches with no graphics:  node tests/match.mjs 12
import fs from 'node:fs'; import { Sim } from '../js/sim.js'; import { K, HEROES, TEAM_NAME } from '../js/data.js';
const map = JSON.parse(fs.readFileSync(new URL('../assets/map.json', import.meta.url))), n = +(process.argv[2] || 6), seed0 = +(process.argv[3] || 100), S = HEROES.map(() => ({ g: 0, w: 0, k: 0, d: 0, a: 0, cs: 0 })); let wins = [0, 0], tt = 0;
for (let m = 0; m < n; m++) {
  const s = new Sim(map, { seed: seed0 + m * 7919, allBots: true }), t0 = performance.now(); let worst = 0, mx = 0; while (s.winner < 0 && s.time < 3600) { const a = performance.now(); s.step(); worst = Math.max(worst, performance.now() - a); mx = Math.max(mx, s.units.length); s.events.length = 0; for (const u of s.units) if (!Number.isFinite(u.x + u.y + u.hp + u.face)) throw Error('NaN in ' + u.name + ' at ' + s.time); }
  if (s.winner >= 0) wins[s.winner]++; tt += s.time; for (const h of s.heroes) { const e = S[h.hero]; e.g++; e.w += h.team === s.winner; e.k += h.kills; e.d += h.deaths; e.a += h.assists; e.cs += h.cs; }
  console.log(`match ${m}: ${s.winner < 0 ? 'nobody' : TEAM_NAME[s.winner]} at ${(s.time / 60).toFixed(1)} min, ${s.score}, units ${mx}, tick avg ${((performance.now() - t0) / s.tick).toFixed(3)} ms worst ${worst.toFixed(1)} ms`);
}
console.log('wins', wins, 'mean length', (tt / n / 60).toFixed(1), 'min'); HEROES.forEach((h, i) => { const e = S[i]; console.log(h.name.padEnd(9), `played ${e.g}  win ${(100 * e.w / e.g).toFixed(0)}%  kda ${(e.k / e.g).toFixed(1)}/${(e.d / e.g).toFixed(1)}/${(e.a / e.g).toFixed(1)}  cs ${(e.cs / e.g).toFixed(0)}`); });
