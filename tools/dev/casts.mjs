// The motions of a hero's four powers as strips, one page load for all of them. Needs a local server (GAME).
//   node tools/dev/casts.mjs zeus [slots, 0,1,2,3] [seconds, 1.1] [pictures, 10]      a slot may also be the name of a motion: atk0, atk1 are the two blows
// Four rows for each power: standing, from the side; standing, from the front; at a run, from the side; at a run, from the front quarter. What lets go is marked.
import fs from 'node:fs'; const { open, shot } = await import(process.env.LIB || '../../tests/lib.mjs');
const [name = 'zeus', slots = '0,1,2,3', sec = '1.1', num = '10', pre = '.2'] = process.argv.slice(2), base = (process.env.GAME || 'http://127.0.0.1:8099/').replace(/\?.*$/, '');
const r = await open({ w: 900, h: 600, url: base + 'tests/pages/characters.html', wait: () => document.title === 'ready' }), p = r.p;
const url = await p.evaluate(({ name, slots, sec, N, pre }) => {
  const W = 230, H = 300, cv = document.createElement('canvas'), x = cv.getContext('2d'), rows = [[0, 1.571, 'standing'], [0, 0, 'standing'], [4.0, 1.571, 'running'], [4.0, .6, 'running']], set = T.CASTS[name], S = slots.map(s => s in set ? set[s] : s).filter(s => s); cv.width = W * N; cv.height = H * rows.length * S.length; let Y = 0;
  for (const s of S) for (const [v, yaw, how] of rows) {
    T.spawn([name], 1); const a = T.actors[0], c = a.ch.clips[s], h = a.ch.meta.eye * a.scale + .14; if (v) { a.speed = v; a.vz = v; a.base('move', .01); } T.step(1 / 60, 90); let t = 0; a.play(s, pre, 0, !!c.full, .05); const at = Math.min(c.hit, pre);
    for (let k = 0; k < N; k++) { const q = sec * k / (N - 1); while (t < q - 1e-4) { T.step(1 / 60); t += 1 / 60; } const d = h * 2.25, y = h * .52; T.draw(W, H, [Math.sin(yaw) * d, y + .12, Math.cos(yaw) * d], [0, y, 0], 34); x.drawImage(T.r.domElement, k * W, Y, W, H); x.fillStyle = Math.abs(q - at) < sec / (N - 1) / 2 ? '#9f9' : '#fff'; x.font = '600 14px sans-serif'; x.fillText(q.toFixed(2) + (Math.abs(q - at) < sec / (N - 1) / 2 ? ' lets go' : ''), k * W + 6, Y + 18); if (!k) x.fillText(`${s}, ${how}`, 6, Y + H - 8); } Y += H;
  } return cv.toDataURL('image/jpeg', .85);
}, { name, slots: slots.split(','), sec: +sec, N: +num, pre: +pre });
const f = shot('casts_' + name).replace(/png$/, 'jpg'); fs.writeFileSync(f, Buffer.from(url.split(',')[1], 'base64')); console.log(f); const bad = [...new Set(r.log)].filter(l => !/ReadPixels|favicon/.test(l)); if (bad.length) console.log(bad.slice(0, 6).join('\n')); await r.b.close();
