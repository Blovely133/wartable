// Ties the match, the battlefield, the war table and the player together.
import { THREE, G, load, solidMat } from './gfx.js';
import { W, U } from './world.js';
import { Board } from './board.js';
import { Field, loadField } from './field.js';
import { FirstPerson } from './fps.js';
import { Sim, O, carry, START } from './sim.js';
import { Sfx } from './sfx.js';
import { makeVfx } from './vfx.js';
import { K, AIM, HEROES, TICK, DASH, rankCap, tall } from './data.js';
import { Console, Score, Shop, Pick, Over, Settings, C, ICON, ICON_ROWS, EYE, says } from './hud.js';
import { HUSH, veiled } from './abilities.js';
import { SET, BUTTONS, ACTIONS, TURNS, SPEEDS, save, usual, slotOf, buttonOf, powerOn } from './settings.js';
const $ = id => document.getElementById(id), V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), rnd = (a = 1, b) => b === undefined ? Math.random() * a : a + Math.random() * (b - a), clamp = (v, a, b) => Math.max(a, Math.min(b, v)), wrap = a => { a %= 6.28319; return a > Math.PI ? a - 6.28319 : a < -Math.PI ? a + 6.28319 : a; };
const query = new URLSearchParams(location.search), coarse = () => matchMedia('(pointer: coarse)').matches, quest3 = /Quest 3/i.test(navigator.userAgent);

export const renderer = (() => { try { return new THREE.WebGLRenderer({ canvas: $('view'), antialias: true, powerPreference: 'high-performance', stencil: false }); } catch (e) { $('pct').textContent = 'This browser has 3D graphics (WebGL) switched off, so Wartable cannot start. Turn on hardware acceleration in its settings, or try another browser.'; throw e; } })(); renderer.setPixelRatio(Math.min(devicePixelRatio, coarse() ? 1.5 : 1.75)); renderer.setClearColor('#08080f'); renderer.info.autoReset = false;
renderer.xr.enabled = true; renderer.xr.setReferenceSpaceType('local-floor'); renderer.xr.setFramebufferScaleFactor(quest3 ? 1.1 : 1);
const scene = new THREE.Scene(), rig = new THREE.Group(), cam = new THREE.PerspectiveCamera(50, 1, .04, 400), den = new THREE.Group(), hud = new THREE.Group(); scene.add(rig, den, hud); rig.add(cam);
const sfx = new Sfx(); let board, field, fps, vfx, D, table, hall, under, veil, beam, dot, sceptre, orb, wrist, sky, stars, star = null;
export const S = { state: 'load', view: 'fp', sim: null, acc: 0, alpha: 0, cmds: [], hero: 5, diff: 0, follow: true, aim: -1, aimHand: 'right', castHand: 'right', aimClick: false, aimAt: null, firing: false, trig: 0, belt: false, hotT: 0, xr: false, set: false, tableY: .8, fresh: 0, seed: +query.get('seed') || 0, learnt: {}, time: 0, frames: 0 };
const P = {}, small = () => innerWidth < 700 || innerHeight < 430; let aimP = V(), lastP = null, drag = null, dragT = 0, fade = 0, fadeGo = 0, fadeDo = null, dark = 0, hudT = 0, uiHot = '', wasDead = false, grab = null;
const hand = () => ({ m: new THREE.Matrix4(), g: new THREE.Matrix4(), lm: new THREE.Matrix4(), lg: new THREE.Matrix4(), o: V(), d: V(0, 0, -1), live: false, trigger: false, grip: false, sx: 0, sy: 0, a: false, b: false, click: false, sel: false, src: null }), H = { left: hand(), right: hand() }, H0 = { left: hand(), right: hand() }, headL = { p: V(0, 1.6, 0), yaw: 0, m: new THREE.Matrix4() };
const inFP = () => S.view === 'fp', me = () => S.sim && S.sim.player, OUT = () => me() && me().blane === 0 ? 2.71 : 2;          // OUT: the way you look when you start or come back, out of the fountain with your Heart to the left

// ---------------------------------------------------------------- scenery
function room() {
  const g = n => D.geo[n], mesh = (n, m) => { const x = new THREE.Mesh(g(n), m); x.frustumCulled = false; den.add(x); return x; }, sm = (n, dim, fall) => solidMat(g(n).userData.S, D.CR, dim, fall);
  hall = mesh('hall', sm('hall', 1.25, 1.8)); table = mesh('table', sm('table', .85)); under = new THREE.Mesh(new THREE.CylinderGeometry(.99, .9, .02, 40), new THREE.MeshBasicMaterial({ color: new THREE.Color(.03, .055, .085) })); den.add(under); sceptre = mesh('sceptre', sm('sceptre', 1)); orb = mesh('orb_hand', sm('orb_hand', 1));
  const sg = new THREE.SphereGeometry(100, 32, 20); sg.scale(-1, 1, 1); D.sky.wrapS = THREE.RepeatWrapping; D.sky.repeat.set(1, -1); D.sky.offset.set(.25, 1); sky = new THREE.Mesh(sg, new THREE.MeshBasicMaterial({ map: D.sky, depthWrite: false, depthTest: false, toneMapped: false, fog: false })); sky.renderOrder = -10; sky.frustumCulled = false; den.add(sky);
  const n = 1500, p = new Float32Array(n * 3), c = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const v = V(rnd(-1, 1), rnd(-.35, 1), rnd(-1, 1)).normalize().multiplyScalar(95), m = .25 + .75 * Math.random() ** 4, t = [[1, .94, .84], [.84, .9, 1], [1, .84, .75]][rnd(3) | 0]; p.set(v.toArray(), i * 3); c.set(t.map(x => x * m), i * 3); } const st = new THREE.BufferGeometry(); st.setAttribute('position', new THREE.BufferAttribute(p, 3)); st.setAttribute('color', new THREE.BufferAttribute(c, 3)); stars = new THREE.Points(st, new THREE.PointsMaterial({ size: 1.7, sizeAttenuation: false, vertexColors: true, transparent: true, depthWrite: false })); stars.renderOrder = -9; stars.frustumCulled = false; den.add(stars);
  beam = new THREE.Mesh(new THREE.BoxGeometry(.003, .003, 1), new THREE.MeshBasicMaterial({ color: new THREE.Color(.35, .95, .88), transparent: true, opacity: .55, blending: THREE.AdditiveBlending, depthWrite: false })); dot = new THREE.Mesh(new THREE.SphereGeometry(.006, 10, 6), new THREE.MeshBasicMaterial({ color: '#ccfff8', depthTest: false, transparent: true })); beam.renderOrder = 30; dot.renderOrder = 31; for (const m of [beam, dot]) { m.matrixAutoUpdate = false; m.visible = false; m.frustumCulled = false; scene.add(m); } for (const m of [sceptre, orb]) { m.matrixAutoUpdate = false; m.visible = false; }
  veil = new THREE.Mesh(new THREE.PlaneGeometry(3, 3), new THREE.MeshBasicMaterial({ color: 0, transparent: true, opacity: 0, depthTest: false })); veil.position.z = -.25; veil.renderOrder = 100; veil.visible = false; veil.frustumCulled = false; cam.add(veil);
}
function panes() {
  const mk = (n, p, w) => { p.on = ui; p.c.className = 'pane'; $('panes').append(p.c); const t = new THREE.CanvasTexture(p.c); t.colorSpace = THREE.SRGBColorSpace; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; const q = new THREE.Mesh(new THREE.PlaneGeometry(w, w * p.H / p.W), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, toneMapped: false })); q.renderOrder = 20; q.visible = false; q.userData.w = w; hud.add(q); P[n] = { p, q, t }; };
  mk('console', new Console(D, false), 1.84); mk('mini', new Console(D, true), 1); mk('score', new Score(D), 1.1); mk('shop', new Shop(D), .8); mk('pick', new Pick(D), 1.5); mk('over', new Over(D), 1.1); mk('set', new Settings(D), 1.1); P.pick.p.sel = S.hero;
  const g = new THREE.PlaneGeometry(.125, .058), u = g.attributes.uv; for (let i = 0; i < u.count; i++) u.setXY(i, (474 + 500 * u.getX(i)) / 1400, 1 - (8 + 232 * (1 - u.getY(i))) / 300); wrist = new THREE.Mesh(g, P.console.q.material); wrist.renderOrder = 21; wrist.visible = false; scene.add(wrist);
}
/** Where the panels hang: round the table, or on a belt that turns with you. */
function layout() {
  const r = Math.PI / 180, put = (n, a, b, c, tilt, turn = 0, s = 1) => { const q = P[n].q; q.position.set(a, b, c); q.rotation.set(tilt * r, turn, 0, 'YXZ'); q.scale.setScalar(s); q.material.depthTest = !inFP(); }; den.visible = !inFP(); field.root.visible = inFP(); W.shOn.value = +inFP();
  if (inFP()) { const e = eyeH(); put('console', 0, e - .60, -.60, -47, 0, .345); put('score', 0, e + .46, -1.5, 15, 0, .82); put('shop', 0, e - .06, -.98, -3, 0, .98); put('pick', 1.12, e - .08, -1.02, -3, -.86, .80); put('over', 0, e - .02, -1.3, 0, 0, 1); if (S.state === 'menu') put('set', 1.12, e - .14, -1.02, -3, -.86, 1.1); else put('set', 0, e - .10, -1.3, 0, 0, 1); }          // the settings open where you were just pointing, with the way out under your pointer
  else { const y = S.tableY; hud.position.set(0, 0, 0); hud.rotation.set(0, 0, 0); table.position.y = y - .012; table.scale.set(.85, y / .88, .85); under.position.y = y - .075; under.scale.set(.85, 1, .85); board.centre.set(0, y, 0); put('console', 0, y + .30, -1, -16); put('score', 0, y + .65, -1.08, -6); put('shop', -.86, y + .56, -.12, -8, .62); put('pick', 0, y + .62, -.42, -6); put('over', 0, y + .6, -.4, -6); put('set', 0, y + .64, -.4, -6); }
  flatCam();
}
const eyeH = () => { const u = me(), c = u && field.D.chars[HEROES[u.hero].key]; return c ? (c.meta.eye || 1.6) * c.size : 1.6; };          // not fps.eye: when a match begins that is still the hero before
function flatCam() {
  if (S.xr) return; const a = innerWidth / innerHeight; cam.aspect = a; cam.clearViewOffset(); if (inFP()) { rig.position.set(0, 0, 0); rig.rotation.set(0, 0, 0); cam.fov = S.state === 'menu' ? (a < 1 ? 46 : 38) : a < 1 ? 82 : 66; if (S.state === 'menu') a < 1 ? cam.setViewOffset(innerWidth, innerHeight, 0, innerHeight * .27, innerWidth, innerHeight) : cam.setViewOffset(innerWidth, innerHeight, -innerWidth * .23, 0, innerWidth, innerHeight); cam.updateProjectionMatrix(); return; }
  const y = S.tableY, k = a < 1 ? 1 / Math.max(.45, a) : 1; rig.position.set(0, 0, 0); rig.rotation.set(0, 0, 0); cam.position.set(0, y + 1.1 * (a < 1 ? k * .92 : 1), 1.06 * (a < 1 ? k * .72 : 1)); cam.lookAt(0, y - .1, .12); cam.fov = 50; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
}
const show = (n, v) => { const e = P[n]; e.p.visible = v; e.p.dirty = true; e.q.visible = v && S.xr; e.p.c.style.display = v && !S.xr ? 'block' : 'none'; };
const con = () => !S.xr && small() ? 'mini' : 'console';
function setPanes() {
  const play = S.state !== 'menu'; for (const n of ['console', 'mini']) show(n, play && n === con()); show('score', play); show('pick', S.state === 'menu' && S.xr && !S.set); show('over', !S.set && (S.state === 'pause' || S.state === 'over' && S.overShown)); show('set', S.set && S.xr); if (!play) show('shop', false); else show('shop', P.shop.p.visible); if (S.state === 'pause') P.shop.q.visible = false;          // it hangs nearer than the pause and would cover it
  $('menu').hidden = play || S.xr; $('bar').hidden = !play || S.xr; const f = play && !S.xr && inFP(); $('cross').hidden = !f; $('pad').hidden = !(f && coarse() && S.state === 'play' && !P.shop.p.visible); P.console.p.inside = P.mini.p.inside = inFP(); P.console.p.keys = P.mini.p.keys = S.xr ? 0 : coarse() ? 3 : inFP() ? 1 : 2; if (!f || P.shop.p.visible || S.state !== 'play') freeMouse(); if ($('set').open !== (S.set && !S.xr)) settingsPage(!$('set').open);
}

