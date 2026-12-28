// Do two versions of the game show the same picture? For whoever makes something quicker or tidier and wants nobody to notice.
//   node tools/dev/cmp.mjs <folder A> <folder B> <out folder> [quiet,fight,table,out,phone,headset] [names of places]      then   python tools/dev/cmp.py <out folder>
//   quiet: 70 places on the field, nobody about (the names are in PLACES)      fight: the fight of ten (tools/dev/ten.mjs) with three line-ups, 12 moments of each      table: the war table      out: seen from outside      phone: the eyes, then its table      headset: both eyes in the imitated headset, with everything that hangs before you or lies in your hands
// Both versions get the same clock and the same dice, and no picture is lost, so every point can be compared. A version beside itself is nearly the same point for point: in the fights up to 3 points in 100,000 are off by more than 8, and up to 7 after the blur of cmp.py (release 28 beside itself). Less than that says nothing. quiet and fight if you say nothing, about a minute. The pictures need some 600 MB until cmp.py has thrown away those that are the same.
//   ANGLE=vulkan  draws through another path to the card      W=1500 H=1000  size of the picture      ROWS=0  on Windows Direct3D adds up matrices that lie in a block (js/eye.js) in another order than single ones, and points on the edges of leaves come out differently. This tool turns them by default, so that real differences are not hidden among those; 0 compares the game exactly as it is
import fs from 'node:fs'; import { ten, LISTS, serve, browser, headset, secs } from './ten.mjs'; const E = process.env, [, , A, B, out, what = 'quiet,fight', only] = process.argv, w = +(E.W || 1500), h = +(E.H || 1000), names = []; fs.mkdirSync(out, { recursive: true }); const b = await browser();
/** name, where you stand, which way you look, how steeply up or down */
const PLACES = `
pool_sun -85 85 135 -2
stairs_sun -57 57 135 -3
mid_t2_sun -38 36 135 -2
ford_to_dusk -4 4 135 -1
ford_to_sun 4 -4 -45 -1
river_nw 3 3 225 -1
river_se -3 -3 45 -1
end_nw -68 -68 225 1
end_se 68 68 45 1
lane_w -86 30 180 -1
lane_n -60 -84 92 -1
lane_s 60 84 272 -1
lane_e 86 -30 0 -1
hill_a_east -50 0 100 -3
hill_a_west -50 0 250 -2
hill_b_north 0 50 180 -3
hill_b_south 0 50 330 -2
hill_c 0 -50 0 -3
hill_d 50 0 280 -3
wood_a -63 18 45 0
wood_b -14 72 150 0
wood_c 14 -72 330 0
wood_d 63 -18 225 0
cave_nw -30 -30 225 3
cave_se 30 30 45 3
stairs_dusk 57 -57 -45 -3
pool_dusk 85 -85 -45 -2
cliff_w -70 26 150 1
tower_near -53 6 247 10
tower_lane -86 8 102.6 3
tower_mid -25 25 238 3
oak_near -3 46 -58 10
oak_lane 0 84 -160 3
spires_near 3 -46 122 10
spires_river -14 -14 145.5 4
claw_near 53 -6 67.4 10
claw_mid 25 -25 58.3 3
bridge_pool -78 -78 225 14
gate_pool 78 78 45 14
flag_lane -88 8 -25 6
wheel_mid -36 38 -79.7 5
moon_mid 47 -50 31 5
trunks_e 87 -18 17 6
trunks_s -8 87 72.6 6
behind_sun -75 84 -45 2
behind_dusk 75 -84 135 2
edge_w -91 30 270 2
edge_s -30 91 0 2
edge_n 30 -91 180 2
edge_e 91 -30 90 2
out_sw -96 82 -70 0
out_s -82 96 -20 0
out_ne 96 -82 110 0
out_n 82 -96 160 0
camp_a1 -59.1 23.3 -25.7 4
camp_a2 -70.3 -24 -166.5 4
camp_b1 -0.2 55 -65.3 4
camp_b2 -24.2 68.5 -73.2 4
camp_c1 0.2 -55 114.7 4
camp_c2 -18.3 -65.4 -8.9 4
camp_d1 59.1 -23.3 154.3 4
camp_d2 70.3 24 13.5 4
path_a1 -69.7 -19.7 100.6 4
path_d1 69.7 19.7 -79.4 4
path_a2 -54.3 -2.6 71 4
path_d2 54.3 2.6 -109 4
path_b1 20.5 71 161.8 4
path_c1 -20.5 -71 -18.2 4
path_b2 2.6 54.5 -160.4 4
path_c2 -2.6 -54.5 19.6 4
`.trim().split('\n').map(l => l.split(' ').map((v, i) => i ? +v : v));
/** a page with a clock and dice of its own: the same in both versions */
const load = async (d, more = {}, vr = false) => { const port = await serve(d), c = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1, ...more }), p = await c.newPage(), log = []; p.setDefaultTimeout(240000); p.on('pageerror', e => log.push('PAGEERROR ' + e.stack.slice(0, 500))); p.on('console', m => { if (m.type() === 'error' && !/favicon|404/.test(m.text())) log.push(m.text().slice(0, 300)); }); if (vr) await p.addInitScript(headset());
  await p.addInitScript(() => { Element.prototype.requestPointerLock = undefined; let a = 7; Math.random = () => (a = a * 16807 % 2147483647) / 2147483647; window.DICE = n => { a = n; }; const raf = window.requestAnimationFrame.bind(window); window.requestAnimationFrame = f => window.RUN ? raf(f) : 1; const real = performance.now.bind(performance), day = Date.now; window.CLOCK = null; performance.now = () => window.CLOCK ?? real(); Date.now = () => window.CLOCK === null ? day() : 1.8e12 + window.CLOCK; });
  // three.js throws dice for the name of everything it makes. They get a cup of their own, or a version with fewer things would have other rain
  await p.route('**/vendor/three.core.min.js*', async r => { const q = await r.fetch(), t = await q.text(); await r.fulfill({ response: q, body: 'let NAMED=7;const NAMES=()=>(NAMED=NAMED*48271%2147483647)/2147483647;' + t.replaceAll('4294967295*Math.random()', '4294967295*NAMES()') }); });
  if (E.ROWS !== '0' && fs.existsSync(d + '/js/eye.js')) await p.route('**/js/eye.js*', async r => { const q = await r.fetch(), t = await q.text(), u = t.replace('layout(std140) uniform Eye', 'layout(std140, row_major) uniform Eye').replace('const put = (m, o) => data.set(m.elements, o);', 'const put = (m, o) => { const e = m.elements; for (let i = 0; i < 16; i++) data[o + i] = e[(i & 3) * 4 + (i >> 2)]; };'); if (u.length - t.length < 60) throw Error('js/eye.js has changed: this tool cannot turn its matrices any more'); await r.fulfill({ response: q, body: u }); });
  await p.goto(`http://localhost:${port}/?dev&seed=11`); await p.waitForFunction(() => window.W && !document.getElementById('load'), null, { timeout: 90000, polling: 100 });
  // sounds throw dice too: which file is there already must not change the picture. QUIET waits until nothing more is being loaded
  await p.evaluate(() => { const S = Object.getPrototypeOf(W.sfx) === Object.prototype ? W.sfx : Object.getPrototypeOf(W.sfx); for (const [k, d] of Object.entries(Object.getOwnPropertyDescriptors(S))) { const f = d.value; if (typeof f === 'function' && k !== 'constructor' && d.writable) S[k] = function (...a) { const r = Math.random; Math.random = () => .5; try { return f.apply(this, a); } finally { Math.random = r; } }; } window.QUIET = async () => { performance.setResourceTimingBufferSize(9000); for (let n = -1, k = 0; k < 3;) { const m = performance.getEntriesByType('resource').length; k = m === n ? k + 1 : 0; n = m; await new Promise(ok => setTimeout(ok, 120)); } }; });
  if (vr) { await p.evaluate(() => { let next = null; W.renderer.setAnimationLoop((_, xf) => { const n = next; if (!n || !xf) return; next = null; n(xf); }); window.XF = f => new Promise((yes, no) => { next = xf => { try { yes(f(xf)); } catch (e) { no(e); } }; }); window.RUN = true; }); await p.click('#menu .vr'); await p.waitForFunction(() => W.S.xr && W.renderer.xr.isPresenting, null, { timeout: 90000, polling: 100 }); } return [p, log]; };
