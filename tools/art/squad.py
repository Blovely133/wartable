"""What the four soldiers of the lanes share. Each is one small sculpt of about 9,000 triangles with one small picture, because up to 44 of a kind stand on the field at once.
follow: gives points new shares. ease: lets shares run into each other along the surface. sever: cuts what only touches. unseen: what nobody standing near can ever see. paw: a closed fist around a handle. upright: lays a tilted weapon straight. picture: how much of the painting head and hands get"""
import math, numpy as np, figure
from figure import *
from scipy.ndimage import gaussian_filter1d
E = np.eye(len(BONES), dtype=np.float32)
of = lambda n: E[IDX[n]]
def both(x, n): return np.where((np.asarray(x) > 0)[:, None], of(n+'_l'), of(n+'_r'))
def follow(p, m, w):
    """m: how much, 0 to 1 per point. w: the shares it gets instead"""
    m = np.asarray(m, np.float32)[:, None]; w = np.atleast_2d(np.asarray(w, np.float32)); k = p.W.shape[1]
    if w.shape[1] < k: w = np.concatenate([w, np.zeros((len(w), k-w.shape[1]), np.float32)], 1)
    if k < w.shape[1]: p.W = np.concatenate([p.W, np.zeros((len(p.W), w.shape[1]-k), np.float32)], 1)
    p.W = (p.W*(1-m)+m*w).astype(np.float32)
def ownleg(p, m, x):
    """legs that stand close together: each keeps to its own side"""
    m = np.asarray(m, bool)
    for n in ('thigh', 'calf', 'foot', 'ball'): l, r = IDX[n+'_l'], IDX[n+'_r']; q = p.W[m, l]+p.W[m, r]; p.W[m, l] = np.where(x[m] > 0, q, 0); p.W[m, r] = np.where(x[m] > 0, 0, q)
def ease(p, m, rounds=400):
    """where m is above 0 the shares flow into each other along the surface: a lifted arm then draws the cloth along instead of tearing it"""
    m = np.asarray(m, np.float32); ix = np.nonzero(m > .01)[0]; A = p.links()[ix][:, ix]; d = (1/np.maximum(np.asarray(A.sum(1)).ravel(), 1))[:, None].astype(np.float32); c = np.nonzero(p.W[ix].max(0) > .001)[0]; W = p.W[np.ix_(ix, c)]; X = W.copy()
    for _ in range(rounds): X = .5*X+.5*d*(A@X)
    p.W[np.ix_(ix, c)] = W*(1-m[ix][:, None])+X*m[ix][:, None]
def sever(p, a, b):
    """cuts two things that only touch: every face with corners in both groups goes, no point is lost"""
    a, b = np.asarray(a), np.asarray(b); k = ~(a[p.F].any(1) & b[p.F].any(1)); say(p.name, 'severed', int((~k).sum()), 'faces'); p.F, p.C, p._A = p.F[k], p.C[k], None
def crumbs(p, least=300): _, lab = connected_components(p.links(), directed=False); return np.bincount(lab)[lab] < least
def islands(p, m, least=600):
    """points of a mask that lie in small patches of it. Cutting along such a patch leaves a hole"""
    ix = np.nonzero(m)[0]; L = p.links().tocsr()[ix][:, ix]; _, lab = connected_components(L, directed=False); n = np.bincount(lab); out = np.zeros(len(m), bool); out[ix] = n[lab] < least; say('islands', int((n < least).sum()), 'largest', np.sort(n)[::-1][:6].tolist()); return out
