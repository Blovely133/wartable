"""unfold: lays the skin of a shape flat, in few large islands, and packs them tightly into one square picture.
xatlas alone cuts a thinned out sculpt into 500 to 900 scraps, and most of the picture goes into the room between them. Here its scraps are only the beginning: whatever can be laid flat together without folds and without stretching much
is joined, neighbour by neighbour (each time laid flat anew, as rigid as possible), until 40 to 200 islands are left; then they are packed by their true outlines, the density found by halving.

    m, J, U = unfold(P, I, size=1024, gap=8)       P (n, 3) points, I (t, 3) triangles, closed or not, points not split. gap: so many points of the picture lie between two islands, and half as many along its border
    m: which old point each new one is, J: the triangles anew (same order as I), U: places in the picture, 0 to 1, y down like the rows of the picture
    weight: how much room each triangle deserves, 1 = as much as everybody (parts nobody ever sees need less)
"""
import numpy as np, cv2, heapq, time
from scipy.sparse import csc_matrix
from scipy.sparse.linalg import splu

def _scraps(P, I, cost=2.):
    import xatlas; a = xatlas.Atlas(); f = np.cross(P[I[:, 1]]-P[I[:, 0]], P[I[:, 2]]-P[I[:, 0]]); n = np.zeros_like(P); [np.add.at(n, I[:, k], f) for k in range(3)]; n /= np.linalg.norm(n, axis=1, keepdims=True)+1e-12; a.add_mesh(P.astype(np.float32), I.astype(np.uint32), n.astype(np.float32)); c = xatlas.ChartOptions(); c.max_cost = cost; q = xatlas.PackOptions(); q.resolution = 256; a.generate(c, q); m, J, _ = a[0]
    import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
    n, l = cc(sp.coo_matrix((np.ones(len(J)*2, np.int8), (np.r_[J[:, 0], J[:, 1]].astype(np.int64), np.r_[J[:, 1], J[:, 2]].astype(np.int64))), (len(m),)*2), directed=False); _, l = np.unique(l[J[:, 0]], return_inverse=True); return l

