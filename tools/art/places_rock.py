"""The rock the caves lie in, seen from outside. tools/art/places.py lays it round the sculpt of the cave (cave_whole.pkl).
The sculpt is made to be seen from the hall; its back is nine smooth slabs with next to no paint. Whoever comes up the river or out of the woods sees this instead: broken blocks in four steps with turf on their heads, like the cliffs of the hills. Everything is worked out: layout() says where the blocks stand, hewn() cuts each out of planes, coat() paints every face into a field of its own with stone and turf from the cave's own pictures: light edges, chips, cracks, shade between the blocks, turf that hangs over, wet moss at the water. What no walker outside can see gets neither points nor paint, and the hidden back of the sculpt goes.
Frame: metres, y up, the middle of the hall at 0, the mouth to +z. The ground has to be closed as far out as the blocks stand (MORE in places.py)."""
import math, os, pickle, zlib, numba, numpy as np, cv2
UNIT = lambda *v: np.array(v, float) / np.linalg.norm(v)
def S_(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
class Cloud:
    """soft chance in space, from -1 to 1"""
    def __init__(s, seed): s.g = np.random.default_rng(seed).uniform(-1, 1, (32, 32, 32))
    def __call__(s, P, f):
        q = np.asarray(P, float) * f; i = np.floor(q).astype(int); t = q - i; t = t * t * (3 - 2 * t); r = 0
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1): r = r + s.g[(i[..., 0] + a) & 31, (i[..., 1] + b) & 31, (i[..., 2] + c) & 31] * np.where(a, t[..., 0], 1 - t[..., 0]) * np.where(b, t[..., 1], 1 - t[..., 1]) * np.where(c, t[..., 2], 1 - t[..., 2])
        return r
def hewn(w, h, d, low, R, small=False):
    """one broken block as the planes that bound it (direction, distance). Its own frame: x along the ring, y up, z outward, the middle of its foot at 0; the front of the box lies at z = d / 2"""
    s = R.choice((-1, 1)); lean = R.uniform(.04, .13); f = R.uniform(-.17, .17); P = [(UNIT(f, lean, 1), d / 2 / math.sqrt(1 + f * f + lean * lean))]; box = lambda n, y=h: abs(n[0]) * w / 2 + n[1] * y + abs(n[2]) * d / 2
    g = math.tan(R.uniform(.5, .95)); n = UNIT(s * g, lean * R.uniform(.4, 1.6), 1); P.append((n, box(n, 0) - w * abs(n[0]) * R.uniform(.20, .42)))          # the front has a second face, or it would look sawn
    if not small: g = math.tan(R.uniform(.75, 1.2)); n = UNIT(-s * g, lean * R.uniform(0, 1.5), 1); P.append((n, box(n, 0) - w * abs(n[0]) * R.uniform(.05, .16)))
    for q in (-1, 1): n = UNIT(q, R.uniform(.0, .12), R.uniform(-.14, .14)); P.append((n, w / 2 * abs(n[0])))
    n = UNIT(R.uniform(-.22, .22), 1, R.uniform(.02, .34)); P.append((n, n[1] * h - abs(n[2]) * 0)); top = P[-1]
    n = UNIT(R.uniform(-.4, .4), R.uniform(.55, 1), .9); P.append((n, box(n) - R.uniform(.10, .34) * (1 if h > 1 else .5)))
    for q in (-1, 1): n = UNIT(q * R.uniform(.7, 1.1), R.uniform(.5, 1.1), R.uniform(.1, .9)); P.append((n, box(n) - R.uniform(.16, .50) * (1 if w > 1 else .5)))
    if not small and h - low > 2: y = R.uniform(.35, .7) * h; n = UNIT(s * R.uniform(-.5, .5), R.uniform(.35, .8), 1); P.append((n, n @ np.array([0, y, d / 2]) + R.uniform(-.05, .10)))          # a shelf: above it the front leans back further
    P += [(UNIT(0, 0, -1), d / 2), (UNIT(0, -1, 0), -low)]; return P, top
def faces(P):
    """the flat faces of a block: for every plane its corners in order, seen from outside against the clock"""
    N = np.array([n for n, _ in P]); D = np.array([d for _, d in P]); m = len(P); C = []
    for i in range(m):
        for j in range(i + 1, m):
            for k in range(j + 1, m):
                A = N[[i, j, k]]; q = np.linalg.det(A)
                if abs(q) < 1e-4: continue
                p = np.linalg.solve(A, D[[i, j, k]])
                if (N @ p < D + 1e-7).all(): C.append(p)
    C = np.array(C); out = []
    for n, d in P:
        q = C[np.abs(C @ n - d) < 1e-5]
        if len(q) < 3: continue
        q = q[np.unique(np.round(q, 4), axis=0, return_index=True)[1]]
        if len(q) < 3: continue
        c = q.mean(0); u = np.cross(n, [0, 1, 0]) if abs(n[1]) < .95 else np.cross(n, [0, 0, 1]); u /= np.linalg.norm(u); v = np.cross(n, u); a = np.arctan2((q - c) @ v, (q - c) @ u); out.append((n, d, q[np.argsort(a)]))
    return out