// ---------------------------------------------------------------- match flow
export function newMatch(demo) {
  if (!demo || S.state !== 'menu') S.set = false;
  S.state = demo ? 'menu' : 'play'; S.sim = new Sim(D.map, { pick: demo ? -1 : S.hero, diff: demo ? 1 : S.diff, seed: S.seed || Math.random() * 2 ** 31 | 0, allBots: demo, sight: 1.4 }); S.sim.towerH = 8.6; board.sim = S.sim; board.noFog = demo; for (const k of ['marks', 'sparks', 'meteors', 'texts', 'domes']) board[k] = []; Object.assign(S, { acc: 0, alpha: 0, cmds: [], overShown: false, aim: -1, firing: false, told: 0 }); wasDead = false; dark = 0; field.reset(); hud.userData.yaw = undefined; S.showAt = 0;
  for (const n in P) P[n].p.sim = S.sim; P.over.p.paused = false; P.shop.p.visible = false; S.view = 'fp'; for (const m of [sceptre, orb, wrist]) m.visible = false; board.spells.clear(); board.setFP(true, field); S.sim.heights = board.h; sfx.room(true);
  if (demo) { fps.leave(); S.sim.waveT = 8; for (let i = 0; i < 700; i++) S.sim.step(); S.sim.events.length = 0; pose(); if (S.xr) S.seat = performance.now(); } else { fps.enter(OUT()); board.focus = { x: -48, y: 46 }; board.zoom = .04; board.yaw = 0; S.follow = true; say('Creeps march in thirty seconds', C.pale, 5); if (!S.xr && !coarse()) grabMouse(); } layout(); setPanes();
}
/** a line across the view. keep: for so many seconds news has to wait for it. Whatever answers the player comes at once */
export function say(m, c = C.pale, t = 3.2, keep = 0) { const p = P.score.p; p.msg = m; p.msgC = c; p.msgT = t; S.held = S.time + keep; S.later = null; }
/** news: waits until an important line has been read, and is dropped once it is old */
const tell = (m, c, t = 3.2, keep = 0) => { const p = P.score.p; if (p.msg && p.msgT > 0 && S.time < S.held) S.later = [m, c, t, keep, S.time]; else say(m, c, t, keep); };
function pause(on) { if (on && S.state === 'play') { S.state = 'pause'; S.firing = false; S.aim = -1; Object.assign(P.over.p, { paused: true, rate: S.rate, detail: field.quality }); setPanes(); } else if (!on && S.state === 'pause') { S.state = 'play'; S.set = P.over.p.paused = false; setPanes(); if (inFP() && !S.xr && !coarse() && !P.shop.p.visible) grabMouse(); } }
const fadeTo = f => { fadeGo = 1; fadeDo = f; };
/** Opens the settings, or shuts them and leads back to where you were: the hero list, the pause, or straight on if you came from the match. In a headset they are a panel, on a flat screen a page of their own (settingsPage) */
let goOn = false; function settings(on) { S.ask = false; if (on === S.set) return; turned(); if (on) { goOn = S.state === 'play'; pause(true); } S.set = on; Object.assign(P.set.p, { at: '', hero: S.hero, table: !inFP() }); if (!on && goOn) pause(false); setPanes(); if (S.xr) for (const n of ['set', 'pick', 'over']) panelNow(n); }
/** Another page has come up under the pointer. Whoever presses again right away and on the same spot meant the one before: the second half of a double click, or a finger that pulls twice */
let page = 0, spot, tap = [-99, -99]; const aimed = () => [...H.right.lm.elements].slice(8, 11), turned = () => { page = performance.now() + 500; spot = S.xr ? aimed() : tap; }, twice = (at, near, t = performance.now()) => t < page && Math.hypot(...at.map((v, i) => v - spot[i])) < near;
for (const n of ['pointerdown', 'mousedown', 'click']) addEventListener(n, e => { if (n === 'click' && !e.detail) return; const at = [e.clientX, e.clientY]; if (twice(at, 40, e.timeStamp)) { e.preventDefault(); e.stopPropagation(); } else tap = at; }, true);          // a click without detail comes from a key
addEventListener('keydown', e => { tap = [-99, -99]; if (e.repeat && e.key === 'Enter') e.preventDefault(); }, true);          // held down on a button it would make the page come and go thirty times a second
/** something in the settings is different now: it counts from here on, and is kept */
function changed() { save(); if ($('set').open) settingsSync(); }
/** 'fp' stands you on the field as your hero, 'table' shows the whole war from above */
export function setView(v) {
  if (v === S.view || fadeDo) return; if (v === 'table' && !D.tableBusy) { D.tableBusy = true; const lo = new THREE.Texture(D.mini); lo.flipY = false; lo.colorSpace = THREE.SRGBColorSpace; lo.needsUpdate = true; board.gm.material.uniforms.ground.value = lo; D.table().then(t => { board.gm.material.uniforms.ground.value = t; }).catch(() => { D.tableBusy = false; }); }
  fadeTo(() => { S.view = v; S.aim = -1; S.firing = false; board.hover = -1; board.setFP(v === 'fp', field); S.sim.heights = board.h; sfx.room(v === 'fp'); if (v === 'fp') { for (const m of [sceptre, orb, wrist]) m.visible = false; fps.enter(fps.yaw); hud.userData.yaw = undefined; if (!S.xr && !coarse()) grabMouse(); } else { fps.leave(); board.yaw = 0; board.zoom = .04; board.focus = { x: me().x, y: me().y }; S.follow = true; if (S.xr) S.seat = performance.now(); } layout(); setPanes(); resize(); });
}
function ui(id, a) {
  sfx.start(); sfx.ui('press'); buzz('right', .35, 30); if (S.xr && (id === 'key' || id === 'job')) turned();
  switch (id) {
    case 'hero': S.hero = a; P.pick.p.sel = a; P.pick.p.dirty = true; menuSync(); pose(); break; case 'diff': S.diff = a; P.pick.p.diff = a; P.pick.p.dirty = true; menuSync(); break; case 'start': fadeTo(() => newMatch(false)); break; case 'again': fadeTo(() => newMatch(true)); break; case 'resume': pause(false); break; case 'menu': pause(S.state === 'play'); break;
    case 'set': if (a && !S.xr) S.ask = true; else settings(!!a); break; case 'turn': SET.step = a; changed(); break; case 'speed': SET.turn = a; changed(); break; case 'key': P.set.p.at = a; break; case 'job': SET.keys[P.set.p.at] = a; P.set.p.at = ''; changed(); break; case 'usual': usual(); changed(); break;          // on a flat screen the panel's button waits for the finger to come up (see controls), or what opens under it would get the tap
    case 'shop': show('shop', !P.shop.p.visible); setPanes(); if (!P.shop.p.visible && inFP() && !S.xr && !coarse() && S.state === 'play') grabMouse(); break; case 'view': setView(inFP() ? 'table' : 'fp'); break; case 'recall': S.trig = 0; S.cmds.push(['recall']); break; case 'buy': S.learnt.buy = 1; S.cmds.push(['buy', a]); break; case 'sell': S.cmds.push(['sell', a]); break; case 'rank': learn(a); break; case 'cast': beginAim(a, true); break;
    case 'map': { if (inFP()) break; const p = P.console.p; S.follow = false; board.focus = { x: clamp((p.cx - 14) / 272 * 120 - 60, -58, 58), y: clamp((p.cy - 14) / 272 * 120 - 60, -58, 58) }; }
  }
}
/** remembers a pull until the next attack is ready, or until the ability under way is over: every pull of the trigger is an attack */
const pull = () => { const u = me(); S.trig = S.time + Math.max(.2, u ? u.cd + .12 : 0); };
/** in a headset one hand aims an ability while the other goes on throwing */
const leftAims = () => S.xr && S.aim >= 0 && S.aimHand === 'left';
/** a beam follows the hand it pours from. On the war table it follows your pointer */
function sweep(u) { if (!inFP()) { if (lastP) S.sim.cmds.push(['sweep', lastP.x, lastP.z]); return; } fps.aimHand = S.castHand; const { d } = fps.ray(), l = Math.hypot(d.x, d.z); if (l > .1) S.sim.cmds.push(['sweep', u.x + d.x / l * 20, u.y + d.z / l * 20]); }
/** tells the match what the trigger is asking for: who or where, from which hand, and how long the wind-up is */
function trigger() {
  const u = me(), a = fps.aimAt; if (u && u.beam && S.state === 'play') sweep(u); if (u && u.alive && S.time < S.trig && (u.beam || u.stun > 0 || u.knockT > 0 || u.castt >= 0 || u.dashT > 0 || u.order === O.CAST || u.next.length)) S.trig += TICK;
  const real = S.firing || S.time < S.trig; if (!inFP() || !u || !a || S.state !== 'play' || !real && u.wind < 0) return; const thr = u.ps > 0;          // while a blow or a throw is under way it keeps following your hand, asked for or not
  // the aim is as old as the last picture. If you blinked since then, it comes along with you
  let X = u.x - a.x, Y = u.y - a.y, h = 0; if (Math.hypot(X, Y) > 1) h = S.sim.hAt(u.x, u.y) - S.sim.hAt(a.x, a.y); else X = Y = 0; const o = a.o, own = S.xr && fps.inside; S.sim.cmds.push(['fp', a.t ? a.t.id : -1, a.p.x / U + X, a.p.z / U + Y, a.p.y / U + h, o.x / U + X, o.z / U + Y, o.y / U + h, thr ? (own ? 0 : .16) : u.hero ? .18 : .28, +real]);
}
function tick(dt) {
  if (S.state === 'pause') return; S.acc += Math.min(dt, .25); let n = 0; const u = me(); while (S.acc >= TICK && n < 5) { S.acc -= TICK; n++; trigger(); S.sim.cmds.push(...S.cmds); S.cmds.length = 0; const an = u ? u.an : 0, lv = u ? u.level : 0; S.sim.step(); if (u && u.an !== an) { S.trig = 0; if (u.free && !u.ps && fps.far) say('Too far away', C.dust, 1.4); } if (u && u.level > lv) S.fresh = S.time + .5; const e = S.sim.events; S.sim.events = []; vfx.events(e); if (!inFP() && S.sim.tick % 2 === 0) board.fog(); if (S.sim.winner >= 0 && S.state === 'menu') { newMatch(true); return; } } S.alpha = clamp(S.acc / TICK, 0, 1);
  if (u) {
    if (u.rise && inFP() && S.sim.winner < 0 && u.respawn > 0 && u.respawn < .14 && !fade && !fadeGo) fadeTo();          // the cut back into your own eyes comes softly
    if (u.alive && wasDead && inFP()) { fade = 1; fadeGo = 0; fadeDo = null; fps.enter(wasDead > 1 ? fps.yaw : OUT()); hud.userData.yaw = undefined; } wasDead = u.alive ? 0 : u.rise ? 2 : 1;          // 2: with a second life, which goes on where it ended
    // once a match, when the news of your death has been read
    if (wasDead === 1 && S.told !== S.sim && S.state === 'play' && u.deadT > 1 && !(P.score.p.msgT > 0) && u.respawn > 2 && !S.sim.backNo(u)) { S.told = S.sim; say(`${S.xr ? inFP() ? 'Look down and press Back now' : 'Point at Back now' : coarse() ? 'Press Back now' : 'Press H'} to return at once for ${S.sim.backCost(u)} gold`, C.gold, Math.min(6, u.respawn)); }
  }
  if (S.sim.winner >= 0 && S.state === 'play') { S.state = 'over'; S.firing = false; const w = S.sim.winner === 0; say(w ? 'The enemy Heart is broken' : 'Your Heart is broken', w ? C.sun : C.dusk, 6); S.overAt = performance.now() + 4500; }
}

