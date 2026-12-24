# Judges every take by measurement, because nobody could listen: does it sound like its own words (CLAP, an audio-text model, two versions of it), and is it clean, whole, prompt and a single event?
# python tools/sounds/score.py <folder holding larger_clap_general and clap-htsat-unfused, as saved from huggingface.co/laion> [names...]
# With --quick it looks only at the names you give and judges them by the yardstick of everything it heard before: a minute instead of ten.
# With --built (or --built=<folder>) it judges the finished files in assets/sfx instead, by the same yardstick, worst first.
# Needs torch and transformers (any venv, CPU is fine). Writes raw/takes/scores.json, best first, and prints a table. What CLAP heard is kept in raw/takes/clap.npz, so running it again is quick.
import sys, json, os, gc, numpy as np; from concurrent.futures import ThreadPoolExecutor
from audio import *; from plan import *
MODELS = ['larger_clap_general', 'clap-htsat-unfused']; where, only = sys.argv[1], [a for a in sys.argv[2:] if a[0] != '-']; BUILT = next((pathlib.Path(a[8:] or OUT) for a in sys.argv if a.startswith('--built')), None); QUICK = '--quick' in sys.argv and bool(only); P = {n: p for n, p in prompts().items() if p['kind'] == 'sfx'}; CAP = json.load(open(HERE / 'captions.json', encoding='utf8')); names = list(P); family = [n.rsplit('_', 1)[0] if n.startswith('step_') else n for n in names]

def look(job):
    """Everything about one take that can be measured, for the whole of it and for each separate event in it."""
    n, f = job; x = read(f); m = highpass(mono(x)); whole = shape(m); one = n not in SEVERAL and not P[n]['loop']; out = []; T = len(m) / SR; one = one and not BUILT; side = 10 * np.log10(max(1e-9, np.mean(mono(x) ** 2)) / max(1e-9, np.mean(x ** 2)))
    for i, (a, b) in enumerate(parts(m, one) if not P[n]['loop'] else [(0, T)]):
        y = m[int(a * SR):int(b * SR)]; s = shape(y); L = loudest(y); E = db(env(y, .004) / max(1e-9, env(y, .004).max())); h = int(s['hit'] * 1000); quiet = np.where(E[:h + 1] < -20)[0]
        out.append(dict(name=n, file=os.path.relpath(f, RAW).replace('\\', '/'), part=i, a=round(a, 3), b=round(b, 3), len=round(s['end'] - s['on'], 3), lufs=round(L, 1), rise=round((h - (quiet[-1] if len(quiet) else 0)) / 1000, 3), lead=round(s['hit'] - s['on'], 3), events=s['events'], floor=round(whole['floor'] if T > s['end'] - s['on'] + .35 else min(whole['floor'], whole['tail']), 1), cut=round(shape(m)['tail'], 1) if b > T - .03 else -90., bass=round(L - loudest(highpass(y, 180, 4)), 1), body=int((db(env(y, .02) / max(1e-9, env(y, .02).max())) > -20).sum()), flat=int((np.abs(np.diff(x[int(a * SR):int(b * SR)], axis=0)) < 1e-6)[np.abs(x[int(a * SR):int(b * SR)][1:]) > .9 * np.abs(x).max()].sum()), side=round(side, 1), swing=round(float(np.ptp(momentary(y)[40:-40])), 1) if P[n]['loop'] else 0))
    return out
def faults(t):
    """Points taken off, in the same units as the fit (one is a clear difference)."""
    p = P[t['name']]; f = {}
    if t['lufs'] < -30: f['quiet'] = min(3, (-30 - t['lufs']) / 6)
    if p['loop']: f['uneven'] = max(0, (t['swing'] - 6) / 6); return {k: round(v, 2) for k, v in f.items() if v > .05}
    until = BUILT and t['name'] in UNTIL
    if t['floor'] > -50 and not until: f['noisy'] = min(2, (t['floor'] + 50) / 8)
    if t['cut'] > -38 and not until: f['cut off'] = min(3, (t['cut'] + 38) / 8)
    if LEAD.get(t['name']) == NOW and t['rise'] > .02: f['slow hit'] = min(2, (t['rise'] - .02) / .03)
    if t['name'] not in SEVERAL and t['events'] > 1 and not until: f['several'] = min(2, .8 * (t['events'] - 1))
    if t['len'] < .4 * p['seconds']: f['short'] = min(1.5, 3 * (.4 - t['len'] / p['seconds']))
    if t['bass'] > 6: f['only bass'] = min(1.5, (t['bass'] - 6) / 4)     # the headset's own speakers play next to nothing down there
    if t['body'] < 60 and not t['name'].startswith(('step', 'press', 'touch', 'learn', 'bow', 'arrow_hit')): f['thin'] = min(1.2, (60 - t['body']) / 30)     # only a click
    if t['flat'] > 40: f['clipped'] = min(2, t['flat'] / 200)
    if t['side'] < -4: f['sides fight'] = .5
    return {k: round(v, 2) for k, v in f.items() if v > .05}