def split(Q, T, L):
    """every edge longer than L gets a point in its middle, until there is none. The rule looks at the edge alone, so two faces that share one agree"""
    Q = [tuple(q) for q in Q]; at = {q: i for i, q in enumerate(Q)}
    def mid(a, b):
        if np.linalg.norm(np.subtract(Q[a], Q[b])) <= L: return -1
        m = tuple((np.array(Q[a]) + Q[b]) / 2) if Q[a] < Q[b] else tuple((np.array(Q[b]) + Q[a]) / 2)
        if m not in at: at[m] = len(Q); Q.append(m)
        return at[m]
    while True:
        new = []
        for a, b, c in T:
            x, y, z = mid(a, b), mid(b, c), mid(c, a); k = (x >= 0) + (y >= 0) + (z >= 0)
            if k == 0: new.append((a, b, c)); continue
            if k == 3: new += [(a, x, z), (x, b, y), (z, y, c), (x, y, z)]; continue
            while x < 0 or (k == 2 and z >= 0): a, b, c, x, y, z = b, c, a, y, z, x          # turned until the first edge is a long one, and with two of them the first and the second
            new += [(a, x, c), (x, b, c)] if k == 1 else [(x, b, y), (a, x, y), (a, y, c)]
        if len(new) == len(T): return np.array(Q), new
        T = new
def layout(seed):
    """where the blocks stand: direction from the middle of the hall in degrees (0 the mouth), how far out their front is, how wide, how high, how deep they reach down, how thick, turned by"""
    R = np.random.default_rng(seed); B = []
    def ring(front, thick, low, high, wide, a, b, over, sway=.10):
        while a < b:
            w = R.uniform(*wide); r = front + R.uniform(-.16, .10); step = math.degrees(w * over / r); q = a + step / 2; edge = min(q - 48, 312 - q); h = R.uniform(*high) * (1 - .16 * S_(np.array(24. - edge), 0, 24)); B.append((q, r, w, h, low, thick, R.uniform(-sway, sway) * 1.6)); a += step
    hill = lambda q: 1 + .07 * math.cos(math.radians(q - 185)) + .05 * math.sin(math.radians(q * 3 + 40))          # higher behind, uneven all round
    ring(9.03, 1.7, -.95, (1.2, 2.7), (1.4, 3.1), 47, 313, .90)
    ring(8.76, 2.0, -.4, (3.0, 4.4), (1.6, 3.2), 45, 315, .88)
    ring(8.42, 2.5, -.25, (4.4, 5.4), (1.8, 3.1), 48, 312, .88)
    ring(7.55, 2.0, .6, (5.4, 6.2), (1.9, 3.0), 62, 298, 1.0, .2)
    B = [(a, r, w, h * (hill(a) if h > 2.9 else 1), low, d, y) for a, r, w, h, low, d, y in B]
    for a, r, w, h in ((112, 6.9, 2.0, 6.5), (160, 6.7, 2.4, 7.1), (207, 6.8, 2.2, 6.8), (252, 6.9, 2.0, 6.3)): B.append((a, r, w, h, 1.6, 1.8, R.uniform(-.3, .3)))
    for a in (52, 66, 84, 97, 121, 139, 158, 176, 197, 219, 236, 262, 281, 299, 308): B.append((a + R.uniform(-4, 4), 9.2 + R.uniform(-.06, .10), R.uniform(.7, 1.3), R.uniform(.12, .55), -.7, R.uniform(.7, 1.1), R.uniform(-.7, .7)))          # what has fallen off lies at its foot
    for sg in (1, -1):          # against the outer sides of the gate: place of the front, height, width, thickness
        for x, z, h, w, d in ((6.55, 6.0, 4.0, 2.1, 1.6), (6.50, 7.2, 3.5, 1.6, 1.5), (6.36, 8.45, 2.3, 1.5, 1.5), (6.15, 9.35, 1.0, .9, 1.2)): c = math.degrees(math.atan2(sg * (x - d / 2), z)); B.append((c, math.hypot(x - d / 2, z) + d / 2, w * R.uniform(.95, 1.1), h * R.uniform(.92, 1.08), -.7, d, math.radians(sg * 90 - c) + R.uniform(-.12, .12)))
    return B
def blocks(seed=11):
    R = np.random.default_rng(seed + 1); out = []          # the front stands at r where one sees it, not down in the ground
    for a, r, w, h, low, d, yaw in layout(seed):
        small = h < 1; P, top = hewn(w, h, d, low, R, small); lean = P[0][0][1] / P[0][0][2]; r += lean * (0 if h < 2.9 else min(h - 1.2, 4.4)); t = math.radians(a); c, s = math.cos(t + yaw), math.sin(t + yaw); M = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]); o = np.array([math.sin(t), 0, math.cos(t)]) * (r - d / 2); W = lambda n, e: (M @ n, e + (M @ n) @ o); Q = [W(n, e) for n, e in P]; out.append(dict(P=Q, top=W(*top), a=t, r=r, h=h, w=w, F=faces(Q), at=o, small=small, low=low, N=np.array([n for n, _ in Q]), D=np.array([e for _, e in Q])))
    return out
