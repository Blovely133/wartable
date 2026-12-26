"""Machines: war engines, carts, everything made of hard pieces that turn about axles. figure.py is for bodies with skin over 22 bones; here the skeleton is whatever the machine needs and nothing bends.

A recipe (figures/siege_sun.py) does this:
    B = dense('siege_sun/body.glb')              the sculpt as welded points, with the place of every corner on its picture
    B.cut(g)                                     cuts along the surface where g is 0 and keeps the side above, B.parts(g) gives both sides; close(...) puts lids on the holes
    axle(points)                                 finds the axle of a wheel: middle, direction, radius
    rig = Rig(name); rig.bone(...), rig.part(...)
    rig.finish(...)                              reduces each piece, lays it out on one picture, looks everything up on the dense sculpt, paints by rule, cuts the levels, saves the .pkl
Runs on the processor alone, piece after piece, in about 600 MB."""
import os, sys, json, struct, math, pickle, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths as _P
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix, csr_matrix
from scipy.sparse.csgraph import connected_components
F32 = np.float32
unit = lambda v: v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def step(x, a, b): t = np.clip((np.asarray(x, float)-a)/(b-a), 0, 1); return t*t*(3-2*t)
def say(*a): print('  ', *a, flush=True)
# ---------------------------------------------------------------- the sculpt
def read(path, tex=True):
    """a plain .glb with one piece and one picture, without any library that needs a gigabyte for it"""
    with open(path, 'rb') as f:
        f.read(12); n, _ = struct.unpack('<I4s', f.read(8)); J = json.loads(f.read(n)); f.read(8); base = f.tell()
        def acc(i): a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; t = {5126: np.float32, 5125: np.uint32, 5123: np.uint16}[a['componentType']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}[a['type']]; f.seek(base+v.get('byteOffset', 0)+a.get('byteOffset', 0)); q = np.fromfile(f, t, a['count']*k); return q.reshape(-1, k) if k > 1 else q
        p = J['meshes'][0]['primitives'][0]; P, U, I = acc(p['attributes']['POSITION']).astype(float), acc(p['attributes']['TEXCOORD_0']), acc(p['indices']).reshape(-1, 3).astype(np.int64); v = J['bufferViews'][J['images'][0]['bufferView']]; f.seek(base+v.get('byteOffset', 0)); pic = f.read(v['byteLength'])
    if not tex: return P, U, I, np.zeros((8, 8, 3), np.uint8)
    import cv2; T = cv2.imdecode(np.frombuffer(pic, np.uint8), cv2.IMREAD_REDUCED_COLOR_2)[..., ::-1].copy(); return P, U, I, T          # half its 4096 is plenty for a picture of 1024
class Mesh:
    """points P, faces F, C: where each corner of a face lies on the picture T, lid: which lid a face belongs to (0: none, it is sculpted)"""
    def __init__(s, P, F, C, T, lid=None): s.P, s.F, s.C, s.T = P, F, C, T; s.lid = np.zeros(len(F), np.int16) if lid is None else lid
    def copy(s): return Mesh(s.P.copy(), s.F.copy(), s.C.copy(), s.T, s.lid.copy())
    def take(s, faces):
        """only these faces, and the points they use"""
        F = s.F[faces]; u, inv = np.unique(F, return_inverse=True); return Mesh(s.P[u], inv.reshape(-1, 3), s.C[faces], s.T, s.lid[faces])
    def links(s): a, b = np.concatenate([s.F[:, [0, 1]], s.F[:, [1, 2]], s.F[:, [2, 0]]]).T; L = csr_matrix((np.ones(len(a), F32), (a, b)), shape=(len(s.P),)*2); L = L+L.T; L.data[:] = 1; return L
    def pieces(s):
        """which connected piece each point belongs to, and how many points each has"""
        a, b = np.concatenate([s.F[:, [0, 1]], s.F[:, [1, 2]]]).T; _, l = connected_components(coo_matrix((np.ones(len(a), np.int8), (a, b)), shape=(len(s.P),)*2), directed=False); return l, np.bincount(l)
    def fnormals(s): p = s.P[s.F]; return np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0])
    def normals(s, soft=0):
        f = s.fnormals(); i = s.F.ravel(); N = np.stack([np.bincount(i, np.repeat(f[:, k], 3), len(s.P)) for k in range(3)], 1)
        if soft:
            L = s.links()
            for _ in range(soft): N = unit(N)+L@unit(N)
        return unit(N)
    def area(s): return np.linalg.norm(s.fnormals(), axis=1)/2
    def colour(s):
        """the picture's colour at each point, 0 to 1"""
        h, w = s.T.shape[:2]; c = s.T[np.clip((s.C[..., 1] % 1*h).astype(int), 0, h-1), np.clip((s.C[..., 0] % 1*w).astype(int), 0, w-1)].reshape(-1, 3).astype(F32)/255; i = s.F.ravel(); n = np.maximum(np.bincount(i, None, len(s.P)), 1); return np.stack([np.bincount(i, c[:, k], len(s.P))/n for k in range(3)], 1).astype(F32)
    def cut(s, g, lid=0):
        """keeps the side where g is above 0. g: one number for each point. Triangles that cross the border are really cut, so its edge is as clean as the function"""
        g = np.where(np.abs(g) < 1e-9, 1e-9, g); on = g[s.F] > 0; k = on.sum(1); keep = [s.F[k == 3]]; C = [s.C[k == 3]]; L = [s.lid[k == 3]]; P = [s.P]; o = len(s.P); seen = {}
        x = np.nonzero((k == 1) | (k == 2))[0]
        if len(x):
            F, uv, on_ = s.F[x], s.C[x], on[x]; one = k[x] == 1; lone = np.where(one, on_.argmax(1), (~on_).argmax(1)); r = np.arange(len(x)); a, b, c = lone, (lone+1) % 3, (lone+2) % 3; A, B, D = F[r, a], F[r, b], F[r, c]
            def mid(p, q): lo, hi = np.minimum(p, q), np.maximum(p, q); return lo*(1 << 32)+hi, lo, hi
            e = np.concatenate([mid(A, B)[0], mid(A, D)[0]]); eu, inv = np.unique(e, return_inverse=True); lo, hi = eu >> 32, eu & 0xffffffff; t = g[lo]/(g[lo]-g[hi]); P.append(s.P[lo]+(s.P[hi]-s.P[lo])*t[:, None]); nb, nd = o+inv[:len(x)], o+inv[len(x):]
            tb, td = g[A]/(g[A]-g[B]), g[A]/(g[A]-g[D]); ua, ub, ud = uv[r, a], uv[r, b], uv[r, c]; vb, vd = ua+(ub-ua)*tb[:, None], ua+(ud-ua)*td[:, None]; w = one; keep.append(np.stack([A, nb, nd], 1)[w]); C.append(np.stack([ua, vb, vd], 1)[w]); L.append(s.lid[x][w]); w = ~one; keep += [np.stack([nb, B, D], 1)[w], np.stack([nb, D, nd], 1)[w]]; C += [np.stack([vb, ub, ud], 1)[w], np.stack([vb, ud, vd], 1)[w]]; L += [s.lid[x][w]]*2
        m = Mesh(np.concatenate(P), np.concatenate(keep), np.concatenate(C).astype(F32), s.T, np.concatenate(L)); return m.take(np.arange(len(m.F)))
    def rims(s, least=3):
        """the open edges as closed rings of points, longest first"""
        e = np.concatenate([s.F[:, [0, 1]], s.F[:, [1, 2]], s.F[:, [2, 0]]]); k = np.sort(e, 1); k = k[:, 0]*(1 << 32)+k[:, 1]; _, inv, n = np.unique(k, return_inverse=True, return_counts=True); e = e[n[inv.ravel()] == 1]; nxt = {}
        for a, b in e: nxt.setdefault(int(a), []).append(int(b))
        R = []
        while nxt:
            a = next(iter(nxt)); r = [a]; p = a
            while p in nxt:
                q = nxt[p].pop()
                if not nxt[p]: del nxt[p]
                if q == a: break
                r.append(q); p = q
                if len(r) > 200000: break
            if len(r) >= least: R.append(np.array(r))
        return sorted(R, key=lambda r: -np.linalg.norm(np.diff(s.P[np.append(r, r[0])], axis=0), axis=1).sum())
    def plug(s, lid=1, which=None):
        """a flat lid on open rings of any shape"""
        n = 0
        for r in s.rims():
            if which is not None and not which(s.P[r]): continue
            f = r[ears(s.P[r])][:, ::-1]; s.F = np.concatenate([s.F, f]); s.C = np.concatenate([s.C, np.zeros((len(f), 3, 2), F32)]); s.lid = np.concatenate([s.lid, np.full(len(f), lid, np.int16)]); n += 1
        return n
    def close(s, lid=1, which=None, bulge=0., inner=3):
        """a lid on every open ring (or on those for which which(points of the ring) is true): rings of points that run together in the middle, bulging outward by `bulge`"""
        n = 0
        for r in s.rims():
            p = s.P[r]
            if which is not None and not which(p): continue
            c = p.mean(0); q = np.roll(p, -1, 0); ax = np.cross(p-c, q-c).sum(0); ax = -ax/max(np.linalg.norm(ax), 1e-12); m = len(r); P = [s.P]; F = [s.F]; prev = r; o = len(s.P)          # the ring runs with the faces that are there, so the lid has to run against it
            for k in range(1, inner+1):
                t = k/(inner+1); P.append(p*(1-t)+c*t+ax*bulge*(1-(1-t)**2)); cur = o+np.arange(m); a, b, x, y = prev, np.roll(prev, -1), cur, np.roll(cur, -1); F += [np.stack([b, a, x], 1), np.stack([b, x, y], 1)]; prev = cur; o += m
            P.append((c+ax*bulge)[None]); F.append(np.stack([np.roll(prev, -1), prev, np.full(m, o)], 1)); k = sum(map(len, F[1:])); s.P, s.F = np.concatenate(P), np.concatenate(F); s.C = np.concatenate([s.C, np.zeros((k, 3, 2), F32)]); s.lid = np.concatenate([s.lid, np.full(k, lid, np.int16)]); n += 1
        return n
    def skirt(s, shift, lid=1, which=None):
        """lets an open edge run on by `shift` (one direction, or one for each point of the ring): the end of a beam that goes on into the thing it is stuck in. Returns the new rings, still open"""
        out = []
        for r in s.rims():
            p = s.P[r]
            if which is not None and not which(p): continue
            q = p+(shift(p) if callable(shift) else np.asarray(shift, float)); m = len(r); a, b = r, np.roll(r, -1); x = len(s.P)+np.arange(m); y = np.roll(x, -1); s.P = np.concatenate([s.P, q]); s.F = np.concatenate([s.F, np.stack([b, a, x], 1), np.stack([b, x, y], 1)]); s.C = np.concatenate([s.C, np.zeros((2*m, 3, 2), F32)]); s.lid = np.concatenate([s.lid, np.full(2*m, lid, np.int16)]); out.append(x)
        return out
    def crumbs(s, least=400):
        """without the small loose pieces that a cut leaves behind"""
        l, k = s.pieces(); return s.take(k[l[s.F[:, 0]]] >= least)
    def move(s, R=None, t=0., k=1.): m = s.copy(); m.P = (m.P if R is None else m.P@np.asarray(R, float).T)*k+np.asarray(t, float); return m
