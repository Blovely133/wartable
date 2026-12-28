// The page with your stats: every number is the one the rules work with, and its parts add up to it
import fs from 'node:fs'; import { Sim, edge } from '../js/sim.js'; import { HEROES, ITEMS, MAX_LEVEL, SWATH } from '../js/data.js'; import { sheet, parts, about } from '../js/sheet.js';
const map = JSON.parse(fs.readFileSync(new URL('../assets/map.json', import.meta.url))); let good = 0, bad = 0; const ok = (n, c, x = '') => { c ? good++ : bad++; console.log((c ? 'PASS  ' : 'FAIL  ') + n, x); };
const near = (a, b) => Math.abs(a - b) < 1e-6 * Math.max(1, Math.abs(b)), wrong = [], odd = []; let sums = 0;
for (let h = 0; h < HEROES.length; h++) {
  if (HEROES[h].soon) continue; const s = new Sim(map, { pick: h, diff: 1, seed: 5 + h }), u = s.player;
  for (const level of [1, 2, 10, 17, 25, MAX_LEVEL]) for (const items of [[], [0, 1, 2, 3], [0, 0, 5, 5, 6, 6], ITEMS.map((_, i) => i).slice(-6), [1, 1, 9, 9, 11, 11]]) for (const side of [-1, 0, 1, 2]) {
    Object.assign(u, { level, items: [...items], tal: [10, 15, 20, 25].map(l => level >= l ? side : -1), ranks: [2, 2, 2, 1], hasteT: 0, asT: 0, slowT: 0, fever: 0 }); s.recalc(u);
    for (const { k, n, v } of sheet(u)) {
      const P = parts(u, k), all = k === 'mres' || k === 'crit' ? 1 - P.reduce((a, [, x]) => a * (1 - x), 1) : P.reduce((a, [, x]) => a + x, 0), is = k === 'aspd' ? 1 + u.aspd : k === 'ms' ? u.speed() : k === 'cdr' ? Math.min(.35, u.cdr) : u[k], t = about(u, k); sums++;
      if (!near(k === 'cdr' ? Math.min(.35, all) : all, is)) wrong.push([HEROES[h].name, level, items.join('/'), side, k, all, is].join(' '));
      if (!v || /NaN|undefined|Infinity|-0(?![.\d])/.test([v, t.what, t.next, ...t.from.flat()].join(' ')) || t.from.length > 8) odd.push([HEROES[h].name, level, k, v, t.what, t.next, t.from.join('|')].join(' '));
    }
  }
}
ok(`all ${sums} sums come out at the number the rules use`, !wrong.length, wrong.slice(0, 4).join('\n      ')); ok('and nothing on the page is broken', !odd.length, odd.slice(0, 4).join('\n      '));
{ const say = HEROES.map((_, h) => { const u = new Sim(map, { pick: h, diff: 1, seed: 5 }).player, m = / (\d+)% of it, up to ([\d.]+) metres/.exec(about(u, 'rng').what); return [HEROES[h].name, u.ps > 0 ? !m : !!m && +m[1] === Math.round(SWATH.part * 100) && Math.abs(+m[2] - (edge(u) + SWATH.deep) * .7) < .051]; }), no = say.filter(q => !q[1]); ok('a blade says what everybody else before it feels, and how far away', !no.length, no.map(q => q[0]).join(', ')); }          // tests/swath.mjs holds the rule itself
if (process.argv[2]) { const s = new Sim(map, { pick: +process.argv[2], diff: 1, seed: 3 }), u = s.player; Object.assign(u, { level: 11, items: [0, 5, 6, 6], tal: [1, -1, -1, -1], ranks: [3, 3, 3, 1] }); s.recalc(u); for (const { k, n, v } of sheet(u)) { const t = about(u, k); console.log(`${n}: ${v}\n    ${t.what}\n    ${t.from.map(x => x.join(' ')).join(', ')}${t.next ? '\n    ' + t.next : ''}`); } }
console.log(`RESULT ${good} passed, ${bad} failed`); process.exit(bad ? 1 : 0);