def biggest(p, where, n=1):
    """of the points in `where`: only the n biggest pieces that hang together"""
    from scipy.sparse import coo_matrix; where = np.asarray(where); f = p.F[where[p.F].all(1)]; m = len(p.S); g = coo_matrix((np.ones(len(f)*2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (m, m)); _, lab = connected_components(g, directed=False); c = np.bincount(lab[where], minlength=lab.max()+1); return where & np.isin(lab, np.argsort(-c)[:n])
def keepviews(p):
    """settles which picture paints which place while the sculpt is still whole, and carries that along when points are thrown away"""
    p.weigh(); old = p.drop
    def drop(bad): u = old(bad); p.vw = {k: w[u] for k, w in p.vw.items()}; return u
    p.drop = drop; return p
def twin(p, name, tris, texel=1.):
    """the same sculpt in the same place once more, as a part of its own: afterwards each drops what the other keeps"""
    q = Part(name, tris=tris, texel=texel, data={k: (w.copy() if isinstance(w, np.ndarray) and k not in ('base', 'mr') else dict(w) if k == 'vw' else w) for k, w in p.__dict__.items() if k not in ('name', 'tris', 'texel', '_A', 'drop')}); old = q.drop
    def drop(bad): u = old(bad); q.vw = {k: w[u] for k, w in q.vw.items()}; return u
    q.drop = drop; return q
def loops(T):
    """the open edges of a mesh, as closed runs of points"""
    e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); _, inv, n = np.unique(np.sort(e, 1), axis=0, return_inverse=True, return_counts=True); nx = {}; out = []
    for a, c in e[n[inv.ravel()] == 1].tolist(): nx.setdefault(a, []).append(c)
    while nx:
        s = next(iter(nx)); l = [s]; cur = s
        while cur in nx:
            n = nx[cur].pop()
            if not nx[cur]: del nx[cur]
            if n == s: break
            l.append(n); cur = n
        out.append(np.array(l))
    return out
def more(p, near, V, F, paint=None):
    """new points at V with faces F. near: the old point each takes its colour and its shares from. paint: a colour of their own. Gives their numbers"""
    o = len(p.S); uv = np.zeros((o, 2)); uv[p.F.ravel()] = p.C.reshape(-1, 2); near = np.asarray(near)
    for k in ('col', 'rou', 'met', 'W', 'glow', 'tint', 'imp', 'curl'):
        if getattr(p, k, None) is not None: setattr(p, k, np.concatenate([getattr(p, k), getattr(p, k)[near]]))
    if getattr(p, 'vw', None) is not None: p.vw = {q: np.r_[w, np.zeros(len(V), w.dtype)] for q, w in p.vw.items()}
    p.S, p.P = np.concatenate([p.S, p.S[near]+(V-p.P[near])]), np.concatenate([p.P, V]); q = np.r_[np.arange(o), near]; p.F, p.C, p._A = np.concatenate([p.F, F]), np.concatenate([p.C, uv[q[F]]]), None; new = np.arange(o, len(p.S))
    if paint is not None: p.tint = np.zeros((len(p.S), 4), np.float32) if p.tint is None else p.tint; p.tint[new, :3] = paint; p.tint[new, 3] = 1; p.col[new] = paint
    return new
def along(p, l, wide=15):
    """the colours along an open run, blurred, so new cloth does not come out striped"""
    from scipy.ndimage import uniform_filter1d; c = p.col[l] if p.tint is None else p.col[l]*(1-p.tint[l, 3:])+p.tint[l, :3]*p.tint[l, 3:]; return uniform_filter1d(np.asarray(c, float), min(wide, len(l)), axis=0, mode='wrap')
def lid(p, l, rings=8, rounds=160, paint=None, sink=0., calm=0):
    """closes one open run with a smooth skin. sink: how far its middle lies lower than the rim. calm: evens out a ragged rim first, over that many points"""
    if calm:
        from scipy.ndimage import uniform_filter1d; V = p.P[l]
        for _ in range(4): V = uniform_filter1d(V, calm, axis=0, mode='wrap')
        d = V-p.P[l]; p.P[l] = V; p.S[l] += d
    k = len(l); c0 = np.arange(k); c1 = np.roll(c0, -1); o = len(p.S); at = lambda j, c: l[c] if j == 0 else o+(j-1)*k+c; mid = o+(rings-1)*k; t = np.repeat(np.arange(1, rings)/rings, k)[:, None]; m = p.P[l].mean(0)-[0, sink, 0]; F = np.concatenate([np.stack([at(j, c1), at(j, c0), at(j+1, c0)], 1) for j in range(rings-1)]+[np.stack([at(j, c1), at(j+1, c0), at(j+1, c1)], 1) for j in range(rings-1)]+[np.stack([at(rings-1, c1), at(rings-1, c0), np.full(k, mid)], 1)])
    if paint is None: c = along(p, l, max(9, k//8)); paint = np.concatenate([np.tile(c, (rings-1, 1))*(1-t*.6)+c.mean(0)*t*.6, c.mean(0)[None]])
    new = more(p, np.r_[np.tile(l, rings-1), l[0]], np.concatenate([np.tile(p.P[l], (rings-1, 1))*(1-t)+m*t, m[None]]), F, paint); A = p.links()[new]; d = np.asarray(A.sum(1)).ravel()[:, None]
    for _ in range(rounds): p.P[new] = A@p.P/d
    if getattr(p, 'W', None) is not None:
        for _ in range(rounds): p.W[new] = A@p.W/d
    if sink: r = np.linalg.norm((p.P[new]-m)[:, [0, 2]], axis=1); p.P[new, 1] -= sink*np.clip(1-(r/r.max())**2, 0, 1)
    say(p.name, 'closed', k, 'edges at', m.round(3)); return new
def hem(p, l, by, rings=2, paint=None, only=None):
    """lengthens an open run: by(points) gives how far each one goes, so a hood reaches into its collar. only: which points of the run take part"""
    k = len(l); c0 = np.arange(k); c1 = np.roll(c0, -1); o = len(p.S)
    if only is not None: q = np.asarray(only) & np.roll(only, -1); c0, c1 = c0[q], c1[q]
    at = lambda j, c: l[c] if j == 0 else o+(j-1)*k+c; d = by(p.P[l]); V = np.concatenate([p.P[l]+d*(j/rings) for j in range(1, rings+1)]); F = np.concatenate([np.stack([at(j, c1), at(j, c0), at(j+1, c0)], 1) for j in range(rings)]+[np.stack([at(j, c1), at(j+1, c0), at(j+1, c1)], 1) for j in range(rings)]); near = np.tile(l, rings); paint = np.tile(along(p, l), (rings, 1)) if paint is None else np.tile(np.asarray(paint, float), (len(near), 1)); use = np.unique(F[F >= o])-o; mp = np.arange(o+len(near)); mp[o+use] = o+np.arange(len(use)); return more(p, near[use], V[use], mp[F], paint[use])
def swing(F, part, share, runs, root=.35):
    """share: (points, runs), how much of each point every hanging run carries. What is left over, and the top of each run, stays with the bones it had"""
    n = len(BONES)+len(F.bones); W0 = np.concatenate([part.W, np.zeros((len(part.W), n-part.W.shape[1]), np.float32)], 1); out = W0*(1-share.sum(1, keepdims=True))
    for (ns, pts), w in zip(runs, share.T):          # by height, not by the nearest place: inside a bend the nearest place jumps, and the cloth would tear there
        y = np.array([p[1] for p in pts]); y = np.minimum.accumulate(y-np.arange(len(y))*1e-4); t = np.interp(-part.P[:, 1], -y, np.arange(len(y))); up = part.P[:, 1] > y[0]; t[up] = np.maximum((y[0]-part.P[up, 1])/(y[0]-y[1]), -1); down = part.P[:, 1] < y[-1]; t[down] = len(y)-1; g = step(t, -.10, root); c = t-.5; k = len(ns); out += (w*(1-g))[:, None]*W0
        for i, nm in enumerate(ns): lo = 1. if i == 0 else step(c, i-.75, i-.25); hi = 0. if i == k-1 else step(c, i+.25, i+.75); out[:, [*BONES, *[q[0] for q in F.bones]].index(nm)] += w*g*lo*(1-hi)
    part.W = out.astype(np.float32)
def petals(p, ix, tops, mids, mid=(0, 0), least=60, wide=95):
    """a skirt of leaves: which share of the leaf in each direction `mids` (degrees from straight ahead, + to the left) a point has. Below its split a leaf goes alone, above they flow into each other. tops: the heights at which to look for splits, highest first"""
    from scipy.sparse.linalg import splu
    q = p.P[ix]-[mid[0], 0, mid[1]]; A = p.links()[ix][:, ix].astype(float); mids = np.asarray(mids, float); L = np.full(len(q), -1); way = np.degrees(np.arctan2(q[:, 0], q[:, 2]))
    for top in tops:
        j = np.nonzero((q[:, 1] < top) & (L < 0))[0]; _, lab = connected_components(A[j][:, j], directed=False)
        for i in range(lab.max()+1 if len(j) else 0):
            w = j[lab == i]; m = math.degrees(math.atan2(q[w, 0].mean(), q[w, 2].mean())); d = (way[w]-m+180) % 360-180
            if len(w) > least and (np.percentile(d, 94)-np.percentile(d, 6) < wide or top == tops[-1]): L[w] = np.abs((m-mids+180) % 360-180).argmin()
    fx, fr = L >= 0, L < 0; T = np.zeros((len(q), len(mids))); T[np.nonzero(fx)[0], L[fx]] = 1; K = (sparse.diags(np.asarray(A.sum(1)).ravel()+1e-7)-A).tocsc(); T[fr] = splu(K[fr][:, fr].tocsc()).solve(-(K[fr][:, fx]@T[fx])); T = np.clip(T, 0, 1); lost = T.sum(1) < .2; T[lost] = np.eye(len(mids))[np.abs((way[lost][:, None]-mids+180) % 360-180).argmin(1)]; T /= T.sum(1, keepdims=True); say('leaves', [int((L == i).sum()) for i in range(len(mids))], 'shared', int(fr.sum())); return T, L, way
def layers(q, way, v, low, high):
    """the same value for every layer of cloth at one height and in one direction, so a lining never slips through its outside. v: (points, values)"""
    from scipy.ndimage import gaussian_filter, map_coordinates
    v = np.asarray(v, float).reshape(len(q), -1); n = int((high-low)/.005)+2; a, u = (way+180)/3, (q[:, 1]-low)/.005; w = np.c_[v, np.ones(len(q))]; m = np.zeros((n, 120, w.shape[1])); np.add.at(m, (np.clip(np.rint(u).astype(int), 0, n-1), np.rint(a).astype(int) % 120), w); m = [gaussian_filter(m[..., i], 1.2, mode=('nearest', 'wrap')) for i in range(w.shape[1])]; return np.stack([map_coordinates(k/np.maximum(m[-1], 1e-6), [np.clip(u, 0, n-1), a], order=1, mode='grid-wrap') for k in m[:-1]], 1)
def thicken(p, where, least=.005):
    """a sheet thinner than this is pushed apart a little. Otherwise its lining comes through the front as soon as the triangles get larger"""
    import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector
    N = p.normals(p.P); ix = np.nonzero(where)[0]; g = trimesh.Trimesh(p.P, p.F, process=False); o = p.P[ix]-N[ix]*2e-4; at, ray, tri = RayMeshIntersector(g).intersects_location(o, -N[ix], multiple_hits=False); d = np.linalg.norm(at-o[ray], axis=1); ok = (d < least) & ((g.face_normals[tri]*-N[ix][ray]).sum(1) > .3); q = np.zeros(len(p.P)); q[ix[ray[ok]]] = (least-d[ok])/2; soft = np.maximum(p.soften(q, 4), q*.5); p.P = p.P+N*soft[:, None]; say('thicker', int(ok.sum()), 'points, by up to', round(float(soft.max())*1e3, 1), 'mm'); return soft
def rod(F, name, a, b, r, color, bone, sides=5):
    """a straight thin cord from a to b"""
    a, b = v3(*a), v3(*b); d = unit(b-a); u = unit(np.cross(d, v3(.3, .9, .1))); w = np.cross(d, u); t = np.arange(sides)*2*np.pi/sides; c = np.cos(t)[:, None]*u+np.sin(t)[:, None]*w; P = np.concatenate([a+c*r, b+c*r]); i = np.arange(sides); j = (i+1) % sides; T = np.concatenate([np.stack([i, j, j+sides], 1), np.stack([i, j+sides, i+sides], 1)]); T = T if ((np.cross(P[T[:, 1]]-P[T[:, 0]], P[T[:, 2]]-P[T[:, 0]])*(P[T].mean(1)-(a+b)/2)).sum(1)).mean() > 0 else T[:, ::-1]; n = len(P); col = np.tile(np.array(color, float), (n, 1))
    p = Part(name, tris=len(T), texel=.6, data=dict(S=P.copy(), P=P, F=T, C=np.zeros((len(T), 3, 2)), col=col, rou=np.full(n, .7), met=np.zeros(n), base=np.full((8, 8, 3), .5, np.float32), mr=np.full((8, 8, 3), .5, np.float32))); p.tint = np.concatenate([col, np.ones((n, 1))], 1).astype(np.float32); p.bone = bone; p.binder = None; F.parts.append(p); return p
def unseen(p, where, low=-.30, rays=140):
    """of the points in `where`: those from which no straight line leads out to eyes at about the same height or higher"""
    from embreex import rtcore_scene as rtcs; from embreex.mesh_construction import TriangleMesh
    ix = np.nonzero(where)[0]; sc = rtcs.EmbreeScene(); TriangleMesh(sc, p.S[p.F].astype(np.float32)); N = p.normals(p.S, 1)[ix]; O = (p.S[ix]+N*.0025).astype(np.float32); free = np.zeros(len(ix), bool)
    for d in sphere(rays):
        if d[1] < low: continue
        k = np.nonzero(~free & (N@d > .02))[0]
        if len(k): free[k] = sc.run(O[k], np.broadcast_to(d, (len(k), 3)).astype(np.float32).copy()) < 0
    out = np.zeros(len(p.S), bool); out[ix[~free]] = True; return out
def upright(path, wide=(1, 0, 0), tip=1, pole=None):
    """turns a weapon so that its long axis runs along +Z and its broad side along `wide`. pole(S): the points that show its direction, if a heavy head would mislead. Gives the matrix and the box it fills afterwards"""
    p = Part('look', path); a = p.S[p.F]; a = a if pole is None else a[pole(p.S)[p.F].all(1)]; w = np.linalg.norm(np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0]), axis=1); c = a.mean(1); c = c-(c*w[:, None]).sum(0)/w.sum(); _, R = np.linalg.eigh((c*w[:, None]).T@c); z = R[:, 2]*np.sign(R[1, 2])*tip; x = unit(v3(1, 0, 0)-z*z[0]); y = np.cross(z, x); W = v3(*wide); M = np.outer(W, x)+np.outer(np.cross([0, 0, 1], W), y)+np.outer([0, 0, 1], z); q = p.S@M.T; return M, q.min(0), q.max(0), p
def paw(F, sd, at, r=.0205, bar=.0175, color=(.10, .06, .045), nail=None, wrist=.050, back=.105, tris=460, long=1., bone=None, name=None):
    """a closed fist around a handle that runs along +Z through `at`: knuckles outwards, thumb in front. r: thickness of a finger, bar: of the handle, back: from the handle to the wrist"""
    from skimage.measure import marching_cubes
    sg = 1 if sd == 'l' else -1; g = .0030; lo = np.array([-back-.02, -.085, -.115]); hi = np.array([.085, .080, .115]); ax = [np.arange(a, b, g) for a, b in zip(lo, hi)]; X, Y, Z = np.meshgrid(*ax, indexing='ij'); Q = np.stack([X, Y, Z], -1).reshape(-1, 3); R0 = bar+r*.92; pitch = 1.86*r
    def cap(a, b, ra, rb): a, b = np.array(a, float), np.array(b, float); d = b-a; t = np.clip((Q-a)@d/(d@d), 0, 1); return np.linalg.norm(Q-a-t[:, None]*d, axis=1)-(ra+(rb-ra)*t)
    def smin(a, b, k): h = np.clip(.5+.5*(b-a)/k, 0, 1); return b*(1-h)+a*h-k*h*(1-h)
    def box(c, h, rr): q = np.abs(Q-np.array(c))-(np.array(h)-rr); return np.linalg.norm(np.maximum(q, 0), axis=1)+np.minimum(q.max(1), 0)-rr
    on = lambda deg, z, k=1.: (R0*k*math.sin(math.radians(deg))*1., R0*k*math.cos(math.radians(deg)), z)
    fingers = np.full(len(Q), 9.); tag = np.zeros(len(Q))
    for i in range(4):
        z = (1.5-i)*pitch; s = (.98, 1.05, 1., .88)[i]*r; k = (1.02, 1.10, 1.06, .96)[i]*long; f = np.full(len(Q), 9.); pts = [on(-28, z*.94, 1.06*k), on(66, z, 1.13*k), on(150, z, 1.08*k), on(238, z*.97, .98)]
        for j in range(3): f = smin(f, cap(pts[j], pts[j+1], s*(1.04, 1., .94)[j], s*(1., .94, .80)[j]), .004)
        f = smin(f, np.linalg.norm(Q-np.array(on(66, z, 1.15*k)), axis=1)-s*1.12, .006); fingers = smin(fingers, f, .0022)
    palm = smin(box((-.018-bar, .010, -.001), (.030, .036, 1.86*pitch), .020), cap((-back, .004, 0), (-.045, .008, 0), wrist, wrist*.92), .030); thenar = cap((-.062, -.012, 1.0*pitch), (-.026, -.040, 1.75*pitch), 1.25*r, 1.10*r); palm = smin(palm, thenar, .016); thumb = smin(cap((-.026, -.040, 1.75*pitch), (.016, -R0-r*1.05, 1.42*pitch), 1.06*r, .98*r), cap((.016, -R0-r*1.05, 1.42*pitch), (.046, -R0-r*.55, .92*pitch), .98*r, .78*r), .006)
    d = smin(smin(palm, fingers, .0055), thumb, .0035); d = np.maximum(d, -(np.hypot(Q[:, 0], Q[:, 1])-bar*.93)); d = np.maximum(d, -(Q[:, 0]+back)); V, T, _, _ = marching_cubes(d.reshape(X.shape), 0., spacing=(g, g, g)); V = V+lo; T = T if np.einsum('ij,ij->', np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]), V[T].mean(1)-V.mean(0)) > 0 else T[:, ::-1]
    n = len(V); base = np.array(color, float); rnd = np.random.default_rng(3); grain = .5+.5*np.sin(V[:, 0]*310+3*np.sin(V[:, 2]*190))*np.sin(V[:, 2]*260+2*np.sin(V[:, 1]*240)); up = np.clip(V[:, 1]/.055, -1, 1); c = base[None]*(1+.16*up+.10*(grain-.5))[:, None]
    if nail is not None:
        for i in range(4): e = np.array(on(238, (1.5-i)*pitch*.97, .98)); c = np.where((np.linalg.norm(V-e, axis=1) < r*.80)[:, None], np.array(nail)[None], c)
        c = np.where((np.linalg.norm(V-np.array([.052, -R0-r*.55, .88*pitch]), axis=1) < r*.62)[:, None], np.array(nail)[None], c)
    V = V*[sg, 1, 1]; T = T if sg > 0 else T[:, ::-1]; P = V+np.asarray(at, float); p = Part(name or 'paw_'+sd, tris=tris, texel=1.25, data=dict(S=P.copy(), P=P, F=T.astype(int), C=np.zeros((len(T), 3, 2)), col=np.clip(c, 0, 1), rou=np.full(n, .75), met=np.zeros(n), base=np.full((8, 8, 3), .5, np.float32), mr=np.full((8, 8, 3), .5, np.float32)))
    p.tint = np.concatenate([np.clip(c, 0, 1), np.ones((n, 1))], 1).astype(np.float32); p.spec = .55; F.parts.append(p); t = step((P[:, 0]-F.D['hand_'+sd][0])*sg, -.034, .030)[:, None]; names = BONES+[q[0] for q in F.bones]; eye = np.eye(len(names), dtype=np.float32); p.W = (t*eye[names.index(bone or 'hand_'+sd)]+(1-t)*eye[names.index('lowerarm_'+sd)]).astype(np.float32); say(p.name, 'fist', len(T), 'triangles'); return p
