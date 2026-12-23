// A long match in a short time: one hero casts everything without a pause, then several new matches. Whatever keeps growing here leaks.
//   node tools/dev/soak.mjs 8        the hero's number. Needs a local server (GAME) and playwright-core
import { open } from '../../tests/lib.mjs'; const hero = +(process.argv[2] ?? 5), r = await open({ w: 480, h: 300 }), p = r.p, cdp = await p.context().newCDPSession(p);
await p.evaluate(() => {
  const R = W.renderer; R.setAnimationLoop(null); let T = performance.now(), k = 0, next = 0; const real = R.render;
  window.go = (n, draw) => {
    const sh = W.field.shade; if (!draw) { R.render = () => { }; W.field.shade = () => { }; } let worst = 0;
    for (let i = 0; i < n; i++) {
      const S = W.S.sim, u = S.player; if (u && u.alive && S.time > next) { next = S.time + 1.5; u.level = 15; u.ranks = [4, 4, 4, 3]; S.recalc(u); u.mp = u.maxmp; u.hp = u.maxhp; u.cds.fill(0); const e = S.heroes.filter(h => h.team !== u.team && h.alive).sort((a, b) => Math.hypot(a.x - u.x, a.y - u.y) - Math.hypot(b.x - u.x, b.y - u.y))[0]; if (e) { if (Math.hypot(e.x - u.x, e.y - u.y) > 9) { u.x = u.px = e.x - 5; u.y = u.py = e.y + 5; } W.S.cmds.push(['cast', k++ % 4, e.x, e.y, e.id]); } }
      if (S.time < next - 3) next = 0; T += 33; const t = performance.now(); W.frame(T); worst = Math.max(worst, performance.now() - t);
    }
    R.render = real; W.field.shade = sh; const m = R.info.memory, B = W.board, list = o => Object.entries(o).filter(([, v]) => Array.isArray(v) || v instanceof Map || v instanceof Set).reduce((s, [, v]) => s + (v.length ?? v.size), 0);
    return { geometries: m.geometries, textures: m.textures, programs: R.info.programs.length, figures: W.field.live.size + W.field.ghosts.length, sparks: B.sparks.length, marks: B.marks.length, spells: B.spells ? list(B.spells) : 0, sounds: W.sfx.live?.length, units: W.S.sim.units.length, worst: Math.round(worst), t: W.S.sim.time | 0 };
  };
});
const rep = async (s, f, a) => { const o = await p.evaluate(f, a); await cdp.send('HeapProfiler.collectGarbage'); await p.waitForTimeout(200); o.heapMB = await p.evaluate(() => Math.round(performance.memory.usedJSHeapSize / 1e6)); console.log(s.padEnd(12), JSON.stringify(o).replace(/"/g, '')); return o; };
await p.evaluate(h => { W.ui('hero', h); W.newMatch(false); }, hero); await rep('drawn', () => go(240, true)); for (let k = 0; k < 4; k++) await rep('minute ' + (k + 1), () => go(1800, false)); await rep('drawn late', () => go(240, true)); const o = []; for (let k = 0; k < 5; k++) o.push(await rep('new match ' + k, () => { W.newMatch(false); return go(90, true); }));
// the first matches still meet things for the first time. From then on a new match must cost nothing that stays
const grew = ['geometries', 'textures', 'programs'].filter(k => o[4][k] > o[1][k]); if (o[4].heapMB - o[1].heapMB > 6) grew.push('heapMB'); const bad = r.log.filter(l => /PAGEERROR|error:/.test(l)); console.log(grew.length || bad.length ? 'FAIL ' + grew.join() + ' ' + bad.slice(0, 3).join('\n') : 'nothing keeps growing'); await r.b.close(); process.exit(grew.length || bad.length ? 1 : 0);
