"""Trees, bushes, ferns and rocks (CC0 models) rebuilt for a headset: fewer, bigger leaf cards, painted leaves, three levels of detail, and where they all stand."""
import paths as _P
import sys, numpy as np, cv2, json, pickle, ctypes, math
sys.path.insert(0, _P.CC0); sys.path.insert(0, _P.ART)
from glb import G; import meshoptimizer as mo; from meshoptimizer._loader import lib as _L
_f, _u, _z = ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_uint), ctypes.c_size_t
_L.meshopt_simplifyWithAttributes.argtypes = [_u, _u, _z, _f, _z, _z, _f, _z, _f, _z, ctypes.POINTER(ctypes.c_ubyte), _z, ctypes.c_float, ctypes.c_uint, _f]; _L.meshopt_simplifyWithAttributes.restype = _z
N_ = (_P.CC0+'/nature/glTF/'); TX = (_P.CC0+'/nature/Textures/'); OUT = (_P.WORLD+'/')
LAY = {'Bark_NormalTree': 0, 'Bark_TwistedTree': 1, 'Bark_DeadTree': 2, 'Leaves_NormalTree': 3, 'Leaves_TwistedTree': 4, 'Leaves_Pine': 5, 'Leaves': 6, 'Flowers': 6, 'Rocks': 7}
def prims(name):
    g = G(N_+name+'.gltf'); out = []
    for m in g.j['meshes']:
        for p in m['primitives']: a = p['attributes']; out.append((g.j['materials'][p['material']]['name'].split('.')[0], g.acc(a['POSITION']).astype(np.float32), g.acc(a['NORMAL']).astype(np.float32), g.acc(a['TEXCOORD_0']).astype(np.float32), g.acc(p['indices'])[:, 0].astype(np.uint32)))
    return out
def simp(V, N, U, I, tris, err=.05):
    if len(I)//3 <= tris: return I
    A = np.ascontiguousarray(np.concatenate([N*.5, U], 1), np.float32); P = np.ascontiguousarray(V, np.float32); d = np.zeros(len(I), np.uint32); n = mo.simplify_with_attributes(d, I, P, A, np.float32([.2, .2, .2, .15, .15]), target_index_count=tris*3, target_error=err, options=8); r = d[:n].copy()
    if len(r)//3 > tris*1.6: d = np.zeros(len(I), np.uint32); n = mo.simplify_sloppy(d, I, P, target_index_count=tris*3, target_error=.2); r = d[:n].copy() if n > 30 else r
    return r
def limbs(V, N, U, I, tris):
    """trunk and branches are separate pieces: keep the biggest few and thin each on its own, so nothing breaks into shards"""
    q = np.round(V*2000).astype(np.int64); _, inv = np.unique(q, axis=0, return_inverse=True); inv = inv.ravel(); T = I.reshape(-1, 3); W = inv[T]; p = np.arange(inv.max()+1)
    def f(a):
        while p[a] != a: p[a] = p[p[a]]; a = p[a]
        return a
    for a, b, c in W: x, y, z = f(a), f(b), f(c); p[y] = x; p[f(c)] = x
    r = np.array([f(a) for a in W[:, 0]]); ks = np.unique(r); ar = np.array([np.linalg.norm(np.cross(V[T[r == k][:, 1]]-V[T[r == k][:, 0]], V[T[r == k][:, 2]]-V[T[r == k][:, 0]]), axis=1).sum() for k in ks]); od = np.argsort(-ar); K = int(np.clip(round(tris/30), 1, len(ks))); od = od[:K]; w = np.sqrt(ar[od]); w = w/w.sum()*tris; out = []; rep = np.full(inv.max()+1, -1, np.int64)
    for v in range(len(V)-1, -1, -1): rep[inv[v]] = v
    for j, i in enumerate(od):
        t = T[r == ks[i]]; n = max(10, int(w[j])); a = simp(V, N, U, t.ravel().astype(np.uint32).copy(), n, .08) if j == 0 else None
        if a is None or len(a)//3 > n*1.35:
            z = rep[inv[t]].ravel().astype(np.uint32); z = np.ascontiguousarray(z); d = np.zeros(len(z), np.uint32); c = mo.simplify(d, z, np.ascontiguousarray(V, np.float32), target_index_count=n*3, target_error=.25); b = d[:c].copy(); a = b if a is None or len(b) < len(a)*.8 else a
        out.append(a)
    return np.concatenate(out).astype(np.uint32)