def picture(body, head=.42, hands=.30, more=None):
    """a third of such a small body is head: the shared script would give it most of the picture"""
    was = figure.warp
    def warp(s, p, tex=False):
        if p is not body: return was(s, p, tex)
        V = p.P.copy(); w = p.W[:, IDX['Head']][:, None]; V += w*(V-s.D['Head'])*head
        for a in 'lr': q = s.D['hand_'+a]; V += p.W[:, IDX['hand_'+a]][:, None]*(V-q)*hands
        if more is not None: V += more(p)
        return V*(p.texel if tex else 1.)
    figure.warp = warp
def fingers(F, side, bends=(62, 164, 236), keep=.25, thumb=((.42, .66, .52), (.62, .74, -.30)), least=.022, root=False):
    """bends sculpted fingers along their own middle lines, for hands Fig.fist cannot read (fingers already curled, or of very different reach). The palm looks down.
    bends: where the three parts of a finger point, in degrees from straight out towards the floor. keep: how much of the spread stays. bends=None: only the thumb. thumb: the way its two parts point (out, down, forward). root: the thumb is the one that starts nearest to the wrist, not the one farthest in front. Returns the middle of the grip"""
    from scipy.sparse import csr_matrix; from scipy.sparse.csgraph import dijkstra, connected_components
    b = F.b; sg = 1 if side == 'l' else -1; C = getattr(b, 'curl', None); C = b.S.copy() if C is None else C; u = b.S[:, 0]*sg; w0 = abs(F.Js['hand_'+side][0]); H = np.nonzero(u > w0-.005)[0]; V = b.S[H]; A = b.links()[H][:, H].tocoo(); G = csr_matrix((np.linalg.norm(V[A.row]-V[A.col], axis=1)+1e-7, (A.row, A.col)), A.shape); g = dijkstra(G, directed=False, indices=np.nonzero(u[H] < w0+.004)[0], min_only=True); g[~np.isfinite(g)] = 0; A = A.tocsr(); live = []; out = []
    for g0 in np.arange(g.max()-.004, .02, -.0015):          # water going down: every finger is an island until it meets its neighbour
        q = np.nonzero(g > g0)[0]; n, lab = connected_components(A[q][:, q], directed=False); new = []
        for i in range(n):
            c = q[lab == i]; old = [o for o in live if np.isin(o[1][:1], c)[0]]; big = [o for o in old if g[o[1]].max()-o[0] > least]
            if len(big) > 1: out += [o for o in big if not o[2]]; new.append((g0, c, True))
            else: new.append((g0, np.r_[c[g[c].argmax()], c], any(o[2] for o in old)))
        live = new
    out = sorted(out, key=lambda o: -V[o[1]][:, 2].mean())[:5]; mid = []; out = sorted(out, key=lambda o: o is not min(out, key=lambda q: q[0])) if root else out; say(side, 'hand:', len(out), 'fingers', [round(float(g[o[1]].max()-o[0]), 3) for o in out])
    for i, (g0, c, _) in enumerate(out if bends else out[:1]):
        c = np.unique(c); L = g[c].max()-g0; t = (g[c]-g0)/L; kn = np.linspace(0, 1, 9); P = np.array([V[c][np.abs(t-k) < .09].mean(0) for k in kn[:-1]]+[V[c][t > .96].mean(0)]); T0 = unit(P[2]-P[0]); r = np.median(np.linalg.norm(np.cross(V[c][t < .3]-P[0], T0), axis=1)); back = .34; ts = np.linspace(-back, 1.12, 74); ds = (ts[1]-ts[0])*L; old = np.zeros((74, 3))
        from scipy.interpolate import CubicSpline
        sp = CubicSpline(kn, P, bc_type='natural'); ins = (ts >= 0) & (ts <= 1); old[ins] = sp(ts[ins]); old[ts < 0] = sp(0)+(ts[ts < 0]*L)[:, None]*T0; old[ts > 1] = sp(1)+((ts[ts > 1]-1)*L)[:, None]*unit(sp(1)-sp(.9)); To = unit(np.gradient(old, axis=0))
        for _ in range(3): To = unit(np.r_[To[:1], (To[:-2]+To[1:-1]+To[2:])/3, To[-1:]])
        ln = np.linalg.norm(np.gradient(old, axis=0), axis=1)
        if i == 0: goal = [unit(v3(sg*a, -d, f_)) for a, d, f_ in thumb]; at = [(-.24, .10), (.36, .62)]
        else: z = T0[2]*keep; goal = [unit(v3(sg*np.cos(np.radians(a)), -np.sin(np.radians(a)), z*np.cos(np.radians(a)))) for a in bends]; at = [(-.24, .06), (.24, .44), (.60, .78)]
        Tn = np.repeat(To[:1], 74, 0)
        for d, (a0, a1) in zip(goal, at):
            for j, w in enumerate(step(ts, a0, a1)):
                if w > 0: k, a = arc(Tn[j], d); Tn[j] = spin(Tn[j][None], np.zeros(3), k, a*w)[0]
        new = old[0]+np.r_[np.zeros((1, 3)), np.cumsum((Tn[1:]+Tn[:-1])/2*ln[1:, None], 0)]
        def frames(T):
            n_ = unit(np.cross(T[0], [0, 0, 1.])); R = [n_]
            for j in range(1, len(T)): k, a = arc(T[j-1], T[j]); R.append(unit(spin(R[-1][None], np.zeros(3), k, a)[0]))
            R = np.array(R); return np.stack([T, R, np.cross(T, R)], 1)
        Fo, Fn = frames(To), frames(Tn); inn = np.zeros(len(V), bool); inn[c] = True; d0 = V-P[0]; along = d0@T0/L; off = np.linalg.norm(np.cross(d0, T0), axis=1); others = np.zeros(len(V), bool)
        for o in out: others[o[1]] = True
        root = ~others & (along > -back) & (along < .22) & (off < r*2.0); ix = np.r_[c, np.nonzero(root)[0]]; tt = np.r_[t, along[root]]; lat = np.r_[np.ones(len(c)), step(off[root], r*2.0, r*1.05)]
        # the nearest place of the middle line, close to where the distance from the wrist says it is
        D = np.linalg.norm(V[ix][:, None]-old[None], axis=2)+np.abs(tt[:, None]-ts[None])*L*.5; j = D.argmin(1); e = V[ix]-old[j]; s_ = np.clip((e*To[j]).sum(1)/ds, -.5, .5); j2 = np.clip(j+np.sign(s_).astype(int), 0, 73); a_ = np.abs(s_)[:, None]
        put_ = lambda j: new[j]+np.einsum('ni,nij->nj', np.einsum('nij,nj->ni', Fo[j], V[ix]-old[j]), Fn[j])
        Q = put_(j)*(1-a_)+put_(j2)*a_; C[H[ix]] += (Q-V[ix])*lat[:, None]
        if i: mid.append(new[(ts > .1) & (ts < 1)].mean(0))
    b.curl = C; return np.mean(mid[:3], 0) if mid else None