/** Close to death both hands feel a soft heartbeat, quicker the worse it gets. Nothing ever darkens or colours what you see */
let pulse = 0; function heart(u, dt) { if (!S.xr || !u.alive || u.hpf >= .3 || S.state !== 'play') { pulse = 0; return; } const k = 1 - u.hpf / .3, was = pulse; pulse += dt * (1.05 + .5 * k); for (const [at, amp] of [[.05, 1], [.24, .7]]) if (was < at && pulse >= at) for (const n of ['left', 'right']) buzz(n, (.22 + .3 * k) * amp, 55); if (pulse > 1) pulse -= 1; }

// ---------------------------------------------------------------- frame
let prev = 0; const fwd = V(0, 0, -1), eyeB = V();
function frame(t, xf) {
  const dt = Math.min(.25, (t - prev) / 1000 || .016); prev = t; if (S.state === 'load') return; S.time += dt; S.frames++; if (S.state === 'play') { const k = S.run ||= { n: 0, t: 0 }; k.n++; k.t += dt; if (k.t > 5) { S.rate = k.n / k.t; k.n = k.t = 0; } } renderer.info.reset(); if (S.xr && xf) { readHands(xf); pace(dt); } if (S.xr) inFP() ? vrFP(dt) : vr(dt);
  if (dark > 0) { dark = S.state === 'pause' ? dark : dark - dt; if (!fadeDo) { fade = 1; fadeGo = 0; } }
  if (fade !== fadeGo || fade > 0) { fade = fadeGo > fade ? Math.min(fadeGo, fade + dt * 9) : Math.max(fadeGo, fade - dt * 7); if (fade >= 1 && fadeGo === 1) { fadeGo = 0; const f = fadeDo; fadeDo = null; f && f(); } veil.visible = fade > 0; veil.material.opacity = fade; }
  if (S.state === 'over' && !S.overShown && performance.now() > S.overAt) { S.overShown = true; P.shop.p.visible = false; setPanes(); } hudT -= dt; if (hudT <= 0) { hudT = .1; panels(); } inFP() ? frameFP(dt) : frameTable(dt);
}
function frameFP(dt) {
  const u = me(), on = S.state === 'pause' ? 0 : dt; if (u && on) fps.move(dt); tick(dt); if (!inFP()) return; if (u !== me()) return; if (u) { fps.frame(on); heart(u, on); } else if (S.xr) lobbyXR(); else lobby(); belt(dt);
  if (S.xr) { eyeW.setFromMatrixPosition(headM); fwd.set(0, 0, -1).transformDirection(headM); } else { cam.updateMatrixWorld(); eyeW.setFromMatrixPosition(cam.matrixWorld); fwd.set(0, 0, -1).transformDirection(cam.matrixWorld); }
  G.flatView.value = S.xr ? 0 : 1; if (!S.xr) { const e = cam.matrixWorld.elements; G.camRight.value.set(e[0], e[1], e[2]); G.camUp.value.set(e[4], e[5], e[6]); } board.place(); board.alpha = S.alpha; board.eye.copy(eyeW).applyMatrix4(G.boardInv.value); W.eye.value.copy(eyeW); aimFP(dt); vfx.hear(S.xr ? headM : cam.matrixWorld);
  field.update(on, S.sim, S.alpha, eyeW, fwd, { focus: u ? fps.pos : star ? V(star.x, star.y, star.z) : eyeW, mine: !!u, inside: !!u && fps.inside, pose: (a, d) => fps.pose(a, d) }); board.renderFP(on, fps.inside); if (S.frames % (field.quality < .75 ? 2 : 1) === 0) field.shade(renderer); renderer.render(scene, cam);
}
function frameTable(dt) {
  const F = board.focus, m = board.me; if (S.follow) { const d = Math.hypot(F.x - m.x, F.y - m.z), k = 1 - Math.exp(-dt * (d < 30 ? 4 : 7)); F.x += (m.x - F.x) * k; F.y += (m.z - F.y) * k; }
  board.place(); tick(dt); if (inFP()) return; board.alpha = S.alpha; cam.getWorldPosition(board.eye); if (S.xr) board.eye.copy(eyeW); G.flatView.value = S.xr ? 0 : 1; if (!S.xr) { const e = cam.matrixWorld.elements; G.camRight.value.set(e[0], e[1], e[2]); G.camUp.value.set(e[4], e[5], e[6]); } vfx.hear(S.xr ? headM : cam.matrixWorld); board.eye.applyMatrix4(G.boardInv.value); aiming(); board.render(S.state === 'pause' ? 0 : dt); sky.position.setFromMatrixPosition(S.xr ? headM : cam.matrixWorld); stars.position.copy(sky.position); renderer.render(scene, cam);
}
/** the panels hang from a belt that follows you round, late enough to ignore a glance. In the lobby the hero list hangs far to the side, and may be looked at */
function belt(dt) {
  if (!S.xr) return; const y = wrap(rig.rotation.y + headL.yaw + Math.PI), h = hud.userData; if (h.yaw === undefined) { h.yaw = y; h.go = false; } const d = wrap(y - h.yaw); if (Math.abs(d) > (S.state === 'menu' ? 1.5 : S.state === 'play' && !P.shop.p.visible ? .6 : 1.1)) h.go = true; if (h.go) { h.yaw = wrap(h.yaw + d * (1 - Math.exp(-dt * 6))); if (Math.abs(d) < .05) h.go = false; }
  hud.position.set(eyeW.x, rig.position.y - (me() ? fps.lift : 0), eyeW.z); hud.rotation.set(0, h.yaw + Math.PI, 0); hud.updateMatrixWorld(true);
}
/** keeps a headset at full rate: fewer near trees and grass before a single dropped frame becomes a habit */
function pace(dt) { const k = S.pace ||= { a: 0, t: 0 }; k.a += (dt - k.a) * .03; k.t += dt; if (k.t < 2.5) return; const q = field.quality; if (k.a > .0168 && q > .5) { field.setQuality(q - .12); k.t = 0; } else if (k.a < .0145 && q < 1 && k.t > 20) { field.setQuality(Math.min(1, q + .06)); k.t = 0; } }

// ---------------------------------------------------------------- the lobby: your hero, full size, at home
const SPOT = { x: -37.4, z: 37.4 };
function pose() { star = field.actors.make(HEROES[S.hero].key); star.x = SPOT.x * U; star.z = SPOT.z * U; star.y = field.hAt(SPOT.x, SPOT.z) * U; star.yaw = -.785; star.near = 2; star.fresh = true; field.extra = [star]; if (S.shown) star.play('win', 0, 0, true, .3); S.shown = 1; }
function lobby() { const a = innerWidth / innerHeight, d = a < 1 ? 4.3 : 4.0, w = -.785 + Math.sin(S.time * .16) * .16; star.yaw = -.785 + .25 * Math.sin(S.time * .16) - .12; cam.position.set(star.x + Math.sin(w) * d, star.y + 1.42, star.z + Math.cos(w) * d); cam.lookAt(star.x, star.y + 1.12, star.z); }
function lobbyXR() { if (S.lobbied !== S.sim) { S.lobbied = S.sim; S.seat = 0; const c = V(star.x - 1.9, 0, star.z + 1.9); rig.rotation.set(0, wrap(2.356 + Math.PI - headL.yaw), 0); const q = headL.p.clone().applyEuler(rig.rotation); rig.position.set(c.x - q.x, field.hAt(c.x / U, c.z / U) * U, c.z - q.z); rig.updateMatrixWorld(true); hud.userData.yaw = 2.356; placeHands(); } }

