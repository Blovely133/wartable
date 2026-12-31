"""Strokes for paint on a surface. blades: small blades that hang and lie over one another, for moss. along: places on a bent horn, how far round it they lie, so that lines can run along it and across it.
Everything is worked out from places in space, so a seam of the picture never shows."""
import numpy as np
from scipy.spatial import cKDTree
from lib_wool import hash_, noise, unit
def hang(P, N, side=.35, back=-.22, wild=.30, seed=0):
    """the way something hangs on this surface: downhill, on the flat top outward and to the back, and nowhere quite straight"""
    d = np.stack([np.clip(P[:, 0]*2.2, -1, 1)*side, np.full(len(P), -1.), np.full(len(P), back)], 1)+wild*np.stack([noise(P, 2.3, seed+1), 0*P[:, 0], noise(P, 2.3, seed+2)], 1)+.8*wild*np.stack([noise(P, 7., seed+3), 0*P[:, 0], noise(P, 7., seed+4)], 1); d = d-N*(d*N).sum(1)[:, None]; return unit(d)
def blades(P, N, gap=.017, long_=.066, wide=.0098, seed=11, k=16, chunk=60000, stray=.42):
    """for each place: how far along its blade it lies (0 root, 1 tip), how far across (-1 to 1), the number of the blade (-1: there is none, one looks between them), and how deep below the uppermost one it lies"""
    P = np.asarray(P, float); N = np.asarray(N, float); g = np.random.default_rng(seed); o = g.permutation(len(P)); key = np.floor(P[o]/gap).astype(np.int64); key = (key[:, 0]*73856093) ^ (key[:, 1]*19349663) ^ (key[:, 2]*83492791); _, f = np.unique(key, return_index=True); r = o[f]; R, n = P[r], N[r]; m = len(r)
    L = long_*g.uniform(.72, 1.35, m); W = wide*g.uniform(.75, 1.30, m); d = hang(R, n, seed=seed); a = g.normal(0, stray, m); s = np.cross(n, d); d = d*np.cos(a)[:, None]+s*np.sin(a)[:, None]; s = np.cross(n, d); bend = g.normal(0, .22, m); rank = g.uniform(0, .55, m); c = R+d*(L*.5)[:, None]; tree = cKDTree(c)
    u, w, who = np.zeros(len(P), np.float32), np.zeros(len(P), np.float32), np.full(len(P), -1, np.int64)
    for i in range(0, len(P), chunk):
        p = P[i:i+chunk]; _, j = tree.query(p, k=k, workers=4); q = p[:, None]-R[j]; t = np.einsum('nkc,nkc->nk', q, d[j])/L[j]; x = np.einsum('nkc,nkc->nk', q, s[j])/W[j]-bend[j]*(t*t-.3)*L[j]/W[j]*.5; h = np.abs(np.einsum('nkc,nkc->nk', q, n[j]))
        prof = np.sqrt(np.clip(t*5, 0, 1))*np.clip((1-t)/.62, 0, 1)**.62; ok = (t > 0) & (t < 1) & (np.abs(x) < prof) & (h < .035); o_ = np.where(ok, rank[j]+t, -9); b = o_.argmax(1); z = np.arange(len(p)); good = o_[z, b] > -9
        u[i:i+chunk] = np.where(good, t[z, b], 0); w[i:i+chunk] = np.where(good, x[z, b]/np.maximum(prof[z, b], .05), 0); who[i:i+chunk] = np.where(good, j[z, b], -1)
    return u, w, who, m
def along(S, u, step_=.03):
    """the angle round a bent horn, for places S that lie u metres along it"""
    b = np.floor(u/step_).astype(int); b = b-b.min(); n = b.max()+1; cnt = np.maximum(np.bincount(b, minlength=n), 1); c = np.stack([np.bincount(b, S[:, i], n)/cnt for i in range(3)], 1); have = np.bincount(b, minlength=n) > 20; i = np.arange(n); c = np.stack([np.interp(i, i[have], c[have, k]) for k in range(3)], 1)
    for _ in range(3): c[1:-1] = (c[:-2]+2*c[1:-1]+c[2:])/4
    t = unit(np.gradient(c, axis=0)); a = np.zeros_like(t); v = np.array([0, 1., 0]) if abs(t[0, 1]) < .9 else np.array([0, 0, 1.])
    for k in range(n): v = unit(v-t[k]*(v@t[k])); a[k] = v
    e = np.cross(t, a); q = S-c[b]; x, y = (q*a[b]).sum(1), (q*e[b]).sum(1); return np.arctan2(y, x), np.hypot(x, y)
