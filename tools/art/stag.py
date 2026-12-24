# The white stag Rowan calls: sculpted by calculation, so that its legs know where they bend. Writes assets/fp/stag.bin.gz (js/grove.js reads it) and, with a file name, a picture from the side and from the front.
# python tools/art/stag.py [picture.png]        needs numpy, scikit-image, fast_simplification and Pillow (wartable-tools/venv has them)
# Everything is in metres with the middle of the body at 0: x to the side, y up (its hooves stand at -1.03), z forward. js/spells.js makes it as big as a legend should be.
import sys, os, gzip, numpy as np
from skimage.measure import marching_cubes; import fast_simplification
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'fp', 'stag.bin.gz'); rng = np.random.default_rng(11); L = lambda *p: np.array(p, float)

# a part is a rod from a to b that is ra thick at a and rb at b. sx: how narrow it is from the side to side
TRUNK = [  # chest, belly, loin, rump, withers, breast
    ((0, -.03, .36), (0, -.03, .04), .290, .245, .80), ((0, -.02, .04), (0, .055, -.36), .240, .190, .78), ((0, .07, -.36), (0, .075, -.56), .200, .155, .88), ((0, .17, .38), (0, .155, .06), .125, .090, .62), ((0, .0, .46), (0, .07, .60), .235, .165, .80),
    # neck and its mane, hanging in three thick locks
    ((0, .12, .50), (0, .43, .71), .200, .140, .72), ((0, .43, .71), (0, .74, .845), .140, .100, .76), ((0, .74, .845), (0, .86, .92), .100, .092, .84), ((0, .50, .80), (0, .26, .79), .095, .120, .78), ((0, .26, .77), (0, .02, .72), .135, .090, .78), ((.05, .12, .70), (.045, -.14, .66), .090, .035, .9), ((-.05, .12, .70), (-.045, -.14, .66), .090, .035, .9),
    # head: skull, muzzle, nose, jaw, and the ridges over its eyes
    ((0, .875, .925), (0, .85, 1.035), .090, .076, .84), ((0, .84, 1.03), (0, .765, 1.245), .068, .040, .78), ((0, .758, 1.265), (0, .752, 1.275), .037, .037, .95), ((0, .80, .97), (0, .735, 1.19), .060, .032, .72), ((.045, .905, .955), (.050, .885, 1.03), .030, .022, 1), ((-.045, .905, .955), (-.050, .885, 1.03), .030, .022, 1),
    # tail, up as when it runs
    ((0, .15, -.66), (0, .25, -.79), .052, .050, .8), ((0, .25, -.79), (0, .235, -.92), .050, .012, .8)]
EAR = [((.070, .915, .895), (.155, .965, .845), .024, .040, 1), ((.155, .965, .845), (.265, .985, .80), .040, .006, 1)]
FORE = [((.115, .06, .36), (.150, -.15, .455), .145, .112, 1), ((.150, -.15, .455), (.145, -.34, .345), .112, .080, 1), ((.145, -.34, .345), (.135, -.63, .375), .076, .044, 1), ((.135, -.635, .378), (.135, -.65, .378), .049, .047, 1), ((.135, -.65, .372), (.130, -.90, .350), .036, .029, 1), ((.130, -.90, .350), (.130, -.975, .400), .034, .033, 1), ((.130, -.975, .400), (.130, -1.01, .455), .036, .030, .9), ((.130, -1.02, .395), (.130, -1.022, .45), .030, .028, 1)]
HIND = [((.100, .05, -.44), (.150, -.23, -.36), .175, .128, 1), ((.150, -.23, -.365), (.140, -.565, -.615), .108, .046, 1), ((.140, -.575, -.635), (.140, -.60, -.63), .047, .044, 1), ((.140, -.60, -.625), (.130, -.90, -.590), .038, .030, 1), ((.130, -.90, -.590), (.130, -.975, -.535), .035, .034, 1), ((.130, -.975, -.535), (.130, -1.01, -.48), .036, .030, .9), ((.130, -1.02, -.54), (.130, -1.022, -.485), .030, .028, 1)]
BEAM = [L(.042, .93, .90), L(.115, 1.09, .815), L(.265, 1.27, .725), L(.395, 1.50, .715), L(.425, 1.74, .80), L(.355, 1.95, .905)]
TINES = [[L(.055, .965, .885), L(.085, 1.03, 1.05), L(.115, 1.17, 1.15)], [L(.175, 1.165, .775), L(.235, 1.23, .955), L(.265, 1.375, 1.035)], [L(.335, 1.39, .72), L(.415, 1.49, .895), L(.425, 1.645, .965)], [L(.415, 1.62, .755), L(.545, 1.78, .705), L(.60, 1.945, .73)], [L(.425, 1.73, .795), L(.475, 1.90, .715), L(.445, 2.05, .675)], [L(.395, 1.84, .85), L(.42, 1.96, .985), L(.375, 2.06, 1.055)]]
mirror = lambda P: [((-a[0], a[1], a[2]), (-b[0], b[1], b[2]), ra, rb, s) for a, b, ra, rb, s in P]

