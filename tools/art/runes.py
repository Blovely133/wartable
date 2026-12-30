"""The four runes that lie on the river and in the woods: hare (haste), ram's skull (fury), acorn (renewal) and coin (gold). Four finished sculpts go in, the four files the game loads come out.

    python tools/art/runes.py [folder]        folder: where rune_hare.pkl, rune_ram.pkl, rune_acorn.pkl and rune_coin.pkl lie, else out/ in WARTABLE_ART
    python tools/art/runes.py [folder] -l     only says what is there, how big it is and what is wrong with it. Writes nothing

Needs ASTCENC, half a minute. WARTABLE_ASSETS: another folder than assets/ of this copy. The same sculpts always give the same bytes.
A sculpt is what dress.py writes: V, N, U, ao, lods, tex, true size in metres, its middle in the origin, its face to +z. Only its nearest version is used. In the game it turns about its upright, js/board.js (drawRunes).
All four share ONE picture of 1024 x 1024, a quarter for each: 0 top left, 1 top right, 2 bottom left, 3 bottom right. Its fourth layer means what it means for the figures: below 128 it shines (0 dull, 127 polished), above it is light of its own.
runes.json: for each kind its name, n points and t corners, where they begin in runes.bin (p places, nm normals with the shadow in the hollows as fourth, uv, i), s and c: place = p / 32767 * s + c in metres. The stamps say which pictures were made in one go (tests/runes.mjs)."""
import gzip, hashlib, io, json, os, pickle, struct, subprocess, sys
import paths as _P
import numpy as np, cv2
from PIL import Image
NAMES = ['rune_hare', 'rune_ram', 'rune_acorn', 'rune_coin']; SIDE = 512; BLOCK = '8x8'; LEAST = .08          # LEAST: light of its own weaker than that is none
BIG = dict(rune_hare=1.15, rune_ram=1., rune_acorn=1., rune_coin=1.)          # if one of them has to be larger or smaller in the game than it was sculpted
FP = os.environ.get('WARTABLE_ASSETS', _P.SITE + '/assets').replace('\\', '/') + '/fp'
def cut(o, name):
    """the points of the nearest version, in the order in which the triangles use them"""
    I = np.asarray(o['lods'][0], np.int64).ravel(); _, first = np.unique(I, return_index=True); vs = I[np.sort(first)]; mp = np.full(len(o['V']), -1); mp[vs] = np.arange(len(vs))
    return np.asarray(o['V'], float)[vs] * BIG[name], np.asarray(o['N'], float)[vs], np.asarray(o['U'], float)[vs], np.clip(np.asarray(o['ao'], float)[vs], 0, 1), mp[I]
def quarter(U, tex):
    """dress.py draws on sheets of 1024 and more. A sculpt made with square=512 uses only the upper left of one: just that is taken, point for point. Made smaller as a whole it would lose half its sharpness and leave three quarters of its place empty"""
    while tex.shape[0] == tex.shape[1] and tex.shape[0] >= SIDE * 2 and U.max() <= .5: tex = tex[:tex.shape[0] // 2, :tex.shape[1] // 2]; U = U * 2
    return U, tex
def check(name, V, N, U, ao, I, tex):
    """what the game cannot forgive. Everything here is only said, the eye decides"""
    bad = []; T = I.reshape(-1, 3); lo, hi = V.min(0), V.max(0); _, w = np.unique(np.round(V, 5), axis=0, return_inverse=True); e = w.ravel()[np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])]; e = e[e[:, 0] != e[:, 1]]; _, n = np.unique(np.sort(e, 1), axis=0, return_counts=True); open_ = int((n == 1).sum())
    if not all(np.isfinite(a).all() for a in (V, N, U, ao)): bad.append('a number that is none')
    if len(V) > 65535: bad.append('too many points')
    if open_: bad.append(f'{open_} open edges')
    if np.abs(hi + lo).max() / 2 > .06: bad.append('its middle is not in the origin: ' + ' '.join(f'{v:.2f}' for v in (hi + lo) / 2))
    if U.min() < -1e-4 or U.max() > 1.0001: bad.append('reaches out of its picture')
    if not 1500 <= len(T) <= 3600: bad.append(f'{len(T)} triangles (2,200 to 3,200 agreed)')
    if tex.shape[0] != SIDE or tex.shape[1] != SIDE: bad.append(f'its picture is {tex.shape[1]} x {tex.shape[0]} and is made smaller')
    a = tex[..., 3]; lit = float((a > 127.5 + 127.5 * LEAST).mean()); near = float(((a > 124) & (a <= 127.5 + 127.5 * LEAST)).mean())
    if near > .02: bad.append(f'{near:.0%} of its picture lies between polished and glowing')
    print(f'{name:11s} {len(T):5d} triangles {len(V):5d} points   {hi[0]-lo[0]:.2f} wide {hi[1]-lo[1]:.2f} high {hi[2]-lo[2]:.2f} deep, reaches {np.hypot(V[:, 0], V[:, 2]).max():.2f} m round its middle   {lit:.1%} of its picture glows' + (f'\n            LOOK: {"; ".join(bad)}' if bad else ''))
def layers(tex):
    """colour in linear light, shine and light of its own as two layers. In one layer the way from dull to glowing leads over polished, which draws a bright line round every light as soon as the picture is made smaller"""
    f = tex.astype(np.float32) / 255; c = np.where(f[..., :3] > .04045, ((f[..., :3] + .055) / 1.055) ** 2.4, f[..., :3] / 12.92); g = np.maximum(f[..., 3] * 2 - 1, 0); s = np.minimum(f[..., 3] * 2, 1); g[g < LEAST] = 0; s[f[..., 3] > .5] = 0; return np.dstack([c, s, g]).astype(np.float32)
