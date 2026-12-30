"""The nine likenesses that come up beside a hero when a thing from the shop does something: idol, candle, bell, frog, crown, link, owl, flag, heart. Nine finished sculpts go in, the four files the game loads come out.

    python tools/art/signs.py [folder]        folder: where idol.pkl, candle.pkl ... lie, else out/signs in WARTABLE_ART
    python tools/art/signs.py [folder] -l     only says what is there, how big it is and what is wrong with it. Writes nothing

Needs ASTCENC, half a minute. WARTABLE_ASSETS: another folder than assets/ of this copy. The same sculpts always give the same bytes.
A sculpt is a plain dict: V n x 3 (as in LIKE in js/things.js: about one high, its middle in the origin, its face to +z), N n x 3, U n x 2 (0 to 1 in its own picture, v down), I t x 3, part n (which part moves: 0 stays, 1 wax, 2 flame, 3 clapper, 4 jaw, 5 eye, 6 key, 7 hind leg, 13 the foot on it, 8 to 11 the crystals in the order they light up,
12 stays still while the rest leans, 20 cloth, painted light: the colour of the side is multiplied with it), tex 512 x 512 x 4 (link: 256) and pivot, the numbers its motion needs (PIVOT below, pins() in js/things.js). What can be measured on the sculpt itself (where the flame begins, how far a clapper gets, how far apart links hang, where the mouth is) is measured here if pivot does not say it.
All nine share ONE picture of 2048 x 1024: four fields of 512 x 512 above, four of 448 x 512 and the link below. Its fourth layer: below 128 metal and shine (0 dull, 127 polished), above it light of its own. The game reads it as it is, without turning it into linear light.
signs.json: for each kind n points and t corners, where they begin in signs.bin (p places, nm normals with twice the part as fourth, uv, i), s and c: place = p / 32767 * s + c, and pin. sums: the game holds what it gets against them (loadSigns) and leaves alone what does not belong together."""
import gzip, io, json, os, pickle, struct, subprocess, sys
import paths as _P
import numpy as np, cv2
from PIL import Image
W, H, BLOCK, LEAST = 2048, 1024, '8x8', .08          # LEAST: light of its own weaker than that is none
FIELD = dict(idol=(0, 0, 512, 512), bell=(512, 0, 512, 512), frog=(1024, 0, 512, 512), crown=(1536, 0, 512, 512), owl=(0, 512, 448, 512), heart=(448, 512, 448, 512), candle=(896, 512, 448, 512), flag=(1344, 512, 448, 512), link=(1792, 512, 256, 256)); KINDS = ['idol', 'candle', 'bell', 'frog', 'crown', 'link', 'owl', 'flag', 'heart']
MOST = dict(candle=1600, flag=1200, link=450); PARTS = dict(idol={0, 4}, candle={0, 1, 2}, bell={0, 3, 12}, frog={0, 6, 7, 13}, crown=None, link={0}, owl={0, 5}, flag={0, 20}, heart={0}); PIVOT = dict(idol=['jaw'], candle=['wax'], bell=['hang', 'clap'], frog=['key', 'hip', 'heel', 'swing', 'open', 'floor'], owl=['eye'], flag=['cloth'])
FP = os.environ.get('WARTABLE_ASSETS', _P.SITE + '/assets').replace('\\', '/') + '/fp'
def cut(o, name):
    """its points in the order in which the triangles use them; points that are the same become one"""
    I = np.asarray(o['I'], np.int64).ravel(); A = np.concatenate([np.asarray(o['V'], float), np.asarray(o['N'], float), np.asarray(o['U'], float), np.asarray(o['part'], float).reshape(-1, 1)], 1); _, keep, mp = np.unique(np.round(A, 6), axis=0, return_index=True, return_inverse=True); I = keep[mp.ravel()[I]]
    _, first = np.unique(I, return_index=True); vs = I[np.sort(first)]; to = np.full(len(A), -1); to[vs] = np.arange(len(vs)); I = to[I]; A = A[vs]; part = np.round(A[:, 8] * 2) / 2; g = (part > 7.9) & (part < 15); step = np.unique(part[g])
    if name == 'crown' and len(step): part[g] = 8 + np.floor(np.searchsorted(step, part[g]) * 8 / len(step)) / 2          # its crystals share the time from 8 to 12, in the order their numbers have
    return A[:, :3], A[:, 3:6], A[:, 6:8], part, I
