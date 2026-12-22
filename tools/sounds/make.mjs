// Makes the sounds in prompts.mjs with ElevenLabs. Needs ELEVENLABS_API_KEY in the environment; never prints or stores it.
// node tools/sounds/make.mjs [names...]   makes what is missing or changed, into tools/sounds/raw
import { ALL } from './prompts.mjs'; import { createHash } from 'node:crypto'; import { mkdir, readFile, writeFile, access } from 'node:fs/promises';
const key = process.env.ELEVENLABS_API_KEY; if (!key) { console.error('There is no ELEVENLABS_API_KEY. Add it under Settings > Secrets and variables > Actions.'); process.exit(78); }
const dir = new URL('./raw/', import.meta.url), only = process.argv.slice(2), API = 'https://api.elevenlabs.io/v1/'; await mkdir(dir, { recursive: true });
let index = {}; try { index = JSON.parse(await readFile(new URL('index.json', dir), 'utf8')); } catch { }
const has = f => access(new URL(f, dir)).then(() => true, () => false), wait = ms => new Promise(r => setTimeout(r, ms));
async function post(path, body) {
  for (let i = 0; ; i++) { const r = await fetch(API + path, { method: 'POST', headers: { 'xi-api-key': key, 'content-type': 'application/json' }, body: JSON.stringify(body) }); if (r.ok) return r; const t = (await r.text()).slice(0, 300); if ((r.status === 429 || r.status >= 500) && i < 6) { await wait(2500 * 2 ** i); continue; } throw Object.assign(Error(`${r.status} ${t}`), { status: r.status }); }
}
const make = {
  async sfx(x) { const r = await post('sound-generation?output_format=mp3_44100_128', { text: x.text, duration_seconds: x.seconds, prompt_influence: x.influence, loop: x.loop, model_id: 'eleven_text_to_sound_v3' }); return [[x.name + '.mp3', Buffer.from(await r.arrayBuffer())]]; },
  async music(x) { const r = await post('music?output_format=mp3_44100_128', { prompt: x.text, music_length_ms: x.seconds * 1000, model_id: 'music_v2_5', force_instrumental: true }); return [[x.name + '.mp3', Buffer.from(await r.arrayBuffer())]]; },
  async voice(x) { const r = await post('text-to-voice/design?output_format=mp3_44100_128', { voice_description: x.voice, text: x.text, model_id: 'eleven_ttv_v3' }), j = await r.json(); return j.previews.slice(0, 3).map((p, i) => [`voice_${x.name}_${i + 1}.mp3`, Buffer.from(p.audio_base_64, 'base64')]); },
};
const jobs = [], bad = []; for (const x of ALL) { if (only.length && !only.includes(x.name)) continue; const id = createHash('sha256').update(JSON.stringify(x)).digest('hex').slice(0, 12), f = x.kind === 'voice' ? `voice_${x.name}_1.mp3` : x.name + '.mp3'; if (index[x.kind + ':' + x.name] === id && await has(f)) continue; jobs.push([x, id]); }
console.log(jobs.length, 'to make'); let stop = false;
await Promise.all([0, 1].map(async () => { for (let j; !stop && (j = jobs.shift());) { const [x, id] = j; try { for (const [f, b] of await make[x.kind](x)) await writeFile(new URL(f, dir), b); index[x.kind + ':' + x.name] = id; console.log('ok', x.name); } catch (e) { console.log('FAILED', x.name, e.message); bad.push({ name: x.name, why: e.message }); if (e.status === 401) stop = true; } } }));
await writeFile(new URL('index.json', dir), JSON.stringify(index, null, 1)); await writeFile(new URL('failed.json', dir), JSON.stringify(bad, null, 1)); console.log(bad.length, 'failed');
