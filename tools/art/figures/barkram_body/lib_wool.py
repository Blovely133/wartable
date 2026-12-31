"""Heavy felted wool by calculation, for beasts whose coat has to be thick, the same on the back as in front, and must not turn into leaves or scales.
A coat is made of mats: long wavy locks, a hand to an arm long, that lie over one another from below upwards like old thatch. Each has a few strands and a ragged end, and all follow one direction that a function gives.
comb: lays the mats over the surface of a distance function. Coat.d: how far each place is from the coat. Coat.read: for paint, how far along its lock a place lies (0 root, 1 end), how far from its middle, and a number for each lock.
The rules for shapes (rods, melt, noise, sculpt ...) are those of grown.py once more: that one loads the whole sculptor's bench and waits for its place at it, and a coat is tried out twenty times."""
import numpy as np
from scipy.spatial import cKDTree
from scipy.interpolate import PchipInterpolator as smooth_
v3 = lambda x, y, z: np.array([x, y, z], float); unit = lambda v: v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def step(v, a, b): t = np.clip((v-a)/(b-a), 0, 1); return t*t*(3-2*t)
def melt(a, b, k): h = np.clip(.5+.5*(a-b)/k, 0, 1); return a*(1-h)+b*h-k*h*(1-h)
def carve(d, hole, k): return -melt(-d, hole, k)
def rods(P, parts, k):
    """how far each place is from a set of rods that melt into each other within k. A rod: from a to b, ra thick at a and rb at b"""
    d = None
    for a, b, ra, rb in parts: a, b = v3(*a), v3(*b); q = P-a; e = b-a; t = np.clip(q@e/(e@e), 0, 1); r = np.linalg.norm(q-t[:, None]*e, axis=1)-(ra+(rb-ra)*t); d = r if d is None else melt(d, r, k)
    return d
def curve(p, r, n=8): p = np.array(p, float); u = np.linspace(0, 1, len(p)); f, g = smooth_(u, p), smooth_(u, r); t = np.linspace(0, 1, n+1); q, w = f(t), g(t); return [(q[i], q[i+1], w[i], w[i+1]) for i in range(n)]
def blob(P, c, r):
    """an egg. Near its surface the distance is right, also for a flat one"""
    q = P-v3(*c); r = v3(*r); a = np.sqrt((q*q/(r*r)).sum(1))+1e-9; return a*(a-1)/np.maximum(np.sqrt((q*q/r**4).sum(1)), 1e-9)
def hash_(*i):
    h = np.zeros(np.shape(i[0]), np.uint64)
    for k, m in zip(i, (0x9E3779B1, 0x85EBCA77, 0xC2B2AE3D, 0x27D4EB2F)): h = (h ^ ((np.asarray(k).astype(np.int64)+100003).astype(np.uint64)*np.uint64(m))) & np.uint64(0xffffffff); h = ((h ^ (h >> np.uint64(15)))*np.uint64(0x2C1B3C6D)) & np.uint64(0xffffffff)
    return ((h ^ (h >> np.uint64(12))) & np.uint64(0xffffff)).astype(float)/0xffffff
def noise(P, f, seed=0):
    """soft hills between -1 and 1, f of them to a metre"""
    q = P*f; i = np.floor(q).astype(int); t = q-i; t = t*t*(3-2*t); out = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): out = out+hash_(i[:, 0]+a, i[:, 1]+b, i[:, 2]+c, seed)*np.where(a, t[:, 0], 1-t[:, 0])*np.where(b, t[:, 1], 1-t[:, 1])*np.where(c, t[:, 2], 1-t[:, 2])
    return out*2-1
def cells(P, f, seed=0):
    """cushions, f to a metre: how far each place is from the middle of its cushion, and how much further from the next one, both in parts of a cushion"""
    q = P*f; i = np.floor(q).astype(int); a = np.full(len(P), 9.); b = a.copy(); who = np.zeros(len(P))
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1): j = i+np.array([dx, dy, dz]); h = lambda s: hash_(j[:, 0], j[:, 1], j[:, 2], seed*7+s); d = np.sqrt((q[:, 0]-j[:, 0]-h(1))**2+(q[:, 1]-j[:, 1]-h(2))**2+(q[:, 2]-j[:, 2]-h(3))**2); n = d < a; b = np.where(n, a, np.minimum(b, d)); who = np.where(n, h(4), who); a = np.minimum(a, d)
    return a, b-a, who
