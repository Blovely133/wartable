"""Mossback, the stone troll of the big camps: a walking boulder with a burning face low in its front, mushrooms on top, one thin clawed arm and one gigantic stone fist with fire in its cracks (on his right hand, bone hand_r).
Everything about him is measured on the sculpt in its own units, from the middle of his feet: x to his left, y up from the soles, z forward. U() turns such a place into metres.
Stone does not stretch, so fist, arms and the moss on his shoulders are pieces of their own that slide over one another, each on one bone. Only the bark skirt swings."""
import sys, os, pickle; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import figure, paths
from figure import *
from far import lost
from scipy.sparse.csgraph import dijkstra, connected_components
E22 = np.eye(len(BONES), dtype=np.float32); I = IDX; interp = np.interp
F = Figure('brute', 2.6, 'm'); b = F.body('body.glb', skull=.919, tris=2950); K, MID, DZ = F.k, .0205, 0.
b.S += v3((F.off[0]-MID)*K, 0, DZ-F.dz); F.off[0] = MID; F.dz = DZ; b.P = b.S.copy(); b.views(F.lib)
U = lambda x, y, z: v3(x*K, y*K, z*K+DZ)
def units(p): return (p-v3(0, 0, DZ))/K
REACH = .045                                                                # how much longer his heavy arm is than in the drawing: with it the fist hangs beside his leg, a hand's breadth above the ground
# ---------------------------------------------------------------- his joints, all where they are: nothing has to be straightened. The hips' own point lies low, so that his short legs take short steps
def joints(**j):
    J = {}
    for k, p in j.items():
        if k in SIDED: J[k+'_l'], J[k+'_r'] = U(*p), U(-p[0], *p[1:])
        else: J[k] = U(*p)
    return J
F.Js = joints(pelvis=(0, .152, -.004), spine_01=(0, .212, -.012), spine_02=(0, .250, -.012), spine_03=(0, .292, -.012), neck_01=(0, .372, .030), Head=(0, .388, .062), clavicle_l=(.060, .418, -.030), clavicle_r=(-.050, .400, -.020), upperarm_l=(.180, .420, -.040), upperarm_r=(-.152, .388, -.012), lowerarm_l=(.255, .420, -.040), lowerarm_r=(-.208, .388, -.008), hand_l=(.330, .420, -.033), hand_r=(-.214-REACH, .388, -.004), thigh=(.083, .188, -.004), calf=(.083, .112, .002), foot=(.083, .046, -.016), ball=(.083, .010, .034))
F.D = {k: v.copy() for k, v in F.Js.items()}; F.M = {k: np.eye(3) for k in BONES}; F.nb = len(BONES)
# ---------------------------------------------------------------- tools only he needs
def lay(p):
    """lays the drawings on once more. The common rule keeps them away from every nook for a hand's breadth, and rock is all nooks: here a nook is only a nook when most of what lies round it is hidden as well"""
    a, N = p.place(p.S), p.normals(p.S, 1); N2 = unit(blur(p, N, 3))
    for q_ in p.pics: gx, gy, vis, cs = p.sees(q_, a, N2, p.zb[q_['name']], 1024); on = p.soften(vis, 4) > .5; m = grab(q_['mask'], gx, gy); w = np.clip((cs-.12)/.55, 0, 1)**1.4*np.clip(m*1.6-.6, 0, 1)*on*q_['w']; p.vw[q_['name']] = (p.soften(w, 5)*np.clip(m*1.6-.6, 0, 1)*on).astype(np.float32)
def keepviews(p):
    """settles which picture paints what while the sculpt is still whole, and carries that along when points are thrown away"""
    p.weigh(); lay(p); u_ = -units(p.S)[:, 0]; p.vw['right'] *= u_ < .205; old = p.drop          # the picture of his right side shows an older fist
    def drop(bad): u = old(bad); p.vw = {k: w[u] for k, w in p.vw.items()}; return u
    p.drop = drop; return p
def keep(p, f): p.F, p.C = p.F[f], p.C[f]; p.kept = p.drop(np.zeros(len(p.S), bool)); return p
def piece(name, f, tris, texel=1.):
    """some of the body's triangles become a part of their own"""
    u, i = np.unique(b.F[f], return_inverse=True); p = Part(name, tris=tris, texel=texel, data={**{k: getattr(b, k)[u].copy() for k in ('S', 'P', 'col', 'rou', 'met')}, 'F': i.reshape(-1, 3), 'C': b.C[f], 'base': b.base, 'mr': b.mr}); p.pics, p.place, p.D, p.t, p.half = b.pics, b.place, b.D, b.t, b.half; p.vw = {k: w[u] for k, w in b.vw.items()}; p.zb, p.gain, p.vgain, p.was = b.zb, b.gain, b.vgain, u; F.parts.append(p); return p
def finer(p):
    """every triangle becomes four"""
    f = p.F; n = len(p.S); e, i = np.unique(np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1), axis=0, return_inverse=True); x, y, z = n+i.reshape(3, -1); a, c, d = f.T; q = lambda *k: np.stack(k, 1); p.F = np.concatenate([q(a, x, z), q(x, c, y), q(z, y, d), q(x, y, z)]); A, B, C = p.C.transpose(1, 0, 2); X, Y, Z = (A+B)/2, (B+C)/2, (C+A)/2; p.C = np.concatenate([q(A, X, Z), q(X, B, Y), q(Z, Y, C), q(X, Y, Z)])
    for k in ('S', 'P', 'col', 'rou', 'met'): v = getattr(p, k); setattr(p, k, np.concatenate([v, (v[e[:, 0]]+v[e[:, 1]])/2]))
    p._A = None; return p
def border(p):
    """the open edges of a part, running the way its triangles run"""
    e = np.concatenate([p.F[:, [0, 1]], p.F[:, [1, 2]], p.F[:, [2, 0]]]); c = np.concatenate([p.C[:, [0, 1]], p.C[:, [1, 2]], p.C[:, [2, 0]]]); _, i, n = np.unique(np.sort(e, 1), axis=0, return_inverse=True, return_counts=True); o = n[i.ravel()] == 1; return e[o], c[o]
def hem(p, to, near=None, dark=None):
    """closes the open edges of a part inwards: from every edge a strip runs to where to() puts it, out of sight. near: only the edges where this mask over the points is true. dark: the colour of the strip's inner rim"""
    e, c = border(p)
    if near is not None: k = near[e].all(1); e, c = e[k], c[k]
    u, i = np.unique(e, return_inverse=True); i = i.reshape(-1, 2)+len(p.S); p.F = np.concatenate([p.F, np.stack([e[:, 1], e[:, 0], i[:, 0]], 1), np.stack([e[:, 1], i[:, 0], i[:, 1]], 1)]); p.C = np.concatenate([p.C, np.stack([c[:, 1], c[:, 0], c[:, 0]], 1), np.stack([c[:, 1], c[:, 0], c[:, 1]], 1)]); new = to(p.P[u])
    for k in ('S', 'col', 'rou', 'met', 'W', 'glow', 'tint'):
        if getattr(p, k, None) is not None: v = getattr(p, k); setattr(p, k, np.concatenate([v, v[u]]))
    p.P = np.concatenate([p.P, new]); p.S[-len(u):] += (new-p.P[u])*.02; p._A = None
    if dark is not None:
        if getattr(p, 'tint', None) is None: p.tint = np.zeros((len(p.S), 4), np.float32)
        p.tint[-len(u):] = (*dark, 1.)
    if getattr(p, 'vw', None) is not None: p.vw = {k: np.concatenate([w, w[u]]) for k, w in p.vw.items()}
    return p
def trim(p, n=10, hold=None):
    """smooths the open edges of a part, which were cut along the sculpt's own small triangles. hold: points that stay, because another part ends there too"""
    e, _ = border(p); m = len(p.P); A = sparse.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (m, m)).tocsr(); A = A+A.T; d = np.asarray(A.sum(1)).ravel(); on = (d > 0) & (True if hold is None else ~hold)
    for _ in range(n): p.P[on] = .5*p.P[on]+.5*(A@p.P)[on]/d[on, None]
    return p
def loft(rings, m=22):
    """a closed solid through rings: (middle, half axis, other half axis, the place it shrinks towards), each a 3-vector"""
    t = np.linspace(0, 2*np.pi, m, endpoint=False)[:, None]; n = len(rings); V = np.concatenate([c+np.cos(t)*u+np.sin(t)*v for c, u, v, _ in rings]+[rings[0][0][None], rings[-1][0][None]]); C = np.concatenate([np.tile(o, (m, 1)) for _, _, _, o in rings]+[rings[0][3][None], rings[-1][3][None]]); i = np.arange(m); j = (i+1) % m; T = [np.concatenate([np.stack([k*m+i, k*m+j, k*m+m+j], 1), np.stack([k*m+i, k*m+m+j, k*m+m+i], 1)]) for k in range(n-1)]; T += [np.stack([np.full(m, n*m), j, i], 1), np.stack([np.full(m, n*m+1), (n-1)*m+i, (n-1)*m+j], 1)]; T = np.concatenate(T); a = V[T]
    return V, T if np.einsum('ij,ij->', a[:, 0]-V.mean(0), np.cross(a[:, 1]-V.mean(0), a[:, 2]-V.mean(0))) > 0 else T[:, ::-1], C
