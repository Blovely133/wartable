"""Shapes as distances (a small copy of what grown.py can do, without the figure builder behind it), a surface from them, rays, reducing. Used by every script in this folder."""
import numpy as np
from skimage.measure import marching_cubes
unit = lambda v: v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
A = lambda *a: np.array(a, float)
def melt(a, b, k): h = np.clip(.5+.5*(a-b)/k, 0, 1); return a*(1-h)+b*h-k*h*(1-h)
def carve(d, hole, k): return -melt(-d, hole, k)
def blob(P, c, r, R=None): q = P-A(*c); q = q@R if R is not None else q; q = q/A(*r); return (np.linalg.norm(q, axis=1)-1)*min(r)
def rod(P, a, b, ra, rb): a, b = A(*a), A(*b); q = P-a; e = b-a; t = np.clip(q@e/(e@e), 0, 1); return np.linalg.norm(q-t[:, None]*e, axis=1)-(ra+(rb-ra)*t)
def frame(a, b, up):
    """an axis system along a to b: y runs along it, z as near to `up` as it can"""
    y = unit(A(*b)-A(*a)); z = A(*up); z = unit(z-y*(z@y)); return np.stack([np.cross(y, z), y, z], 1)
def slab(P, a, b, up, wa, wb, ta, tb, r):
    """a bone hewn square: from a to b, half widths wa to wb across, half thickness ta to tb along `up`, edges rounded by r"""
    R = frame(a, b, up); q = (P-A(*a))@R; L = np.linalg.norm(A(*b)-A(*a)); t = np.clip(q[:, 1]/L, 0, 1); d = np.stack([np.abs(q[:, 0])-(wa+(wb-wa)*t)+r, np.abs(q[:, 1]-L/2)-L/2+r, np.abs(q[:, 2])-(ta+(tb-ta)*t)+r], 1); return np.linalg.norm(np.maximum(d, 0), axis=1)+np.minimum(d.max(1), 0)-r
def plane(P, at, n): return (P-A(*at))@unit(A(*n))
def hash_(*i):
    h = np.zeros(np.shape(i[0]), np.uint64)
    for k, m in zip(i, (0x9E3779B1, 0x85EBCA77, 0xC2B2AE3D, 0x27D4EB2F)): h = (h ^ ((np.asarray(k).astype(np.int64)+100003).astype(np.uint64)*np.uint64(m))) & np.uint64(0xffffffff); h = ((h ^ (h >> np.uint64(15)))*np.uint64(0x2C1B3C6D)) & np.uint64(0xffffffff)
    return ((h ^ (h >> np.uint64(12))) & np.uint64(0xffffff)).astype(float)/0xffffff
def noise(P, f, seed=0):
    q = P*f; i = np.floor(q).astype(int); t = q-i; t = t*t*(3-2*t); out = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): out = out+hash_(i[:, 0]+a, i[:, 1]+b, i[:, 2]+c, seed)*np.where(a, t[:, 0], 1-t[:, 0])*np.where(b, t[:, 1], 1-t[:, 1])*np.where(c, t[:, 2], 1-t[:, 2])
    return out*2-1
def cells(P, f, seed=0, squash=(1, 1, 1)):
    """stones: for every place how far it is to the border between two of them (0 on it), a number for the stone, and the place within it"""
    q = P*f*A(*squash); i = np.floor(q).astype(int); a = np.full(len(P), 9.); b = a.copy(); who = np.zeros(len(P)); rel = np.zeros_like(P)
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            for z in (-1, 0, 1):
                j = i+[x, y, z]; c = j+.1+.8*np.stack([hash_(j[:, 0], j[:, 1], j[:, 2], seed+k) for k in (1, 2, 3)], 1); d = np.linalg.norm(q-c, axis=1); near = d < a; b = np.where(near, a, np.minimum(b, d)); who = np.where(near, hash_(j[:, 0], j[:, 1], j[:, 2], seed+4), who); rel = np.where(near[:, None], q-c, rel); a = np.minimum(a, d)
    return (b-a)/f, who, rel/f
def hewn(P, f, seed=0):
    """a rock face broken into planes: every stone leans its own way. About -1 to 1"""
    e, w, r = cells(P, f, seed); n = unit(np.stack([hash_((w*1e6).astype(int), np.full(len(w), k), np.zeros(len(w), int), seed+7) for k in (1, 2, 3)], 1)-.5); return (r*n).sum(1)*f*2+(w-.5)*.6
def surface(f, lo, hi, cell, block=8, band=.05):
    lo = np.array(lo, float); n = np.ceil((np.array(hi)-lo)/cell/block).astype(int); g = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), -1).reshape(-1, 3); w = block*cell; d = np.concatenate([f(lo+(q+.5)*w) for q in np.array_split(g, max(1, len(g)//60000))]); vol = np.repeat(np.repeat(np.repeat(np.sign(d).reshape(n), block, 0), block, 1), block, 2).astype(np.float32); near = g[np.abs(d) < w*.5*3**.5+band]; o = np.stack(np.meshgrid(*[np.arange(block)]*3, indexing='ij'), -1).reshape(-1, 3)
    for q in np.array_split(near, max(1, len(near)//400)): i = (q[:, None]*block+o[None]).reshape(-1, 3); vol[i[:, 0], i[:, 1], i[:, 2]] = f(lo+i*cell)
    V, T, _, _ = marching_cubes(vol, 0., spacing=(cell,)*3); V = V.astype(float)+lo; T = T.astype(np.int64); return V, T if np.einsum('ij,ij->', V[T[:, 0]], np.cross(V[T[:, 1]], V[T[:, 2]])) > 0 else T[:, ::-1]
def normals(V, F): a = V[F]; n = np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0]); return unit(np.stack([sum(np.bincount(F[:, c], n[:, i], len(V)) for c in range(3)) for i in range(3)], 1))
def largest(V, F, share=.02):
    from scipy import sparse; from scipy.sparse.csgraph import connected_components
    n = len(V); e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]]]); _, lab = connected_components(sparse.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), directed=False); c = np.bincount(lab); ok = c[lab] > c.max()*share; m = np.cumsum(ok)-1; return V[ok], m[F[ok[F[:, 0]]]]
class Rays:
    def __init__(s, V, F):
        from embreex.mesh_construction import TriangleMesh; from embreex import rtcore_scene as rs
        s.V, s.F = V, F; s.sc = rs.EmbreeScene(); TriangleMesh(s.sc, V[F].astype(np.float32))
    def cast(s, o, d): h = s.sc.run(np.asarray(o, np.float32), np.asarray(d, np.float32), output=1); return h['primID'], h['tfar'], h['u'], h['v']
def openness(V, N, R, n=96, reach=1e9, eps=.004):
    """how much of the half space over each point is free (cosine weighted)"""
    i = np.arange(n)+.5; r = np.sqrt(i/n); a = i*2.399963; L = np.stack([r*np.cos(a), r*np.sin(a), np.sqrt(1-r*r)], 1); t = unit(np.cross(N, np.where(np.abs(N[:, :1]) < .7, A(1, 0, 0), A(0, 1, 0)))); b = np.cross(N, t); o = np.zeros(len(V))
    for l in L: d = t*l[0]+b*l[1]+N*l[2]; p, f, _, _ = R.cast(V+N*eps, d); o += (p < 0) | (f > reach)
    return o/n