def cards(V, I):
    """leaf cards = connected pieces of the leaf mesh"""
    p = np.arange(len(V))
    def f(a):
        while p[a] != a: p[a] = p[p[a]]; a = p[a]
        return a
    for a, b, c in I.reshape(-1, 3): x, y, z = f(a), f(b), f(c); p[y] = x; p[f(c)] = x
    r = np.array([f(a) for a in range(len(V))]); T = r[I.reshape(-1, 3)[:, 0]]; return [(np.nonzero(r == k)[0], I.reshape(-1, 3)[T == k]) for k in np.unique(T)]
def pick(C, k):
    """evenly spread subset"""
    k = min(k, len(C)); g = np.random.default_rng(1); s = [int(np.argmin(C[:, 1]))]; d = np.linalg.norm(C-C[s[0]], axis=1)
    while len(s) < k: i = int(np.argmax(d*(.8+.4*g.random(len(C))))); s.append(i); d = np.minimum(d, np.linalg.norm(C-C[i], axis=1))
    return s
def build(name, lods, scale=1., grow=1.):
    """lods: [(trunk tris, leaf cards), ...] -> per level (V, N, U, layer, ao, sway, I)"""
    P = prims(name); allV = np.vstack([p[1] for p in P]); H = allV[:, 1].max(); lv = []
    leaf = [p for p in P if LAY[p[0]] in (3, 4, 5)]; ctr = np.vstack([p[1] for p in leaf]).mean(0) if leaf else None
    for tt, nc in lods:
        Vs, Ns, Us, Ls, As, Ss, Is = [], [], [], [], [], [], []; o = 0
        for m, V, N, U, I in P:
            l = LAY[m]
            if l in (3, 4, 5):
                cs = cards(V, I); C = np.array([V[c[0]].mean(0) for c in cs]); s = pick(C, nc); k = math.sqrt(len(cs)/max(1, len(s)))*grow; R = np.percentile(np.linalg.norm((C-ctr)*[1, .8, 1], axis=1), 92)
                for i in s:
                    vi, t = cs[i]; c = C[i]; q = (V[vi]-c)*min(k, 3.4)+c; mp = np.full(len(V), -1); mp[vi] = np.arange(len(vi)); sph = (c-ctr)/max(np.linalg.norm(c-ctr), 1e-5); n = N[vi]*.35+sph*.75+np.float32([0, .25, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True); d = np.linalg.norm((q-ctr)*[1, .8, 1], axis=1)/R; ao = np.clip(.18+.82*np.clip((d-.30)/.72, 0, 1)**1.1, 0, 1)*(.66+.34*np.clip((q[:, 1]-ctr[1])/R*.8+.5, 0, 1)); Vs.append(q); Ns.append(n); Us.append(U[vi]); Ls.append(np.full(len(vi), l)); As.append(ao); Ss.append(np.clip(q[:, 1]/H, 0, 1)); Is.append(mp[t].ravel()+o); o += len(vi)
            else:
                r = limbs(V, N, U, I, tt) if l < 3 and len(I)//3 > tt else simp(V, N, U, I, tt) if l < 6 or l == 7 else I; u, inv = np.unique(r, return_inverse=True); q = V[u]; ao = np.clip(.45+.55*np.clip(q[:, 1]/(.10*H), 0, 1), 0, 1) if l < 3 else np.clip(.55+.45*q[:, 1]/max(H, .01), 0, 1); 
                if ctr is not None and l < 3: ao = ao*(1-.45*np.clip((q[:, 1]-ctr[1]*.62)/(ctr[1]*.4), 0, 1))
                Vs.append(q); Ns.append(N[u]); Us.append(U[u]); Ls.append(np.full(len(u), l)); As.append(ao); Ss.append(np.clip(q[:, 1]/H, 0, 1)**2*.4 if l < 6 else np.clip(q[:, 1]/H, 0, 1)*(l == 6)); Is.append(inv.ravel()+o); o += len(u)
        lv.append(dict(V=np.vstack(Vs)*scale, N=np.vstack(Ns), U=np.vstack(Us), L=np.concatenate(Ls), ao=np.concatenate(As), sw=np.concatenate(Ss), I=np.concatenate(Is).astype(np.uint32)))
    print(name, [len(l['I'])//3 for l in lv], 'h', round(float(lv[0]['V'][:, 1].max()), 2), 'w', round(float(np.ptp(lv[0]['V'][:, 0])), 2)); return lv
def painted_leaf(f, seed, vein=True, q=512):
    """turns a flat leaf stencil into painted leaves: each its own tone, dark base, light tip, a vein"""
    a = cv2.imread(TX+f, -1); m = cv2.resize(a[..., 3], (q, q), interpolation=cv2.INTER_AREA); b = (m > 110).astype(np.uint8); n, lb = cv2.connectedComponents(b); g = np.random.default_rng(seed); out = np.full((q, q), .5, np.float32); hue = np.zeros((q, q), np.float32); dt = cv2.distanceTransform(b, cv2.DIST_L2, 5)
    for i in range(1, n):
        k = lb == i; ys, xs = np.nonzero(k)
        if len(ys) < 20: continue
        P = np.stack([xs, ys], 1).astype(np.float32); c = P.mean(0); w, v = np.linalg.eigh(np.cov((P-c).T)); ax = v[:, 1]; ax = ax*np.sign((c-q/2)@ax or 1); t = (P-c)@ax; s = (P-c)@v[:, 0]; t = (t-t.min())/max(np.ptp(t), 1); r = np.abs(s).max(); tone = g.uniform(.74, 1.12); x = tone*(.62+.46*t)*(.86+.20*np.clip(dt[k]/max(dt[k].max(), 1), 0, 1))
        if vein: x = x*(1-.26*np.exp(-(s/(r*.10))**2))*(1+.10*np.sign(s))
        out[k] = x; hue[k] = g.uniform(-1, 1)
    out = cv2.inpaint(np.uint8(np.clip(out*160, 0, 255)), np.uint8(b == 0)*255 & np.uint8(cv2.dilate(b, np.ones((9, 9))) > 0)*255, 3, cv2.INPAINT_TELEA)/160.*1.; rgb = np.stack([out*(1+.10*hue), out, out*(1-.12*hue)], 2)*.62; return np.dstack([np.clip(rgb, 0, 1), np.clip((m/255.-.10)*1.35, 0, 1)]).astype(np.float32)
def layers(q=512):
    L = np.zeros((8, q, q, 4), np.float32)
    for i, f in enumerate(('Bark_NormalTree.png', 'Bark_TwistedTree.png', 'Bark_DeadTree.png')): a = cv2.resize(cv2.imread(TX+f, -1)[..., :3], (q, q), interpolation=cv2.INTER_AREA)[..., ::-1]/255.; l = a@np.array([.3, .59, .11]); a = a*(l[..., None]/max(l.mean(), .01))**.35; a = a/a.reshape(-1, 3).mean(0)*np.array([(.42, .31, .23), (.33, .28, .32), (.36, .32, .34)][i]); L[i, ..., :3] = np.clip(a, 0, 1); L[i, ..., 3] = 1
    L[3] = painted_leaf('Leaves_NormalTree.png', 3, q=q); L[4] = painted_leaf('Leaves_TwistedTree.png', 5, q=q); L[5] = painted_leaf('Leaf_Pine.png', 7, False, q); g = np.random.default_rng(3)
    m = L[5][..., 3]; c = np.full((q, q), .30, np.float32); r = np.random.default_rng(8)          # needles, stroke by stroke from the twig outwards
    for i in range(2600):
        t = i/2600; yy = q*(1.02-1.06*t+r.normal(0, .03)); sd = 1 if r.random() < .5 else -1; x0 = q*.5+sd*r.uniform(0, q*.30)*(1-abs(2*t-.9)*.5); L_ = r.uniform(16, 42); an = r.normal(.80, .22); p0 = (x0, yy); p1 = (x0+sd*math.cos(an)*L_, yy-math.sin(an)*L_); v = r.uniform(.30, .74)*(.70+.45*abs(x0-q*.5)/(q*.3))*(.80+.35*t); cv2.line(c, (int(p0[0]*8), int(p0[1]*8)), (int(p1[0]*8), int(p1[1]*8)), float(v), int(r.integers(1, 4)), cv2.LINE_AA, 3)
    c *= 1-.5*np.exp(-((np.arange(q)[None, :]/q-.5)/.014)**2); L[5] = np.dstack([c*.95, c, c*.84, m])
    a = cv2.resize(cv2.imread(TX+'Leaves.png', -1), (q, q), interpolation=cv2.INTER_AREA); L[6] = np.dstack([a[..., 2]/255., a[..., 1]/255., a[..., 0]/255., np.clip(a[..., 3]/255.*1.3-.08, 0, 1)]); a = cv2.resize(cv2.imread(TX+'Rocks_Diffuse.png'), (q, q), interpolation=cv2.INTER_AREA)[..., ::-1]/255.; l = a@np.array([.3, .59, .11]); a = a*.55+l[..., None]*.5; L[7, ..., :3] = np.clip(a*1.25, 0, 1); L[7, ..., 3] = 1
    # flowers share the fern layer's empty corner
    f = cv2.imread(TX+'Flowers.png', -1); print('flowers', f.shape); return L
def place():
    """every plant and stone: x, z (board units), turn, size, kind, tint"""
    import mapdata as md
    from terrain import height, MAP
    g = np.random.default_rng(77); T = []; K = {k: i for i, k in enumerate(KINDS)}; side = lambda x, z: x > z
    def tree(x, z, s=1., far=False):
        if not side(x, z): k = g.choice(['common1', 'common2', 'common3', 'common5', 'pine1', 'pine2', 'pine4'], p=[.17, .17, .13, .13, .14, .13, .13] if not far else [.10, .10, .10, .10, .2, .2, .2])
        else: k = g.choice(['twist1', 'twist3', 'twist5', 'dead1', 'dead3', 'pine4', 'pine2'], p=[.24, .24, .24, .11, .07, .05, .05] if not far else [.17, .17, .16, .10, .10, .15, .15])
        T.append([x, z, g.uniform(0, 6.283), s*g.uniform(.86, 1.16), K[k], int(g.integers(0, 4))])
    for t in MAP['trees']: tree(t[0], t[1], .92+.10*t[3])
    pts = [np.array(t[:2]) for t in MAP['trees']]
    n = 0
    while n < 430:         # the forest beyond the walls
        x, z = g.uniform(-74, 74, 2); e = max(abs(x), abs(z)); 
        if e < 58.5 or abs(md.river_s(x, z)) < 7.5: continue
        if min(np.hypot(*(p-(x, z))) for p in pts) < 2.7: continue
        pts.append(np.array([x, z])); tree(x, z, g.uniform(1., 1.45), True); n += 1
    for r in MAP['rocks']: T.append([r[0], r[1], g.uniform(0, 6.283), .26*r[3]*g.uniform(.85, 1.2), K[f'rock{1+int(g.integers(0, 3))}'], int(side(r[0], r[1]))])
    for a in np.arange(0, 1, 1/150):      # a broken cliff line round the arena
        p = a*4; s_ = int(p); f = p-s_; e = 59.8+g.uniform(-.6, 1.8); x, z = [(-e+2*e*f, -e), (e, -e+2*e*f), (e-2*e*f, e), (-e, e-2*e*f)][s_]
        if abs(md.river_s(x, z)) < 6.5: continue
        T.append([x, z, g.uniform(0, 6.283), g.uniform(.75, 1.7), K[f'rock{1+int(g.integers(0, 3))}'], int(side(x, z))])
    blocked = np.array([[int(c) for c in r] for r in MAP['blocked']]); lane = lambda x, z: float(md.lane_d(np.float32(x), np.float32(z))); path = lambda x, z: float(md.path_d(np.float32(x), np.float32(z)))
    n = 0
    while n < 620:         # undergrowth hugs the trees and leaves the lanes clear
        t = pts[int(g.integers(0, len(MAP['trees'])))]; x, z = t+g.normal(0, 1.7, 2)
        if max(abs(x), abs(z)) > 60 or lane(x, z) < 4 or path(x, z) < 1.9 or abs(md.river_s(x, z)) < 6.5 or float(md.base_d(np.float32(x), np.float32(z))) < 19: continue
        d = side(x, z); k = g.choice(['bush', 'fern', 'plant'], p=[.36, .40, .24]); T.append([x, z, g.uniform(0, 6.283), g.uniform(.75, 1.3), K[k], int(d)]); n += 1
    for t in range(-60, 61, 2):          # stones along the river
        for sd in (-1, 1):
            if g.random() < .5: continue
            q = np.array([t/1.414, t/1.414]); s0 = 1.3*math.sin(t*.13)+.7*math.sin(t*.31)+sd*g.uniform(5.2, 6.8); x, z = q[0]+s0*.7071, q[1]-s0*.7071
            if max(abs(x), abs(z)) < 57 and lane(x, z) > 4.6 and path(x, z) > 2.4: T.append([x, z, g.uniform(0, 6.283), g.uniform(.10, .26), K[f'rock{1+int(g.integers(0, 3))}'], 2])
    return np.array(T, np.float32)
KINDS = ['common1', 'common2', 'common3', 'common5', 'pine1', 'pine2', 'pine4', 'twist1', 'twist3', 'twist5', 'dead1', 'dead3', 'bush', 'fern', 'plant', 'rock1', 'rock2', 'rock3']
SRC = dict(common1=('CommonTree_1', .86, [(520, 520), (140, 130)], 1.), common2=('CommonTree_2', .84, [(560, 480), (150, 120)], 1.), common3=('CommonTree_3', .74, [(460, 460), (130, 120)], 1.), common5=('CommonTree_5', .92, [(420, 420), (120, 110)], 1.), pine1=('Pine_1', .92, [(340, 420), (90, 110)], .95), pine2=('Pine_2', .92, [(340, 420), (90, 110)], .95), pine4=('Pine_4', .78, [(360, 460), (90, 120)], .95), twist1=('TwistedTree_1', .46, [(620, 640), (160, 170)], 1.05), twist3=('TwistedTree_3', .46, [(620, 640), (160, 170)], 1.05), twist5=('TwistedTree_5', .46, [(620, 600), (160, 160)], 1.05), dead1=('DeadTree_1', .62, [(900, 0), (260, 0)], 1.), dead3=('DeadTree_3', .52, [(900, 0), (260, 0)], 1.), bush=('Bush_Common', .62, [(0, 110), (0, 36)], 1.), fern=('Fern_1', .36, [(0, 0)], 1.), plant=('Plant_1_Big', .24, [(0, 0)], 1.), rock1=('Rock_Medium_1', 1., [(342, 0), (110, 0)], 1.), rock2=('Rock_Medium_2', 1., [(244, 0), (90, 0)], 1.), rock3=('Rock_Medium_3', 1., [(420, 0), (120, 0)], 1.))
if __name__ == '__main__':
    M = {k: build(*[SRC[k][0], SRC[k][2]], scale=SRC[k][1], grow=SRC[k][3]) for k in KINDS}; L = layers(); sys.path.insert(0, _P.ART); T = place(); print('things', len(T), {k: int((T[:, 4] == i).sum()) for i, k in enumerate(KINDS)}); pickle.dump(dict(kinds=KINDS, mesh=M, layers=L, place=T), open(OUT+'nature.pkl', 'wb'))
    cv2.imwrite((_P.TMP+'/nlay.jpg'), np.hstack([np.uint8(np.clip(l[..., :3]*l[..., 3:]+np.array([.45, .2, .45])*(1-l[..., 3:]), 0, 1)[..., ::-1]*255) for l in L])[::2, ::2])