def rods(P, parts, k):
    """how far each point is from a set of rods that melt into each other within k"""
    d = None
    for a, b, ra, rb, s in parts:
        a, b = L(*a), L(*b); q = P - a; e = b - a; q = q * L(1 / s, 1, 1); e = e * L(1 / s, 1, 1); t = np.clip(q @ e / (e @ e), 0, 1); r = np.linalg.norm(q - t[:, None] * e, axis=1) - (ra + (rb - ra) * t); r = r * (1 if s >= 1 else .5 + .5 * s)
        if d is None: d = r
        else: h = np.clip(.5 + .5 * (d - r) / k, 0, 1); d = d * (1 - h) + r * h - k * h * (1 - h)
    return d
def melt(a, b, k): h = np.clip(.5 + .5 * (a - b) / k, 0, 1); return a * (1 - h) + b * h - k * h * (1 - h)
LEGS = [FORE, mirror(FORE), HIND, mirror(HIND)]
def body(P):
    d = rods(P, TRUNK, .075)
    for q in (EAR, mirror(EAR)): d = melt(d, rods(P * L(1, 1, 1), q, .02), .025)
    for q in LEGS: d = melt(d, rods(P, q, .035), .055)
    x, y, z = P.T; hang = np.exp(-(((y - .16) / .30) ** 2 + ((z - .74) / .20) ** 2)); return d + hang * .012 * np.sin(np.arctan2(x, z - .55) * 17 + y * 9)          # locks of the mane
def curve(p, r0, r1, n=9):
    """a branch through the points p, as short rods"""
    p = np.array(p); t = np.linspace(0, len(p) - 1, n); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); out = []
    for u in t: i = min(int(u), len(p) - 2); f = u - i; a, b, c, d = q[i], q[i + 1], q[i + 2], q[i + 3]; out.append(.5 * ((2 * b) + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3))
    r = r0 + (r1 - r0) * np.linspace(0, 1, n) ** 1.15; return [(out[i], out[i + 1], r[i], r[i + 1], 1) for i in range(n - 1)]
CROWN = curve(BEAM, .036, .009, 13) + [s for i, t in enumerate(TINES) for s in curve(t, .025 - .002 * i, .005, 6)]
def crown(P): Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); d = rods(Q, CROWN, .014); return d + .0022 * np.sin(P[:, 1] * 95 + P[:, 2] * 60)          # both sides at once, with the furrows of real antlers

def mesh(f, lo, hi, step, faces):
    ax = [np.arange(a, b + step, step) for a, b in zip(lo, hi)]; G = np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3); v = np.concatenate([f(G[i:i + 400000]) for i in range(0, len(G), 400000)]).reshape([len(a) for a in ax])
    p, t, _, _ = marching_cubes(v, 0, spacing=(step,) * 3); p = p + L(*lo); p, t = fast_simplification.simplify(p.astype(np.float32), t.astype(np.int64), target_reduction=max(0, 1 - faces / len(t)), agg=4); return p.astype(float), t[:, ::-1] if np.einsum('ij,ij->', np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]), p[t[:, 0]]) < 0 else t, v
def normals(f, p, e=.006): g = np.stack([f(p + L(*(e * (i == j) for j in range(3)))) - f(p - L(*(e * (i == j) for j in range(3)))) for i in range(3)], 1); return g / np.linalg.norm(g, axis=1, keepdims=True)

smooth = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def limbs(p):
    """how much each point goes with a leg (over 0: front, under 0: hind), and how much with what is below its knee"""
    d = np.stack([rods(p, q, .035) for q in LEGS], 1); t = rods(p, TRUNK, .075); i = d.argmin(1); m = np.clip((t - d.min(1)) / .13 + .62, 0, 1); y = p[:, 1]; fore = i < 2; w = m * np.where(fore, smooth(y, .0, -.33), smooth(y, .06, -.30)); return np.where(fore, w, -w), np.where(fore, smooth(y, -.56, -.71), smooth(y, -.50, -.66)) * (w > .5)