class Skin:
    def __init__(s, P, I):
        s.P, s.I = P.astype(np.float64), I.astype(np.int64); a, b, c = (s.P[s.I[:, k]] for k in range(3)); e1, e2 = b-a, c-a; l1 = np.linalg.norm(e1, axis=1)+1e-12; x2 = (e1*e2).sum(1)/l1; y2 = np.linalg.norm(np.cross(e1, e2), axis=1)/l1; y2 = np.maximum(y2, l1*1e-4)
        s.X = np.zeros((len(I), 3, 2)); s.X[:, 1, 0] = l1; s.X[:, 2, 0] = x2; s.X[:, 2, 1] = y2; s.area = l1*y2/2          # every triangle laid flat on its own
        d = [s.X[:, (k+2) % 3]-s.X[:, (k+1) % 3] for k in range(3)]; s.cot = np.stack([-(d[(k+1) % 3]*d[(k+2) % 3]).sum(1)/(2*s.area) for k in range(3)], 1).clip(.02, 30)          # weight of the side across from corner k
        q = np.sort(np.stack([s.I[:, [1, 2]], s.I[:, [2, 0]], s.I[:, [0, 1]]], 1).reshape(-1, 2), 1); k = q[:, 0]*len(P)+q[:, 1]; _, s.edge = np.unique(k, return_inverse=True); s.edge = s.edge.reshape(-1, 3); s.len = np.zeros(s.edge.max()+1); s.len[s.edge.reshape(-1)] = np.linalg.norm(s.P[q[:, 0]]-s.P[q[:, 1]], axis=1)
    def rim(s, f):
        """the outline of a patch: directed sides that only one of its triangles has, as closed loops of points"""
        e = s.edge[f].reshape(-1); u, c = np.unique(e, return_counts=True); once = np.isin(e, u[c == 1]); t = s.I[f]; a = t[:, [1, 2, 0]].reshape(-1)[once]; b = t[:, [2, 0, 1]].reshape(-1)[once]; nxt = {}; [nxt.setdefault(x, []).append(y) for x, y in zip(a.tolist(), b.tolist())]; L = []
        while nxt:
            x, y = next(iter(nxt.items())); l = [x]; z = y.pop()
            if not y: del nxt[x]
            while z != l[0]:
                l.append(z); y = nxt.get(z)
                if not y: return None, c.max()
                z = y.pop()
                if not y: del nxt[l[-1]]
            L.append(l)
        return L, c.max()
    def flat(s, f, rounds=8, stretch=1.75, wild=.04):
        """lays the triangles f flat, as rigid as possible. None if they fold, overlap or stretch too much"""
        L, most = s.rim(f)
        if not L or most > 2: return None
        v, t = np.unique(s.I[f], return_inverse=True); t = t.reshape(-1, 3); n = len(v); X, cot, A = s.X[f], s.cot[f], s.area[f]
        if len(f) == 1: return v, X[0][np.argsort(t[0])]
        # first guess: angles kept (least squares), two points far apart held
        i, j = t[:, [1, 2, 0]].reshape(-1), t[:, [2, 0, 1]].reshape(-1); w = cot.reshape(-1); r = np.r_[i, j, i, j]; c = np.r_[j, i, i, j]; g = np.r_[-w, -w, w, w]; Lp = csc_matrix((g, (r, c)), (n, n)); q = s.P[v]-s.P[v].mean(0)
        nn = np.cross(s.P[s.I[f, 1]]-s.P[s.I[f, 0]], s.P[s.I[f, 2]]-s.P[s.I[f, 0]]).sum(0); nl = np.linalg.norm(nn); flatness = nl/(2*A.sum()+1e-12)
        if flatness > .55:          # nearly even: seen from straight above
            nn = nn/nl; a = np.cross(nn, [0, 1., 0] if abs(nn[1]) < .9 else [1., 0, 0]); a /= np.linalg.norm(a); b = np.cross(nn, a); U = np.stack([q@a, q@b], 1); e1, e2 = U[t[:, 1]]-U[t[:, 0]], U[t[:, 2]]-U[t[:, 0]]; good = ((e1[:, 0]*e2[:, 1]-e1[:, 1]*e2[:, 0]) > 0).all()
        else: good = False
        if not good:
            k = np.array([x for l in L for x in l]); k = np.searchsorted(v, k); a = k[np.argmax(((q[k]-q[k].mean(0))**2).sum(1))]; b = k[np.argmax(((q[k]-q[a])**2).sum(1))]
            # conformal: |grad u - rot grad v| = 0 on every triangle, in complex numbers
            z = X[..., 0]+1j*X[..., 1]; W = np.stack([z[:, 2]-z[:, 1], z[:, 0]-z[:, 2], z[:, 1]-z[:, 0]], 1)/np.sqrt(2*A)[:, None]; R = np.repeat(np.arange(len(f)), 3); M = csc_matrix((W.reshape(-1), (R, t.reshape(-1))), (len(f), n)); keep = np.ones(n, bool); keep[[a, b]] = False; d = np.linalg.norm(q[a]-q[b]); rhs = -(M[:, [b]]@np.array([d+0j])); K = M[:, keep]; H = (K.conj().T@K).tocsc(); H = H+csc_matrix((np.full(H.shape[0], 1e-9), (np.arange(H.shape[0]),)*2), H.shape)
            try: y = splu(H, permc_spec='MMD_AT_PLUS_A', options=dict(SymmetricMode=True), diag_pivot_thresh=0.).solve(np.asarray(K.conj().T@rhs).reshape(-1))
            except RuntimeError: return None
            x = np.zeros(n, complex); x[b] = d; x[keep] = y; U = np.stack([x.real, x.imag], 1); e1, e2 = U[t[:, 1]]-U[t[:, 0]], U[t[:, 2]]-U[t[:, 0]]; T = (e1[:, 0]*e2[:, 1]-e1[:, 1]*e2[:, 0])
            if T.sum() < 0: U[:, 1] *= -1; T = -T
            if (np.maximum(-T, 0)).sum() > .02*np.abs(T).sum(): return None
            U *= np.sqrt(2*A.sum()/np.abs(T).sum())
        try: lu = splu(Lp+csc_matrix((np.full(n, 1e-7*w.mean()), (np.arange(n),)*2), (n, n)), permc_spec='MMD_AT_PLUS_A', options=dict(SymmetricMode=True), diag_pivot_thresh=0.)
        except RuntimeError: return None
        dX = X[:, [1, 2, 0]]-X[:, [2, 0, 1]]          # the side across from each corner, lying flat
        for _ in range(rounds):          # turn every triangle as it lies now, then let the points settle
            dU = U[t[:, [1, 2, 0]]]-U[t[:, [2, 0, 1]]]; S = np.einsum('tk,tki,tkj->tij', cot, dU, dX); a, b = S[:, 0, 0]+S[:, 1, 1], S[:, 1, 0]-S[:, 0, 1]; h = np.hypot(a, b)+1e-30; co, si = a/h, b/h; D = np.stack([co[:, None]*dX[..., 0]-si[:, None]*dX[..., 1], si[:, None]*dX[..., 0]+co[:, None]*dX[..., 1]], -1)*cot[..., None]; B = np.zeros((n, 2)); np.add.at(B, i, D.reshape(-1, 2)); np.add.at(B, j, -D.reshape(-1, 2)); U = lu.solve(B); U -= U.mean(0)
        # is it good? no folds, no lap over itself, not stretched
        e = np.stack([U[t[:, 1]]-U[t[:, 0]], U[t[:, 2]]-U[t[:, 0]]], -1); x1, x2, y2 = X[:, 1, 0], X[:, 2, 0], X[:, 2, 1]; Ja = e[..., 0]/x1[:, None]; Jb = (e[..., 1]-Ja*x2[:, None])/y2[:, None]; det = Ja[:, 0]*Jb[:, 1]-Ja[:, 1]*Jb[:, 0]; fr = (Ja**2).sum(1)+(Jb**2).sum(1); k = np.sqrt(np.maximum(fr*fr/4-det*det, 0)); s1 = np.sqrt(fr/2+k); s2 = np.sqrt(np.maximum(fr/2-k, 0))*np.sign(det); At = A.sum()
        if (A*(det <= 0)).sum() > 4e-4*At or (A*((s1 > stretch) | (s2 < 1/stretch))).sum() > wild*At: return None
        # laps over itself: the filled outline has to be as large as all triangles together
        lo, hi = U.min(0), U.max(0); g = 240/(hi-lo).max(); m = np.zeros((260, 260), np.uint8); cv2.fillPoly(m, [np.round((U[np.searchsorted(v, l)]-lo)*g*16+8*16).astype(np.int32) for l in L], 1, cv2.LINE_8, 4); full = (A*det).sum()*g*g; per = sum(np.linalg.norm(np.diff(U[np.searchsorted(v, l+l[:1])], axis=0), axis=1).sum() for l in L)*g
        if m.sum()-per*.5 < full-.012*full-.12*per-4 or m.sum()-per*.5 > full+.03*full+.25*per+6 or s.crossed(v, U, L): return None
        return v, U
    @staticmethod
    def crossed(v, U, L):
        """does the outline run across itself anywhere?"""
        i = [np.searchsorted(v, l) for l in L]; a = np.concatenate(i); b = np.concatenate([np.roll(x, -1) for x in i]); A, B = U[a], U[b]; lo, hi = np.minimum(A, B), np.maximum(A, B); g = np.argsort(lo[:, 0]); a, b, A, B, lo, hi = (x[g] for x in (a, b, A, B, lo, hi)); n = len(a); end = np.searchsorted(lo[:, 0], hi[:, 0]); k = np.maximum(end-np.arange(n)-1, 0); p = np.repeat(np.arange(n), k); q = np.arange(len(p))-np.repeat(np.cumsum(k)-k, k)+p+1
        g = (lo[p, 1] < hi[q, 1]) & (lo[q, 1] < hi[p, 1]) & (a[p] != a[q]) & (a[p] != b[q]) & (b[p] != a[q]) & (b[p] != b[q]); p, q = p[g], q[g]; o = lambda P, Q, R: (Q[:, 0]-P[:, 0])*(R[:, 1]-P[:, 1])-(Q[:, 1]-P[:, 1])*(R[:, 0]-P[:, 0]); return bool(((o(A[p], B[p], A[q])*o(A[p], B[p], B[q]) < 0) & (o(A[q], B[q], A[p])*o(A[q], B[q], B[p]) < 0)).any())
    def laps(s, f, v, U, g=700, few=2):
        """which triangles of a patch lie on others, seen in points of the picture (g to a unit)? The smallest set that has to go so that nothing is covered twice"""
        Q = (U-U.min(0))*g+1; w, h = np.ceil(Q.max(0)).astype(int)+2; own = np.full((h, w), -1, np.int32); hit = {}
        for t, c in enumerate(np.searchsorted(v, s.I[f])):
            A, B, C = Q[c]; x0, y0 = np.floor(np.minimum(np.minimum(A, B), C)-.5).astype(int); x1, y1 = np.ceil(np.maximum(np.maximum(A, B), C)+.5).astype(int); d = (B[1]-C[1])*(A[0]-C[0])+(C[0]-B[0])*(A[1]-C[1])
            if abs(d) < 1e-9: continue
            X, Y = np.arange(x0, x1+1)[None]+.5, np.arange(y0, y1+1)[:, None]+.5; a = ((B[1]-C[1])*(X-C[0])+(C[0]-B[0])*(Y-C[1]))/d; b = ((C[1]-A[1])*(X-C[0])+(A[0]-C[0])*(Y-C[1]))/d; ok = (a > 1e-3) & (b > 1e-3) & (a+b < .999); o = own[y0:y1+1, x0:x1+1]
            for z, n in zip(*np.unique(o[ok & (o >= 0)], return_counts=True)): hit[(int(z), t)] = int(n)
            o[ok] = t
        hit = {k: n for k, n in hit.items() if n > few}; out = set()
        while hit:
            score = {}
            for (a, b), n in hit.items(): score[a] = score.get(a, 0)+n; score[b] = score.get(b, 0)+n
            t = max(score, key=lambda t: score[t]/(s.area[f[t]]*g*g+20)); out.add(t); hit = {k: n for k, n in hit.items() if t not in k}
        return np.array(sorted(out), int)
    def pieces(s, f):
        """triangles that hang together by their sides"""
        import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
        n = len(f); e = s.edge[f].reshape(-1); _, e = np.unique(e, return_inverse=True); M = sp.coo_matrix((np.ones(3*n, np.int8), (np.repeat(np.arange(n), 3), e)), (n, e.max()+1)).tocsr(); _, l = cc(M@M.T, directed=False); return [f[l == i] for i in range(l.max()+1)]

