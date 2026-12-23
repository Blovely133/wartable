# Shared by score.py, build.py and check.py: reading sound files, loudness (ITU-R BS.1770), true peak, and what happens when inside a sound.
import subprocess, numpy as np
from scipy.signal import lfilter, resample_poly, butter, sosfiltfilt, find_peaks
SR = 44100
db = lambda x: 20 * np.log10(np.maximum(np.abs(x), 1e-9))
amp = lambda d: 10 ** (d / 20)

def read(path, sr=SR):
    """Any sound file as float32 [samples, channels], decoded by ffmpeg as a browser would. Never ask it to turn mono into stereo: it takes 3 dB off."""
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 'wav', '-c:a', 'pcm_f32le', '-ar', str(sr), '-'], capture_output=True); o = p.stdout; f, d = o.find(b'fmt '), o.find(b'data')
    if p.returncode or d < 0 or len(o) < d + 16: raise ValueError(f'{path}: {p.stderr.decode(errors="replace").strip()[:200] or "no audio"}')
    ch = o[f + 10]; x = np.frombuffer(o, np.float32, (len(o) - d - 8) // (4 * ch) * ch, d + 8); return x.reshape(-1, ch).copy()

def mono(x):
    """Fold to one channel without letting the sides cancel each other: when they fight, keep the louder one."""
    if x.ndim == 1 or x.shape[1] == 1: return x.reshape(-1)
    l, r = x[:, 0], x[:, 1]; m = (l + r) / 2; e = (np.mean(l ** 2) + np.mean(r ** 2)) / 2
    return m if np.mean(m ** 2) > .35 * e else (l if np.mean(l ** 2) >= np.mean(r ** 2) else r)

def highpass(x, hz=35, order=2, sr=SR): return sosfiltfilt(butter(order, hz, 'high', fs=sr, output='sos'), x, axis=0, padlen=min(len(x) - 1, sr // 4)).astype(np.float32)

def _k(sr):
    # the two filters of BS.1770, for any sample rate
    def shelf(f, g, q): a = 10 ** (g / 40); w = 2 * np.pi * f / sr; al = np.sin(w) / (2 * q); c = np.cos(w); s = 2 * np.sqrt(a) * al; return np.array([a * ((a + 1) + (a - 1) * c + s), -2 * a * ((a - 1) + (a + 1) * c), a * ((a + 1) + (a - 1) * c - s)]), np.array([(a + 1) - (a - 1) * c + s, 2 * ((a - 1) - (a + 1) * c), (a + 1) - (a - 1) * c - s])
    def hp(f, q): w = 2 * np.pi * f / sr; al = np.sin(w) / (2 * q); c = np.cos(w); return np.array([(1 + c) / 2, -(1 + c), (1 + c) / 2]), np.array([1 + al, -2 * c, 1 - al])
    # DeMan's fit of the standard's 48 kHz table; the high-pass there keeps b = 1, -2, 1
    f0, G, Q = 1681.9744509555319, 3.99984385397, .7071752369554193; K = np.tan(np.pi * f0 / sr); Vh = 10 ** (G / 20); Vb = Vh ** .499666774155; a0 = 1 + K / Q + K * K
    b1 = np.array([Vh + Vb * K / Q + K * K, 2 * (K * K - Vh), Vh - Vb * K / Q + K * K]) / a0; a1 = np.array([1, 2 * (K * K - 1) / a0, (1 - K / Q + K * K) / a0])
    f0, Q = 38.13547087613982, .5003270373238773; K = np.tan(np.pi * f0 / sr); a0 = 1 + K / Q + K * K; return (b1, a1), (np.array([1., -2., 1.]), np.array([1, 2 * (K * K - 1) / a0, (1 - K / Q + K * K) / a0]))
_K = {}
def _power(x, sr=SR):
    if sr not in _K: _K[sr] = _k(sr)
    x = x[:, None] if x.ndim == 1 else x; y = x.astype(np.float64)
    for b, a in _K[sr]: y = lfilter(b, a, y, axis=0)
    return (y ** 2).sum(1)

def momentary(x, sr=SR, hop=.01):
    """Loudness of each 400 ms window, in LUFS. Short sounds are measured with silence around them, as they are heard."""
    w = int(.4 * sr); x = np.pad(x, [(w, w)] + [(0, 0)] * (x.ndim - 1)); c = np.concatenate([[0], np.cumsum(_power(x, sr))]); i = np.arange(0, len(c) - w, int(hop * sr)); return -.691 + 10 * np.log10(np.maximum((c[i + w] - c[i]) / w, 1e-12))
def loudest(x, sr=SR): return float(momentary(x, sr).max())
def integrated(x, sr=SR):
    w, h = int(.4 * sr), int(.1 * sr); c = np.concatenate([[0], np.cumsum(_power(x, sr))]); i = np.arange(0, max(1, len(c) - w), h); p = (c[np.minimum(i + w, len(c) - 1)] - c[i]) / w; L = lambda v: -.691 + 10 * np.log10(np.maximum(v, 1e-12))
    g = p[L(p) > -70]; g = g[L(g) > L(g.mean()) - 10] if len(g) else p; return float(L(g.mean()))

def truepeak(x): return float(db(np.abs(resample_poly(x, 4, 1, axis=0)).max()))

def env(m, win=.004, hop=.001, sr=SR):
    """RMS envelope of a mono sound, one value per millisecond, centred on its time."""
    w = max(1, int(win * sr)); c = np.concatenate([[0], np.cumsum(np.pad(m.astype(np.float64), (w // 2, w))**2)]); i = (np.arange(0, len(m), hop * sr)).astype(int); return np.sqrt(np.maximum((c[i + w] - c[i]) / w, 0))

def shape(m, sr=SR):
    """What happens in a mono sound: when it starts, when it first gets within 6 dB of its loudest (the hit), when it ends (seconds); how many separate events it holds; how loud its background is against its loudest moment (dB)."""
    e = env(m, .004, sr=sr); s = env(m, .02, sr=sr); E, S = db(e / max(e.max(), 1e-9)), db(s / max(s.max(), 1e-9)); on = int(np.argmax(E > -26)); loud = np.where(S > -40)[0]
    pk, _ = find_peaks(np.concatenate([[-90], np.maximum(S, -60), [-90]]), height=-14, prominence=8, distance=80); fall = np.where(S[int(np.argmax(S)):] < -20)[0]
    return dict(on=on / 1000, hit=int(np.argmax(E > -6)) / 1000, peak=int(np.argmax(s)) / 1000, end=(loud[-1] + 1) / 1000 if len(loud) else 0, fall=(fall[0] if len(fall) else len(S) - int(np.argmax(S))) / 1000, events=len(pk), at=[(int(v) - 1) / 1000 for v in pk], floor=float(np.percentile(S, 8)), pre=float(S[:max(1, on - 15)].max()) if on > 20 else -90., tail=float(np.median(S[-30:])))

def parts(m, one, sr=SR):
    """Where the sound is inside a take, as [start, end] in seconds. A take asked for one event often holds two or three with quiet between them: then each of them is offered by itself as well."""
    s = env(m, .02, sr=sr); S = db(s / max(s.max(), 1e-9)); live = np.where(S > -42)[0]; a, b = int(live[0]), int(live[-1]) + 1; out = [(a, b)]
    if one:
        pk, _ = find_peaks(np.concatenate([[-90], np.maximum(S, -70), [-90]]), height=-20, prominence=12, distance=110); pk = pk - 1; cut = [a] + [int(p + np.argmin(S[p:q])) for p, q in zip(pk, pk[1:]) if S[p:q].min() < min(S[p], S[q]) - 14 and S[p:q].min() < -22] + [b]
        if len(cut) > 2: out += [(p, q) for p, q in zip(cut, cut[1:]) if q - p > 60 and S[p:q].max() > -16]
    return [(max(0, p - 12) / 1000, min(len(S), q + 25) / 1000) for p, q in out]
