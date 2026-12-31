# Turns the chosen takes (picks.json) into the files the game plays: cut to start at once, levelled, loops joined, encoded. Then writes the "sfx" and "music" parts of assets/sfx/list.json.
# py -3.12 tools/sounds/build.py [names...]       needs ffmpeg, numpy and scipy, and the raw takes in tools/sounds/raw (not in git)
# A loop is { file, from, to, fade } in seconds, a whole number of bars for music (then with its bpm, for check.py), and where needed: even (s, holds a restless background at one level), stereo. Or it has a span (s) and layers, each a loop of its own that fits into the span a whole number of times, with db, low, high (Hz), and turn: { every (s), db, late (s), bend (s) } for what goes round and comes past once in so many seconds, that much louder and brighter than on its far side. A one-shot is { file, a, b } and, where needed: low (Hz cut away below), hit (where the blow falls, s), keep and fade (s), rise (dB it must grow by until it ends), squeeze (dB the limiter may take off its peaks instead of 6: gives a bang more body), warm (dB of overtones for a sound that is all bass), or layers: several cuts laid over each other, each with at (s), db, low, high (Hz), in and out (s), swell (the in goes up late: 2, 3), back (it runs backwards: what falls apart flies together) and rate (played so many times as fast: .5 is an octave lower and twice as long; two numbers, [1, .6]: it slows down on the way). a and b are seconds in the take, at, in and out seconds in the finished sound.
# Every effect is brought to TARGET (loudest 400 ms, LUFS) as far as its peaks allow. A snap or a click is too short to get there, and also sounds louder than a 400 ms meter says, so for those the player is asked to add half of what is missing ("db").
import sys, json, subprocess, numpy as np; from concurrent.futures import ThreadPoolExecutor; from scipy.ndimage import maximum_filter1d, uniform_filter1d, map_coordinates; from scipy.signal import butter, sosfiltfilt
from audio import *; from plan import *
TARGET, PEAK, LEAD_IN = -18., -1.5, .25; MUSIC = -18.; PICKS = json.load(open(HERE / 'picks.json', encoding='utf8')); P = prompts()
ramp = lambda n: .5 - .5 * np.cos(np.pi * (np.arange(n) + .5) / max(1, n))          # 0 to 1
lowpass = lambda x, hz: sosfiltfilt(butter(2, hz, fs=SR, output='sos'), x).astype(np.float32)

def limit(x, ceiling=PEAK - .3):
    """Holds short peaks down so that quiet but spiky sounds can come up. Looks 2 ms ahead and lets go in 60 ms."""
    p = np.abs(resample_poly(x, 4, 1, axis=0)); p = (p.max(1) if p.ndim > 1 else p)[:len(x) * 4].reshape(-1, 4).max(1); w = int(.002 * SR); over = 1 - np.minimum(1, amp(ceiling) / np.maximum(maximum_filter1d(p, 2 * w + 1), 1e-9))
    t = np.arange(len(over)) / (.06 * SR); g = 1 - np.exp(np.maximum.accumulate(np.log(np.maximum(over, 1e-9)) + t) - t); g = uniform_filter1d(g, w); return (x * (g if x.ndim == 1 else g[:, None])).astype(np.float32)

def encode(x, path, kbps):
    """mp3 through LAME, then turned down if the coder pushed the peaks over the limit. Returns what a listener gets back."""
    x = np.atleast_2d(x.T).T.astype(np.float32); g = 0.
    for _ in range(4):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(x.shape[1]), '-i', '-', '-map_metadata', '-1', '-fflags', '+bitexact', '-flags', '+bitexact', '-id3v2_version', '0', '-c:a', 'libmp3lame', '-b:a', f'{kbps}k', '-compression_level', '0', str(path)], input=(x * amp(g)).tobytes(), check=True); y = read(path); over = truepeak(y) - PEAK
        if over <= 0: break
        g -= over + .05
    return y

def tape(y, r):
    """The same stretch at another speed, as from a tape: .5 is half as fast and an octave lower, so a goat's bleat becomes that of a great old ram. Two numbers: it begins at the first speed and ends at the second, so a hum sinks and dies."""
    a, b = r if isinstance(r, list) else (r, r); n = int(2 * len(y) / (a + b)); i = np.arange(n); y = lowpass(y, .45 * SR / max(a, b)) if max(a, b) > 1 else y; return map_coordinates(y, [a * i + (b - a) * i * i / (2 * n)], order=3).astype(np.float32)

