# Proves the sounds the game plays: every file in assets/sfx/list.json is there, decodes, is loud enough and never too loud, and starts at once; and nobody can hear where a loop starts again.
# py -3.12 tools/sounds/check.py [names...]       needs ffmpeg, numpy and scipy; --in=<folder> looks somewhere else than in assets/sfx
import sys, json, numpy as np; from concurrent.futures import ThreadPoolExecutor
from audio import *; from plan import *
LEAD_IN = .25; bad = []
def fail(n, s): bad.append(f'{n}: {s}')

def bands(y): e = np.abs(np.fft.rfft(y * np.hanning(len(y)))) ** 2; f = np.fft.rfftfreq(len(y), 1 / SR); return np.array([10 * np.log10(e[(f >= a) & (f < a * 1.6)].sum() + 1e-9) for a in 60 * 1.6 ** np.arange(11)])        # eleven bands, 60 Hz to 11 kHz
def rms(y): return float(db(np.sqrt((y ** 2).mean() + 1e-18)))
ASK = {'step': 'dB louder or softer after the join than before it', 'colour': 'dB, mean of 11 bands, the same for the spectrum', 'click': 'sharpest corner within 1 ms of the join, against the roughness around it', 'far step': 'dB from before the crossfade to after it', 'far colour': 'the same for the spectrum', 'dip': 'dB the middle of the crossfade lies off both its sides', 'hole': 'dB the oddest 15 ms within 60 ms of the join lie off what is usual around there'}
def seam(y, fade, beat=None):
    """Can the place where the loop y starts again be told from the rest of it? Seven questions (ASK) about the join, and the same seven at two hundred other places in the loop, for music at every other beat (a beat is a jump by itself). Returns for each question the answer and how many in a hundred of the other places are rougher."""
    y = y.astype(np.float64); n = len(y); r = np.concatenate([y, y, y]); w, W, f = int(.2 * SR), int(.4 * SR), int(max(fade, .1) * SR); d2 = np.abs(np.diff(r, 2)); S = db(env(r, .015))
    def at(i):
        p, q, P, Q = r[i - w:i], r[i:i + w], r[i - f - W:i - f], r[i:i + W]; j = round(i * 1000 / SR)
        return abs(rms(q) - rms(p)), np.abs(bands(q) - bands(p)).mean(), d2[i - 45:i + 44].max() / (np.sqrt((d2[i - w:i + w] ** 2).mean()) + 1e-12), abs(rms(Q) - rms(P)), np.abs(bands(Q) - bands(P)).mean(), abs(rms(r[i - 3 * f // 4:i - f // 4]) - (rms(P) + rms(Q)) / 2), np.abs(S[j - 60:j + 61] - np.median(S[j - 400:j + 401])).max()
    J = at(n); k = round(n / SR / beat) if beat else 201; O = np.array([at(n + round(i * n / k)) for i in range(1, k)]); return {q: (round(float(J[i]), 2), round(float((O[:, i] >= J[i]).mean() * 100)), round(float(np.median(O[:, i])), 2)) for i, q in enumerate(ASK)}
def odd(s): return [q for q, (v, share, _) in s.items() if share < 3 and v > {'step': 3, 'colour': 3, 'click': 4, 'far step': 3, 'far colour': 4, 'dip': 2, 'hole': 5}[q]]        # rougher than nearly every other place, and by enough to be heard

def look(job, folder, P, picks):
    kind, n, f, e = job; full = ('music_' if kind == 'music' else '') + n; o = {'n': f}; path = folder / f'{f}.mp3'
    try: x = read(path)
    except Exception as err: fail(f, f'does not decode ({err})'); return o
    m = mono(x); o.update(s=len(x) / SR, ch=x.shape[1], tp=truepeak(x), lufs=(integrated if kind == 'music' else loudest)(x), kb=path.stat().st_size / 1024); v = env(m, .004); E = db(v / max(1e-9, v.max()))
    if o['tp'] > -1.45: fail(f, f"true peak {o['tp']:.2f} dB")
    if not np.isfinite(x).all() or o['lufs'] < -40: fail(f, 'silent or broken')
    c = picks.get(full, {}); wide = kind == 'music' or isinstance(c, dict) and c.get('stereo')
    if x.shape[1] != (2 if wide else 1): fail(f, f'{x.shape[1]} channels')
    if (full in LOOPS) != ('loop' in e): fail(f, 'list and recipe disagree about looping')
    if 'loop' in e:
        k, n0 = round(LEAD_IN * SR), round(e['loop'] * SR)
        if len(x) < n0 + 2 * k: fail(f, f"only {len(x) / SR:.3f} s for a loop of {e['loop']} s"); return o
        o['seam'] = seam(m[k:k + n0], c.get('fade', .1), 60 / c['bpm'] if 'bpm' in c else None); a, b = m[2000:2 * k - 2000], m[n0 + 2000:n0 + 2 * k - 2000]; o['same'] = float(np.corrcoef(a, b)[0, 1])          # what follows the jump back is what would have come without it
        if odd(o['seam']): fail(f, f"the join stands out: {', '.join(odd(o['seam']))}")
        if o['same'] < .9: fail(f, f"lead-in and lead-out are only {o['same']:.2f} alike")
    else:
        o['on'] = int(np.argmax(E > -32)); o['hit'] = int(np.argmax(E > -6)); s = env(m, .02)
        if o['on'] > 30 and kind == 'sfx' and n not in UNTIL: fail(f, f"{o['on']} ms of nothing at the start")
        if LEAD.get(n) == NOW and o['hit'] > 30: fail(f, f"hits {o['hit']} ms late")
        if n not in UNTIL and db(s[-3:].max() / s.max()) > -30: fail(f, 'ends suddenly')
    return o

if __name__ == '__main__':
    folder = next((pathlib.Path(a[5:]) for a in sys.argv if a.startswith('--in=')), OUT); only = [a for a in sys.argv[1:] if a[0] != '-']; L = json.load(open(folder / 'list.json', encoding='utf8')); P = prompts(); picks = json.load(open(HERE / 'picks.json', encoding='utf8'))
    jobs = [('sfx', n, f'{n}_{i + 1}' if e.get('n', 1) > 1 else n, e) for n, e in L['sfx'].items() for i in range(e.get('n', 1))] + [('music', n, 'music_' + n, e) for n, e in L['music'].items()]; jobs = [j for j in jobs if not only or j[1] in only or j[2] in only]
    with ThreadPoolExecutor(6) as ex: R = list(ex.map(lambda j: look(j, folder, P, picks), jobs))
    if not only:
        for n in P:
            if n.removeprefix('music_') not in L['music' if P[n]['kind'] == 'music' else 'sfx']: fail(n, 'has a recipe but is not in the list')
        names = {j[2] for j in jobs}; [fail(f.stem, 'is newer than the list says: a take too many') for f in folder.glob('*.mp3') if f.stem not in names and f.stem.rpartition('_')[0] in L['sfx']]
    one = [r for r in R if 'hit' in r and not r['n'].startswith('music')]; q = lambda k: ' / '.join(f'{np.percentile([r[k] for r in one], p):.1f}' for p in (0, 50, 100)) if one else '-'
    print(f"{len(R)} files decoded, {sum(r.get('kb', 0) for r in R) / 1024:.2f} MB, {sum(r.get('s', 0) for r in R):.0f} s\n{len(one)} one-shots, least / middle / most: loudest 400 ms {q('lufs')} LUFS, true peak {q('tp')} dB, first sound after {q('on')} ms")
    if any('seam' in r for r in R): print('loops, the join against other places in the same loop: answer (middle answer elsewhere, how many in a hundred other places are rougher)')
    for r in R:
        if 'seam' in r: print(f"  {r['n']:13s}{r['s']:6.2f} s {r['lufs']:6.1f} LUFS  " + '  '.join(f'{q} {v:.1f} ({o:.1f}, {share}%)' for q, (v, share, o) in r['seam'].items()) + f"  lead-in = lead-out {r['same']:.3f}")
    print('\n'.join(['FAIL ' + b for b in bad]) or 'all good'); sys.exit(bool(bad))