def pill(a, b_, ra, rb, wide=(1., 1.), up=(0, 1, 0), k=7, flat=(1., 1.), m=36, n=9):
    """a rounded core from a to b_: half a ball at each end. wide: how much thicker it is across, along `up` and beside it. flat: how far the two ends bulge"""
    a, b_ = v3(*a), v3(*b_); d = b_-a if np.linalg.norm(b_-a) > 1e-6 else v3(1e-5, 0, 0); d = unit(d); u = unit(v3(*up)-d*(v3(*up)@d)); w = np.cross(d, u); R = []
    for i in range(k): t = math.pi/2*(1-(i+.35)/k); R.append((a-d*ra*flat[0]*math.sin(t), u*ra*math.cos(t)*wide[0], w*ra*math.cos(t)*wide[1], a))
    for i in range(1, n): t = i/n; r = ra+(rb-ra)*t; R.append((a+(b_-a)*t, u*r*wide[0], w*r*wide[1], a+(b_-a)*t))
    for i in range(k): t = math.pi/2*((i+.35)/k); R.append((b_+d*rb*flat[1]*math.sin(t), u*rb*math.cos(t)*wide[0], w*rb*math.cos(t)*wide[1], b_))
    return loft(R, m)
def hew(q, seed, n=26, deep=(.03, .13)):
    """cuts flat faces into a rounded core, as if with a chisel"""
    V, _, C = q; r = np.random.default_rng(seed); d = unit(sphere(n)+r.normal(0, .2, (n, 3))).T; top, mid = (V@d).max(0), (C@d).max(0); lim = mid+(top-mid)*(1-r.uniform(*deep, n)); a = (V-C)@d; t = np.where(a > 1e-6, (lim-C@d)/np.maximum(a, 1e-6), 9.).min(1); return C+(V-C)*np.minimum(1, t)[:, None]
def sample(m, n):
    """n places on the faces of a mask: where, which way they look, and their colours"""
    k = np.nonzero(m[b.F].all(1))[0]; a = b.S[b.F[k]]; ar = np.linalg.norm(np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0]), axis=1); r = np.random.default_rng(5); f = k[r.choice(len(k), n, p=ar/ar.sum())]; w = r.dirichlet((1, 1, 1), n); return mix(b.S, b, f, w), unit(mix(b.normals(b.S, 1), b, f, w)), b.look(np.einsum('nki,nk->ni', b.C[f], w))
def solid(name, V, T, tris, texel, D):
    """a new part out of loose solids, coloured like the nearest of the places in D = (where, which way, colours)"""
    n = len(V); p = Part(name, tris=tris, texel=texel, data=dict(S=V, P=V.copy(), F=T, C=np.zeros((len(T), 3, 2)), col=np.zeros((n, 3)), rou=np.full(n, .8), met=np.zeros(n), base=np.full((8, 8, 3), .5, np.float32), mr=np.full((8, 8, 3), .5, np.float32))); p.donor = b; p.donorS, p.donorN, p.donorC = D; p.col = p.donorC[cKDTree(p.donorS).query(V)[1]][:, :3]; F.parts.append(p); return p
def nearest(G, src):
    """gives every point the number of the seed with the shortest way to it"""
    _, _, s = dijkstra(G, directed=False, indices=src, min_only=True, return_predecessors=True); m = np.full(G.shape[0]+1, -1); m[src] = np.arange(len(src)); return m[s]
def blur(p, v, n): return np.stack([p.soften(v[:, i], n) for i in range(v.shape[1])], 1)
def tie(p, bone): p.W = np.tile(E22[I[bone]], (len(p.S), 1)); return p
def hsv(c): h = cv2.cvtColor(np.clip(c, 0, 1).astype(np.float32).reshape(-1, 1, 3), cv2.COLOR_RGB2HSV).reshape(c.shape); return h[..., 0]/360, h[..., 1], h[..., 2]
def whole(f):
    """a mask over the body's triangles without its small loose scraps"""
    g = b.F[f]; n = len(b.S); lb = connected_components(sparse.coo_matrix((np.ones(2*len(g)), (g[:, :2].ravel(), g[:, 1:].ravel())), (n, n)), False)[1][g[:, 0]]; f = f.copy(); f[f] = np.bincount(lb)[lb] > .02*len(g); return f
