"""The spoken lines. raw/ holds three designed voices for each speaker (make.mjs), every one reading all of that speaker's lines from prompts.mjs in one go.
  py -3.12 tools/sounds/voices.py             cuts the chosen takes into lines: assets/sfx/voice/<who>_<key>.mp3 and the "voice" part of assets/sfx/list.json (add names for just those)
  py -3.12 tools/sounds/voices.py audition    the numbers behind the choice, for every take (add names for just those; about half an hour for all, seven minutes with EARS=small.en)
  py -3.12 tools/sounds/voices.py check       reads every finished clip back on its own and compares the words, the length and the level
Needs ffmpeg, node, numpy and scipy. Reading back needs faster-whisper: large-v3 on the CPU, or EARS=small.en for a quick look."""
import ctypes, json, os, re, subprocess, sys, time, numpy as np
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
from scipy.ndimage import maximum_filter1d
from scipy.signal import butter, lfilter, sosfilt, resample_poly
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); RAW, SFX = HERE + '/raw', os.path.abspath(HERE + '/../../assets/sfx').replace('\\', '/'); OUT, LIST = SFX + '/voice', SFX + '/list.json'
# speaker: the take, how many semitones lower to play it, and what each line in prompts.mjs is for. Behind it the reason, in audition's numbers; every take has all its words.
CAST = {
    'garrun': (1, 0, 'start cast kill ult taunt death win'),                                        # 57 Hz, slow and dry: a word rings on for 84 ms, in take 3 for 271. Take 2 hurries more
    'wrenna': (1, 0, 'start cast kill taunt ult death win'),                                        # the brightest: 272 Hz, the others 225 and 245. Take 2 has a click, take 3 breaks off its last word
    'cindra': (2, 0, 'start cast kill ult taunt death win'),                                        # the lowest and roughest: 147 Hz, the others 187 and 167. Take 3 breaks off its last word
    'maelis': (1, 0, 'start taunt kill ult cast death win'),                                        # the only one with silent pauses (-62 dB); the others gasp in them (-30, -35)
    'sable': (2, 0, 'start cast kill ult taunt death win'),                                         # the most even: lines within 1.3 LU, the others 5.6 and 4.4
    'solenne': (3, 0, 'start kill cast ult taunt death win'),                                       # silent pauses (-66 dB, the others -16 and -22) and every word clear. Take 1 wails: 298 Hz, lines 16 LU apart
    'tamaya': (3, 0, 'start cast kill ult taunt death win'),                                        # bright and lively: 394 Hz. Take 1 is a child (479 Hz, 10 LU apart), take 2 is calmer (306 Hz)
    'zeus': (2, 2, 'start cast kill ult taunt death win'),                                          # the only deep one: 117 Hz, the others 197 and 172, and they shout extra words. Two semitones make it 105
    'claudia': (2, 0, 'start cast kill ult taunt death win'),                                       # every word clear and the most even: 276 Hz, lines within 3.9 LU. Take 1 is a child (424 Hz) who swallows words, take 3 is 7.2 LU apart
    'marina': (3, 0, 'start cast kill ult taunt death win'),                                        # every word clear, 190 Hz, silent pauses (-44 dB). Take 1 breaks off its last word, take 2 says "they're". The first order (voice_marina_first*) sang and echoed
    'gigi': (2, 0, 'start cast kill ult taunt death win'),                                          # silent pauses (-56 dB, the others -30 and -24) and the most even: 216 Hz, lines within 3.8 LU, the others 10.4 and 7.3
    'rowan': (1, 0, 'start cast kill ult taunt death win'),                                         # 60 Hz, silent pauses (-69 dB) and every line whole. Take 2 breaks off its last word, take 3 rings on for 317 ms
    'bones': (2, 0, 'start cast kill ult taunt death win fire water earth air all'),                # every word clear, 107 Hz, dry (a line dies away in 94 ms) and more a gentleman telling a story than a ghost. Take 1 hurries and its lines are nearly 10 LU apart, take 3 rings on for 227 ms and has noise in its pauses (-17 dB)
    'herald': (2, 0, 'begin first slain fallen double triple tower_theirs tower_ours boss victory defeat'),  # the most even: lines within 1.5 LU. Take 1 breaks off its last word, take 3 echoes (520 ms)
}
DROP = {('cindra', 2): [14.6]}                                                                      # seconds: a loud gasp that is no part of "I only burn lower."
PAUSE = {'tamaya': .3, 'bones': .5}                                                                 # the longest pause left inside a line: her "Three, two, oops!" took nearly four seconds, and he lets a whole one go by before he is rude
ROUND = {'bones': (600, 8)}                                                                         # a creaking voice is a row of sharp pulses that the limiter would press on one by one. All-pass filters (Hz, how many) move the frequencies a little apart in time: the same sound, rounder pulses
SR, HOP, LUFS, PEAK = 44100, 110, -17., -1.5; H = HOP / SR; amp = lambda d: 10 ** (d / 20)