// ---------------------------------------------------------------- panels
/** At most one large panel redraw per pass keeps the headset smooth. */
let turnP = 0;
function panels() {
  const c = P[con()].p, u = me(), s = P.score.p, keys = Object.values(SET.keys).join(); s.msgT -= .1; if (S.later && S.time >= S.held) { const [a, b, t, k, at] = S.later; S.later = null; if (S.time - at < 4) say(a, b, t, k); } s.hint = S.state === 'play' ? hint() : ''; s.keys = S.xr ? 0 : coarse() ? 3 : inFP() ? 1 : 2; s.inside = inFP(); s.pick = S.state === 'play' && !!u && (!!S.learnt.move || S.sim.time > 12) && [0, 1, 2, 3].some(i => canLearn(u, i)); turnP++;
  if (u) { c.focus = inFP() ? { x: u.x, y: u.y } : board.focus; c.viewR = inFP() ? 0 : board.clip / board.zoom; c.heading = inFP() ? fps.yaw : undefined; c.aim = S.aim; c.vr = S.xr; const key = [u.hp | 0, u.mp | 0, u.alive ? -Math.ceil(u.twiceT) : Math.ceil(u.respawn), u.level, u.xp / 12 | 0, u.gold / 5 | 0, u.points, u.ranks.join(''), u.cds.map(Math.ceil).join(), u.items.join(), u.kills, u.deaths, u.assists, u.cs, u.shield | 0, u.fever, u.hush > 0, Math.trunc(veiled(S.sim, u)), u.chan > 0 ? u.chan.toFixed(1) : '', S.aim, c.inside, c.keys, keys, turnP % 3 === 0 ? turnP : c.mk].join(); if (turnP % 3 === 0) c.mk = turnP; upd(con(), key); if (!$('pad').hidden) padSync(u); }
  const h = S.sim.heroes; upd('score', [S.sim.time | 0, S.sim.score, h.map(x => (x.hpf * 40 | 0) + '.' + x.level + (x.twiceT > 0 ? '+' : '') + (x.alive ? '' : Math.ceil(x.respawn))), s.msgT > 0 ? s.msg : s.pick ? 'pick' + [u.points, u.level, s.keys, s.inside, u.ranks.join(''), keys] : s.hint].join()); if (u) upd('shop', [u.gold / 10 | 0, u.items.join()].join()); upd('pick', 'x' + S.hero + S.diff + keys); upd('set', [S.hero, SET.turn, SET.step, keys, P.set.p.at].join()); upd('over', S.state + (S.state === 'over' ? S.sim.winner : ''));
}
function upd(n, key) { if (P[n].p.update(key) && S.xr) P[n].t.needsUpdate = true; }
/** a button in the middle of a sentence */
const named = q => /^[rl][ab]$/.test(q) ? BUTTONS[q][2] : 'the ' + BUTTONS[q][2].toLowerCase().replace(' click', '');
function hint() {
  const u = me(), x = S.xr, L = S.learnt, f = inFP(), touch = coarse(), k = DASH[u ? u.hero : 0]; if (!u) return ''; if (!u.alive) return `${u.rise ? 'You rise again' : 'Back'} in ${Math.ceil(u.respawn)}`; if (f && S.awayT > .35) return 'Too far away, step closer'; if (f && !L.move) return x ? 'Left stick walks, right stick turns' : touch ? 'Left thumb walks, right thumb looks' : 'W A S D walks, the mouse looks';
  if (u.hero === 4 && u.ranks[1] && (S.told ||= S.sim.time + 9) > S.sim.time) return 'Do nothing for a moment and nobody sees you';
  const hit = x && f && (jobOf('rt') === 'attack' ? 'rt' : buttonOf('attack')), pull = /t$/.test(hit) ? 'pull ' : 'press '; if (hit === undefined) return 'No button attacks now. Open Menu on your belt, then Settings';
  if (f && !L.shot) { const near = !u.ps && 'strike whoever stands in front of you'; return x ? near ? `P${pull.slice(1)}${named(hit)} to ${near}` : `Point with your right hand and ${pull}${hit === 'rt' ? 'the trigger' : named(hit)}. The ring shows where it goes` : (touch ? 'Hold the big button to ' : 'Click to ') + (near || (touch ? 'attack where you look' : 'attack where you point')); }
  if (f && k >= 0 && u.ranks[k] && !L.dash) { const n = HEROES[u.hero].ab[k].name, b = powerOn(k, k); if (!x || b) return x ? `Hold ${named(b)}, aim, let go: ${n}` : touch ? `Hold ${n}, aim, let go` : `Hold Space, aim, let go: ${n}`; }
  if (!u.items.length && u.gold >= 500 && !L.buy) return x ? `Point at Shop${f ? ' on your belt' : ''} and buy Swift Boots` : f && !touch ? 'Press B and buy Swift Boots' : 'Open the Shop and buy Swift Boots'; if (!f && !L.move) return x ? 'Point at the ground and pull the right trigger' : touch ? 'Tap the ground to move' : 'Click the ground to move';
  if (u.hpf < .35 && u.chan <= 0 && !L.bath) return x ? 'Badly hurt? The fountain at home heals you. ' + (f ? 'Recall is on your belt' : 'Point at Recall') : f && !touch ? 'Badly hurt? Press H to go home. The fountain heals you' : 'Badly hurt? Press Recall. The fountain at home heals you';
  if (!S.sim.wave && S.sim.waveT > 10 && S.sim.waveT < 19) return `Creeps march in ${Math.ceil(S.sim.waveT)}. Then gold appears at the river`;
  if (!S.sim.wave) return `Creeps march in ${Math.ceil(S.sim.waveT)}. Your road is the ${['left', 'middle', 'right'][u.blane]} one`;
  if (!u.cs && S.sim.time < 150 + START) return f ? `Follow your creeps ${['along the left road', 'down the middle road', 'along the right road'][u.blane]}. The last hit pays gold` : `Your lane is ${['the left side', 'the middle', 'the bottom'][u.blane]}. Finish off enemy creeps for gold`; if (!L.cast && S.sim.time > 40) return x ? (b => b.length ? `Hold ${b.slice(0, 2).map(named).join(' or ')} to aim, let go to cast` : 'Point at a power on your belt and pull the trigger')([0, 1, 2, 3].map(i => powerOn(i, k, true) || f && powerOn(i, k)).filter(Boolean)) : f ? `Hold an ability${touch ? '' : ' key'} to aim, let go to cast` : 'Pick an ability, then a target'; return '';
}