def join(s, l, stretch=1.75, wild=.04, say=lambda *a: 0, tries=6000):
    """joins neighbours, the small and closely grown together ones first"""
    F_ = {c: np.nonzero(l == c)[0] for c in range(l.max()+1)}; l = l.copy(); E = {}
    for e, t in zip(s.edge.reshape(-1).tolist(), np.repeat(np.arange(len(l)), 3).tolist()): E.setdefault(e, []).append(t)
    pair = [(t[0], t[1], e) for e, t in E.items() if len(t) == 2]; pt = np.array([(a, b) for a, b, _ in pair]); pl = s.len[np.array([e for *_, e in pair])]; N = {c: {} for c in F_}
    for (a, b), d in zip(l[pt].tolist(), pl.tolist()):
        if a != b: N[a][b] = N[a].get(b, 0)+d; N[b][a] = N[b].get(a, 0)+d
    area = {c: s.area[f].sum() for c, f in F_.items()}; flat = {}; gen = dict.fromkeys(F_, 0); rank = lambda a, b: -N[a][b]/np.sqrt(min(area[a], area[b])+1e-12); H = [(rank(a, b), a, b, 0, 0) for a in N for b in N[a] if a < b]; heapq.heapify(H); n = 0
    while H and n < tries:
        _, a, b, ga, gb = heapq.heappop(H)
        if a not in F_ or b not in F_ or gen[a] != ga or gen[b] != gb: continue
        n += 1; f = np.r_[F_[a], F_[b]]; r = s.flat(f, stretch=stretch, wild=wild)
        if r is None: continue
        if area[a] < area[b]: a, b = b, a
        F_[a] = f; flat[a] = r; del F_[b]; flat.pop(b, None); area[a] += area.pop(b); gen[a] += 1
        for c, d in N.pop(b).items():
            N[c].pop(b, None)
            if c != a: N[a][c] = N[a].get(c, 0)+d; N[c][a] = N[a][c]
        N[a].pop(b, None)
        for c in N[a]: q = (min(a, c), max(a, c)); heapq.heappush(H, (rank(a, c), *q, gen[q[0]], gen[q[1]]))
    say(f'{n} tries, {len(F_)} islands'); return F_, flat