const pair = (name, a, c) => { for (const [s, d] of [['A', a], ['B', c]]) fs.writeFileSync(`${out}/${name}_${s}.png`, Buffer.from(d.split(',')[1], 'base64')); names.push(name); }, close = async (p, d, log) => { if (log.length) console.log(d, [...new Set(log)].slice(0, 4).join('\n')); await p.context().close(); };

if (what.includes('quiet')) { const P = PLACES.filter(p => !only || only.split(',').includes(p[0])), got = [];
  for (const d of [A, B]) { const [p, log] = await load(d); await p.evaluate(([w, h]) => {
      const U = .7, R = W.renderer; R.setAnimationLoop(null); let T = performance.now(); const go = (n, ms = 1000 / 60) => { for (let i = 0; i < n; i++) { T += ms; W.frame(T); } }; W.ui('hero', 5); W.ui('start'); go(30); const S = W.S.sim, u = S.player; S.waveT = 1e9; S.units = S.units.filter(e => !e.isCreep && !e.neutral); S.boss = null; u.points = 0; W.S.idle = -1e4; S.step = () => { }; for (const k of S.heroes) if (k !== u) { k.bot = false; k.stun = 1e9; k.x = k.px = k.team ? 88 : -88; k.y = k.py = k.team ? -88 : 88; }
      W.board.bars.add = W.board.label = W.board.text = W.board.decal = () => { }; for (const m of Object.values(W.hud.children)) m.visible = false; W.fps.third = true; W.SET.circle = false; const still = () => { W.S.acc = 0; W.S.time = W.board.t = W.W.time.value = 1000; W.fps.step = W.fps.speedV = 0; };
      window.see = (x, y, yaw, pitch) => { DICE(7); still(); const a = yaw * Math.PI / 180, q = pitch * Math.PI / 180, fx = Math.sin(a), fz = Math.cos(a), home = () => { u.bot = false; u.order = 0; u.alive = true; u.hp = u.maxhp; u.x = u.px = x - fx * 1.5; u.y = u.py = y - fz * 1.5; W.fps.yaw = a; W.fps.pitch = q; }; W.fps.camAt = cam => { cam.position.set(x * U, Math.max(W.field.hAt(x, y) * U, -1.05) + 1.65, y * U); cam.lookAt(x * U + fx * Math.cos(q), cam.position.y + Math.sin(q), y * U + fz * Math.cos(q)); cam.fov = 72; cam.aspect = w / h; cam.updateProjectionMatrix(); cam.updateMatrixWorld(); };
        for (let i = 0; i < 40; i++) { home(); go(1, 16); } still(); W.hud.visible = false; home(); go(1, 16); const c = document.createElement('canvas'); c.width = w; c.height = h; c.getContext('2d').drawImage(R.domElement, 0, 0, w, h); return c.toDataURL('image/png'); }; }, [w, h]);
    await p.evaluate(v => see(...v), P[0].slice(1)); const o = []; for (const v of P) o.push(await p.evaluate(v => see(...v), v.slice(1))); got.push(o); await close(p, d, log); }
  P.forEach((v, i) => pair('q_' + v[0], got[0][i], got[1][i])); console.log('quiet done', secs()); }
