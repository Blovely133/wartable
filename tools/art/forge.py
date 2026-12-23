"""Builds characters: licensed-free bodies and outfits + my own modelled parts -> one mesh, one painted texture, three levels of detail."""
import numpy as np, math, os, cv2
from rig import *
RNG = np.random.default_rng
def V3(*a): return np.array(a, float)
def smooth(x, a, b): t = np.clip((np.asarray(x, float)-a)/(b-a), 0, 1); return t*t*(3-2*t)
def hexlin(h): h = h.lstrip('#'); c = np.array([int(h[i:i+2], 16)/255 for i in (0, 2, 4)]); return c
def catmull(P, n):
    P = np.asarray(P, float); m = len(P); Q = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]]); t = np.linspace(0, m-1, n); i = np.minimum(t.astype(int), m-2); f = (t-i)[:, None]; a, b, c, d = Q[i], Q[i+1], Q[i+2], Q[i+3]
    return .5*((2*b)+(-a+c)*f+(2*a-5*b+4*c-d)*f*f+(-a+3*b-3*c+d)*f**3)

NAN = float('nan'); NOUV = (0., 0., NAN, NAN)      # a corner's uv: (paint u, paint v, unwrap u, unwrap v); NaN = let Blender unwrap it
class Part:
    """verts, faces (tri or quad index lists), one material name, per-corner source uv, per-vertex {bone: weight}"""
    def __init__(s, V, F, mat, uv=None, W=None): s.V = np.asarray(V, float); s.F = [list(f) for f in F]; s.mat = mat; s.uv = uv if uv is not None else [[NOUV]*len(f) for f in s.F]; s.W = W if W is not None else [{} for _ in s.V]; s.bev = 0; s.flat = False; s.sub = 0; s.keep = False
    def copy(s): p = Part(s.V.copy(), s.F, s.mat, [list(u) for u in s.uv], [dict(w) for w in s.W]); p.bev, p.flat, p.sub, p.keep = s.bev, s.flat, s.sub, s.keep; return p
    def move(s, *t): s.V = s.V+np.array(t if len(t) == 3 else t[0], float); return s
    def rot(s, axis, deg, o=(0, 0, 0)): s.V = qrot(aa(axis, deg), s.V-np.array(o, float))+np.array(o, float); return s
    def scale(s, k, o=(0, 0, 0)): s.V = (s.V-np.array(o, float))*np.array(k, float)+np.array(o, float); return s
    def on(s, bone): s.W = [{bone: 1.} for _ in s.V]; return s
    def by(s, fn): s.W = [fn(v) for v in s.V]; return s
    def bevel(s, w): s.bev = w; return s
    def hard(s): s.flat = True; return s
    def subd(s, n=1): s.sub = n; return s
    def as_(s, mat): s.mat = mat; return s
    def mirror(s):
        p = s.copy(); p.V[:, 0] *= -1; p.F = [f[::-1] for f in p.F]; p.uv = [u[::-1] for u in p.uv]; sw = lambda b: b[:-2]+('_r' if b.endswith('_l') else '_l') if b.endswith(('_l', '_r')) else b; p.W = [{sw(b): w for b, w in d.items()} for d in p.W]; return p
    def where(s, fn):
        """keep faces whose centre passes fn(centre)"""
        k = [i for i, f in enumerate(s.F) if fn(s.V[f].mean(0))]; return s.pick(k)
    def pick(s, k):
        F = [s.F[i] for i in k]; used = sorted({v for f in F for v in f}); m = {v: i for i, v in enumerate(used)}; p = Part(s.V[used], [[m[v] for v in f] for f in F], s.mat, [s.uv[i] for i in k], [dict(s.W[v]) for v in used]); p.bev, p.flat, p.keep = s.bev, s.flat, s.keep; return p
    def normals(s):
        N = np.zeros_like(s.V)
        for f in s.F:
            p = s.V[f]; n = np.cross(p[1]-p[0], p[2]-p[0]) if len(f) == 3 else np.cross(p[2]-p[0], p[3]-p[1]); N[f] += n
        return N/np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
def merge(ps):
    V = []; F = []; uv = []; W = []; o = 0
    for p in ps: V.append(p.V); F += [[i+o for i in f] for f in p.F]; uv += p.uv; W += p.W; o += len(p.V)
    q = Part(np.vstack(V), F, ps[0].mat, uv, W); q.bev, q.flat = ps[0].bev, ps[0].flat; return q