def pack(O, size, gap, cell=2, turns=8):
    """O: islands as (points in units of the picture, loops of point numbers, how large). Finds for each a turn and a place, or None if they do not all fit. Large ones first, each where it touches most and lies lowest"""
    G = size//cell; order = sorted(range(len(O)), key=lambda i: -O[i][2]); out = [None]*len(O); r = gap/cell; k = int(np.ceil(r)); yy, xx = np.mgrid[-k:k+1, -k:k+1]; disk = ((yy**2+xx**2) <= (r+.3)**2).astype(np.uint8); near = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)); full = np.zeros((G, G), np.uint8); b = int(np.ceil(gap/2/cell)); full[:b] = full[G-b:] = 1; full[:, :b] = full[:, G-b:] = 1          # where nothing may stand any more: everything that lies there already, grown by the gap, and half a gap along the border
    for i in order:
        U, L, big = O[i]; best = None; n = turns if big > (6*cell)**2 else 2; edge = np.pad(full, 3, constant_values=1).astype(np.float32); f = edge[3:-3, 3:-3]
        for a in range(n):
            w = np.pi*(2 if n > 2 else 1)*a/n; R = np.array([[np.cos(w), -np.sin(w)], [np.sin(w), np.cos(w)]]); V = U@R.T; lo = V.min(0); V = (V-lo)/cell+1; hi = np.ceil(V.max(0)).astype(int)+2
            if hi.max() > G: continue
            m = np.zeros((hi[1], hi[0]), np.uint8); p = [np.round((V[l]-.5)*16).astype(np.int32) for l in L]; cv2.fillPoly(m, p, 1, cv2.LINE_8, 4); cv2.polylines(m, p, True, 1, 1, cv2.LINE_8, 4); free = cv2.matchTemplate(f, m.astype(np.float32), cv2.TM_CCORR) < .5
            if not free.any(): continue
            ring = cv2.dilate(np.pad(m, 3), near).astype(np.float32); ring[3:-3, 3:-3] -= m; touch = cv2.matchTemplate(edge, ring, cv2.TM_CCORR)/ring.sum(); y, x = np.nonzero(free); q = touch[y, x]-.25*(y+hi[1]+(x+hi[0])*.35)/G; j = int(np.argmax(q))
            if best is None or q[j] > best[0]: best = (q[j], x[j], y[j], m, lo, R)
        if best is None: return None
        _, x, y, m, lo, R = best; g = np.zeros((G, G), np.uint8); g[y:y+m.shape[0], x:x+m.shape[1]] = m; full |= cv2.dilate(g, disk); out[i] = (R, lo, np.array([x+1, y+1])*cell)
    return out