def ears(p):
    """triangles for the inside of a flat ring of points, whatever its shape"""
    c, n = flat(p); q = np.roll(p, -1, 0); a = np.cross(p-c, q-c).sum(0); n = n if n@a > 0 else -n; u, v = across(n); x = np.stack([(p-c)@u, (p-c)@v], 1); s = 1 if (x[:, 0]*np.roll(x[:, 1], -1)-np.roll(x[:, 0], -1)*x[:, 1]).sum() > 0 else -1; ix = list(range(len(p))); out = []; k = 0; miss = 0; cr = lambda a, b, c: (b[..., 0]-a[..., 0])*(c[..., 1]-a[..., 1])-(b[..., 1]-a[..., 1])*(c[..., 0]-a[..., 0])
    while len(ix) > 3:
        m = len(ix); k %= m; i, j, l = ix[k-1], ix[k], ix[(k+1) % m]; A, B, E = x[i], x[j], x[l]; ok = s*cr(A, B, E) > 0
        if ok: Q = x[ix]; ins = (s*cr(A, B, Q) > 0) & (s*cr(B, E, Q) > 0) & (s*cr(E, A, Q) > 0); ok = not ins.any()
        if ok or miss > m: out.append((i, j, l)); ix.pop(k); miss = 0; k += 1
        else: k += 1; miss += 1
    out.append(tuple(ix)); return np.array(out)
def plain(V, F): return Mesh(np.asarray(V, float), np.asarray(F, np.int64), np.zeros((len(F), 3, 2), F32), np.full((8, 8, 3), 128, np.uint8))
def ball(n=3):
    """a ball of 20 n x n nearly equal triangles"""
    g = (1+5**.5)/2; V = unit(np.array([(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)])); T = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]; P, F = [], []
    for a, b, c in T:
        ix = {}
        for i in range(n+1):
            for j in range(n+1-i): ix[i, j] = len(P); P.append((V[a]*(n-i-j)+V[b]*i+V[c]*j)/n)
        for i in range(n):
            for j in range(n-i):
                F.append((ix[i, j], ix[i+1, j], ix[i, j+1]))
                if i+j < n-1: F.append((ix[i+1, j], ix[i+1, j+1], ix[i, j+1]))
    P = unit(np.array(P)); _, first, inv = np.unique(np.round(P*1e5).astype(np.int64), axis=0, return_index=True, return_inverse=True); return P[first], inv.ravel()[np.array(F)]
def kept(name, fn, *also):
    """the result of a long step, kept in a file until the text of the step changes"""
    import hashlib, inspect; h = hashlib.md5(''.join(f if isinstance(f, str) else inspect.getsource(f) for f in (fn, *also)).encode()).hexdigest()[:10]; p = f'{_P.TMP}/{name}_{h}.pkl'
    if os.path.exists(p): say('from before:', os.path.basename(p)); return pickle.load(open(p, 'rb'))
    r = fn(); pickle.dump(r, open(p+'.new', 'wb'), 4); os.replace(p+'.new', p); return r
def dense(path, tex=True, weld=2e5):
    """tex=False: only the shape, for measuring, in half the memory"""
    P, U, I, T = read(next((f for f in (path, f'{_P.DATA}/gen/{path}', f'{_P.SITE}/../wartable-art/gen/{path}') if os.path.exists(f)), path), tex); q = np.round(P*weld).astype(np.int64); q -= q.min(0); _, first, inv = np.unique(q[:, 0]*(1 << 40)+q[:, 1]*(1 << 20)+q[:, 2], return_index=True, return_inverse=True); F = inv.ravel()[I]; ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0]); m = Mesh(P[first], F[ok], U[I][ok], T); return m.take(np.arange(len(m.F)))