ROOF = ([3.6, 4.2, 5, 5.9, 7.1, 7.6, 7.75], [5.5, 5.5, 5.2, 4.8, 3.9, 3.0, -2])          # how high the back of the sculpt reaches, by its distance from the middle of the hall: whatever lies below is hidden
def under(P):
    r = np.hypot(P[..., 0], P[..., 2]); return (P[..., 1] < np.interp(r, *ROOF, right=-9)) | (P[..., 1] < -.6)
def close(B, b, more=2.2):
    """the blocks a block can touch or shade"""
    return [c for c in B if c is not b and np.linalg.norm((c['at'] - b['at'])[[0, 2]]) < (c['w'] + b['w']) / 2 + more]
def gap(P, C):
    """how far the next other block is, below 0 inside it"""
    g = np.full(P.shape[:-1], 9.)
    for c in C: g = np.minimum(g, (P @ c['N'].T - c['D']).max(-1))
    return g
G_ = np.arange(26) + .5; BALL = np.stack([np.sqrt(1 - (1 - 2 * G_ / 26) ** 2) * np.cos(G_ * 2.39996), 1 - 2 * G_ / 26, np.sqrt(1 - (1 - 2 * G_ / 26) ** 2) * np.sin(G_ * 2.39996)], 1)
@numba.njit(cache=True)
def _rays(P, D, N, E, K, far, free):
    """which rays from each point in each direction run free of all blocks. N, E: the planes of every block, K: how many it has"""
    for i in range(len(P)):
        for b in range(len(K)):
            inside = True; e = np.empty(K[b])
            for k in range(K[b]):
                e[k] = N[b, k, 0] * P[i, 0] + N[b, k, 1] * P[i, 1] + N[b, k, 2] * P[i, 2] - E[b, k]
                if e[k] >= 0: inside = False
            if inside: free[i] = False; break
            for j in range(len(D)):
                if not free[i, j]: continue
                a, z = -1e9, 1e9
                for k in range(K[b]):
                    v = N[b, k, 0] * D[j, 0] + N[b, k, 1] * D[j, 1] + N[b, k, 2] * D[j, 2]
                    if abs(v) < 1e-9:
                        if e[k] > 0: a = 1e9; break
                        continue
                    t = -e[k] / v
                    if v < 0: a = max(a, t)
                    else: z = min(z, t)
                    if a >= z or z <= 0 or a >= far: break
                if a < z and z > 0 and a < far: free[i, j] = False
def rays(P, D, C, far):
    free = np.ones((len(P), len(D)), bool)
    if len(C) and len(P): m = max(len(c['D']) for c in C); N = np.zeros((len(C), m, 3)); E = np.zeros((len(C), m)); [(N.__setitem__((i, slice(len(c['D']))), c['N']), E.__setitem__((i, slice(len(c['D']))), c['D'])) for i, c in enumerate(C)]; _rays(np.ascontiguousarray(P, dtype=float), np.ascontiguousarray(D, dtype=float), N, E, np.array([len(c['D']) for c in C]), far, free)
    return free
def sky(P, n, C, far=6.):
    """how much of the light round it a point gets, 0 to 1, and whether anybody can see it: rays into the half that lies before it"""
    D = BALL + n * 1.02; D /= np.linalg.norm(D, axis=1, keepdims=True); w = np.where(D[:, 1] < -.05, .45, 1.); P = P + n * .04; free = rays(P, D, C, far); q = P[:, None] + D[None]; free &= ~under(P)[:, None] & ~(under(q) & (q[..., 1] > -.6)); return (free * w).sum(1) / w.sum(), (free & (D[:, 1] > -.75)).any(1)
def seen(P, n, C):
    """from how many sides a walker outside can see a point: rays that leave the rock, up to 75 degrees to either side, from steeply down to steeply up"""
    c = P.mean(0); a = math.atan2(c[0], c[2]); D = np.array([(math.sin(a + q) * math.cos(e), math.sin(e), math.cos(a + q) * math.cos(e)) for q in np.radians(np.arange(-75, 76, 15)) for e in np.radians((-45, -25, -12, -3, 6, 16, 30))]); D = D[D @ n > .06]
    if not len(D): return np.zeros(len(P), int)
    P = P + n * .04; q = P[:, None] + D[None] * .8; return (rays(P, D, C, 14.) & ~under(P)[:, None] & ~(under(q) & (q[..., 1] > -.6))).sum(1)
