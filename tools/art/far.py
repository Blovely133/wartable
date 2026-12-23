"""The far level: what stands more than a dozen metres away. A model painted in many small pieces cannot be cut down that far without joining pieces
that are not neighbours on its picture, and the rough cut that ignores the picture smears the whole body with stripes. So: join them where the colours
agree, and give each triangle that still reaches across the picture one flat colour, taken from the near level in the same place.
The old rough cut also threw small separate pieces away: footmen a dozen metres off had no head, shield or boots. So a level that has lost surface is cut again as well.
In a recipe: far(F.finish(...)). For a model that is already saved: python tools/art/far.py brute:1100 (its club needs a few more triangles than the usual 850, or the handle goes)"""
import os, sys, json, pickle, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths as _P
from scipy.spatial import cKDTree
tri = lambda l: np.asarray(l).reshape(-1, 3).astype(int)
unit = lambda v: v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def shape(V, U, f):
    """middle and direction of every triangle, how much picture it takes for its size, and its area"""
    e = lambda A: np.max([np.linalg.norm(A[f[:, i]]-A[f[:, (i+1) % 3]], axis=1) for i in range(3)], 0); c = np.cross(V[f[:, 1]]-V[f[:, 0]], V[f[:, 2]]-V[f[:, 0]]); return V[f].mean(1), unit(c), e(U)/np.maximum(e(V), 1e-6), np.linalg.norm(c, axis=1)/2
def torn(rec, level=-1, most=2.4):
    """which triangles of a level take far more picture than the near level does around there; the eight nearest triangles of the near level; and the share of the surface that is torn"""
    V, U = rec['V'], rec['U']; near, f = tri(rec['lods'][0]), tri(rec['lods'][level]); m, n, d, a = shape(V, U, near); m2, n2, d2, a2 = shape(V, U, f); ok = a > 1e-9; ix = np.nonzero(ok)[0]
    j = ix[cKDTree(np.concatenate([m[ix], n[ix]*.04], 1)).query(np.concatenate([m2, n2*.04], 1), k=8)[1]]; bad = d2 > most*np.maximum(np.median(d[j], 1), np.median(d[ix])*.5); return bad, j, float(a2[bad].sum()/a2.sum())
def lost(rec, level=-1):
    """the share of the near level's surface that a level no longer has. A good far level keeps nine tenths"""
    a = [shape(rec['V'], rec['U'], tri(rec['lods'][l]))[3].sum() for l in (0, level)]; return float(1-a[1]/a[0])
def cut(V, A, f, tris):
    """asks simplify.mjs for a far level (figure.py has a node() of its own, but loading that means waiting for one of the two big slots)"""
    fn = f'{_P.TMP}/far_{os.getpid()}'; m = dict(mode='far', targets=[int(tris)], parts=[]); o = 0
    with open(fn+'.bin', 'wb') as h:
        for a in (V, A, f): b = np.ascontiguousarray(a).tobytes(); m['parts'].append([str(a.dtype), o, a.size]); h.write(b); o += len(b)
    json.dump(m, open(fn+'.json', 'w')); r = subprocess.run(['node', _P.ART+'/simplify.mjs', fn], capture_output=True, text=True, env={**os.environ, 'WARTABLE_TOOLS': os.environ.get('WARTABLE_TOOLS', os.path.abspath(_P.SITE+'/../wartable-tools'))})
    if r.returncode: raise RuntimeError(r.stderr[-1500:])
    out = np.fromfile(fn+'.0.out', np.uint32); [os.remove(fn+e) for e in ('.bin', '.json', '.0.out')]; return out
def far(rec, tris=None, say=print, save=True):
    V, N, U = (np.asarray(rec[k], np.float32) for k in 'VNU'); tris = tris or len(tri(rec['lods'][-1])); was = torn(rec)[2]; gone = lost(rec)
    if was > .01 or gone > .12: rec['lods'][-1] = cut(V, np.concatenate([N*.5, U*2.], 1).astype(np.float32), tri(rec['lods'][0]).astype(np.uint32).ravel(), tris)
    f = tri(rec['lods'][-1]); bad, j, left = torn(rec); T = rec['tex']; hh, ww = T.shape[:2]; q = np.nonzero(bad)[0]
    if len(q):          # one colour each: of the eight nearest near triangles, the one closest to what they show on average
        near = tri(rec['lods'][0]); at = U[near].mean(1); look = T[np.clip((at[:, 1]*hh).astype(int), 0, hh-1), np.clip((at[:, 0]*ww).astype(int), 0, ww-1), :3].astype(np.float32); c = look[j[q]]; best = j[q, np.argmin(np.linalg.norm(c-c.mean(1, keepdims=True), axis=2), 1)]
        old = f[q].ravel(); n = len(V); f[q] = n+np.arange(len(old)).reshape(-1, 3); rec.update({k: np.concatenate([rec[k], rec[k][old]]) for k in ('V', 'N', 'bi', 'bw', 'ao')}); rec['U'] = np.concatenate([U, np.repeat(at[best], 3, 0)]).astype(np.float32)
    rec['lods'][-1] = f.astype(np.uint32).ravel(); say(f'far level: {was*100:.0f}% torn and {gone*100:.0f}% lost before, {left*100:.1f}% torn after the new cut, {torn(rec)[2]*100:.1f}% now, {lost(rec)*100:.0f}% lost; {len(f)} triangles, {len(q)} of them one colour, {len(rec["V"])} points')
    if save: pickle.dump(rec, open(f'{_P.OUT}/{rec["name"]}.pkl', 'wb'))
    return rec
if __name__ == '__main__':
    for a in sys.argv[1:]: n, _, t = a.partition(':'); r = pickle.load(open(f'{_P.OUT}/{n}.pkl', 'rb')); r.setdefault('name', n); far(r, int(t) if t else None)