def pins(name, V, U, part, I, tex, piv):
    """the numbers of its motion, and what is wrong with them"""
    bad = [f'pivot says nothing about {k}' for k in PIVOT.get(name, []) if k not in piv]; q = {k: ([float(x) for x in np.ravel(v)] if np.ndim(v) else float(v)) for k, v in piv.items()}; at = lambda p: V[np.abs(part - p) < .1]; h, w = tex.shape[:2]; lit = tex[np.clip((U[:, 1] * h).astype(int), 0, h - 1), np.clip((U[:, 0] * w).astype(int), 0, w - 1), 3] > 140
    if name == 'idol':
        q.setdefault('jaw', .1); j = at(4)
        if 'mouth' not in q and len(j): q['mouth'] = [j[:, 1].max() - .3 * q['jaw'], j[:, 2].max() * .95]
    if name == 'candle':
        f = V[(np.abs(part - 2) < .1) & lit]; f = f if len(f) > 3 else at(2); x = at(1)
        if len(x): q.setdefault('wax', [x[:, 1].min(), x[:, 1].max()]); q.setdefault('sink', (q['wax'][1] - q['wax'][0]) * .72)
        if len(f): q.setdefault('flame', [f[:, 1].min(), f[:, 1].max()]); q.setdefault('wick', [(f[:, 0].min() + f[:, 0].max()) / 2, (f[:, 2].min() + f[:, 2].max()) / 2])
        if len(x) and len(f) and 'wax' in q and not q['wax'][0] < q['wax'][1] <= q['flame'][1]: bad.append('the wax does not end below the flame')
    if name == 'bell' and 'clap' in q and 'wall' not in q:          # how far the clapper gets before it stands in the bell: its points turned about their hook, held against what stands round them at the same height
        c, b = at(3) - [0, q['clap'], 0], at(0); q['wall'] = .15
        for a in np.arange(.15, .56, .02):
            free = True
            for k in (a, -a):
                for x, y in zip(c[:, 0] * np.cos(k) - c[:, 1] * np.sin(k), c[:, 0] * np.sin(k) + c[:, 1] * np.cos(k) + q['clap']): r = np.hypot(*b[np.abs(b[:, 1] - y) < .05][:, [0, 2]].T); r = r[r > .05]; free &= not len(r) or abs(x) < np.quantile(r, .1)
            if not free: break
            q['wall'] = round(float(a), 3)
    if name == 'link' and 'h' in q: q['step'] = q.pop('h')
    if name == 'link': n = V[np.abs(V[:, 0]) < .12 * np.ptp(V[:, 0])]; q.setdefault('step', round(float(np.abs(n[:, 1]).min() * 2 + .01), 3))
    if name == 'flag' and 'cloth' in q and q['cloth'][0] < q['cloth'][1]: q['cloth'] = q['cloth'][::-1]
    if name == 'flag': q.setdefault('roll', .04); q.setdefault('gain', 1.); q.pop('bar', 0)
    q.pop('gems', 0)
    return {k: [round(float(x), 4) for x in v] if isinstance(v, list) else round(float(v), 4) for k, v in q.items()}, bad
