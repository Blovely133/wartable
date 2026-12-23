// The game starts even when the server is busy or the Wi-Fi drops out for a moment: node tests/net.mjs
import { open } from './lib.mjs'; let good = 0, bad = 0; const ok = (s, c, x = '') => { console.log((c ? 'PASS  ' : 'FAIL  ') + s + (x !== '' ? '  [' + x + ']' : '')); c ? good++ : bad++; };
const play = p => p.evaluate(() => { W.ui('hero', 9); W.newMatch(false); return W.S.state; });
const runs = [
  async () => { // every file fails once: half of them with "busy", half of them because the line is dead. Some fail twice
    const seen = {}; let n = 0; const { b, p } = await open({ w: 640, h: 400, before: p => p.route(/\/assets\/(?!sfx)/, r => { const u = r.request().url(), k = seen[u] = (seen[u] || 0) + 1; if (k > 1 + (u.length % 5 === 0)) return r.continue(); n++; return n % 2 ? r.fulfill({ status: 503, body: 'busy' }) : r.abort('connectionreset'); }) });
    ok('every file fails at first, and the game starts all the same', await play(p) === 'play', n + ' failures'); await b.close();
  },
  async () => { let n = 0; const { b, p } = await open({ w: 640, h: 400, before: p => p.route(/\/js\/vfx\.js/, r => ++n > 2 ? r.continue() : r.fulfill({ status: 503, body: 'busy' })) }); ok('a script gets lost twice, and the page starts over by itself', await play(p) === 'play' && n > 2, n + ' tries'); await b.close(); },
  async () => { let n = 0; const { b, p } = await open({ w: 640, h: 400, before: p => p.route(/list\.json/, r => ++n > 2 ? r.continue() : r.fulfill({ status: 503, body: 'busy' })) }); await p.evaluate(() => W.sfx.start()); let s = 0; for (let i = 0; i < 40 && !s; i++) { await p.waitForTimeout(250); s = await p.evaluate(() => Object.keys(W.sfx.pool).length); } ok('the list of sounds comes late, and there is sound', s > 0, n + ' tries'); await b.close(); },
  async () => { const t = Date.now(), { b, p } = await open({ w: 640, h: 400, before: p => p.route(/assets\/pieces\.json/, r => r.fulfill({ status: 404, body: 'gone' })), wait: () => /Could not load/.test(document.getElementById('pct')?.textContent) }); ok('a file that is gone for good is reported at once', Date.now() - t < 15000, await p.evaluate(() => document.getElementById('pct').textContent)); await b.close(); },
];
await Promise.all(runs.map(f => f().catch(e => ok('ran', false, String(e).slice(0, 200))))); console.log(`RESULT ${good} passed, ${bad} failed`); process.exit(bad ? 1 : 0);
