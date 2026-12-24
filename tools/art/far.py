"""The far level: what stands more than a dozen metres away. A model painted in many small pieces cannot be cut down that far without joining pieces
that are not neighbours on its picture, and the rough cut that ignores the picture smears the whole body with stripes. So: join them where the colours
agree, and then compare every triangle with what the near level shows in the same place. Where that differs, it is laid anew onto one piece of the picture, or gets one flat colour.
The old rough cut also threw small separate pieces away: footmen a dozen metres off had no head, shield or boots. So a level that has lost surface is cut again as well.
In a recipe: far(F.finish(...)). For a model that is already saved: python tools/art/far.py brute:1100 (its club needs a few more triangles than the usual 850, or the handle goes)"""
import os, sys, json, pickle, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths as _P
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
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
GRID = np.array([[(i+1/3)/5, (j+1/3)/5] for i in range(5) for j in range(5-i)]); GRID = np.concatenate([1-GRID.sum(1, keepdims=True), GRID], 1)
def show(T, uv): h, w = T.shape[:2]; return T[np.clip((uv[..., 1]*h).astype(int), 0, h-1), np.clip((uv[..., 0]*w).astype(int), 0, w-1), :3].astype(np.float32)
def relay(rec, bad=None, say=print, many=70000, level=-1):
    """every far triangle must show what the near level shows in the same place. Where it doesn't, it is laid anew onto one of the pieces of picture around there, or takes one flat colour, whichever comes closest"""
    V, U, T = np.asarray(rec['V'], np.float32), np.asarray(rec['U'], np.float32), rec['tex']; near, f = tri(rec['lods'][0]), tri(rec['lods'][level]); m, n, _, a = shape(V, U, near); rng = np.random.default_rng(1); own = np.asarray(rec.get('who', np.zeros(len(V))), np.float32)[:, None]          # a metre between one part and the next: a chest is not to take the white of the beard in front of it
    i = rng.choice(len(near), many, p=a/a.sum()); r = rng.random((many, 2)); o = r.sum(1) > 1; r[o] = 1-r[o]; b = np.concatenate([1-r.sum(1, keepdims=True), r], 1)[..., None]; P = (V[near[i]]*b).sum(1); C = show(T, (U[near[i]]*b).sum(1)); tree = cKDTree(np.concatenate([P, n[i]*.04, own[near[i, 0]]], 1))
    q = np.einsum('gk,fkc->fgc', GRID, V[f]); fn = shape(V, U, f)[1]; want = np.median(C[tree.query(np.concatenate([q, np.repeat(np.concatenate([fn*.04, own[f[:, 0]]], 1)[:, None], len(GRID), 1)], 2), k=5)[1]], 2); now = np.sqrt(((show(T, np.einsum('gk,fkc->fgc', GRID, U[f]))-want)**2).sum(-1)).mean(-1); best = now.copy()
    if bad is not None: best[bad] = 1e6
    e = np.concatenate([near[:, [0, 1]], near[:, [1, 2]]]); chart = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(V),)*2), directed=False)[1]; nv = np.unique(near); vt = cKDTree(np.concatenate([V[nv], np.asarray(rec['N'], np.float32)[nv]*.03, own[nv]], 1))
    mid = V[f].mean(1); size = np.linalg.norm(V[f]-mid[:, None], axis=2).max(1); j = vt.query(np.concatenate([mid, fn*.03, own[f[:, 0]]], 1), k=min(60, len(nv)))[1]; new = U[f].copy(); how = np.zeros(len(f), int)
    for t in np.nonzero(best > 9)[0]:
        ids = nv[j[t]]; ch = chart[ids]; ax = unit(V[f[t, 1]]-V[f[t, 0]]); ay = np.cross(fn[t], ax); y = V[f[t]]-mid[t]; Y = np.stack([y@ax, y@ay, np.ones(3)], 1)
        for c in np.unique(ch[:40]):
            s = ids[ch == c]
            if len(s) < 4: continue
            x = V[s]-mid[t]; w = (np.exp(-(np.linalg.norm(x, axis=1)/max(size[t], .01))**2)+1e-3)[:, None]; G = np.stack([x@ax, x@ay, np.ones(len(s))], 1)*w
            if np.linalg.cond(G) > 1e3: continue
            uv = Y@np.linalg.lstsq(G, U[s]*w, rcond=None)[0]
            if uv.min() < 0 or uv.max() > 1: continue
            g = np.sqrt(((show(T, GRID@uv)-want[t])**2).sum(1)).mean()
            if g < best[t]*.92-1: best[t] = g; new[t] = uv; how[t] = 1
        k = tree.query(np.concatenate([mid[t], fn[t]*.04, own[f[t, 0]]]), k=150)[1]; z = k[np.argmin(np.linalg.norm(C[k]-want[t].mean(0), axis=1))]; g = np.sqrt(((C[z]-want[t])**2).sum(1)).mean()
        if g < best[t]*.92-1: best[t] = g; new[t] = (U[near[i[z]]]*b[z]).sum(0); how[t] = 2
    w = shape(V, U, f)[3]; w = w/w.sum(); q = np.nonzero(how)[0]; old = f[q].ravel(); f = f.copy(); f[q] = len(V)+np.arange(len(old)).reshape(-1, 3)
    rec.update({k: np.concatenate([rec[k], rec[k][old]]) for k in ('V', 'N', 'bi', 'bw', 'ao', 'who') if k in rec}); rec['U'] = np.concatenate([U, new[q].reshape(-1, 2)]).astype(np.float32); rec['lods'][level] = f.astype(np.uint32).ravel()
    say(f'far colours: off by {(now*w).sum():.1f} before, {(np.where(how > 0, best, now)*w).sum():.1f} now; {int((how == 1).sum())} triangles laid anew, {int((how == 2).sum())} of one colour'); return rec