def mask_of(o, s, k=(0,)):
    m = np.zeros((1024, 1024), np.uint8); T = o['lods'][0]; T = T[(o['S'][T[:, 0]] == s) & np.isin(o['k'][T[:, 0]], k)]
    for t in T: cv2.fillConvexPoly(m, np.round(o['U'][t] * 1024 * 16).astype(np.int32), 1, shift=4)
    return cv2.erode(m, np.ones((5, 5), np.uint8))
def plates(o, w, h, count, moss=False, sheets=(0, 1, 3)):
    """the best pieces of painted rock (or of turf) in the pictures of the cave: rectangles without a seam and without anything else in them"""
    out = []
    for s in sheets:
        t = o['tex'][s][..., :3].astype(np.float32); m = mask_of(o, s).astype(np.float32); green = t[..., 1] - (t[..., 0] + t[..., 2]) / 2; warm = t[..., 0] - t[..., 2]; g = t @ np.float32([.3, .59, .11]); bad = (m < .5) | ((green < 9) if moss else ((green > 7) | (warm > 21) | (g < 56))); f = lambda a: cv2.boxFilter(a.astype(np.float32), -1, (w, h), anchor=(0, 0), borderType=cv2.BORDER_CONSTANT)[:1024 - h, :1024 - w]
        b, u = f(bad), f(g); v = np.sqrt(np.maximum(f(g * g) - u * u, 0)); q = -b * 60 + np.minimum(v, 26) * .12
        for _ in range(count):
            y, x = np.unravel_index(q.argmax(), q.shape); out.append((float(q[y, x]), s, x, y, float(b[y, x]))); q[max(0, y - h * 2 // 3):y + h * 2 // 3, max(0, x - w * 2 // 3):x + w * 2 // 3] = -1e9
    out.sort(reverse=True); r = []
    for q, s, x, y, b in out[:count]:
        p = o['tex'][s][y:y + h, x:x + w, :3].astype(np.float32).copy(); t = p; green = t[..., 1] - (t[..., 0] + t[..., 2]) / 2; no = (mask_of(o, s)[y:y + h, x:x + w] < .5) | ((green < 5) if moss else ((green > 7) | (t[..., 0] - t[..., 2] > 21)))
        if no.any(): p = cv2.inpaint(np.uint8(np.clip(p, 0, 255)), cv2.dilate(np.uint8(no), np.ones((5, 5), np.uint8)), 4, cv2.INPAINT_TELEA).astype(np.float32)
        r.append(p)
    return r, [tuple(round(v, 3) for v in q) for q in out[:count]]
def take(p, x, y):
    """a picture that goes on for ever: at its edge it runs back"""
    h, w = p.shape[:2]; f = lambda v, n: np.abs((v % (2 * n - 2)) - (n - 1)); return cv2.remap(p, np.float32(f(x, w)), np.float32(f(y, h)), cv2.INTER_LINEAR)
def frame(n, q):
    """across and up on a face"""
    up = np.array([0, 1., 0]) if abs(n[1]) < .8 else -UNIT(q.mean(0)[0], 0, q.mean(0)[2]); v = up - n * (up @ n); v /= np.linalg.norm(v); return np.cross(v, n), v
def coat(o, B, F, D, size=1024, seed=5):
    """paints every face into its own field of one sheet. F: list of (block, normal, corners, x, y) in points of the picture"""
    R = np.random.default_rng(seed); N1, N2 = Cloud(seed + 1), Cloud(seed + 2); rock, i1 = plates(o, 210, 190, 7); turf, i2 = plates(o, 128, 150, 2, True); LU = np.float32([.3, .59, .11]); goal = np.float32([129, 126, 118]); img = np.zeros((SHEETS, size, size, 3), np.float32); img[:] = goal * .7
    rock = [np.clip((p / p.reshape(-1, 3).mean(0) - 1) * 1.5 + 1, .35, 1.7) for p in rock]; green = np.mean([p.reshape(-1, 3).mean(0) for p in turf], 0); turf = [p / p.reshape(-1, 3).mean(0) for p in turf]
    for b, n, q, x0, y0, w, h, page in F:
        C = close(B, b); u, v = frame(n, q); c = q.mean(0); a, e = (q - c) @ u, (q - c) @ v; m = 3; X, Y = np.meshgrid((np.arange(w) - m + .5) / D + a.min(), e.max() - (np.arange(h) - m + .5) / D); P = c + X[..., None] * u + Y[..., None] * v; s = D; big = (a.max() - a.min()) * (e.max() - e.min())
        ph, pw = rock[0].shape[:2]; ex, ey = np.ptp(X) * s, np.ptp(Y) * s; col = take(rock[b['pid']], (X - X.min()) * s + R.uniform(0, max(pw - ex, 1)), (Y.max() - Y) * s + R.uniform(0, max(ph - ey, 1))) * goal * b['tone'] * (1 + .05 * R.uniform(-1, 1)); col = col * (1 + .10 * N1(P, .55) + .06 * N2(P, 2.1))[..., None]
        # layers that run through the whole hill, pits, and pale lichen
        lay = np.abs(((P[..., 1] + .10 * P[..., 0] + .16 * N1(P, .9)) * 1.15) % 1 - .5); col *= (1 - .20 * S_(.045 - lay, 0, .03) * S_(N2(P, 1.7), -.1, .35))[..., None]; pit = S_(N2(P, 8.5) + .5 * N1(P, 17.), .60, .86) * S_(N1(P, .85), -.1, .4); col *= (1 - .22 * pit)[..., None]; lich = S_(N1(P, 4.3) + .45 * N2(P, 12.), .60, .68) * S_(N2(P, .8), -.15, .35) * (abs(n[1]) < .8); col += (np.float32([158, 160, 139]) * (.92 + .16 * N1(P, 21.))[..., None] - col) * (.50 * lich)[..., None]
        # how far the next edge of the face is
        k = len(q); d = np.full(X.shape, 9.); A = np.stack([a, e], 1)
        for i in range(k): p0, p1 = A[i], A[(i + 1) % k]; g = p1 - p0; l = np.linalg.norm(g); d = np.minimum(d, np.abs((X - p0[0]) * g[1] - (Y - p0[1]) * g[0]) / max(l, 1e-6)) if l > .02 else d
        free = S_(gap(P + n * .06, C), .0, .34); r1, r2, r3 = N1(P, 2.3), N2(P, 5.1), N1(P, 11.)
        lim = .035 + .11 * np.maximum(r1 + .35 * r2 + .1, 0); chip = S_(lim - d, -.006, .006); col *= (1 + .16 * chip * free)[..., None]; col *= (1 - .30 * np.exp(-((d - lim) / max(.010, .62 / D)) ** 2) * (lim > .055) * free)[..., None]
        col *= (1 + (.30 * np.exp(-(d / max(.014, .60 / D)) ** 2) + .13 * np.exp(-(d / .055) ** 2)) * np.clip(.45 + 1.1 * r1 + .5 * r2, 0, 1.3) * free)[..., None]
        # cracks where a face is large
        if big > 1.4 and abs(n[1]) < .6:
            L = np.zeros(X.shape, np.uint8); mid = np.array([(-a.min()) * D + m, e.max() * D + m])
            for _ in range(1 + (big > 3.5)):          # a crack begins at an edge and runs inward, straight and with sharp bends, finer and finer
                i = R.integers(k); t = R.uniform(.2, .8); p = A[i] * (1 - t) + A[(i + 1) % k] * t; p = np.array([(p[0] - a.min()) * D + m, (e.max() - p[1]) * D + m]); g = mid - p; g = g / max(np.linalg.norm(g), 1); g = g + R.normal(0, .35, 2)
                for j in range(R.integers(3, 6)): g = g / np.linalg.norm(g); z = p + g * R.uniform(.18, .48) * D; cv2.line(L, np.int32(p * 8), np.int32(z * 8), 255 if j < 2 else 150, 1, cv2.LINE_AA, 3); p = z; t = R.uniform(-.75, .75); g = np.array([g[0] * math.cos(t) - g[1] * math.sin(t), g[0] * math.sin(t) + g[1] * math.cos(t)])
            K = cv2.GaussianBlur(L.astype(np.float32) / 255, (0, 0), .6) * 1.3; col *= (1 - .50 * np.clip(K, 0, 1) * free)[..., None]; col *= (1 + .14 * np.clip(np.roll(K, (1, 1), (0, 1)) - K, 0, 1) * free)[..., None]
        # the light that finds its way there, worked out on a coarse net
        gx, gy = np.meshgrid(np.linspace(0, w - 1, max(3, w // 10)), np.linspace(0, h - 1, max(3, h // 10))); xi, yi = np.int32(gx), np.int32(gy); a_, _ = sky(P[yi, xi].reshape(-1, 3), n, C); a_ = cv2.resize(np.float32(a_.reshape(xi.shape)), (w, h), interpolation=cv2.INTER_LINEAR); shade = (.64 + .36 * free) * (.80 + .20 * S_(a_, .05, .75)); y = P[..., 1]; shade *= .84 + .16 * S_(y, -.3, .9)
        # turf: thick on top, hanging ragged over the edge
        nt, dt = b['top']; ht = (dt - P @ nt) / nt[1]; soil = not b['small']; tuft = N2(P * [1, .35, 1], 2.4); fine = N1(P * [1, .3, 1], 7.5)
        if n[1] > .62: g = S_(.62 + .55 * r1 + .25 * r2 + np.minimum(d, .3) * 1.2 + .25 * fine, .32, .46) * (1. if soil else S_(r1, .1, .3))
        else: lim2 = (.05 + .34 * S_(tuft, -.55, .8) + .09 * fine) * soil; g = S_(lim2 - ht, -.012, .014); col *= (1 - .42 * S_(ht - lim2, .10, .0) * (1 - g) * soil)[..., None]; col = col * (1 + (np.float32([.80, .97, .62]) - 1) * (.55 * S_(1.1 - ht, 0, 1.1) * S_(r1 + .4 * r2, -.2, .5) * soil)[..., None])
        t = take(turf[b['pid'] % len(turf)], X * 84 + R.uniform(0, 300), -Y * 84 + R.uniform(0, 300)) * green * (1.02 + .16 * r1 + .10 * r3)[..., None]
        if n[1] <= .62: t *= (.74 + .30 * S_(lim2 - ht, 0, .16))[..., None]
        col += (t - col) * g[..., None]; col *= shade[..., None]
        wet = S_(.10 - y + .20 * r1 + .08 * r2, 0, .32); col = col * (1 - .34 * wet[..., None]) * (1 + (np.float32([.92, 1.03, .84]) - 1) * wet[..., None]); img[page, y0:y0 + h, x0:x0 + w] = col
    X, Y = np.meshgrid(np.arange(TURF[0]), np.arange(TURF[1])); P = np.stack([X / 84., Y * 0. + 3, Y / 84.], 2); r1 = N1(P, 1.7); r2 = N2(P, 5.); t = take(turf[0], X * 1. + 40, Y * 1. + 30) * green * (1.04 + .18 * r1 + .10 * r2)[..., None]; bare_ = S_(r1 * .7 + r2 * .5, .44, .54)[..., None]; img[0, :TURF[1], size - TURF[0]:] = t + (take(rock[0], X * 1., Y * 1.) * goal * .95 - t) * bare_
    return np.uint8(np.clip(img + .5, 0, 255)), i1, i2
SHEETS = 2; TURF = (300, 200)          # the turf on top of all blocks is one piece in the corner of the first sheet
def pack(F, size=1024):
    """the finest scale at which the fields of all faces fit into the sheet, laid in rows: the tallest first"""
    def lay(D):
        E = []
        for i, (b, n, q) in enumerate(F):
            if n[1] > .62: continue
            u, v = frame(n, q); c = q.mean(0); a, e = (q - c) @ u, (q - c) @ v; E.append((int(math.ceil((e.max() - e.min()) * D)) + 7, int(math.ceil((a.max() - a.min()) * D)) + 7, i))
        E.sort(reverse=True); out = {}; rows = []; page = 0          # rows: y, height, how far it is full, which sheet
        for h, w, i in E:
            best = None
            for r in rows:
                if r[2] + w <= (size - TURF[0] if r[3] == 0 and r[0] < TURF[1] else size) and h <= r[1] and (best is None or r[1] < best[1]): best = r
            if best is None:
                y = rows[-1][0] + rows[-1][1] if rows else 0
                if y + h > size: page += 1; y = 0
                if page >= SHEETS or w > size - TURF[0]: return None
                best = [y, h, 0, page]; rows.append(best)
            out[i] = (best[2], best[0], w, h, best[3]); best[2] += w
        return out
    a, b = 10., 160.
    for _ in range(14):
        m = (a + b) / 2
        if lay(m): a = m
        else: b = m
    return a, lay(a)
def mantle(o, seed=11):
    """the rock round the hall as something to wear: V, N, U, ao, and the triangles for near, middle and far, with the sheet it is painted on. Its paint is dull all over: 0 in the fourth number, see the head of places.py (127 would be polished, and polished rock flickers when one runs along it)"""
    B = blocks(seed); R = np.random.default_rng(seed + 9); F = []
    for b in B: b['pid'] = int(R.integers(0, 7)); b['tone'] = float(R.uniform(.88, 1.10))
    for b in B:
        C = close(B, b)
        for n, d, q in b['F']:
            if n[1] < -.7: continue
            c = q.mean(0); u, v = frame(n, q); a, e = (q - c) @ u, (q - c) @ v; g = .16; X, Y = np.meshgrid(np.arange(a.min() + .03, a.max(), g), np.arange(e.min() + .03, e.max(), g)); X, Y = X.ravel(), Y.ravel(); k = len(q); A = np.stack([a, e], 1); in_ = np.ones(len(X), bool)
            for i in range(k): p0, p1 = A[i], A[(i + 1) % k]; in_ &= (p1[0] - p0[0]) * (Y - p0[1]) - (p1[1] - p0[1]) * (X - p0[0]) > 0
            X, Y = np.concatenate([X[in_], A[:, 0] * .94]), np.concatenate([Y[in_], A[:, 1] * .94]); see = seen(c + X[:, None] * u + Y[:, None] * v, n, C) > 2
            if see.sum() < 2: continue
            box = (X[see].min() - .14, X[see].max() + .14, Y[see].min() - .14, Y[see].max() + .14); W = [tuple(p) for p in A]
            for ax, lim, sg in ((0, box[0], 1), (0, box[1], -1), (1, box[2], 1), (1, box[3], -1)):
                Z = []
                for i in range(len(W)):
                    p, r = W[i], W[(i + 1) % len(W)]; dp, dr = (p[ax] - lim) * sg, (r[ax] - lim) * sg
                    if dp >= 0: Z.append(p)
                    if dp * dr < 0: t = dp / (dp - dr); Z.append((p[0] + (r[0] - p[0]) * t, p[1] + (r[1] - p[1]) * t))
                W = Z
            if len(W) > 2: F.append((b, n, np.array([c + x * u + y * v for x, y in W])))
    D, at = pack(F); V, N, U, A, G, K, L = [], [], [], [], [], [], [[], [], []]; o_ = 0; full = []
    for i, (b, n, q) in enumerate(F):
        green = n[1] > .62; x0, y0, w, h, page = (0, 0, 0, 0, 0) if green else at[i]; C = close(B, b)
        if not green: full.append((b, n, q, x0, y0, w, h, page))
        u, v = frame(n, q); c = q.mean(0); a, e = (q - c) @ u, (q - c) @ v; area = np.linalg.norm(np.cross(q[1:-1] - q[0], q[2:] - q[0]).sum(0)) / 2
        for lod, long in ((0, 1.15), (1, 9.)):
            if lod and area < .012: continue
            k = len(q)
            if lod: Q, T = q, [(0, j, j + 1) for j in range(1, k - 1)]
            else: Q, T = split(np.vstack([q, c]), [(k, j, (j + 1) % k) for j in range(k)] if k > 3 and area > .5 else [(0, j, j + 1) for j in range(1, k - 1)], long)
            Q, T = np.array(Q), np.array(T); X = Q[T]; W = np.array([(1, 1, 1), (4, 1, 1), (1, 4, 1), (1, 1, 4), (2, 2, .3), (2, .3, 2), (.3, 2, 2)], float); W /= W.sum(1, keepdims=True); see = (seen((W @ X).reshape(-1, 3), n, C) > 1).reshape(len(T), -1).any(1); T = T[see]
            if not len(T): continue
            used = np.unique(T); m = np.full(len(Q), -1); m[used] = np.arange(len(used)); Q = Q[used]; T = m[T]; ao, _ = sky(Q + (c - Q) * .06, n, C); g = S_(gap(Q + (c - Q) * .06 + n * .06, C), 0, .34); V.append(Q); N.append(np.tile(n, (len(Q), 1))); X, Y = (Q - c) @ u - a.min(), e.max() - (Q - c) @ v; k_ = min(84., (TURF[0] - 8) / max(np.ptp(a), .1), (TURF[1] - 8) / max(np.ptp(e), .1)); U.append(np.stack([1020 - X * k_, 4 + Y * k_], 1) / 1024 if green else np.stack([x0 + 3 + X * D, y0 + 3 + Y * D], 1) / 1024); G.append(np.full(len(Q), page)); K.append(np.full(len(Q), min(.42, 1.6 / b['h']) if b['low'] < -.3 and not b['small'] else 0.)); A.append((.60 + .40 * S_(ao, .05, .8)) * (.84 + .16 * g) * (.82 + .18 * S_(Q[:, 1], -.2, 1.2))); L[lod].append(T + o_); L[2] += [T + o_] if lod and area > .62 and not b['small'] else []; o_ += len(Q)
    img, i1, i2 = coat(o, B, full, D); return dict(V=np.vstack(V), N=np.vstack(N), U=np.vstack(U), S=np.concatenate(G), foot=np.concatenate(K), ao=np.concatenate(A), lods=[np.vstack(t) for t in L], tex=np.concatenate([img, np.zeros((SHEETS, 1024, 1024, 1), np.uint8)], 3), blocks=B, say=f'{len(B)} blocks, {len(F)} faces, {D:.0f} points of paint a metre, triangles ' + ' / '.join(str(sum(map(len, t))) for t in L))
def bare(o, B):
    """the back of the sculpt that nobody sees any more, for its near and middle shape"""
    for l in (0, 1):
        T = o['lods'][l]; c = o['V'][T].mean(1); r = np.hypot(c[:, 0], c[:, 2]); g = np.cross(o['V'][T[:, 1]] - o['V'][T[:, 0]], o['V'][T[:, 2]] - o['V'][T[:, 0]]); f = np.isin(o['S'][T[:, 0]], (0, 3)) & (o['k'][T[:, 0]] == 0) & (r > 6.2) & (c[:, 1] < 6) & ((g[:, 0] * c[:, 0] + g[:, 2] * c[:, 2]) > 0); i = np.where(f)[0]; gone = np.zeros(len(T), bool)
        for q in i:
            n = g[q] / max(np.linalg.norm(g[q]), 1e-9); X = o['V'][T[q]]; P = np.vstack([X * .96 + c[q] * .04, c[q]]); near = [b for b in B if np.linalg.norm((b['at'] - c[q])[[0, 2]]) < b['w'] / 2 + 2.6]; D = BALL + n * 1.02; D /= np.linalg.norm(D, axis=1, keepdims=True); D = D[D @ np.array([c[q][0], .6 * r[q], c[q][2]]) > 0]; e_ = rays(P + n * .02, D, near, 30.)
            gone[q] = not e_.any()
        o['lods'][l] = T[~gone]
def put_on(o, drawer):
    """the cave with its rock. drawer: the folder that remembers what was worked out, because it takes half a minute"""
    f = f"{drawer}/rock_{zlib.crc32(open(os.path.abspath(__file__), 'rb').read() + np.ascontiguousarray(o['V']).tobytes() + np.ascontiguousarray(o['tex']).tobytes()):08x}.pkl"
    if os.path.exists(f): m, L = pickle.load(open(f, 'rb'))
    else: m = mantle(o); bare(o, m.pop('blocks')); L = o['lods']; pickle.dump((m, L), open(f, 'wb'))
    n, k = len(o['V']), len(m['V']); q = len(o['tex']); print('  the rock round the cave:', m['say']); o['lods'] = [np.vstack([a, b + n]) for a, b in zip(L, m['lods'])]
    for g, v in dict(V=m['V'], N=m['N'], U=m['U'], S=m['S'] + q, ao=m['ao'], k=np.zeros(k, o['k'].dtype), wave=np.zeros(k)).items(): o[g] = np.concatenate([o[g], v])
    o['foot'] = np.concatenate([np.zeros(n), m['foot']]); o['tex'] = np.concatenate([o['tex'], m['tex']]); return o
def capped(t):
    """where the walls are cut off: broken rock instead of one plain grey. Whatever looks up there and has no paint of its own (its three corners lie on one spot of the sheet) gets the great slab over the gate, laid over the whole ring as one piece, and the cut goes up and down by a hand"""
    T = t['lods'][-1]; V, U = t['V'], t['U']; a = V[T]; n = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); q = (n[:, 1] > .9) & (a[:, :, 1].min(1) > 1.4) & (np.ptp(U[T], axis=1).max(1) < .004); F = T[q]
    if not len(F): return t
    i = np.unique(F); m = np.full(len(V), -1); m[i] = np.arange(len(i)) + len(V); p = V[i]; r = np.abs(V[F][:, :, [0, 2]]).max() * 1.02; new = {g: t[g][i].copy() for g in ('V', 'N', 'U', 'S', 'ao', 'k', 'wave')}; new['U'] = np.column_stack([.10 + (p[:, 0] / r + 1) * .155, .15 + (p[:, 2] / r + 1) * .16]).astype(U.dtype); new['S'][:] = 0
    for g in new: t[g] = np.concatenate([t[g], new[g]])
    T = T.copy(); T[q] = m[F]; t['lods'] = [*t['lods'][:-1], T]; lift = lambda x, z: .15 * np.sin(x * 1.9 + z * .7) + .12 * np.sin(z * 2.3 - x * 1.1); V = t['V']; top = np.zeros(len(V), bool); top[m[i]] = True; key = lambda P: [tuple(k) for k in np.round(P * 100).astype(int)]; edge = set(key(V[top])); at = np.array([k in edge for k in key(V)]); V[at, 1] += lift(V[at, 0], V[at, 2])          # the sides under it go along, or there would be gaps
    e, f = .05, lambda x, z: lift(x, z); x, z = V[top, 0], V[top, 2]; N = np.column_stack([-(f(x + e, z) - f(x - e, z)) / (2 * e), np.ones(top.sum()), -(f(x, z + e) - f(x, z - e)) / (2 * e)]); t['N'][top] = N / np.linalg.norm(N, axis=1, keepdims=True); return t
def on_table(o, t):
    """the cave of the war table. Its walls are cut off low, so that one sees the fight. But the gate stands whole, or the old skull would hang alone in the air, and the two lowest rows of the rock lie round it, flat"""
    def wear(T, flat=False):
        i = np.unique(T); m = np.full(len(o['V']), -1); m[i] = np.arange(len(i)) + len(t['V']); f = o['foot'][i] if flat else np.ones(len(i)); N = o['N'][i].copy(); N[:, 1] /= f; V = o['V'][i].copy(); V[:, 1] *= f; new = dict(V=V, N=N / np.linalg.norm(N, axis=1, keepdims=True), **{g: o[g][i] for g in ('U', 'S', 'ao', 'k', 'wave')})
        for g in new: t[g] = np.concatenate([t[g], new[g]])
        return m[T]
    t = capped(t); e, T = o['meta']['sockets']['eyes'], t['lods'][-1]; t['V'][t['k'] == 3, 1] += e[0][1] - t['meta']['sockets']['eyes'][0][1]; t['meta']['sockets'] = dict(t['meta']['sockets'], eyes=e); T = T[t['S'][T[:, 0]] != 1]
    F, M = o['lods'][2], o['lods'][1]; c = o['V'][F].mean(1); s = o['S'][F[:, 0]]; gate = F[(o['k'][F[:, 0]] == 0) & ((s == 1) | (s == 2) & (c[:, 2] > 5.4) & (c[:, 1] > 1.6))]; t['lods'] = [np.vstack([T, wear(gate), wear(M[o['foot'][M[:, 0]] > 0], True)])]; return t