def roll(F, side, u0, rs, least, joints=.55, gap=.028, lean=0., ramp=.010):
    """rolls the four fingers in one row, for hands whose fingers are grown together at their roots, where fingers() has too little to bend. The palm looks down.
    u0: where the bend begins, counted from the middle of the body. rs: the radius the undersides of the fingers end up with: the shaft they hold, or something large for a hand at rest. least: what lies lower than this is the thumb. joints: how much of the bend sits in the joints, which are `gap` apart. lean: how much more the little finger bends than the first one. Returns the middle of the shaft"""
    b = F.b; sg = 1 if side == 'l' else -1; C = getattr(b, 'curl', None); C = b.S.copy() if C is None else C; m = np.nonzero((b.S[:, 0]*sg > u0) & (b.S[:, 1] > least))[0]; s, y, z = b.S[m, 0]*sg-u0, b.S[m, 1], b.S[m, 2]; ds = .0005; ts = np.arange(0, s.max()+.004, ds)
    at = np.arange(.002, s.max()*.72, .004); lo, hi = (np.array([np.percentile(y[np.abs(s-q) < .003], k) for q in at]) for k in (4, 90)); c = np.polyfit(at, lo, 1); half = np.interp(ts, at, np.maximum(gaussian_filter1d(hi-lo, 2., mode='nearest')/2, .004)); zc = (np.percentile(z, 2)+np.percentile(z, 98))/2; w = np.clip((zc-z)/(np.ptp(z)/2), -1, 1); say(side, 'hand rolled:', round(float(s.max()), 3), 'long, thick', (half[[0, len(half)//2, -1]]*2).round(3), 'underside rises', round(float(c[0]), 2)); out = []; ks = np.linspace(-1, 1, 9)
    for k_ in ks:
        kap = (1+lean*k_)/(rs+half)*step(ts, 0, ramp)*(1+joints*np.cos(2*np.pi*ts/gap)); th = np.arctan(c[0])-np.r_[0, np.cumsum(kap[1:]+kap[:-1])/2*ds]; e = np.stack([np.cos(th), np.sin(th)], 1)*(1-kap*half)[:, None]; B = np.array([u0, np.polyval(c, 0)])+np.r_[np.zeros((1, 2)), np.cumsum((e[1:]+e[:-1])/2*ds, 0)]; out.append(np.c_[B, -np.sin(th), np.cos(th)])
    out = np.array(out); f = (w+1)/2*(len(ks)-1); i = np.clip(f.astype(int), 0, len(ks)-2); f = (f-i)[:, None]; j = np.clip(s/ds, 0, len(ts)-1.001); j0 = j.astype(int); j = (j-j0)[:, None]; q = (out[i, j0]*(1-j)+out[i, j0+1]*j)*(1-f)+(out[i+1, j0]*(1-j)+out[i+1, j0+1]*j)*f; h = (y-np.polyval(c, s))[:, None]; new = q[:, :2]+h*q[:, 2:]
    C[m, 0], C[m, 1] = new[:, 0]*sg, new[:, 1]; b.curl = C; k = ts > ramp*1.5; mid = (out[len(ks)//2][k, :2]-rs*out[len(ks)//2][k, 2:]).mean(0); return np.array([mid[0]*sg, mid[1], zc])