def far(rec, tris=None, say=print, save=True):
    V, N, U = (np.asarray(rec[k], np.float32) for k in 'VNU'); tris = tris or len(tri(rec['lods'][-1])); was = torn(rec)[2]; gone = lost(rec)
    if was > .01 or gone > .12: rec['lods'][-1] = cut(V, np.concatenate([N*.5, U*2.], 1).astype(np.float32), tri(rec['lods'][0]).astype(np.uint32).ravel(), tris)
    bad, _, left = torn(rec); relay(rec, bad, say); f = tri(rec['lods'][-1])
    say(f'far level: {was*100:.0f}% torn and {gone*100:.0f}% lost before, {left*100:.1f}% torn after the new cut, {torn(rec)[2]*100:.1f}% now, {lost(rec)*100:.0f}% lost; {len(f)} triangles, {len(rec["V"])} points')
    if save: pickle.dump(rec, open(f'{_P.OUT}/{rec["name"]}.pkl', 'wb'))
    return rec
def inside(rec, cloth, depth=.002, ao=.4, say=print, save=True):
    """gives open sheets of cloth an inside. After all levels are made: inside(far(F.finish(...)), dict(skirt=.5)). cloth: {part: how bright its inside is next to its outside}, or {part: (brightness, test)}, where test(points in the T-pose) says which of them.
    Every triangle gets a twin two millimetres behind it that faces the other way, in one plain colour. With solid=1 in the meta the game draws only triangles that face you, so of the two you see one, and as both bend alike they never come through each other.
    A lining made before the levels are cut has other triangles than the cloth it lies behind, and breaks through it wherever the cloth folds"""
    import cv2
    T = rec['tex'] = rec['tex'].copy(); h, w = T.shape[:2]; full = np.zeros((h, w), np.uint8); [cv2.fillConvexPoly(full, p, 1) for l in rec['lods'] for p in np.round(rec['U'][tri(l)]*[w, h]).astype(np.int32)]
    def room(s=16):
        """a free square on the picture, on the borders of its 8 x 8 blocks and as far from everything else as can be"""
        for wide in (9, 5, 3, 1):
            S = np.pad(cv2.dilate(full, np.ones((wide, wide), np.uint8)).astype(np.int64).cumsum(0).cumsum(1), ((1, 0), (1, 0))); y, x = np.arange(0, h-s+1, 8), np.arange(0, w-s+1, 8); q = np.argwhere(S[np.ix_(y+s, x+s)]-S[np.ix_(y, x+s)]-S[np.ix_(y+s, x)]+S[np.ix_(y, x)] == 0)
            if len(q): full[q[0, 0]*8:q[0, 0]*8+s, q[0, 1]*8:q[0, 1]*8+s] = 1; return q[0, 1]*8, q[0, 0]*8, s
        raise RuntimeError('no room left on the picture')
    for name, k in cloth.items():
        shade, test = k if isinstance(k, tuple) else (k, None); V, U = rec['V'], rec['U']; m = rec['who'] == rec['parts'].index(name)
        if test is not None: m &= test(V)
        mine = [m[tri(l)].all(1) for l in rec['lods']]; f = tri(rec['lods'][0])[mine[0]]; a = shape(V, U, f)[3]; c = show(T, U[f].mean(1)); o = np.argsort(c.sum(1)); c = c[o[np.searchsorted(np.cumsum(a[o]), a.sum()/2)]]*shade          # the colour that half of the cloth is darker than
        x, y, s = room(); T[y:y+s, x:x+s] = [*np.clip(c, 0, 255), 20]
        ix = np.unique(np.concatenate([tri(l)[q].ravel() for l, q in zip(rec['lods'], mine)])); mp = np.full(len(rec['V']), -1); mp[ix] = len(rec['V'])+np.arange(len(ix)); n = [int(q.sum()) for q in mine]
        rec['lods'] = [np.concatenate([tri(l), mp[tri(l)[q][:, ::-1]]]).astype(np.uint32).ravel() for l, q in zip(rec['lods'], mine)]; add = dict(V=rec['V'][ix]-rec['N'][ix]*depth, N=-rec['N'][ix], U=np.tile(np.float32([[(x+s/2)/w, (y+s/2)/h]]), (len(ix), 1)), bi=rec['bi'][ix], bw=rec['bw'][ix], ao=np.full(len(ix), ao, np.float32), who=rec['who'][ix]); rec.update({k: np.concatenate([rec[k], add[k].astype(rec[k].dtype)]) for k in add}); say(f'{name}: an inside of {n} triangles, colour {c.round().astype(int).tolist()}')
    say('lods with insides', [len(l)//3 for l in rec['lods']], 'points', len(rec['V']))
    if save: pickle.dump(rec, open(f'{_P.OUT}/{rec["name"]}.pkl', 'wb'))
    return rec
if __name__ == '__main__':
    for a in sys.argv[1:]: n, _, t = a.partition(':'); r = pickle.load(open(f'{_P.OUT}/{n}.pkl', 'rb')); r.setdefault('name', n); far(r, int(t) if t else None)
