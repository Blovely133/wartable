"""Packs the places of the field: both hearts, both pools with their statues, the cave, the waking stones of the camps, what lies there when a building has fallen, and towers and barracks as soon as their new bodies are there.

One command does it all, as often as you like:   py -3.12 tools/art/places.py
    -m    shapes only, the paint stays as it was packed last
    -l    pack nothing, only say what is there, what is missing and how big it is
    -w    look for new places for the waking stones. Otherwise they stay where map.json has them, whose ground is closed under them (after a change: mapdata.py, then this again)
    -t    take today's towers and barracks along (the old kind of sculpt), to try js/places.js with real bodies before the new ones are there
It reads WARTABLE_ART/out/<name>.pkl and writes assets/fp/places.json, places.bin.gz, places.a.* (hearts and pools) and places.b.* (cave, stones, towers, barracks). A sheet that has not changed is not pressed again.
A sculpt that is just being written is tried again; one that is missing is replaced by plain stone of the right size, and the last line says so.

A sculpt is a dict: V, N (metres, y up, front +z), U (0 to 1, v downwards), S (which of its sheets), ao, piece, wave (0 to 1), lods = [near, middle, far] into one list of points, tex (k, 1024, 1024, 4), meta.
Alpha of the sheets: below 128 it shines (0 dull, 127 polished), above it is light of its own. Packed it is 127 - a below 128, so that from dull to glowing the filter never passes "polished", which drew golden dots round every light.

Pieces, as js/places.js moves them (the number k of a point):  0 stands still, 1 to 7 a heart's rays or shells in the order in which they are lost, 8 turns, 9 waves in the wind, 10 the same but gone with the top of the wheel,
11 to 15 the five parts a heart falls into (the cave: 11 to 16 its loose stones, each on its own piece of ground), 16 to 19 the four horns of the dusky heart.
TOWERS AND BARRACKS (tower_sun, tower_dusk, rax_sun, rax_dusk): one body for all strengths, and its pieces have names, meta["parts"] = {number: name}. Names known here: body; glow (its crystal, light of its own that goes out with its life); turn (turns round its pivot); wave (cloth, with wave 0 to 1); break1, break2 (break off at two thirds and at one third of its life); strong2, strong3, strong4 (ornaments that only towers of that strength and stronger wear).
meta: size, solid, sockets (shot: where its shots leave), pivots, cracks as in heart_sun. What a body does not have is made here by calculation: cracks, and the ornaments of the four strengths (dress).
"""
import paths as _P
import sys, os, json, gzip, math, pickle, struct, subprocess, time, zlib
import numpy as np, cv2, numba, far, places_rock as rock

OUT, SITE, TMP, ASTC = _P.OUT, _P.SITE, _P.TMP, _P.ASTC
FP = os.environ.get('WARTABLE_ASSETS', SITE + '/assets') + '/fp'; KEEP = TMP + '/places'; os.makedirs(KEEP, exist_ok=True)
KEY = np.array([-.60, .62, .50]); KEY = KEY / np.linalg.norm(KEY)          # where the sun of the field stands (js/world.js)
BLOCK = dict(a='10x8', b='10x10'); SEEN = []                                    # SEEN: what was missing

# ---------------------------------------------------------------- reading
def read(name, tries=6):
    """a sculpt, or None. The sculptors write while we read, so a file that ends too early is tried again"""
    f = f'{OUT}/{name}.pkl'
    for i in range(tries):
        if not os.path.exists(f): return None
        try:
            with open(f, 'rb') as h: d = pickle.load(h)
            if 'lods' in d and 'tex' in d: return d
        except Exception as e:
            if i == tries - 1: raise SystemExit(f'{name}.pkl cannot be read: {e}')
        time.sleep(4)
def new(d):
    """one shape for both kinds of sculpt: the new one (S, piece, wave) and that of 22 December (bones instead of pieces, one sheet)"""
    n = len(d['V']); L = [np.asarray(l, np.int64).reshape(-1, 3) for l in d['lods']]; tex = np.asarray(d['tex']); tex = tex[None] if tex.ndim == 3 else tex; o = dict(V=np.asarray(d['V'], np.float64), N=np.asarray(d['N'], np.float64), U=np.asarray(d['U'], np.float64), ao=np.clip(np.asarray(d['ao'], np.float64), 0, 1), lods=L, tex=tex, meta=dict(d['meta']))
    if 'piece' in d and 'S' in d: o.update(S=np.asarray(d['S'], np.int64), k=np.asarray(d['piece'], np.int64).copy(), wave=np.clip(np.asarray(d['wave'], np.float64), 0, 1), old=False)
    else: bi, bw = np.asarray(d['bi']), np.asarray(d['bw']); w = ((bi == 2) * bw).max(1); spin = ((bi == 1) * bw).max(1) > .5; o.update(S=np.zeros(n, np.int64), k=np.where(spin, 8, np.where(w > .01, 9, 0)), wave=w, old=True)
    return o
NAMES = dict(body=0, stone=0, break1=1, break2=2, glow=3, crystal=3, strong2=4, strong3=5, strong4=6, turn=8, spin=8, wheel=8, wave=9, cloth=9, banner=9, flag=9)
def named(o):
    """the numbers of a tower's pieces as its sculptor gave them, by their names, into those of js/places.js"""
    p = o['meta'].get('parts')
    if p: k = o['k'].copy(); o['k'] = np.select([k == int(i) for i in p], [NAMES.get(str(n).split()[0].lower(), 0) for n in p.values()], 0); o['meta']['pivots'] = {NAMES.get(str(p[i]).split()[0].lower(), 0): v for i, v in o['meta'].get('pivots', {}).items() if i in p}
    return o
def move(o, k=1., by=(0, 0, 0)): o['V'] = o['V'] * k + np.asarray(by, float); return o
def join(a, b, sheets):
    """b beside a in one mesh, b's sheets behind those of a"""
    n = len(a['V']); r = dict(a); r['lods'] = [np.concatenate([x, y + n]) for x, y in zip(a['lods'], b['lods'])]
    for f in ('V', 'N', 'U', 'ao', 'k', 'wave'): r[f] = np.concatenate([a[f], b[f]])
    r['S'] = np.concatenate([a['S'], b['S'] + sheets]); r['tex'] = np.concatenate([a['tex'], b['tex']]); return r
def plain(size, circles, tone):
    """a stand-in: stumps of plain stone over the solid circles, as high as the thing will be"""
    V, N, T, U = [], [], [], []
    for i, (x, z, r) in enumerate(circles):
        h = size[1] * (1 if i == 0 else .5); a = np.arange(12) * math.tau / 12; o = len(V)
        for y0, y1, r0, r1 in ((-.2, h, r, r * .7),):
            for q in a:
                for y, s in ((y0, r0), (y1, r1)): V.append((x + s * math.sin(q), y, z + s * math.cos(q))); N.append((math.sin(q), .2, math.cos(q))); U.append((.5, .5))
            V.append((x, y1, z)); N.append((0, 1, 0)); U.append((.5, .5)); top = len(V) - 1
            for j in range(12): p, q = o + 2 * j, o + 2 * ((j + 1) % 12); T += [(p, q, q + 1), (p, q + 1, p + 1), (p + 1, q + 1, top)]
    n = len(V); t = np.zeros((1, 1024, 1024, 4), np.uint8); t[..., :3] = tone; T = np.array(T); return dict(V=np.array(V, float), N=np.array(N, float), U=np.array(U, float), ao=np.ones(n), S=np.zeros(n, np.int64), k=np.zeros(n, np.int64), wave=np.zeros(n), lods=[T, T, T], tex=t, old=False, meta=dict(size=list(size), solid=[list(c) for c in circles], sockets={}, pivots={}, colours={}))
def have(name, size, circles=((0, 0, 1.),), tone=(120, 118, 110)):
    d = read(name)
    if d is None: SEEN.append(name); return plain(size, circles, tone)
    return new(d)

# ---------------------------------------------------------------- the sun on it
@numba.njit(cache=True)
def _depth(P, T, Z, res):
    h, w = Z.shape
    for t in range(len(T)):
        a, b, c = P[T[t, 0]], P[T[t, 1]], P[T[t, 2]]; x0 = max(int(min(a[0], b[0], c[0]) / res), 0); x1 = min(int(max(a[0], b[0], c[0]) / res) + 1, w - 1); y0 = max(int(min(a[1], b[1], c[1]) / res), 0); y1 = min(int(max(a[1], b[1], c[1]) / res) + 1, h - 1); d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(d) < 1e-12: continue
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                px, py = (x + .5) * res, (y + .5) * res; u = ((b[1] - c[1]) * (px - c[0]) + (c[0] - b[0]) * (py - c[1])) / d; v = ((c[1] - a[1]) * (px - c[0]) + (a[0] - c[0]) * (py - c[1])) / d; w_ = 1 - u - v
                if u < -.001 or v < -.001 or w_ < -.001: continue
                z = u * a[2] + v * b[2] + w_ * c[2]
                if z > Z[y, x]: Z[y, x] = z
