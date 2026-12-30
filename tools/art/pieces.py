"""The things powers throw: whale, rock, slab, plate, thorn, barb, shell, rocket, cracker, billet. Ten finished sculpts go in, the four files the game loads come out.

    python tools/art/pieces.py [folder]        folder: where whale.pkl, rock.pkl ... lie, else out/pieces in WARTABLE_ART
    python tools/art/pieces.py [folder] -l     only says what is there, how big it is and what is wrong with it. Writes nothing

Needs ASTCENC and node, half a minute. WARTABLE_ASSETS: another folder than assets/ of this copy. The same sculpts always give the same bytes.
A sculpt is a plain dict: V n x 3, in the space of the simple shape it takes the place of (SHAPES in js/looks/solids.js: 1 long, looking along +z; the whale as whaleShape in js/spells.js: nose at z = 0, tail at 1), N n x 3, U n x 2 (0 to 1 in its own picture, v down), I t x 3, part n (the whale: how much a point belongs to the long arms, 0 to 1),
tex h x w x 4 in fields of 256 (whale 1024 x 1024 or 1024 x 512, the others 256 x 256 or 512 x 256), pivot a dict of numbers (shell: fuse, the end of its fuse). The fourth layer of tex: how deep a point lies in a crack, 0 to 255; there it glows when it is hot.
rock, slab, plate, thorn and barb are painted grey, for every power gives them a colour of its own; `gain` is what makes such a paint as light as that colour. The others bring their colours.
All ten share ONE picture of 2048 x 1024, the whale on the left, the others in fields of 256 on the right. Its fourth layer is 255 where nothing is cracked and 40 at the bottom of a crack, so the paint never hangs on it; in the smaller versions it is averaged, so that a thin crack gets weaker far away but does not go out.
pieces.json: s: place = p / 32767 * s, one number for all; for each kind n points and t corners, where they begin in pieces.bin (p places with part as fourth, nm normals, uv, i), gain, and pin. pin of shell, rocket and cracker says how they have to be drawn to be as large as the bundle of simple shapes js/looks/tamaya.js puts together without them (BUNDLE):
size, how far their middle lies ahead (mid), and thick. sums: the game holds what it gets against them (loadPieces in js/looks/pieces.js) and leaves alone what does not belong together."""
import gzip, io, json, os, pickle, struct, subprocess, sys
import paths as _P
import numpy as np, cv2
from PIL import Image
from signs import total, spread, less
W, H, CELL, BLOCK, ROOM = 2048, 1024, 256, '8x8', 215          # ROOM: how far the fourth layer goes down in the deepest crack
KINDS = ['whale', 'rock', 'slab', 'plate', 'thorn', 'barb', 'shell', 'rocket', 'cracker', 'billet']; GREY = {'rock', 'slab', 'plate', 'thorn', 'barb'}
MOST = dict(whale=3000, rock=260, slab=200, plate=260, thorn=200, barb=220, shell=800, rocket=460, cracker=340, billet=260)
PAPER, RED, CAP = (.68, .62, .51), (.62, .16, .12), (.40, .13, .10)          # as in js/looks/tamaya.js
BUNDLE = dict(shell=[('shell', 0, .84, 1, PAPER)] + [('hoop', f, .885, 1, RED, r) for f in (-.10, .10) for r in (0, 2.094, 4.188)], cracker=[('log', 0, .84, 1.6, PAPER), ('log', -.27 * .84, .18 * .84, 9.6, RED), ('log', .25 * .84, .18 * .84, 9.6, RED)],
              rocket=[('rocket', 0, 1.7, 1.75, PAPER), ('log', -.55, .20, 12.4, RED), ('log', .12, .20, 12.4, RED), ('drop', .66, .62, 2.5, CAP)])          # what: shape, how far ahead, size, thick, colour, roll. Without the stick and without the fuse, which stay what they are
FP = os.environ.get('WARTABLE_ASSETS', _P.SITE + '/assets').replace('\\', '/') + '/fp'
def today():
    """the simple shapes, asked of the game itself: name -> places, triangles"""
    js = f"import {{ SHAPES, solids }} from 'file:///{_P.SITE}/js/looks/solids.js'; const s = solids(); console.log(JSON.stringify({{ k: Object.keys(SHAPES), p: s.position, i: s.index }}))"; o = json.loads(subprocess.run(['node', '--input-type=module', '-e', js], check=True, capture_output=True, text=True).stdout); P = np.array(o['p']).reshape(-1, 32, 3); I = np.array(o['i'])
    if len(I) != 180 * len(o['k']): raise SystemExit('js/looks/solids.js has changed its form')
    return {k: (P[i], I[i * 180:i * 180 + 180].reshape(-1, 3) - i * 32) for i, k in enumerate(o['k'])}
