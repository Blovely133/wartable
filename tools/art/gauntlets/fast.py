"""noise and stones, quick (numba), the same numbers as in shapes.py; and a surface finder that only looks close to the skin"""
import numpy as np, numba as nb; from skimage.measure import marching_cubes
nb.set_num_threads(min(4, nb.get_num_threads()))
@nb.njit(inline='always')
def hs(a, b, c, d):
    h = np.uint64(0); M = np.uint64(0xffffffff)
    for k, m in ((a, np.uint64(0x9E3779B1)), (b, np.uint64(0x85EBCA77)), (c, np.uint64(0xC2B2AE3D)), (d, np.uint64(0x27D4EB2F))): h = (h ^ (np.uint64(k+100003)*m)) & M; h = ((h ^ (h >> np.uint64(15)))*np.uint64(0x2C1B3C6D)) & M
    return ((h ^ (h >> np.uint64(12))) & np.uint64(0xffffff))/16777215.
@nb.njit(parallel=True, fastmath=True, cache=True)
def _noise(P, f, seed):
    n = len(P); o = np.empty(n)
    for i in nb.prange(n):
        x, y, z = P[i, 0]*f, P[i, 1]*f, P[i, 2]*f; a, b, c = int(np.floor(x)), int(np.floor(y)), int(np.floor(z)); u, v, w = x-a, y-b, z-c; u, v, w = u*u*(3-2*u), v*v*(3-2*v), w*w*(3-2*w); s = 0.
        for da in range(2):
            for db in range(2):
                for dc in range(2): s += hs(a+da, b+db, c+dc, seed)*(u if da else 1-u)*(v if db else 1-v)*(w if dc else 1-w)
        o[i] = s*2-1
    return o
def noise(P, f, seed=0): return _noise(np.ascontiguousarray(P, float), float(f), int(seed))
@nb.njit(parallel=True, fastmath=True, cache=True)
def _cells(P, f, seed):
    n = len(P); e = np.empty(n); who = np.empty(n); rel = np.empty((n, 3))
    for i in nb.prange(n):
        x, y, z = P[i, 0]*f, P[i, 1]*f, P[i, 2]*f; a, b, c = int(np.floor(x)), int(np.floor(y)), int(np.floor(z)); d1 = 81.; d2 = 81.; w = 0.; r0 = r1 = r2 = 0.
        for da in range(-1, 2):
            for db in range(-1, 2):
                for dc in range(-1, 2):
                    j, k, l = a+da, b+db, c+dc; p, q, r = x-(j+.1+.8*hs(j, k, l, seed+1)), y-(k+.1+.8*hs(j, k, l, seed+2)), z-(l+.1+.8*hs(j, k, l, seed+3)); d = p*p+q*q+r*r
                    if d < d1: d2 = d1; d1 = d; w = hs(j, k, l, seed+4); r0, r1, r2 = p, q, r
                    elif d < d2: d2 = d
        e[i] = (np.sqrt(d2)-np.sqrt(d1))/f; who[i] = w; rel[i, 0] = r0/f; rel[i, 1] = r1/f; rel[i, 2] = r2/f
    return e, who, rel
def cells(P, f, seed=0): return _cells(np.ascontiguousarray(P, float), float(f), int(seed))
def hash1(w, k, seed): 
    q = np.stack([w*9973., np.full(len(w), k*17.3+.5), np.full(len(w), seed*3.1+.5)], 1); return noise(np.floor(q)+0., 1., seed)*.5+.5
def hewn(P, f, seed=0):
    """a rock face broken into planes: every stone leans its own way. About -1 to 1"""
    e, w, r = cells(P, f, seed); n = np.stack([hash1(w, k, seed+7) for k in (1, 2, 3)], 1)-.5; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); return (r*n).sum(1)*f*2+(w-.5)*.6
def surface(f, lo, hi, cell, block=8, reach=.006):
    lo = np.array(lo, float)-cell*.373; n = np.ceil((np.array(hi)-lo)/cell/block).astype(int); w = block*cell; g = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), -1).reshape(-1, 3); d = np.concatenate([f(lo+(q+.5)*w) for q in np.array_split(g, len(g)//30000+1)]); near = g[np.abs(d) < w*.95+reach]; vol = np.repeat(np.repeat(np.repeat(d.reshape(tuple(n)).astype(np.float32), block, 0), block, 1), block, 2); o = np.stack(np.meshgrid(*[np.arange(block)]*3, indexing='ij'), -1).reshape(-1, 3)
    for q in np.array_split(near, max(1, len(near)//60)): i = (q[:, None]*block+o[None]).reshape(-1, 3); vol[i[:, 0], i[:, 1], i[:, 2]] = f(lo+i*cell)
    V, T, _, _ = marching_cubes(vol, 0., spacing=(cell,)*3); V = V.astype(float)+lo; T = T.astype(np.int64); return V, T if np.einsum('ij,ij->', V[T[:, 0]], np.cross(V[T[:, 1]], V[T[:, 2]])) > 0 else T[:, ::-1]