// ---------------------------------------------------------------- headset
const headM = new THREE.Matrix4(), eyeW = V(), tmpM = new THREE.Matrix4();
export async function enterVR() {
  sfx.start(); try { const s = await navigator.xr.requestSession('immersive-vr', { requiredFeatures: ['local-floor'], optionalFeatures: ['hand-tracking'] }); await renderer.xr.setSession(s); S.xr = true; renderer.xr.setFoveation(quest3 ? .7 : 1); if (s.supportedFrameRates && [...s.supportedFrameRates].includes(72)) s.updateTargetFrameRate(72).catch(() => 0);
    s.addEventListener('end', () => { S.xr = false; for (const m of [beam, dot, sceptre, orb, wrist]) m.visible = false; if (S.state === 'play') pause(true); sfx.sleep(false); layout(); setPanes(); resize(); }); s.addEventListener('visibilitychange', () => { if (s.visibilityState !== 'visible') pause(true); sfx.sleep(s.visibilityState === 'hidden'); }); for (const [e, v] of [['selectstart', true], ['selectend', false]]) s.addEventListener(e, x => { const h = H[x.inputSource.handedness === 'left' ? 'left' : 'right']; h.sel = v; });
    renderer.xr.getReferenceSpace()?.addEventListener('reset', () => { S.seat = performance.now() + 120; }); S.seat = performance.now() + 450; S.lobbied = null; fps.calib = true; hud.userData.yaw = undefined; layout(); setPanes(); } catch (e) { note('VR could not start: ' + e.message); }
}
/** Table: puts you at the near edge, facing it, with the rim at a comfortable height. Field: puts your eyes at your hero's. */
function seat(pose) { if (inFP()) { fps.calib = true; S.lobbied = null; hud.userData.yaw = undefined; return; } const p = pose.transform.position; rig.rotation.set(0, -headL.yaw, 0); const o = V(p.x, 0, p.z).applyEuler(rig.rotation); rig.position.set(-o.x, 0, 1.12 - o.z); rig.updateMatrixWorld(true); S.tableY = clamp(p.y - .9, .34, 1.02); layout(); }
function readHands(f) {
  const ref = renderer.xr.getReferenceSpace(), ses = f.session, vp = f.getViewerPose(ref); if (vp) { headL.m.fromArray(vp.transform.matrix); headL.p.setFromMatrixPosition(headL.m); const v = V(0, 0, -1).transformDirection(headL.m), up = V(0, 1, 0).transformDirection(headL.m), k = Math.abs(v.y) > .8 ? (v.y < 0 ? up : up.negate()) : v; headL.yaw = Math.atan2(-k.x, -k.z); if (S.seat && performance.now() > S.seat) { S.seat = 0; seat(vp); } }
  H.left.live = H.right.live = false; for (const s of ses.inputSources) { const h = H[s.handedness === 'left' ? 'left' : 'right'], p = s.targetRaySpace && f.getPose(s.targetRaySpace, ref), q = s.gripSpace && f.getPose(s.gripSpace, ref); h.src = s; if (h.bare !== !!s.hand) { h.bare = !!s.hand; S.aim = -1; } if (!p) continue; h.live = true; h.lm.fromArray(p.transform.matrix); h.lg.fromArray((q || p).transform.matrix); const g = s.gamepad, B = i => g && g.buttons[i] ? g.buttons[i] : { pressed: false, value: 0 };
    if (g && g.buttons.length > 1 && !s.hand) { h.trigger = B(0).value > (h.trigger ? .35 : .6) || B(0).pressed; h.grip = B(1).value > (h.grip ? .35 : .6) || B(1).pressed; h.click = B(3).pressed; h.a = B(4).pressed; h.b = B(5).pressed; h.sx = g.axes[2] ?? 0; h.sy = g.axes[3] ?? 0; } else { h.trigger = h.sel; h.grip = h.a = h.b = h.click = false; h.sx = h.sy = 0; } } for (const h of [H.left, H.right]) if (!h.live) { h.trigger = h.grip = h.a = h.b = h.click = false; h.sx = h.sy = 0; } placeHands();          // a hand that has gone holds nothing down
}
/** play space to world, again whenever the play space moves */
function placeHands() { const r = rig.matrixWorld; headM.multiplyMatrices(r, headL.m); eyeW.setFromMatrixPosition(headM); for (const n of ['left', 'right']) { const h = H[n]; h.m.multiplyMatrices(r, h.lm); h.g.multiplyMatrices(r, h.lg); h.o.setFromMatrixPosition(h.m); h.d.set(0, 0, -1).transformDirection(h.m); } }
function buzz(n, amp, ms) { const g = S.xr && H[n].src && H[n].src.gamepad, a = g && (g.hapticActuators && g.hapticActuators[0] || g.vibrationActuator); try { a && a.pulse && a.pulse(amp, ms); } catch { } }
const flip = new THREE.Matrix4().makeRotationY(Math.PI).setPosition(0, 0, .05), sc = new THREE.Matrix4(), ray = new THREE.Raycaster();
function place(m, h, n) { m.visible = h.live; const s = D.geo[n].userData.S; m.matrix.copy(h.m).multiply(flip); m.matrixWorldNeedsUpdate = true; }
const keep = () => { for (const n of ['left', 'right']) { const a = H[n], b = H0[n]; b.trigger = a.trigger; b.grip = a.grip; b.a = a.a; b.b = a.b; b.click = a.click; } };
/** the nearest panel the hand points at */
function panelRay(R, play) {
  let best = null; for (const n in P) { const { p, q } = P[n]; if (!q.visible || ['console', 'shop', 'score'].includes(n) && !play || n === 'score' && inFP() || n === 'console' && inFP() && !S.belt) continue; tmpM.copy(q.matrixWorld).invert(); const a = R.o.clone().applyMatrix4(tmpM), b = R.o.clone().add(R.d).applyMatrix4(tmpM).sub(a); if (b.z > -1e-4) continue; const t = -a.z / b.z, x = a.x + b.x * t, y = a.y + b.y * t, w = q.userData.w, h = w * p.H / p.W; if (t < 0 || Math.abs(x) > w / 2 || Math.abs(y) > h / 2) continue; if (!best || t < best.t) best = { t, n, x: (x / w + .5) * p.W, y: (.5 - y / h) * p.H }; } return best;
}
function vr(dt) {
  const R = H.right, L = H.left, R0 = H0.right, L0 = H0.left; place(sceptre, R, 'sceptre'); place(orb, L, 'orb_hand'); if (wrist.visible = S.state !== 'menu' && L.live) { wrist.position.copy(L.o).add(V(.02, .07, .03).transformDirection(L.m).multiplyScalar(.08)); wrist.lookAt(eyeW); }
  const tr = R.trigger && !R0.trigger; let hit = 4; const play = S.state === 'play', gp = board.toBoard(R.o, R.d), gw = gp && gp.clone().applyMatrix4(board.matrixWorld);
  let best = panelRay(R, play);
  if (best && gw && best.t > R.o.distanceTo(gw)) best = null; for (const n in P) if (!best || best.n !== n) P[n].p.point(-9, -9); uiHot = best ? best.n : '';
  if (best) { hit = best.t; if (P[best.n].p.point(best.x, best.y)) { sfx.ui('touch'); buzz('right', .12, 15); } if (tr && !twice(aimed(), .07)) P[best.n].p.press(); if (P[best.n].p.dirty) panelNow(best.n); } else if (gw) hit = R.o.distanceTo(gw); lastP = best ? null : gp; board.hover = !best && play && (gp || board.ground) ? board.pick(R.o, R.d, .55) : -1;
  beam.visible = R.live; dot.visible = R.live && hit < 4; beam.matrix.copy(R.m).multiply(sc.makeScale(1, 1, hit)); beam.matrix.setPosition(R.o.x + R.d.x * hit / 2, R.o.y + R.d.y * hit / 2, R.o.z + R.d.z * hit / 2); dot.matrix.makeTranslation(R.o.x + R.d.x * hit, R.o.y + R.d.y * hit, R.o.z + R.d.z * hit);
  if (play) {
    if (!best) pointer(dt, tr, R.trigger); if (L.trigger && !L0.trigger && lastP) { amove(); buzz('left', .3, 30); }
    for (const q of ['ra', 'rb', 'la', 'lb']) { const [n, k] = BUTTONS[q], job = SET.keys[q], i = slotOf(job, DASH[me().hero]), on = H[n][k], was = H0[n][k]; if (on && !was) { if (job === 'table') setView('fp'); else if (job !== 'self') press(job, n); } if (!on && was && i >= 0 && S.aim === i && !S.aimClick) { if (H[n].live) commitAim(); else S.aim = -1; } }
    if (L.click && !L0.click) { S.follow = true; sfx.ui('press'); } if (R.click && !R0.click) setView('fp');
  }
  const wide = Math.abs(R.sx) > Math.abs(R.sy); if (!wide && Math.abs(R.sy) > .25) board.zoom = clamp(board.zoom * Math.exp(-R.sy * dt * 1.5), .0112, .08); board.yaw -= steer(wide ? R.sx : 0, dt, R.sx); if (Math.hypot(L.sx, L.sy) > .2) { S.follow = false; pan(L.sx * dt * 1.1, L.sy * dt * 1.1); } grabbing();
  keep();
}
/** An enemy up close stands behind your belt. The trigger is for them, unless you really look down, your hand has come to rest on a button, and you are not in the middle of attacking */
function foeFirst(u, b, dt) {
  const z = P.console.p.over(b.x, b.y), on = z && z !== 'map:0', job = jobOf('rt'); S.rest = on && z === S.restOn ? S.rest + dt : 0; S.restOn = z; if (!u || !u.alive || job !== 'attack' && slotOf(job, 0) < 0 || on && headM.elements[9] > .45 && S.rest > .3 && !(S.time < S.fought)) return false;
  fps.aimHand = 'right'; const e = u.ps > 0 ? fps.sight(carry(u), u.rng + .45, .075).hit : fps.foe(u.rng); return !!e && e.team !== u.team && !e.isBuilding;
}
/** what a button is to do. A bare hand has nothing but its pinch, which is the trigger: if that would not attack on either hand, the right one does */
const jobOf = k => k === 'rt' && H.right.bare && SET.keys.lt !== 'attack' ? 'attack' : SET.keys[k];
let turnReady = true;
/** how far the right stick turns you in this picture, in radians, right is positive. Smooth, or in steps if that is what you set. side: where the stick really is, if x counts only now and then */
function steer(x, dt, side = x) { const m = Math.abs(x); if (SET.step) { if (Math.abs(side) < .3) turnReady = true; if (m < .6 || !turnReady) return 0; turnReady = false; buzz('right', .15, 15); return Math.sign(x) * SET.step * Math.PI / 180; } return m < .15 ? 0 : Math.sign(x) * Math.min(1, (m - .15) / .8) ** 1.4 * SET.turn * Math.PI / 180 * Math.min(dt, .05); }
/** a button of a controller goes down, or up again. job: what it is set to do, see settings.js */
function press(job, hand) { const u = me(), i = slotOf(job, DASH[u.hero]); if (i >= 0) beginAim(i, false, hand); else if (job === 'cancel') { if (S.aim >= 0) { S.aim = -1; sfx.ui('denied', -5); } } else if (job === 'table') setView('table'); else if (job === 'self') { if (u.alive) fadeTo(() => { fps.third = !fps.third; fps.backV = +fps.third; }); } else if (job === 'shop' || job === 'recall') ui(job); }
const release = (job, hand) => { const i = slotOf(job, DASH[me().hero]); if (i >= 0 && S.aim === i && !S.aimClick && S.aimHand === hand) commitAim(); };
/** Inside your hero. The right hand fights, the left hand walks; either one can aim. */
function vrFP(dt) {
  const a = S.state !== 'pause' || S.set ? steer(H.right.sx, dt) : 0; if (a) { fps.turnBy(-a); if (hud.userData.yaw !== undefined) hud.userData.yaw = wrap(hud.userData.yaw - a); if (/menu|pause/.test(S.state)) belt(0); }          // the belt and the panels turn along with you, also while the match waits and you try out the settings
  const R = H.right, R0 = H0.right, tr = R.trigger && !R0.trigger, play = S.state === 'play', u = me(); S.belt = headM.elements[9] > (S.belt ? .26 : .36); if (S.aim >= 0 && !H[S.aimHand].live) S.aim = -1; let best = S.aim >= 0 || S.firing && R.trigger && jobOf('rt') === 'attack' ? null : panelRay(R, play); if (best && best.n === 'console' && /^(map:.*)?$/.test(P.console.p.over(best.x, best.y))) best = null;          // the belt takes the trigger for itself on a button, nowhere else
  if (!best || best.n !== 'console') S.restOn = ''; else if (foeFirst(u, best, dt)) best = null; S.hotT = best ? S.hotT + dt : 0; if (best && best.n === 'console' && S.hotT < .07) best = null; for (const n in P) if (!best || best.n !== n) P[n].p.point(-9, -9); uiHot = best ? best.n : '';
  if (best) { if (P[best.n].p.point(best.x, best.y)) { sfx.ui('touch'); buzz('right', .12, 15); } if (tr && !twice(aimed(), .07)) { S.trig = 0; P[best.n].p.press(); } if (P[best.n].p.dirty) panelNow(best.n); } const hit = best ? best.t : 3, line = best || !play; beam.visible = R.live && line; dot.visible = R.live && !!best; beam.matrix.copy(R.m).multiply(sc.makeScale(1, 1, hit)); beam.matrix.setPosition(R.o.x + R.d.x * hit / 2, R.o.y + R.d.y * hit / 2, R.o.z + R.d.z * hit / 2); dot.matrix.makeTranslation(R.o.x + R.d.x * hit, R.o.y + R.d.y * hit, R.o.z + R.d.z * hit);
  if (play && u && S.state === 'play') {
    let fire = false; for (const k in BUTTONS) {
      const [n, f] = BUTTONS[k], job = jobOf(k), on = H[n][f], was = H0[n][f]; if (k === 'rt' && best) continue;          // the right trigger also presses what it points at, and lets go what you picked on the belt, whatever else it is set to do
      if (on && !was && S.aim >= 0 && S.aimClick && (k === 'rt' || job === 'attack')) { commitAim(); continue; }
      if (job !== 'attack') { if (on && !was) press(job, n); else if (!on && was) release(job, n); continue; }
      if (on && !was) pull(); fire ||= on && (!was || S.firing);
    } S.firing = fire; if (fire) S.fought = S.time + u.attackTime() + .3;
  } else S.firing = false;
  if (play && fps.third && !buttonOf('self')) fps.third = false;          // no button would lead back into your hero any more
  keep();
}
function panelNow(n) { const k = P[n].p.key; if (P[n].p.update(k)) P[n].t.needsUpdate = true; }
const rot = (x, y, a) => ({ x: x * Math.cos(a) - y * Math.sin(a), y: x * Math.sin(a) + y * Math.cos(a) });
function pan(x, y) { const v = rot(x, y, board.yaw); board.focus.x = clamp(board.focus.x + v.x / board.zoom, -60, 60); board.focus.y = clamp(board.focus.y + v.y / board.zoom, -60, 60); }
function grabbing() {
  const L = H.left, R = H.right, mode = +L.grip + 2 * +R.grip; if (!mode) { grab = null; return; } const l = { x: L.o.x, y: L.o.z }, r = { x: R.o.x, y: R.o.z }, d = L.o.distanceTo(R.o); if (!grab || grab.mode !== mode) { grab = { mode, l, r, d }; buzz(R.grip ? 'right' : 'left', .4, 30); return; } S.follow = false;
  if (mode === 3) { const c = board.centre, m0 = { x: (grab.l.x + grab.r.x) / 2 - c.x, y: (grab.l.y + grab.r.y) / 2 - c.z }, m1 = { x: (l.x + r.x) / 2 - c.x, y: (l.y + r.y) / 2 - c.z }, h = rot(m0.x, m0.y, board.yaw), hx = board.focus.x + h.x / board.zoom, hy = board.focus.y + h.y / board.zoom; if (!board.ground) board.zoom = clamp(board.zoom * d / Math.max(.05, grab.d), .0112, .08); const a0 = Math.atan2(grab.r.y - grab.l.y, grab.r.x - grab.l.x), a1 = Math.atan2(r.y - l.y, r.x - l.x); if (Math.hypot(r.x - l.x, r.y - l.y) > .12) { let q = a1 - a0; if (q > Math.PI) q -= 2 * Math.PI; if (q < -Math.PI) q += 2 * Math.PI; board.yaw -= q; } const k = rot(m1.x, m1.y, board.yaw); board.focus.x = clamp(hx - k.x / board.zoom, -60, 60); board.focus.y = clamp(hy - k.y / board.zoom, -60, 60); } else { const a = L.grip ? [grab.l, l] : [grab.r, r]; pan(a[0].x - a[1].x, a[0].y - a[1].y); } grab.l = l; grab.r = r; grab.d = d;
}