# ---------------------------------------------------------------- shapes
def frames(P, up):
    T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); U = np.zeros_like(P); u = np.array(up, float); u = u-T[0]*(u@T[0]); u /= np.linalg.norm(u); U[0] = u
    for i in range(1, len(P)): u = qrot(between(T[i-1], T[i]), U[i-1]); u -= T[i]*(u@T[i]); U[i] = u/np.linalg.norm(u)
    return T, U, np.cross(T, U)
def tube(P, r, n=8, up=(0, 0, 1), m=None, mat='leather', cap=True, lobes=0, depth=0., flat=None, twist=0, vscale=1):
    """round or flattened tube along a smooth path; lobes carve grooves (hair, rope)"""
    P = np.asarray(P, float); m = m or max(len(P)*3, 6); L = len(P); Q = catmull(P, m) if L > 2 else np.linspace(P[0], P[-1], m); t = np.linspace(0, 1, m); s = np.linspace(0, 1, L if np.ndim(r) else 2); R = np.interp(t, np.linspace(0, 1, len(r)), r) if np.ndim(r) else np.full(m, float(r)); fl = np.interp(t, np.linspace(0, 1, len(flat)), flat) if np.ndim(flat) else np.full(m, flat or 1.)
    T, U, B = frames(Q, up); a = np.arange(n)*2*np.pi/n; V = []; tw = np.radians(twist)*t
    for i in range(m):
        k = 1-depth*(.5-.5*np.cos(lobes*a)) if lobes else np.ones(n); c, s_ = np.cos(a+tw[i]), np.sin(a+tw[i]); V.append(Q[i]+R[i]*k[:, None]*(np.outer(c, U[i])*fl[i]+np.outer(s_, B[i])))
    V = np.vstack(V); F = []; uv = []; C_ = 2*np.pi*R.mean(); d_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); c4 = lambda a, b: (a, t[b]*vscale, a*C_, d_[b])
    for i in range(m-1):
        for j in range(n): k = (j+1) % n; F.append([i*n+j, i*n+k, i*n+n+k, i*n+n+j]); uv.append([c4(j/n, i), c4((j+1)/n, i), c4((j+1)/n, i+1), c4(j/n, i+1)])
    if cap:
        for e, i in ((0, 0), (1, m-1)):
            V = np.vstack([V, Q[i]]); c = len(V)-1
            for j in range(n): k = (j+1) % n; F.append([c, i*n+k, i*n+j] if e == 0 else [c, i*n+j, i*n+k]); uv.append([(j/n+.5/n, t[i]*vscale, NAN, NAN)]*3)
    return Part(V, F, mat, uv)
def lathe(prof, n=12, mat='gold', o=(0, 0, 0), closed=False):
    """profile of (radius, height) spun round +Y"""
    pr = np.array(prof, float); m = len(pr); a = np.arange(n)*2*np.pi/n; V = np.vstack([np.stack([r*np.sin(a), np.full(n, y), r*np.cos(a)], 1) for r, y in pr]); F = []; uv = []; d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]); D_ = max(d[-1], 1e-6); d /= D_; C_ = 2*np.pi*pr[:, 0].mean(); c4 = lambda a, b: (a, d[b], a*C_, d[b]*D_)
    for i in range(m-1):
        for j in range(n): k = (j+1) % n; F.append([i*n+j, i*n+k, i*n+n+k, i*n+n+j]); uv.append([c4(j/n, i), c4((j+1)/n, i), c4((j+1)/n, i+1), c4(j/n, i+1)])
    if not closed:
        for e, i in ((0, 0), (1, m-1)):
            if pr[i, 0] > 1e-4: F.append([i*n+j for j in (range(n-1, -1, -1) if e == 0 else range(n))]); uv.append([(j/n, d[i], NAN, NAN) for j in range(n)])
    return weld(Part(V+np.array(o, float), F, mat, uv))
def weld(p, eps=1e-5):
    k = {}; m = []; keep = []
    for i, v in enumerate(p.V):
        q = tuple(np.round(v/eps).astype(np.int64)); 
        if q not in k: k[q] = len(keep); keep.append(i)
        m.append(k[q])
    F = []; uv = []
    for f, u in zip(p.F, p.uv):
        g = []; w = []
        for i, c in zip(f, u):
            j = m[i]
            if j not in g: g.append(j); w.append(c)
        if len(g) > 2: F.append(g); uv.append(w)
    p.V = p.V[keep]; p.W = [p.W[i] for i in keep]; p.F = F; p.uv = uv; return p