def script(): return json.loads(subprocess.run(['node', '--input-type=module', '-e', f"import {{ VOICES }} from 'file:///{HERE}/prompts.mjs'; console.log(JSON.stringify(Object.fromEntries(VOICES.map(v => [v.name, v.lines]))))"], capture_output=True, check=True).stdout.decode('utf8'))
def read(f): return np.frombuffer(subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).astype(float)
def loudness(y):
    """Integrated loudness in LUFS (ITU-R BS.1770, one channel)."""
    K = np.tan(np.pi * 1681.974450955533 / SR); V = amp(3.999843853973347); B, Q = V ** .4996667741545416, .7071752369554196; a = 1 + K / Q + K * K; z = lfilter(np.array([V + B * K / Q + K * K, 2 * (K * K - V), V - B * K / Q + K * K]) / a, [1, 2 * (K * K - 1) / a, (1 - K / Q + K * K) / a], y)
    K, Q = np.tan(np.pi * 38.13547087602444 / SR), .5003270373238773; a = 1 + K / Q + K * K; z = lfilter([1, -2, 1], [1, 2 * (K * K - 1) / a, (1 - K / Q + K * K) / a], z)
    n, h = int(.4 * SR), int(.1 * SR); c = np.concatenate([[0], np.cumsum(np.pad(z, (0, max(0, n - len(z)))) ** 2)]); i = np.arange(0, len(c) - n, h); p = (c[i + n] - c[i]) / n; L = lambda v: -.691 + 10 * np.log10(np.maximum(v, 1e-12)); g = p[L(p) > -70]; return float(L(g[L(g) > L(g.mean()) - 10].mean())) if len(g) else -99.
def peak(y): return float(20 * np.log10(np.abs(resample_poly(y, 4, 1)).max() + 1e-9))
def meter(y):
    """The same two numbers by ffmpeg's EBU R128 meter: a second opinion for check. On a line of a second and a half the two can differ by .4, because they lay their 400 ms windows differently."""
    t = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'ebur128=peak=true', '-f', 'null', '-'], input=y.astype(np.float32).tobytes(), capture_output=True).stderr.decode(errors='replace')
    return tuple(float(re.findall(p, t)[-1]) for p in (r'I:\s+(-?[\d.]+|-?inf) LUFS', r'Peak:\s+(-?[\d.]+|-?inf) dBFS'))

