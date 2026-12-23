// Opens the game in Chrome. GAME=address of a local server, IWER=path of iwer.min.js for the headset tests, CHROME=path of the browser, SHOTS=folder for pictures.
// Uses the graphics card where there is one. SOFT=1 draws on the processor instead, as a machine without one would.
import { chromium } from 'playwright-core'; import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path';
const win = process.platform === 'win32', soft = process.env.SOFT === '1', chrome = process.env.CHROME || [win ? 'C:/Program Files/Google/Chrome/Application/chrome.exe' : '/usr/bin/google-chrome', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/usr/bin/chromium'].find(f => fs.existsSync(f));
export const shot = n => { const d = process.env.SHOTS || path.join(os.tmpdir(), 'wartable-shots'); fs.mkdirSync(d, { recursive: true }); return path.join(d, n + '.png'); };
export async function open({ w = 1280, h = 720, touch = false, vr = false, url = (process.env.GAME || 'http://127.0.0.1:8099/') + '?dev&seed=11', dpr = 1, wait = () => window.W && !document.getElementById('load'), before } = {}) {
  const b = await chromium.launch({ executablePath: chrome, args: [...(win ? [] : ['--no-sandbox']), '--use-gl=angle', ...(soft || !win ? ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] : ['--use-angle=d3d11', '--enable-gpu']), '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required', '--mute-audio'] });
  const c = await b.newContext({ viewport: { width: w, height: h }, hasTouch: touch, isMobile: touch, deviceScaleFactor: dpr }), p = await c.newPage(); const log = []; p.on('console', m => { if (['error', 'warning'].includes(m.type())) log.push(m.type() + ': ' + m.text().slice(0, 700)); }); p.on('pageerror', e => log.push('PAGEERROR ' + e.stack.slice(0, 600))); p.on('requestfailed', r => log.push('FAILED ' + r.url()));
  if (vr) await p.addInitScript(fs.readFileSync(process.env.IWER || new URL('../tools/dev/iwer.min.js', import.meta.url), 'utf8') + `;(()=>{const I=window.IWER;const d=new I.XRDevice(I.metaQuest3,{stereoEnabled:${vr === 'stereo'}});d.installRuntime({forceInstall:true});window.XRD=d;d.position.set(0.1,1.62,0.3);})()`);
  // Headless Chrome on Windows can trap the desktop cursor. Use the tests' unlocked input path.
  if (win) await p.addInitScript(() => { Element.prototype.requestPointerLock = undefined; });
  await before?.(p); await p.goto(url); await p.waitForFunction(wait, null, { timeout: 90000 }); return { b, p, log };
}