def check(name, V, N, U, part, I, tex, bad):
    """what the game cannot forgive. Everything here is only said, the eye decides"""
    T = I.reshape(-1, 3); lo, hi = V.min(0), V.max(0); _, w = np.unique(np.round(V, 4), axis=0, return_inverse=True); e = w.ravel()[np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])]; e = e[e[:, 0] != e[:, 1]]; _, n = np.unique(np.sort(e, 1), axis=0, return_counts=True); open_ = int((n == 1).sum()); have = set(np.unique(part).tolist())
    if not all(np.isfinite(a).all() for a in (V, N, U)): bad.append('a number that is none')
    if open_: bad.append(f'{open_} open edges')
    if np.abs(hi + lo).max() / 2 > .08: bad.append('its middle is not in the origin: ' + ' '.join(f'{v:.2f}' for v in (hi + lo) / 2))
    if not .6 <= (hi - lo).max() <= 1.3: bad.append(f'{(hi - lo).max():.2f} large, about one was agreed')
    if U.min() < -1e-4 or U.max() > 1.0001: bad.append('reaches out of its picture')
    if len(T) > MOST.get(name, 2600): bad.append(f'{len(T)} triangles, {MOST.get(name, 2600)} agreed')
    if name == 'crown' and len(have) < 4 or name != 'crown' and have != PARTS[name]: bad.append(f'has the parts {sorted(have)}, not {sorted(PARTS[name] or {0, 8, 9, 10, 11})}')
    torn = int((np.ptp(part[T], axis=1) > .1).sum()); flat = int((np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1) < 1e-9).sum()); face = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); back = float(((face * N[T].mean(1)).sum(1) < 0).mean())
    if torn: bad.append(f'{torn} triangles between two parts: they will be pulled long')
    if flat: bad.append(f'{flat} triangles without any size')
    if back > .05: bad.append(f'{back:.0%} of its triangles look the other way than their normals')
    side = 256 if name == 'link' else 512
    if tex.shape[:2] != (side, side): bad.append(f'its picture is {tex.shape[1]} x {tex.shape[0]}, {side} agreed')
    a = tex[..., 3]; lit = float((a > 127.5 + 127.5 * LEAST).mean()); near = float(((a > 124) & (a <= 127.5 + 127.5 * LEAST)).mean())
    if near > .02: bad.append(f'{near:.0%} of its picture lies between polished and glowing')
    print(f'{name:7s} {len(T):5d} triangles {len(V):5d} points   {hi[0]-lo[0]:.2f} wide {hi[1]-lo[1]:.2f} high {hi[2]-lo[2]:.2f} deep   {lit:.1%} of its picture glows   parts ' + ' '.join(f'{p:g}' for p in sorted(have)) + (f'\n        LOOK: {"; ".join(bad)}' if bad else ''))
def spread(tex, U, I):
    """what lies between the islands takes the paint of the nearest one: in the small versions nothing foreign bleeds in"""
    h, w = tex.shape[:2]; on = np.zeros((h, w), np.uint8)
    for t in (U[I.reshape(-1, 3)] * [w, h] - .5): cv2.fillConvexPoly(on, np.int32(np.round(t * 16)), 1, cv2.LINE_8, 4)
    if not on.any(): return tex
    _, lab = cv2.distanceTransformWithLabels(1 - on, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); at = np.zeros(lab.max() + 1, np.int64); k = np.flatnonzero(on); at[lab.ravel()[k]] = k; return tex.reshape(-1, 4)[at[lab.ravel()]].reshape(h, w, 4)
def layers(tex):
    """colour in linear light, shine and light of its own as two layers. In one layer the way from dull to glowing leads over polished, which draws a bright line round every light as soon as the picture is made smaller"""
    f = tex.astype(np.float32) / 255; c = np.where(f[..., :3] > .04045, ((f[..., :3] + .055) / 1.055) ** 2.4, f[..., :3] / 12.92); g = np.maximum(f[..., 3] * 2 - 1, 0); s = np.minimum(f[..., 3] * 2, 1); g[g < LEAST] = 0; s[f[..., 3] > .5] = 0; return np.dstack([c, s, g]).astype(np.float32)
less = lambda L, w, h: np.dstack([cv2.resize(L[..., i], (w, h), interpolation=cv2.INTER_AREA) for i in range(L.shape[2])])
def paint(L):
    """one picture out of the layers, the fourth in 32 steps, none of them at the border"""
    c = np.maximum(L[..., :3], 0); c = np.where(c > .0031308, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055, c * 12.92) * 255; s, g = L[..., 3], L[..., 4]; a = np.where(g >= LEAST, 135 + np.round(np.clip(g, 0, 1) * 15) * 8, 1 + np.round(np.clip(s, 0, 1) * 15) * 8); return np.uint8(np.clip(np.dstack([c, a]) + .5, 0, 255))
def press(m, back=False):
    """one picture through astcenc, back as well: what the headset will see"""
    t = f'{_P.TMP}/signs{os.getpid()}'
    try:
        Image.fromarray(m).save(t + '.png'); subprocess.run([_P.ASTC, '-cl', t + '.png', t + '.astc', BLOCK, '-medium', '-silent'], check=True); b = open(t + '.astc', 'rb').read()[16:]
        if back: subprocess.run([_P.ASTC, '-dl', t + '.astc', t + '_.png', '-silent'], check=True); return b, np.asarray(Image.open(t + '_.png').convert('RGBA'))
        return b, None
    finally:
        for x in ('.png', '.astc', '_.png'):
            if os.path.exists(t + x): os.remove(t + x)