def join(*ms): o = np.cumsum([0]+[len(m.P) for m in ms]); return Mesh(np.concatenate([m.P for m in ms]), np.concatenate([m.F+k for m, k in zip(ms, o)]), np.concatenate([m.C for m in ms]), ms[0].T, np.concatenate([m.lid for m in ms]))
# ---------------------------------------------------------------- wheels
def across(d): d = unit(np.asarray(d, float)); a = unit(np.cross(d, [0, 1, 0] if abs(d[1]) < .9 else [0, 0, 1])); return a, np.cross(d, a)
def axle(P, c, d=(1, 0, 0), top=.93, rounds=12):
    """the axle of a wheel whose points are P: starts from a guess for its middle and direction and looks for the line from which the tyre is equally far all round. Returns middle, direction, radius, and how far off round it is"""
    from scipy.optimize import least_squares
    c, d = np.asarray(c, float), unit(np.asarray(d, float)); rng = np.random.default_rng(1)
    if len(P) > 60000: P = P[rng.choice(len(P), 60000, False)]
    for _ in range(rounds):
        a, b = across(d); q = P-c; h = q@d; r = np.hypot(q@a, q@b); ang = np.arctan2(q@b, q@a); sec = ((ang/(2*np.pi)+.5)*72).astype(int) % 72; rim = np.zeros(72); np.maximum.at(rim, sec, r); on = r > top*rim[sec]; Q, H = P[on], h[on]
        def cost(v): d2 = d+v[2]*a+v[3]*b; d2 = d2/np.linalg.norm(d2); q = Q-(c+v[0]*a+v[1]*b); w = q-np.outer(q@d2, d2); return np.linalg.norm(w, axis=1)-v[4]
        s = least_squares(cost, [0, 0, 0, 0, np.median(r[on])], loss='soft_l1', f_scale=.004); v = s.x; c = c+v[0]*a+v[1]*b; d = unit(d+v[2]*a+v[3]*b)
        if np.abs(v[:4]).max() < 1e-6: break
    return c, d, float(v[4]), float(np.abs(cost(np.array([0, 0, 0, 0, v[4]]))).mean())
def flat(P):
    """middle of a set of points that lie on a plane, and the direction the plane faces"""
    c = P.mean(0); return c, np.linalg.svd((P-c)[:: max(1, len(P)//4000)], full_matrices=False)[2][2]
def turn(ax, deg, at=(0, 0, 0)):
    """a turn about an axis through a place, as (3 x 3, shift)"""
    x, y, z = unit(np.asarray(ax, float)); a = math.radians(deg); c, s = math.cos(a), math.sin(a); C = 1-c; R = np.array([[x*x*C+c, x*y*C-z*s, x*z*C+y*s], [y*x*C+z*s, y*y*C+c, y*z*C-x*s], [z*x*C-y*s, z*y*C+x*s, z*z*C+c]]); at = np.asarray(at, float); return R, at-R@at
def between(a, b):
    """the turn that brings direction a onto direction b"""
    a, b = unit(np.asarray(a, float)), unit(np.asarray(b, float)); v = np.cross(a, b); c = a@b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3)+K+K@K/(1+c)
def bridge(m, A, B, lid):
    """a straight tube between two open rings of a mesh: closes the gap where something ran through something else"""
    def ring(r, ax): p = m.P[r]; c = p.mean(0); a, b = across(ax); w = np.arctan2((p-c)@b, (p-c)@a); return r[np.argsort(w)], np.sort(w)
    ax = unit(m.P[B].mean(0)-m.P[A].mean(0)); ra, wa = ring(A, ax); rb, wb = ring(B, ax); i = j = 0; F = []; na, nb = len(ra), len(rb)
    while i < na or j < nb:
        ta, tb = wa[i] if i < na else 9, wb[j] if j < nb else 9; a, b = ra[i % na], rb[j % nb]
        if ta <= tb: F.append((a, ra[(i+1) % na], b)); i += 1
        else: F.append((a, rb[(j+1) % nb], b)); j += 1
    F = np.array(F); p = m.P[F]; n = np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0]); c = (m.P[A].mean(0)+m.P[B].mean(0))/2; o = p.mean(1)-c; o -= np.outer(o@ax, ax)
    if (n*o).sum() < 0: F = F[:, ::-1]
    m.F = np.concatenate([m.F, F]); m.C = np.concatenate([m.C, np.zeros((len(F), 3, 2), F32)]); m.lid = np.concatenate([m.lid, np.full(len(F), lid, np.int16)])
def lathe(prof, seg):
    """a body turned on a lathe about the x axis. prof: (place on the axis, radius, segments or None) from one end to the other; radius 0 is a point in the middle. Returns points and faces, facing outward"""
    P, F, R = [], [], []
    for q in prof:
        h, r = q[:2]; n = 1 if r == 0 else (q[2] if len(q) > 2 and q[2] else seg); a = np.arange(n)*2*np.pi/n; R.append((len(P), n)); P += [(h, r*math.cos(t), r*math.sin(t)) for t in a]
    for (o, n), (p, k) in zip(R[:-1], R[1:]):
        if n == 1: F += [(o, p+i, p+(i+1) % k) for i in range(k)]; continue
        if k == 1: F += [(p, o+(i+1) % n, o+i) for i in range(n)]; continue
        i = j = 0
        while i < n or j < k:          # rings may have different numbers of segments
            if j >= k or i < n and (i+1)*k <= (j+1)*n: F.append((o+i % n, p+j % k, o+(i+1) % n)); i += 1
            else: F.append((o+i % n, p+j % k, p+(j+1) % k)); j += 1
    P, F = np.array(P, float), np.array(F); p = P[F]; v = np.einsum('ij,ij->i', p[:, 0], np.cross(p[:, 1], p[:, 2])).sum(); return P, F if v > 0 else F[:, ::-1]
def facets(V, F, sharp=48., N=None):
    """splits the points where faces meet at more than so many degrees, so that a beam has clean edges; each point's direction follows its larger faces. Returns points, faces, directions, and which old point each one was"""
    V, F = np.asarray(V, float), np.asarray(F, np.int64); f = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); n = unit(f); m = len(F); e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); fi = np.tile(np.arange(m), 3); ca, cb = np.concatenate([np.arange(m)*3+k for k in (0, 1, 2)]), np.concatenate([np.arange(m)*3+k for k in (1, 2, 0)]); k = np.sort(e, 1); k = k[:, 0]*(1 << 32)+k[:, 1]; o = np.argsort(k, kind='stable'); i, j = o[:-1], o[1:]; q = (k[i] == k[j]) & ((n[fi[i]]*n[fi[j]]).sum(1) > math.cos(math.radians(sharp))); i, j = i[q], j[q]; flip = e[i, 0] != e[j, 0]
    a = np.concatenate([ca[i], cb[i]]); b = np.concatenate([np.where(flip, cb[j], ca[j]), np.where(flip, ca[j], cb[j])]); _, g = connected_components(coo_matrix((np.ones(len(a), np.int8), (a, b)), shape=(3*m,)*2), directed=False); u, first, inv = np.unique(g, return_index=True, return_inverse=True); src = F.ravel()[first]; F2 = inv.reshape(-1, 3); p = V[F]; ang = np.stack([np.arccos(np.clip((unit(p[:, (c+1) % 3]-p[:, c])*unit(p[:, (c+2) % 3]-p[:, c])).sum(1), -1, 1)) for c in range(3)], 1); w = (f[:, None]*ang[..., None]).reshape(-1, 3); N2 = unit(np.stack([np.bincount(inv.ravel(), w[:, c], len(u)) for c in range(3)], 1)); return V[src], F2, N2, src