# finding the lines
def level(x): n = int(.01 * SR); c = np.concatenate([[0], np.cumsum(np.pad(x, (n // 2, n)) ** 2)]); i = np.arange(0, len(x), HOP); return 10 * np.log10(np.maximum(c[i + n] - c[i], 0) / n + 1e-10)
def pieces(e):
    """The stretches of sound as [first, last, breath or stray noise?, peak against the speech]. An edge runs down to near silence, or to the lowest point before the level climbs again."""
    fl, sp = max(-90, np.percentile(e, 3)), np.percentile(e, 90); hi, lo = max(fl + 9, sp - 42), max(fl + 5, sp - 58); out = []
    def run(i, step):
        best = i
        while 0 <= i < len(e) and e[i] > lo and e[i] < e[best] + 8: best = i if e[i] < e[best] else best; i += step
        return i if 0 <= i < len(e) and e[i] <= lo else best
    for a, b in np.flatnonzero(np.diff(np.concatenate([[0], (e > hi).astype(int), [0]]))).reshape(-1, 2):
        if out and b <= out[-1][1]: continue
        a = max(run(a, -1), out[-1][1] if out else 0); b = run(b - 1, 1) + 1; pk = e[a:b].max() - sp
        gap = (a - out[-1][1]) * H if out else 9
        if gap < .1 and not out[-1][2] and ((b - a) * H < .12 or pk < -36 and gap < .02): out[-1][1] = b; continue      # the puff that ends an "up" or a "blink", and the very last of a fading word
        if gap < .04 and out[-1][2] and (out[-1][1] - out[-1][0]) * H < .12: a = out.pop()[0]                           # a soft "ooh" creeps in
        out.append([a, b, bool(pk < -15 and (b - a) * H > .15 or pk < -36), pk])
    return out, sp
syllables = lambda s: sum(max(1, len(re.findall('[aeiouy]+', re.sub(r'(?<=[^aeiou])e\b|es\b', '', w)))) for w in re.findall("[a-z']+", s.lower()))
def split(x, lines, drop=()):
    """Which pause ends which line. Phrases, parted at the punctuation, are laid over the stretches of sound so that lengths fit syllables: a pause inside a phrase costs, one between lines pays, one at a comma is free."""
    P, sp = pieces(level(x)); S = [p for p in P if not p[2] and not any(p[0] * H < t < p[1] * H for t in drop)]; m = len(S); ph = [(syllables(q) + 1.2, k) for k, l in enumerate(lines) for q in re.split(r'[,.?!]+\s*', l) if q.strip()]; n = len(ph); end = [i == n - 1 or ph[i + 1][1] != ph[i][1] for i in range(n)]
    per = sum(p[1] - p[0] for p in S) / sum(q[0] for q in ph); gap = [min((S[j + 1][0] - S[j][1]) * H, 1.2) for j in range(m - 1)] + [0]; best = np.full((n + 1, m + 1), -1e9); best[0, 0] = 0; back = {}
    for p in range(n):
        for i in range(m):
            if best[p, i] < -1e8: continue
            for q in range(p, n):
                w = per * sum(r[0] for r in ph[p:q + 1])
                for j in range(i + 1, m + 1):
                    s = best[p, i] - 1.5 * np.log(sum(S[k][1] - S[k][0] for k in range(i, j)) / w) ** 2 - 1.2 * sum(gap[i:j - 1]) + (gap[j - 1] if end[q] else 0)
                    if s > best[q + 1, j]: best[q + 1, j] = s; back[q + 1, j] = p, i
                if end[q]: break
    k, j, at = n, m, {}
    while k: p, i = back[k, j]; l = ph[p][1]; at[l] = (S[i][0] * H, at[l][1] if l in at else S[j - 1][1] * H); k, j = p, i
    return [at[k] for k in range(len(lines))], P, sp

# levelling
def even(y):
    """Leans on the words that stand far above the rest of their line (2.5 to 1 from 3 dB over its loudness, 60 ms at a time), so that the limiter has little left to do."""
    c = np.concatenate([[0], np.cumsum(np.pad(y, (int(.03 * SR), int(.03 * SR))) ** 2)]); n = 2 * int(.03 * SR); e = 10 * np.log10(np.maximum(c[n:n + len(y)] - c[:len(y)], 0) / n + 1e-10); g = -.6 * np.maximum(e - loudness(y) - 3, 0)[::HOP]; w = np.hanning(17); return y * amp(np.interp(np.arange(len(y)), np.arange(len(g)) * HOP, np.convolve(np.pad(g, 8, 'edge'), w / w.sum(), 'valid')))
def shorten(y, most):
    """Takes the middle out of pauses that are longer than most seconds; both ends of the cut are silence."""
    e = level(y); off = np.flatnonzero(np.diff(np.concatenate([[0], (e < e.max() - 55).astype(int), [0]]))).reshape(-1, 2)
    for a, b in off[::-1]:
        if 0 < a and b < len(e) and (b - a) * H > most: m, k = (a + b) // 2 * HOP, int(((b - a) * H - most) / 2 * SR); y = np.concatenate([y[:m - k], y[m + k:]])
    return y
def limit(y, top):
    """Holds the true peak under top (dB): looks 3 ms ahead, lets go over about 80 ms."""
    B = 32; n = -(-len(y) // B); p = np.abs(resample_poly(np.pad(y, (0, n * B - len(y))), 4, 1)).reshape(n, -1).max(1); r = maximum_filter1d(np.maximum(20 * np.log10(np.maximum(p, 1e-9)) - top, 0), 9)
    for i in range(1, n): r[i] = max(r[i], r[i - 1] * .991)
    r = np.convolve(np.pad(r, 2, 'edge'), [.1, .2, .4, .2, .1], 'valid'); return y * amp(-np.interp(np.arange(len(y)), np.arange(n) * B + B / 2, r))
def clip(x, a, b, before, after):
    """One line out of a take: 12 ms of lead-in, the tail down to silence, short fades. A last word that the take itself broke off gets a longer one."""
    y = x[int(max(a - .012, before) * SR):int(min(b + .03, after) * SR)].copy(); e = level(y); f, g = int(.006 * SR), int((.09 if e[-8:-3].max() > e.max() - 40 else .045) * SR); y[:f] *= .5 - .5 * np.cos(np.pi * np.arange(f) / f); y[-g:] *= .5 + .5 * np.cos(np.pi * np.arange(1, g + 1) / g); return y
def lower(y, semitones):
    """Slower and deeper together, like a tape: the one way down that adds nothing of its own."""
    r = Fraction(2 ** (semitones / 12)).limit_denominator(60); return resample_poly(y, r.numerator, r.denominator)
def rounder(y, hz, n):
    c = np.tan(np.pi * hz / SR); c = (c - 1) / (c + 1)
    for _ in range(n): y = lfilter([c, 1], [1, c], y)
    return y
def finish(y, f):
    """Level, limit, encode, then measure what comes back out of the file, because mp3 moves the peaks a little."""
    top, aim, gain = PEAK - .4, LUFS, LUFS - loudness(y)
    for i in range(6):
        for _ in range(4): z = limit(y * amp(gain), top); gain += aim - loudness(z)                 # the limiter takes a little loudness with it, and so does mp3
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '64k', '-compression_level', '0', '-map_metadata', '-1', '-id3v2_version', '0', '-fflags', '+bitexact', '-flags:a', '+bitexact', f], input=z.astype(np.float32).tobytes(), check=True); x = read(f); l, p = loudness(x), peak(x)
        if abs(l - LUFS) < .15 and p <= PEAK: break
        aim += LUFS - l; top -= max(0, p - PEAK + .1)
    return l, p, peak(y) + gain - peak(z)
def make(names):
    lines, voice, hp = script(), json.load(open(LIST, encoding='utf8')).get('voice', {}) if names else {}, butter(2, 70, 'high', fs=SR, output='sos'); os.makedirs(OUT, exist_ok=True)
    def speak(who):
        take, down, keys = CAST[who]; x = read(f'{RAW}/voice_{who}_{take}.mp3'); at = split(x, lines[who], DROP.get((who, take), ()))[0]; x = sosfilt(hp, x); keys = keys.split(); assert len(keys) == len(at) == len(set(keys)), who; voice[who] = {}
        for k, (key, (a, b)) in enumerate(zip(keys, at)):
            y = clip(x, a, b, at[k - 1][1] if k else 0, at[k + 1][0] - .004 if k < len(at) - 1 else len(x) / SR); y = shorten(y, PAUSE[who]) if who in PAUSE else y; y = lower(y, down) if down else y; y = rounder(y, *ROUND[who]) if who in ROUND else y; l, p, r = finish(even(y), f'{OUT}/{who}_{key}.mp3'); voice[who][key] = dict(s=round(len(y) / SR, 2), t=lines[who][k]); print(f'{who + "_" + key:20} {a:6.2f}-{b:5.2f} s of take {take}, {len(y) / SR:4.2f} s {l:6.1f} LUFS {p:5.1f} dB peak (limiter {-r:4.1f})  {lines[who][k]}', flush=True)
    with ThreadPoolExecutor(4) as ex: list(ex.map(speak, names or CAST))
    voice = {w: voice[w] for w in CAST if w in voice}
    for f in set(os.listdir(OUT)) - {f'{w}_{k}.mp3' for w in voice for k in voice[w]}: os.remove(f'{OUT}/{f}'); print('removed', f)
    enlist(voice)
def enlist(voice):
    """build.py writes the other parts of list.json, maybe right now: change only ours, in the same layout, swap the file whole, and trust it once our part has stayed put for three looks."""
    good, look = 0, lambda: open(LIST, encoding='utf8').read() if os.path.exists(LIST) else '{}'
    for i in range(60):
        try:
            was = look(); d = json.loads(was)
            if d.get('voice') == voice:
                good += 1
                if good == 3: return print('listed', sum(map(len, voice.values())), 'lines')
                time.sleep(.5); continue
            good = 0; d['voice'] = voice; open(LIST + '.voice', 'w', encoding='utf8', newline='\n').write(json.dumps(d, ensure_ascii=False, separators=(',', ':')).replace('},"', '},\n"').replace('{"sfx":{', '{"sfx":{\n'))
            if look() == was: os.replace(LIST + '.voice', LIST)
        except (OSError, ValueError): good = 0                                                      # half written, or held open by the other one
        time.sleep(.2)
    sys.exit('could not write ' + LIST)

# judging
def ears():
    """Someone who has never seen the lines: words heard, and how sure of the least certain one. Runs only when nothing else wants the processor."""
    if os.name == 'nt': ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1), 0x40)
    from faster_whisper import WhisperModel; name = os.environ.get('EARS', 'large-v3'); m = WhisperModel(name, device='cpu', compute_type='int8', cpu_threads=8)
    def hear(y): s = list(m.transcribe(resample_poly(np.pad(y, SR // 5), 160, 441).astype(np.float32), language='en', beam_size=5, temperature=0, condition_on_previous_text=False, word_timestamps=True)[0]); return ' '.join(q.text.strip() for q in s), min([w.probability for q in s for w in q.words] or [0])
    return hear
plain = lambda s: re.sub("[^a-z' ]", ' ', re.sub(r'\b[123]\b', lambda m: ('one', 'two', 'three')[int(m[0]) - 1], s.lower())).split()
def pitch(x, e, sp, lo, hi):
    """The fundamental in the loud frames, by autocorrelation: median, 10th and 90th percentile, and the share of frames that have one (a whisper has none)."""
    x = resample_poly(x, 1, 4); sr = SR / 4; n = int(3.2 / lo * sr) | 1; w = np.hanning(n); N = 2 ** int(np.ceil(np.log2(2 * n))); rw = np.fft.irfft(np.abs(np.fft.rfft(w, N)) ** 2)[:n]; k = np.arange(int(sr / hi), min(int(sr / lo) + 1, int(n * .6))); f, loud = [], 0
    for i in range(0, len(x) - n, int(.01 * sr)):
        if e[min(int((i + n / 2) / sr / H), len(e) - 1)] < sp - 22: continue
        s = x[i:i + n]; r = np.fft.irfft(np.abs(np.fft.rfft((s - s.mean()) * w, N)) ** 2)[:n]; q = r[k] / r[0] / (rw[k] / rw[0]); loud += 1; top = np.flatnonzero((q[1:-1] > q[:-2]) & (q[1:-1] >= q[2:])) + 1
        if len(top): j = top[np.argmax(q[top] - .02 * np.log2(lo * k[top] / sr))]; f += [sr / k[j]] if q[j] > .5 else []
    return (*np.percentile(f, [50, 10, 90]), len(f) / loud) if f else (0, 0, 0, 0)
def audition(names):
    """Per take: pitch; pace; the loudest thing in the pauses against the speech (breaths, noises); how long a word rings on (echo); how loud the last word still is where the take stops; how far the lines differ in loudness; words misheard."""
    lines, hear = script(), ears()
    for who in names or CAST:
        for t in (1, 2, 3):
            x = read(f'{RAW}/voice_{who}_{t}.mp3'); e = level(x); at, P, sp = split(x, lines[who], DROP.get((who, t), ())); f = pitch(x, e, sp, *((45, 400) if who in ('garrun', 'maelis', 'sable', 'zeus', 'rowan', 'bones') else (100, 900))); talk = sum(p[1] - p[0] for p in P if not p[2]) * H
            gaps = [e[int((at[k][1] + .06) / H):int((at[k + 1][0] - .03) / H)] for k in range(len(at) - 1)]; noise = max(max(g) for g in gaps if len(g)) - sp; ring = np.median([(b - (np.flatnonzero(e[int(a / H):int(b / H)] > sp - 20)[-1] * H + int(a / H) * H)) * 1000 for a, b in at[:-1]]); stop = 10 * np.log10(np.mean(x[int(at[-1][1] * SR) - 441:int(at[-1][1] * SR)] ** 2) + 1e-10) - sp; loud = [loudness(x[int(a * SR):int(b * SR)]) for a, b in at]
            print(f'{who} {t}{" <" if CAST[who][0] == t else "  "} {f[0]:4.0f} Hz ({f[1]:.0f} to {f[2]:.0f}, {f[3] * 100:.0f}% voiced)  {sum(map(syllables, lines[who])) / talk:.1f} syl/s  pauses {noise:4.0f} dB  rings {ring:4.0f} ms  stops at {stop:4.0f} dB  lines within {max(loud) - min(loud):4.1f} LU', flush=True); sure = []
            for l, (a, b) in zip(lines[who], at):
                h, s = hear(x[int(a * SR):int(b * SR)]); sure.append(s)
                if plain(h) != plain(l): print(f'         "{l}" sounds like "{h}"', flush=True)
            print(f'         least certain word {min(sure):.2f}, on average {np.mean(sure):.2f}', flush=True)
def check(names):
    lines, hear, voice, bad = script(), ears(), json.load(open(LIST, encoding='utf8'))['voice'], 0
    for who in names or CAST:
        for l, key in zip(lines[who], CAST[who][2].split()):
            y = read(f'{OUT}/{who}_{key}.mp3'); h, sure = hear(y); loud, top = meter(y); v = voice[who][key]; e = level(y)
            wrong = [what for no, what in ((plain(h) != plain(l), f'heard "{h}"'), (v['t'] != l, 'other words in list.json'), (abs(v['s'] - len(y) / SR) > .06, f'{v["s"]} s in list.json'), (abs(loud - LUFS) > .5 or top > PEAK, 'level'), (max(e[0], e[-1]) > e.max() - 45, 'starts or ends loud')) if no]; bad += bool(wrong)
            print(f'{who + "_" + key:20} {len(y) / SR:4.2f} s {loud:6.1f} LUFS {top:5.1f} dB  {sure:.2f}  {l}', '  <<< ' + ', '.join(wrong) if wrong else '', flush=True)
    print(bad, 'to look at')
if __name__ == '__main__':
    if sys.argv[1:2] in (['audition'], ['check']): globals()[sys.argv[1]](sys.argv[2:])
    else: make(sys.argv[1:])