def bundle(shapes, name):
    V, T, C, n = [], [], [], 0
    for what, mid, size, thick, c, *roll in BUNDLE[name]: P, I = shapes[what]; a = roll[0] if roll else 0; P = P * size; x, y = P[:, 0] * thick, P[:, 1] * thick; V.append(np.stack([x * np.cos(a) - y * np.sin(a), x * np.sin(a) + y * np.cos(a), P[:, 2] + mid], 1)); T.append(I + n); C += [c] * len(I); n += len(P)
    return np.concatenate(V), np.concatenate(T), np.array(C)
def shadow(V, T, axis, side=700):
    """how much it covers, seen along an axis"""
    P = np.delete(V, axis, 1); lo = P.min(0); s = (side - 8) / (np.ptp(P, axis=0).max() + 1e-9); m = np.zeros((side, side), np.uint8); Q = np.int32(np.round(((P - lo) * s + 4) * 16))
    for t in T: cv2.fillConvexPoly(m, Q[t], 1, cv2.LINE_8, 4)
    return m.sum() / s / s
lin = lambda c: np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92)
def over(V, U, T, img, n=8):
    """what the picture shows on the surface, every place of it counted by its size: values and weights"""
    a = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1) / 2; B = [((i + 1 / 3 + f) / n, (j + 1 / 3 + f) / n) for i in range(n) for j in range(n - i) for f in ((0, 1 / 3) if i + j < n - 1 else (0,))]; h, w = img.shape[:2]; val = []
    for b, c in B: u = U[T[:, 0]] * (1 - b - c) + U[T[:, 1]] * b + U[T[:, 2]] * c; val.append(img[np.clip((u[:, 1] * h).astype(int), 0, h - 1), np.clip((u[:, 0] * w).astype(int), 0, w - 1)])
    return np.stack(val), np.broadcast_to(a / a.sum() / len(B), (len(B), len(T)))
def cut(o, name):
    """its points in the order in which the triangles use them; points that are the same become one, points nobody uses and triangles without any size fall out"""
    I = np.asarray(o['I'], np.int64).reshape(-1, 3); V = np.asarray(o['V'], float); N = np.asarray(o['N'], float); part = np.clip(np.asarray(o.get('part', np.zeros(len(V))), float).reshape(-1, 1), 0, 1); A = np.concatenate([V, N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9), np.asarray(o['U'], float), part], 1)
    flat = np.linalg.norm(np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]), axis=1) < 1e-10; I = I[~flat].ravel(); _, keep, mp = np.unique(np.round(A, 6), axis=0, return_index=True, return_inverse=True); I = keep[mp.ravel()[I]]
    _, first = np.unique(I, return_index=True); vs = I[np.sort(first)]; to = np.full(len(A), -1); to[vs] = np.arange(len(vs)); I = to[I]; A = A[vs]; return A[:, :3], A[:, 3:6], A[:, 6:8], A[:, 8], I