def node(mode, targets, *arrays):
    fn = f'{_P.TMP}/engine_{os.getpid()}'; h = dict(mode=mode, targets=[int(t) for t in targets], parts=[]); o = 0
    with open(fn+'.bin', 'wb') as f:
        for a in arrays: b = np.ascontiguousarray(a).tobytes(); h['parts'].append([str(a.dtype), o, a.size]); f.write(b); o += len(b)
    json.dump(h, open(fn+'.json', 'w')); r = subprocess.run(['node', _P.ART+'/simplify.mjs', fn], capture_output=True, text=True, env={**os.environ, 'WARTABLE_TOOLS': os.environ.get('WARTABLE_TOOLS', os.path.abspath(_P.SITE+'/../wartable-tools'))})
    if r.returncode: raise RuntimeError(r.stderr[-1500:])
    out = [np.fromfile(f'{fn}.{i}.out', np.uint32) for i in range(len(json.loads(r.stdout.strip().splitlines()[-1])))]; [os.remove(fn+e) for e in ['.bin', '.json']+[f'.{i}.out' for i in range(len(out))]]; return out
def reduce(m, tris, soft=2):
    """the sculpt with few triangles. The points that are left stay where they were"""
    F = node('near', [tris], m.P.astype(F32), m.normals(soft).astype(F32), m.F.astype(np.uint32).ravel())[0].reshape(-1, 3).astype(np.int64); u, inv = np.unique(F, return_inverse=True); return m.P[u], inv.reshape(-1, 3)
def wheel(P, c, d, band, rounds=6, bins=90):
    """how a sculpted wheel really stands: the direction from its flat outer rim (between the two radii `band`), the middle from the tyre. P: its points, c, d: a guess for the middle and for the direction that points outward. Returns middle, direction, mean radius, unevenness"""
    from scipy.optimize import least_squares
    c, d = np.asarray(c, float), unit(np.asarray(d, float))
    for _ in range(rounds):
        a, b = across(d); q = P-c; h = q@d; u, v = q@a, q@b; r = np.hypot(u, v); s = ((np.arctan2(v, u)/(2*np.pi)+.5)*bins).astype(int) % bins; k = (r > band[0]) & (r < band[1]); top = np.full(bins, -9.); np.maximum.at(top, s[k], h[k]); near = k & (h > top[s]-.004); Q = P[near]; h2 = h[near]; med = np.array([np.median(h2[s[near] == i]) if (s[near] == i).any() else np.nan for i in range(bins)]); w = np.abs(h2-med[s[near]]) < .0015; m, n = flat(Q[w]); n = n*np.sign(n@d); d = unit(n)
        a, b = across(d); q = P-c; u, v = q@a, q@b; r = np.hypot(u, v); s = ((np.arctan2(v, u)/(2*np.pi)+.5)*bins).astype(int) % bins; rim = np.zeros(bins); np.maximum.at(rim, s, r); k = r > rim[s]-.0035; f = least_squares(lambda x: np.hypot(u[k]-x[0], v[k]-x[1])-x[2], [0, 0, np.median(r[k])], loss='soft_l1', f_scale=.002).x; c = c+f[0]*a+f[1]*b
    return c, d, float(f[2]), float(np.std(rim))
def profile(m, c, d, radii, heights, n=96):
    """the outline of a wheel or a bowl all round: the outer and inner face at each radius, the radius at each height, as medians over n directions. Shoots rays"""
    from embreex import rtcore_scene; from embreex.mesh_construction import TriangleMesh
    a, b = across(d); sc = rtcore_scene.EmbreeScene(); TriangleMesh(sc, m.P[m.F].astype(F32)); t = np.arange(n)*2*np.pi/n; e = np.cos(t)[:, None]*a+np.sin(t)[:, None]*b; far = 1.
    def shoot(o, w): h = sc.run(o.astype(F32), np.broadcast_to(w, o.shape).astype(F32).copy(), output=1); return np.where(h['primID'] >= 0, h['tfar'], np.nan)
    out = np.array([far-shoot(c+r*e+far*d, -d) for r in radii]); inn = np.array([shoot(c+r*e-far*d, d)-far for r in radii]); rad = np.array([far-shoot(c+h*d+far*e, -e) for h in heights]); return out, inn, rad
# ---------------------------------------------------------------- colour
def _lab(c): import cv2; return cv2.cvtColor(np.clip(np.asarray(c, F32), 0, 1).reshape(1, -1, 3), cv2.COLOR_RGB2LAB).reshape(-1, 3)
def _rgb(l): import cv2; return np.clip(cv2.cvtColor(np.asarray(l, F32).reshape(1, -1, 3), cv2.COLOR_LAB2RGB).reshape(-1, 3), 0, 1)
hexlab = lambda h: _lab(np.array([[int(h[i:i+2], 16)/255 for i in (1, 3, 5)]]))[0]
def noise(p, seed=1):
    """noise in space, 0 to 1, without seams. p: places divided by the size of a grain"""
    p = np.asarray(p, float); i = np.floor(p).astype(np.int64); f = p-i; f = f*f*(3-2*f); r = np.zeros(len(p))
    for k in range(8): d = np.array([k & 1, k >> 1 & 1, k >> 2 & 1]); q = i+d; h = (q[:, 0]*374761393+q[:, 1]*668265263+q[:, 2]*2147483647+seed*1274126177) & 0xffffffff; h = ((h ^ (h >> 13))*1274126177) & 0xffffffff; h = (h ^ (h >> 16)) & 0xffff; r += h/65535.*np.prod(np.where(d == 1, f, 1-f), 1)
    return r