def unfold(V, T, N, size, pad=3):
    """lays the surface flat on its picture. At the creases of rock that breaks into hundreds of scraps of one or two triangles, and each of them wastes a rim of picture: so the scraps are folded out flat onto a neighbour, like a paper model, wherever nothing lies there yet"""
    import xatlas
    def pack(add, pad, slow=False): a = xatlas.Atlas(); add(a); c = xatlas.ChartOptions(); c.max_iterations, c.normal_deviation_weight, c.roundness_weight, c.straightness_weight, c.max_cost = 3, 1.6, .02, 4., 3.; k = xatlas.PackOptions(); k.padding, k.resolution, k.bilinear, k.blockAlign, k.bruteForce = pad, size, True, False, slow; a.generate(c, k); assert a.atlas_count == 1, 'more than one page'; return a
    a = pack(lambda a: a.add_mesh(V.astype(np.float32), T.astype(np.uint32), N.astype(np.float32)), 5); _, i, uv = a[0]; i = i.astype(int); X = (uv*[a.width, a.height])[i]@np.array([1, 1j]); n = len(T); lb = connected_components(sparse.coo_matrix((np.ones(2*n), (i[:, :2].ravel(), i[:, 1:].ravel())), (len(uv),)*2), False)[1][i[:, 0]]; was = lb.max()+1; turn = np.bincount(lb, ((X[:, 1]-X[:, 0]).conj()*(X[:, 2]-X[:, 0])).imag) < 0; X = np.where(turn[lb][:, None], X.conj(), X)          # all of them the right way up
    e = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1); o = np.lexsort(e.T[::-1]); k = np.nonzero((e[o[1:]] == e[o[:-1]]).all(1))[0]; pairs = np.stack([o[k] % n, o[k+1] % n], 1); ends = e[o[k]]; long = np.linalg.norm(V[ends[:, 0]]-V[ends[:, 1]], axis=1); at = lambda f, v: X[f, np.argmax(T[f] == v)]; by = [[] for _ in range(n)]
    for j, (f, g) in enumerate(pairs): by[f].append((j, g)); by[g].append((j, f))
    def free(A, a_, B, b_):
        """whether triangles A leave 3 texels to all triangles B. Only those that share a corner may touch"""
        gap = np.full((len(A), len(B)), -1e9)
        for P in (A[:, None, :], np.broadcast_to(B[None], (len(A),)+B.shape)):
            for s in range(3): d = P[..., (s+1) % 3]-P[..., s]; d = d/np.maximum(np.abs(d), 1e-9)*1j; p, q = ((np.conj(d)[..., None]*Z).real for Z in (A[:, None, :], B[None])); gap = np.maximum(gap, np.maximum(q.min(2)-p.max(2), p.min(2)-q.max(2)))
        return (gap > np.where((a_[:, None, :, None] == b_[None, :, None, :]).any((2, 3)), -.25, 3.)).all()
    for most in (1, 2, 4, 8, 16, 32, 64):
        size_ = np.bincount(lb); mine = {c: np.nonzero(lb == c)[0] for c in np.nonzero((size_ > 0) & (size_ <= most))[0]}
        for c, m in mine.items():
            m = np.nonzero(lb == c)[0]
            if not 0 < len(m) <= most: continue
            for j, f, g in sorted(((j, f, g) for f in m for j, g in by[f] if lb[g] != c), key=lambda t: -long[t[0]])[:8]:
                p, q = ends[j]; p0, q0, p1, q1 = at(f, p), at(f, q), at(g, p), at(g, q); z = (q1-p1)/(q0-p0) if abs(q0-p0) > 1e-6 else 0
                if not .8 < abs(z) < 1.25: continue
                Y = p1+(X[m]-p0)*z; h = np.nonzero(lb == lb[g])[0]
                if len(h)+len(m) < 400 and free(Y, T[m], X[h], T[h]): X[m] = Y; lb[m] = lb[g]; break
    _, lb = np.unique(lb, return_inverse=True); lb = lb.ravel(); lo = np.full(lb.max()+1, np.inf+0j); w = math.ceil(math.sqrt(len(lo))); L = lambda f: np.array([f(X[lb == c]) for c in range(len(lo))]); x0, y0 = L(lambda q: q.real.min()), L(lambda q: q.imag.min()); X = X-(x0+1j*y0)[lb][:, None]; step_ = np.abs(X.real).max()+np.abs(X.imag).max()+9; X = X+((lb % w)+1j*(lb//w))[:, None]*step_
    key = np.stack([T.ravel(), lb.repeat(3), np.round(X.real.ravel()*16), np.round(X.imag.ravel()*16)], 1).astype(np.int64); _, first, i = np.unique(key, axis=0, return_index=True, return_inverse=True); xy = X.ravel()[first]; a = pack(lambda a: a.add_uv_mesh(np.stack([xy.real, xy.imag], 1).astype(np.float32), i.reshape(-1, 3).astype(np.uint32)), pad, True); vm, i, uv = a[0]; say(f'picture: {was} pieces, joined to {a.chart_count}, filled {a.utilization:.2f}'); return T.ravel()[first][vm.astype(int)], i.astype(int), uv
# ---------------------------------------------------------------- which place belongs to what
keepviews(b); q = units(b.S); x, y, z = q.T; ax, u = np.abs(x), -x; h, sa, v = b.hsv(); lab, c = b.pieces(); fist = lab == np.argmin(c); green = (h > .17) & (h < .43) & (sa > .36)
most = lambda m: m[b.F].sum(1) >= 2
def strips():
    """the sculpted skirt: whatever cannot be seen from inside his legs and hips has something in front of it, so it hangs outside"""
    from trimesh.ray.ray_pyembree import RayMeshIntersector; ray = RayMeshIntersector(trimesh.Trimesh(q, b.F, process=False)); ix = np.nonzero((y > .085) & (y < .203) & ~fist)[0]; ok = np.zeros(len(q), bool)
    for x0, z0, low in ((.083, -.005, 0), (-.083, -.005, 0), (0, 0, .159)): o = np.stack([np.full(len(ix), x0), y[ix], np.full(len(ix), z0)], 1); d = q[ix]-o; L = np.linalg.norm(d, axis=1); at, i, _ = ray.intersects_location(o, d/L[:, None], multiple_hits=False); t = np.full(len(ix), 9.); t[i] = np.linalg.norm(at-o[i], axis=1); ok[ix] |= (t > L-.0025) & (y[ix] > low)
    m = np.zeros(len(q), bool); m[ix] = ~ok[ix]; return m | (y > .10) & (y < .1935) & (ax > .112) & ((h < .075) | (h > .96)) & (sa > .60)
skirt = strips(); say('skirt', int(skirt.sum()))
# ---------------------------------------------------------------- the fist. The sculpt's front is good stone, its back an egg with cracks painted on. The back is hewn into slabs that end at those cracks, the cracks are cut in, the moss is laid on thick
fs = finer(piece('fist', fist[b.F].all(1), 2400, 1.35)); fs.vw = None; fs.pics = [dict(p) for p in b.pics if p['name'] in ('front', 'back')]
p = fs.pics[0]; n_ = len(p['img']); im, m = (cv2.warpAffine(cv2.GaussianBlur(cv2.imread(F.lib+f).astype(np.float32)/255, (0, 0), 1.2), np.float32([[.316, 0, 29.7], [0, .316, 369.9]]), (n_, n_)) for f in ('/fist_front.png', '/m_fist_front.png')); m = np.clip(cv2.erode(m[..., :1], np.ones((5, 5)))*2-1, 0, 1)[..., None]; p['img'] = p['img']*(1-m)+im[..., ::-1]*m          # the zoomed drawing of the fist shows all its cracks
p = fs.pics[1]; ctr, big = np.array([1110., 604.]), np.array([1.10, 1.05]); A = np.array([[1/big[0], 0, ctr[0]*(1-1/big[0])], [0, 1/big[1], ctr[1]*(1-1/big[1])], [0, 0, 1]]); p['M'] = (np.vstack([p['M'], [0, 0, 1]])@np.linalg.inv(A))[:2]          # the painted back is a little smaller than the sculpted one
fs.weigh(); lay(fs); N0 = fs.normals(fs.S, 1); n0 = unit(blur(fs, N0, 40)); seen = {}
def ways(im):
    """the glowing lines of a picture: how deep a groove each place lies in, and whether it is moss"""
    h, s, v = hsv(im); m = np.uint8((h > .040) & (h < .155) & (s > .60) & (v > .72)); k, l, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8); m = np.uint8(np.isin(l, [i for i in range(1, k) if st[i, 4] > 40])); wide = cv2.dilate(cv2.distanceTransform(m, cv2.DIST_L2, 5), np.ones((13, 13), np.uint8)); d = cv2.distanceTransform(1-m, cv2.DIST_L2, 5); w = 7+1.1*wide; return np.clip(1-d/w, 0, 1)*np.clip(.30+wide/6, 0, 1), np.float32((h > .17) & (h < .43) & (s > .36) & (v > .10))
for p in fs.pics: gx, gy, vis, cs = fs.sees(p, fs.place(fs.S), N0, fs.zb[p['name']], 1024); g, m = (grab(np.float32(a), gx, gy) for a in ways(p['img'])); seen[p['name']] = (g, m, step(cs, .08, .35)*fs.soften(vis, 2))
(gf, mf, wf), (gb, mb, wb) = seen['front'], seen['back']; side = np.clip(1-wf-wb, 0, 1); h_, s_, v_ = fs.hsv(); groove = np.maximum(gf*wf, gb*wb); moss = fs.soften(np.where(side > .5, (h_ > .17) & (h_ < .43) & (s_ > .36), (mf*wf+mb*wb) > .5*(wf+wb)), 5)
nz = n0[:, 2]; zone = step(nz, .52, .22)*(1-step(moss, .35, .65)); f_ = fs.F; e = np.concatenate([f_[:, [0, 1]], f_[:, [1, 2]], f_[:, [2, 0]]]); L = np.linalg.norm(fs.S[e[:, 0]]-fs.S[e[:, 1]], axis=1); G = sparse.coo_matrix((L*(1+60*np.maximum(groove[e[:, 0]], groove[e[:, 1]]))+1e-6, (e[:, 0], e[:, 1])), (len(fs.S),)*2).tocsr(); G = G.maximum(G.T)
r = np.random.default_rng(11); src = []; far_ = np.full(len(fs.S), 9.); cand = np.nonzero((nz < .6) & (groove < .05))[0]; q = fs.S[cand]
for i in r.permutation(len(cand)):          # one slab for every hand's breadth or two, none of them alike
    if all(np.linalg.norm(q[i]-fs.S[j]) > r.uniform(.20, .34) for j in src): src.append(cand[i])
    if len(src) > 60: break
slab = nearest(G, np.array(src)); k = len(src); cnt = np.bincount(slab, minlength=k)[:, None]; mean = lambda a: np.stack([np.bincount(slab, a[:, i], k) for i in range(3)], 1)/np.maximum(cnt, 1); nn = unit(unit(mean(n0))+r.normal(0, .07, (k, 3))); off = (mean(fs.S)*nn).sum(1)+r.uniform(-.010, .006, k); pair = np.unique(np.sort(slab[e], 1), axis=0); near_ = [[i] for i in range(k)]
for i, j in pair:
    if i != j: near_[i].append(j); near_[j].append(i)
cut = np.zeros(len(fs.S))
for i in range(k):
    m = np.nonzero(slab == i)[0]
    if len(m): dn = n0[m]@nn[near_[i]].T; t = np.where(dn > .35, (off[near_[i]]-fs.S[m]@nn[near_[i]].T)/np.maximum(dn, 1e-3), 9.); cut[m] = np.clip(np.minimum(t.min(1), t[:, 0]+.0), -.055, .026)
say('slabs', k, 'cut', np.percentile(cut, [5, 50, 95]).round(3)); fs.P = fs.S+n0*(cut*zone)[:, None]
fs.moss = fs.soften(moss > .5, 16); thick = .026*np.sqrt(np.clip((fs.moss-.42)/.5, 0, 1))*step(nz, .45, .10); fs.P += n0*(thick-.036*groove*(1-step(moss, .4, .7)))[:, None]; tie(fs, 'hand_r'); fs.glow = np.zeros(len(fs.S)); fs.slab = slab
a, w_ = np.radians(-6), F.Js['hand_r']; TURN = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])@np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
def hung(p):
    """the fist hangs a little further out than drawn and turned six degrees away from him, so that it swings past his leg"""
    return (p+v3(-REACH, .020, -.008)*K-w_)@TURN.T+w_
fs.P = hung(fs.P)
# ---------------------------------------------------------------- the shoulders. The moss lies on them like a saddle and goes with the collar bone. Under it a round joint of bark turns with the arm, then an elbow, then the ring of vines that holds the fist
def patch(m, at):
    """the one connected piece of a mask that is nearest to a place"""
    i = np.nonzero(m)[0]; s = np.zeros(len(m), bool); s[i[np.linalg.norm(q[i]-v3(*at), axis=1).argmin()]] = True; return b.grow(s, m)
q = units(b.S); wood = ((h < .098) | (h > .95)) & (sa > .42); at = lambda k: units(F.Js[k]); JR, JL = at('upperarm_r'), at('upperarm_l')
pads = dict(r=patch(green & (u > .092) & (u < .240) & (y > .362) & (y < .532) & (z < .070), (-.19, .50, 0)), l=patch(green & (x > .096) & (x < .250) & (y > .362) & (y < .538) & (z < .070), (.19, .51, -.03))); pads = {k: b.soften(m, 4) > .5 for k, m in pads.items()}
tube = np.hypot(y-.383, z+.001) < .066; ring = ~fist & (u > .2145) & (u < .30) & tube; hand = x > .3275; fore = b.soften((x > .2415) & (x <= .3275), 5) > .5; fore &= ~hand
arm = ~fist & ~ring & ~hand & ~fore & ~pads['r'] & ~pads['l'] & (y > .30) & (y < .53) & ((ax > .1865) | (ax > .145) & wood & (y > .315) & (y < .475)) | ~fist & (u > .2145) & ~tube & (y < .5) & ~pads['r']; arm = b.soften(arm, 3) > .5
grey = (sa < .40) & ~green & (y > .30) & (y < .56) & (z < .075); BARK = sample(wood & (x > .238) & (x < .280) & (y > .355) & (y < .475), 60000); ROCK = {sd: sample(grey & (ax > .08) & (x*sg > 0), 40000) for sd, sg in (('r', -1), ('l', 1))}; fp = {k: most(m) for k, m in dict(pads, ring=ring, hand=hand, fore=fore).items()}; gone = most(arm | fist | skirt) | np.any(list(fp.values()), 0) | arm[b.F].any(1)
near_s = (ax > .085) & (y > .28) & (y < .57); hole = np.zeros(len(q)); hole[b.F[gone].ravel()] = 1; gone |= most((b.soften(hole, 14) > .40) & near_s & (hole < .5)) & ~np.any(list(fp.values()), 0)          # thin tongues of stone between two holes go as well
P = {k: piece(n, fp[k] & ~most(fist), t, w) for k, n, t, w in (('r', 'moss_r', 260, 1.), ('l', 'moss_l', 260, 1.), ('ring', 'ring', 180, 1.), ('fore', 'fore', 220, 1.), ('hand', 'hand', 540, 1.3))}
INK = np.float32([.085, .072, .055])
def heart(sd, R, near_, gap=.013):
    """the boulder under the moss of one shoulder. Seen from the joint of the collar bone it reaches almost to the old surface, so that the moss can slide over it and never shows a hole"""
    from trimesh.ray.ray_pyembree import RayMeshIntersector; c = at('clavicle_'+sd); g = trimesh.creation.icosphere(subdivisions=4); D = unit(g.vertices); f = b.F[~most(arm | ring | fore | hand | fist)]; ray = RayMeshIntersector(trimesh.Trimesh(q, f, process=False)); at_, i, j = ray.intersects_location(np.tile(c, (len(D), 1)), D, multiple_hits=False); d = np.full(len(D), R); d[i] = np.minimum(np.linalg.norm(at_-c, axis=1), .21)-np.where(pads[sd][f[j]].all(1), gap, .034); d = np.where(D@D.T > math.cos(math.radians(near_)), d[None], 9.).min(1); say('heart', sd, np.percentile(d, [5, 25, 50, 75, 95]).round(3))
    return c+D*d[:, None], np.asarray(g.faces), np.tile(c, (len(D), 1))
