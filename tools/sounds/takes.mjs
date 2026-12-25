// Makes more takes of the effects in prompts.mjs, so that score.py has something to choose from. Needs ELEVENLABS_API_KEY; never prints or stores it.
// node tools/sounds/takes.mjs [--n=3] [--max=20000] [names or kinds...]   into tools/sounds/raw/takes. Stop it and start it again whenever you like: it only makes what is missing.
// A take is called <name>.<which words>.<number>.wav, so new words never overwrite the takes of the old ones. --max stops it after that many credits in one run.
import { SFX, PARTS, MUSIC } from './prompts.mjs'; import { createHash } from 'node:crypto'; import { mkdir, writeFile, rename, readdir, appendFile } from 'node:fs/promises';
const key = process.env.ELEVENLABS_API_KEY; if (!key) { console.error('There is no ELEVENLABS_API_KEY.'); process.exit(78); }
const args = process.argv.slice(2), opt = (k, d) => +(args.find(a => a.startsWith(`--${k}=`))?.split('=')[1] ?? d), N = opt('n', 3), MAX = opt('max', 20000), only = args.filter(a => !a.startsWith('--'));
const dir = new URL('./raw/takes/', import.meta.url), wait = ms => new Promise(r => setTimeout(r, ms)); await mkdir(dir, { recursive: true }); const have = new Set(await readdir(dir));
// Asked for half a second, it often sends near silence, hiss or a sound cut in two. Asked for 1.5 s, the same words give a clean short sound with quiet after it, and build.py trims that.
const long = x => x.loop ? x.seconds : +Math.max(1.5, x.seconds + .7).toFixed(1);
// Looping only works on the older model, says ElevenLabs, so sounds that must loop are asked of both. build.py joins the ends itself either way.
const asks = x => x.kind === 'music' ? [['music?output_format=mp3_44100_192', { prompt: x.text, music_length_ms: x.seconds * 1000, model_id: 'music_v2_5', force_instrumental: true }, 'mp3']]
  : (x.loop ? ['eleven_text_to_sound_v3', 'eleven_text_to_sound_v2'] : ['eleven_text_to_sound_v3']).map(m => ['sound-generation?output_format=wav_44100', { text: x.text, duration_seconds: long(x), prompt_influence: x.influence, model_id: m, ...(m.endsWith('v2') && x.loop ? { loop: true } : {}) }, 'wav']);
async function post(path, body) {
  for (let i = 0; ; i++) {
    let r; try { r = await fetch('https://api.elevenlabs.io/v1/' + path, { method: 'POST', headers: { 'xi-api-key': key, 'content-type': 'application/json' }, body: JSON.stringify(body) }); } catch (e) { if (i < 6) { await wait(1500 * 2 ** i); continue; } throw e; }
    if (r.ok) return { cost: +r.headers.get('character-cost') || 0, data: Buffer.from(await r.arrayBuffer()) }; const t = (await r.text()).slice(0, 300); if ((r.status === 429 || r.status >= 500) && i < 6) { await wait(2000 * 2 ** i); continue; } throw Object.assign(Error(`${r.status} ${t}`), { status: r.status });
  }
}
const jobs = []; for (let k = 1; k <= N; k++) for (const x of [...SFX, ...PARTS, ...(only.some(n => n.startsWith('music')) ? MUSIC : [])]) if (!only.length || only.includes(x.name) || only.includes(x.kind)) for (const [path, body, ext] of asks(x)) { const f = `${x.name}.${createHash('sha256').update(JSON.stringify([path.split('?')[0], body])).digest('hex').slice(0, 6)}.${k}.${ext}`; if (!have.has(f)) jobs.push([x.name, f, path, body]); }
console.log(jobs.length, 'to make'); let cost = 0, made = 0, bad = 0, stop = '';
await Promise.all([0, 1, 2].map(async () => {
  for (let j; !stop && (j = jobs.shift());) {
    const [name, f, path, body] = j; try {
      const r = await post(path, body); await writeFile(new URL(f + '.part', dir), r.data); await rename(new URL(f + '.part', dir), new URL(f, dir)); cost += r.cost; made++; await appendFile(new URL('made.jsonl', dir), JSON.stringify({ f, name, cost: r.cost, at: new Date().toISOString(), ...body }) + '\n'); if (made % 25 === 0) console.log(made, 'made,', cost, 'credits'); if (cost >= MAX) stop = 'reached --max';
    } catch (e) { bad++; console.log('FAILED', f, e.message); if (e.status === 401 || /quota/i.test(e.message)) stop = 'no access or no credits'; }
  }
}));
console.log(`${made} made, ${bad} failed, ${cost} credits${stop ? ', stopped: ' + stop : ''}`); process.exitCode = bad ? 1 : 0;