// ---------------------------------------------------------------- orders, shared by every control scheme
const unit = id => id < 0 ? null : S.sim.byId(id), foe = id => { const t = unit(id); return !!t && t.team !== 0 && !t.isBuilding; };
function pointer(dt, down, held) {
  if (S.aim >= 0) { if (down) { if (S.aimClick) commitAim(); else { S.aim = -1; sfx.ui('denied', -4); } drag = null; } return; }
  if (down) { const u = unit(board.hover); if (u && (u.team !== 0 || u.isCreep && u.hpf < .5)) { if (u.invuln) { say('Destroy the tower in front of it first', C.dust); sfx.ui('denied'); return; } S.cmds.push(['attack', u.id]); sfx.ui('press'); buzz('right', .5, 40); drag = null; const p = board.pos.get(u.id); p && board.mark(p, 1.7, .4, 4, [1, .3, .2]); } else if (lastP) { move(lastP); sfx.ui('press', -5); buzz('right', .25, 25); drag = lastP.clone(); dragT = 0; } }
  else if (held && drag && lastP) { dragT += dt; if (dragT > .22 && lastP.distanceTo(drag) > 1) { dragT = 0; drag = lastP.clone(); move(lastP); } } else if (!held) drag = null;
}
function move(p) { S.learnt.move = 1; S.cmds.push(['move', p.x, p.z]); board.mark(p, 1.3, .45, 4, [.4, 1, .6]); }
function amove() { S.cmds.push(['amove', lastP.x, lastP.z]); board.mark(lastP, 1.3, .45, 4, [1, .5, .2]); }
function refuse(s) { say(s, C.dust, 1.6); sfx.ui('denied'); buzz('right', .6, 60); }
/** may this power be raised now? Counts what has been asked for since the last tick as well */
const canLearn = (u, i) => { const q = S.cmds.filter(c => c[0] === 'rank'); return u.points > q.length && u.ranks[i] + q.filter(c => c[1] === i).length < rankCap(i, u.level); };
function learn(i, hand = 'right') { const u = me(); if (S.state !== 'play' || !u || !canLearn(u, i)) { sfx.ui('denied'); return; } const n = u.ranks[i] + 1; S.cmds.push(['rank', i]); buzz(hand, .5, 60); say(HEROES[u.hero].ab[i].name + (n > 1 ? ', level ' + n : ' learned'), C.aqua, 1.8); }
/** A power's button. After a level-up the first one pressed picks that power, like in Dota. In the very moment of the level-up a press still casts, because that is what you meant */
function beginAim(i, click, hand = 'right') {
  const u = me(); if (S.state !== 'play' || !u) return; const a = HEROES[u.hero].ab[i]; if (canLearn(u, i) && (!u.ranks[i] || !click && S.time > S.fresh)) { learn(i, hand); return; } if (!u.alive) return; if (u.ranks[i] === 0) { refuse(i === 3 && u.level < 6 ? 'Learned at level 6' : 'Not learned yet'); return; } if (a.aim === AIM.PASSIVE) { say(a.name + ' is always on', C.dust, 1.6); return; } if (u.hush > 0) { refuse(HUSH); return; } if (u.cds[i] > .05) { refuse(`${a.name} is ready in ${Math.ceil(u.cds[i])}`); return; } if (u.mp < a.mana[u.ranks[i] - 1]) { refuse('Not enough mana'); return; }
  if (a.aim === AIM.SELF) { S.learnt.cast = 1; S.cmds.push(['cast', i, 0, 0, -1]); buzz(hand, .7, 60); return; } if (S.aim === i && click) { S.aim = -1; return; } S.aim = i; S.aimHand = hand; S.aimClick = click; buzz(hand, .25, 20);
}
function commitAim() {
  const i = S.aim, u = me(), a = HEROES[u.hero].ab[i]; if (i === 3) S.castHand = S.aimHand; /* only Claudia's light asks which hand it came from, and it begins a moment after its button */ if (inFP()) { const q = computeAim(i, false); S.aim = -1; fps.arc.visible = false; if (!q) { refuse(a.aim === AIM.ENEMY && fps.far ? 'Too far away' : 'Point at an enemy'); return; } S.learnt.cast = 1; if (i === DASH[u.hero]) S.learnt.dash = 1; const to = q.to || q; S.cmds.push(['cast', i, to.x, to.y, q.id]); buzz(S.aimHand, .7, 50); return; }
  S.aim = -1; if (a.aim === AIM.ENEMY && !foe(board.hover)) { refuse('Point at an enemy'); return; } S.learnt.cast = 1; S.cmds.push(['cast', i, aimP.x, aimP.z, board.hover]); buzz(i < 2 ? 'right' : 'left', .7, 50);
}
function aiming() { board.aim = null; if (lastP) aimP.copy(lastP); const u = S.sim.player; if (S.state !== 'play' || !u) return; if (S.aim < 0) { if (lastP && S.xr) board.aim = { move: lastP }; return; } if (!u.alive) { S.aim = -1; return; } const a = HEROES[u.hero].ab[S.aim], t = board.hover >= 0 && board.pos.get(board.hover); if (t && a.aim >= AIM.ENEMY) aimP.copy(t); board.aim = { slot: S.aim, hero: u.hero, p: aimP, ok: a.aim !== AIM.ENEMY || foe(board.hover) }; }

const isBlink = (h, i) => h === 5 && i === 1 || (h === 2 || h === 10) && i === 2, isHop = (h, i) => isBlink(h, i) || h === 7 && i === 2;          // both are aimed with the arc. Only a blink hides the way there
/** what letting go right now would do: { x, y, id, t } on the board, or null when there is nobody to hit */
function computeAim(i, show) {
  const u = me(), a = HEROES[u.hero].ab[i]; fps.aimHand = S.aimHand; fps.arc.visible = false; if (a.aim === AIM.DIR && !isHop(u.hero, i)) { const { d } = fps.ray(), t = fps.seek(a.range, S.xr ? .10 : .055), l = Math.hypot(d.x, d.z) || 1; if (t && t.kind === K.HERO) return { x: t.x + (t.vx || 0) * .18, y: t.y + (t.vy || 0) * .18, id: t.id, far: a.range, t }; return { x: u.x + d.x / l * a.range, y: u.y + d.z / l * a.range, id: -1 }; }
  if (a.aim === AIM.DIR || a.aim === AIM.POINT) { const q = fps.lob(a.range, show, a.aim === AIM.DIR); return { x: q.x, y: q.y, id: -1, p: q.p, blink: a.aim === AIM.DIR, to: q.to }; } const ally = a.aim === AIM.ALLY, t = fps.seek(a.range, S.xr ? .20 : coarse() ? .26 : .16, ally, true) || (ally ? u : null); return t && { x: t.x, y: t.y, id: t.id, t };
}
function aimFP(dt) {
  const u = me(); board.aim = null; board.hover = -1; fps.arc.visible = false; if (!u) { fps.unmark(); return; } const ex = field.extra = [], xr = S.xr, thr = u.ps > 0; $('cross').className = ''; if (S.state !== 'play' || !u.alive) { S.aim = -1; fps.target = fps.aimAt = fps.on = null; S.firing = false; fps.unmark(); return; }
  fps.aimHand = 'right'; let at = null; const body = e => { const a = field.live.get(e.id), x = a ? a.x : e.x * U, z = a ? a.z : e.y * U; return V(x, field.hAt(x / U, z / U) * U + Math.min(2.4, tall(e) * .58), z); }, from = n => { const h = H[n].live ? H[n] : H.right; return h.o.clone().addScaledVector(h.d, .07); };
  if (!(xr && (uiHot && !(uiHot === 'console' && (S.firing || S.time < S.trig)) || !H.right.live))) { if (thr) at = fps.sight(carry(u), u.rng + .45, xr ? .075 : coarse() ? .17 : .06); else { const e = fps.foe(u.rng); at = { p: e ? body(e) : fps.ahead(u.rng), n: e ? e.team === u.team ? 'ally' : 'foe' : fps.far ? 'far' : 'open', t: e, hit: e }; } } fps.aimAt = at; fps.on = at && at.hit; S.awayT = at && at.n === 'wall' && !at.hit.invuln ? (S.awayT || 0) + dt : 0; if (at) { at.o = fps.muzzle(at.p); at.x = u.x; at.y = u.y; }
  const t = fps.target = at && at.t; if (t) board.hover = t.id; if (at) $('cross').className = { foe: 'on', ally: 'ally', far: 'far', wall: 'wall' }[at.n] || ''; if (xr && at && (thr || t) && (S.aim < 0 || leftAims())) fps.mark.show(from('right'), at.p, at.n, u.cd > 0 ? 1 - u.cd / u.attackTime() : 1, eyeW, dt); else fps.mark.hide(); if (xr && thr && t && t !== fps.felt) buzz('right', .08, 12); fps.felt = t;
  if (S.aim < 0) { fps.mark2.hide(); return; }
  const q = computeAim(S.aim, true), a = HEROES[u.hero].ab[S.aim]; $('cross').className = q ? 'aim' : 'no'; if (q && q.t) board.hover = q.t.id; board.aim = { slot: q && q.blink ? undefined : S.aim, hero: u.hero, p: q ? V(q.x, board.hAt(q.x, q.y), q.y) : V(u.x, 0, u.y), ok: !!q }; const line = xr && a.aim !== AIM.POINT && !(q && q.blink), left = S.aimHand === 'left'; if (!line || !left) fps.mark2.hide(); if (line) (left ? fps.mark2 : fps.mark).show(from(S.aimHand), q && q.t ? body(q.t) : fps.sight(a.range, 0, 0).p, q ? 'cast' : 'far', 1, eyeW, dt);
  if (q && q.blink) { const g = fps.ghostOf(HEROES[u.hero].key); g.x = q.p.x; g.y = q.p.y; g.z = q.p.z; g.yaw = fps.body; g.fade = .42 + .05 * Math.sin(S.time * 5); ex.push(g); const c = HEROES[u.hero].color; board.decal(q.x, board.hAt(q.x, q.y), q.y, q.to ? a.r : 1.5, [c[0], c[1], c[2], .95], 5, 0, .08); fps.landing = { x: q.x, y: q.y, c }; } else fps.landing = null;
}

