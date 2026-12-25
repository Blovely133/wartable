"""the gauntlet with few triangles, on points of the full one. A simplifier crumples the small round parts, so fingers, collars and balls are laid out here in rings; cuff, strap and hand are left to it, but on a calmed shape, and their corners stand on the stones and not in the cracks.
   python low.py <glove.pkl>   -> <glove>_small.pkl: (m, 3) places in V"""
import sys, pickle; from shapes import *; from pack_hands import node, links, soften; from scipy.spatial import cKDTree, ConvexHull; from fingers import FING, finger_up
SHARE = dict(cuff=660, band=240, hand=620); SIDES = 9
def rings(V, F, a, b, up, w, h, n, lo=.0012, hi=.0012):
    """n rings round the axis a-b where they matter most; w, h = half width and height, only for the spacing round it"""
    d = unit(b-a); up = unit(up-d*(up@d)); x = np.cross(up, d); used = np.unique(F); t = (V[used]-a)@d; R = Rays(V, F); t0, t1 = t.min(), t.max(); ang = (np.arange(SIDES)+.0)/SIDES*2*np.pi; di = unit(x*np.sin(ang)[:, None]*w+up*np.cos(ang)[:, None]*h); ts = np.linspace(t0+lo, t1-hi, 96); far = max(w, h)*3
    o = a+d*ts[:, None, None]+di[None]*far; p, q, _, _ = R.cast(o.reshape(-1, 3), np.broadcast_to(-di, o.shape).reshape(-1, 3)); r = np.where((p >= 0) & (q < far), far-q, 0).reshape(o.shape[:2])
    m = len(ts); C = np.full((m, m), np.inf)          # the best places for the rings: the least that is left between them and the true outline
    for i in range(m):
        for j in range(i+1, m): k = np.arange(i, j+1); s = ((k-i)/(j-i))[:, None]; C[i, j] = ((r[i:j+1]-(r[i]*(1-s)+r[j]*s))**2).sum()
    B = np.full((n, m), np.inf); W = np.zeros((n, m), int); B[0, 0] = 0
    for s in range(1, n):
        for j in range(s, m): e = B[s-1, :j]+C[:j, j]; W[s, j] = e.argmin(); B[s, j] = e.min()
    j = m-1; at = [j]
    for s in range(n-1, 0, -1): j = W[s, j]; at.append(j)
    at = at[::-1]; loc = lambda P: np.stack([((P-a)@d)*2.4, (P-a)@x, (P-a)@up], 1); tree = cKDTree(loc(V[used])); rows = [used[tree.query(loc(a+d*ts[i]+di*r[i][:, None]))[1]] for i in at]
    c0, c1 = used[t.argmin()], used[t.argmax()]; T = []; S = SIDES
    for A_, B_ in zip(rows, rows[1:]):
        for k in range(S): l = (k+1) % S; T += [(A_[k], B_[k], B_[l]), (A_[k], B_[l], A_[l])]
    for k in range(S): l = (k+1) % S; T += [(rows[0][k], rows[0][l], c0), (rows[-1][l], rows[-1][k], c1)]
    return np.array(T)
def whole(T): return T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]
def turned(V, T, c): T = whole(T); a = V[T]-c; return T if np.einsum('ij,ij->', a[:, 0], np.cross(a[:, 1], a[:, 2])) > 0 else T[:, ::-1]          # outside counter-clockwise
def ball(V, f, c, q=20):
    z = 1-2*(np.arange(q)+.5)/q; s = np.sqrt(1-z*z); an = np.arange(q)*2.399963; di = np.stack([np.cos(an)*s, z, np.sin(an)*s], 1); u = np.unique(f); rr = np.linalg.norm(V[u]-c, axis=1).max(); ix = np.unique(u[cKDTree(V[u]).query(c+di*rr)[1]]); T = ix[ConvexHull(V[ix]).simplices]; e = V[T]; w = np.einsum('ij,ij->i', np.cross(e[:, 1]-e[:, 0], e[:, 2]-e[:, 0]), e.mean(1)-c) < 0; T[w] = T[w][:, ::-1]; return T
def level(P, M, met):
    """the palm: plates, rivets and the seal are taken down to the leather, so that the few triangles run flat below them and the picture lies on them undistorted. -> the calmer shape, the places on the leather, what belongs to the palm"""
    from scipy.interpolate import LinearNDInterpolator; from scipy.spatial import Delaunay
    palm = (M[:, 1] < -.45) & (P[:, 0] > .020); up = met > .25; wide = cKDTree(P[palm & up]).query(P)[0] < .0016 if (palm & up).any() else np.zeros(len(P), bool); ok = palm & ~wide; g = np.random.default_rng(0); q = np.nonzero(ok)[0]; q = q[g.permutation(len(q))[:6000]]; to = np.nonzero(palm & wide)[0]; h = LinearNDInterpolator(P[q][:, [0, 2]], P[q, 1])(P[to][:, [0, 2]]); far = np.isnan(h); S = P.copy(); S[to[~far], 1] = np.maximum(S[to[~far], 1], h[~far]); return S, ok, palm