def lit(o, dirs, ground=True):
    """how much of the sun reaches every point, for each direction of the sun in the frame of the thing: 0 in its own shade, 1 in the open. Taken from the finest version a point belongs to. The points that o['flat'] marks are corners of flat faces (the rock round the caves): they lie in the joints, so their light is taken from all over the face, half from their own part of it and half from the whole"""
    V, N = o['V'], o['N']; r = np.ones((len(V), len(dirs))); done = np.zeros(len(V), bool)
    for T in o['lods']:
        use = np.zeros(len(V), bool); use[T.ravel()] = True; use &= ~done; done |= use; ix = np.where(use)[0]
        if not len(ix): continue
        f = T[(o['flat'] & use)[T].all(1)] if 'flat' in o else T[:0]
        if len(f):
            from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
            e = np.vstack([f[:, :2], f[:, 1:]]); face = connected_components(coo_matrix((np.ones(len(e)), e.T), shape=(len(V),) * 2), directed=False)[1]; w = np.random.default_rng(5).dirichlet((1, 1, 1), 32); X = np.einsum('kc,tcd->tkd', w, V[f]).reshape(-1, 3); Y = np.repeat(N[f[:, 0]], len(w), 0); area = np.linalg.norm(np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]]), axis=1); own = np.unique(f)
        for j, d in enumerate(dirs):
            d = np.asarray(d, float); d = d / np.linalg.norm(d); x = np.cross([0, 1., 0], d); x /= np.linalg.norm(x); y = np.cross(d, x); M = np.stack([x, y, d]); P = V @ M.T; lo = P[T.ravel()].min(0) - .3; span = P[T.ravel()].max(0)[:2] - lo[:2] + .3; res = max(.02, float(span.max()) / 900); Q = P - [lo[0], lo[1], 0]; Z = np.full((int(span[1] / res) + 2, int(span[0] / res) + 2), -1e9); _depth(Q, T, Z, res)
            def seen(P, N):
                S = (P + N * .05) @ M.T - [lo[0], lo[1], 0]; s = np.zeros(len(P)); k = 0
                for a in range(8):
                    for q in (.03, .075): xi = np.clip(((S[:, 0] + q * math.cos(a * .785)) / res).astype(int), 0, Z.shape[1] - 1); yi = np.clip(((S[:, 1] + q * math.sin(a * .785)) / res).astype(int), 0, Z.shape[0] - 1); s += Z[yi, xi] < S[:, 2] + .09; k += 1
                return s / k
            r[ix, j] = seen(V[ix], N[ix])
            if len(f):
                s = seen(X, Y).reshape(len(f), -1); n = face.max() + 1; whole = np.bincount(face[f[:, 0]], area * s.mean(1), n) / np.maximum(np.bincount(face[f[:, 0]], area, n), 1e-9); u = w ** 2; near = sum(np.bincount(f[:, c], area * (s @ u[:, c]), len(V)) for c in range(3)) / np.maximum(sum(np.bincount(f[:, c], area * u[:, c].sum(), len(V)) for c in range(3)), 1e-9); r[own, j] = .5 * near[own] + .5 * whole[face[own]]
    return r
def inside(yaw):
    """the sun of the field as a thing sees it that is turned by yaw"""
    c, s = math.cos(yaw), math.sin(yaw); x, y, z = KEY; return (c * x - s * z, y, s * x + c * z)
ROUND = [(math.sin(a) * .783, .622, math.cos(a) * .783) for a in np.arange(8) * math.pi / 4]          # for things that stand in many directions: eight suns, one bit each
def bits(o): return (lit(o, ROUND) > .5) @ (1 << np.arange(8))
def evened(o, b):
    """b: the bits of all points. The simpler models have few points, and one of them that by chance lies in the sun makes a whole side bright. So the points which only they have are set anew, sun by sun, until every side is as bright as the same side of the near model"""
    from scipy.spatial import cKDTree
    V, N, k, L = o['V'], o['N'], o['k'], o['lods']; R = np.random.default_rng(3); f = ((b[:, None] >> np.arange(8)) & 1).astype(float); fixed = np.zeros(len(V), bool); fixed[np.unique(L[0])] = True
    def spread(T, m): A = V[T]; a = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1); i = T[R.choice(len(T), m, p=a / a.sum())]; w = R.dirichlet((1, 1, 1), m); return i, w, np.column_stack([np.einsum('ic,icd->id', w, V[i]), np.einsum('ic,icd->id', w, N[i]) * .3]), k[i[:, 0]]          # places all over these triangles
    i0, w0, P0, k0 = spread(L[0], 150000); f0 = np.einsum('ic,icd->id', w0, f[i0])
    for T in L[1:]:
        i, w, P, kk = spread(T, 60000); want = np.zeros((len(i), 8)); own = np.zeros(len(V), bool); own[np.unique(T)] = True; own &= ~fixed; fixed |= own; H = np.bincount(i.ravel(), (w * w).ravel(), len(V))
        for p in np.unique(kk): a = k0 == p; q = kk == p; a = a if a.sum() > 8 else k0 > -1; want[q] = f0[a][cKDTree(P0[a]).query(P[q], 8)[1]].mean(1)
        for e in range(8):
            x = f[:, e].copy(); x[own] = (np.bincount(i.ravel(), (w * w * want[:, e:e + 1]).ravel(), len(V)) / np.maximum(H, 1e-9))[own] > .5
            for _ in range(60):          # turning one point round: what is gained by it. All that gain are turned at once, but each time only some of them
                r = (w * x[i]).sum(1) - want[:, e]; d = 1 - 2 * x; gain = 2 * d * np.bincount(i.ravel(), (w * r[:, None]).ravel(), len(V)) + H; t = own & (gain < -1e-6)
                if not t.any(): break
                x = np.where(t & (R.random(len(V)) < .35), 1 - x, x)
            f[own, e] = x[own]
    return f.astype(np.int64) @ (1 << np.arange(8))

# ---------------------------------------------------------------- cracks
def strips(lines, o, kind):
    """bands 1 cm above the stone. line: x y z, where the stone looks, width. They belong to the piece they lie on, so they fall with it. kind: 0 always there and glowing, 2 from two thirds of its life on, 1 from one third on"""
    from scipy.spatial import cKDTree
    near = np.unique(o['lods'][0]); tree = cKDTree(o['V'][near]); V, N, U, T, K = [], [], [], [], []
    for ln in lines:
        P = np.array([p[:3] for p in ln], float); M = np.array([p[3:6] for p in ln], float); W = np.array([p[6] for p in ln], float); g = np.gradient(P, axis=0); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); side = np.cross(M, g); side /= np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-6); b = len(V); k = o['k'][near[tree.query(P)[1]]]; k = np.bincount(k).argmax()
        for i in range(len(P)):
            for s in (-1, 1): V.append(P[i] + side[i] * s * W[i] * .5 + M[i] * .012); N.append(M[i]); U.append((.5 + .5 * s, L[i] / max(L[-1], .01))); K.append(k)
            if i: a = b + 2 * i; T += [(a - 2, a - 1, a + 1), (a - 2, a + 1, a)]
    n = len(V); return dict(V=np.array(V), N=np.array(N), U=np.array(U), k=np.array(K), w=np.full(n, kind), T=np.array(T).reshape(-1, 3))
def walk(o, seeds, n=9, step=.2, width=.085, seed=1, down=.75):
    """cracks for a body that brings none: from each seed a line that feels its way over the skin, mostly downwards, wide in the middle"""
    from scipy.spatial import cKDTree
    T = o['lods'][0]; T = T[(o['k'][T[:, 0]] == 0) & ~o.get('floor', np.zeros(len(o['V']), bool))[T[:, 0]]]; A = o['V'][T]; c = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); area = np.linalg.norm(c, axis=1) / 2; R = np.random.default_rng(seed); q = R.choice(len(T), 60000, p=area / area.sum()); u, v = R.random((2, len(q))); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]; P = A[q, 0] + (A[q, 1] - A[q, 0]) * u[:, None] + (A[q, 2] - A[q, 0]) * v[:, None]; M = o['N'][T[q]].mean(1); M /= np.maximum(np.linalg.norm(M, axis=1, keepdims=True), 1e-6); tree = cKDTree(P); out = []
    for s in seeds:
        i = tree.query(s)[1]; p, m = P[i], M[i]; L = [(p, m)]; g = np.array([R.uniform(-.6, .6), -down, R.uniform(-.6, .6)])
        for _ in range(n - 1):
            g = g + R.normal(0, .55, 3) * [1, .5, 1]; g[1] = min(g[1], -.15); d = g - m * (g @ m); d /= max(np.linalg.norm(d), 1e-6); D, J = tree.query(p + d * step * R.uniform(.7, 1.25), 12); J = J[(M[J] @ m > .45) & (np.linalg.norm(P[J] - p, axis=1) > step * .4)]
            if not len(J): break
            p, m = P[J[0]], M[J[0]]; L.append((p, m)); g = d
        if len(L) >= 4: w = np.sin(np.linspace(.12, .93, len(L)) * math.pi) ** .7 * width * R.uniform(.75, 1.2); out.append([(*p, *m, x) for (p, m), x in zip(L, w)])
    return out

# ---------------------------------------------------------------- packing shapes
def cached(T, n, size=16):
    """triangles in the order that lets the graphics chip use a point again instead of working it out anew (Tipsify, Sander and others 2007)"""
    T = np.asarray(T); live = np.bincount(T.ravel(), minlength=n).tolist(); order = np.argsort(T.ravel(), kind='stable') // 3; at = np.concatenate([[0], np.cumsum(live)]).tolist(); order = order.tolist(); t = T.tolist(); seen = [0] * n; out = []; gone = [False] * len(t); dead = []; s = size + 1; cur = 0; f = t[0][0]
    while f >= 0:
        cand = []
        for q in order[at[f]:at[f + 1]]:
            if gone[q]: continue
            for v in t[q]:
                dead.append(v); cand.append(v); live[v] -= 1
                if s - seen[v] > size: seen[v] = s; s += 1
            gone[q] = True; out.append(q)
        f, best = -1, -1
        for v in cand:
            if live[v] > 0:
                p = s - seen[v] if s - seen[v] + 2 * live[v] <= size else 0
                if p > best: best, f = p, v
        while f < 0 and dead:
            v = dead.pop()
            if live[v] > 0: f = v
        while f < 0 and cur < n:
            if live[cur] > 0: f = cur
            else: cur += 1
    return T[out]
