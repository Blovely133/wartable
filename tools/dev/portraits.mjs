// The hero portraits (assets/faces.webp, cells of 256, four in a row), taken with the game's own shader. Needs a local server (GAME) and playwright-core.
//   node tools/dev/portraits.mjs solenne            a hero whose model is packed
//   node tools/dev/portraits.mjs zeus=picture.png   a painted head with a see-through background, for one who has no model yet
import { open } from '../../tests/lib.mjs'; import fs from 'node:fs'; import { HEROES } from '../../js/data.js';
const base = (process.env.GAME || 'http://127.0.0.1:8099/').replace(/\?.*$/, ''), out = process.env.OUT || new URL('../../assets/faces.webp', import.meta.url), want = process.argv.slice(2).map(a => { const [name, file] = a.split('='); return { name, i: HEROES.findIndex(h => h.key === name), pic: file ? 'data:image/png;base64,' + fs.readFileSync(file).toString('base64') : '' }; });
/** how far away the camera stands, how far to one side, and how much above the middle of the head it looks */
const LOOK = { solenne: [1.36, .20, .045], maelis: [1.42, .26, -.03], garrun: [1.5, -.22, .02], wrenna: [1.17, .20, .025], cindra: [1.34, .20, .055], rowan: [1.40, .20, .078], tamaya: [1.35, .22, 0], bones: [1.10, .25, -.06] };
const bad = want.find(w => w.i < 0); if (!want.length || bad) throw new Error('which hero? ' + (bad ? bad.name : HEROES.map(h => h.key).join(' ')));
const r = await open({ w: 900, h: 600, url: base + 'tests/pages/characters.html', wait: () => document.title === 'ready' });
const url = await r.p.evaluate(async ([want, LOOK, rows]) => {
  const im = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = src; }), old = await im('../../assets/faces.webp?' + Date.now()), cv = document.createElement('canvas'); cv.width = 1024; cv.height = 256 * rows; const x = cv.getContext('2d'); x.drawImage(old, 0, 0); x.imageSmoothingQuality = 'high'; T.floor.visible = false; T.r.setClearColor(0, 0);
  for (const { name, i, pic } of want) { const X = i % 4 * 256, Y = (i >> 2) * 256; x.clearRect(X, Y, 256, 256); if (pic) { x.drawImage(await im(pic), X, Y, 256, 256); continue; }
    T.spawn([name], 1); const a = T.actors[0]; T.step(1 / 60, 150); const [d, side, up] = LOOK[name] || [1.35, .18, 0], h = a.point(5, [a.ch.J[15], a.ch.J[16] + .10, a.ch.J[17]]); T.draw(1024, 1024, [h.x + Math.sin(a.yaw + side) * d, h.y + .06, h.z + Math.cos(a.yaw + side) * d], [h.x, h.y - .02 + up, h.z], 26); x.drawImage(T.r.domElement, X, Y, 256, 256); }
  return cv.toDataURL('image/webp', 1); /* without loss, or everybody else's face gets a little worse each time */ }, [want, LOOK, Math.ceil(HEROES.length / 4)]);
if (!url.startsWith('data:image/webp')) throw new Error('this browser cannot write WebP'); fs.writeFileSync(out, Buffer.from(url.split(',')[1], 'base64')); console.log('saved', want.map(w => w.name).join(' ')); await r.b.close();
