// Plays every hero for a few seconds in first person: all four abilities through the real aiming, the trigger, the view from outside and the war table.
// Catches a hero who was added in one place and forgotten in another.  node tests/heroes.mjs [hero numbers]
import { open } from './lib.mjs'; let good = 0, bad = 0; const ok = (s, c, x = '') => { console.log((c ? 'PASS  ' : 'FAIL  ') + s + (x !== '' ? '  [' + x + ']' : '')); c ? good++ : bad++; };
const { b, p, log } = await open({ w: 900, h: 560 });
await p.evaluate(async () => {
  const R = W.renderer; R.setAnimationLoop(null); let T = performance.now(); const real = R.render; window.D = await import('./js/data.js');
  window.step = (sec, fps = 30) => { const sh = W.field.shade; R.render = () => { }; W.field.shade = () => { }; try { for (let i = 0; i < Math.round(sec * fps); i++) { T += 1000 / fps; W.frame(T); } } finally { R.render = real; W.field.shade = sh; } };
  window.me = () => W.S.sim.player;
  // the same clean start before every check: full mana, nothing on cooldown, a sturdy boar straight ahead
  window.ready = () => { const u = me(), S = W.S.sim; u.level = 8; u.ranks = [2, 2, 2, 1]; S.recalc(u); u.points = 0; W.S.idle = -1e4; W.S.aim = -1; u.x = u.px = -20; u.y = u.py = 20; u.hp = u.maxhp; u.mp = u.maxmp; u.cds = [0, 0, 0, 0]; u.cd = 0; u.stun = u.root = u.chan = 0; W.fps.enter(2.356); if (!window.boar || !boar.alive || boar.of !== S) { window.boar = S.neutral(4, -16, 16, -3); boar.of = S; boar.maxhp = 9e4; } boar.hp = boar.maxhp; boar.x = boar.px = -16; boar.y = boar.py = 16; boar.stun = 9; step(.3); W.fps.pitch = -.12; step(.2); };
});
const heroes = await p.evaluate(() => D.HEROES.map(h => h.name)), pick = process.argv.slice(2).map(Number), list = pick.length ? pick : heroes.map((_, i) => i);
for (const h of list) {
  const r = await p.evaluate(h => {
    const out = [], H = D.HEROES[h], t = (s, f) => { try { const v = f(); out.push([s, v === true, v === true ? '' : String(v)]); } catch (e) { out.push([s, false, String(e.stack).split('\n').slice(0, 3).join(' < ').slice(0, 300)]); } };
    t('starts', () => { W.ui('hero', h); W.ui('start'); step(.7); ready(); return me().hero === h || 'playing hero ' + me().hero; });
    t('the trigger attacks', () => { ready(); if (H.rng < 4) { boar.x = boar.px = -18.7; boar.y = boar.py = 18.7; step(.1); } const n = me().an; W.S.firing = true; step(1.8); W.S.firing = false; return me().an !== n || 'no attack'; });
    H.ab.forEach((a, i) => t(a.name, () => { ready(); if (a.aim === D.AIM.PASSIVE) return true; if (H.key === 'rowan' && i === 3) { const e = W.S.sim.heroes.find(e => e.team === 1); e.alive = true; e.x = e.px = -12; e.y = e.py = 12; e.stun = 9; step(.2); } W.beginAim(i, false); step(.3); if (a.aim === D.AIM.MAP) { const c = W.P.chart.p; c.point(...c.spot({ x: 0, y: 30 })); } if (W.S.aim === i) W.commitAim(); step(a.aim === D.AIM.MAP ? 4 : .7); return me().cds[i] > 0 || 'was not cast'; }));
    t('has a body others can see', () => { ready(); W.fps.third = true; step(.4); const a = W.field.live.get(me().id); W.fps.third = false; step(.1); return !!a && a.ch.name === H.key && !a.hidden || (a ? 'drawn as ' + a.ch.name + (a.hidden ? ', hidden' : '') : 'nothing is drawn'); });
    t('stands on the war table', () => { W.setView('table'); step(.4); const ok = W.board.pos.has(me().id); W.setView('fp'); step(.3); return ok || 'missing'; });
    return out;
  }, h);
  for (const [s, v, x] of r) if (!v) ok(heroes[h] + ': ' + s, false, x); const n = r.filter(q => q[1]).length; if (n === r.length) ok(heroes[h] + ', all ' + n + ' checks', true);
}
for (const l of new Set(log)) if (!/^error: Failed to load resource|favicon|ReadPixels/.test(l)) ok('nothing complains and no file is missing', false, l.slice(0, 200));          // the browser's own line about a missing file does not name it, MISSING does
console.log(`RESULT ${good} passed, ${bad} failed`); await b.close(); process.exit(bad ? 1 : 0);