HEART = dict(r=heart('r', .135, 11), l=heart('l', .135, 7))
gone |= ~whole(~gone); stay = np.zeros(len(q), bool); stay[b.F[~gone].ravel()] = True; RIM = []
for sd, c in (('r', JR), ('l', JL)):          # along its upper rim the moss stays with the chest, further out it goes with the collar bone
    p = P[sd]; on = stay[p.was]; RIM.append(p.S[on]); d = step(cKDTree(p.S[on]).query(p.S)[0]/K, .010, .085)[:, None]; p.W = np.float32(d*E22[I['clavicle_'+sd]]+(1-d)*E22[I['spine_03']]); trim(p, 12, on); hem(p, lambda V, c=c: U(*c)+unit(V-U(*c))*np.minimum(np.linalg.norm(V-U(*c), axis=1), .050*K)[:, None], dark=INK)
hub = lambda V, c, k, dx: U(*c)*[0, 1, 1]+(V-U(*c)*[0, 1, 1])*[1, k, k]+[dx*K, 0, 0]          # towards the middle line of the arm
p = trim(P['ring'], 8); p.P[:, 0] -= REACH*K; hem(p, lambda V: hub(V, (0, .383, -.001), .10, 0), dark=INK); tie(p, 'hand_r')
p = trim(P['fore'], 12); e = np.unique(border(p)[0]); p.P[e[units(p.P)[e, 0] < .275], 0] = 0; p.P[:, 0] = np.maximum(p.P[:, 0], .2465*K); hem(p, lambda V: hub(V, (0, .4165, -.040), .30, 0), dark=INK); tie(p, 'lowerarm_l'); p = trim(P['hand'], 8); hem(p, lambda V: hub(V, (0, .4165, -.028), .45, -.030), dark=INK); tie(p, 'hand_l')
keep(b, ~gone); trim(b, 12, cKDTree(np.concatenate(RIM)).query(b.S)[0] < 1e-9); y_ = units(b.P)[:, 1]
hem(b, lambda V: V+(np.where(V[:, :1] > 0, U(*at('clavicle_l')), U(*at('clavicle_r')))-V)*.24, (np.abs(b.P[:, 0]) > .09*K) & (y_ > .29) & (y_ < .56), INK)
def limb(name, bone, a, c, ra, rb, tris, flat=(1., 1.), texel=.9):
    """a rounded piece of an arm. Its bark is the clean stretch of his thin arm between moss and vines, laid along it there and back again, over the round ends as well"""
    a, c = v3(*a), v3(*c); V, T, C_ = pill(a, c, ra, rb, flat=flat, m=72, n=13); L = np.linalg.norm(c-a); d = (c-a)/L; e = unit(v3(0, 1, 0)-d*d[1]); g = np.cross(d, e); s_ = (V-a)@d; th_ = np.arctan2((V-a)@g, (V-a)@e); r_ = np.random.default_rng(len(name)+tris); w_ = sum(m_*np.cos(k_*th_+r_.uniform(0, 6.28)+r_.uniform(-14, 14)*s_) for k_, m_ in ((3, .020), (5, .030), (7, .032), (11, .022))); V = C_+(V-C_)*(1+w_-.03*np.maximum(-w_/.05, 0)**2)[:, None]; o = units(BARK[0]); t = np.arctan2(o[:, 2]+.043, o[:, 1]-.4165)[:, None]; w = (o[:, 0]-.238)/.042; D = []; dirs = e*np.cos(t)+g*np.sin(t)
    for k in range(-4, 8):
        s = (k+(w if k % 2 == 0 else 1-w))*.042; r = interp(s, (0, L), (ra, rb)); th = np.clip(np.where(s < 0, s/ra, np.where(s > L, (s-L)/rb, 0)), -1.57, 1.57)[:, None]; ok = np.abs(th[:, 0]) < 1.56; at_ = a+d*np.clip(s, 0, L)[:, None]; n = d*np.sin(th)+dirs*np.cos(th); D.append(((at_+n*r[:, None])[ok]*K+[0, 0, DZ], n[ok], BARK[2][ok]))
    return tie(solid(name, V*K+[0, 0, DZ], T, tris, texel, [np.concatenate(x) for x in zip(*D)]), bone)
limb('arm_r', 'upperarm_r', JR, at('lowerarm_r'), .068, .062, 170); limb('elbow_r', 'lowerarm_r', at('lowerarm_r'), (-.259, .383, -.001), .053, .055, 110, (1, .6)); limb('arm_l', 'upperarm_l', JL, at('lowerarm_l'), .064, .0555, 160, (1, .8))
SLAB = sample(grey & (z < -.055) & (ax < .135) & (y > .35) & (y < .57), 40000); o = units(SLAB[0]); o = np.stack([-(o[:, 2]+.13), o[:, 1]-.45, o[:, 0]], 1); f = SLAB[1]          # the painted slabs of his back, turned to the sides, dress the boulders under the moss
for sd, sg in (('r', -1), ('l', 1)): V = hew(HEART[sd], 3, 44, (.01, .07)); c = at('clavicle_'+sd); T = HEART[sd][1]; tie(solid('core_'+sd, V*K+[0, 0, DZ], T[((V-c)[T].mean(1)*sg)[:, 0] > -.012], 60, .5, (U(c[0]+sg*.125, c[1]+.045, c[2])+o*[sg*K, K, sg*K], np.stack([-sg*f[:, 2], f[:, 1], sg*f[:, 0]], 1), SLAB[2])), 'spine_03')
# ---------------------------------------------------------------- legs, body and face
def legs(p):
    x, y, z = units(p.S).T; W = np.zeros((len(x), len(BONES)), np.float32); c = step(.112-y-.12*z, -.020, .020); ft = step(.056-y, -.010, .010); bl = .45*step(z, .022, .046)*step(y, .056, .044)
    for sd, side in (('l', x > 0), ('r', x <= 0)): W[:, I['thigh_'+sd]] = side*(1-c); W[:, I['calf_'+sd]] = side*c*(1-ft); W[:, I['foot_'+sd]] = side*c*ft*(1-bl); W[:, I['ball_'+sd]] = side*c*ft*bl
    return W
x, y, z = units(b.S).T; leg = most((y < .186+.25*(np.abs(x)-.083)) & (np.abs(x) > .022)); leg = whole(leg); lg = piece('legs', leg, 860); trim(lg, 8); lg.W = legs(lg)
hem(lg, lambda V: V+(np.where(V[:, :1] > 0, U(.083, .182, -.004), U(-.083, .182, -.004))-V)*.55, units(lg.S)[:, 1] > .13); keep(b, whole(~leg))
x, y, z = units(b.S).T; h, sa, v = b.hsv(); cap = whole(most(b.soften((y > .543) & (v > .20) & (sa > .30) & ((h < .098) | (h > .95) | (v > .50) & (h < .15)), 8) > .5)); cp = tie(piece('caps', cap, 420, 1.1), 'spine_03'); rim = np.zeros(len(b.S), bool); rim[cp.was] = True; keep(b, ~cap)          # the mushrooms, five of them, their stalks reach down into the moss
trim(b, 6, rim[b.kept] < 1); hem(trim(cp, 6), lambda V: V-[0, .022*K, 0])
def inside(px, py, poly):
    """which places lie within an outline"""
    n = len(poly); hit = np.zeros(len(px), bool); j = n-1
    for i in range(n): (x1, y1), (x2, y2) = poly[i], poly[j]; hit ^= ((y1 > py) != (y2 > py)) & (px < (x2-x1)*(py-y1)/(y2-y1+1e-12)+x1); j = i
    return hit
FACE = [(0, .486), (.030, .483), (.050, .475), (.071, .469), (.075, .450), (.073, .432), (.080, .419), (.094, .395), (.098, .350), (.086, .325), (.066, .311), (0, .309)]; FACE += [(-a, c_) for a, c_ in FACE[-2:0:-1]]
x, y, z = units(b.S).T; h, sa, v = b.hsv(); green = (h > .17) & (h < .43) & (sa > .36); face = inside(x, y, FACE) & (z > .082) & ~green
def trunk():
    """his face sits in the stone, so it only follows a third of what the head does"""
    W = np.zeros((len(y), len(BONES)), np.float32); hd = .28*b.soften(face, 34); W[:, I['Head']] = hd; w = 1-hd
    for a_, at_, wd in (('pelvis', .222, .012), ('spine_01', .250, .016), ('spine_02', .282, .018)): g = step(y, at_-wd, at_+wd); W[:, I[a_]] += w*(1-g); w = w*g
    W[:, I['spine_03']] += w; return W