def broad(V, F, N, f, tris, met=None):
    """cuff, strap, hand: reduced on a calmed shape; then every corner climbs to the highest place close by"""
    u = np.unique(f); mp = np.full(len(V), -1); mp[u] = np.arange(len(u)); g = mp[f]; P, Z = V[u], N[u]; L = links(g, len(u)); S = soften(L, P, 5); M = unit(soften(L, Z, 14)); ok = palm = np.zeros(len(u), bool)
    if met is not None: S, ok, palm = level(P, M, met[u]); S = soften(L, S, 5); M = unit(soften(L, np.where(palm[:, None], normals(S, g), Z), 14)); print('palm', int(palm.sum()), 'on the leather', int(ok.sum()), 'taken down by at most', round(float((S[palm, 1]-P[palm, 1]).max()), 4))
    T = node('near', [tris], S.astype(np.float32), M.astype(np.float32), g.astype(np.uint32).ravel())[0].reshape(-1, 3).astype(int); k = np.unique(T); tree = cKDTree(P); to = np.arange(len(u)); taken = set()
    flat = np.nonzero(ok)[0]; tf = cKDTree(P[flat]) if len(flat) else None; moved = 0
    for i in k[np.argsort(-((P[k]-S[k])*M[k]).sum(1))]:
        if palm[i]:
            q = i if ok[i] else next((q for q in flat[np.atleast_1d(tf.query(S[i], 24)[1])] if q not in taken), i); moved += q != i; taken.add(q); to[i] = q; continue
        c = np.array(tree.query_ball_point(P[i], .0075)); c = c[(M[c]@M[i] > .75)]; e = P[c]-S[i]; hi = e@M[i]; side = np.linalg.norm(e-hi[:, None]*M[i], axis=1); s = np.minimum(hi, .0035)-.45*side; o = c[np.argsort(-s)]; j = next((q for q in o[:12] if q not in taken), i); taken.add(j); to[i] = j
    new = to[T]; nrm = lambda Q, T: np.cross(Q[T[:, 1]]-Q[T[:, 0]], Q[T[:, 2]]-Q[T[:, 0]])
    for _ in range(8):          # who turned a triangle over goes back
        bad = (nrm(P, new)*nrm(S, T)).sum(1) <= 0
        if not bad.any(): break
        to[np.unique(T[bad])] = np.unique(T[bad]); new = to[T]
    if met is not None: print('corners in the palm', int(palm[k].sum()), 'moved onto the leather', moved)
    return u[whole(new)]
def low_hand(V, F, N, K, names, met=None):
    out = []; num = {}; k_ = K[F[:, 0]]
    for i, n in enumerate(names):
        f = F[k_ == i]; c = V[f].mean((0, 1))
        if n in SHARE: T = broad(V, F, N, f, SHARE[n], met if n == 'hand' else None)
        elif n.startswith('ball'): T = ball(V, f, c)
        else:
            j = int(n[3] if n.startswith('col') else n[1]); k, m, tip, w, h, w2, h2 = FING[j]; up = finger_up(j); kn = unit(m-k); T = turned(V, rings(V, f, k-kn*.03, k+kn*.01, up, w, h, 4, .0010, .0010) if n.startswith('col') else rings(V, f, k, m, up, w, h, 6) if n.endswith('a') else rings(V, f, m, tip, up, w2, h2, 7, hi=.0045), c)
        out.append(T); num[n] = len(T)
    return np.concatenate(out), num
def big_form(V, F, N, K, I):
    """for every point the direction in which the reduced shape looks there: what the game will light by itself. The rest goes into the picture"""
    a = V[I]; fn = np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0]); n = np.zeros_like(V); [np.add.at(n, I[:, j], fn) for j in range(3)]; n = n/np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); g = np.random.default_rng(1); ar = np.linalg.norm(fn, axis=1); num = np.maximum((ar/2/(.0022**2)).astype(int), 6); t = np.repeat(np.arange(len(I)), num); r1, r2 = np.sqrt(g.random(len(t))), g.random(len(t)); B = np.stack([1-r1, r1*(1-r2), r1*r2], 1); P = (V[I[t]]*B[..., None]).sum(1); Z = (n[I[t]]*B[..., None]).sum(1); kt = K[I[t, 0]]; M = N.copy()
    for k in np.unique(K):
        v = np.nonzero(K == k)[0]; s = np.nonzero(kt == k)[0]
        if not len(s): continue
        # among the places of the reduced shape close by, those that look the same way: the inside of the cuff must not take the outside's
        d, q = cKDTree(P[s]).query(V[v], k=min(8, len(s))); d, q = d.reshape(len(v), -1), q.reshape(len(v), -1); w = np.exp(-(d/.004)**2)*np.clip((Z[s[q]]*N[v][:, None]).sum(-1)+.35, .001, None)+1e-9; M[v] = (Z[s[q]]*w[..., None]).sum(1)
    M = unit(M+1e-9); M[np.unique(I)] = n[np.unique(I)]; return M
if __name__ == '__main__':
    r = pickle.load(open(sys.argv[1], 'rb')); left = r['V'][:, 0].max() > .35; fl = A(1, 1, 1) if left else A(-1, 1, 1); I, num = low_hand(r['V']*fl, r['F'] if left else r['F'][:, ::-1], r['N']*fl, np.asarray(r['piece']), r['names']); I = I if left else I[:, ::-1]; print(sys.argv[1], len(r['F']), '->', len(I), num); pickle.dump(I, open(sys.argv[1].replace('.pkl', '_small.pkl'), 'wb'))
