"""What the four soldiers of the lanes share. Each is one small sculpt of about 9,000 triangles with one small picture, because up to 44 of a kind stand on the field at once.
follow: gives points new shares. ease: lets shares run into each other along the surface. sever: cuts what only touches. unseen: what nobody standing near can ever see. paw: a closed fist around a handle. upright: lays a tilted weapon straight. picture: how much of the painting head and hands get"""
import math, numpy as np, figure
from figure import *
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
def biggest(p, where, n=1):
    """of the points in `where`: only the n biggest pieces that hang together"""
    from scipy.sparse import coo_matrix; where = np.asarray(where); f = p.F[where[p.F].all(1)]; m = len(p.S); g = coo_matrix((np.ones(len(f)*2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (m, m)); _, lab = connected_components(g, directed=False); c = np.bincount(lab[where], minlength=lab.max()+1); return where & np.isin(lab, np.argsort(-c)[:n])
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