// ---------------------------------------------------------------- mouse, touch, keyboard
const touches = new Map(); let pinch = null, held = false, panning = null, locked = false, expectFree = 0;
const grabMouse = () => { const e = $('stage'); if (locked || !e.requestPointerLock) return; try { const p = e.requestPointerLock(); p && p.catch && p.catch(() => 0); } catch { } }, freeMouse = () => { if (locked) { expectFree = performance.now() + 400; document.exitPointerLock(); } };
function flatRay(x, y) { const n = new THREE.Vector2(x / innerWidth * 2 - 1, 1 - y / innerHeight * 2); ray.setFromCamera(n, cam); return ray.ray; }
function flatPoint(x, y) { uiHot = ''; for (const n of ['over', 'shop', 'mini', 'console']) { const p = P[n].p; if (!p.visible) continue; const r = p.c.getBoundingClientRect(), s = p.W / r.width, a = (x - r.left) * s, b = p.snap(a, (y - r.top) * s, coarse() && /over|mini/.test(n) ? 12 * s : 0); if (!uiHot && a >= 0 && b >= 0 && a <= p.W && b <= p.H) { uiHot = n; if (p.point(a, b)) sfx.ui('touch'); } else p.point(-9, -9); if (p.dirty) p.update(p.key); } const { origin: o, direction: d } = flatRay(x, y); lastP = uiHot ? null : board.toBoard(o, d); board.hover = !uiHot && S.state === 'play' ? board.pick(o, d, .4) : -1; }
function controls() {
  const el = $('stage'), fpLive = () => inFP() && S.state === 'play'; el.addEventListener('contextmenu', e => e.preventDefault());
  document.addEventListener('pointerlockchange', () => { locked = document.pointerLockElement === el; if (!locked) { fps.keys = {}; S.firing = false; if (performance.now() > expectFree && fpLive() && !P.shop.p.visible) pause(true); } });
  el.addEventListener('click', () => { if (S.ask) settings(true); }); const down = e => {
    S.ask = false; if (S.xr || S.state === 'load') return; sfx.start(); if (locked) { if (S.aim >= 0 && (e.button !== 0 || S.aimClick)) { if (e.button === 0) commitAim(); else S.aim = -1; return; } if (e.button === 0) { S.firing = true; pull(); } if (e.button === 2) { const k = DASH[me().hero]; if (k >= 0) beginAim(k, false); } return; }
    if (inFP()) { flatPoint(e.clientX, e.clientY); if (uiHot) { if (e.button === 0) { P[uiHot].p.press(); P[uiHot].p.update(P[uiHot].p.key); } return; } if (S.state !== 'play') return; if (P.shop.p.visible) { ui('shop'); return; } if (e.pointerType === 'mouse') { grabMouse(); return; } thumb(e, true); return; }
    el.setPointerCapture?.(e.pointerId); if (e.pointerType === 'touch') { touches.set(e.pointerId, { x: e.clientX, y: e.clientY }); if (touches.size === 2) { const [a, b] = [...touches.values()]; pinch = { d: Math.hypot(a.x - b.x, a.y - b.y), x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 }; held = false; drag = null; return; } } flatPoint(e.clientX, e.clientY); if (e.button === 1) { panning = { x: e.clientX, y: e.clientY }; return; } if (uiHot) { if (e.button === 0) { P[uiHot].p.press(); P[uiHot].p.update(P[uiHot].p.key); } return; } if (S.state !== 'play') return; if (e.button === 2 && S.aim >= 0) { S.aim = -1; return; } if (S.aim >= 0 && e.button === 0) { S.aimClick = true; } held = true; pointer(0, true, true);
  }; el.addEventListener('pointerdown', down);
  el.addEventListener('pointermove', e => {
    if (S.xr || S.state === 'load') return; if (locked) { if (e.button >= 0) (e.buttons & [1, 4, 2][e.button] ? down : up)(e); const k = .0021; if (Math.abs(e.movementX) < 400) fps.turn(e.movementX * k, e.movementY * k); return; } if (inFP()) { if (e.pointerType === 'touch' && S.state === 'play' && !P.shop.p.visible) thumb(e); else flatPoint(e.clientX, e.clientY); return; }
    if (e.pointerType === 'touch' && touches.has(e.pointerId)) { touches.set(e.pointerId, { x: e.clientX, y: e.clientY }); if (pinch && touches.size === 2) { const [a, b] = [...touches.values()], d = Math.hypot(a.x - b.x, a.y - b.y), x = (a.x + b.x) / 2, y = (a.y + b.y) / 2; board.zoom = clamp(board.zoom * d / pinch.d, .0112, .08); S.follow = false; pan((pinch.x - x) * .0022, (pinch.y - y) * .0022); pinch = { d, x, y }; return; } } if (panning) { S.follow = false; pan((panning.x - e.clientX) * .0016, (panning.y - e.clientY) * .0016); panning = { x: e.clientX, y: e.clientY }; } flatPoint(e.clientX, e.clientY); if (held && S.state === 'play') pointer(.03, false, true);
  });
  const up = e => { if (inFP()) { if (e.pointerType === 'touch') thumb(e, false); else if (e.button === 0) S.firing = false; else if (e.button === 2 && S.aim >= 0 && !S.aimClick) commitAim(); return; } touches.delete(e.pointerId); if (touches.size < 2) pinch = null; if (e.button === 1) panning = null; held = false; drag = null; }; el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up);
  el.addEventListener('wheel', e => { e.preventDefault(); if (inFP()) { if (S.state === 'play' && Math.abs(e.deltaY) > 20) fps.third = e.deltaY > 0; } else board.zoom = clamp(board.zoom * Math.exp(-e.deltaY * .0012), .0112, .08); }, { passive: false });
  const slot = (c, f) => { const q = f ? ['KeyQ', 'KeyE', 'KeyR', 'KeyF'].indexOf(c) : ['KeyQ', 'KeyW', 'KeyE', 'KeyR'].indexOf(c); return q >= 0 ? q : /^Digit[1-4]$/.test(c) ? +c[5] - 1 : -1; };
  addEventListener('keydown', e => {
    if (S.set && !S.xr) return; if (e.repeat && (inFP() || !/^Key[AS]$/.test(e.code)) || S.xr || S.state === 'load' || /input|select|textarea/i.test(e.target.tagName) && S.state === 'menu') { if (S.state === 'play' && /^(Space|Tab|Arrow)/.test(e.code)) e.preventDefault(); return; } const c = e.code, f = inFP(), play = S.state === 'play'; if (c === 'Escape') { if (P.shop.p.visible) ui('shop'); else { freeMouse(); pause(play); } return; } if (!play) return; const i = slot(c, f); if (/^(Space|Tab|Arrow)/.test(c)) e.preventDefault(); if (e.ctrlKey || e.metaKey) { if (i >= 0) { e.preventDefault(); ui('rank', i); } return; }
    if (i >= 0) { if (e.shiftKey || e.altKey) ui('rank', i); else beginAim(i, false); return; } if (c === 'KeyB') ui('shop'); else if (c === 'KeyH') ui('recall'); else if (c === 'KeyM' || c === 'Tab') setView(f ? 'table' : 'fp'); else if (f) { fps.keys[c] = true; if (c === 'KeyV') fps.third = !fps.third; if (c === 'Space') { const k = DASH[me().hero]; if (k >= 0) beginAim(k, false); } } else if (c === 'Space') S.follow = true; else if (c === 'KeyV') setView('fp'); else if (c === 'KeyA' && lastP) amove(); else if (c === 'KeyS') S.cmds.push(['stop']);
  });
  addEventListener('keyup', e => { const f = inFP(); fps.keys[e.code] = false; if (S.state !== 'play' || S.aim < 0 || S.aimClick) return; const i = slot(e.code, f); if (i >= 0 && S.aim === i || f && e.code === 'Space' && S.aim === DASH[me().hero]) commitAim(); });
  addEventListener('blur', () => { fps.keys = {}; S.firing = false; }); document.addEventListener('visibilitychange', () => { if (document.hidden && !S.xr) pause(true); }); addEventListener('resize', resize); pad();
}
/** two thumbs: the left half of the glass walks, the right half looks */
const th = { walk: -1, look: -1, x: 0, y: 0, lx: 0, ly: 0 };
function thumb(e, down) {
  const id = e.pointerId, k = $('stick'); if (down === true) { if (e.clientX < innerWidth * .42 && th.walk < 0) { th.walk = id; th.x = e.clientX; th.y = e.clientY; k.hidden = false; k.style.transform = `translate(${e.clientX - 60}px,${e.clientY - 60}px)`; k.firstElementChild.style.transform = ''; } else if (th.look < 0) { th.look = id; th.lx = e.clientX; th.ly = e.clientY; } return; }
  if (down === false) { if (id === th.walk) { th.walk = -1; fps.stick.x = fps.stick.y = 0; k.hidden = true; } if (id === th.look) th.look = -1; return; }
  if (id === th.walk) { let x = (e.clientX - th.x) / 52, y = (e.clientY - th.y) / 52; const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; } fps.stick.x = x; fps.stick.y = y; k.firstElementChild.style.transform = `translate(${x * 40}px,${y * 40}px)`; } else if (id === th.look) { fps.turn((e.clientX - th.lx) * .0056, (e.clientY - th.ly) * .0056); th.lx = e.clientX; th.ly = e.clientY; }
}
function pad() {
  const host = $('pad'), mk = (cls, on, off) => { const b = document.createElement('button'); b.type = 'button'; b.className = cls; let lx = 0, ly = 0; b.addEventListener('pointerdown', e => { e.preventDefault(); b.setPointerCapture(e.pointerId); lx = e.clientX; ly = e.clientY; on(); }); b.addEventListener('pointermove', e => { if (b.hasPointerCapture(e.pointerId)) { fps.turn((e.clientX - lx) * .0056, (e.clientY - ly) * .0056); lx = e.clientX; ly = e.clientY; } }); const u = e => { e.preventDefault(); off(e.type === 'pointercancel'); }; b.addEventListener('pointerup', u); b.addEventListener('pointercancel', u); b.addEventListener('contextmenu', e => e.preventDefault()); host.append(b); return b; };
  const a = mk('hit', () => { S.firing = true; pull(); }, () => { S.firing = false; }); a.setAttribute('aria-label', 'Attack'); a.append(document.createElement('i')); pad.b = [0, 1, 2, 3].map(i => { const b = mk('sk s' + i, () => beginAim(i, false), c => { if (S.aim === i) { if (c) S.aim = -1; else commitAim(); } }); b.append(document.createElement('i'), document.createElement('span')); return b; });
}
const LOOK = `url("data:image/svg+xml,${encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="-1.6 -1.6 3.2 3.2">${EYE.map(([d, c]) => `<path d="${d}" fill="${c}"/>`).join('')}</svg>`)}") center/contain no-repeat`;
function padSync(u) { pad.b.forEach((b, i) => { const n = ICON(u.hero, i), a = HEROES[u.hero].ab[i], cd = u.cds[i], up = canLearn(u, i), shut = u.hush > 0 && a.aim !== AIM.PASSIVE, w = i === 1 ? veiled(S.sim, u) : null, v = w > 0 && w < 1 ? Math.round(w * 20) / 20 : w, k = [shut, v, n, cd > 0 ? Math.ceil(cd) : '', u.ranks[i], u.mp >= (a.mana[Math.max(0, u.ranks[i] - 1)] || 0), up].join(); if (b.k === k) return; b.k = k; b.setAttribute('aria-label', a.name); b.firstChild.style.backgroundPosition = iconPos(n); const off = !up && (!u.ranks[i] || cd > 0 || u.mp < a.mana[Math.max(0, u.ranks[i] - 1)] || shut || v < 0); b.style.boxShadow = v === 1 ? '0 0 0 3px ' + C.dusk : ''; b.lastChild.style.background = up || v === null || v === 1 ? '' : v < 0 ? LOOK : `conic-gradient(#0000 ${v * 100}%, #05050fb0 0)`; b.classList.toggle('off', off); b.lastChild.textContent = up ? '+' : u.ranks[i] && cd > 0 ? Math.ceil(cd) : ''; }); }
function resize() {
  if (S.xr || renderer.xr.isPresenting) return; renderer.setSize(innerWidth, innerHeight, false); if (!board) return; flatCam(); const w = innerWidth, h = innerHeight, touch = coarse() && inFP(), put = (n, x, y, s) => { const c = P[n].p.c; c.style.width = P[n].p.W * s + 'px'; c.style.transform = `translate(${x}px,${y}px)`; }, k = Math.min(w / 1500, h / 960), ck = Math.min(k * (k < 1 ? 1 : .86), .9) * (inFP() ? .66 : 1), mk = Math.min(w / 836, h * .42 / 330), sk = Math.min(w * .96 / 1200, Math.max(k * .66, .36)), shk = Math.min(w * .96 / 1000, h * .9 / 880, Math.max(.7 * k, .42)), ok = Math.min(w * .96 / 1200, h * .94 / 800, 1);
  put('console', (w - 1400 * ck) / 2, h - 306 * ck, ck); if (touch) { const q = Math.min(.42, w * .46 / 820); put('mini', 8, 8, q); put('score', w - 1200 * sk - 8, 8, sk); if (w < 700) put('score', 8, 16 + 330 * q, w / 1220); } else { put('mini', (w - 820 * mk) / 2, h - 336 * mk, mk); put('score', (w - 1200 * sk) / 2, 8, sk); } put('shop', touch ? (w - 1000 * shk) / 2 : Math.min(16, (w - 1000 * shk) / 2), Math.max(8, (h - 880 * shk) * .4), shk); put('over', (w - 1200 * ok) / 2, (h - 800 * ok) / 2, ok); $('bar').style.top = !coarse() || touch && w < 700 ? '' : 12 + 190 * sk + 'px'; setPanes();
}