class Bin:
    """differences in planes of bytes: the high ones are nearly all 0, so gzip makes a third of what plain numbers take. js/places.js (open16, open8, openI) undoes it"""
    def __init__(s): s.b = bytearray()
    def add(s, b): o = len(s.b); s.b += b; return o
    def i16(s, a):
        a = np.asarray(a, np.int64); d = np.diff(a, axis=0, prepend=np.zeros((1, a.shape[1]), np.int64)); d = ((d + 32768) & 65535) - 32768; z = ((d << 1) ^ (d >> 63)) & 65535; return s.add(b''.join((z[:, c] & 255).astype(np.uint8).tobytes() + (z[:, c] >> 8).astype(np.uint8).tobytes() for c in range(a.shape[1])))
    def i8(s, a): a = np.asarray(a, np.int64); return s.add((np.diff(a, axis=0, prepend=np.zeros((1, a.shape[1]), np.int64)) & 255).astype(np.uint8).T.tobytes())
    def idx(s, T):
        top = 0; c = []
        for v in np.asarray(T).ravel().tolist():
            c.append(top - v)
            if v == top: top += 1
        return s.add((np.array(c) & 255).astype(np.uint8).tobytes() + (np.array(c) >> 8).astype(np.uint8).tobytes())
def shape(B, V, N, U, k, x, lods, rough=False):
    """x: five numbers a point (sheet, wave, sun, second sun, openness); the piece k lies beside the place, the openness beside the direction. Nothing is written finer than the eye can see: places to 1.2 mm, paint to an eighth of a dot, directions in 63 steps, openness in 32, light in 64 (eight suns in bits: as they are). open() in js/places.js makes the numbers big again"""
    HALF = 1 if rough else 4
    lods = [cached(T, len(V)) for T in lods]; al = np.concatenate([T.ravel() for T in lods]); _, first = np.unique(al, return_index=True); vs = al[np.sort(first)]; mp = np.full(len(V), -1); mp[vs] = np.arange(len(vs)); n = len(vs); assert n < 65536, n
    P = V[vs]; c = (P.max(0) + P.min(0)) / 2; S = float(np.abs(P - c).max()) * 1.0001; M = N[vs] / np.maximum(np.linalg.norm(N[vs], axis=1, keepdims=True), 1e-6)
    I = mp[np.concatenate([T for T in lods])]; q = max(1, int(.0012 / (S / 32767))); j = dict(n=n, q=q, c=[round(float(v), 4) for v in c], s=round(S, 5), p=B.i16(np.column_stack([np.round((P - c) / S * 32767 / q), k[vs]])), nm=B.i8(np.column_stack([np.round(M * 63), np.minimum(np.round(x[vs, 4] / 4), 31)])), uv=B.i16(np.round(np.clip(U[vs], 0, 1) * 8191)), x=B.i8(np.column_stack([x[vs, 0], np.minimum(np.round(x[vs, 1:4] / [4, HALF, HALF]), 255 if rough else 63)])), i=B.idx(I), lod=[], box=np.round([P.min(0), P.max(0)], 3).tolist()); o = 0
    for T in lods: j['lod'].append([o, 3 * len(T)]); o += 3 * len(T)
    return j
def body(B, o, base, sun):
    """sun: 'round' for things that stand in many directions, else the one or two directions of the sun in their frame"""
    if sun == 'round': s = np.column_stack([evened(o, o['bits'] if 'bits' in o else bits(o)), np.zeros(len(o['V']))])
    else: s = np.round(lit(o, sun) * 255); s = np.column_stack([s, s])[:, :2]
    return shape(B, o['V'], o['N'], o['U'], o['k'], np.column_stack([o['S'] + base, np.round(o['wave'] * 255), s, np.round(o['ao'] * 127)]).astype(np.int64), o['lods'], sun == 'round')
def bands(B, parts):
    """all cracks of one thing: one shape, its three "distances" are: always there, from two thirds on, from one third on"""
    parts = [p for p in parts if len(p['T'])]
    if not parts: return None
    V, N, U, k, w = (np.concatenate([p[f] for p in parts]) for f in ('V', 'N', 'U', 'k', 'w')); o = 0; T = {0: [], 1: [], 2: []}
    for p in parts: T[int(p['w'][0])].append(p['T'] + o); o += len(p['V'])
    L = [np.concatenate(T[i]) if T[i] else np.zeros((0, 3), int) for i in (0, 2, 1)]; j = shape(B, V, N, U, k, np.column_stack([w, w * 0, w * 0 + 255, w * 0 + 255, w * 0 + 127]).astype(np.int64), [t for t in L if len(t)]); have_ = iter(j['lod']); j['lod'] = [next(have_) if len(t) else [0, 0] for t in L]; return j