def sculpt(f, lo, hi, cell, block=8, near_=.02, chunk=90):
    """the surface of a distance function, looked at closely only where it is near. Gives points and faces"""
    from skimage.measure import marching_cubes
    lo = np.array(lo, float); n = np.ceil((np.array(hi)-lo)/cell/block).astype(int); g = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), -1).reshape(-1, 3); w = block*cell; d = np.concatenate([f(lo+(q+.5)*w) for q in np.array_split(g, max(1, len(g)//20000))]); vol = np.repeat(np.repeat(np.repeat(np.sign(d).reshape(n), block, 0), block, 1), block, 2).astype(np.float32); near = g[np.abs(d) < w*.5*3**.5+near_]; o = np.stack(np.meshgrid(*[np.arange(block)]*3, indexing='ij'), -1).reshape(-1, 3)
    for q in np.array_split(near, max(1, len(near)//chunk)): i = (q[:, None]*block+o[None]).reshape(-1, 3); vol[i[:, 0], i[:, 1], i[:, 2]] = f(lo+i*cell)
    V, T, _, _ = marching_cubes(vol, 0., spacing=(cell,)*3); V = V.astype(float)+lo; T = T.astype(np.int64); return V, T if np.einsum('ij,ij->', V[T[:, 0]], np.cross(V[T[:, 1]], V[T[:, 2]])) > 0 else T[:, ::-1]
def biggest(V, T, least=.02):
    """without the crumbs that float loose"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    n = len(V); _, l = connected_components(coo_matrix((np.ones(2*len(T)), (T[:, :2].ravel(), T[:, 1:].ravel())), (n, n)), False); c = np.bincount(l); k = c[l] >= c.max()*least; m = np.cumsum(k)-1; return V[k], m[T[k[T[:, 0]]]]
class Way:
    """a bent thing of round section, such as a horn: at() tells for each place how far along it lies (metres), its own axes there and how thick it is"""
    def __init__(s, p, r, n=260, up=(0, 1, 0)):
        p = np.array(p, float); k = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; f, g = smooth_(k, p), smooth_(k, r); u = np.linspace(0, k[-1], n); s.c, s.r = f(u), g(u); s.u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s.c, axis=0), axis=1))]; s.long = s.u[-1]; s.t = unit(np.gradient(s.c, axis=0)); a = np.zeros_like(s.t); v = v3(*up)
        for i in range(n): v = unit(v-s.t[i]*(v@s.t[i])); a[i] = v          # carried along without twisting
        s.a, s.b, s.tree = a, np.cross(s.t, a), cKDTree(s.c)
    def at(s, P):
        _, j = s.tree.query(P, workers=-1); d = P-s.c[j]; e = (d*s.t[j]).sum(1); x, y = (d*s.a[j]).sum(1), (d*s.b[j]).sum(1); return s.u[j]+e, np.hypot(x, y), np.arctan2(y, x), s.r[j], np.where(j == 0, np.minimum(e, 0), np.where(j == len(s.c)-1, np.maximum(e, 0), 0))
# ---------------------------------------------------------------- the coat
def slope(f, P, e=.012):
    """which way a distance function grows"""
    return unit(np.stack([f(P+np.eye(3)[i]*e)-f(P-np.eye(3)[i]*e) for i in range(3)], 1))
def settle(f, P, rounds=3):
    """puts places onto the surface"""
    for _ in range(rounds): P = P-slope(f, P)*np.clip(f(P), -.06, .06)[:, None]
    return P
def sown(V, T, space, seed=0, many=40000):
    """places on a surface, none nearer to another than space(places) says"""
    r = np.random.default_rng(seed); a = V[T]; ar = np.linalg.norm(np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0]), axis=1); f = r.choice(len(T), many, p=ar/ar.sum()); w = r.dirichlet((1, 1, 1), many); P = np.einsum('nk,nki->ni', w, a[f]); s = space(P); g = np.full(many, True); t = cKDTree(P); out = []
    for i in np.argsort(r.random(many)):
        if not g[i] or not np.isfinite(s[i]): continue
        out.append(i); g[t.query_ball_point(P[i], s[i])] = False
    return P[out]
class Coat:
    def __init__(s, A): s.__dict__.update(A); s.tree = cKDTree(s.c)
    def _near(s, P, k):
        _, j = s.tree.query(P, k=k, workers=-1); d = P[:, None]-s.c[j]; along = np.einsum('nki,nki->nk', d, s.t[j]); v = np.einsum('nki,nki->nk', d, s.b[j]); h = np.einsum('nki,nki->nk', d, s.n[j]); g = s.g[j]; q = np.clip(s.s[j]+along/s.L[g], 0, 1.35)
        W = s.W[g]; x = v/W; tuft = .5+.5*np.cos(np.pi*s.ns[g]*x+s.ph[g]+q*s.tw[g]); e = q/(1-s.rag[g]*(1-tuft))                                                      # every strand ends in a place of its own
        full = np.clip(np.clip(e+.10, 0, 1)/.42, 0, 1)**.55*np.clip((1.02-e)/.62, 0, 1)**.72; w = W*np.maximum(full, .02); th = s.H[g]*np.maximum(full, .02)**.8*(1-s.deep+s.deep*1.6*tuft); u = v/w; z = h/th; m = np.sqrt(u*u+z*z)+1e-6; dist = m*(m-1)/np.maximum(np.sqrt((u/w)**2+(z/th)**2), 1e-6)
        over = np.maximum(np.abs(along)-s.gap*.75, 0); dist = np.where(full > .021, np.sqrt(np.maximum(dist, 0)**2+over**2)+np.minimum(dist, 0), 9.); return dist, g, e, x, tuft
    def d(s, P, k=14): return s._near(P, min(k, len(s.c)))[0].min(1)
    def read(s, P, k=14):
        """distance, number of the lock, how far along it, how far across, how much on top of a strand"""
        D, g, e, x, tuft = s._near(P, min(k, len(s.c))); i = D.argmin(1); a = np.arange(len(P)); return D[a, i], g[a, i], np.clip(e[a, i], 0, 1), x[a, i], tuft[a, i]
def comb(f, V, T, way, space, long, wide, thick, seed=0, wave=.16, gap=.045, sink=.35, stand=.55, rag=.34, strands=(2.6, 4.6), deep=.34):
    """f: the skin under the coat, V, T: its surface, roughly. way(places, slope): which way the wool grows. space, long, wide, thick: functions of the places, in metres (wide is half a width).
    wave: how far a lock swings sideways, in parts of its length. sink: how deep the root lies, stand: how high the end stands off, both in parts of its thickness. deep: how deep the furrows between its strands are"""
    r = np.random.default_rng(seed); P0 = settle(f, sown(V, T, space, seed)); n = len(P0); L, W, H = (np.broadcast_to(q(P0) if callable(q) else q, (n,))*k for q, k in ((long, r.uniform(.72, 1.30, n)), (wide, r.uniform(.72, 1.28, n)), (thick, r.uniform(.75, 1.25, n)))); m = int(np.ceil(L.max()/gap))+1; u = np.linspace(0, 1, m); p = P0.copy(); c, t, nn = [], [], []; ph = r.uniform(0, 6.283, n); sw = wave*r.uniform(.35, 1.2, n); turn = r.uniform(.8, 1.5, n)
    for i in range(m):
        N = slope(f, p); g = way(p, N); g = unit(g-N*(g*N).sum(1, keepdims=True)); b = np.cross(N, g); a = sw*6.283*turn*np.cos(ph+6.283*turn*u[i])*.55; g = unit(g+b*np.clip(a, -.9, .9)[:, None]); c.append(p.copy()); t.append(g); nn.append(N); p = settle(f, p+g*(L/(m-1))[:, None], 2)
    c, t, nn = np.stack(c, 1), np.stack(t, 1), np.stack(nn, 1); S = np.broadcast_to(stand(P0) if callable(stand) else stand, (n,))[:, None]; lift = H[:, None]*(-sink+(sink+S)*np.clip(u*1.25, 0, 1)[None]**1.2); c = c+nn*lift[..., None]; t = unit(np.gradient(c, axis=1)); nn = unit(nn-t*(nn*t).sum(-1, keepdims=True)); b = np.cross(nn, t); k = lambda a: a.reshape(-1, *a.shape[2:])
    return Coat(dict(c=k(c), t=k(t), b=k(b), n=k(nn), s=np.tile(u, n), g=np.repeat(np.arange(n), m), L=L, W=W, H=H, ns=r.uniform(*strands, n), ph=ph, tw=r.uniform(-1.6, 1.6, n), rag=rag*r.uniform(.5, 1.2, n), gap=float(L.max()/(m-1)), hue=r.random(n), deep=deep))
