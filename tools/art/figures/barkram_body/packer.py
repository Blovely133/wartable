"""lays flat pieces close together in one square picture: the largest first, each turned eight ways, to the lowest free place where it fits; small ones fall into the gaps between the large"""
import numpy as np, numba as nb, cv2, time
@nb.njit(cache=True, fastmath=True)
def place(occ, ys, xs, h, w, n):
    """the lowest and then leftmost place where none of these cells is taken: row, column, or -1. occ: rows of 64 cells a word"""
    W = occ.shape[1]; hit = np.empty(W, np.uint64)
    for y in range(n-h+1):
        hit[:] = 0; full = False
        for i in range(len(ys)):
            r = occ[y+ys[i]]; q = xs[i] >> 6; s = np.uint64(xs[i] & 63); t = np.uint64(64)-s
            if s == 0:
                for k in range(W-q): hit[k] |= r[k+q]
            else:
                for k in range(W-q-1): hit[k] |= (r[k+q] >> s) | (r[k+q+1] << t)
                hit[W-1-q] |= r[W-1] >> s
            if i % 32 == 31:
                full = True
                for k in range(W):
                    if hit[k] != np.uint64(0xFFFFFFFFFFFFFFFF): full = False; break
                if full: break
        if full: continue
        for k in range(W):
            if hit[k] != np.uint64(0xFFFFFFFFFFFFFFFF):
                for b in range(64):
                    if not (hit[k] >> np.uint64(b)) & np.uint64(1):
                        x = k*64+b
                        if x+w <= n: return y, x
                        break
    return -1, -1
@nb.njit(cache=True)
def put(occ, m, y, x):
    for i in range(m.shape[0]):
        for j in range(m.shape[1]):
            if m[i, j]: q = x+j; occ[y+i, q >> 6] |= np.uint64(1) << np.uint64(q & 63)
def pack(U, F, lab, k, dens, size=2048, cell=2, gap=2, turns=8, say=None):
    """U: points of flat pieces in metres, F: triangles, lab: whose point each is, k: how many pieces, dens: points of the picture on a metre. Where every point lies (in points of the picture), or None if it does not fit"""
    n = size//cell; occ = np.zeros((n, n//64), np.uint64); out = np.zeros_like(U); c = lab[F[:, 0]]; o = np.argsort(c, kind='stable'); st = np.searchsorted(c[o], np.arange(k+1)); q = np.argsort(lab, kind='stable'); sq = np.searchsorted(lab[q], np.arange(k+1)); e, f = U[F[:, 1]]-U[F[:, 0]], U[F[:, 2]]-U[F[:, 0]]; size_ = np.zeros(k)
    base = []
    for i in range(k):
        p = q[sq[i]:sq[i+1]]; (_, (a, b), ang) = cv2.minAreaRect(U[p].astype(np.float32)); base.append(np.radians(ang)); size_[i] = max(a, b)*1.0+min(a, b)*.6
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*gap+1, 2*gap+1)); top = 0
    for i in np.argsort(-size_):
        p = q[sq[i]:sq[i+1]]; tri = F[o[st[i]:st[i+1]]]; best = None
        for t in range(turns):
            a = -base[i]+t*2*np.pi/turns; R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]); v = (U[p]@R.T)*dens; lo = v.min(0); v = v-lo+gap*cell+.5*cell; w, h = np.ceil(v.max(0)/cell).astype(int)+gap+1
            if w > n or h > n: continue
            m = np.zeros((h, w), np.uint8); idx = np.searchsorted(p, tri) if (np.diff(p) > 0).all() else None; z = np.round(v[idx]/cell*256-128).astype(np.int32); 
            for g in z: cv2.fillConvexPoly(m, g, 1, cv2.LINE_8, 8); cv2.polylines(m, [g], True, 1, 1, cv2.LINE_8, 8)
            fat = cv2.dilate(m, ker); inn = cv2.erode(fat, np.ones((3, 3), np.uint8), borderValue=0); rim = (fat > 0) & (inn == 0); g_ = np.zeros_like(rim); g_[::4, ::4] = True; rim |= g_ & (fat > 0); ys, xs = np.nonzero(rim); r = np.random.default_rng(1).permutation(len(ys)); y, x = place(occ, ys[r].astype(np.int64), xs[r].astype(np.int64), h, w, n)
            if y >= 0:
                s = (y+h)*1.0+.02*x
                if best is None or s < best[0]: best = (s, y, x, m, v)
        if best is None: return None, i
        _, y, x, m, v = best; put(occ, m, y, x); out[p] = v+np.array([x, y])*cell; top = max(top, y+m.shape[0])
    return out, top*cell