b.W = trunk(); b.name = 'trunk'; cut_ = most(face); fc = piece('face', cut_, 1300, 1.8); fc.W = b.W[fc.was]; back_ = lambda V: V-[0, 0, .035*K]; edge = units(fc.S); hem(trim(fc, 6), back_); keep(b, ~cut_); trim(b, 6); hem(b, back_, inside(units(b.S)[:, 0]*.93, (units(b.S)[:, 1]-.40)*.95+.40, FACE) & (units(b.S)[:, 2] > .06)); say('face', len(fc.F))
V, T, C = pill((0, .168, 0), (0, .205, 0), .10, .10, flat=(.35, .2), up=(0, 0, 1)); V[:, 0] *= 1.16; V[:, 2] *= .82; dark = np.float32([.17, .115, .08])
def plain(name, V, T, col, tris, texel, bone):
    """a part of one colour"""
    return tie(Part(name, tris=tris, texel=texel, data=dict(S=V, P=V.copy(), F=T, C=np.zeros((len(T), 3, 2)), col=np.tile(col, (len(V), 1)), rou=np.full(len(V), .9), met=np.zeros(len(V)), base=np.tile(col, (8, 8, 1)), mr=np.tile(np.float32([0, .9, 0]), (8, 8, 1)))), bone)
F.parts.append(plain('hips', V*K+[0, 0, DZ], T, dark, 60, .4, 'pelvis'))
def around(f):
    """the middle of the rope round his hips, for the way round: a little crooked, like the belly above it, and lower in front"""
    k = (np.degrees(f)+180) % 360/30; R = np.array([1.11, 1.19, 1.13, 1.10, 1.10, 1.145, 1.155, 1.14, 1.085, 1.095, 1.155, 1.18]); i = np.floor(k).astype(int); w = step(k-i, 0, 1); r = (R[i % 12]*(1-w)+R[(i+1) % 12]*w)*.955; return np.stack([.1235*r*np.sin(f), .2085-.0105*np.cos(f/2)**6+.0014*np.sin(3*f+1), .0955*r*np.cos(f)], 1)
def rope(P):
    """places on that rope: the way round, and the way round the rope itself"""
    p = units(P); f = np.arctan2(p[:, 0]/.1235, p[:, 2]/.0955); c = around(f); return f, np.arctan2(p[:, 1]-c[:, 1], np.hypot(p[:, 0], p[:, 2])-np.hypot(c[:, 0], c[:, 2]))
k = 1-.075*step(np.abs(units(b.P)[:, 1]-.2035), .013, .008); b.P[:, 0] *= k; b.P[:, 2] *= k          # the sculpted belt makes room for it
n, m = 24, 5; f, a = np.meshgrid(np.arange(n)*2*np.pi/n, np.radians([-125, -62, 0, 62, 125]), indexing='ij'); f, a = f.ravel(), a.ravel(); nn = unit(np.stack([np.sin(f)/.1235, 0*f, np.cos(f)/.0955], 1)); V = around(f)+.0106*(nn*np.cos(a)[:, None]+v3(0, 1, 0)*np.sin(a)[:, None]); i, j = (g.ravel() for g in np.meshgrid(np.arange(n), np.arange(m-1), indexing='ij')); p, q_ = i*m+j, (i+1) % n*m+j; T = np.concatenate([np.stack([p, q_, q_+1], 1), np.stack([p, q_+1, p+1], 1)]); F.parts.append(plain('rope', V*K+[0, 0, DZ], T, dark, 999, 1.2, 'pelvis'))
# ---------------------------------------------------------------- the skirt: a dozen broad, thick strips of bark that hang straight from under the belt, longer in the middle than at the sides
r = np.random.default_rng(4); wood_ = np.zeros((128, 384, 3), np.float32)
for i in range(6):          # six painted boards side by side: long soft streaks, one light edge, dark under the belt
    n = lambda s, k: cv2.resize(r.normal(0, 1, (k, s)).astype(np.float32), (64, 128), interpolation=cv2.INTER_CUBIC); g = .55*n(7, 2)+.35*n(20, 3)+.20*n(40, 5); yy, xx = np.mgrid[0:128, 0:64]/np.array([128, 64]).reshape(2, 1, 1); g = g*.16+.30*np.exp(-((xx-r.uniform(.12, .25))/.07)**2)-.25*np.exp(-((xx-r.uniform(.55, .85))/.035)**2); wood_[:, i*64:i*64+64] = np.clip(np.float32([.36, .245, .150])*r.uniform(.84, 1.10)*(1+g)[..., None]*(.62+.38*step(yy, .02, .30))[..., None], 0, 1)
SV, ST, SC = [], [], []; n = 12
for i in range(n):
    f = 360/n*i+r.uniform(-2.5, 2.5); a = abs((f+180) % 360-180); f = math.radians(f); low = interp(a, (0, 30, 60, 90, 120, 150, 180), (.104, .120, .146, .152, .142, .118, .104))+r.uniform(-.006, .006); wide = r.uniform(.070, .080); out = .0075*(i % 2); tip = r.permutation([.007, .001, -.007]); k = i % 6; mir = r.random() < .5
    for j in range(4):
        t = j/3
        for m, s in enumerate((-1, 0, 1)):
            yb = low-(tip[m] if j == 3 else 0); y_ = .2045+(yb-.2045)*t; w = wide*(1-.13*t*t)*.5; c = np.array([math.sin(f)*(.1225+.014*t+out), y_, math.cos(f)*(.0945+.009*t+out)]); nn = unit(np.array([math.sin(f)/.124, 0, math.cos(f)/.096])); sd = np.array([nn[2], 0, -nn[0]]); SV.append(c+sd*s*w+nn*(.0105*(1-abs(s))*(1-.45*(j == 3))-.006*abs(s))); SC.append(((k+(.5+.46*s*(-1 if mir else 1)))/6, 1-(.02+.94*t)))
    o = i*12
    for j in range(3): a0, a1, a2, b0, b1, b2 = (o+j*3+np.arange(6)); ST += [(a0, b0, b1), (a0, b1, a1), (a1, b1, b2), (a1, b2, a2), (a2, b2, b0), (a2, b0, a0)]
    ST += [(o+9, o+10, o+11), (o, o+2, o+1)]
SV, ST, SC = np.array(SV)*K+[0, 0, DZ], np.array(ST), np.array(SC); a = SV[ST]; g = np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0]); mid = SV.reshape(n, 12, 3).mean(1)[ST[:, 0]//12]; ST = np.where(((g*(a.mean(1)-mid)).sum(1) > 0)[:, None], ST, ST[:, ::-1])
sk = tie(Part('skirt', tris=9999, texel=.9, data=dict(S=SV, P=SV.copy(), F=ST, C=SC[ST], col=np.tile(np.float32([.34, .23, .14]), (len(SV), 1)), rou=np.full(len(SV), .9), met=np.zeros(len(SV)), base=wood_, mr=np.tile(np.float32([0, .9, 0]), (8, 8, 1)))), 'pelvis'); F.parts.append(sk)
runs = [F.chain(nm, [U(sx*.048, .198, sz*.100), U(sx*.050, .152, sz*.106), U(sx*.052, .104, sz*.108)], 'pelvis', stiff=.42, drag=.12, grav=.9, rad=.09, kind=1) for nm, sx, sz in (('skfl', 1, 1), ('skfr', -1, 1), ('skbl', 1, -1), ('skbr', -1, -1))]+[F.chain(nm, [U(sx*.126, .198, 0), U(sx*.140, .146, 0)], 'pelvis', stiff=.42, drag=.12, grav=.9, rad=.09, kind=1) for nm, sx in (('sksl', 1), ('sksr', -1))]; F.hang(sk, np.ones(len(SV)), runs)
# ---------------------------------------------------------------- paint. Darker than the drawing, because the game's sun is strong: moss made of drawn leaves, bark with a grain, fire in the cracks
GRID = np.random.default_rng(11).random((4, 32, 32, 32)).astype(np.float32)
def noise(p, size, k=0): from scipy.ndimage import map_coordinates; return map_coordinates(GRID[k % 4], ((np.asarray(p)/size+7.3*k+100).T) % 32, order=1, mode='grid-wrap')
def ramp(R, t): R = np.float32(R); k = np.linspace(0, 1, len(R)); return np.stack([np.interp(t, k, R[:, i]) for i in range(3)], 1).astype(np.float32)
MOSS = [(.045, .064, .026), (.115, .168, .052), (.215, .300, .085), (.350, .450, .140)]; BARK = [(.075, .046, .032), (.165, .108, .074), (.265, .182, .126), (.390, .285, .200)]; FIRE = [(.20, .045, .012), (.62, .17, .02), (.98, .45, .05), (1., .74, .22)]
def leaves(p, nf, moss, down=.55):
    """the moss is made of leaves, each with a root, a way to hang and a size; the lower ones lie over the upper ones. For each place (nf: how the surface faces there; moss: whether moss grows): is there a leaf, and how light is it"""
    r = np.random.default_rng(21); i = np.nonzero(moss)[0]; i = i[np.unique(np.floor(p[i]/.040+r.random(3)).astype(int), axis=0, return_index=True)[1]]; o, m = p[i], len(i); g = v3(0, -1, 0)+down*unit((o-v3(0, 0, -.1))*[1, 0, 1]); a = r.normal(0, .38, m)[:, None]; g = unit(g-nf[i]*(g*nf[i]).sum(1, keepdims=True)); D = g*np.cos(a)+np.cross(nf[i], g)*np.sin(a); L_ = r.uniform(.10, .17, m); H_ = r.uniform(.021, .033, m); T = r.uniform(-1, 1, m); o = o-D*.04; out, tone = np.zeros(len(p), bool), np.zeros(len(p)); tree = cKDTree(o+D*L_[:, None]*.5)
    for c in range(0, len(p), 100000):
        P, f = p[c:c+100000], nf[c:c+100000][:, None]; dd, j = tree.query(P, k=16, workers=-1); e = P[:, None]-o[j]; h = (e*f).sum(2); e = e-f*h[..., None]; d = D[j]; d = d-f*(d*f).sum(2, keepdims=True); d /= np.maximum(np.linalg.norm(d, axis=2, keepdims=True), .2); a = (e*d).sum(2)/L_[j]; q = (e*np.cross(np.broadcast_to(f, d.shape), d)).sum(2); wide = H_[j]*np.clip((1.04-a)*1.75, 0, 1)**.85*np.clip((a+.12)*4, 0, 1); up = a*L_[j]+T[j]*.010; sd = np.maximum(np.abs(q)-wide, np.maximum(a-1, -a)*L_[j]); sd[(np.abs(h) > .08) | ((nf[i][j]*f).sum(2) < .1) | (dd > .12)] = 9
        t = np.where(sd < 0, up, -9).argmax(1); n = np.arange(len(P)); on = (sd < 0).any(1); over = np.where(up > np.where(on, up[n, t], -9)[:, None], np.maximum(sd, 0), 9).min(1); a, q, h = a[n, t], q[n, t], np.abs(q[n, t])/np.maximum(wide[n, t], 1e-4); out[c:c+len(P)] = on; tone[c:c+len(P)] = np.where(on, .47+.30*(a-.45)+.16*T[j[n, t]]+np.where(q > 0, .06, -.06)+.09*step(np.abs(q), .0055, .002)*step(a, .95, .6)-.10*step(h, .72, .98), .12)-.30*np.exp(-over/.010)*on
    return out, tone
def hot(im):
    """the glowing lines of a picture, crisp"""
    h, s, v = hsv(im); m = np.uint8((h > .030) & (h < .165) & (v > .46) & ((s > .56) | (s*v > .25))); n, l, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8); m = np.isin(l, [i for i in range(1, n) if st[i, 4] > 60]).astype(np.float32); return cv2.GaussianBlur(m, (0, 0), 1.5)
