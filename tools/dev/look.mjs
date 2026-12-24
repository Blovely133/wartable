// Contact sheets of any character in the real game shader. Needs a local server (GAME) and playwright-core.
//   node tools/dev/look.mjs solenne turn            front, sides, back, face, hands
//   node tools/dev/look.mjs solenne play kn_atkA 0 .86 [columns] [view: side|front|back|quarter] [speed]
//   node tools/dev/look.mjs solenne move 4.1 10 1.5 [view] [turn, radians a second] ['{"hair":{"k":0.6,"d":0.5,"g":5}}']
//                                                   really runs through the world: only here do hair and cloth feel the wind they feel in the game ('play' keeps
//                                                   the feet on the spot). The last value tries other numbers for a chain (stiff, drag, grav) without a new bake
//   node tools/dev/look.mjs solenne poses           idle, run, attacks, casts, stretched to their extremes
//   node tools/dev/look.mjs solenne eyes            down at yourself from your own eyes
//   node tools/dev/look.mjs solenne lods            the three levels of detail
//   node tools/dev/look.mjs all line                everyone side by side
//   node tools/dev/look.mjs all grid                everyone in a cell of their own, all of the same size: a look at the whole cast before a release
import { open, shot } from '../../tests/lib.mjs';
const [name = 'solenne', mode = 'turn', ...rest] = process.argv.slice(2), base = (process.env.GAME || 'http://127.0.0.1:8099/').replace(/\?.*$/, ''), clay = process.env.CLAY === '1';
const r = await open({ w: 900, h: 600, url: base + 'tests/pages/characters.html', wait: () => document.title === 'ready' }), p = r.p;
const url = await p.evaluate(async ([name, mode, rest, clay]) => {
  const cv = document.createElement('canvas'), x = cv.getContext('2d'); let W = 420, H = 620, cols = 4, i = 0; const cell = (n, f) => { cv.width = W * cols; cv.height = H * Math.ceil(n / cols); i = 0; }, put = t => { const X = i % cols * W, Y = (i / cols | 0) * H; x.drawImage(T.r.domElement, X, Y, W, H); x.fillStyle = '#fff'; x.font = '600 17px sans-serif'; x.fillText(t, X + 8, Y + 22); i++; };
  if (clay) for (const n in T.D.chars) { const t = new T.THREE.DataTexture(new Uint8Array([176, 168, 158, 40]), 1, 1); t.colorSpace = T.THREE.SRGBColorSpace; t.needsUpdate = true; T.D.chars[n].mat.uniforms.map.value = t; }
  const one = () => { T.spawn([name], 1); const a = T.actors[0]; T.step(1 / 60, 90); return a; }, at = (a, yaw, d = 3.5, h = 1.05, fov = 34, up = .12) => T.draw(W, H, [Math.sin(yaw) * d, h + up, Math.cos(yaw) * d], [0, h, 0], fov);
  const tall = a => a.ch.meta.eye ? a.ch.meta.eye * a.scale + .14 : a.ch.S * 2;
  if (mode === 'line') { const n = Object.keys(T.D.chars); W = 1700; H = 620; cols = 1; cell(1); T.spawn(n, 1.45); T.step(1 / 60, 60); T.draw(W, H, [0, 1.5, 21], [0, 1.0, 0], 26); put(''); }
  else if (mode === 'grid') { const n = Object.keys(T.D.chars); W = 300; H = 400; cols = 8; cell(n.length); for (const c of n) { T.spawn([c], 1); const a = T.actors[0]; T.step(1 / 60, 90); const h = tall(a); at(a, .55, h * (a.ch.meta.eye ? 2.3 : 2.0), h * .55); put(c); } }
  else if (mode === 'turn') {
    const a = one(), h = tall(a), c = h * .53, d = h * 2.05; cell(8); at(a, 0, d, c); put('front'); at(a, .7, d, c); put('three-quarter'); at(a, 1.571, d, c); put('side'); at(a, 3.1416, d, c); put('back');
    const hd = a.point(5, [a.ch.J[15], a.ch.J[16] + .08, a.ch.J[17]]), look = (v, yaw, dd, t, fov = 26) => { T.draw(W, H, [v.x + Math.sin(yaw) * dd, v.y + .04, v.z + Math.cos(yaw) * dd], [v.x, v.y, v.z], fov); put(t); }; look(hd, 0, 1.0, 'face'); look(hd, .75, 1.0, 'face three-quarter');
    const hand = (b, t) => { const v = a.point(b, [a.ch.J[b * 3] + (b === 9 ? .06 : -.06), a.ch.J[b * 3 + 1], a.ch.J[b * 3 + 2]]); look(v, b === 9 ? .7 : -.7, .75, t, 30); }; if (a.ch.human) { hand(13, 'right hand'); hand(9, 'left hand'); }
  } else if (mode === 'play') {
    const [clip, t0 = 0, t1 = 1, n = 10, view = 'quarter', spd = 0] = rest, N = +n; W = 300; H = 420; cols = Math.min(10, N); cell(N); const a = one(), yaw = { side: 1.571, front: 0, back: 3.1416, quarter: .75, left: -1.571 }[view] ?? +view; if (+spd) { a.speed = +spd; a.vz = +spd; a.base('move', .01); T.step(1 / 60, 90); } const c = a.ch.clips[clip]; a.play(clip, 0, 0, true, .03); let t = 0; const step = q => { while (t < q - 1e-4) { T.step(1 / 60); t += 1 / 60; } };
    for (let k = 0; k < N; k++) { const q = +t0 + (t1 - t0) * k / (N - 1); step(q); at(a, yaw, tall(a) * 2.25, tall(a) * .52); put(q.toFixed(2) + (c && c.hit && Math.abs(q - c.hit) < (t1 - t0) / (N - 1) / 2 ? ' lets go' : '')); }
  } else if (mode === 'move') {
    const [spd = 4.1, n = 10, sec = 1.5, view = 'side', turn = 0, over = '{}'] = rest, N = +n, side = { side: 1.571, front: 0, back: 3.1416, quarter: .75, left: -1.571 }[view] ?? +view; W = 300; H = 420; cols = Math.min(10, N); cell(N); const a = one(), c = a.ch, h = tall(a); for (const [k, o] of Object.entries(JSON.parse(over))) c.names.forEach((s, i) => { if (s.replace(/\d+$/, '') === k) Object.assign(c.swing[c.nb0 + i], o); });
    let ang = a.yaw || 0, far = 0, up = -9; a.speed = +spd; a.base('move', .1); const hair = c.names.map((s, i) => /^(tail|hair|braid|mane|beard)/.test(s) ? c.nb0 + i : -1).filter(i => i > 0).pop(), go = m => { while (m--) { ang += turn / 60; a.yaw = ang; a.vx = Math.sin(ang) * spd; a.vz = Math.cos(ang) * spd; a.x += a.vx / 60; a.z += a.vz / 60; T.step(1 / 60, 1); if (hair) { const dx = a.tail[hair * 3] - a.x, dz = a.tail[hair * 3 + 2] - a.z; far = Math.max(far, Math.abs(dx * Math.cos(ang) - dz * Math.sin(ang))); up = Math.max(up, a.tail[hair * 3 + 1]); } } }; go(90); far = 0; up = -9;
    for (let k = 0; k < N; k++) { if (k) go(Math.round(sec * 60 / (N - 1))); const v = ang + side; T.draw(W, H, [a.x + Math.sin(v) * h * 2.4, h * .56 + .1, a.z + Math.cos(v) * h * 2.4], [a.x, h * .52, a.z], 34); put((k * sec / (N - 1)).toFixed(2)); } if (hair) window.NOTE = `the end of the hair swings ${far.toFixed(2)} m to the side and comes up to ${up.toFixed(2)} m (eyes at ${(c.meta.eye * a.scale).toFixed(2)})`;
  } else if (mode === 'poses') {
    const a0 = one(), set = a0.ch.clips, S = [['idle', .5, 0], ['run', .5, 4.1], ['sprint', .5, 6.6], ['atk0', .17, 0], ['atk0', .33, 0], ['atk1', .17, 0], ['atk1', .33, 0], ...(T.CASTS[name] || []).filter(Boolean).map(c => [c, .2, 0]), ['stun', .5, 0], ['kneel', .8, 0], ['death', 1.2, 0], ['win', .7, 0]]; W = 330; H = 470; cols = 6; cell(S.length);
    for (const [c, q, v] of S) { if (!set[c]) { i++; continue; } const a = one(); if (v) { a.speed = v; a.vz = v; a.base('move', .01); T.step(1 / 60, 100); } else if (set[c].loop || c === 'death') { a.base(c, .01); T.step(1 / 60, Math.round(q * 60)); } else { a.play(c, 0, 0, true, .03); T.step(1 / 60, Math.round(q * 60)); } at(a, .6, tall(a) * 2.3, tall(a) * .5); put(c + ' ' + q); }
  } else if (mode === 'lods') { // what the game swaps in further away: near, middle, far, each as large as it can appear
    const a = one(), h = tall(a); W = 420; H = 620; cols = 3; cell(6); for (const yaw of [.6, 3.6]) for (const l of [0, 1, 2]) { const d = h * 2.05; T.draw(W, H, [Math.sin(yaw) * d, h * .56, Math.cos(yaw) * d], [0, h * .52, 0], 34, l); put(['near', 'middle, from 4 to 7 m', 'far, from 11 to 17 m'][l]); }
  } else if (mode === 'eyes') { const a = one(); W = 700; H = 620; cols = 3; cell(3); a.hideHead = true; a.calm = .85; T.step(1 / 60, 30); const e = a.ch.meta.eye * a.scale; for (const [pitch, t] of [[.15, 'ahead'], [.75, 'down'], [1.15, 'at your feet']]) { T.draw(W, H, [0, e, .10], [0, e - Math.sin(pitch), .10 + Math.cos(pitch)], 92); put(t); } }
  return cv.toDataURL('image/jpeg', .9);
}, [name, mode, rest, clay]);
import fs from 'node:fs'; const out = process.env.OUT || shot(`${name}_${mode}${rest[0] ? '_' + rest[0] : ''}`).replace(/png$/, 'jpg'); fs.writeFileSync(out, Buffer.from(url.split(',')[1], 'base64')); console.log(out); const note = await p.evaluate(() => window.NOTE); if (note) console.log(note); const bad = [...new Set(r.log)].filter(l => !/ReadPixels|favicon/.test(l)); if (bad.length) console.log(bad.slice(0, 5).join('\n')); await r.b.close();