# ---------------------------------------------------------------- packing paint
def mips(img):
    f = img.astype(np.float32) / 255; f[..., :3] = np.where(f[..., :3] > .04045, ((f[..., :3] + .055) / 1.055) ** 2.4, f[..., :3] / 12.92)
    while True:
        o = f.copy(); o[..., :3] = np.where(f[..., :3] > .0031308, 1.055 * np.maximum(f[..., :3], 1e-9) ** (1 / 2.4) - .055, f[..., :3] * 12.92); yield np.uint8(np.clip(o * 255 + .5, 0, 255)); h, w = f.shape[:2]
        if w <= 4: return
        f = cv2.resize(f, (w // 2, h // 2), interpolation=cv2.INTER_AREA)
def press(img, block):
    """one sheet with its smaller versions, from the drawer if it was pressed before"""
    f = f"{KEEP}/{zlib.crc32(np.ascontiguousarray(img)):08x}_{block}.bin"
    if os.path.exists(f): return pickle.load(open(f, 'rb'))
    r = []; t = f'{KEEP}/{os.getpid()}'
    for m in mips(img): cv2.imwrite(t + '.png', cv2.cvtColor(m, cv2.COLOR_RGBA2BGRA)); subprocess.run([ASTC, '-cs', t + '.png', t + '.astc', block, '-medium', '-silent', '-j', '4'], check=True); r.append((m.shape[1], m.shape[0], open(t + '.astc', 'rb').read()[16:]))
    pickle.dump(r, open(f, 'wb')); return r
READY = {}
def keep(f, b): READY[f] = b
def deliver():
    """all files change in the same moment, when everything is ready: others load them while this runs, and new shapes with old paint are a ruin"""
    for f, b in READY.items(): open(f + '.new', 'wb').write(b)
    for f in READY: os.replace(f + '.new', f)
def webp(s):
    """OpenCV packs the fourth layer without any loss, which made half of the file: here it may be 3 steps of 255 off"""
    from io import BytesIO; from PIL import Image; b = BytesIO(); Image.fromarray(s).save(b, 'WEBP', quality=82, alpha_quality=75, method=4, exact=True); return b.getvalue()
def sheets(group, imgs):
    """places.<group>.astc for the headset, places.<group>.webp (one column of sheets) for everything else"""
    I = []
    for i in imgs: i = np.ascontiguousarray(i).copy(); a = i[..., 3].astype(np.int32); i[..., 3] = np.where(a < 128, 127 - a, a); I.append(i)
    P = [press(i, BLOCK[group]) for i in I]; lv = []; data = bytearray()
    for k in range(len(P[0])): b = b''.join(p[k][2] for p in P); lv.append([P[0][k][0], P[0][k][1], len(data), len(b)]); data += b
    head = json.dumps(dict(block=BLOCK[group], levels=lv, depth=len(I))).encode(); head += b' ' * ((4 - len(head) % 4) % 4); z = gzip.compress(struct.pack('<I', len(head)) + head + bytes(data), 9, mtime=0); keep(f'{FP}/places.{group}.astc.gz', z)
    s = np.vstack(I); s[..., 3] = np.maximum(s[..., 3], 2); keep(f'{FP}/places.{group}.webp', webp(s)); print(f'  places.{group}: {len(I)} sheets, headset {len(z) / 1e6:.2f} MB, others {len(READY[f"{FP}/places.{group}.webp"]) / 1e6:.2f} MB')

# ---------------------------------------------------------------- what the game has to know about each thing
def tidy(v):
    if isinstance(v, dict): return {str(k): tidy(x) for k, x in v.items()}
    if isinstance(v, (list, tuple, np.ndarray)): return [tidy(x) for x in v]
    if isinstance(v, (bool, np.bool_)): return bool(v)
    if isinstance(v, (int, np.integer)): return int(v)
    if isinstance(v, (float, np.floating)): r = round(float(v), 3); return int(r) if r == int(r) else r
    return v
def know(o, *more):
    """tall: how high the stone stands in each solid circle, in metres"""
    m = o['meta']; V = o['V'][np.unique(o['lods'][0])]; high = lambda c: max([0., *V[np.hypot(V[:, 0] - c[0], V[:, 2] - c[1]) < max(c[2], .3), 1]]); return tidy(dict({f: m[f] for f in ('size', 'solid', 'sockets', 'pivots', 'colours') + more if f in m}, tall=[high(c) for c in m.get('solid') or []]))
def heart(n):
    o = have('heart_' + n, (9, 8.3, 6.4), ((0, 0, 3.22), (-1.54, 0, 2.38), (1.54, 0, 2.38))); d = read('heart_' + n) or {}; m = o['meta']; k = o['k']
    if n == 'sun':
        p = np.asarray(d['part']) if 'part' in d else np.zeros(len(k), int); wheel = (p > 0) & ((k == 0) | (k == 9)); hi = (k == 9) & (o['V'][:, 1] > 2.9) & np.isin(np.arange(len(k)), [i for a, b in m.get('cards', []) for i in range(a, b)]); k = np.where(wheel & (k == 0), 10 + p, k); k = np.where(hi, 10, k)
        o['k'] = k; w = [c for c in m.get('cracks', [])]; cr = [strips([c['line'] for c in w if c['life'] == q], o, q) for q in (2, 1)]
    else:
        p = np.asarray(m['fall']) if 'fall' in m else np.zeros(len(k), int); k = np.where((p > 0) & (k == 0), 10 + p, k)
        if 'ranges' in m and 'horn_feet' in m: a, b = m['ranges']['horns']; F = np.array([m['horn_feet'][f] for f in ('left', 'right', 'small_left', 'small_right')], float); i = np.arange(a, b); g = np.linalg.norm((o['V'][i][:, None] - F[None])[..., [0, 2]], axis=2).argmin(1); k = k.copy(); k[i] = 16 + horns(o, i, g)
        o['k'] = k; R = np.random.default_rng(5); seeds = [(1.9 * math.sin(a) * .8, y, 1.9 * math.cos(a)) for a, y in zip(np.linspace(0, math.tau, 22, endpoint=False) + R.uniform(-.1, .1, 22), R.uniform(2.6, 5., 22))]; w = walk(o, seeds, 10, .2, .1, 7); cr = [strips(w[:8], o, 2), strips(w[8:], o, 1)]
        for c in m.get('cracks', []):
            if 'pieces 6 and 7' in c.get('where', '') and 'home' in m: cr.append(strips(at_home(c['points'], o, m), o, 0))
    j = know(o, 'home', 'horn_feet', 'fall_pivots'); j['fall'] = tidy(m['fall']) if n == 'sun' and 'fall' in m else None; j['bits'] = lumps(o); j['with'] = goes_with(o, m) if n == 'moon' else None; return o, j, cr
def lumps(o):
    """middle and half size of every loose piece, for the dust it bursts into"""
    r = {}; T = o['lods'][0]
    for q in range(1, 20):
        p = o['V'][np.unique(T[o['k'][T[:, 0]] == q])]
        if len(p) > 20 and q not in (9, 10): c = (p.min(0) + p.max(0)) / 2; r[q] = [*c, np.linalg.norm(p - c, axis=1).mean() * 1.15]
    return tidy(r)
def goes_with(o, m):
    """each loose piece of the moon, once it is home, falls with the part of the ball it touches"""
    from scipy.spatial import cKDTree
    if 'home' not in m: return None
    T = o['lods'][1]; ball = np.unique(T[(o['k'][T[:, 0]] >= 11) & (o['k'][T[:, 0]] <= 15)]); tree = cKDTree(o['V'][ball]); r = {}
    for q, h in m['home'].items(): p = o['V'][np.unique(T[o['k'][T[:, 0]] == q])]; p = np.array(h['home']) + (p - h['now']) @ np.array(h['turn'], float).T; d, i = tree.query(p); near = np.argsort(d)[:max(20, len(d) // 5)]; r[int(q)] = int(np.bincount(o['k'][ball[i[near]]]).argmax())
    return tidy(r)
def horns(o, i, g):
    """a horn is one closed thing: all its points go with the foot most of them stand next to"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    n = len(o['V']); T = np.concatenate(o['lods']); q = np.round(o['V'] * 500).astype(np.int64); _, w = np.unique(q, axis=0, return_inverse=True); w = w.ravel(); _, c = connected_components(coo_matrix((np.ones(2 * len(T)), (np.r_[w[T[:, 0]], w[T[:, 1]]], np.r_[w[T[:, 1]], w[T[:, 2]]])), shape=(n, n)), directed=False); c = c[w[i]]; r = g.copy()
    for q in np.unique(c): s = c == q; r[s] = np.bincount(g[s]).argmax()
    return r
def at_home(P, o, m):
    """the crack over the loose pieces 6 and 7 is given as they lie in the whole moon: back to where they hang now"""
    from scipy.spatial import cKDTree
    out = []
    for k in (6, 7):
        h = m['home'][k]; A = np.array(h['turn'], float); q = (np.array(P, float) - h['home']) @ A + h['now']; T = o['lods'][0]; T = T[o['k'][T[:, 0]] == k]; C = o['V'][T].mean(1); M = o['N'][T].mean(1); D, i = cKDTree(C).query(q); L = [(*C[a], *(M[a] / np.linalg.norm(M[a])), .09) for d, a in zip(D, i) if d < .35]
        if len(L) > 2: out.append(L)
    return out
def pool(n):
    o = have('pool_' + n, (11.3, .3, 11.3), ((0, -3, 1.9),)); m = o['meta']; st = m.get('statue') or dict(name='st_badger' if n == 'sun' else 'st_raven', k=1, foot=[0, .3, -3]); s = have(st['name'], (4.6, 5.5, 3.2), ((0, 0, 1.2),)); f = np.array(st['foot'], float); lo, hi = s['V'].min(0), s['V'].max(0); c = (lo + hi) / 2; q = float(st.get('k', 1))
    move(s, q, f - np.array([c[0], lo[1], c[2]]) * q); r = join(o, s, len(o['tex'])); j = know(o, 'water', 'falls', 'ball', 'crescent'); j['statue'] = tidy(dict(st)); return r, j
def loose(o):
    """the six stones outside stand each on its own ground: numbers 11 to 16, and where they stand"""
    i = np.where(o['k'] == 2)[0]
    if not len(i): return []
    C = np.array([c[:2] for c in o['meta']['solid'] if np.hypot(*c[:2]) > 9.4 and c[2] < .62], float); g = np.linalg.norm(o['V'][i][:, None, [0, 2]] - C[None], axis=2).argmin(1); o['k'][i] = 11 + g; return tidy(C)
CAMPS = dict(small=(1, .7, 5), medium=(2, .85, 5.5), large=(3, 1., 6.5), ancient=(5, 1.3, 8)); RING = {1: [0], 2: [-40, 40], 3: [0, -64, 64], 5: [0, -50, 50, -98, 98]}
def waking(M, r0=.65):
    """where the waking stones of every camp stand: at its back and sides, with their backs in the wood and as little of them as can be on the ground where one fights, never in front of its mouth. They look at whoever comes in through the mouth.
    [x, z, radius (all paces), turn, size, camp, lean]. The dusky half is the exact image of the sunny one. A stone that finds no room is left out, and the last lines say so"""
    n = 2 * int(M['half']); B = np.array(M['blocked'], np.uint8) if not isinstance(M['blocked'][0], str) else np.array([[int(c) for c in r] for r in M['blocked']], np.uint8); B = B.reshape(n, n); h = n // 2; H = np.array(M['height'], float).reshape(n + 1, n + 1); T = np.array([[t[0], t[1], .33 * t[3]] for t in M['trees']] + [[t[0], t[1], .6 * t[3]] for t in M.get('rocks', [])], float); C = M['camps']; out = [[] for _ in C]; rnd = np.random.default_rng(3)
    shut = lambda p: B[min(max(int(math.floor(p[1] + h)), 0), n - 1), min(max(int(math.floor(p[0] + h)), 0), n - 1)] > 0; high = lambda p: H[int(np.clip(round(p[1] + h), 0, n)), int(np.clip(round(p[0] + h), 0, n))]; left = []
    for i, c in enumerate(C):
        if c['side']: continue
        num, size, R = CAMPS[c.get('level', 'large' if c['big'] else 'small')]; r = r0 * size / .7; o = np.array([c['x'], c['z']], float); m = np.array(c.get('mouth', [0, 0]), float); f = (m - o) / max(np.hypot(*(m - o)), .1); back = math.atan2(-f[0], -f[1]); got = out[i]
        for a0 in RING[num]:
            best = None
            for da in range(-30, 31, 3):
                a = back + math.radians(a0 + da); d = np.array([math.sin(a), math.cos(a)]); rim = 0.
                while rim < 9 and not shut(o + d * rim) and (np.hypot(*(T[:, :2] - o - d * rim).T) > T[:, 2]).all(): rim += .15
                for q in np.arange(r + 1.9, 9.5, .15):
                    p = o + d * q; into = q - r - rim          # into: how far its face stands back in the wood
                    if into > .45 or q > R + 2: break
                    if any(np.hypot(*(p - g[:2])) < r + g[2] + .25 for g in got): continue
                    trunk = np.maximum(r * .85 + T[:, 2] - np.hypot(*(T[:, :2] - p).T), 0).max(); slope = max(high(p + e) for e in np.array([[r, 0], [-r, 0], [0, r], [0, -r]])) - min(high(p + e) for e in np.array([[r, 0], [-r, 0], [0, r], [0, -r]]))
                    if trunk > .3 or slope > 1.3: continue
                    cost = abs(da) * .02 + max(-into, 0) * .55 + trunk * 2 + slope * .5 + max(2.6 - (q - r), 0) * .8
                    if best is None or cost < best[0]: best = (cost, p, into)
            if best is None: left.append(f"camp {i} ({c.get('level')}): no room for the stone at {a0}"); continue
            p = best[1]; s = size * (1 if a0 == 0 else .93) * rnd.uniform(.97, 1.03); w = m - p; got.append([p[0], p[1], r * s / size, math.atan2(w[0], w[1]) + rnd.uniform(-.12, .12), s, i, rnd.uniform(-.05, .05)])
    for i, c in enumerate(C):
        if c['side']: j = min((q for q in range(len(C)) if not C[q]['side']), key=lambda q: abs(C[q]['x'] + c['x']) + abs(C[q]['z'] + c['z'])); out[i] = [[-g[0], -g[1], g[2], (g[3] + 2 * math.pi) % (2 * math.pi) - math.pi, g[4], i, g[6]] for g in out[j]]
    for t in left: print('  ' + t)
    return tidy([g for o in out for g in o])
# ---------------------------------------------------------------- what towers wear and what breaks off them
# eight small paints on the lowest strip of the sheet of the waking stone: bronze, iron, cloth of either side, bone, broken stone of either side, light of either side
STRIP = ('bronze', 'iron', 'teal', 'violet', 'bone', 'stone_sun', 'stone_dusk', 'light'); HIGH = .9375
def tones(n, plain_):
    """three tones of a tower's own wall, dark, middle and light, so that what is added is of the same stone"""
    d = read(n)
    if d is None: return plain_
    V = np.asarray(d['V']); p = np.asarray(d.get('piece', np.zeros(len(V)))); i = np.where((p == 0) & (V[:, 1] > .25 * V[:, 1].max()) & (V[:, 1] < .62 * V[:, 1].max()))[0]; u = np.clip(np.asarray(d['U'])[i] * 1024, 0, 1023).astype(int); t = np.asarray(d['tex']); t = t if t.ndim == 4 else t[None]; c = t[np.asarray(d.get('S', np.zeros(len(V), int)), int)[i], u[:, 1], u[:, 0], :3].astype(float); c = c[np.argsort(c @ [.3, .6, .1])]; m = len(c); return ['#%02x%02x%02x' % tuple(int(v) for v in c[int(a * m):int(b * m)].mean(0)) for a, b in ((.35, .6), (.8, .95), (.05, .25))]
def wall(n, w=128, h=64):
    """a piece of a tower's own painted wall, as large as one of the small paints: the one with the clearest stones among all that lie wholly inside one piece of its picture. None if there is none"""
    d = read(n)
    if d is None or 'piece' not in d: return None
    V, U, T = np.asarray(d['V']), np.asarray(d['U']) * 1024, np.asarray(d['lods'][0]).reshape(-1, 3); p = np.asarray(d['piece']); S = np.asarray(d.get('S', np.zeros(len(V), int)), int); top = V[:, 1].max(); C = V[T].mean(1); T = T[(p[T[:, 0]] == 0) & (S[T[:, 0]] == 0) & (C[:, 1] > .18 * top) & (C[:, 1] < .8 * top)]; m = np.zeros((1024, 1024), np.uint8)
    for t in T: cv2.fillConvexPoly(m, np.round(U[t] * 16).astype(np.int32), 1, shift=4)
    t = np.asarray(d['tex']); t = (t if t.ndim == 4 else t[None])[0]; g = t[..., :3].astype(np.float64) @ [.3, .6, .1]; best = None; mid = np.median(g[m > 0])
    for a, b in ((w, h), (h, w), (w * 3 // 4, h * 3 // 4), (h * 3 // 4, w * 3 // 4)):
        full = cv2.boxFilter(m.astype(np.float32), -1, (a, b), normalize=True, anchor=(0, 0), borderType=cv2.BORDER_CONSTANT); mean = cv2.boxFilter(g, -1, (a, b), anchor=(0, 0), borderType=cv2.BORDER_CONSTANT); dev = np.sqrt(np.maximum(cv2.boxFilter(g * g, -1, (a, b), anchor=(0, 0), borderType=cv2.BORDER_CONSTANT) - mean ** 2, 0)); q = np.where(full[:1024 - b, :1024 - a] > .9995, -np.abs(dev[:1024 - b, :1024 - a] - 17) - .5 * np.abs(mean[:1024 - b, :1024 - a] - mid - 6), -1e9); y, x = np.unravel_index(q.argmax(), q.shape)
        if q[y, x] > -1e8: best = t[y:y + b, x:x + a, :3]; break
    if best is None: return None
    if best.shape[0] > best.shape[1]: best = np.rot90(best)
    return cv2.resize(np.ascontiguousarray(best), (w, h), interpolation=cv2.INTER_CUBIC)
def strip():
    R = np.random.default_rng(5); h = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float); out = np.zeros((64, 1024, 4), np.uint8); Y, X = np.mgrid[0:64, 0:128]
    fog = lambda k: cv2.resize(R.random((max(2, 64 // k), max(2, 128 // k))).astype(np.float32), (128, 64), interpolation=cv2.INTER_CUBIC)[..., None]
    for i, (a, b, c, gloss) in enumerate((('#6e5230', '#a5834a', '#56705f', 58), ('#34343a', '#5e5e66', '#4a3a30', 46), ('#234a53', '#35656c', '#1a343c', 0), ('#35264a', '#54407a', '#231a33', 0), ('#7d6f54', '#a3946f', '#54493a', 12), (*tones('tower_sun', ('#6e6b60', '#94907f', '#4c4a42')), 0), (*tones('tower_dusk', ('#3a3f50', '#565c70', '#272a36')), 0))):
        p = h(a) + (h(b) - h(a)) * np.clip(fog(8) * 1.5 - .25, 0, 1); p = p + (h(c) - p) * np.clip(fog(16) * 1.8 - .9, 0, 1) * .8; p *= .88 + .24 * fog(3)
        if i in (2, 3): p *= (.84 + .20 * np.sin(X / 128 * math.tau * 3.5 + .6 * np.sin(Y / 9)))[..., None]; e = np.clip((np.abs(X / 64 - 1) - .80) * 20, 0, 1)[..., None]; p = p + (h('#a07038' if i == 2 else '#6a5aa0') - p) * e * .8
        if i > 4 and (q := wall(('tower_sun', 'tower_dusk')[i - 5])) is not None: p = q
        out[:, 128 * i:128 * (i + 1), :3] = np.clip(p, 0, 255); out[:, 128 * i:128 * (i + 1), 3] = gloss
    for i, (a, b, c) in enumerate((('#8b4c28', '#b07443', '#c8a884'), ('#3b2669', '#6c51a2', '#a599d6'))):          # own light makes them stronger: they show as #b4601c #e89a3c #ffdc9c and #4b2a86 #8f63d6 #dcc8ff
        x = np.clip(1 - np.hypot((X[:, :64] - 32) / 34, (Y[:, :64] - 32) / 34) + (fog(8)[:, :64, 0] - .5) * .5, 0, 1)[..., None]; p = h(a) + (h(b) - h(a)) * np.clip(x * 2, 0, 1); p = p + (h(c) - p) * np.clip(x * 2.4 - 1.3, 0, 1); out[:, 896 + 64 * i:960 + 64 * i, :3] = p; out[:, 896 + 64 * i:960 + 64 * i, 3] = 255
    return out
def patch(U, name):
    """0 to 1 across one of the small paints becomes its place on the sheet"""
    i = STRIP.index(name.split('/')[0]) if name[:5] != 'light' else 7; w = 1 / 8; x = i * w
    if name[:5] == 'light': w /= 2; x += w * (name[-1] == '1')
    return np.stack([x + w * (.12 + .76 * np.clip(U[:, 0], 0, 1)), HIGH + (1 - HIGH) * (.12 + .76 * np.clip(U[:, 1], 0, 1))], 1)
class Dress:
    """gathers small parts made of flat faces: every face has points of its own, so its edges are sharp"""
    def __init__(s): s.V, s.N, s.U, s.k, s.w, s.a, s.T, s.n, s.twist = [], [], [], [], [], [], [], 0, 0.          # twist: how far what comes now is turned on its own spot
    def add(s, V, U, T, paint, k, wave=None, ao=.8, N=None):
        V = np.asarray(V, float); T = np.asarray(T).reshape(-1, 3); U = np.asarray(U, float)
        if N is None: A = V[T]; n = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); N = np.repeat(n, 3, 0); wave = None if wave is None else np.asarray(wave, float)[T.ravel()]; V, U = V[T.ravel()], U[T.ravel()]; T = np.arange(len(V)).reshape(-1, 3)
        s.V.append(V); s.N.append(np.asarray(N, float)); s.U.append(patch(U, paint)); s.k.append(np.full(len(V), k)); s.w.append(np.zeros(len(V)) if wave is None else wave); s.a.append(np.full(len(V), ao)); s.T.append(T + s.n); s.n += len(V)
    def turned(s, V, az, r, y, x=0.):
        """stood up r metres from the middle in the direction az, looking that way. x: first moved so far sideways in its own frame"""
        V = np.asarray(V, float) + [x, 0, 0]; c, q = math.cos(s.twist), math.sin(s.twist); V = np.stack([c * V[:, 0] + q * V[:, 2], V[:, 1] + y, c * V[:, 2] - q * V[:, 0] + r], 1); c, q = math.cos(az), math.sin(az); return np.stack([c * V[:, 0] + q * V[:, 2], V[:, 1], c * V[:, 2] - q * V[:, 0]], 1)
    def block(s, w, h, d, az, r, y, paint, k, top=.8, lean=0., x=0.):
        """a hewn block: w wide, h high, d deep, its upper face smaller by top, leaning outward"""
        a = np.array([-1, 1, 1, -1]) * w / 2; z = np.array([1, 1, -1, -1]) * d / 2; V = np.concatenate([np.stack([a, a * 0, z], 1), np.stack([a * top, a * 0 + h, z * top + lean * h], 1)]); F = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]; P, U, T = [], [], []
        for f in F: b = len(P); P += [V[i] for i in f]; U += [(0, 1), (1, 1), (1, 0), (0, 0)]; T += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
        s.add(s.turned(P, az, r, y, x), U, T, paint, k)
    def spike(s, w, d, h, az, r, y, paint, k, lean=0., mid=.45, x=0.):
        """a flat kite: widest at mid of its height, a ridge in front and behind"""
        V = [(-w * .35, 0, 0), (0, 0, d * .5), (w * .35, 0, 0), (0, 0, -d * .5), (-w / 2, h * mid, 0), (0, h * mid, d * .5), (w / 2, h * mid, 0), (0, h * mid, -d * .5), (0, h, 0)]; V = np.array(V) + np.array([[0, 0, lean * p[1]] for p in V]); T = []; U = [(p[0] / w + .5, 1 - p[1] / h) for p in V]
        for i in range(4): j = (i + 1) % 4; T += [(i, j, 4 + j), (i, 4 + j, 4 + i), (4 + i, 4 + j, 8)]
        s.add(s.turned(V, az, r, y, x), U, T, paint, k)
    def tusk(s, pts, rad, az, r, y, paint, k, n=6):
        P = np.array(pts, float); g = np.gradient(P, axis=0); g /= np.linalg.norm(g, axis=1, keepdims=True); V, U, N, T = [], [], [], []
        for i in range(len(P)):
            u = np.array([1., 0, 0]); v = np.cross(g[i], u)
            for j in range(n + 1): a = j / n * math.tau; q = u * math.cos(a) + v * math.sin(a); V.append(P[i] + q * rad[i]); N.append(q); U.append((j / n, i / (len(P) - 1)))
            if i:
                for j in range(n): a = (i - 1) * (n + 1) + j; b = a + n + 1; T += [(a, a + 1, b + 1), (a, b + 1, b)]
        V = s.turned(V, az, r, y); c, q = math.cos(az + s.twist), math.sin(az + s.twist); N = np.array(N); N = np.stack([c * N[:, 0] + q * N[:, 2], N[:, 1], c * N[:, 2] - q * N[:, 0]], 1); s.add(V, U, T, paint, k, N=N)
    def flag(s, w, h, az, R, y, paint, k, ny=5, torn=0.):
        """cloth that hangs down the wall. R: how far from the middle at the top and at the foot. The lower it is the more it waves"""
        nx = 4 if ny > 3 else 2; V, U, W, T = [], [], [], []; q = np.random.default_rng(int(az * 100) & 255)
        for j in range(ny + 1):
            for i in range(nx + 1): f = j / ny; x = i / nx - .5; cut = torn * q.uniform(0, 1) * (j == ny) - .16 * h * (1 - abs(x) * 2) * (j == ny); V.append((x * w * (1 - .10 * f), -h * f + cut * h if torn else -h * f + cut, R[0] + (R[1] - R[0]) * f + .035 * math.sin(i * 2.1 + j) * f)); U.append((i / nx, f)); W.append(f * .8)
        for j in range(ny):
            for i in range(nx): a = j * (nx + 1) + i; b = a + nx + 1; T += [(a, b, b + 1), (a, b + 1, a + 1)]          # once: both sides are drawn anyway, and the side that looks inward would lie on top and in the shade
        n = np.tile([0., .1, 1.], (len(V), 1)); c, z = math.cos(az), math.sin(az); s.add(s.turned(V, az, 0, y), U, T, paint, k, W, N=np.stack([c * n[:, 0] + z * n[:, 2], n[:, 1], c * n[:, 2] - z * n[:, 0]], 1))
    def hoop(s, r, y0, y1, paint, k):
        """a band round the body. r: how far out, for each of its corners"""
        n = len(r); V, U, T = [], [], []
        for i in range(n):
            a, b = i / n * math.tau, (i + 1) / n * math.tau; p, q = r[i], r[(i + 1) % n]; f = lambda a, r, y: (math.sin(a) * r, y, math.cos(a) * r)
            for A in ((f(a, p, y0), f(b, q, y0), f(b, q, y1), f(a, p, y1)), (f(a, p, y1), f(b, q, y1), f(b, q - .09, y1 + .02), f(a, p - .09, y1 + .02))): o = len(V); V += A; U += [(i % 4 / 4, 1), (i % 4 / 4 + .25, 1), (i % 4 / 4 + .25, 0), (i % 4 / 4, 0)]; T += [(o, o + 1, o + 2), (o, o + 2, o + 3)]
        s.add(V, U, T, paint, k)
    def floor(s, R, low, paint, k, seed):
        """the underside of a tower, masonry torn out of the ground: seen only while it topples, else it lies in the ground, under the black bottom of the sculpt. R: how far out, for each of its corners. low: how deep the sculpt reaches"""
        n = len(R); D = np.random.default_rng(seed); at = lambda r, y: [(math.sin(i / n * math.tau) * r[i], y[i], math.cos(i / n * math.tau) * r[i]) for i in range(n)]; V = np.array(at(R, [low - .01] * n) + at([r * D.uniform(.5, .74) for r in R], low - D.uniform(.03, .17, n)) + [(0, low - .09, 0)]); T = [t for i in range(n) for j in [(i + 1) % n] for t in ((i, n + j, j), (i, n + i, n + j), (n + i, 2 * n, n + j))]; s.add(V, V[:, [0, 2]] / (2.1 * max(R)) + .5, T, paint, k, ao=.6)
    def done(s): f = lambda a: np.concatenate(a); return dict(V=f(s.V), N=f(s.N), U=f(s.U), k=f(s.k), wave=f(s.w), ao=f(s.a), T=f(s.T))
def reach(o, y, az, dy=.10, da=.16):
    """how far the near body stands out at a height, in a direction"""
    V = o['V'][np.unique(o['lods'][0])]; V = V[np.abs(V[:, 1] - y) < dy]; a = np.abs((np.arctan2(V[:, 0], V[:, 2]) - az + math.pi) % math.tau - math.pi); f = V[a < da]; return float(np.quantile(np.hypot(f[:, 0], f[:, 2]), .85)) if len(f) > 2 else (reach(o, y, az, dy * 2, da * 1.6) if da < 1 else 1.)
def wears(o, dusk, q):
    """q: 0 near, 1 middle, 2 far. 4: what the second tower of a lane has more than the first, 5: the third, 6: the two at the heart"""
    D = Dress(); n = (24, 12, 6)[q]; E = np.arange(4) * math.pi / 2 + math.pi / 4; w = (18, 10, 6)[q]; D.floor([reach(o, .14, i / w * math.tau) * .97 for i in range(w)], min(0., float(o['V'][np.unique(o['lods'][0]), 1].min())), 'stone_dusk' if dusk else 'stone_sun', 0, 7 + q)
    if not dusk:
        D.hoop([reach(o, .98, i / n * math.tau) + .035 for i in range(n)], .88, 1.07, 'bronze', 4)
        if q == 0:
            for i in range(12): a = i / 12 * math.tau + .13; D.spike(.09, .07, .09, a, reach(o, .98, a) + .05, .93, 'bronze', 4, mid=.5)
        for a in (math.pi / 2, -math.pi / 2, math.pi): r = reach(o, 2.75, a); D.flag(.46, 1.25, a, (r + .02, max(reach(o, 1.5, a) + .06, r - .16)), 2.62, 'teal', 4, (5, 2, 1)[q]); D.block(.58, .07, .07, a, r + .02, 2.60, 'bronze', 4, 1.)
        for a in E:
            if q: D.block(.36, .58, .34, a, 1.07, .18, 'stone_sun', 5, .82)          # no higher than the waist: whoever walks round the tower has his eyes above them
            else:
                for i, (w, h, g) in enumerate(((.42, .21, .0), (.37, .19, .05), (.33, .18, -.04))): D.block(w, h - .012, w * .96, a + g, 1.07 + .015 * (i & 1), .18 + (0, .21, .40)[i], 'stone_sun', 5, .93)
            if q < 2: D.block(.40, .09, .38, a, 1.07, .75, 'bronze', 5, 1.10)
            D.spike(.25, .23, .32, a, 1.07, .82, 'light0', 5, mid=.3)
        r = max(reach(o, 3.02, i / 8 * math.tau) for i in range(8)) + .02; D.hoop([r] * n, 2.98, 3.11, 'bronze', 6)
        for i in range(8): a = i / 8 * math.tau + math.pi / 8; D.spike(.25, .09, .66 if i & 1 else .50, a, r - .03, 3.07, 'bronze', 6, .16, .34)
    else:
        r = [reach(o, 1.02, i / n * math.tau) for i in range(n)]; D.hoop([min(v, np.median(r) * 1.07) + .035 for v in r], .93, 1.11, 'iron', 4)
        if q < 2:
            for i in range(12 if q == 0 else 6): a = i / (12 if q == 0 else 6) * math.tau + .26; r = reach(o, 1.02, a); D.tusk([(0, 0, 0), (0, .02, .11), (0, .09, .22)], (.05, .035, .004), a, r, 1.01, 'iron', 4, 4)
        for a in (2.25, -2.25, math.pi): r = reach(o, 3.25, a); D.flag(.44, 1.5, a, (r + .02, max(reach(o, 1.9, a) + .06, r - .10)), 3.30, 'violet', 4, (5, 2, 1)[q], .18); D.block(.56, .07, .07, a, r + .02, 3.28, 'iron', 4, 1.)
        for i, a in enumerate(E):
            D.block(.40, .92 + .16 * (i & 1), .20, a, 1.17, -.05, 'stone_dusk', 5, .45, .14)
            if q == 0: D.block(.26, .50 + .1 * (i & 1), .16, a - .16, 1.24, -.05, 'stone_dusk', 5, .4, .22)
            D.spike(.20, .18, .62, a + .20, 1.17, .02, 'light1', 5, .16, .4)
            if q < 2: D.spike(.13, .12, .38, a - .22, 1.19, .02, 'light1', 5, .25, .4)
        for i in range(6): a = (i + .5) / 6 * math.tau; D.tusk([(0, 0, 0), (0, .16, .16), (0, .42, .22), (0, .70, .14)], (.09, .08, .055, .008), a, reach(o, 3.75, a) - .10, 3.62, 'bone', 6, (6, 5, 3)[q])
    return D.done()
def chip(o, spots, paint):
    """parts that break off: all triangles round a spot get the piece number k and points of their own, and the wound is closed underneath with broken stone. spots: {k: (place, how far round it in x y z)}"""
    V, k = o['V'], o['k']; L = []; add = {f: [] for f in ('V', 'N', 'U', 'k', 'wave', 'ao', 'S')}; n = len(V); at = {}; _, same = np.unique(np.round(V, 3), axis=0, return_inverse=True); same = same.ravel(); first = {}; [first.setdefault(int(a), i) for i, a in enumerate(same.tolist())]
    for T0 in o['lods']:
        T0 = np.array(T0); T = T0.copy(); M = V[T0].mean(1); new_ = []; free = k[T0[:, 0]] == 0
        for q, (c, r) in spots.items():
            f = (((M - c) / r) ** 2).sum(1) < 1; f &= free
            if f.sum() < 3: continue
            free &= ~f; e = np.concatenate([same[T0[f]][:, [a, b]] for a, b in ((0, 1), (1, 2), (2, 0))]); back = {(b, a) for a, b in e.tolist()}
            rim = {a: b for a, b in e.tolist() if (a, b) not in back}; u = np.unique(T0[f]); m = np.full(len(V), -1); m[u] = n + np.arange(len(u)); n += len(u); [add[g].append(o[g][u] if g != 'k' else np.full(len(u), q)) for g in add]; T[f] = m[T0[f]]; at.setdefault(q, M[f].mean(0)); way = np.asarray(c, float) * [1, 0, 1]; way = way / max(np.linalg.norm(way), .01) * .6 + [0, .8, 0]
            while rim:          # every closed edge of the wound becomes a flat hollow of broken stone
                a = next(iter(rim)); loop = [a]; b = rim.pop(a)
                while b in rim and b != loop[0]: loop.append(b); b = rim.pop(b)
                if b != loop[0] or len(loop) < 3: continue
                P = V[[first[i] for i in loop]]; w = len(P); D = np.random.default_rng(w); mid = P.mean(0) - way * .10; c = min(7, w // 3); c = c if len(T0) > 4000 and c > 3 else 0; z = np.array([P[int((i + .5) * w / c)] for i in range(c)]).reshape(-1, 3); A = np.vstack([P, z + (mid - z) * D.uniform(.3, .65, (c, 1)) + way * D.uniform(-.13, .09, (c, 1)), mid]); m = len(A) - 1; q_ = lambda i: w + (i % w) * c // w; t = [(i, (i + 1) % w, m) for i in range(w)] if not c else [(i, (i + 1) % w, q_(i)) for i in range(w)] + [((i + 1) % w, q_(i + 1), q_(i)) for i in range(w) if q_(i) != q_(i + 1)] + [(w + i, w + (i + 1) % c, m) for i in range(c)]; t = np.array(t); t = t if np.cross(P[1] - P[0], mid - P[0]) @ way > 0 else t[:, ::-1]
                X = A[t]; g = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9); X = X.reshape(-1, 3); c = len(X); flat = X - mid; flat = flat / max(np.abs(flat).max(), .01); add['V'].append(X); add['N'].append(np.repeat(g, 3, 0)); add['U'].append(patch(np.stack([flat[:, 0], flat[:, 2]], 1) * .5 + .5, paint)); add['k'].append(np.zeros(c, int)); add['wave'].append(np.zeros(c)); add['ao'].append(np.full(c, .62)); add['S'].append(np.full(c, -1)); new_.append(np.arange(c).reshape(-1, 3) + n); n += c
        L.append(np.vstack([T, *new_]) if new_ else T)
    for g in add: o[g] = np.concatenate([o[g], *add[g]]) if add[g] else o[g]
    o['lods'] = L; o['meta']['breaks'] = {q: np.round(p, 2).tolist() for q, p in at.items()}; return o
def weak(o):
    """two places far out and high up, on opposite sides, where a body without notes breaks"""
    V = o['V'][np.unique(o['lods'][0])]; k = o['k'][np.unique(o['lods'][0])]; V = V[k == 0]; hi = V.max(0); lo = V.min(0); w = float(max(hi[0] - lo[0], hi[2] - lo[2])); h = float(hi[1] - lo[1]); out = {}
    for q, az in ((1, .75), (2, .75 - math.pi)): d = V[:, 0] * math.sin(az) + V[:, 2] * math.cos(az); s = np.abs(V[:, 0] * math.cos(az) - V[:, 2] * math.sin(az)); f = d / w + .9 * V[:, 1] / h - 1.2 * s / w; c = V[np.argsort(-f)[:max(12, len(V) // 60)]].mean(0); out[q] = (c, (.17 * w, .15 * h, .17 * w) if q == 1 else (.20 * w, .17 * h, .20 * w))
    return out
def signs(o, dusk, q):
    """what tells the two kinds of barracks apart: great swords (4) or great bows (5) standing beside the door, as high as a man"""
    D = Dress(); V = o['V'][np.unique(o['lods'][0])]; m = 'iron' if dusk else 'bronze'; g = 'bone' if dusk else 'bronze'; low = V[(V[:, 1] < 1.5) & (V[:, 1] > .1)]
    for sx in (-1, 1):
        x = sx * 1.28; f = low[np.abs(low[:, 0] - x) < .3]; z = float(f[:, 2].max()) + .12 if len(f) else 1.9; a = math.atan2(x, z); r = math.hypot(x, z)
        if dusk: a = sx * BESIDE; r = max(reach(o, y, a) for y in (.5, 1., 1.5)) + .16; D.twist = -sx * .6          # before the porch they would stand where people walk. Beside it they are turned towards the road, or one would see them only from the edge
        D.block(.44, .20, .34, a, r, 0, 'stone_dusk' if dusk else 'stone_sun', 4, .78); D.block(.07, 1.22, .025, a, r, .14, m, 4, 3.1); D.block(.46 if dusk else .56, .09, .11, a, r, 1.36, g, 4, .9); D.block(.07, .30, .07, a, r, 1.45, 'bone' if dusk else 'iron', 4, 1.); D.spike(.15, .15, .17, a, r, 1.72, g, 4, mid=.5)
        D.block(.44, .20, .34, a, r, 0, 'stone_dusk' if dusk else 'stone_sun', 5, .78); e = np.linspace(0, 1, (9, 6, 4)[q]); D.tusk([(.34 * (1 - (2 * t - 1) ** 2) ** .8 - .16, 1.75 * t, 0) for t in e], .018 + .035 * (1 - (2 * e - 1) ** 2), a, r, .16, g, 5, (6, 5, 3)[q])
        for w, h, x_, y in ((.018, 1.71, -.16, .18), (.03, 1.25, .02, .30)): D.block(w, h, w, a, r, y, 'bone' if w < .02 else 'iron', 5, 1., x=x_)
        D.spike(.13, .05, .24, a, r, 1.50, m, 5, mid=.3, x=.02)
    return D.done()
def ready(n, o, strip_at):
    """a tower as its sculptor left it gets what he left to calculation: two parts that break off, and what the stronger ones wear. strip_at: the sheet with the small paints, counted from this tower's own first sheet"""
    named(o); dusk = n.endswith('dusk'); have_ = set(np.unique(o['k']).tolist()); o['S'] = np.asarray(o['S'], np.int64).copy()
    if not {1, 2} & have_: o = chip(o, CHIPS.get(n) or weak(o), 'stone_dusk' if dusk else 'stone_sun')
    o['bits'] = bits(o); o['floor'] = np.zeros(len(o['V']), bool)          # the light of the bare body: what only some of them wear must not throw a shadow on all. floor: see Dress.floor
    if not {4, 5, 6} & have_:
        base = {f: o[f] for f in ('V', 'N', 'U', 'k', 'wave', 'ao', 'S')}; src = dict(o); P = [(wears if n.startswith('tower') else signs)(src, dusk, q) for q in range(3)]; m = len(o['V']); L = []; o['floor'] = np.concatenate([o['floor'], *[p['k'] == 0 for p in P[:len(o['lods'])]]])          # all they wear has a number, only the floor belongs to the body
        for q, p in enumerate(P[:len(o['lods'])]): L.append(np.vstack([o['lods'][q], p['T'] + m])); m += len(p['V'])
        for f in base: o[f] = np.concatenate([base[f], *[p[f] if f != 'S' else np.full(len(p['V']), -1) for p in P[:len(L)]]])
        o['lods'] = L; o['bits'] = np.concatenate([o['bits'], bits(o)[len(o['bits']):]])
    o['S'] = np.where(o['S'] < 0, strip_at, o['S']); return o
BESIDE = .93          # which way from the middle of the dusky barracks the signs stand, left and right of its porch
SLIM = dict(rax_dusk=.95)          # the ground round a house is closed in a circle: how much narrower a body is packed than it was sculpted, so that all of it stands inside
def slim(o, f):
    m = o['meta']; by = lambda p: [round(p[0] * f, 3), p[1], round(p[2] * f, 3)]; o['V'] = o['V'] * [f, 1, f]; n = o['N'] / [f, 1, f]; o['N'] = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); m['solid'] = [[round(v * f, 3) for v in c] for c in m.get('solid') or []]; m['size'] = [m['size'][0] * f, m['size'][1], m['size'][2] * f]
    for q in ('sockets', 'pivots', 'breaks'): m[q] = {a: by(p) if len(p) == 3 and not isinstance(p[0], (list, tuple)) else p for a, p in (m.get(q) or {}).items()}
    for c in m.get('cracks') or []: c['line'] = [[v[0] * f, v[1], v[2] * f, *v[3:]] for v in np.asarray(c['line'], float).tolist()]
    return o
CHIPS = dict(tower_sun={1: ((.72, 3.12, .82), (.62, .55, .62)), 2: ((-.62, 3.05, -.80), (.75, .70, .72))}, tower_dusk={1: ((.80, 3.98, .75), (.55, .55, .60)), 2: ((-.45, 3.90, -.95), (.85, .62, .60))})

def distant(o, most):
    """a fourth, very simple shape for what stands on the other side of the field or on the whole war table: cut from the far one, piece by piece, so that what only some of them wear can still be left out"""
    T = o['lods'][-1]; k = o['k'][T[:, 0]]; A = np.concatenate([o['N'] * .5, o['U'] * 2.], 1).astype(np.float32); L = []
    for q in np.unique(k): t = T[k == q]; want = max(6, int(most * (len(t) / len(T)) ** .85)); L.append(t if len(t) <= want else far.cut(o['V'].astype(np.float32), A, t.astype(np.uint32).ravel(), want).reshape(-1, 3).astype(np.int64))
    return np.vstack(L)
def tower(n, B, base, old, strip_sheet):
    d = read(n)
    if d is None: return None
    o = new(d)
    if o['old'] and not old: return None
    if o['old']:
        import sizes as SZ
        d = SZ.build(n, d); o = new(d)
    m = o['meta']; m.setdefault('size', (o['V'].max(0) - o['V'].min(0)).tolist()); o = slim(o, SLIM[n]) if n in SLIM and not o['old'] else o; o = ready(n, o, strip_sheet - base); o['lods'] = [*o['lods'], distant(o, 300)]; R = np.random.default_rng(zlib.crc32(n.encode()) & 65535); v = o['V'][~o['floor']]; lo, hi = v.min(0), v.max(0); cr = m.get('cracks')
    if cr: parts = [strips([c['line'] for c in cr if c['life'] == q], o, q) for q in (2, 1)]
    else: a = R.uniform(0, math.tau, 16); r = np.maximum(hi - lo, 1)[[0, 2]].max() * .5; w = walk(o, [(math.sin(q) * r, lo[1] + (hi[1] - lo[1]) * R.uniform(.35, .85), math.cos(q) * r) for q in a], 8, .17, .075, 11); parts = [strips(w[:6], o, 2), strips(w[6:], o, 1)]
    j = know(o, 'muzzle', 'light', 'breaks'); j['mesh'] = body(B, o, base, 'round'); j['cracks'] = bands(B, parts); j['old'] = o['old']; return o['tex'], j

# what reaches out of the circles above at the height of eyes: place in metres in its own frame, radius, height. The four horns of the moon, the corners of the caves' gates, the boulders round the caves
MORE = [('heart', 1, [(-3.8, .1, .74, 2.6), (4.0, -.15, .64, 2.4), (-2.25, 2.75, .52, 1.6), (2.45, 2.75, .52, 1.6), (-3.05, 2.3, .5, 1.6), (3.05, 2.25, .5, 1.6)]), *[('cave', i, [(s * x, z, r, 2.) for s in (-1, 1) for x, z, r in ((3.25, 9.0, .55), (4.1, 9.1, .55), (4.95, 8.9, .55), (4.84, 9.9, .5), (8.4, 5.1, .5), (8.7, -4.5, .5), (5.75, 9.3, .8), (5.85, 8.3, .95), (5.95, 7.2, 1.), (6.25, 6.2, 1.05))] + [(round(8.4 * math.sin(math.radians(a)), 2), round(8.4 * math.cos(math.radians(a)), 2), .9, 2.) for a in range(52, 310, 8)]) for i in (0, 1)]]
def looks(b, lanes):
    """towers and barracks of a lane look along it, away from home, as packworld.py turns them for their shadows"""
    L = np.array([p[:2] for p in lanes[b['lane']]], float); i = int(np.clip(np.hypot(L[:, 0] - b['x'], L[:, 1] - b['z']).argmin(), 3, len(L) - 4)); d = (L[i + 3] - L[i - 3]) * (1 if b['team'] == 0 else -1); return round(math.atan2(d[0], d[1]), 4)
def main(args):
    say = '-l' in args; old = '-t' in args; B = Bin(); J = dict(at=dict(cave=[[-46, -46, round(math.pi / 4, 4)], [46, 46, round(-3 * math.pi / 4, 4)]], heart=[[-75, 75, round(3 * math.pi / 4, 4)], [75, -75, round(-math.pi / 4, 4)]], pool=[[-88.4, 88.4, round(3 * math.pi / 4, 4)], [88.4, -88.4, round(-math.pi / 4, 4)]]), things={}); A, C = [], []; t0 = time.time()
    try:          # the places of the map, if they have moved since
        M = json.load(open(SITE + '/assets/map.json')); b = {(q['kind'], q['team']): q for q in M['buildings'] if q['kind'] in ('core', 'fountain')}; f = lambda k: [[b[(k, t)]['x'], b[(k, t)]['z'], round(math.atan2(-b[(k, t)]['x'], -b[(k, t)]['z']), 4)] for t in (0, 1)]; J['at'].update(heart=f('core'), pool=f('fountain')); J['at']['cave'] = [[x, z, round(math.atan2(-x, -z), 4)] for x, z in M['caves']]; J['half'] = M.get('half', 100); J['stones'] = (None if '-w' in args else M.get('stones')) or waking(M); J['turn'] = {f"{q['x']}_{q['z']}": looks(q, M['lanes']) for q in M['buildings'] if q.get('lane', -1) >= 0}
    except Exception as e: print('  map.json is not the new one, places as written here:', e)
    for i, n in enumerate(('sun', 'moon')):
        o, j, cr = heart(n); j['mesh'] = body(B, o, len(A), [inside(J['at']['heart'][i][2])]); j['cracks'] = bands(B, cr); A += list(o['tex']); J['things']['heart_' + n] = j
    for i, n in enumerate(('sun', 'moon')): o, j = pool(n); j['mesh'] = body(B, o, len(A), [inside(J['at']['pool'][i][2])]); A += list(o['tex']); J['things']['pool_' + n] = j
    o = have('cave_whole', (17.5, 8.5, 18), [(7.05 * math.sin(a), 7.05 * math.cos(a), 1.27) for a in np.linspace(.6, math.tau - .6, 22)]); L = loose(o); j = know(o); j['loose'] = L; suns = [inside(p[2]) for p in J['at']['cave']]; real = 'cave_whole' not in SEEN; n0 = len(o['V']); o = rock.put_on(o, KEEP) if real else o; o['flat'] = np.arange(len(o['V'])) >= n0; j['mesh'] = body(B, o, 0, suns); C += list(o['tex']); J['things']['cave'] = j; t = read('cave_table')
    if t is not None: t = new(t); loose_like(t, L); q = t['lods'][-1]; c = t['V'][q].mean(1); t['lods'] = [q[(np.hypot(c[:, 0], c[:, 2]) > 2.6) | (c[:, 1] > .15)]]; t = rock.on_table(o, t) if real else t; j['table'] = body(B, t, 0, suns); j['table_eyes'] = tidy(t['meta']['sockets'].get('eyes'))
    else: SEEN.append('cave_table')
    o = have('waking_stone', (1.4, 2.1, 1.3), ((0, 0, .65),)); sheet = o['tex'][0].copy(); j = know(o, 'light', 'paints', 'sizes'); j['mesh'] = body(B, o, len(C), 'round'); J['things']['stone'] = j; n_ = len(C)
    for i, n in enumerate(('sun', 'dusk')):
        d = read('rubble_' + n)
        if d is None: SEEN.append('rubble_' + n); continue
        r = new(d); sheet[512:960, 512 * i:512 * (i + 1)] = cv2.resize(r['tex'][0], (512, 448), interpolation=cv2.INTER_AREA); r['U'] = np.clip(r['U'], .004, .996) * [.5, HIGH - .5] + [.5 * i, .5]; r['S'] = r['S'] * 0; j = know(r); j['mesh'] = body(B, r, n_, 'round'); J['things']['rubble_' + n] = j
    sheet[960:] = strip(); C.append(sheet)
    for n in ('tower_sun', 'tower_dusk', 'rax_sun', 'rax_dusk'):
        r = tower(n, B, len(C), old, n_)
        if r: C += list(r[0]); J['things'][n] = r[1]
        else: SEEN.append(n + ' (today\'s stays)')
    # every circle of stone nobody walks through, for whoever closes the ground of the map: x, z and radius in paces (at least the square its middle lies in), what it belongs to, how high the stone stands there in metres. 'stone' closes the map (mapdata.py), the rules close hearts and pools themselves, but for the feet in MORE
    J['solid'] = [[round(x + (math.cos(a) * u + math.sin(a) * v) / .7, 2), round(z + (math.cos(a) * v - math.sin(a) * u) / .7, 2), round(r / .7, 2), 'stone', t] for w, i, C_ in MORE for (x, z, a) in [J['at'][w][i]] for u, v, r, t in C_] + [[round(x + (math.cos(a) * u + math.sin(a) * v) / .7, 2), round(z + (math.cos(a) * v - math.sin(a) * u) / .7, 2), round(max(r / .7, .72), 2), w, round(t, 1)] for w, names in (('heart', ('heart_sun', 'heart_moon')), ('pool', ('pool_sun', 'pool_moon')), ('cave', ('cave', 'cave'))) for (x, z, a), n in zip(J['at'][w], names) for (u, v, r), t in zip(J['things'][n]['solid'], J['things'][n]['tall'])] + [[s[0], s[1], round(max(s[2], .72) + .15, 3), 'stone', round(1.6 * s[4], 1)] for s in J.get('stones', [])]          # a hand more round the waking stones, or eyes come within a finger of the tall ones
    for n, j in J['things'].items(): m = j['mesh']; print(f"  {n:12s} {m['n']:6d} points, triangles {' / '.join(str(l[1] // 3) for l in m['lod'])}, size {j.get('size')}" + (f", cracks {'/'.join(str(l[1] // 3) for l in j['cracks']['lod'])}" if j.get('cracks') else ''))
    z = gzip.compress(bytes(B.b), 9, mtime=0); J['sheets'] = dict(a=len(A), b=len(C)); print(f'  shapes {len(B.b) / 1e6:.2f} MB, packed {len(z) / 1e6:.2f} MB; sheets {len(A)} + {len(C)}; {time.time() - t0:.0f} s')
    if not say:
        keep(FP + '/places.bin.gz', z); keep(FP + '/places.json', json.dumps(J, separators=(',', ':')).encode())
        if '-m' not in args: sheets('a', A); sheets('b', C)
        deliver()
    print('  missing:', ', '.join(SEEN) or 'nothing', f'; {time.time() - t0:.0f} s')
def loose_like(t, L):
    i = np.where(t['k'] == 2)[0]
    if len(i) and L: t['k'][i] = 11 + np.linalg.norm(t['V'][i][:, None, [0, 2]] - np.array(L, float)[None], axis=2).argmin(1)
if __name__ == '__main__': main(sys.argv[1:])
