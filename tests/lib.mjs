// Opens the game in Chrome. GAME=address of a local server, IWER=path of iwer.min.js for the headset tests.
import { chromium } from 'playwright-core'; import fs from 'node:fs';
export async function open({ w = 1280, h = 720, touch = false, vr = false, url = (process.env.GAME || 'http://127.0.0.1:8099/') + '?dev&seed=11', dpr = 1 } = {}) {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required', '--mute-audio'] });
  const c = await b.newContext({ viewport: { width: w, height: h }, hasTouch: touch, isMobile: touch, deviceScaleFactor: dpr }), p = await c.newPage(); const log = []; p.on('console', m => { if (['error', 'warning'].includes(m.type())) log.push(m.type() + ': ' + m.text().slice(0, 700)); }); p.on('pageerror', e => log.push('PAGEERROR ' + e.stack.slice(0, 600))); p.on('requestfailed', r => log.push('FAILED ' + r.url()));
  if (vr) await p.addInitScript(fs.readFileSync(process.env.IWER || new URL('./iwer.min.js', import.meta.url), 'utf8') + `;(()=>{const I=window.IWER;const d=new I.XRDevice(I.metaQuest3,{stereoEnabled:${vr === 'stereo'}});d.installRuntime({forceInstall:true});window.XRD=d;d.position.set(0.1,1.62,0.3);})()`);
  await p.goto(url); await p.waitForFunction(() => window.W && !document.getElementById('load'), null, { timeout: 90000 }); return { b, p, log };
}