def check(name, V, N, U, part, I, tex, piv, shapes):
    """what the game cannot forgive, and what the eye would notice. Everything here is only said. Gives gain and pin"""
    bad = []; T = I.reshape(-1, 3); lo, hi = V.min(0), V.max(0); size = hi - lo; pin = {}; gain = 1.; h, w = tex.shape[:2]; img = np.dstack([lin(tex[..., :3] / 255.), tex[..., 3] / 255.]); val, wt = over(V, U, T, img); c = (val[..., :3] * wt[..., None]).sum((0, 1)); crack = val[..., 3]
    if not all(np.isfinite(a).all() for a in (V, N, U, part)): bad.append('a number that is none')
    _, k = np.unique(np.round(V, 5), axis=0, return_inverse=True); e = k.ravel()[np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])]; e = e[e[:, 0] != e[:, 1]]; _, n = np.unique(np.sort(e, 1), axis=0, return_counts=True); torn = int((n == 1).sum())
    if torn: bad.append(f'{torn} open edges')
    face = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); back = float(((face * N[T].mean(1)).sum(1) < 0).mean())
    if back > .02: bad.append(f'{back:.0%} of its triangles look the other way than their normals: they will not be seen')
    if len(T) > MOST[name]: bad.append(f'{len(T)} triangles, {MOST[name]} agreed')
    if (U < -1e-4).any() or (U > 1.0001).any(): bad.append('reaches out of its picture')
    room = min(float((U.min(0) * [w, h]).min()), float(((1 - U.max(0)) * [w, h]).min()))
    if room < 5.9: bad.append(f'its picture comes within {room:.0f} points of the border, 8 agreed')
    if w % CELL or h % CELL: bad.append(f'its picture is {w} x {h}, not made of fields of {CELL}')
    if name == 'whale':
        if abs(lo[2]) > .02 or not .97 < hi[2] < 1.08: bad.append(f'reaches from {lo[2]:.3f} to {hi[2]:.3f}, 0 to 1 agreed')
        d = shapes['whale']; mine = [size[0], size[1]]
        for what, a, b in (('wide', size[0], d[0]), ('high', size[1], d[1])):
            if abs(a / b - 1) > .12: bad.append(f'{a:.3f} {what}, today {b:.3f}')
        if part.max() < .97 or part.min() > .01: bad.append(f'part goes from {part.min():.2f} to {part.max():.2f}, 0 to 1 agreed')
        jump = float(np.ptp(part[T], axis=1).max()); far = part[np.abs(V[:, 0]) < .06]
        if jump > .5: bad.append(f'part jumps by {jump:.2f} within one triangle')
        if len(far) and far.max() > .2: bad.append(f'part is {far.max():.2f} on the body itself')
        told = f'arms on {(part > .02).mean():.0%} of its points'
    elif name in BUNDLE:
        B, BT, bc = bundle(shapes, name); a = np.linalg.norm(np.cross(B[BT[:, 1]] - B[BT[:, 0]], B[BT[:, 2]] - B[BT[:, 0]]), axis=1); was = (bc * a[:, None]).sum(0) / a.sum()
        if name == 'shell': pin = dict(size=float(np.sqrt(shadow(B, BT, 2) / shadow(V, T, 2))), mid=0., thick=1.)
        else: L = np.ptp(B[:, 2]); pin = dict(size=L / size[2], mid=(B[:, 2].max() + B[:, 2].min()) / 2 - (hi[2] + lo[2]) / 2 * L / size[2]); pin['thick'] = float((shadow(B, BT, 0) + shadow(B, BT, 1)) / (shadow(V, T, 0) + shadow(V, T, 1)) / pin['size'] ** 2)
        if name == 'shell' and 'fuse' not in piv: bad.append('pivot says nothing about fuse')
        if 'fuse' in piv: pin['fuse'] = [float(x) for x in np.ravel(piv['fuse'])]
        if name == 'shell' and 'fuse' in pin:
            f = np.linalg.norm(V - pin['fuse'], axis=1).min()
            if f > .06: bad.append(f'the end of its fuse lies {f:.2f} away from it')
        if not .8 < pin['size'] / (B[:, 2].max() - B[:, 2].min()) < 1.25 and name != 'shell': bad.append('is not 1 long')
        if not .6 < pin['thick'] < 2.1: bad.append(f'has to be drawn {pin["thick"]:.2f} times as thick')
        m, q = c.mean(), was.mean(); told = f'drawn {pin["size"]:.2f} long, {pin["thick"]:.2f} thick, {pin["mid"]:+.2f} ahead'
        if abs(m / q - 1) > .1: bad.append(f'its paint is {m / q:.2f} times as light as today\'s bundle ({" ".join(f"{v:.2f}" for v in c)}, today {" ".join(f"{v:.2f}" for v in was)})')
    else:
        P, PT = shapes['log' if name == 'billet' else name]; q = np.ptp(P, axis=0); told = 'against today ' + ' '.join(f'{x} {a / b:.2f}' for x, a, b in zip(('wide', 'high', 'long'), size, q)); s = [shadow(V, T, a) / shadow(P, PT, a) for a in range(3)]; told += ', covers ' + ' '.join(f'{a:.2f}' for a in s) + ' of it'
        for x, a, b in zip(('wide', 'high', 'long'), size, q):
            if abs(a / b - 1) > .115: bad.append(f'{a:.2f} {x}, today {b:.2f}')
        if min(s) < .85 or max(s) > 1.18: bad.append('covers more or less than today')
    if name in GREY:
        g = val[..., :3].mean(-1); m = float((g * wt).sum()); gain = float(1 / (2 * np.sqrt(np.maximum(val[..., :3], 0)) * wt[..., None]).sum((0, 1)).mean()); a, b = np.quantile(g, [.01, .99]) / m
        if abs(m / .25 - 1) > .04: bad.append(f'the mean of its paint is {m:.3f}, .25 agreed')
        if b > 2.4: bad.append(f'its lightest places are {b:.1f} times the mean')
        if np.ptp(c) / m > .16: bad.append(f'its paint has a colour of its own: {" ".join(f"{v:.3f}" for v in c)}')
        if name != 'thorn' and (crack * wt).sum() < .01 or (crack * wt).sum() < .002: bad.append('has hardly any cracks: nothing will glow')
    elif name != 'billet' and crack.max() > .02: bad.append('has a fourth layer, though nothing of it glows')
    if (crack * wt).sum() > .3: bad.append(f'{(crack * wt).sum():.0%} of it is crack')
    print(f'{name:8s}{len(T):5d} triangles {len(V):5d} points {len(V) * 16 + len(I) * 2:7d} bytes   {size[0]:.3f} wide {size[1]:.3f} high {size[2]:.3f} long   paint {" ".join(f"{v:.3f}" for v in c)}   {(crack * wt).sum():.1%} crack   {told}' + (f'\n        LOOK: {"; ".join(bad)}' if bad else '')); return gain, pin, bad