def sheet(fn, nu, nv, mat='cloth', thick=.012, back=None, close=False):
    """cloth: fn(u, v) -> point, both 0..1; gets real thickness so both sides show"""
    us = np.linspace(0, 1, nu+(0 if close else 0)); vs = np.linspace(0, 1, nv); G_ = np.array([[fn(u, v) for u in us] for v in vs]); du = np.gradient(G_, axis=1); dv = np.gradient(G_, axis=0); N = np.cross(du, dv); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); th = np.vectorize(thick)(*np.meshgrid(us, vs)) if callable(thick) else np.full((nv, nu), thick); A = G_+N*th[..., None]/2; B = G_-N*th[..., None]/2; V = np.vstack([A.reshape(-1, 3), B.reshape(-1, 3)]); o = nu*nv; F = []; uv = []; tags = []; W_ = np.linalg.norm(np.diff(G_, axis=1), axis=2).sum(1).mean(); L_ = np.linalg.norm(np.diff(G_, axis=0), axis=2).sum(0).mean()
    for j in range(nv-1):
        for i in range(nu-1):
            a, b, c, d = j*nu+i, j*nu+i+1, j*nu+nu+i+1, j*nu+nu+i; q = [(us[x], vs[y], us[x]*W_, vs[y]*L_) for x, y in ((i, j), (i+1, j), (i+1, j+1), (i, j+1))]; F.append([a, b, c, d]); uv.append(q); tags.append(0); F.append([o+d, o+c, o+b, o+a]); uv.append([(x, y, z+W_*2, w) for x, y, z, w in q[::-1]]); tags.append(1)
    rim = [(j*nu+nu-1, j*nu+2*nu-1) for j in range(nv-1)]+[(j*nu+nu, j*nu) for j in range(nv-1)]+[((nv-1)*nu+i+1, (nv-1)*nu+i) for i in range(nu-1)]+[(i, i+1) for i in range(nu-1)]
    for a, b in rim:
        F.append([b, a, o+a, o+b]); ua = lambda k: (us[k % nu], vs[k//nu], NAN, NAN); uv.append([ua(b), ua(a), ua(a), ua(b)]); tags.append(2)
    p = Part(V, F, mat, uv); p.tags = tags; p.u = np.tile(np.tile(us, nv), 2); p.v = np.tile(np.repeat(vs, nu), 2)
    if back: q = p.pick([i for i, t in enumerate(tags) if t == 1]); q.mat = back; f = p.pick([i for i, t in enumerate(tags) if t != 1]); f.back = q; return f
    return p
def both(p): return [p, p.back] if hasattr(p, 'back') else [p]
def box(w, h, d, mat='metal', bev=.01): x, y, z = w/2, h/2, d/2; V = [[-x, -y, -z], [x, -y, -z], [x, y, -z], [-x, y, -z], [-x, -y, z], [x, -y, z], [x, y, z], [-x, y, z]]; F = [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [3, 7, 6, 2], [1, 2, 6, 5], [0, 4, 7, 3]]; return Part(V, F, mat, [[(a, b, NAN, NAN) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]]*6).bevel(bev)
def prism(poly, d, mat='metal', bev=.006, taper=1.):
    """a flat outline (x, y) given depth d along z; taper shrinks the front and back faces for blades"""
    P = np.array(poly, float); n = len(P); c = P.mean(0); V = np.vstack([np.c_[c+(P-c)*taper, np.full(n, -d/2)], np.c_[c+(P-c)*taper, np.full(n, d/2)]]); F = [list(range(n))[::-1], list(range(n, 2*n))]+[[i, (i+1) % n, n+(i+1) % n, n+i] for i in range(n)]; return Part(V, F, mat).bevel(bev)
def ball(r, mat='gem', n=12, m=8, sq=(1, 1, 1), o=(0, 0, 0)): a = np.linspace(-np.pi/2, np.pi/2, m); return lathe([(max(r*np.cos(t), 0), r*np.sin(t)) for t in a], n, mat).scale(sq).move(o)
def rock(w, h, d, seed=0, mat='stone', n=26, bev=.012, rough=.16):
    from scipy.spatial import ConvexHull
    g = RNG(seed); P = g.uniform(-1, 1, (n, 3)); P = np.sign(P)*np.abs(P)**.45; P *= 1-rough*g.random((n, 1)); P *= np.array([w, h, d])/2; H = ConvexHull(P); V = P[H.vertices]; m = {v: i for i, v in enumerate(H.vertices)}; F = []; c = V.mean(0)
    for s in H.simplices:
        f = [m[i] for i in s]; q = V[f]; 
        if np.cross(q[1]-q[0], q[2]-q[0])@(q.mean(0)-c) < 0: f = f[::-1]
        F.append(f)
    p = Part(V, F, mat).bevel(bev).hard(); return p
def blade(L, w, t, mat='steel', curve=0., m=9, tip=.25, base=1., belly=0.):
    """double-edged blade along +Z with a raised spine"""
    z = np.linspace(0, 1, m); V = []; 
    for q in z: k = (base+(1-base)*min(1, q*4))*(1+belly*math.sin(q*math.pi))*(1 if q < 1-tip else max(0.02, math.sqrt(max(0, 1-((q-(1-tip))/tip)**1.7)))); x = curve*q*q; V += [[x-w/2*k, 0, q*L], [x, t/2*(.4+.6*k), q*L], [x+w/2*k, 0, q*L], [x, -t/2*(.4+.6*k), q*L]]
    F = []; uv = []
    for i in range(m-1):
        for j in range(4): k = (j+1) % 4; F.append([i*4+k, i*4+j, i*4+4+j, i*4+4+k]); uv.append([(a, z[b], a*w*2.2, z[b]*L) for a, b in (((j+1)/4, i), (j/4, i), (j/4, i+1), ((j+1)/4, i+1))])
    F += [[0, 1, 2, 3], [(m-1)*4+3, (m-1)*4+2, (m-1)*4+1, (m-1)*4]]; uv += [[(0, 0, NAN, NAN)]*4, [(0, 1, NAN, NAN)]*4]; return Part(V, F, mat, uv).hard()
def shell(src, fn, off=.012, thick=.012, mat='metal', smooth_it=2, grow=None):
    """armour cut from the body: faces passing fn(centre, normal), pushed out and given thickness"""
    N = src.normals(); k = [i for i, f in enumerate(src.F) if fn(src.V[f].mean(0), N[f].mean(0))]; p = weld(src.pick(k), 1e-4); V = p.V; n = len(V); nb = [set() for _ in range(n)]; cnt = {}
    for f in p.F:
        for a, b in zip(f, f[1:]+f[:1]): nb[a].add(b); nb[b].add(a); e = (min(a, b), max(a, b)); cnt[e] = cnt.get(e, 0)+1
    edge = [e for e, c in cnt.items() if c == 1]; rim = {}; 
    for a, b in edge: rim.setdefault(a, []).append(b); rim.setdefault(b, []).append(a)
    for _ in range(smooth_it): V = np.array([(V[i]*.4+.6*V[list(rim[i])].mean(0) if i in rim else V[i]*.4+.6*V[list(nb[i])].mean(0)) if nb[i] else V[i] for i in range(n)])
    p.V = V; N = p.normals(); g = np.array([grow(v) for v in V])[:, None] if grow else 1.; A = V+N*(off+thick)*g; B = V+N*off*.4*g; F = [f for f in p.F]+[[i+n for i in f[::-1]] for f in p.F]; uv = [[NOUV]*len(f) for f in F]; have = {(a, b) for f in p.F for a, b in zip(f, f[1:]+f[:1])}
    for a, b in edge:
        if (a, b) not in have: a, b = b, a
        F.append([b, a, a+n, b+n]); uv.append([NOUV]*4)
    return Part(np.vstack([A, B]), F, mat, uv, [dict(w) for w in p.W]*2)

# ---------------------------------------------------------------- source bodies
FINGERS = [f'{f}_0{k}_{s}' for s in 'lr' for f in ('thumb', 'index', 'middle', 'ring', 'pinky') for k in (1, 2, 3)]+[f'{f}_04_leaf_{s}' for s in 'lr' for f in ('thumb', 'index', 'middle', 'ring', 'pinky')]
class Source:
    """Loads one body or outfit file, moves it onto a shared skeleton, closes the hands and folds the finger bones into them."""
    rigs = {}
    @classmethod
    def rig(c, p):
        if p not in c.rigs: c.rigs[p] = Rig(p)
        return c.rigs[p]
    def __init__(s, female, fist=(1., .35)):
        s.female = female; s.canon = s.rig(OUT+f"/Outfits/{'Female' if female else 'Male'}_Ranger.gltf"); s.J = {k: v.copy() for k, v in s.canon.J.items()}; s.grip = s.pose(fist)
    def pose(s, fist):
        """finger turns taken from the sword stance (closed) and the idle (open), blended"""
        A = s.rig(C+'/ual1/UAL1_Standard.glb'); R0 = A.rest_world(); out = {}
        if not hasattr(Source, '_fp'):
            def sample(clip, bones):
                a = next(x for x in A.g.j['animations'] if x['name'] == clip); q = {}
                for c in a['channels']:
                    if c['target']['path'] == 'rotation': q[A.name[c['target']['node']]] = A.g.acc(a['samplers'][c['sampler']]['output'])[0].astype(float)
                W = {}
                def w(i):
                    n = A.name[i]
                    if n not in W: r = q.get(n, np.array(A.N[i].get('rotation', [0, 0, 0, 1.]))); W[n] = qmul(w(A.par[i]), r) if i in A.par else r
                    return W[n]
                D = {b: qnorm(qmul(w(A.id[b]), qinv(R0[b]))) for b in bones+['hand_l', 'hand_r']}; return {b: qmul(qinv(D['hand_'+b[-1]]), D[b]) for b in bones}
            Source._fp = (sample('Sword_Idle', FINGERS), sample('Idle_Loop', FINGERS))
        cl, op = Source._fp
        for b in FINGERS:
            k = fist[1 if b.endswith('_l') else 0]; c = cl[b[:-1]+'r']; 
            if b.endswith('_l'): c = c*np.array([1, -1, -1, 1])     # the left fist is the right one mirrored
            o = op[b]; out[b] = slerp(o, c, k)
        return out
    def load(s, path, mats=None):
        R = s.rig(path); g = R.g; sk = g.j['skins'][0]['joints']; nm = [R.name[j] for j in sk]; parts = {}; canonW = s.canon.rest_world(); srcW = R.rest_world(); T = {}
        for n in nm:       # source bind -> shared bind: same bone directions, shared joint place
            q = qmul(canonW[n], qinv(srcW[n])); T[n] = (q, R.J[n], s.J[n])
        F0 = {}
        def fq(n):         # finger pose in model space, about the shared joints
            if n in F0: return F0[n]
            side = n[-1]; chain = n.rsplit('_', 2) if 'leaf' not in n else n.split('_'); base = n.split('_')[0]; k = 4 if 'leaf' in n else int(n.split('_')[1]); par = None if k == 1 else f'{base}_0{k-1}_{side}'; hj = s.J['hand_'+side]
            if par is None: p = s.J[n]; F0[n] = (s.grip[n], p)
            else: pq, pp = fq(par); F0[n] = (s.grip[n], pp+qrot(pq, s.J[n]-s.J[par]))
            return F0[n]
        for me in g.j['meshes']:
            for pr in me['primitives']:
                at = pr['attributes']; V = g.acc(at['POSITION']).astype(float); uv = g.acc(at['TEXCOORD_0']).astype(float)*[1, -1]+[0, 1]; J = g.acc(at['JOINTS_0']); W = g.acc(at['WEIGHTS_0']).astype(float); W /= W.sum(1, keepdims=True); I = g.acc(pr['indices'])[:, 0].reshape(-1, 3); m = g.j['materials'][pr['material']]['name']; O = np.zeros_like(V)
                for c in range(4):
                    for b in np.unique(J[:, c]):
                        k = (J[:, c] == b) & (W[:, c] > 0); n = nm[b]; q, a, d = T[n]; x = qrot(q, V[k]-a)+d
                        if n in s.grip: fqn, fp = fq(n); x = qrot(fqn, x-s.J[n])+fp
                        O[k] += x*W[k, c][:, None]
                w = []
                for i in range(len(V)):
                    d = {}
                    for c in range(4):
                        if W[i, c] > .004: n = nm[J[i, c]]; n = 'hand_'+n[-1] if n in s.grip or n.split('_')[0] in ('thumb', 'index', 'middle', 'ring', 'pinky') else 'ball_'+n[-1] if n.startswith('ball') else 'pelvis' if n == 'root' else n; d[n] = d.get(n, 0)+W[i, c]
                    w.append(d)
                a = uv[I]; mir = ((a[:, 1, 0]-a[:, 0, 0])*(a[:, 2, 1]-a[:, 0, 1])-(a[:, 1, 1]-a[:, 0, 1])*(a[:, 2, 0]-a[:, 0, 0])) > 0; p = weld(Part(O, I, m, [[(uv[i][0], uv[i][1], uv[i][0]+3*k, uv[i][1]) for i in t] for t, k in zip(I, mir)], w), 1e-5); parts.setdefault((me['name'], m), []).append(p)
        return {k: merge(v) for k, v in parts.items()}