EYES, NOSE = np.array([(-.0303, .4287), (.0289, .4291)]), np.array([(-.0157, .4118), (.0126, .4122)])
def coat(c, q, k):
    """the finished colours, and in k['gl'] how much each place glows. k: what paint() found out: name of the part, tone of the slab, and where the drawings of the fist see each place"""
    P, raw, N, nm = q['P'], q['col'], q['N'], k['part']; x, y, z = units(P).T; h, s, v = hsv(raw); of = lambda *a: np.isin(nm, a); rd = q['ridge'][:, 0]; e, cr = np.clip(rd, 0, 1), np.clip(-rd, 0, 1); lum = lambda a: a@np.float32([.3, .59, .11]); l = lum(raw); kk = .5+.5*(N@np.float32(unit(v3(-.35, .80, .50)))); big, mid, fine = noise(P, .34, 1), noise(P, .10, 2), noise(P, .034, 3); gray = lambda a, t: lum(a)[:, None]+(a-lum(a)[:, None])*t; shade = np.clip(.42*q['ao'][:, 0]+.58*q['occ'][:, 0], 0, 1); face = of('face')
    ht = np.zeros(len(P), np.float32); m, see = k['see']; g = sum(grab(hot(im), gx, gy)*a for im, gx, gy, a in see); g = g/np.maximum(sum(a for *_, a in see), 1); d, j = cKDTree(P[m]).query(P[m], k=9, workers=-1); d = np.exp(-(d/.0075)**2); ht[m] = step((g[j]*d).sum(1)/d.sum(1), .10, .72)
    # stone: the drawing, a little greyer, darker, with harder light and dark. His back was drawn in the shade, so it gets some light back
    o = gray(c, .62); t = lum(o); o = o*((np.maximum(t, .02)/.27)**.18)[:, None]*(.70*(1+.38*step(-N[:, 2], .0, .7)*of('trunk', 'legs')))[:, None]*(1+.22*(big-.5)+.16*(mid-.5)+.10*(fine-.5))[:, None]*(1-.30*cr)[:, None]*k['slab'][:, None]+(.070*step(e, .55, .95)*step(mid, .40, .70)*of('trunk', 'fist', 'legs', 'core_r', 'core_l'))[:, None]*np.float32([1.05, 1., .86]); out = o
    m = of('core_r', 'core_l'); out[m] = (gray(raw, .55)*(.62*(.72+.5*kk))[:, None])[m]
    tusk = step(s, .20, .27)*step(v, .48, .56)*step(np.abs(x), .040, .047)*(y < .432); f = (gray(c, .62)*(1-tusk)[:, None]+gray(c, .80)*(1.16*tusk)[:, None])*(.80*(1+.12*(mid-.5))*(1-.25*cr))[:, None]; f = f*((np.maximum(lum(f), .02)/.30)**.20)[:, None]; f = f*(1-.55*step(v, .34, .24)*step(s, .34, .22)*step(y, .432, .438))[:, None]; near = lambda A, r0, r1: step(np.min([np.hypot(x-a, y-b_) for a, b_ in A], 0), r1, r0)*(z > .10); f = f*(1-.88*near(NOSE, .0045, .0085))[:, None]; out = np.where(face[:, None], f, out)
    m = of('hand') | of('legs') & (y < .062); out = np.where(m[:, None], gray(c, .80)*(.74*(1+.16*(mid-.5))*(1-.25*cr))[:, None], out)
    # bark: his belly and shins keep the drawing, the arms get a grain along their length
    brown = step(s, .30, .42)*np.maximum(step(h, .098, .080), step(h, .92, .95)); m = brown*of('trunk', 'legs')*(y < .53); g = P*[1, .16, 1]+.016*np.sin(P[:, [1, 2, 0]]*9); line = step(np.abs(noise(g, .040, 1)-.5), .060, .012); w = gray(c, .80)*(.78*(1+.20*(mid-.5))*(1-.30*line)*(1-.30*cr)*(1+.30*step(-N[:, 2], .0, .7)))[:, None]; out = out*(1-m[:, None])+w*m[:, None]
    m = of('arm_r', 'elbow_r', 'arm_l') | of('fore') & (x < .281); g = P*[.13, 1, 1]+.014*np.sin(P[:, [1, 2, 0]]*11); a, b_ = noise(g, .036, 1), noise(g, .016, 2); line = np.maximum(step(np.abs(a-.5), .065, .014), .6*step(np.abs(b_-.47), .060, .015)); t = .40+.42*(a-.5)+.22*(b_-.5)+.20*(big-.5)+.13*e-.14*cr+.10*(kk-.5); out = np.where(m[:, None], ramp(BARK, t)*(1-.55*line)[:, None], out)
    TIP = np.array([(.478, .3865, .009), (.4612, .3983, .0777), (.4454, .3521, -.0056), (.4224, .332, -.033), (.3926, .3218, -.0571)]); u = np.stack([x, y, z], 1); d = np.min([np.linalg.norm(u-a, axis=1) for a in TIP], 0)+.004*(fine-.5); claw = of('hand')*step(d, .029, .025); out = out*(1-claw[:, None])+np.float32([.050, .046, .044])*(claw*(.7+.8*kk+.5*e))[:, None]
    m = of('ring') | of('fore') & (x >= .281); out = np.where(m[:, None], gray(c, .82)*(.76*(1+.25*(fine-.5))*(1-.35*cr)*(1+.30*e))[:, None], out)
    m = of('skirt'); out = np.where(m[:, None], gray(raw, .82)*(.60*(1+.25*(fine-.5)))[:, None], out)
    m = of('rope'); f, a = rope(P); w = (f*29/6.2832+a*.23) % 1; tone = .26+.52*np.sqrt(np.clip(1-(2*w-1)**2, 0, 1))-.18*np.sin(-a).clip(0)+.25*(fine-.5); w = step(np.min([np.abs((f-g+np.pi) % 6.2832-np.pi) for g in (.62, .80, -.50, -.69, 1.75, -1.9, 2.8, -2.6)], 0), .055, .035)[:, None]; out = np.where(m[:, None], (np.float32([.330, .220, .140])*(1-w)+np.float32([.42, .315, .150])*w)*tone[:, None]*(.8+.4*kk)[:, None], out)          # strands round one another, ochre bindings here and there
    d = np.min([np.hypot((x-a)/.0125, (y-.006)/.0245)+9*(z < f_-.024) for a, f_ in ((-.140, .061), (-.103, .080), (-.061, .085), (.066, .085), (.112, .078), (.142, .055))], 0); claw = of('legs')*step(d, 1.06, .88); out = out*(1-claw[:, None])+np.float32([.105, .086, .076])*(claw*(.40+1.0*kk+.7*e))[:, None]
    # what turns away from both drawings only gets smeared outlines from them: the flanks of the vine rings, the sides of the jaw, the root of his thin hand. And under the roots of his arms it is dark
    ax = np.abs(x); f = np.arctan2(y-np.where(x > 0, .4165, .383), z+np.where(x > 0, .040, .001)); a = noise(np.stack([P[:, 0]+.012*np.sin(3*f), .07*np.cos(f), .07*np.sin(f)], 1), .030, 1); end = step(np.abs(N[:, 0]), .72, .45); w = ramp(BARK, .47+.55*end*(a-.5)+.12*(fine-.5)+.14*e-.20*cr+.12*(kk-.5))*((1-.5*end*step(np.abs(a-.5), .07, .015))*(1-.45*step(x, .306, .316)))[:, None]; m = ((of('ring') | of('fore') & (x >= .281))*step(np.abs(N[:, 2]), .48, .26))[:, None]; out = out*(1-m)+w*m
    m = (face*step(ax, .083, .088)*step(z, .116, .104)*step(y, .392, .380))[:, None]; out = out*(1-m)+np.float32([.200, .180, .150])*((.55+.5*kk)*(.8+.4*mid)*k['slab'])[:, None]*m
    m = (of('hand')*step(x, .3300, .3225))[:, None]; out = out*(1-m)+np.float32([.135, .112, .080])*(.5+.6*kk)[:, None]*m
    low = y-np.where(x > 0, .420, .388); out = out*(1-.68*of('trunk', 'core_r', 'core_l')*step(ax, np.where(x > 0, .138, .122), np.where(x > 0, .150, .134))*step(low, .014, -.016)*step(low, -.105, -.075)*step(np.abs(z+.02), .090, .060))[:, None]
    m, a = of('legs')*step(y, .052, .068), lum(out); out = out*((1+.62*m*step(a, .28, .13))*(1-.40*m*step(a, .24, .36))*(1-.58*m*step(y, .134, .165)))[:, None]*(1+m[:, None]*np.float32([.04, -.02, -.13]))          # his shins stand in the shade of the belly all day, so they are painted lighter and warmer; under the skirt it is dark
    m = (of('ring') & (x < 0))*step(-(N[:, 1]*(y-.383)+N[:, 2]*(z+.001))/np.maximum(np.hypot(y-.383, z+.001), .01), .0, .4)+of('elbow_r')*step(-x, .266, .274); out = out*(1-m[:, None])+ramp(BARK, np.full(len(P), .16))*.6*m[:, None]          # the hollow between the vine ring and his great fist
    # mushrooms: brown caps with pale spots, a warm underside
    m = of('caps') & (v > .20) & (s > .30) & ((h < .098) | (h > .95) | (v > .50) & (h < .15)); cap = m*step(s, .50, .62)*step(h, .088, .070)*step(N[:, 1], -.35, -.05); out = np.where(m[:, None], gray(c, .86)*(.80-.14*cap)[:, None], out); gills = m & (N[:, 1] < -.25) & (v > .35)
    # moss: leaves wherever green lies thick, small ones over the rim; thin green stays a stain on the stone
    green = step(h, .145, .180)*step(h, .46, .41)*step(s, .30, .44)*step(v, .045, .085)*k['moss']*~of('ring', 'fore', 'skirt', 'hips', 'rope', 'core_r', 'core_l', 'arm_r', 'elbow_r', 'arm_l', 'hand'); i = np.nonzero(green > .5)[0]; tr = cKDTree(P); thick = np.zeros(len(P)); at_ = np.nonzero(cKDTree(P[i][::5]).query(P, distance_upper_bound=.05, workers=-1)[0] < .05)[0]; nb = tr.query(P[at_], k=78, workers=-1)[1][:, ::3]; thick[at_] = green[nb].mean(1); nf = unit(N[nb].mean(1)); grow = (thick > .62) & (green > .5) & ~m
    on = np.zeros(len(P), bool); leaf = np.zeros(len(P)); a, b_ = leaves(P[at_], nf, grow[at_]); on[at_] = a & (thick[at_] > .22) & ~m[at_] & (ht[at_] < .15); leaf[at_] = b_; lo = np.clip(l/max(np.median(l[grow]), .01)-1, -.8, 1.2)
    t = np.where(on, leaf*(.70+.42*kk)+.16*lo+.15*(big-.5), .20+.24*lo+.14*(mid-.5))+.10*(shade-.6); w = np.maximum(green*step(thick, .15, .60), on); out = out*(1-w[:, None])+ramp(MOSS, t)*w[:, None]
    # fire
    m = ht > .35; d = cKDTree(P[m]).query(P, distance_upper_bound=.12, workers=-1)[0]; d = np.where(np.isfinite(d), d, 9); out = out*(1-.45*np.exp(-((d-.022)/.016)**2)*(ht < .35))[:, None]+(.85*np.exp(-np.maximum(d-.010, 0)/.026)*(d < 1))[:, None]*np.float32([.150, .042, .006]); w = step(ht, .02, .22); out = out*(1-w[:, None])+ramp(FIRE, .26+.72*ht)*.88*w[:, None]
    d = np.min([np.hypot(x-a, y-b_) for a, b_ in EYES], 0); d = np.where(face & (z > .108) & (z < .1285), d, 9); out = out*(1-.80*step(d, .0165, .0105))[:, None]; eye = step(d, .0092, .0068)*step(y-.4287-.42*(np.abs(x+.0007)-.0296), .0062, .0040); out = out*(1-eye[:, None])+ramp(FIRE, .95-.55*step(d, .0015, .0095))*.90*eye[:, None]; k['gl'] = .74*(ht > .20)+.66*(eye > .05)+.08*gills          # bright by themselves and hardly lit, so they look the same in sun and shade
    return np.clip(out, 0, 1).astype(np.float32)