def total(b):
    """sum() in js/things.js: over the file as whole numbers of 32 bits"""
    b = bytes(b); h = len(b)
    for w in np.frombuffer(b, '<u4', len(b) >> 2).tolist(): h = ((h ^ w) * 16777619) & 0xffffffff
    return h
def main(folder, only=False):
    blob = bytearray(); kinds = []; sheet = np.zeros((H, W, 5), np.float32)
    def add(a):
        while len(blob) % 4: blob.append(0)
        o = len(blob); blob.extend(np.ascontiguousarray(a).tobytes()); return o
    for name in KINDS:
        o = pickle.load(open(f'{folder}/{name}.pkl', 'rb')); tex = np.asarray(o['tex'], np.uint8); V, N, U, part, I = cut(o, name); pin, bad = pins(name, V, U, part, I, tex, o.get('pivot') or {}); check(name, V, N, U, part, I, tex, bad); print('        ' + ', '.join(f'{k} {v}' for k, v in pin.items())) if pin else None
        if only: continue
        x, y, w, h = FIELD[name]; L = layers(spread(tex, U, I)); L = L if L.shape[:2] == (h, w) else less(L, w, h); sheet[y:y + h, x:x + w] = L; n = len(V); c = (V.max(0) + V.min(0)) / 2; s = float(np.abs(V - c).max()) * 1.0001; p = np.zeros((n, 4), np.int16); p[:, :3] = np.round((V - c) / s * 32767); q = np.zeros((n, 4), np.int8); q[:, :3] = np.round(N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6) * 127); q[:, 3] = np.round(part * 2)
        u = (np.clip(U, [.5 / w, .5 / h], [1 - .5 / w, 1 - .5 / h]) * [w, h] + [x, y]) / [W, H]; kinds.append(dict(name=name, n=n, t=len(I), p=add(p), nm=add(q), uv=add(np.uint16(np.round(u * 65535))), i=add(I.astype(np.uint16)), s=round(s, 6), c=[round(float(v), 5) for v in c], pin=pin))
    if only: return
    while len(blob) % 4: blob.append(0)
    b = io.BytesIO(); Image.fromarray(paint(sheet)).save(b, 'WEBP', quality=84, alpha_quality=100, method=6, exact=True); webp = b.getvalue(); lv = []; data = bytearray(); L = sheet; back = None
    while True:
        h, w = L.shape[:2]; z, seen = press(paint(L), w == W); back = seen if seen is not None else back; lv.append([w, h, len(data), len(z)]); data += z
        if w == h == 1: break
        L = less(L, max(1, w // 2), max(1, h // 2))
    head = json.dumps(dict(block=BLOCK, levels=lv)).encode(); head += b' ' * ((4 - len(head) % 4) % 4); astc = struct.pack('<I', len(head)) + head + bytes(data); away = np.abs(back.astype(int) - np.asarray(Image.open(io.BytesIO(webp)).convert('RGBA'))).mean((0, 1))
    if away.max() > 12: raise SystemExit(f'the two pictures do not show the same: {away}')
    J = dict(v=1, side=[W, H], sums=dict(webp=total(webp), astc=total(astc), bin=total(blob)), away=round(float(away.max()), 1), kinds=kinds); zip_ = lambda d: gzip.compress(bytes(d), 9, mtime=0); files = {'signs.webp': webp, 'signs.astc.gz': zip_(astc), 'signs.bin.gz': zip_(blob), 'signs.json': json.dumps(J, separators=(',', ':')).encode()}
    os.makedirs(FP, exist_ok=True)          # all four change in the same moment, when everything is ready
    for f, d in files.items(): open(f'{FP}/{f}.new', 'wb').write(d)
    for f in files: os.replace(f'{FP}/{f}.new', f'{FP}/{f}')
    size = {f: len(d) for f, d in files.items()}; print(f'{sum(k["t"] for k in kinds) // 3} triangles, {sum(k["n"] for k in kinds)} points; ' + ', '.join(f'{f} {n}' for f, n in size.items()) + f'; a headset loads {sum(n for f, n in size.items() if f != "signs.webp")} bytes, others {sum(n for f, n in size.items() if f != "signs.astc.gz")}; the two pictures differ by {away.max():.1f} of 255 in the middle')
if __name__ == '__main__': a = [x for x in sys.argv[1:] if x[0] != '-']; main((a[0] if a else _P.OUT + '/signs').replace('\\', '/'), '-l' in sys.argv)