def leaves(n=34):
    """leaves on its antlers: two triangles each, with a fold down the middle"""
    P, N, T = [], [], []; S = [s for s in CROWN[2:]]
    for k in range(n):
        a, b, ra, rb, _ = S[int((k + .5) / (n / 2) * len(S)) % len(S)]; o = a + (b - a) * rng.random(); side = 1 if k < n / 2 else -1; o = o * L(side, 1, 1); d = rng.normal(size=3) + L(side * .7, .5, 0); d /= np.linalg.norm(d); w = np.cross(d, rng.normal(size=3)); w /= np.linalg.norm(w); u = np.cross(w, d); s = rng.uniform(.075, .115); i = len(P); P += [o + d * .01, o + d * s * .55 + w * s * .30 + u * s * .10, o + d * s, o + d * s * .55 - w * s * .30 + u * s * .10]; N += [u] * 4; T += [[i, i + 1, i + 2], [i, i + 2, i + 3]]
    return np.array(P), np.array(N), np.array(T)

bp, bt, bv = mesh(body, (-.46, -1.09, -1.0), (.46, 1.07, 1.34), .0165, 3400); cp, ct, cv = mesh(crown, (-.68, .86, .60), (.68, 2.12, 1.22), .0095, 1500); lp, ln, lt = leaves()
bl, bk = limbs(bp); P = np.vstack([bp, cp, lp]); N = np.vstack([normals(body, bp), normals(crown, cp, .003), ln]); T = np.vstack([bt, ct + len(bp), lt + len(bp) + len(cp)]); zero = lambda n: np.zeros(n)
F = np.stack([np.r_[bl, zero(len(cp) + len(lp))], np.r_[bk, zero(len(cp) + len(lp))], np.r_[zero(len(bp)), np.full(len(cp), .5), np.ones(len(lp))], zero(len(P))], 1); SCALE = 2.2; A = np.hstack([P / SCALE, N, F]); assert np.abs(A).max() <= 1 and len(P) < 65536
with open(OUT, 'wb') as f: f.write(gzip.compress(np.array([len(P), T.size, round(SCALE * 1000), 0], '<u4').tobytes() + np.round(A * 32767).astype('<i2').tobytes() + T.astype('<u2').tobytes(), 9, mtime=0))          # the game asks for every .bin with .gz behind it (js/gfx.js)
print(f'{len(P)} points, {len(T)} triangles ({len(bt)} body, {len(ct)} antlers, {len(lt)} leaves), {os.path.getsize(OUT) / 1024:.0f} KB; y {P[:, 1].min():.2f} to {P[:, 1].max():.2f}')

if len(sys.argv) > 1:          # the finished triangles, drawn without anything else: from the side, from the front and from above the shoulder
    from PIL import Image
    def draw(R, W=760, H=760, s=235, cy=.48):
        q = P @ R.T; n = N @ R.T; X = W / 2 + q[:, 0] * s; Y = H / 2 - (q[:, 1] - cy) * s; Z = q[:, 2]; I = np.full((H, W, 3), 22, np.uint8); D = np.full((H, W), -9.)
        for t in T:
            x, y, z = X[t], Y[t], Z[t]; x0, x1, y0, y1 = int(max(0, x.min())), int(min(W - 1, x.max() + 1)), int(max(0, y.min())), int(min(H - 1, y.max() + 1)); c = (x[1] - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (y[1] - y[0])
            if abs(c) < 1e-9 or x1 < x0 or y1 < y0: continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1)); b = ((gx - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (gy - y[0])) / c; g = ((x[1] - x[0]) * (gy - y[0]) - (gx - x[0]) * (y[1] - y[0])) / c; a = 1 - b - g; ok = (a >= -1e-6) & (b >= -1e-6) & (g >= -1e-6); d = a * z[0] + b * z[1] + g * z[2]; k = ok & (d > D[y0:y1 + 1, x0:x1 + 1])
            if not k.any(): continue
            m = a[..., None] * n[t[0]] + b[..., None] * n[t[1]] + g[..., None] * n[t[2]]; m /= np.linalg.norm(m, axis=-1, keepdims=True) + 1e-9; nz = np.abs(m[..., 2]); l = np.clip(m @ (L(-.45, .7, .55) / np.linalg.norm(L(-.45, .7, .55))), 0, 1); col = (np.stack([.62 + .36 * l, .66 + .32 * l, .66 + .22 * l], -1) * (.45 + .55 * l[..., None]) + (1 - nz[..., None]) ** 2.4 * L(1, .86, .45) * .55).clip(0, 1) * 255; I[y0:y1 + 1, x0:x1 + 1][k] = col[k]; D[y0:y1 + 1, x0:x1 + 1][k] = d[k]
        return I
    ry = lambda a: np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]); rx = lambda a: np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]); Image.fromarray(np.hstack([draw(ry(np.pi / 2)), draw(rx(.12) @ ry(.75)), draw(ry(0))])).save(sys.argv[1])
