// Light that is kind to your eyes. Every ability of every hero, cast by you and at you from three paces, in a view as wide as a headset's, and measured the way the web's safety rules do it:
// a flash is a patch of 5 by 5 degrees that gets a tenth of full white brighter and then darker again. More than three of those a second may touch no more than a speck of the view, and no spell may turn the view white.
// And nothing darkens the view of somebody who is alive: a scorch mark in front of your feet is fine, but no more than a fifth of it may ever lose a quarter of its light to a spell. (While you are moved the picture changes anyway, so that is only measured while you stand still.)
//   node tests/light.mjs          every hero, four browsers side by side, about 40 s
//   node tests/light.mjs 2,6      only these heroes, with every number
//   node tests/light.mjs signs    only what the basic rules show you: a coin at the river, somebody with a second life, and Old Fenmaw's roar and fists
//   node tests/light.mjs things   only what the things from the shop do: each of them ten times a second, which nobody can, and at the end ten heroes round you who carry all of them
//   node tests/light.mjs run      only running: the ground that goes by under your feet must not flicker either, and nothing may be darkened to hide it
import { open } from './lib.mjs'; import { HEROES } from '../js/data.js'; import { spawn } from 'node:child_process'; import { fileURLToPath } from 'node:url';
const SPECK = .03, RUN = .055, WHITE = .25, DARK = .20, STEP = .15, arg = process.argv[2]; let good = 0, bad = 0;
if (!arg) {
  await Promise.all([0, 1, 2, 3].map(k => HEROES.map((_, i) => i).filter(i => i % 4 === k).join()).filter(Boolean).concat('run', 'signs', 'things').map(set => new Promise(done => { let t = ''; const c = spawn(process.execPath, [fileURLToPath(import.meta.url), set, 'brief'], { stdio: ['ignore', 'pipe', 'inherit'] }); c.stdout.on('data', d => t += d); c.on('close', () => { const m = /RESULT (\d+) passed, (\d+) failed/.exec(t); process.stdout.write(t.replace(/^RESULT.*\r?\n?/m, '')); if (m) { good += +m[1]; bad += +m[2]; } else { bad++; console.log('FAIL  heroes ' + set + ' did not finish'); } done(); }); })));
  console.log(`RESULT ${good} passed, ${bad} failed`); process.exit(bad ? 1 : 0);
}
const { b, p } = await open({ w: 480, h: 480 }), rows = await p.evaluate(async heroes => {
  const R = W.renderer, gl = R.getContext(), me = () => W.S.sim.player, Ab = await import(location.origin + location.pathname.replace(/[^/]*$/, '') + 'js/abilities.js'); let T = performance.now(); R.setAnimationLoop(null); const frame = () => { T += 1000 / 72; W.frame(T); };
  // as wide as one eye of a headset
  const wide = W.cam.updateProjectionMatrix; W.cam.updateProjectionMatrix = function () { this.fov = 100; wide.call(this); }; W.cam.updateProjectionMatrix();
  const LIN = Float32Array.from({ length: 256 }, (_, i) => { const v = i / 255; return v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }), w = gl.drawingBufferWidth, h = gl.drawingBufferHeight, px = new Uint8Array(w * h * 4), I = new Float64Array((w + 1) * (h + 1)), win = Math.round(5 / (W.cam.fov / h)), st = Math.max(1, win >> 2), gx = Math.floor((w - win) / st) + 1, gy = Math.floor((h - win) / st) + 1;
  W.field.actors.add = () => { }; W.board.bars.add = W.board.label = W.board.text = () => { };          // only the light: no bodies in the way, no bars
  const meter = () => {
    const last = new Float32Array(gx * gy).fill(-1), dir = new Int8Array(gx * gy), turns = Array.from({ length: gx * gy }, () => []), over = new Set(); let base = null, was = null, spot = null, f = 0; const F = { most: 0, step: 0, white: 0, over: 0, dark: 0, dim: 0 };
    return { F, see() {
      gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, px); const t = f++ / 72; for (let y = 0; y < h; y++) { let s = 0; for (let x = 0; x < w; x++) { const o = (y * w + x) * 4; s += .2126 * LIN[px[o]] + .7152 * LIN[px[o + 1]] + .0722 * LIN[px[o + 2]]; I[(y + 1) * (w + 1) + x + 1] = I[y * (w + 1) + x + 1] + s; } }
      const all = I[(h + 1) * (w + 1) - 1] / w / h; if (was !== null) F.step = Math.max(F.step, Math.abs(all - was)); was = all; const first = !base; base ||= new Float32Array(gx * gy); let white = 0, dark = 0; const E = W.cam.matrixWorld.elements, here = [12, 13, 14, 8, 9, 10].map(i => E[i]); spot ||= here; const still = here.every((v, i) => Math.abs(v - spot[i]) < .03);
      for (let j = 0; j < gy; j++) for (let i = 0; i < gx; i++) {
        const x = i * st, y = j * st, c = j * gx + i, v = (I[(y + win) * (w + 1) + x + win] - I[y * (w + 1) + x + win] - I[(y + win) * (w + 1) + x] + I[y * (w + 1) + x]) / win / win; if (first) base[c] = v; if (v > .6 && v - base[c] > .2) white++; if (still && v + .01 < .75 * (base[c] + .01)) dark++; const e = last[c]; if (e < 0) { last[c] = v; continue; }
        const up = v - e >= .1 && e < .8, down = e - v >= .1 && v < .8; let turn = 0; if (dir[c] >= 0 && down) turn = -1; else if (dir[c] <= 0 && up) turn = 1; else if (dir[c] > 0 ? v > e : dir[c] < 0 && v < e) last[c] = v; if (!turn) continue; dir[c] = turn; last[c] = v; const q = turns[c]; q.push(t); while (q[0] < t - 1) q.shift(); F.most = Math.max(F.most, q.length / 2); if (q.length > 6) over.add(c);
      }
      F.white = Math.max(F.white, white / gx / gy); F.dark = Math.max(F.dark, dark / gx / gy); if (dark / gx / gy > .2) F.dim += 1 / 72; F.over = over.size / gx / gy;
    } };
  };
  const out = [], q = Math.SQRT1_2; let D = 3;
  if (heroes[0] === 'signs' || heroes[0] === 'things') {
    const scene = (where, sec, go, bright) => { W.ui('hero', 5); W.ui('start'); for (let i = 0; i < 60; i++) frame(); const S = W.S.sim, u = me(), foe = S.heroes.find(e => e.team !== u.team); S.waveT = S.runeT = S.bossT = 1e9; S.units = S.units.filter(e => !e.isCreep); S.acquire = () => null; for (const e of S.units) if (e.isBuilding) e.cd = 1e9; for (const e of S.heroes) if (e !== u) { e.bot = false; e.stun = 1e9; e.x = e.px = 60; e.y = e.py = -60; } u.points = 0; u.x = u.px = -20; u.y = u.py = 20; W.fps.enter(2.356); W.fps.pitch = -.08; for (let k = 0; k < 150; k++) frame(); const m = meter(), at = [-20 + D * q, 20 - D * q]; for (let k = 0; k < 72 * sec; k++) { go(k, S, u, foe, at); frame(); m.see(); } out.push({ where, bright, ...m.F }); }, put = (e, [x, y]) => { e.x = e.px = x; e.y = e.py = y; };
    if (heroes[0] === 'things') {
      const from = f => import(location.origin + location.pathname.replace(/[^/]*$/, '') + 'js/' + f), does = (await from('vfx.js')).HEARD.DOES, { DO } = await from('data.js'), near = (S, z, n) => S.heroes.filter(e => e !== z && Math.hypot(e.x - z.x, e.y - z.y) < 6).slice(0, n);
      /** what the rules say when a thing does something, and what they leave behind. a carries it, z is whom it meets */
      const tell = (S, p, a, z) => {
        const ev = (at, o, n = 0) => S.ev('item', p, at.x, at.y, a.id, o ? o.id : -1, n); switch (p) {
          case 'storm': ev(z, z, DO.storm.dmg); S.ev('chain', [a, z, ...near(S, z, DO.storm.n - 1)].map(e => [e.x, e.y]), !!a.player, p); break; case 'quake': case 'thorns': ev(z, z, 60); break; case 'flint': ev(z, z, DO.flint.most * (DO.flint.dmg + DO.flint.int * a.int)); break;
          case 'loaded': a.sparks = DO.flint.most; a.sparkT = S.time + DO.flint.t; ev(a, null, a.sparks); break; case 'frost': z.frostT = DO.frost.t; ev(z, z, z.frostT); break; case 'burn': z.dots = [{ t: DO.burn.t, next: 1e9, dmg: 0, src: a, by: 'burn' }]; ev(z, z, DO.burn.most); break; case 'candle': a.graceT = DO.candle.t; a.graceV = 1; ev(a, z, a.graceT); break;
          case 'bell': ev(a, a, DO.bell.heal); for (const e of near(S, a, 4)) S.ev('heal', e.x, e.y, DO.bell.heal); break; case 'frog': S.ev('blink', a.x + 2.5, a.y + 1.5); S.ev('blink', a.x, a.y); ev(a, null, 3); break; case 'heart': a.mends = true; ev(a); break;
          case 'banner': a.does = new Set(['banner']); for (const e of S.heroes) if (e.team === a.team) e.banT = S.time + .5; break; case 'link': case 'broke': a.links = 2; ev(a, z, 2); break; default: ev(a, z, 8);
        }
      }, away = (d, a) => [-20 + d * Math.cos(a - Math.PI / 4), 20 + d * Math.sin(a - Math.PI / 4)];
      for (const p of [...Object.keys(does), 'found']) for (const who of ['you', 'foe']) scene(`${p}, ${who === 'you' ? 'your own' : "an enemy's"}`, 4, (k, S, u, foe, at) => { put(foe, at); const [a, z] = who === 'you' ? [u, foe] : [foe, u]; if (p === 'found') { a.does = new Set(['owl']); z.invis = 3; return; } if (k > 9 && k % 7 === 0) tell(S, p, a, z); }, true);
      // nobody strikes faster than every .3 s, or 22 pictures. So a cord leaps every 66 and a maul shakes the ground every 44 at the very most; thorns wait half a second, cold and fire a whole one. What is rare comes for all ten in the same instant, and a second later once more, one after the other
      const PACE = { storm: 66, quake: 44, loaded: 72, flint: 72, frost: 72, burn: 72, thorns: 36 }, rare = Object.keys(does).filter(p => !PACE[p]);
      scene('ten heroes who carry all of it, five of them on you, as fast as the rules allow and the rest in one instant', 8, (k, S, u) => {
        const o = S.heroes.filter(e => e !== u).sort((a, b) => (a.team === u.team) - (b.team === u.team)), foes = o.slice(0, 5); o.forEach((e, i) => put(e, i < 4 ? away(2.7, (i - 1.5) * .6) : away(5, (i - 6) * .5))); S.heroes.forEach((e, i) => { const z = e.team !== u.team ? u : foes[i % 5]; for (const p in PACE) if (k > 9 && (k + i * 7) % PACE[p] === 0) tell(S, p, e, z); rare.forEach((p, j) => { if (k === 150 || k === 230 + (j * 10 + i) * 3) tell(S, p, e, z); }); });
      }, true);
      return out;
    }
    scene('gold at the river, and taking it', 6, (k, S, u, foe, at) => { if (k === 20) Object.assign(S.runes[0], { x: at[0], y: at[1], kind: 3 }); if (k === 200) put(u, at); });
    scene('the second life when Old Fenmaw falls', 6, (k, S, u, foe, at) => { if (k === 20) S.damage(u, S.boss = S.neutral(6, ...at, -2), 1e6, 2); });
    scene('falling with it and rising', 8, (k, S, u) => { if (k === 20) { u.twiceT = 300; S.damage(null, u, 1e6, 2); } });
    scene('an enemy who does the same', 8, (k, S, u, foe, at) => { if (k === 20) { put(foe, at); foe.twiceT = 300; } if (k === 90) S.damage(u, foe, 1e6, 2); });
    scene('a tower that falls three paces from you', 5, (k, S, u) => { const b = S.builds.find(b => b.team === 1 && b.kind === 7); if (k === 0) { put(u, [b.x - 3 * q, b.y + 3 * q]); u.hp = u.maxhp = 1e5; } if (k === 40) S.kill(null, b); });
    let blows = 0; const angry = (k, S, u, at) => { if (k === 20) { u.hp = u.maxhp = 1e5; S.boss = S.neutral(6, ...at, -2); blows = 0; } if (k > 20) { S.boss.target = u; blows = Math.max(blows, S.boss.sn | 0); } };
    scene('Old Fenmaw roars, and his fists come down on you', 13, (k, S, u, foe, at) => angry(k, S, u, at), true); if (blows < 2) out.at(-1).no = 'he struck ' + blows + ' times';
    scene('his fists, seen from outside the ring', 13, (k, S, u, foe, at) => { angry(k, S, u, at); if (k > 20) { S.boss.x = S.boss.px = -20 + 8 * q; S.boss.y = S.boss.py = 20 - 8 * q; const o = S.heroes.find(e => e !== u && e.team === u.team); o.stun = 9; o.hp = o.maxhp = 1e5; put(o, [S.boss.x + 2, S.boss.y]); S.boss.target = o; } }, true); if (blows < 2) out.at(-1).no = 'he struck ' + blows + ' times'; return out;
  }
  if (!heroes.length) for (const [where, x, y, yaw] of [['down a lane', -20, 20, 2.356], ['past a tower', -50, 0, Math.PI], ['over the stones at home', -45, 52, 1.6], ['over the stones of the other side', 45, -52, -1.54]]) {
    W.ui('hero', 5); W.ui('start'); for (let i = 0; i < 60; i++) frame(); const S = W.S.sim, u = me(); S.waveT = 1e9; S.units = S.units.filter(e => !e.isCreep); S.acquire = () => null; for (const e of S.units) if (e.isBuilding) e.cd = 1e9; for (const e of S.heroes) if (e !== u) { e.bot = false; e.x = e.px = e.y = e.py = 0; e.stun = 1e9; } u.points = 0; u.hp = u.maxhp = 1e5; u.x = u.px = x; u.y = u.py = y; W.fps.enter(yaw); W.fps.pitch = -.08; for (let k = 0; k < 150; k++) frame(); W.fps.keys.KeyW = true; const m = meter(); for (let k = 0; k < 72 * 3; k++) { frame(); m.see(); } W.fps.keys = {}; out.push({ where, went: Math.hypot(u.x - x, u.y - y), ...m.F });
  }
  if (heroes.includes(11)) { W.ui('hero', 11); W.ui('start'); for (let i = 0; i < 200 && !W.board.spells.stag; i++) await new Promise(ok => setTimeout(ok, 50)); if (!W.board.spells.stag) throw Error('the white stag never got its body'); }          // with its body, not only its glow, and fetched the way the game does it
  for (const H of heroes) for (const who of ['you', 'foe']) {
    W.ui('hero', who === 'you' ? H : 0); W.ui('start'); for (let i = 0; i < 60; i++) frame(); const S = W.S.sim, u = me(), foe = S.heroes.find(e => e.team !== u.team); S.waveT = 1e9; S.units = S.units.filter(e => !e.isCreep); S.acquire = () => null; for (const e of S.units) if (e.isBuilding) e.cd = 1e9; u.level = 15; u.ranks = [4, 4, 4, 3]; S.recalc(u); u.points = 0;
    let X = -20, Y = 20; const pin = () => { for (const e of S.heroes) if (e !== u) { e.x = e.px = e === foe ? X + D * q : 60; e.y = e.py = e === foe ? Y - D * q : -60; } };
    for (let n = 0; n < (H === 4 ? 5 : 4); n++) { const home = n > 3, i = home ? 2 : n; if (home) { X = -45; Y = 46; }          // Sable's smoke once more, on the brightest ground there is
      for (const e of S.heroes) { e.hp = e.maxhp = e.mp = e.maxmp = 1e5; e.stun = e.invis = 0; if (e !== u) e.bot = false; } u.x = u.px = X; u.y = u.py = Y; W.fps.enter(2.356); W.fps.pitch = -.08; W.S.firing = false; const back = H === 4 && i === 1 && who === 'you'; D = back ? 1.7 : home ? 4.8 : 3; if (back) { u.items = [1, 6, 5, 9, 9, 8]; S.recalc(u); } for (let k = 0; k < 150; k++) { frame(); pin(); }          // Sable's cloak is always on: here they strike from behind as fast as they can
      let no = ''; if (who === 'you') { u.cds[i] = 0; W.S.cmds.push(['cast', i, foe.x, foe.y, foe.id]); } else { foe.hero = H; foe.level = 15; foe.ranks = [4, 4, 4, 3]; S.recalc(foe); foe.hp = foe.maxhp = foe.mp = foe.maxmp = 1e5; foe.stun = 0; foe.cds.fill(0); foe.yaw = Math.atan2(u.x - foe.x, u.y - foe.y); no = Ab.request(S, foe, i, u.x, u.y, u) || ''; }
      const m = meter(), mp = u.mp; for (let k = 0; k < 72 * 5; k++) { frame(); if (who === 'you') pin(); if (back) { foe.face = foe.pface = 2.356; W.S.firing = true; } m.see(); } if (back ? foe.hp === foe.maxhp : who === 'you' && !(u.cds[i] > 0) && u.mp >= mp) no = 'nothing happened'; out.push({ H, i, who, no, home, ...m.F });
    }
  }
  return out;
}, arg === 'run' ? [] : arg === 'signs' || arg === 'things' ? [arg] : arg.split(',').map(Number));
if (arg === 'signs' || arg === 'things') { for (const r of rows) { const ok = !r.no && r.over <= SPECK && r.white <= WHITE && r.step <= STEP && (!r.bright || r.dark <= DARK); ok ? good++ : bad++; console.log(`${ok ? 'PASS' : 'FAIL'}  ${r.where}: ${r.most} flashes a second at most, more than 3 in ${(r.over * 100).toFixed(1)}% of the view, ${(r.white * 100).toFixed(1)}% white${r.bright ? `, ${(r.dark * 100).toFixed(1)}% darker` : ''}, biggest step ${r.step.toFixed(3)}${r.no ? ', ' + r.no : ''}`); } console.log(`RESULT ${good} passed, ${bad} failed`); await b.close(); process.exit(bad ? 1 : 0); }
if (arg === 'run') { for (const r of rows) { const ok = r.went > 6 && r.over <= RUN; ok ? good++ : bad++; console.log(`${ok ? 'PASS' : 'FAIL'}  running ${r.where}: more than 3 flashes a second in ${(r.over * 100).toFixed(1)}% of the view (${r.went.toFixed(0)} paces)`); } console.log(`RESULT ${good} passed, ${bad} failed`); await b.close(); process.exit(bad ? 1 : 0); }
const pc = v => (v * 100).toFixed(1) + '%', always = r => !HEROES[r.H].ab[r.i].cd?.some?.(c => c > 0) || /always/i.test(r.no);
for (const H of new Set(rows.map(r => r.H))) {
  const mine = rows.filter(r => r.H === H), wrong = mine.filter(r => r.over > SPECK || r.white > WHITE || r.dark > DARK || r.step > STEP), dud = mine.filter(r => r.no && !always(r)), worst = k => Math.max(...mine.map(r => r[k])), say = r => `      ${HEROES[H].ab[r.i].name}, ${r.who === 'you' ? 'your own' : "an enemy's"}${r.home ? ' on the stones at home' : ''}: ${r.most} flashes a second at most, more than 3 in ${pc(r.over)} of the view, ${pc(r.white)} white, ${pc(r.dark)} darker${r.dim ? ` (for ${r.dim.toFixed(1)} s)` : ''}, biggest step ${r.step.toFixed(3)}${r.no ? ', ' + r.no : ''}`;
  if (wrong.length || dud.length) { bad++; console.log(`FAIL  ${HEROES[H].name}` + (dud.length ? ': some abilities were never cast' : '')); } else { good++; console.log(`PASS  ${HEROES[H].name}: more than 3 flashes a second in ${pc(worst('over'))} of the view at most, ${pc(worst('white'))} white, ${pc(worst('dark'))} darker`); } for (const r of process.argv[3] ? [...new Set([...wrong, ...dud])] : mine) console.log(say(r));
}
console.log(`RESULT ${good} passed, ${bad} failed`); await b.close(); process.exit(bad ? 1 : 0);