def paint(L):
    """one picture out of the layers, the fourth in 32 steps, none of them at the border"""
    c = np.maximum(L[..., :3], 0); c = np.where(c > .0031308, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055, c * 12.92) * 255; s, g = L[..., 3], L[..., 4]; a = np.where(g >= LEAST, 135 + np.round(np.clip(g, 0, 1) * 15) * 8, 1 + np.round(np.clip(s, 0, 1) * 15) * 8); return np.uint8(np.clip(np.dstack([c, a]) + .5, 0, 255))
def press(m, *way):
    """one picture through astcenc, back as well: what the headset will see"""
    t = f'{_P.TMP}/runes{os.getpid()}'
    try:
        Image.fromarray(m).save(t + '.png'); subprocess.run([_P.ASTC, '-cs', t + '.png', t + '.astc', BLOCK, '-medium', '-silent'], check=True); b = open(t + '.astc', 'rb').read()[16:]
        if way: subprocess.run([_P.ASTC, '-ds', t + '.astc', t + '_.png', '-silent'], check=True); return b, np.asarray(Image.open(t + '_.png').convert('RGBA'))
        return b, None
    finally:
        for x in ('.png', '.astc', '_.png'):
            if os.path.exists(t + x): os.remove(t + x)
def main(folder, only=False):
    blob = bytearray(); kinds = []; sheet = np.zeros((SIDE * 2, SIDE * 2, 5), np.float32)
    def add(a):
        while len(blob) % 4: blob.append(0)
        o = len(blob); blob.extend(np.ascontiguousarray(a).tobytes()); return o
    for k, name in enumerate(NAMES):
        o = pickle.load(open(f'{folder}/{name}.pkl', 'rb')); tex = np.asarray(o['tex']); tex = tex[0] if tex.ndim == 4 else tex; V, N, U, ao, I = cut(o, name); U, tex = quarter(U, tex); check(name, V, N, U, ao, I, tex); L = layers(tex)
        if L.shape[:2] != (SIDE, SIDE): L = cv2.resize(L, (SIDE, SIDE), interpolation=cv2.INTER_AREA)
        x, y = k % 2, k // 2; sheet[y * SIDE:(y + 1) * SIDE, x * SIDE:(x + 1) * SIDE] = L; n = len(V); c = (V.max(0) + V.min(0)) / 2; s = float(np.abs(V - c).max()) * 1.0001; p = np.zeros((n, 4), np.int16); p[:, :3] = np.round((V - c) / s * 32767); q = np.zeros((n, 4), np.int8); q[:, :3] = np.round(N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6) * 127); q[:, 3] = np.round(ao * 127)
        u = (np.clip(U, .5 / SIDE, 1 - .5 / SIDE) + [x, y]) / 2; kinds.append(dict(name=name, n=n, t=len(I), p=add(p), nm=add(q), uv=add(np.uint16(np.round(u * 65535))), i=add(I.astype(np.uint16)), s=round(s, 6), c=[round(float(v), 5) for v in c]))
    if only: return
    top = paint(sheet); b = io.BytesIO(); Image.fromarray(top).save(b, 'WEBP', quality=86, alpha_quality=100, method=6, exact=True); webp = b.getvalue(); lv = []; data = bytearray(); L = sheet; back = None
    while True:
        h, w = L.shape[:2]; z, seen = press(paint(L), *([1] if w == SIDE * 2 else [])); back = seen if seen is not None else back; lv.append([w, h, len(data), len(z)]); data += z
        if w <= 4: break
        L = cv2.resize(L, (w // 2, h // 2), interpolation=cv2.INTER_AREA)
    head = json.dumps(dict(block=BLOCK, levels=lv)).encode(); head += b' ' * ((4 - len(head) % 4) % 4); astc = struct.pack('<I', len(head)) + head + bytes(data); away = np.abs(back.astype(int) - np.asarray(Image.open(io.BytesIO(webp)).convert('RGBA'))).mean((0, 1)); sha = lambda d: hashlib.sha1(d).hexdigest()[:12]
    if away.max() > 12: raise SystemExit(f'the two pictures do not show the same: {away}')
    J = dict(v=1, side=SIDE * 2, webp=sha(webp), astc=sha(astc), bin=sha(bytes(blob)), away=round(float(away.max()), 1), kinds=kinds); zip_ = lambda d: gzip.compress(bytes(d), 9, mtime=0); files = {'runes.webp': webp, 'runes.astc.gz': zip_(astc), 'runes.bin.gz': zip_(blob), 'runes.json': json.dumps(J, separators=(',', ':')).encode()}
    os.makedirs(FP, exist_ok=True)          # all four change in the same moment, when everything is ready
    for f, d in files.items(): open(f'{FP}/{f}.new', 'wb').write(d)
    for f in files: os.replace(f'{FP}/{f}.new', f'{FP}/{f}')
    size = {f: len(d) for f, d in files.items()}; print(f'{sum(k["t"] for k in kinds) // 3} triangles, {sum(k["n"] for k in kinds)} points; ' + ', '.join(f'{f} {n}' for f, n in size.items()) + f'; a headset loads {sum(n for f, n in size.items() if f != "runes.webp")} bytes, others {sum(n for f, n in size.items() if f != "runes.astc.gz")}; the two pictures differ by {away.max():.1f} of 255 in the middle')
if __name__ == '__main__': a = [x for x in sys.argv[1:] if x[0] != '-']; main((a[0] if a else _P.OUT).replace('\\', '/'), '-l' in sys.argv)