if (what.includes('fight')) { const T = [40, 75, 100, 130, 165, 200, 240, 275, 310, 350, 390, 430], got = [];
  for (const d of [A, B]) { const [p, log] = await load(d), o = {}; await p.evaluate(ten, { exact: true }); for (const n in LISTS) await p.evaluate(async a => { await fight(...a, 1); }, LISTS[n]); for (const n in LISTS) o[n] = await p.evaluate(async ([a, c, pics]) => { DICE(5); return (await fight(a, c, 6.1, { pics })).pics; }, [...LISTS[n], T]); got.push(o); await close(p, d, log); }
  for (const n in LISTS) T.forEach((t, i) => pair(`f_${n}_${String(t).padStart(3, '0')}`, got[0][n][i], got[1][n][i])); console.log('fights done', secs()); }

/** a real match that has run for some 75 seconds: soldiers on the three roads, three towers, one of them badly damaged, three camps, a fight of ten; in the headset all panels, a power being aimed, the table and your fall as well */
const views = async view => {
  const R = W.renderer, K = W.K, Ab = await import(location.origin + location.pathname.replace(/[^/]*$/, '') + 'js/abilities.js'); if (!window.XF) R.setAnimationLoop(null); let clock = window.CLOCK = 5e6, count = 0, hold = null; DICE(11); const pics = [];
  // in the headset a picture can only be drawn inside of the headset's own call: XF waits for it
  const frame = f => window.XF ? window.XF(f) : f(), go = async (n, name) => { for (let i = 0; i < n; i++) { clock += 1000 / 60; window.CLOCK = clock; DICE(5 + ++count * 7919 % 99991); if (hold) hold(); const last = name && i === n - 1; await frame(xf => { W.frame(clock, xf); if (last) { const c = document.createElement('canvas'), e = R.domElement; c.width = e.width; c.height = e.height; c.getContext('2d').drawImage(e, 0, 0); pics.push([name, c.toDataURL('image/png')]); } }); if (i % 20 === 19 && !window.XF) await new Promise(r => setTimeout(r, 0)); } };
  const shot = name => go(1, name), D = Math.PI / 180, head = (yaw, pitch, roll = 0) => { if (!window.XRD) return; const q = new W.THREE.Quaternion().setFromEuler(new W.THREE.Euler(pitch * D, yaw * D, roll * D, 'YXZ')); XRD.quaternion.set(q.x, q.y, q.z, q.w); };
  const X = view === 'headset'; await go(20); if (X) { W.S.pace = { a: 0, t: -1e9 }; await go(40, 'menu'); head(-42, -4); await go(30, 'menu_list'); head(0, 0); }
  W.ui('hero', 5); W.ui('start'); await go(40); await QUIET(); await go(30); const S = W.S.sim, u = S.player; u.points = 0; W.S.idle = -1e9;
  // the match runs on without pictures until the first soldiers have met on every road and the camps are full
  while (S.time < 75) { u.hp = u.maxhp; S.step(); S.events.length = 0; } await go(60);
  /** stand before x, y and look at it, or lay the middle of the table there. Your hero stands beside it, because on the table one sees only whom one's own side sees */
  const to = async (x, y, back, yaw, zoom) => {
    if (W.S.view === 'table') { W.S.follow = false; W.board.focus = { x, y }; W.board.zoom = zoom || .05; W.board.yaw = yaw * .5; hold = () => { u.alive = true; u.hp = u.maxhp; u.bot = false; u.target = null; u.x = u.px = x + 3; u.y = u.py = y + 3; W.S.follow = false; }; await go(50); return; }
    const px = x - Math.sin(yaw) * back, py = y - Math.cos(yaw) * back; W.fps.enter(yaw); W.fps.pitch = -.10; hold = () => { if (X) W.fps.rigYaw = yaw - Math.PI; u.alive = true; u.hp = u.maxhp; u.bot = false; u.target = null; u.x = u.px = px; u.y = u.py = py; W.fps.yaw = yaw; W.fps.pitch = -.10; }; await go(50); };
  const table = async on => { if ((W.S.view === 'table') !== on) { hold = null; W.ui('view'); await go(60); } };
  await table(view === 'table'); if (view === 'out') { W.fps.third = true; W.fps.backV = 1; }
  const near = (a, L) => L.reduce((m, b) => { const d = Math.hypot(a.x - b.x, a.y - b.y); return !m || d < m[0] ? [d, b] : m; }, null);
  // soldiers: on each road those two of different sides that stand closest to each other
  for (const lane of [0, 1, 2]) { const L = S.units.filter(e => e.isCreep && e.alive && e.lane === lane), [A, B] = [0, 1].map(t => L.filter(e => e.team === t)); let best = null; for (const a of A) { const n = near(a, B); if (n && (!best || n[0] < best[0])) best = [n[0], a, n[1]]; } const a = best ? best[1] : L[0], c = best ? best[2] : L[0]; await to((a.x + c.x) / 2, (a.y + c.y) / 2, 6, 1.2 + lane * 1.7); await shot('soldiers_' + lane); }
  // towers: the outermost of one side, one of the other that is badly damaged, one at home
  const T = S.builds.filter(b => b.kind === K.TOWER).sort((a, b) => Math.hypot(a.x, a.y) - Math.hypot(b.x, b.y) || a.id - b.id), T3 = [T.find(b => b.team === 0), T.find(b => b.team === 1 && b.lane !== 1) || T[1], T.at(-1)]; T3[1].hp = T3[1].maxhp * .3;
  for (const [i, b] of T3.entries()) { await to(b.x, b.y, 9, b.team ? .6 + i : 3.9 + i); await shot('tower_' + i); }
  if (view === 'phone') await table(true);
  if (X) { // what hangs before you or lies in your hands: the bar when you look down, a power being aimed, the shop, your stats, the pause, the settings; then the whole war on the table
    head(0, -42); await go(40, 'bar'); head(0, 0); W.beginAim(1, false, 'right'); await go(25, 'aim'); W.S.aim = -1; await go(5); W.ui('shop'); await go(30, 'shop'); W.ui('shop'); await go(10); W.ui('stats'); await go(30, 'stats'); W.ui('stats'); await go(10); W.ui('menu'); await go(20, 'pause'); W.ui('set', 1); await go(20, 'settings'); W.ui('set', 0); W.ui('resume'); await go(20); head(25, -30, 10); await go(20, 'look_down'); head(-70, 30, 0); await go(20, 'look_up'); head(0, 0);
    W.fps.third = true; W.fps.backV = 1; await go(40, 'outside'); W.fps.third = false; W.fps.backV = 0; const f = W.field.quality; W.field.setQuality(.5); await go(40, 'half'); W.field.setQuality(f); await go(20); await table(true); head(0, -35); await to(T3[0].x, T3[0].y, 9, .6); await shot('table_tower'); const n = S.units.find(e => e.isCreep && e.alive); await to(n.x, n.y, 9, .2, .04); await shot('table_soldiers'); head(0, 0); await table(false); }
  // camps with somebody at home, as different as there are
  const C = S.camps.filter(c => c.live > 0).sort((a, b) => a.level < b.level ? -1 : a.level > b.level ? 1 : a.x - b.x), C3 = [C[0], C[C.length >> 1], C.at(-1)]; for (const [i, c] of C3.entries()) { await to(c.x, c.y, 7, Math.atan2(-c.ox, -c.oy)); await shot('camp_' + i); }
  // a fight of ten: yours left and right before you, theirs behind them, everybody with all powers
  const fx = Math.sin(5.89), fy = Math.cos(5.89), at = (f, l) => [22 + f * fx - l * fy, 66 + f * fy + l * fx], mine = S.heroes.filter(h => h.team === u.team && h !== u), theirs = S.heroes.filter(h => h.team !== u.team), spots = new Map([[u, at(0, 0)]]); [[3.2, -3.4], [3.6, 3.2], [5.6, -1.6], [6.0, 2.0]].forEach((p, i) => spots.set(mine[i], at(...p))); [[7.2, .2], [8.4, -3.0], [8.8, 3.4], [10.4, -1.2], [10.8, 1.8]].forEach((p, i) => spots.set(theirs[i], at(...p)));
  S.waveT = 1e9; S.units = S.units.filter(e => !e.isCreep); for (const e of S.builds) e.cd = 1e9; for (const e of S.heroes) { if (!e.alive) { e.alive = true; e.respawn = 0; if (!S.units.includes(e)) S.units.push(e); } e.level = 15; e.ranks = [4, 4, 4, 3]; S.recalc(e); e.points = 0; e.bot = false; [e.x, e.y] = spots.get(e); e.px = e.x; e.py = e.y; e.stun = 0; }
  if (W.S.view === 'table') { W.S.follow = false; W.board.focus = { x: at(6, 0)[0], y: at(6, 0)[1] }; W.board.zoom = .055; W.board.yaw = 0; } else { W.fps.enter(5.89); W.fps.pitch = -.08; }
  let t = 0; const next = new Map(S.heroes.map((e, i) => [e, .15 + i * .11])); hold = () => { t += 1 / 60; W.S.follow = false; for (const e of S.heroes) { e.hp = e.maxhp = 2e5; e.mp = e.maxmp = 2e5; e.bot = false; if (e.dashT > 0 || e.knockT > 0) e.back = t + .8; else if (!(e.back > t)) { const [x, y] = spots.get(e); if (Math.hypot(e.x - x, e.y - y) > .05) { e.x = e.px = x; e.y = e.py = y; } } const E = S.heroes.filter(h => h.team !== e.team && h.alive).sort((q, w) => Math.hypot(q.x - e.x, q.y - e.y) - Math.hypot(w.x - e.x, w.y - e.y)); if (!E.length) continue; if (e !== u) { e.target = Math.hypot(E[0].x - e.x, E[0].y - e.y) < (e.range || 2) + 1.2 ? E[0] : null; e.think = 9; } if (t < next.get(e) || e.stun > 0 || e.castt > 0 || e.chan > 0) continue; for (const k of [3, 0, 1, 2]) { if (e.cds[k] > 0) continue; const v = E[(k + S.heroes.indexOf(e)) % Math.min(3, E.length)]; if (e === u) W.S.cmds.push(['cast', k, v.x, v.y, v.id]); else Ab.request(S, e, k, v.x, v.y, v); next.set(e, t + 1.1 + .13 * k); break; } } };
  for (const [i, n] of (X ? [60, 50, 50, 50, 60] : [75, 85, 110]).entries()) { await go(n); await shot('fight_' + i); } if (X) { hold = null; head(0, 0); for (const e of S.heroes) if (e !== u) e.stun = 1e9; u.hp = 1; S.damage(S.heroes.find(e => e.team !== u.team), u, 1e9, 'pure'); await go(50, 'fallen'); } let sum = 0; for (const e of S.units) sum = (sum * 31 + Math.round((e.x * 7 + e.y * 13 + e.hp) * 1e4)) % 1e15; return { pics, sum: `${S.tick} ticks, ${S.units.length} units, sum ${sum}, view ${W.S.view}, ${W.renderer.info.programs.length} shaders, card says ${R.getContext().getError()}, multi-draw ${!!R.getContext().getExtension('WEBGL_multi_draw')}, ${(x => x ? R.getContext().getParameter(x.UNMASKED_RENDERER_WEBGL) : '')(R.getContext().getExtension('WEBGL_debug_renderer_info')).replace(/NVIDIA GeForce |0x\w+ /g, '')}` };
};
for (const v of what.split(',').filter(v => ['table', 'out', 'phone', 'headset'].includes(v))) { const got = []; for (const d of [A, B]) { const [p, log] = await load(d, v === 'phone' ? { viewport: { width: 844, height: 390 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true } : v === 'headset' ? { viewport: { width: 1600, height: 800 } } : {}, v === 'headset'), o = await p.evaluate(views, v); got.push(o.pics); console.log(v, secs(), o.sum); await close(p, d, log); } got[0].forEach((g, i) => pair(v + '_' + g[0], g[1], got[1][i][1])); }
fs.writeFileSync(out + '/names.json', JSON.stringify(names)); await Promise.race([b.close(), new Promise(r => setTimeout(r, 8000))]); process.exit(0);