class Paint:
    """what a recipe's paint function gets for one part. For every texel: P its place at rest, S its place in the part's own measure (a wheel: along the axle, across), N and D which way the surface and the sculpt under it face, l0 a0 b0 the old colour in Lab with c0 strength and h0 hue,
    ao how open it lies (0 to 1), edge how much of a ridge (above 0) or a hollow (below 0) it is, lid. L, a, b, shine (0 to 1) and glow (0 to 1) are what comes out"""
    def __init__(s, **k): s.__dict__.update(k); s.L, s.a, s.b = s.l0.copy(), s.a0.copy(), s.b0.copy(); s.c0 = np.hypot(s.a0, s.b0); s.h0 = np.degrees(np.arctan2(s.b0, s.a0)) % 360; s.shine = np.zeros(len(s.L), F32); s.glow = np.zeros(len(s.L), F32)
    def like(s, h=None, c=None, l=None, soft=(9, 6, 5)):
        """how much a texel is like this, by hue, strength of colour and brightness of the old picture"""
        m = np.ones(len(s.L))
        if h: mid, w = (h[0]+h[1])/2, (h[1]-h[0])/2; m *= step(np.abs((s.h0-mid+180) % 360-180), w+soft[0], w)
        if c: m *= step(s.c0, c[0]-soft[1], c[0])*step(s.c0, c[1]+soft[1], c[1])
        if l: m *= step(s.l0, l[0]-soft[2], l[0])*step(s.l0, l[1]+soft[2], l[1])
        return m
    def even(s, size=.09, k=.75, m=None, many=9000):
        """takes the broad light and shade out of the old picture, which was lit from one side, and leaves the drawing: grain, cracks, knots. size: what is broader than this (in metres) counts as light. m: only among these"""
        w = np.ones(len(s.l0), bool) if m is None else np.asarray(m, float) > .5; ix = np.nonzero(w)[0]
        if len(ix) < 200: return
        rng = np.random.default_rng(2); j = ix[rng.permutation(len(ix))[:many]]; Q = np.concatenate([s.P, s.N*size*1.4], 1); T = cKDTree(Q[j]); d, n = T.query(Q[j], k=min(90, len(j)), distance_upper_bound=size*2.2, workers=2); W = np.where(np.isfinite(d), np.exp(-(d/size)**2), 0); l = np.append(np.log(np.maximum(s.l0[j], 1.5)), 0); lo = (l[n]*W).sum(1)/W.sum(1); lo = np.append(lo, 0); d, n = T.query(Q[ix], k=6, workers=2); W = 1/np.maximum(d, 1e-4)**2; b = (lo[n]*W).sum(1)/W.sum(1); mid = np.median(lo[:-1]); s.l0 = s.l0.copy(); s.l0[ix] = np.exp(np.log(np.maximum(s.l0[ix], 1.))-(b-mid)*k)
    def soft(s, m, size=.01):
        """a mask made calm: every place asks its neighbours within `size` metres"""
        rng = np.random.default_rng(3); j = rng.permutation(len(s.P))[:min(len(s.P), 60000)]; T = cKDTree(s.P[j]); d, n = T.query(s.P, k=min(10, len(j)), distance_upper_bound=size*2, workers=2); W = np.where(np.isfinite(d), np.exp(-(d/size)**2), 0); v = np.append(np.asarray(m, float)[j], 0); q = W.sum(1); return np.where(q > 0, (v[n]*W).sum(1)/np.maximum(q, 1e-9), np.asarray(m, float))
    def material(s, m, cols, keep=.2, span=1., mix=1., flat=0., low=4, high=96):
        """gives a part the dark, middle and light tone of a material. The drawing of the old picture stays, only its steps are new. keep: how much of the old differences of colour stays; flat: how far the old light and shade is taken out"""
        m = np.asarray(m, float); w = m > .5
        if w.sum() < 30: return
        l = s.l0*(1-flat)+np.median(s.l0[w])*flat; p = np.percentile(l[w], (low, 50, high)); p[0] = min(p[0], p[1]-12); p[2] = max(p[2], p[1]+16); c = np.array([hexlab(h) for h in cols]); t = c[1, 0]+(c[:, 0]-c[1, 0])*span; q = np.interp(l, (0, p[0], p[1], p[2], 100), (max(t[0]-4, 3), t[0], t[1], t[2], min(t[2]+6, 90))); o = np.argsort(c[:, 0]); a = np.interp(q, c[o, 0], c[o, 1])+(s.a0-np.median(s.a0[w]))*keep; b = np.interp(q, c[o, 0], c[o, 2])+(s.b0-np.median(s.b0[w]))*keep; k = m*mix; s.L, s.a, s.b = s.L*(1-k)+q*k, s.a*(1-k)+a*k, s.b*(1-k)+b*k
    def calm(s, size=.03, keep=.3, m=None, many=16000):
        """quiet paint: of everything in the old picture that is smaller than `size` metres only the share `keep` stays. Broad changes stay as they are"""
        w = np.ones(len(s.l0), bool) if m is None else np.asarray(m, float) > .5; ix = np.nonzero(w)[0]
        if len(ix) < 200: return
        rng = np.random.default_rng(4); j = ix[rng.permutation(len(ix))[:many]]; Q = np.concatenate([s.P, s.N*size*1.2], 1); T = cKDTree(Q[j]); o = np.stack([s.l0, s.a0, s.b0], 1); d, n = T.query(Q[j], k=min(80, len(j)), distance_upper_bound=size*2.4, workers=2); W = np.where(np.isfinite(d), np.exp(-(d/size)**2), 0); lo = (np.append(o[j], np.zeros((1, 3)), 0)[n]*W[..., None]).sum(1)/W.sum(1)[:, None]; d, n = T.query(Q[ix], k=6, workers=2); W = 1/np.maximum(d, 1e-4)**1.5; b = (lo[n]*W[..., None]).sum(1)/W.sum(1)[:, None]; o[ix] = b+(o[ix]-b)*keep; s.l0, s.a0, s.b0 = o.T
    def body(s, m, cols, gain=.8, keep=.3, mix=1., at=None):
        """one material, painted as the sculpt was: its broad changes of light and dark stay (times `gain`), only quieter and in the material's own tones, dark, middle and light. No steps, no borders. keep: how much of the old differences of colour stays; at: the L of the old picture that becomes the middle tone"""
        m = np.asarray(m, float); w = m > .5
        if w.sum() < 30: return
        c = np.array([hexlab(h) for h in cols]); x = (s.l0-(np.median(s.l0[w]) if at is None else at))*gain; up, dn = c[2, 0]-c[1, 0], c[1, 0]-c[0, 0]; q = c[1, 0]+np.where(x > 0, up*np.tanh(x/up), dn*np.tanh(x/dn)); a = np.interp(q, c[:, 0], c[:, 1])+(s.a0-np.median(s.a0[w]))*keep; b = np.interp(q, c[:, 0], c[:, 2])+(s.b0-np.median(s.b0[w]))*keep; k = m*mix; s.L, s.a, s.b = s.L*(1-k)+q*k, s.a*(1-k)+a*k, s.b*(1-k)+b*k
    def cover(s, m, col, mix=1.):
        """lays one colour over it"""
        c = hexlab(col) if isinstance(col, str) else col; k = np.asarray(m, float)*mix; s.L, s.a, s.b = s.L*(1-k)+c[0]*k, s.a*(1-k)+c[1]*k, s.b*(1-k)+c[2]*k
    def add(s, m, L=0., a=0., b=0.): m = np.asarray(m, float); s.L, s.a, s.b = s.L+m*L, s.a+m*a, s.b+m*b
    def light(s, m=1., hollow=14., edge=12., relief=10., cool=5., top=.5):
        """paints the light and shade of the sculpt into the picture, as there are no other maps: what lies deep or hidden darker and a little cooler, worn upper edges lighter, and what faces more to the sky than the surface it sits on"""
        m = np.asarray(m, float)*np.ones(len(s.L)); o = 1-np.clip(s.ao, 0, 1); d = hollow*(o**1.2)+hollow*.55*np.clip(-s.edge, 0, 1); up = np.clip(s.N[:, 1]*.5+.5, 0, 1); e = edge*np.clip(s.edge, 0, 1)*(1-top+top*up); r = relief*np.clip(s.D[:, 1]-s.N[:, 1], -1, 1); k = np.clip(s.L/40, .35, 1.2); s.L = s.L+m*(e+(r-d)*k); s.b = s.b-m*cool*np.clip(d/18, 0, 1)
    def wear(s, m, amp=4., size=(.06, .06, .06), seed=1): m = np.asarray(m, float); q = s.S/np.array(size); s.L = s.L+m*amp*((noise(q, seed)-.5)*1.4+(noise(q*2.7+5, seed+1)-.5)*.8)
# ---------------------------------------------------------------- looking places up on the sculpt
class Rays:
    def __init__(s, P, F): from embreex import rtcore_scene; from embreex.mesh_construction import TriangleMesh; s.sc = rtcore_scene.EmbreeScene(); s.n = len(F); TriangleMesh(s.sc, np.asarray(P, F32)[F])
    def __call__(s, o, d): return s.sc.run(np.ascontiguousarray(o, F32), np.ascontiguousarray(d, F32), output=1)
    def far(s, o, d): h = s(o, d); return np.where(h['primID'] >= 0, h['tfar'], 1e3)
def lookup(m, R, D, P, N, reach, tree):
    """for places P on the reduced surface, facing N: the face of the sculpt they stand for and where on it. First straight out and in, and where that finds nothing, the nearest point that faces the same way"""
    n = len(P); face = np.full(n, -1, np.int64); best = np.full(n, reach); w = np.zeros((n, 3), F32); fn = unit(m.fnormals())
    for sg in (1., -1.):
        h = R(P-N*sg*4e-4, N*sg); f = h['primID']; ok = (f >= 0) & (h['tfar'] < best); ok[ok] = (fn[f[ok]]*N[ok]).sum(1) > .15; face[ok] = f[ok]; best[ok] = h['tfar'][ok]; w[ok] = np.stack([1-h['u'][ok]-h['v'][ok], h['u'][ok], h['v'][ok]], 1)
    x = np.nonzero(face < 0)[0]
    if len(x):
        j = tree[0].query(np.concatenate([P[x], N[x]*.012], 1), workers=2)[1]; f = tree[1][j]; face[x] = f; w[x] = (m.F[f] == j[:, None])
    return face, w, len(x)/max(n, 1)