V = np.array([(-1, 0, -1), (-1, 0, 1), (1, 0, 1), (1, 0, -1)])*.055+[0, .30, -.02]; F.parts.append(plain('spare', V*K, np.array([(0, 1, 2), (0, 2, 3)]), dark, 9, 4.4, 'spine_03'))          # nobody sees this square inside him: it keeps a corner of the picture free for the far level
cut0, CUT = figure.reduce, []; figure.reduce = lambda *a: (CUT.append(cut0(*a)), CUT[-1])[1]; figure.unwrap = unfold
NAMES, HOT = np.array([p.name for p in F.parts]), {}
def paint(c, q):
    """finds out what the paint has to know, then paints. The glow itself has to wait for the finished picture"""
    nm = NAMES[q['part']]; slab = np.ones(len(nm), np.float32); m = np.nonzero(nm == 'fist')[0]; j = cKDTree(fs.P).query(q['P'][m], workers=-1)[1]; S = fs.S[j]; own = fs.normals(fs.S, 1)[j]; see, moss = [], np.ones(len(nm), np.float32); moss[m] = step(fs.moss[j], .20, .40)
    for p in fs.pics: gx, gy, vis, cs = fs.sees(p, fs.place(S), own, fs.zb[p['name']], 1024); see.append((p['img'], gx, gy, step(cs, .05, .30)*vis))
    slab[m] = 1+(np.random.default_rng(8).uniform(-.17, .17, 99)[fs.slab]*step(n0[:, 2], .52, .22))[j]; HOT.update(part=nm, slab=slab, moss=moss, see=(m, see)); return coat(c, q, HOT)
def embers(rec):
    """writes the glow, texel by texel, into the finished picture"""
    T = rec['tex']; n = len(T); t, _ = figure.raster(rec['I'].reshape(-1, 3).astype(int), rec['U'], n); ys, xs = np.nonzero(t >= 0); g = HOT['gl']; k = g > .03; T[ys[k], xs[k], 3] = np.uint8(255*(.5+.5*np.clip(g[k], 0, 1))+.5); hole = np.uint8(t < 0); _, lb = cv2.distanceTransformWithLabels(hole, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); f = np.zeros(lb.max()+1, int); f[lb[ys, xs]] = ys*n+xs; rec['tex'][..., 3] = T[..., 3].ravel()[f[lb.ravel()]].reshape(n, n); say('glowing texels', int(k.sum()))
    for a_ in ('upperarm_r', 'lowerarm_r', 'upperarm_l'): m = (rec['bi'][:, 0] == I[a_]) & (rec['bw'][:, 0] > .9); rec['ao'][m] = np.maximum(rec['ao'][m], rec['ao'].dtype.type(.62 if rec['ao'].max() <= 1 else 158))          # with his arms out they sit deep under the moss, but not when he moves
    return rec
NEED = dict(fist=(680, 270), face=(520, 230), trunk=(1250, 240), caps=(176, 96), legs=(270, 110), hand=(190, 80), moss_r=(96, 36), moss_l=(96, 36), ring=(72, 28), fore=(72, 28), arm_r=(70, 24), elbow_r=(44, 16), arm_l=(70, 24), core_r=(20, 8), core_l=(20, 8), hips=(26, 12), rope=(96, 24), skirt=(116, 48))
def pure(V, N, U, j, a):
    """a smaller cut that never joins places which are no neighbours on the picture. If it cannot come down to the number that way, the shared tool would do it all the same and the paint would lie in shreds, so then it is asked for a little less"""
    pc = connected_components(sparse.coo_matrix((np.ones(j.size), (j.ravel(), np.roll(j, 1, 1).ravel())), (len(V),)*2), directed=False)[1]
    for s in 1.25**np.arange(9):
        c = figure.chainlods(V, N, U, j, (10**6, int(a*s)))[1].reshape(-1, 3).astype(int)
        if (pc[c] == pc[c[:, :1]]).all(): return c
    return j