// ---------------------------------------------------------------- the page
const iconPos = n => `${n % 8 / 7 * 100}% ${(n >> 3) / (ICON_ROWS - 1) * 100}%`;
function note(s) { const n = $('note'); n.textContent = s; n.hidden = !s; }
function menuSync() { document.querySelectorAll('[name=hero]').forEach(i => i.checked = +i.value === S.hero); document.querySelectorAll('[name=diff]').forEach(i => i.checked = +i.value === S.diff); const h = HEROES[S.hero]; $('blurb').textContent = h.blurb; $('skills').replaceChildren(...h.ab.map((a, i) => { const l = document.createElement('li'), c = document.createElement('i'), n = ICON(S.hero, i); c.style.backgroundPosition = iconPos(n); const b = document.createElement('b'), s = document.createElement('span'); b.textContent = a.name; s.textContent = a.desc; l.append(c, b, s); return l; })); $('play').textContent = 'Play as ' + h.name; const m = document.querySelector('#keys .mouse'), t = m.dataset.t ||= m.textContent, k = DASH[S.hero]; m.textContent = t.replace('Space blinks. ', k < 0 ? '' : `Space for ${h.ab[k].name}. `); }
function menu() {
  $('heroes').replaceChildren(...HEROES.map((h, i) => { const l = document.createElement('label'), r = document.createElement('input'), f = document.createElement('i'), b = document.createElement('b'), s = document.createElement('span'); r.type = 'radio'; r.name = 'hero'; r.value = i; r.id = 'hero-' + h.key; f.style.backgroundPosition = `${i % 4 / 3 * 100}% ${(i >> 2) / (Math.ceil(HEROES.length / 4) - 1) * 100}%`; b.textContent = h.name; s.textContent = h.role.split(' · ')[0]; r.onchange = () => ui('hero', i); l.append(r, f, b, s); return l; })); document.querySelectorAll('[name=diff]').forEach(i => i.onchange = () => ui('diff', +i.value)); $('play').onclick = () => { sfx.start(); sfx.ui('press'); newMatch(false); resize(); }; for (const b of document.querySelectorAll('.vr')) b.onclick = enterVR; for (const b of document.querySelectorAll('.opts')) b.onclick = () => { sfx.start(); sfx.ui('press'); settings(true); }; const mu = $('mute'), t = () => { mu.textContent = sfx.muted ? 'Sound off' : 'Sound on'; mu.setAttribute('aria-pressed', !sfx.muted); }; mu.onclick = () => { sfx.start(); sfx.mute(!sfx.muted); t(); }; t(); menuSync();
  const ok = v => { document.body.classList.toggle('has-vr', v); if (!v) { $('novr').hidden = false; if (window.FLAT_ONLY) $('novr').textContent = 'This is the flat-screen preview. VR comes with the website version.'; } }; navigator.xr && !window.FLAT_ONLY ? navigator.xr.isSessionSupported('immersive-vr').then(ok, () => ok(false)) : ok(false);
}
/** The settings on a flat screen: the panel of the headset again, made of what the browser has for it, so that keys, a mouse and a small phone all work */
function settingsPage(on) {
  const d = $('set'); if (!on) { d.close(); return; } const el = (t, p, ...c) => { const e = Object.assign(document.createElement(t), p); e.append(...c); return e; }, seg = (id, all, small) => $(id).replaceChildren(...all.map(([v, s]) => el('label', {}, el('input', { type: 'radio', name: id, id: id + v, value: v, onchange: () => ui(id, v) }), s, ...(small ? [el('small', {}, String(v))] : []))));
  seg('turn', TURNS); seg('speed', SPEEDS, true); $('jobs').replaceChildren(...['left', 'right'].flatMap(h => Object.keys(BUTTONS).filter(k => BUTTONS[k][0] === h)).map(k => el('label', {}, el('b', {}, BUTTONS[k][2]), el('select', { id: 'job-' + k, onchange: e => { P.set.p.at = k; ui('job', e.target.value); } }, ...Object.keys(ACTIONS).map(j => el('option', { value: j }, says(j, S.hero)))))));
  $('whose').textContent = HEROES[S.hero].name + (DASH[S.hero] < 0 ? ', who cannot dash' : ''); $('usual').onclick = () => ui('usual'); $('setx').onclick = () => ui('set', 0); d.onclose = () => { if (!S.xr) settings(false); }; settingsSync(); d.showModal(); d.scrollTop = 0;
}
function settingsSync() { for (const [n, v] of [['turn', SET.step], ['speed', SET.turn]]) document.querySelectorAll(`#set [name=${n}]`).forEach(i => i.checked = +i.value === v); $('fast').hidden = !!SET.step; $('flick').hidden = !SET.step; $('flick').textContent = `Each flick of the stick turns you ${SET.step}°`; for (const k in BUTTONS) $('job-' + k).value = SET.keys[k]; $('unarmed').hidden = !!buttonOf('attack'); }
const hook = {
  moved(yaw = OUT()) { if (inFP()) { fade = 1; fadeGo = 0; fadeDo = null; veil.visible = true; veil.material.opacity = 1; fps.enter(yaw); hud.userData.yaw = undefined; } },
  /** somebody reels you in. In a headset it stays dark for that long: nobody else may move your eyes */
  dragged(s) { if (S.xr && inFP() && fps.inside) { dark = s; fadeDo || (fade = 1, fadeGo = 0, veil.visible = true, veil.material.opacity = 1); } }, still(id, s) { const a = inFP() && field.live.get(id); if (a) field.still(a, s); },
  /** how steeply the hand points that a beam pours from, in paces for each pace along the ground */
  slope() { fps.aimHand = S.castHand; const { d } = fps.ray(); return clamp(d.y / Math.max(.3, Math.hypot(d.x, d.z)), -.4, .4); },
  own(x, y) { const u = me(); return !!u && inFP() && fps.inside && Math.hypot(u.x - x, u.y - y) < .3; }, tip(x, y) { return hook.own(x, y) && fps.actor && u_alive() ? fps.actor.tip(V()).multiplyScalar(1 / U) : null; }, hueAt(x, y) { const h = S.sim.heroes.find(h => Math.hypot(h.x - x, h.y - y) < .3) || S.sim.heroes.find(h => h.castt < 0 && h.cn && Math.hypot(h.px - x, h.py - y) < 13); return h ? h.hero : 5; }, held() { return fps.actor ? fps.actor.held : 1; }, /** the hand that struck last */ blow() { return fps.blowHand(); } };
const u_alive = () => me() && me().alive;
async function boot() {
  let stop = false; try {
    let top = 0; const bar = window.loadBar = k => { if (stop) return; top = Math.max(top, k); $('fill').style.transform = `scaleX(${top})`; $('pct').textContent = Math.round(top * 100) + '%'; }; D = await load(renderer, bar, get => loadField(renderer, get)); $('pct').textContent = 'Raising the towers'; await new Promise(r => setTimeout(r, 30)); field = new Field(D.extra, renderer, D.detail); field.extra = []; scene.add(field.root); board = new Board(D); scene.add(board); room(); panes();
    fps = new FirstPerson({ S, H, rig, cam, field, scene, headL, placeHands, fade: fadeTo, foot: u => { const p = V(u.x * U, 0, u.y * U), y = field.hAt(u.x, u.y); p.y = y * U; sfx.foot(p, vfx.ground(u.x, u.y)); const w = field.wet(u.x, u.y); if (w > .05) board.burst(V(u.x, y + w, u.y), 4, 2.2, .35, .22, [.6, .8, .85], 9); }, ouch: k => { const a = clamp(.2 + k * 4, .2, 1); buzz('right', a, 70); buzz('left', a, 70); } });
    board.spells.tip = hook.tip; board.spells.slope = hook.slope; vfx = makeVfx({ board, S, say, tell, buzz, sfx, refuse, hook }); controls(); menu(); S.state = 'menu'; newMatch(true); resize(); stop = true; $('load').remove(); try { sessionStorage.removeItem('tries'); } catch { } renderer.setAnimationLoop(frame); sfx.fill(); if (query.has('dev')) Object.assign(window, { W: { S, SET, P, H, board, field, fps, sfx, renderer, scene, cam, rig, hud, THREE, newMatch, enterVR, setView, ui, K, G, U, W, beginAim, commitAim, computeAim, get lastP() { return lastP; }, set lastP(v) { lastP = v; }, frame, S3: V } });
  } catch (e) { stop = true; console.error(e); $('pct').textContent = 'Could not load: ' + e.message + '. Refresh to try again.'; }
}
boot();