def sample(T, uv):
    """the picture at uv (0 to 1, repeating), smoothly"""
    h, w = T.shape[:2]; x, y = uv[:, 0] % 1*w-.5, uv[:, 1] % 1*h-.5; x0, y0 = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64); fx, fy = (x-x0)[:, None].astype(F32), (y-y0)[:, None].astype(F32); g = lambda a, b: T[np.clip(b, 0, h-1), np.clip(a, 0, w-1)].astype(F32); return ((g(x0, y0)*(1-fx)+g(x0+1, y0)*fx)*(1-fy)+(g(x0, y0+1)*(1-fx)+g(x0+1, y0+1)*fx)*fy)/255.
def edges(m, sizes=(.006, .018)):
    """how much each point of the sculpt is a ridge (up to 1) or a hollow (down to -1), at two sizes in metres"""
    L = m.links(); dg = 1/np.maximum(np.asarray(L.sum(1)).ravel(), 1)[:, None]; N = m.normals(); e = float(np.median(np.linalg.norm(m.P[m.F[::7, 0]]-m.P[m.F[::7, 1]], axis=1))); out = 0
    for s, k in zip(sizes, (.55, .45)):
        V = m.P.copy()
        for _ in range(int(np.clip((s/e)**2*1.2, 3, 70))): V = .4*V+.6*dg*(L@V)
        out = out+k*np.clip(((m.P-V)*N).sum(1)/(s*.20), -1, 1)
    return out.astype(F32)
def open_(o, N, scenes, rays=40, most=.55, seed=5, up=.35):
    """how open places lie: 1 nothing near, 0 shut in. scenes: list of (Rays, how much it counts)"""
    rng = np.random.default_rng(seed); tot = np.zeros(len(o), F32); W = 0.
    for _ in range(rays):
        z = unit(rng.normal(size=(len(o), 3))); d = unit(N+z*.985); keep = np.ones(len(o), F32)
        for R, k in scenes: t = R.far(o, d); keep *= 1-k*(1-step(t, most*.1, most))
        w = 1-up+up*(d[:, 1]*.5+.5)*2; tot += keep*w; W = W+w
    return tot/W
def raster(F, uv, size, tri, who, me):
    """notes for every texel of the picture which triangle covers it. tri, who: size x size, filled in place. Returns the shares of the corners"""
    bc = np.zeros((size, size, 3), F32); T = uv[F]*size-.5
    for i, t in enumerate(T):
        x0, y0 = np.maximum(np.floor(t.min(0)).astype(int), 0); x1, y1 = np.minimum(np.ceil(t.max(0)).astype(int), size-1); d = (t[1, 1]-t[2, 1])*(t[0, 0]-t[2, 0])+(t[2, 0]-t[1, 0])*(t[0, 1]-t[2, 1])
        if x1 < x0 or y1 < y0 or abs(d) < 1e-9: continue
        yy, xx = np.mgrid[y0:y1+1, x0:x1+1]; a = ((t[1, 1]-t[2, 1])*(xx-t[2, 0])+(t[2, 0]-t[1, 0])*(yy-t[2, 1]))/d; b = ((t[2, 1]-t[0, 1])*(xx-t[2, 0])+(t[0, 0]-t[2, 0])*(yy-t[2, 1]))/d; c = 1-a-b; lo = np.minimum(np.minimum(a, b), c); s = np.s_[y0:y1+1, x0:x1+1]; ok = (lo >= -.9/max(1., math.sqrt(abs(d)))) & ((tri[s] < 0) | (lo >= 0)); w = np.clip(np.stack([a, b, c], -1), 0, 1); w /= w.sum(-1, keepdims=True); tri[s][ok] = i; who[s][ok] = me; bc[s][ok] = w[ok]
    return bc