files = [(n, f) for n in names for f in ([BUILT / f'{n}.mp3', *(BUILT / f'{n}_{i}.mp3' for i in range(1, 7))] if BUILT else [RAW / f'{n}.mp3', *sorted(TAKES.glob(f'{n}.*.wav'))]) if f.exists() and not ((BUILT or QUICK) and only and n not in only)]
with ThreadPoolExecutor(6) as ex: takes = [t for r in ex.map(look, files) for t in r]
key = lambda t: f"{t['file']}@{t['a']}-{t['b']}"; store = TAKES / 'clap.npz'; heard = {}
if store.exists():
    with np.load(store) as z: heard = {k: v for k, v in zip(z['keys'], z['vecs'])}
new = [t for t in takes if key(t) not in heard]; print(len(files), 'files,', len(takes), 'candidates,', len(new), 'not heard yet', flush=True)

def ten(t):
    """What the models get: the sound alone, made equally loud, again and again with a pause between, for the ten seconds they were taught on."""
    m = mono(read(RAW / t['file'], 48000)); y = highpass(m, 35, sr=48000)[int(t['a'] * 48000):int(t['b'] * 48000)][:480000]; y = y * amp(-3) / max(1e-6, np.abs(y).max()); k = max(48000, len(y) + 9600); return np.tile(np.pad(y, (0, max(0, k - len(y)))), 480000 // k + 1)[:480000].astype(np.float32)
import torch; from transformers import ClapModel, ClapProcessor, logging; logging.set_verbosity_error(); logging.disable_progress_bar(); torch.set_num_threads(min(10, os.cpu_count())); unit = lambda o: torch.nn.functional.normalize(getattr(o, 'pooler_output', o), dim=-1).numpy()
words = [[P[n]['text'] for n in names], ['the sound of ' + CAP[n] for n in names]]; text, ear = [], [[] for _ in new]
with torch.inference_mode():
    for d in MODELS:
        m = ClapModel.from_pretrained(os.path.join(where, d)).eval(); pr = ClapProcessor.from_pretrained(os.path.join(where, d)); text.append([unit(m.get_text_features(**pr(text=w, return_tensors='pt', padding=True))) for w in words])
        for i in range(0, len(new), 12):
            with ThreadPoolExecutor(6) as ex: xs = list(ex.map(ten, new[i:i + 12]))
            for j, v in enumerate(unit(m.get_audio_features(input_features=pr.feature_extractor(xs, sampling_rate=48000, return_tensors='pt')['input_features']))): ear[i + j].append(v)
            if i // 12 % 20 == 19: print(d, i + 12, 'of', len(new), flush=True)
        del m; gc.collect()
R = np.stack(list(heard.values())) if BUILT or QUICK else None          # the yardstick is what all the takes sounded like
if new:
    for t, v in zip(new, ear): heard[key(t)] = np.concatenate(v).astype(np.float32)
    if not BUILT: np.savez(store, keys=np.array(list(heard)), vecs=np.stack(list(heard.values())))

V = np.stack([heard[key(t)] for t in takes]); R = V if R is None else R; k = V.shape[1] // 2; Z = 0
for i, (half, ref) in enumerate([(V[:, :k], R[:, :k]), (V[:, k:], R[:, k:])]):
    for tx in text[i]: S, r = half @ tx.T, ref @ tx.T; S = S - S.mean(1, keepdims=True); r = r - r.mean(1, keepdims=True); Z = Z + (S - r.mean(0)) / r.std(0)      # how much better than usual: against other words for this sound, and other sounds for these words
Z /= 4; own = np.array([names.index(t['name']) for t in takes]); fam = np.array(family)
for i, t in enumerate(takes): t['fit'] = round(float(Z[i, own[i]]), 2); t['rank'] = 1 + len(set(fam[Z[i] > Z[i, own[i]]]) - {fam[own[i]]}); t['like'] = [names[j] for j in np.argsort(-Z[i])[:3]]; t['faults'] = faults(t); t['score'] = round(t['fit'] - sum(t['faults'].values()), 2)
best = {n: sorted([t for t in takes if t['name'] == n], key=lambda t: -t['score']) for n in names}
if QUICK and (TAKES / 'scores.json').exists(): best = {**json.load(open(TAKES / 'scores.json')), **{n: b for n, b in best.items() if b}}
if not BUILT: json.dump(best, open(TAKES / 'scores.json', 'w'), indent=0, default=float)
r = np.array([t['rank'] for t in takes]); print(f'over all takes: own words first {np.mean(r == 1):.0%}, in the first five {np.mean(r <= 5):.0%}, middle rank {np.median(r):.0f} of {len(set(family))}\n')
if BUILT:
    for t in sorted(takes, key=lambda t: t['score']): print(f"{t['score']:5.2f} #{t['rank']:<2d} {t['file'].split('/')[-1]:22s} {t['len']:.2f}s {t['lufs']:.0f} hit at {t['lead']:.3f} bass {t['bass']:.0f}  {', '.join(t['like'])}  {' '.join(t['faults'])}")
for n in names if not BUILT else []:
    if only and n not in only: continue
    print(f'{n:15s}', '  |  '.join(f"{t['score']:5.2f} #{t['rank']:<2d} {t['len']:.2f}s {t['lufs']:.0f} {t['file'].split('/')[-1].replace(n, '').strip('.').rsplit('.', 1)[0] or 'first'}{'/' + str(t['part']) if t['part'] else ''} {' '.join(t['faults'])}" for t in best[n][:4]))