def layers(tex):
    """colour in linear light, and how deep the crack is: so they are averaged for the smaller versions"""
    f = tex.astype(np.float32) / 255; return np.dstack([lin(f[..., :3]), f[..., 3]]).astype(np.float32)
def paint(L):
    c = np.maximum(L[..., :3], 0); c = np.where(c > .0031308, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055, c * 12.92) * 255; return np.uint8(np.clip(np.dstack([c, 255 - np.clip(L[..., 3], 0, 1) * ROOM]) + .5, 0, 255))
def press(m, back=False):
    """one picture through astcenc, back as well: what the headset will see"""
    t = f'{_P.TMP}/pieces{os.getpid()}'
    try:
        Image.fromarray(m).save(t + '.png'); subprocess.run([_P.ASTC, '-cs', t + '.png', t + '.astc', BLOCK, '-medium', '-silent'], check=True); b = open(t + '.astc', 'rb').read()[16:]
        if back: subprocess.run([_P.ASTC, '-ds', t + '.astc', t + '_.png', '-silent'], check=True); return b, np.asarray(Image.open(t + '_.png').convert('RGBA'))
        return b, None
    finally:
        for x in ('.png', '.astc', '_.png'):
            if os.path.exists(t + x): os.remove(t + x)
def places(sizes):
    """where each picture lies: the whale left above, then the wide ones, then the small ones, each in the first free fields"""
    free = np.ones((H // CELL, W // CELL), bool); at = {}
    for name in sorted(sizes, key=lambda k: (k != 'whale', -sizes[k][0] * sizes[k][1], KINDS.index(k))):
        w, h = [max(1, -(-v // CELL)) for v in sizes[name]]; spot = next(((x, y) for x in ([0] if name == 'whale' else range(free.shape[1] - w + 1)) for y in range(free.shape[0] - h + 1) if free[y:y + h, x:x + w].all()), None)
        if spot is None: raise SystemExit(f'no room left in the picture for {name} ({sizes[name][0]} x {sizes[name][1]}): 16 fields of {CELL} beside a whale of 1024 x 1024')
        x, y = spot; free[y:y + h, x:x + w] = False; at[name] = (x * CELL, y * CELL, w * CELL, h * CELL)
    return at
def main(folder, only=False):
    shapes = today(); spells = open(_P.SITE + '/js/spells.js', encoding='utf8').read(); shapes['whale'] = (2 * (.078 + .23), .096 + .088)          # whaleShape: from tip to tip of its arms, and from its belly to the tip of the fin on its back
    if 'x = s * (.078 + .23 * t)' not in spells: print('LOOK: whaleShape in js/spells.js has changed, the measure of the whale above has not')
    got = {}; wrong = 0
    for name in KINDS:
        f = f'{folder}/{name}.pkl'
        if only and not os.path.exists(f): print(f'{name:8s}is not there'); continue
        o = pickle.load(open(f, 'rb')); tex = np.asarray(o['tex'], np.uint8); tex = tex if tex.shape[2] == 4 else np.dstack([tex, np.zeros(tex.shape[:2], np.uint8)]); V, N, U, part, I = cut(o, name); gain, pin, bad = check(name, V, N, U, part, I, tex, o.get('pivot') or {}, shapes); wrong += len(bad); got[name] = V, N, U, part, I, tex, gain, pin
    if only: return
    at = places({k: (g[5].shape[1], g[5].shape[0]) for k, g in got.items()}); S = float(np.ceil(max(np.abs(g[0]).max() for g in got.values()) * 1000 + .5) / 1000); blob = bytearray(); kinds = []; sheet = np.zeros((H, W, 4), np.float32); sheet[..., :3] = .1
    def add(a):
        while len(blob) % 4: blob.append(0)
        o = len(blob); blob.extend(np.ascontiguousarray(a).tobytes()); return o
    for name in KINDS:
        V, N, U, part, I, tex, gain, pin = got[name]; x, y, w, h = at[name]; L = layers(spread(tex, U, I)); sheet[y:y + h, x:x + w] = L if L.shape[:2] == (h, w) else less(L, w, h); n = len(V); p = np.zeros((n, 4), np.int16); p[:, :3] = np.round(V / S * 32767); p[:, 3] = np.round(part * 32767); q = np.zeros((n, 4), np.int8); q[:, :3] = np.round(N * 127)
        u = (np.clip(U, [.5 / w, .5 / h], [1 - .5 / w, 1 - .5 / h]) * [w, h] + [x, y]) / [W, H]; kinds.append(dict(name=name, n=n, t=len(I), p=add(p), nm=add(q), uv=add(np.uint16(np.round(u * 65535))), i=add(I.astype(np.uint16)), gain=round(gain, 4), at=[x, y, w, h], pin={k: [round(e, 4) for e in v] if isinstance(v, list) else round(float(v), 4) for k, v in pin.items()}))
    while len(blob) % 4: blob.append(0)
    b = io.BytesIO(); Image.fromarray(paint(sheet)).save(b, 'WEBP', quality=86, alpha_quality=95, method=6, exact=True); webp = b.getvalue(); lv = []; data = bytearray(); L = sheet; back = None
    while True:
        h, w = L.shape[:2]; z, seen = press(paint(L), w == W); back = seen if seen is not None else back; lv.append([w, h, len(data), len(z)]); data += z
        if w == h == 1: break
        L = less(L, max(1, w // 2), max(1, h // 2))
    head = json.dumps(dict(block=BLOCK, levels=lv)).encode(); head += b' ' * ((4 - len(head) % 4) % 4); astc = struct.pack('<I', len(head)) + head + bytes(data); away = np.abs(back.astype(int) - np.asarray(Image.open(io.BytesIO(webp)).convert('RGBA'))).mean((0, 1))
    if away.max() > 12: raise SystemExit(f'the two pictures do not show the same: {away}')
    J = dict(v=1, side=[W, H], s=S, sums=dict(webp=total(webp), astc=total(astc), bin=total(blob)), away=round(float(away.max()), 1), kinds=kinds); zip_ = lambda d: gzip.compress(bytes(d), 9, mtime=0); files = {'pieces.webp': webp, 'pieces.astc.gz': zip_(astc), 'pieces.bin.gz': zip_(blob), 'pieces.json': json.dumps(J, separators=(',', ':')).encode()}
    os.makedirs(FP, exist_ok=True)          # all four change in the same moment, when everything is ready
    for f, d in files.items(): open(f'{FP}/{f}.new', 'wb').write(d)
    for f in files: os.replace(f'{FP}/{f}.new', f'{FP}/{f}')
    size = {f: len(d) for f, d in files.items()}; print(f'{sum(k["t"] for k in kinds) // 3} triangles, {sum(k["n"] for k in kinds)} points; ' + ', '.join(f'{f} {n}' for f, n in size.items()) + f'; a headset loads {sum(n for f, n in size.items() if f != "pieces.webp")} bytes, others {sum(n for f, n in size.items() if f != "pieces.astc.gz")}; the two pictures differ by {away.max():.1f} of 255 in the middle' + (f'; {wrong} things to LOOK at' if wrong else ''))
if __name__ == '__main__': a = [x for x in sys.argv[1:] if x[0] != '-']; main((a[0] if a else _P.OUT + '/pieces').replace('\\', '/'), '-l' in sys.argv)