# ---------------------------------------------------------------- the machine
QUICK = os.environ.get('QUICK') == '1'
class Rig:
    """bones, the parts that hang on them, motions, and at the end the finished model"""
    def __init__(s, name): s.name = name; s.bones = []; s.parts = []; s.clips = {}
    def bone(s, name, par, at): s.bones.append((name, par, np.asarray(at, float))); return s
    def ix(s, n): return [b[0] for b in s.bones].index(n)
    def part(s, name, m, bone=None, tris=(1000, 400, 100), low=None, dens=1., paint=None, places=None, sharp=48., twin=None, reach=.03, around=1., lids=None, most=.55, frame=None, soft=None, far=None):
        """name; m: its sculpt; bone or places=[(bone, 3 x 3, shift), ...] when the same piece stands at several places; tris: triangles near, middle, far (for one place); low: points and faces made by hand instead of a reduced sculpt; dens: how much finer than the rest its picture is;
        twin(V, F, N, U): a second piece that wears the same paint (the inner side of a wheel); around: how much the other parts keep the light away from it; lids: {number: function that says where on the sculpt the lid takes its colours from}; frame: function from place to the part's own measure; soft=(bone, fn(places at rest) -> 0 to 1): how far each point follows a second bone, as a rope does between what turns and what stands still; far: points and faces of the far version made by hand: a wheel cut down to thirty triangles is a crumpled lump, one with ten corners is a wheel"""
        s.parts.append(dict(name=name, m=m, places=places or [(bone, np.eye(3), np.zeros(3))], tris=tris, low=low, dens=dens, paint=paint, sharp=sharp, twin=twin, reach=reach, around=around, lids=lids or {}, most=most, soft=soft, far=far, frame=frame or (lambda P: P))); return s
    def motion(s, name, T, fn, loop=False, hit=0., speed=0.):
        """fn(phase 0 to 1, seconds) -> ({bone: (yaw, pitch, roll) in degrees, or a 3 x 3 turn}, (x, y, z) of the whole figure in metres). Turns are relative to the bone before, all axes those of the figure at rest"""
        n = round(T*30)+1; L = np.zeros((n, len(s.bones), 4), F32); L[..., 3] = 1; h = np.zeros((n, 3), F32)
        for k in range(n):
            pose, h[k] = fn(k/(n-1), k/(n-1)*T)
            for b, v in pose.items(): L[k, s.ix(b)] = quat(v if np.ndim(v) == 2 else ypr(*v))
        for k in range(1, n): f = (L[k]*L[k-1]).sum(1) < 0; L[k][f] *= -1
        s.clips[name] = (L, h, dict(loop=int(loop), hit=hit, speed=speed)); return s
    def lows(s):
        """the near shape of every part that was not made by hand, cut from its sculpt"""
        for p in s.parts:
            if not p['low']: p['low'] = kept(f"{s.name}_{p['name']}_low", lambda: reduce(p['m'], p['tris'][0]), f"{p['tris'][0]} {len(p['m'].F)} {p['m'].P.sum():.6f} {p['m'].P.std():.7f}")
        return s
    def finish(s, size=1024, meta=None, out=None):
        """everything: lay out and look up (kept in a file, so that new paint or new motions take only seconds), paint, levels, save"""
        import cv2, hashlib; s.lows()
        h = hashlib.md5(repr([size, QUICK, open(os.path.abspath(__file__), encoding='utf8').read().split('# ---- '+'bake')[1]]).encode())
        for p in s.parts: [h.update(np.ascontiguousarray(a).tobytes()) for a in (*p['low'], np.array([p['dens'], p['sharp'], p['reach'], p['around'], p['most']]), np.concatenate([np.r_[np.ravel(R), t] for _, R, t in p['places']]))]
        fn = f'{_P.TMP}/{s.name}_bake_{h.hexdigest()[:10]}.pkl'
        if os.path.exists(fn): say('from before:', os.path.basename(fn)); B = pickle.load(open(fn, 'rb'))
        else: B = s.bake(size); pickle.dump(B, open(fn, 'wb'), 4)
        img = np.zeros((size, size, 4), F32); full = np.zeros((size, size), bool); own = np.zeros((size, size), np.int8)
        for p, q in zip(s.parts, B):
            p.update({k: q[k] for k in ('V', 'N', 'U', 'F', 'ao')}); x = q['x']; Z = Paint(P=x['P'].astype(float), S=p['frame'](x['P'].astype(float)), N=x['N'].astype(float), D=x['D'].astype(float), l0=x['lab'][:, 0].astype(float), a0=x['lab'][:, 1].astype(float), b0=x['lab'][:, 2].astype(float), ao=x['ao'].astype(float), edge=x['edge'].astype(float), lid=x['lid'], name=p['name']); (p['paint'] or (lambda z: z.light()))(Z); y, c = x['y'], x['x']; img[y, c, :3] = _rgb(np.stack([np.clip(Z.L, 6, 84), Z.a, Z.b], 1)); gl = np.clip(Z.glow, 0, 1); img[y, c, 3] = np.where(gl > .03, .5+.5*gl, np.clip(Z.shine, 0, 1)*.494); full[y, c] = True; own[y, c] = s.parts.index(p); say(p['name'], 'painted: L', np.percentile(Z.L, (3, 25, 50, 75, 97)).round(0).astype(int).tolist(), 'colour', round(float(np.median(np.hypot(Z.a, Z.b)))))
        _, lab = cv2.distanceTransformWithLabels(np.uint8(~full), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); at = np.zeros(lab.max()+1, int); zy, zx = np.nonzero(full); at[lab[zy, zx]] = zy*size+zx; img = img.reshape(-1, 4)[at[lab.ravel()]].reshape(size, size, 4); s.tex = np.uint8(np.clip(img*255+.5, 0, 255)); s.own = own.ravel()[at[lab.ravel()]].reshape(size, size); return s.gather(meta, out)
    # ---- bake
    def bake(s, size):
        import xatlas, gc; sub = 1 if QUICK else 2; big = size*sub; B = []
        for p in s.parts: V, F = p['low']; n0 = len(F); V, F, N, _ = facets(V, F, p['sharp']); p['near'] = (V, F, N); say(p['name'], 'sculpt', len(p['m'].F), 'near', n0, 'points', len(V))
        a = xatlas.Atlas(); [a.add_mesh((p['near'][0]*p['dens']).astype(F32), p['near'][1].astype(np.uint32), p['near'][2].astype(F32)) for p in s.parts]; c = xatlas.ChartOptions(); c.max_iterations = 3; c.normal_deviation_weight = .8; c.roundness_weight = .02; c.straightness_weight = 2.; c.max_cost = 8.; k = xatlas.PackOptions(); k.padding = 4; k.resolution = size; k.bilinear = True; k.bruteForce = not QUICK; k.rotate_charts = True; a.generate(c, k); say('picture: charts', a.chart_count, 'pages', a.atlas_count, 'filled', round(float(a.utilization), 2), a.width, a.height); assert a.atlas_count == 1, 'more than one page'
        tri = np.full((big, big), -1, np.int32); who = np.full((big, big), -1, np.int8); low = []; bcs = []
        for i, p in enumerate(s.parts): vm, I, uv = a[i]; V, F, N = p['near']; q = dict(V=V[vm], N=N[vm], F=I.astype(np.int64), U=np.asarray(uv, float)); B.append(q); bcs.append(raster(q['F'], q['U'], big, tri, who, i)); [low.append((p['name'], V@R.T+t, F)) for _, R, t in p['places']]
        for i, p in enumerate(s.parts):
            q = B[i]; m, F = p['m'], q['F']; ys, xs = np.nonzero(who == i); t, w = tri[ys, xs], bcs[i][ys, xs]; bcs[i] = None; at = lambda x: np.einsum('nk...,nk->n...', x[F[t]], w); P, N = at(q['V']), unit(at(q['N'])); R = Rays(m.P, m.F); D, E = m.normals(1).astype(F32), edges(m); one = np.zeros(len(m.P), np.int64); one[m.F.ravel()] = np.repeat(np.arange(len(m.F)), 3); real = np.zeros(len(m.P), bool); real[m.F[m.lid == 0].ravel()] = True; f, b, miss = [], [], 0.; tree = (cKDTree(np.concatenate([m.P, D*.012], 1).astype(F32)), one)
            for o in range(0, len(P), 200000): f_, b_, k_ = lookup(m, R, D, P[o:o+200000], N[o:o+200000], p['reach'], tree); f.append(f_); b.append(b_); miss += k_*len(f_)/len(P)
            del tree; f, b = np.concatenate(f), np.concatenate(b); lid = m.lid[f]; col = sample(m.T, np.einsum('nki,nk->ni', m.C[f], b)); mix = lambda x: np.einsum('nk...,nk->n...', x[m.F[f]], b); d, e, Q = unit(mix(D)), mix(E), mix(m.P); C = None
            for l in np.unique(lid[lid > 0]):          # a lid takes the colours of another place on the sculpt
                k = np.nonzero(lid == l)[0]; g = p['lids'].get(int(l))
                if g: C = m.colour() if C is None else C; j = np.nonzero(real)[0]; j = j[cKDTree(m.P[j]).query(g(P[k]), workers=2)[1]]; col[k] = C[j]; e[k] = E[j]
                else: col[k] = .3
            u, inv, n = np.unique((ys//sub)*size+xs//sub, return_inverse=True, return_counts=True); g = lambda x: np.stack([np.bincount(inv, x[:, c], len(u)) for c in range(x.shape[1])], 1)/n[:, None] if x.ndim == 2 else np.bincount(inv, x, len(u))/n          # from the fine grid onto the picture
            P, N, d, e, Q = g(P), unit(g(N)), unit(g(d)), g(e), g(Q); col = g(col**2.2)**(1/2.2); k = np.zeros(len(u), np.int16); np.maximum.at(k, inv, lid); lid = np.where(g((lid > 0).astype(float)) > .5, k, 0); y, x = np.divmod(u, size); some = np.nonzero((y % 2 == 0) & (x % 2 == 0))[0] if len(u) > 4000 else np.arange(len(u)); others = [(V, F2) for nm, V, F2 in low if nm != p['name']]; sc = [(R, 1.)]
            if p['around'] and others and len(p['places']) == 1: o = np.cumsum([0]+[len(V) for V, _ in others]); sc.append((Rays(np.concatenate([V for V, _ in others]), np.concatenate([F2+k for (_, F2), k in zip(others, o)])), p['around']))
            ao = open_(Q[some]+d[some]*.003, d[some], sc, 12 if QUICK else 44, p['most']); j = cKDTree(np.concatenate([P[some], N[some]*.03], 1)).query(np.concatenate([P, N*.03], 1), k=4, workers=2); wt = 1/np.maximum(j[0], 1e-4)**1.5; ao = (ao[j[1]]*wt).sum(1)/wt.sum(1); q['ao'] = open_(q['V']+q['N']*.006, q['N'], sc, 24 if QUICK else 72, p['most']).astype(F32); q['x'] = dict(y=y.astype(np.int16), x=x.astype(np.int16), P=P.astype(F32), N=N.astype(F32), D=d.astype(F32), lab=_lab(col).astype(F32), ao=ao.astype(F32), edge=e.astype(F32), lid=lid.astype(np.int8)); del R, sc, D, E, one, real, P, N, d, e, col; gc.collect(); say(p['name'], len(u), 'texels,', f'{miss*100:.1f}% looked up by nearness, open', np.percentile(ao, (5, 50, 95)).round(2).tolist())
        return B
    # ---- bake
    def gather(s, meta=None, out=None):
        """levels, copies, bones: everything the packer wants"""
        import far as _f; names = [b[0] for b in s.bones]; par = [-1 if b[1] is None else names.index(b[1]) for b in s.bones]; J = np.array([b[2] for b in s.bones], F32); K = {k: [] for k in ('V', 'N', 'U', 'ao', 'bi', 'who', 'b2', 'w2')}; L = [[], [], []]; o = 0
        for i, p in enumerate(s.parts):
            V, N, U, ao, F = p['V'], p['N'], p['U'], p['ao'], p['F']
            if p['twin']: V2, F2, N2, U2, a2 = p['twin'](V, F, N, U, ao); F = np.concatenate([F, F2+len(V)]); V, N, U, ao = np.concatenate([V, V2]), np.concatenate([N, N2]), np.concatenate([U, U2]), np.concatenate([ao, a2])
            lods = [F.astype(np.uint32).ravel()]+[q for q in node('lods', [len(F), *p['tris'][1:]], V.astype(F32), np.concatenate([N*.5, U*2.], 1).astype(F32), F.astype(np.uint32).ravel())[1:]]; r = dict(name=p['name'], V=V.astype(F32), N=N.astype(F32), U=U.astype(F32), ao=ao.astype(F32), who=np.full(len(V), i, np.uint8), tex=np.where((s.own == i)[..., None], s.tex, np.uint8([255, 0, 255, 0])), lods=lods)          # what belongs to other parts is magenta here, so that no far triangle is laid across it
            for l in (1, 2):
                if not p['tris'][l]: r['lods'][l] = np.zeros(0, np.uint32)          # not there at all
            if p['far']:          # its colours come from what the near version shows in the same place
                V3, F3, N3, _ = facets(*p['far'], 80.); j = cKDTree(np.concatenate([V, N*.05], 1)).query(np.concatenate([V3, N3*.05], 1))[1]; k0 = len(V); [r.__setitem__(k, np.concatenate([r[k], x]).astype(r[k].dtype)) for k, x in (('V', V3), ('N', N3), ('U', U[j]), ('ao', ao[j]), ('who', np.full(len(V3), i)))]; r['lods'][2] = (F3+k0).astype(np.uint32).ravel(); r = _f.relay(r, np.ones(len(F3), bool), say=lambda *a: None)
                use, inv = np.unique(np.concatenate(r['lods']), return_inverse=True); cuts = np.cumsum([len(l) for l in r['lods']])[:-1]; r['lods'] = [l.astype(np.uint32) for l in np.split(inv.ravel(), cuts)]; [r.__setitem__(k, r[k][use]) for k in ('V', 'N', 'U', 'ao', 'who')]
            elif p['tris'][2] >= 12: r = _f.far(r, p['tris'][2], say=lambda *a: None, save=False)
            for b, R, t in p['places']:
                n = len(r['V']); K['V'].append(r['V']@np.asarray(R, F32).T+np.asarray(t, F32)); K['N'].append(r['N']@np.asarray(R, F32).T); K['U'].append(r['U']); K['ao'].append(r['ao']); K['who'].append(r['who']); K['bi'].append(np.full(n, names.index(b), np.uint8)); K['b2'].append(np.full(n, names.index(p['soft'][0]) if p['soft'] else 0, np.uint8)); K['w2'].append(np.asarray(p['soft'][1](K['V'][-1].astype(float)), F32) if p['soft'] else np.zeros(n, F32)); [L[l].append(np.asarray(r['lods'][l], np.int64)+o) for l in range(3)]; o += n
            say(p['name'], 'levels', [len(l)//3 for l in r['lods']], 'x', len(p['places']))
        K = {k: np.concatenate(v) for k, v in K.items()}; n = len(K['V']); w = np.round(K['w2']*32)/32; sw = w > .5; bi = np.zeros((n, 4), np.uint8); bi[:, 0] = np.where(sw, K['b2'], K['bi']); bi[:, 1] = np.where((w > 0) & (w < 1), np.where(sw, K['bi'], K['b2']), 0); bw = np.zeros((n, 4), F32); bw[:, 0] = np.maximum(w, 1-w); bw[:, 1] = 1-bw[:, 0]; L = [np.concatenate(l).astype(np.uint32) for l in L]
        rec = dict(name=s.name, V=K['V'], N=K['N'], U=K['U'], ao=K['ao'], bi=bi, bw=bw, I=L[0].reshape(-1, 3), lods=L, names=names, par=par, J=J, chains=[], size=1., tex=s.tex, meta=meta or {}, clips=s.clips, who=K['who'], parts=[p['name'] for p in s.parts]); fn = out or f'{_P.OUT}/{s.name}.pkl'; pickle.dump(rec, open(fn, 'wb')); say('saved', fn, 'levels', [len(l)//3 for l in L], 'points', n, 'bones', len(names), 'from', rec['V'].min(0).round(3), 'to', rec['V'].max(0).round(3)); return rec
def half(T): import cv2; return cv2.resize(T, (T.shape[1]//2, T.shape[0]//2), interpolation=cv2.INTER_AREA)
def ypr(yaw=0, pitch=0, roll=0):
    y, p, r = map(math.radians, (yaw, pitch, roll)); cy, sy, cp, sp, cr, sr = math.cos(y), math.sin(y), math.cos(p), math.sin(p), math.cos(r), math.sin(r); return np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])@np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])@np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]])
def quat(R): from scipy.spatial.transform import Rotation; return Rotation.from_matrix(np.asarray(R, float)).as_quat()
def key(t, *k):
    """smooth from one value to the next: key(seconds, (0, 0), (.3, 20), (.8, 5))"""
    if t <= k[0][0]: return k[0][1]
    for (a, x), (b, y) in zip(k[:-1], k[1:]):
        if t <= b: q = (t-a)/(b-a); return x+(y-x)*q*q*(3-2*q)
    return k[-1][1]
def ring(t, t0, high, freq, fade):
    """what swings out after a blow at t0: `high` at most, so many swings a second, gone after about 3 x fade"""
    return 0. if t < t0 else high*math.sin(2*math.pi*freq*(t-t0))*math.exp(-(t-t0)/fade)
# ---------------------------------------------------------------- a look at the finished model without a browser
def pose(rec, clip, t):
    """where every point stands t seconds into a clip, by the rules of js/actors.js. Returns points and directions"""
    L, h, o = rec['clips'][clip]; T = (len(L)-1)/30; t = t % T if o['loop'] else min(t, T); k = min(int(t*30), len(L)-2); f = t*30-k; a, b = L[k], L[k+1]; q = unit(a*(1-f)+b*np.where((a*b).sum(1) < 0, -1, 1)[:, None]*f); hip = h[k]*(1-f)+h[k+1]*f
    from scipy.spatial.transform import Rotation; M = Rotation.from_quat(q).as_matrix(); J, par = rec['J'].astype(float), rec['par']; G, p = [], []
    for i in range(len(par)):
        if par[i] < 0: G.append(M[i]); p.append(J[i]+(hip if i == 0 else 0))
        else: G.append(G[par[i]]@M[i]); p.append(p[par[i]]+G[par[i]]@(J[i]-J[par[i]]))
    G, p = np.array(G), np.array(p); V = N = 0
    for c in range(2): i, w = rec['bi'][:, c], rec['bw'][:, c:c+1]; V = V+w*(np.einsum('nij,nj->ni', G[i], rec['V']-J[i])+p[i]); N = N+w*np.einsum('nij,nj->ni', G[i], rec['N'])
    return V, unit(N), (G, p)