def cut(n, c):
    """The stretch of the take the pick names. Layers are first made equally loud, so their db says how they stand to each other."""
    low = c.get('low', LOW.get(n, 35))
    if 'layers' not in c: return highpass(mono(read(RAW / c['file'])), low)[int(c['a'] * SR):int(c['b'] * SR)]
    L = []
    for k in c['layers']:
        y = highpass(mono(read(RAW / k['file'])), k.get('low', low))[int(k['a'] * SR):int(k['b'] * SR)]; y = tape(y, k['rate']) if 'rate' in k else y; y = y[::-1] if k.get('back') else y; y = lowpass(y, k['high']) if 'high' in k else y; y = y * amp(TARGET - loudest(y) + k.get('db', 0)); i, o = int(k.get('in', .003) * SR), int(k.get('out', .05) * SR); y[:i] *= ramp(i) ** k.get('swell', 1); y[-o:] *= ramp(o)[::-1] ** 1.5; L.append((int(k.get('at', 0) * SR), y))
    m = np.zeros(max(i + len(y) for i, y in L), np.float32)
    for i, y in L: m[i:i + len(y)] += y
    return m

def grow(y, d):
    """For what builds up to a moment: whatever the take did by itself, it now gets d dB louder from start to end, slowly at first, as something does that comes closer."""
    e = db(env(np.pad(y, SR // 8, mode='reflect'), .25))[125:]; e = e[:int(len(y) / SR * 1000)] - e.max(); t = np.linspace(0, 1, len(e)); return y * amp(np.interp(np.arange(len(y)) / SR, np.arange(len(e)) / 1000, np.clip(d * (t ** 1.6 - 1) - e, -40, 14)))

def warm(y, d):
    """A headset's own speakers play next to nothing under 200 Hz. The ear fills in a deep note from its overtones, so a sound that is all bass gets some, d dB against the sound itself."""
    b = lowpass(y, 170); h = highpass(lowpass(np.tanh(4 * b / max(1e-9, np.abs(b).max()) + .4), 1200), 190, 4); return y + h * amp(loudest(y) - loudest(h) + d)

def effect(n, c):
    """One take of a one-shot: from its first audible moment (or just before its hit, when the hit must not be late) to where it has died away."""
    p, lead = P[n], c.get('lead', LEAD.get(n)); m = cut(n, c); m = warm(m, c['warm']) if 'warm' in c else m; E = db(env(m, .004) / env(m, .004).max()); S = db(env(m, .02) / env(m, .02).max())
    on = int(np.argmax(E > -32)); hit = int(c['hit'] * 1000) - int(c.get('a', 0) * 1000) if 'hit' in c else int(np.argmax(E > -6)); late = lead is not None and hit - on > lead * 1000; start = max(0, int(hit - lead * 1000) if late else on - 3); loud = np.where(S > c.get('till', -46))[0]; end = min(len(m), int((loud[-1] + 12) * SR / 1000)); end = min(end, int(start * SR / 1000) + int(c.get('keep', KEEP.get(n, 1.6 * p['seconds'])) * SR))
    y = m[int(start * SR / 1000):end].copy(); y = grow(y, c['rise']) if 'rise' in c else y; a = int((.004 if late else .002) * SR); y[:a] *= ramp(a); z = min(len(y) - a, int(np.clip(c.get('fade', .3 * len(y) / SR), .03, 1.2) * SR)); y[-z:] *= ramp(z)[::-1] ** 1.5
    return level(y, most=c.get('squeeze', 6.))

def level(y, target=TARGET, how=loudest, most=6.):
    """Up or down to the target, with at most `most` dB taken off the peaks. What is missing after that, the player adds."""
    top = PEAK - .3 + most - truepeak(y); g = min(target - how(y), top)
    for _ in range(5):
        z = limit(y * amp(g)); d = target - how(z)
        if d < .1 or g > top - .01: break
        g = min(g + d, top)
    return z * amp(min(0, PEAK - .1 - truepeak(z)))

def ride(y, most=4., slow=10.):
    """Evens out the slow rises and falls (over so many seconds) of a piece of music without touching its beats, or of a restless background. Works round the loop, so the level matches across the join."""
    n = len(y); r = np.concatenate([y, y, y]); L = momentary(r, hop=.1)[2:]; L = L[:len(r) // int(.1 * SR)]; k = int(slow / .1); p = uniform_filter1d(uniform_filter1d(10 ** (L / 10), k), k); G = np.clip((np.median(10 * np.log10(p)) - 10 * np.log10(p)) * .75, -most, most); g = np.interp(np.arange(n, 2 * n) / SR, np.arange(len(G)) * .1, G); return y * amp(g)[:, None]

def loop(x, a, b, fade, alike=False):
    """The stretch a..b (seconds) so that its end runs into its start: while the end fades out, what came just before a fades in. Strangers cross at equal power, near copies (alike) at equal level."""
    a, b, f = round(a * SR), round(b * SR), round(fade * SR); y = x[a:b].copy()
    if f: up = ramp(f)[:, None]; q = (lambda v: v) if alike else np.sqrt; y[-f:] = y[-f:] * q(1 - up) + x[a - f:a] * q(up)
    return y
def turn(y, every, db, late=0., bend=.012):
    """A steady noise that goes round: once every so many seconds it comes past you, first a little higher and then a little lower in pitch, and on its far side it is so many dB softer, the high notes more than the low ones."""
    n = len(y); w = 2 * np.pi * (np.arange(n) / SR - late) / every; far = db * (1 - ((1 + np.cos(w)) / 2) ** 1.5); y = map_coordinates(y, [(np.arange(n) + bend * SR * np.cos(w)) % n], order=3, mode='grid-wrap').astype(np.float32); r = np.concatenate([y, y, y]); a, b = lowpass(r, 350)[n:2 * n], lowpass(r, 1600)[n:2 * n]
    return a * amp(-.5 * far) + (b - a) * amp(-far) + (y - b) * amp(-1.5 * far)
def weave(c):
    """A loop of several layers. Each is made equally loud first, so their db says how they stand to each other."""
    n = round(c['span'] * SR); m = np.zeros(n, np.float32)
    for k in c['layers']:
        y = mono(loop(highpass(read(RAW / k['file']), k.get('low', 35)), k['from'], k['to'], k['fade'])); y = np.resize(np.tile(y, round(n / len(y))), n); y = lowpass(np.concatenate([y, y, y]), k['high'])[n:2 * n] if 'high' in k else y; y = ride(y[:, None], 5, k['even'])[:, 0] if 'even' in k else y; y = turn(y, **k['turn']) if 'turn' in k else y; m += y * amp(TARGET - loudest(y) + k.get('db', 0))
    return m[:, None]
def round_trip(y): k = round(LEAD_IN * SR); return np.concatenate([y[-k:], y, y[:k]])     # lead-in and lead-out: the player never touches the silence mp3 adds at the ends

def bed(n, c):
    if 'layers' in c: y = level(weave(c), TARGET, loudest); return round_trip(y), c['span']
    music = P[n]['kind'] == 'music'; x = highpass(read(RAW / c['file']), 28 if music else 35)
    if 'to' not in c:                                       # a piece that is played once
        m = mono(x); S = db(env(m, .02) / env(m, .02).max()); on = max(0, int(np.argmax(S > -38)) - 5); w = np.where(S > -56)[0]; x = x[int(on * SR / 1000):int((w[-1] + 20) * SR / 1000)]; x[:88] *= ramp(88)[:, None]; z = int(c.get('fade', .6) * SR); x[-z:] *= ramp(z)[::-1, None]; return level(x, MUSIC, integrated), None
    y = loop(x, c['from'], c['to'], c['fade'], c.get('alike', False)); y = y if c.get('stereo', music) else mono(y)[:, None]; y = ride(y) if music else ride(y, 5, c['even']) if 'even' in c else y; y = level(y, MUSIC, integrated) if music else level(y, TARGET, loudest); return round_trip(y), round(len(y) / SR, 4)

def make(n):
    c = PICKS[n]; c = c if isinstance(c, list) else [c]; long = P[n]['kind'] == 'music' or P[n]['loop']; d = []
    for i, k in enumerate(c):
        y, span = bed(n, k) if long else (effect(n, k), None); z = encode(y, OUT / (f'{n}_{i + 1}.mp3' if len(c) > 1 else f'{n}.mp3'), 112 if P[n]['kind'] == 'music' else 64 if long or P[n]['seconds'] > 2 else 80); d.append((integrated if P[n]['kind'] == 'music' else loudest)(z))
    e = {} if len(c) == 1 else {'n': len(c)}; t = (MUSIC if P[n]['kind'] == 'music' else TARGET) - float(np.mean(d)); e['db'] = round(t / 2 if t > 1 and not long else t, 1) if abs(t) >= .25 else 0
    if span: e['loop'] = span
    return n, e, d

if __name__ == '__main__':
    names = sys.argv[1:] or [n for n in P if n in PICKS]; OUT.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(6) as ex: R = list(ex.map(make, names))
    f = OUT / 'list.json'; L = json.load(open(f, encoding='utf8')) if f.exists() else {}       # read just before writing: the voices are somebody else's part
    for n, e, _ in R: L.setdefault('music' if P[n]['kind'] == 'music' else 'sfx', {})[n.removeprefix('music_')] = e
    f.write_text(json.dumps(L, ensure_ascii=False, separators=(',', ':')).replace('},"', '},\n"').replace('{"sfx":{', '{"sfx":{\n'), encoding='utf8'); print(len(R), 'sounds built;', 'needing more than 1 dB from the player:', ', '.join(f"{n} {e['db']}" for n, e, _ in R if e['db'] > 1) or 'none')