def halves(s, f):
    """cuts a patch in two, from its two ends"""
    c = s.P[s.I[f]].mean(1); a = np.argmax(((c-c.mean(0))**2).sum(1)); a = np.argmax(((c-c[a])**2).sum(1)); b = np.argmax(((c-c[a])**2).sum(1)); side = np.full(len(f), -1); of = {}; [of.setdefault(e, []).append(i) for i, t in enumerate(s.edge[f].tolist()) for e in t]; side[a], side[b] = 0, 1; q = [a, b]
    for t in q:
        for e in s.edge[f[t]].tolist():
            for o in of[e]:
                if side[o] < 0: side[o] = side[t]; q.append(o)
    k = side != 1; return (f[k], f[~k]) if k.any() and not k.all() else (f[:len(f)//2], f[len(f)//2:])

def unfold(P, I, size=1024, gap=8, weight=None, stretch=1.75, wild=.04, say=lambda *a: 0):
    s = Skin(P, I); l = _scraps(P, I); F_, flat = join(s, l, stretch, wild, lambda *a: say(f'{l.max()+1} scraps,', *a)); O = []; cut = 0; todo = [(f, flat.get(c)) for c, f in F_.items()]; weight = np.ones(len(I)) if weight is None else weight
    while todo:
        f, r = todo.pop(); r = r or s.flat(f, stretch=6., wild=.3)
        if r is None: todo += [(h, None) for h in halves(s, f)]; continue          # does not lie flat in one piece
        v, U = r; b = s.laps(f, v, U)
        if len(b) and len(b) < len(f): cut += len(b); keep = np.ones(len(f), bool); keep[b] = False; todo += [(h, None) for g in (f[keep], f[~keep]) for h in s.pieces(g)]; continue          # what lies on top of other parts goes elsewhere
        k = float((weight[f]*s.area[f]).sum()/s.area[f].sum()); O.append((U*k, [np.searchsorted(v, x) for x in s.rim(f)[0]], s.area[f].sum()*k*k, f, v))
    A = sum(o[2] for o in O); k = .60*size/np.sqrt(A); at = lambda k, cell: pack([(U*k, L, a*k*k) for U, L, a, *_ in O], size, gap, cell); lo, hi, best = 0, 9e9, None
    for cell, step, end in ((4, 1.12, 1.02), (2, 1.05, 1.014)):          # how dense may they lie? first roughly, then well
        if best: hi = 9e9
        while hi/max(lo, 1e-9) > end:
            r = at(k, cell)
            if r: lo, best = k, (r, k)
            else: hi = k
            k = lo*step if hi > 1e9 else hi/step if lo == 0 else (lo+hi)/2
    r, k = best; J = np.zeros_like(s.I); m, V = [], []; n = 0
    for (U, L, _, f, v), (R, o, a) in zip(O, r): J[f] = np.searchsorted(v, s.I[f])+n; m.append(v); V.append(((U*k)@R.T-o+a)/size); n += len(v)
    m, V = np.concatenate(m), np.concatenate(V); say(f'{len(O)} islands ({cut} triangles moved off others), {len(m)} points, {k*k*A/size**2*100:.0f} % of the picture used, {k:.0f} points to a unit'); return m, J.astype(np.uint32), V.astype(np.float32)