def patch(g, part, V, U, f, t, w, y, x, tree, col, n):
    """the pieces of the picture lie close together, and where a coarse triangle spans a notch in the edge of its own piece it shows a bit of the neighbour piece, say moss from the shoulder on the small of the back. Such a triangle gets three points of its own and a patch of the same stuff from close by, in the right size"""
    F = f[t]; pc = connected_components(sparse.coo_matrix((np.ones(f.size), (f.ravel(), np.roll(f, 1, 1).ravel())), (len(V),)*2), directed=False)[1]; lab, pic = np.full((n, n), -1), np.zeros((n, n, 4), np.float32); lab[y, x] = pc[F[:, 0]]; pic[y, x] = col; b = (np.array([(i, j, 9-i-j) for i in range(10) for j in range(10-i)])+1/3)/10
    at = lambda uv: tuple(np.clip((np.einsum('ks,...sd->...kd', b, uv)*n).astype(int), 0, n-1)[..., i] for i in (1, 0)); a = V[g]; nn = unit(np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0]))*.03; l = lab[at(U[g])]; bad = np.nonzero(((l != pc[g[:, :1]]) & (l >= 0)).mean(1) > .02)[0]; done, new = [], []; stat = lambda c: np.concatenate([c.mean(-2), .5*c.std(-2)], -1)
    for i in bad:
        p = np.einsum('ks,sd->kd', b, a[i]); row = lambda p: np.column_stack([p, np.repeat(nn[i][None], len(p), 0), np.full(len(p), part[i])]); want = stat(col[tree.query(row(p))[1]]); k = tree.query(row(a[i].mean(0)[None]), k=9000)[1][0][::60]; E, D = (z[F[k]][:, 1:]-z[F[k]][:, :1] for z in (V, U)); uv = np.stack([x[k]+.5, y[k]+.5], 1)[:, None]/n+np.einsum('sd,kde->kse', a[i]-a[i].mean(0), np.linalg.pinv(E)@D)
        s = at(uv); e = np.abs(stat(pic[s])-want).mean(1)+9*(lab[s] != lab[y[k], x[k]][:, None]).any(1); j = e.argmin(); e0 = np.abs(stat(pic[at(U[g[i]])])-want).mean()
        if e[j] < min(e0, .05): done.append(i); new.append(uv[j])
    say('patched', len(done), 'of', len(bad)); return np.array(done, int), np.float32(new).reshape(-1, 3, 2)
def levels(rec):
    """the middle level, cut part by part so that none of them starves, and a far level with a small picture of its own: a body painted in so many pieces cannot be cut down that far otherwise. Its picture is taken from the near level and lies in the square that was kept free"""
    tri = lambda l: np.asarray(l).reshape(-1, 3).astype(int); f = tri(rec['I']); who = np.repeat(np.arange(len(CUT)), [len(c) for c in CUT]); V, N, U, T = (rec[k] for k in ('V', 'N', 'U', 'tex')); n = len(T); near, mid, out, big = [], [], [], np.ones(len(V)); own = np.zeros(len(V), int)
    for i, nm in enumerate(NAMES[:-1]):
        g = f[who == i]; u, j = np.unique(g, return_inverse=True); j = j.reshape(-1, 3); a, c = NEED[nm]; near.append(g); mid.append(u[pure(V[u], N[u], U[u], j, a)]); _, k, w = np.unique(np.round(V[u]*1e5).astype(np.int64), axis=0, return_index=True, return_inverse=True); out.append(u[k][cut0(V[u][k], N[u][k], w.ravel()[j], c)] if nm != 'skirt' else u[cKDTree(V[u]).query(sk.P)[1]][np.concatenate([np.array([(0, 9, 10), (0, 10, 1), (1, 10, 11), (1, 11, 2)])+12*i_ for i_ in range(12)])]); big[u] = dict(face=1.7, fist=1.3).get(nm, 1.); own[u] = i
    a = U[np.unique(f[who == len(NAMES)-1])]*n; lo = np.ceil(a.min(0)+1).astype(int); m = int((np.floor(a.max(0)-1)-lo).min()); u, j = np.unique(np.concatenate(out), return_inverse=True); vm, i, uv = unfold(V[u]*big[u, None], j.reshape(-1, 3), N[u], m, 2); u = u[vm]; mixed = lambda x, f, t, w: np.einsum('nkj,nk->nj', x[f[t]], w)
    t, w = figure.raster(f[who < len(NAMES)-1], U, n); y, x = np.nonzero(t >= 0); t, w = t[y, x], w[y, x]; tree = cKDTree(np.column_stack([mixed(V, f, t, w), unit(mixed(N, f, t, w))*.03, who[t]])); col = np.float32(T[y, x])/255; mg = np.concatenate(mid); bad, new = patch(mg, np.repeat(np.arange(len(mid)), [len(c) for c in mid]), V, U, f, t, w, y, x, tree, col, n)
    t, w = figure.raster(i, uv, m); y, x = np.nonzero(t >= 0); t, w = t[y, x], w[y, x]; col = col[tree.query(np.column_stack([mixed(V[u], i, t, w), unit(mixed(N[u], i, t, w))*.03, own[u][i[t, 0]]]), k=8, workers=-1)[1]]; gl, sp = np.maximum(2*col[..., 3]-1, 0), np.minimum(col[..., 3], .49); g = gl.mean(1)*1.25; im = np.zeros((m, m, 4), np.float32); im[y, x, :3] = col[..., :3].mean(1); im[y, x, 3] = np.where(g > .05, .5+.5*np.minimum(g, 1), sp.mean(1)); on = np.zeros((m, m), bool); on[y, x] = True
    T[lo[1]:lo[1]+m, lo[0]:lo[0]+m] = np.uint8(figure.bleed(im, on)*255+.5); rec['lods'] = [x_.astype(np.uint32).ravel() for x_ in (np.concatenate(near), np.concatenate(mid), i+len(V))]; rec['I'] = rec['lods'][0]; rec.update({k: np.concatenate([rec[k], rec[k][u]]) for k in ('V', 'N', 'bi', 'bw', 'ao')}); rec['U'] = np.concatenate([U, np.float32((lo+uv*m)/n)]); i = mg[bad].ravel(); mg[bad] = np.arange(len(i)).reshape(-1, 3)+len(rec['V']); rec.update({k: np.concatenate([rec[k], rec[k][i]]) for k in ('V', 'N', 'bi', 'bw', 'ao')}); rec['U'] = np.concatenate([rec['U'], new.reshape(-1, 2)]); rec['lods'][1] = mg.astype(np.uint32).ravel(); say('levels', [len(l)//3 for l in rec['lods']], 'middle', *(f'{k} {len(l)}' for k, l in zip(NAMES, mid)), 'far picture', m, 'surface lost', [round(lost(rec, l), 3) for l in (1, 2)]); return rec
def crisp(rec):
    """hewn stone has hard edges: the corners of a triangle only share their direction with neighbours that face nearly the same way. Moss, bark and skin stay round. The three levels each get their own"""
    V0, N0, tri = rec['V'], rec['N'], lambda l: np.asarray(l).reshape(-1, 3).astype(int); T = rec['tex'][..., :3].astype(np.float32)/255; hh, ww = T.shape[:2]; out = {k: [] for k in ('V', 'U', 'bi', 'bw', 'ao', 'N')}; o = 0; pos = np.unique(np.round(V0*2e4).astype(np.int64), axis=0, return_inverse=True)[1].ravel()
    for l in range(3):
        f = tri(rec['lods'][l]); a = V0[f]; g = np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0]).astype(float); ar = np.linalg.norm(g, axis=1); g /= np.maximum(ar, 1e-12)[:, None]; uv = rec['U'][f]; look = np.median([T[np.clip((p_[:, 1]*hh).astype(int), 0, hh-1), np.clip((p_[:, 0]*ww).astype(int), 0, ww-1)] for p_ in (uv.mean(1), uv[:, 0]*.6+uv[:, 1]*.2+uv[:, 2]*.2, uv[:, 1]*.6+uv[:, 0]*.2+uv[:, 2]*.2, uv[:, 2]*.6+uv[:, 1]*.2+uv[:, 0]*.2)], 0); h, s, v = hsv(look); soft = (s > .42) | (h > .17) & (h < .43) & (s > .30); lim = np.cos(np.radians(np.where(soft, 75, 32))); long = np.linalg.norm(a-np.roll(a, 1, 1), axis=2).max(1)
        if l == 1: lim[(long > .12) & (ar < long**2/9)] = -2          # the cut leaves long splinters that face anywhere, and one that looks at the ground shines as a pale line. They take the light of their neighbours
        n = len(f); cn = np.arange(3*n); fc_ = cn//3; A = sparse.csr_matrix((np.ones(3*n), (cn, pos[f.ravel()]))); R = (A@A.T).tocoo(); i, j = R.row, R.col; k = (g[fc_[i]]*g[fc_[j]]).sum(1) > lim[fc_[i]]; i, j = i[k], j[k]; nn = np.stack([np.bincount(i, (g[fc_[j], d]*ar[fc_[j]]), 3*n) for d in range(3)], 1); nn = unit(np.where(np.linalg.norm(nn, axis=1, keepdims=True) > 1e-12, nn, g[fc_])); key = np.column_stack([f.ravel(), np.round(nn*24).astype(int)]); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); old = f.ravel()[first]
        for q_ in ('V', 'U', 'bi', 'bw', 'ao'): out[q_].append(rec[q_][old])
        out['N'].append(nn[first].astype(np.float32)); rec['lods'][l] = (inv+o).astype(np.uint32); o += len(old); say('level', l, n, 'triangles', len(old), 'points')
    rec.update({k: np.concatenate(v) for k, v in out.items()}); pickle.dump(rec, open(f'{paths.OUT}/{rec["name"]}.pkl', 'wb')); return rec
tip = hung(U(-.5165, .400, .015))
crisp(levels(embers(F.finish(size=1024, lods=(13000, 3800, 1300), light=paint, meta=dict(eye=round(.427*K, 3), weapon='troll', tip=tip.round(3).tolist())))))
