"""Our own forest: eighteen kinds of trees, bushes, flowers and rocks, made from numbers alone and painted by foliage.py.
Every kind has two models, one for close up and one for the middle distance; far away the game shows pictures of the near one.
A crown is a handful of clumps. Each is a dark closed core that hides whatever is behind it, and bunches of leaves that lie on it like shingles: the eye meets one or two layers of leaves, not ten, and that is what a headset has to pay for.
    python forest.py   all of it -> world/forest.pkl, then packworld.py and squash.py (see FOREST_GUIDE.md)"""
import paths as _P
import sys, math, pickle, numpy as np, cv2
import foliage as F
KINDS = ['oak1', 'oak2', 'oak3', 'oak4', 'fir1', 'fir2', 'fir3', 'twist1', 'twist2', 'twist3', 'dead1', 'dead2', 'bush', 'fern', 'plant', 'rock1', 'rock2', 'rock3']
OAKBARK, CORDS, SCALES, OAK, LANCE, BOUGH, PLANTS, ROCK, MASS, NEEDLES = range(10); CUT = (OAK, LANCE, BOUGH, PLANTS)
S = lambda v, a, b: (lambda t: t*t*(3-2*t))(np.clip((np.asarray(v, float)-a)/(b-a), 0, 1))
A3 = lambda *a: np.array(a, float)
unit = lambda v: v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
polar = lambda a, r=1., y=0.: A3(math.cos(a)*r, y, math.sin(a)*r)
UP = A3(0, 1, 0)
def bez(a, b, c, d, n): t = np.linspace(0, 1, n)[:, None]; return a*(1-t)**3+b*3*t*(1-t)**2+c*3*t*t*(1-t)+d*t**3
class Model:
    """parts are added one after the other. w: moss on bark and rock; on everything else .25 = the colour of moss, .5 = only on the sunny side, 1 = only on the dusky one"""
    def __init__(s): s.part = []
    def add(s, V, I, N, U, L, ao=1., w=0., sw=None):
        V = np.asarray(V, float).reshape(-1, 3); f = lambda a: np.broadcast_to(np.asarray(a, float).reshape(-1) if np.ndim(a) else np.asarray(a, float), (len(V),)).copy(); s.part.append(dict(V=V, I=np.asarray(I, int).reshape(-1, 3), N=unit(np.asarray(N, float).reshape(-1, 3)), U=np.asarray(U, float).reshape(-1, 2), L=np.full(len(V), L), ao=f(ao), w=f(w), sw=f(np.nan if sw is None else sw)))
    def out(s, sway):
        """solid triangles first, cut-out ones after them; `cut` tells where they begin"""
        P = [p for p in s.part if p['L'][0] not in CUT or p.get('solid')]+[p for p in s.part if p['L'][0] in CUT and not p.get('solid')]; o, I, cut = 0, [], 0
        for p in P: I.append(p['I']+o); o += len(p['V']); cut += p['I'].size if p['L'][0] not in CUT or p.get('solid') else 0
        q = {k: np.concatenate([p[k] for p in P]) for k in ('V', 'N', 'U', 'L', 'ao', 'w', 'sw')}; q['sw'] = np.where(np.isnan(q['sw']), sway(q['V']), q['sw']); return dict(V=q['V'].astype(np.float32), N=q['N'].astype(np.float32), U=q['U'].astype(np.float32), L=q['L'].astype(np.uint8), ao=np.clip(q['ao'], 0, 1).astype(np.float32), sw=np.clip(q['sw'], 0, 1).astype(np.float32), w=np.clip(q['w'], 0, 1).astype(np.float32), I=np.concatenate(I).ravel().astype(np.int64), cut=cut)
# ---------------------------------------------------------------- wood
def skin(G):
    """triangles and normals of a hose: rows along, columns round, the last column repeats the first"""
    m, n = G.shape[:2]; Q = G[:, :-1]; du = np.roll(Q, -1, 1)-np.roll(Q, 1, 1); du = np.concatenate([du, du[:, :1]], 1); N = unit(np.cross(du, np.gradient(G, axis=0))); mid = G[:, :-1].mean(1, keepdims=True); f = np.sign(((G-mid)*N).sum()) or 1; i, j = np.meshgrid(np.arange(m-1), np.arange(n-1), indexing='ij'); a = (i*n+j).ravel(); T = np.stack([a, a+1, a+n, a+n, a+1, a+n+1], 1).reshape(-1, 3); v = G.reshape(-1, 3); t = v[T]; g = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); turn = ((g*(N*f).reshape(-1, 3)[T].sum(1)).sum(1) < 0); T[turn] = T[turn][:, ::-1]; return T, (N*f).reshape(-1, 3)
def hose(M, P, R, n, L, rep=1, high=1.4, shape=None, ao=1., w=0., u0=0., sw=None):
    """a tube along the points P with the radii R, n sides. shape(angle, row): a factor on the radius. The picture goes rep times round it"""
    P = np.asarray(P, float); m = len(P); R = np.broadcast_to(R, (m,)); T = unit(np.gradient(P, axis=0)); a = np.cross(T[0], [0, 0, 1] if abs(T[0][2]) < .9 else [1, 0, 0]); X = [unit(a)]
    for i in range(1, m): X.append(unit(X[-1]-T[i]*(X[-1]@T[i])))
    X = np.array(X); Y = np.cross(T, X); th = np.linspace(0, 2*np.pi, n+1); r = R[:, None]*(np.stack([shape(th, i) for i in range(m)]) if shape else np.ones((m, n+1))); G = P[:, None]+(np.cos(th)[None, :, None]*X[:, None]+np.sin(th)[None, :, None]*Y[:, None])*r[..., None]; G[:, -1] = G[:, 0]; I, N = skin(G); d = np.concatenate([np.zeros((1, n+1)), np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=2), 0)]); d = d*.5+d.mean(1, keepdims=True)*.5
    U = np.stack([np.broadcast_to(u0+rep*th/(2*np.pi), (m, n+1)), -d/high], -1); row = lambda q: np.broadcast_to(np.asarray(q, float).reshape(-1, 1) if np.ndim(q) == 1 else q, (m, n+1)).ravel(); M.add(G, I, N, U, L, row(ao), row(w), None if sw is None else row(sw)); return G
def rooty(g, n, reach, R, hs, every=4, fall=.34, gnarl=.05):
    """the foot of a trunk: every fourth corner runs out into a root"""
    s = g.uniform(.66, 1.05, n//every+1); q = g.uniform(0, 6.28, 3); form = {4: (1., .52, .10, .52), 3: (1., .22, .22)}[every]
    def shape(th, i): h = hs[i]; f = math.exp(-max(h, -.3)/fall); j = np.arange(n+1) % n; k = j % every; ridge = np.array(form)[k]*np.where(k > every/2, s[(j//every+1) % (n//every)], s[j//every]); return 1+.08*f+ridge*f*max(0, reach/R[i]-1.1)+gnarl*(np.sin(th*2+q[0]+h*1.3)+np.sin(th*3+q[1]-h*2.1))*.5
    return shape
def limb(M, a, da, b, db, r0, r1, n, seg, L, rep=1, ao=(.55, .8), high=1.4, wob=0., g=None):
    """a branch from a in direction da to b, where it points along db. wob: how much it wanders on the way, in lengths"""
    k = np.linalg.norm(b-a); t = np.linspace(0, 1, seg+1); P = bez(a, a+unit(da)*k*.42, b-unit(db)*k*.36, b, seg+1)
    if wob: x = unit(np.cross(unit(b-a), [.31, .9, .17])); y = np.cross(unit(b-a), x); q = g.uniform(0, 6.28, 4); w = np.sin(math.pi*t)**.7*wob*k; P = P+x*(w*(np.sin(t*7.5+q[0])+.5*np.sin(t*15+q[1])))[:, None]+y*(w*(np.sin(t*6.5+q[2])+.5*np.sin(t*14+q[3])))[:, None]
    R = r0+(r1-r0)*t**.8; R[0] *= .30; hose(M, P, R, n, L, rep, high, ao=ao[0]+(ao[1]-ao[0])*t); return P
# ---------------------------------------------------------------- leaves
class Cards:
    """the outline of every bunch in the paint, cut close, so that little empty air has to be drawn"""
    def __init__(s, layers): s.q, s.few = ({(L, i): s.trim(layers[L][y:y+512, x:x+512, 3], n) for L in (OAK, LANCE) for i, (y, x) in enumerate(((0, 0), (0, 512), (512, 0), (512, 512)))} for n in (8, 5)); s.bough = [s.wide(layers[BOUGH][:, x:x+512, 3]) for x in (0, 512)]
    @staticmethod
    def trim(a, n=8):
        """a polygon with at most n corners round everything painted; x from the middle, y from the lower edge, both in card widths"""
        H = cv2.convexHull(cv2.findNonZero(np.uint8(a > .35)))[:, 0].astype(float); H = list(H)
        while len(H) > n:
            best = None
            for i in range(len(H)):          # drop the edge i, i+1: its neighbours are prolonged until they meet
                p, a_, b_, q = H[i-1], H[i], H[(i+1) % len(H)], H[(i+2) % len(H)]; d, e = a_-p, b_-q; k = d[0]*e[1]-d[1]*e[0]
                if abs(k) < 1e-9: continue
                t = ((q-p)[0]*e[1]-(q-p)[1]*e[0])/k; x = p+d*t
                if t < 1: continue
                c = abs((b_-a_)[0]*(x-a_)[1]-(b_-a_)[1]*(x-a_)[0])/2
                if best is None or c < best[0]: best = (c, i, x)
            if best is None: break
            _, i, x = best; j = (i+1) % len(H); H[i] = x; H.pop(j)
        P = np.clip(np.array(H), 1, 511)/512; return np.stack([P[:, 0]-.5, 1-P[:, 1]], 1)
    @staticmethod
    def wide(a, k=5): h = len(a); return [(1-i/(k-1), float(np.abs(np.nonzero((a[max(0, int(h*(i-.6)/(k-1))):int(h*(i+.6)/(k-1))+1] > .35).any(0))[0]/512-.5).max())) for i in range(k)]
    def put(s, M, L, i, p, up, out, size, ao, soft, bulge=.20, flip=False, w=0., flat=False, sw=None):
        """one bunch: p where its twig sits, up the way it grows, out the way it faces. ao(points) and soft(points, normals): shade and normals"""
        P = (s.few if flat else s.q)[L, i]; x, y = P[:, 0]*(-1 if flip else 1), P[:, 1]; up = unit(up); out = unit(out-up*(out@up)); side = np.cross(up, out); b = .31 if i < 3 else .02 if L == OAK else .98; xy = np.stack([x, y-b], 1)
        if not flat: xy = np.vstack([[0, 0 if i < 3 else (.5-b)], xy])
        V = p+(side*xy[:, :1]+up*xy[:, 1:]-out*(bulge*(xy**2).sum(1, keepdims=True)))*size; n = len(P); I = np.stack([np.zeros(n), 1+np.arange(n), 1+(np.arange(n)+1) % n], 1) if not flat else np.stack([np.zeros(n-2), 1+np.arange(n-2), 2+np.arange(n-2)], 1); I = I.astype(int); g = np.cross(V[I[0, 1]]-V[I[0, 0]], V[I[0, 2]]-V[I[0, 0]])
        if g@out < 0: I = I[:, ::-1]
        N = unit(out+(side*xy[:, :1]+up*xy[:, 1:])*1.1); U = np.stack([xy[:, 0]*(-1 if flip else 1)+.5, 1-(xy[:, 1]+b)], 1)*.5+[.5*(i % 2), .5*(i//2)]; M.add(V, I, soft(V, N), U, L, ao(V), w, sw)
ICO = unit(np.array([(-1, 1.618, 0), (1, 1.618, 0), (-1, -1.618, 0), (1, -1.618, 0), (0, -1, 1.618), (0, 1, 1.618), (0, -1, -1.618), (0, 1, -1.618), (1.618, 0, -1), (1.618, 0, 1), (-1.618, 0, -1), (-1.618, 0, 1)])); ICOF = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
def ball(M, c, r, L, ao, tile=1.9, rough=.09, g=None, soft=None):
    """a closed core of twenty faces, each painted from the side it faces most"""
    a = g.uniform(0, 6.28, 5); q = np.array([[math.cos(a[0]), 0, math.sin(a[0])], [0, 1, 0], [-math.sin(a[0]), 0, math.cos(a[0])]]); D = ICO@q; W = c+D*r*(1+rough*np.sin(np.arange(12)*2.4+a[1]))[:, None]; seen, V, N, U, I = {}, [], [], [], []
    for t in ICOF:
        n = np.cross(W[t[1]]-W[t[0]], W[t[2]]-W[t[0]]); ax = int(np.abs(n).argmax()); h = ((2, 1), (0, 2), (0, 1))[ax]; o = []
        for x in t:
            if (x, ax) not in seen: seen[x, ax] = len(V); V.append(W[x]); N.append(D[x]/r); U.append((W[x][h[0]]/tile+a[3], -W[x][h[1]]/tile+a[4]))
            o.append(seen[x, ax])
        I.append(o if n@(W[t[0]]-c) > 0 else o[::-1])
    V = np.array(V); N = unit(np.array(N)); M.add(V, I, soft(V, N) if soft else N, U, L, ao(V))
class Crown:
    """clumps: (centre, radii). It knows how open to the sky every point of it lies"""
    def __init__(s, clumps, mid, low): s.c = [np.array(c, float) for c, _ in clumps]; s.r = [np.array(r, float) for _, r in clumps]; s.mid = np.array(mid, float); s.lo = min(c[1]-r[1] for c, r in zip(s.c, s.r)); s.hi = max(c[1]+r[1] for c, r in zip(s.c, s.r)); s.low = low
    def deep(s, V, k): return np.min([np.linalg.norm((V-c)/r, axis=1) for j, (c, r) in enumerate(zip(s.c, s.r)) if j != k] or [np.full(len(V), 9.)], 0)
    def ao(s, k, base=1., own=.34):
        c, r = s.c[k], s.r[k]; return lambda V: base*(own+(1-own)*S(np.linalg.norm((V-c)/r, axis=1), .70, 1.22))*(.48+.52*S((V[:, 1]-c[1])/r[1], -1.05, .80))*(.40+.60*S(s.deep(V, k), .88, 1.55))*(s.low+(1-s.low)*S(V[:, 1], s.lo, s.hi))
    def soft(s, k, own=.45): c, r = s.c[k], s.r[k]; return lambda V, N: unit(N*own+unit((V-c)/r)*.75+unit(V-s.mid)*.30)
def leaves(M, C, Cr, L, near, size, per, g, core=.86, tilt=.40, grow=(.95, .55), spin=.8, mass=MASS, flat=False, tile=1.9):
    """clothes every clump of the crown Cr"""
    axis = Cr.mid
    for k, (c, r) in enumerate(zip(Cr.c, Cr.r)):
        ao, soft = Cr.ao(k), Cr.soft(k); ball(M, c, r*core, mass, Cr.ao(k, .60) if near else Cr.ao(k, .95, .62), tile, g=g, soft=soft); n = max(4, round(per*(r[0]*r[2]*2+r[0]*r[1]+r[1]*r[2])/4)); go = 2.39996; out_h = unit((c-axis)*[1, 0, 1]+g.normal(0, .05, 3))
        for i in range(n):
            y = 1-(i+.5)/n*2; a = i*go+k; d = A3(math.cos(a)*math.sqrt(1-y*y), y, math.sin(a)*math.sqrt(1-y*y)); p = c+d*r*.97
            if Cr.deep(p[None], k)[0] < .90: continue
            o = unit(d/r); f = UP*grow[0]+(out_h*.6+unit(d*[1, 0, 1]+1e-6)*.7)*grow[1]; f = f-o*(f@o); f = unit(f if np.linalg.norm(f) > .05 else np.cross(o, [1, 0, 0])); s = g.normal(0, spin); f = f*math.cos(s)+np.cross(o, f)*math.sin(s); t = tilt*g.uniform(.6, 1.35); u = f*math.cos(t)+o*math.sin(t); w = o*math.cos(t)-f*math.sin(t); e = g.uniform(.80, 1.12); C.put(M, L, int(g.integers(3)), p-u*.05*size, u, w, size*g.uniform(.86, 1.14), lambda V: ao(V)*e, soft, flip=g.random() < .5, flat=flat)
# ---------------------------------------------------------------- broad trees of the sunny side
def oak(near, g, C, H, lean, fork, clumps, R0=.34, roots=5, arms=None):
    """clumps: (angle, distance, height, radius, flatness)"""
    M = Model(); n = 20 if near else 9; mid = A3(lean[0]*.75, H*.62, lean[1]*.75); K = [(A3(lean[0]*y/H, 0, lean[1]*y/H)+polar(a, d, y), (r, r*f, r)) for a, d, y, r, f in clumps]; Cr = Crown(K, mid, .72); hs = [-.35, -.06, .10, .26, .50, .95, fork*.74, fork*1.04, (fork+H*.78)/2, H*.78] if near else [-.35, .05, .5, fork, H*.72]; bend = lambda y: A3(lean[0]*(max(y, 0)/H)**1.4+.09*math.sin(y*1.5), y, lean[1]*(max(y, 0)/H)**1.4+.07*math.sin(y*1.9+1)); P = np.array([bend(y) for y in hs]); R = np.array([R0*(1.06-.30*S(y, 0, fork)-.58*S(y, fork*.9, H*.72)) for y in hs])
    ao = [.55 if y < 0 else .55+.35*S(y, 0, .6)-.42*S(y, fork*.8, H*.6) for y in hs]; hose(M, P, R, n, OAKBARK, 2, 1.45, rooty(g, n, .76, R, hs, 4 if near else 3), ao, w=[S(y, 1.15, .0)*.85 for y in hs])
    big = sorted(range(len(K)), key=lambda i: K[i][0][1])
    for j, i in enumerate(big):
        c, r = Cr.c[i], Cr.r[i]; y0 = min(fork*(.80+.07*j), c[1]-.6); a = bend(y0); o = unit((c-a)*[1, .35, 1]+1e-6)
        if np.linalg.norm((c-a)*[1, 0, 1]) < .45: continue
        if not near and j > 4: continue
        limb(M, a-UP*.24-o*.03, o*.75+UP*.75, c-UP*r[1]*.25, o*.4+UP, .175 if j < 5 else .125, .045, 6 if near else 3, 6 if near else 2, OAKBARK, 1, (.62, .40), wob=.022 if near else 0, g=g)
    leaves(M, C, Cr, OAK, near, 1.06 if near else 1.22, 25 if near else 11, g, .86 if near else .99, flat=not near); return M.out(lambda V: S(V[:, 1], 1.4, H)*.50+.42*S(np.hypot(V[:, 0], V[:, 2]), .5, 3.2)*S(V[:, 1], 1.6, 3.))
T = 2*math.pi
def oak1(q, g, C): return oak(q, g, C, 6.7, (.25, -.15), 2.1, [(i*T/5+.3, 1.45, 3.45+.30*(i % 2), 1.02, .80) for i in range(5)]+[(i*T/3+.9, .90, 4.90, 1.00, .84) for i in range(3)]+[(0, .1, 5.90, .92, .84)])
def oak2(q, g, C): return oak(q, g, C, 7.6, (-.55, .35), 2.6, [(.2, 1.42, 3.7, .98, .80), (1.7, 1.30, 4.30, .98, .80), (3.3, 1.45, 3.95, 1.02, .78), (4.9, 1.25, 4.55, .94, .80), (.9, .95, 5.65, .98, .86), (3.1, 1.0, 5.80, .94, .84), (5.2, .75, 5.6, .86, .84), (0, .1, 6.85, .88, .88)], .33)
def oak3(q, g, C): return oak(q, g, C, 5.7, (.35, .45), 1.85, [(0, 1.75, 3.25, 1.05, .72), (1.15, 1.50, 3.60, .98, .74), (2.2, 1.65, 3.2, 1.02, .72), (3.4, 1.55, 3.5, 1.04, .74), (4.4, 1.65, 3.15, .96, .72), (5.4, 1.45, 3.65, .94, .76), (1.8, .72, 4.65, 1.06, .76), (4.9, .75, 4.75, 1.02, .76)], .38)
def oak4(q, g, C): return oak(q, g, C, 7.0, (.15, .5), 2.3, [(i*T/4+.6, 1.42, 3.45+.35*(i % 2), .98, .80) for i in range(4)]+[(i*T/4+1.3, 1.12, 4.85+.3*(i % 2), .90, .84) for i in range(4)]+[(2, .40, 6.15, .88, .86)], .35)
# ---------------------------------------------------------------- firs
def bough(M, C, a, az, k, drop, g, near, tone=1., wide=.60):
    """one bough of a fir: it sinks under its needles and lifts its tip"""
    i = int(g.integers(2)); up = g.normal(0, .05); strip(M, BOUGH, (.5*i, 0, .5, 1), C.bough[i], a, az, k, wide, lambda t: (.90*t, (.10+up)*t-drop*(1.30*t*t-.45*t**4)), g, near, (.16*tone, tone), .30, rows=5 if near else 3, tilt=g.normal(0, .12))
def fir(near, g, C, H, first, tiers, spread, dense=1., R0=.27, lean=(.12, .08), stubs=0):
    """storeys of boughs round a dark core. The upper ones hang over the lower ones"""
    M = Model(); n = 16 if near else 6; hs = [-.35, -.05, .12, .30, .7, first+.3] if near else [-.35, .06, .6, first+.3]; at = lambda y: A3(lean[0]*(max(y, 0)/H)**1.5, y, lean[1]*(max(y, 0)/H)**1.5); R = np.array([R0*(1.05-.98*(max(y, 0)/H)**.9) for y in hs]); hose(M, [at(y) for y in hs], R, n, SCALES, 2, 1.3, rooty(g, n, .62, R, hs, 4 if near else 3, .24, .025), [.55 if y < 0 else .55+.30*S(y, 0, .5)-.45*S(y, first*.6, first+.4) for y in hs], w=[S(y, .9, .0)*.8 for y in hs]); az = g.uniform(0, 6)
    ys = [first+(H-.50-first)*(i/(tiers-1))**.95 for i in range(tiers)]; L = [spread*(1-(i/(tiers-1)))**.86+.50 for i in range(tiers)]; step = 1 if near else 2
    for i in range(0, tiers, step):          # the dark inside
        y, k, t = ys[i], L[i], i/(tiers-1); i1 = i+step; r0 = k*(.31 if i else .24); y1 = ys[i1]+.10 if i1 < tiers else H-.10; r1 = L[i1]*.20 if i1 < tiers else .02; c = 8 if near else 6; th = np.linspace(0, T, c+1)+i; low = at(y)-UP*(.20*k if i else -.10); e = np.where(np.arange(c+1) % 2 == 0, 1, -1)*(i > 0);          # the lowest rim is smooth: from below its points would look like spikes
        G = np.stack([low+np.stack([np.cos(th)*r0*(1+.17*e), -.10*k*e, np.sin(th)*r0*(1+.17*e)], 1), at(y1)+np.stack([np.cos(th)*r1, 0*th, np.sin(th)*r1], 1)]); G[:, -1] = G[:, 0]; I, N = skin(G); M.add(G, I, unit(N+UP*.35), np.stack([np.broadcast_to(np.linspace(0, max(1, round(k*1.6)), c+1), (2, c+1)), np.stack([np.zeros(c+1)+(y1-y+.4)/1.5+t, np.zeros(c+1)+t])], -1), NEEDLES, np.repeat([.34, .18], c+1)*(.75+.25*t))
        if i < 3*step: V = np.vstack([(low+UP*(.26*k if i else .05))[None], G[0]]); J = np.stack([0*np.arange(c), 1+np.arange(c), 2+np.arange(c)], 1); nn = np.cross(V[J[:, 1]]-V[J[:, 0]], V[J[:, 2]]-V[J[:, 0]]); J[nn[:, 1] > 0] = J[nn[:, 1] > 0][:, ::-1]; M.add(V, J, np.tile([0, -1., 0], (c+2, 1)), V[:, [0, 2]]/1.5, NEEDLES, .13)
    for i, (y, k) in enumerate(zip(ys, L)):
        t = i/(tiers-1); m = max(5, round((10.4-4.2*t)*dense*(1 if near else .74))); az += 2.4
        for j in range(m): b = az+j*T/m+g.normal(0, .09); bough(M, C, at(y+g.normal(0, .07))+polar(b, .05), b, k*g.uniform(.86, 1.12), .37+.24*S(t, 0, .30)-.13*t+g.normal(0, .04), g, near, .74+.26*t, .68 if near else .90)
    for j in range(4 if near else 3): b = az+j*T/(4 if near else 3); strip(M, BOUGH, (0, 0, .5, 1), C.bough[0], at(H-.62), b, .80, .34, lambda t: (.17*math.sin(2.9*t), 1.06*t), g, near, (.34, .80), .25, rows=3)          # the tip
    for j in range(stubs if near else 0): y = g.uniform(.9, first-.35); b = g.uniform(0, 6.28); p = at(y)+polar(b, R0*.5); limb(M, p, polar(b)+UP*.2, p+polar(b, g.uniform(.25, .5), g.uniform(-.05, .12)), polar(b), .035, .008, 4, 2, SCALES, 1, (.6, .8))
    return M.out(lambda V: S(V[:, 1], 1., H)*.55+.40*S(np.hypot(V[:, 0], V[:, 2]), .3, 2.6)*S(V[:, 1], .6, 2.2))
def fir1(q, g, C): return fir(q, g, C, 7.9, 3.0, 9, 1.62)
def fir2(q, g, C): return fir(q, g, C, 7.0, 3.1, 8, 1.86, 1.05, .28, (-.15, .10))
def fir3(q, g, C): return fir(q, g, C, 8.4, 3.25, 9, 1.48, .95, .26, (.10, -.22), 5)
# ---------------------------------------------------------------- crooked trees of the dusky side
def strip(M, L, box, W, a, az, k, wide, bend, g, near, ao=(.35, 1.), fold=.35, w=0., rows=5, toward=.42, bulge=0., tilt=0.):
    """a long leaf: from a along the bearing az, k long. bend(t): how high it lies there, in lengths. W: half widths of the painted leaf from its tip to its stalk, box: where in the paint it is"""
    h = polar(az); s = np.cross(h, UP); u0, v0, du, dv = box; V, N, U, A = [], [], [], []; ts = np.linspace(0, 1, rows); X = np.interp(ts, np.linspace(0, 1, len(W)), [x for _, x in reversed(W)])
    if rows < len(W): X = np.array([max(x for i, (_, x) in enumerate(reversed(W)) if abs(i/(len(W)-1)-t) <= .55/(rows-1)+1e-6) for t in ts])
    P = np.array([a+h*k*x+UP*k*y for x, y in map(bend, ts)]); D = unit(np.gradient(P, axis=0))
    for t, p, d, x in zip(ts, P, D, np.minimum(X+.02, .5)):
        n = unit(np.cross(s, d)); n = n if n@UP > 0 or abs(d[1]) > .97 and n@h < 0 else -n; q = unit(s*math.cos(tilt)+n*math.sin(tilt)); m = np.cross(d, q); m = m if m@n > 0 else -m
        for e in (-1, 0, 1): V.append(p+(q*e*x*math.cos(fold)-m*abs(e)*x*math.sin(fold))*wide*k); N.append(m*.72+h*toward*.6+UP*.25+q*e*.38); U.append((u0+(.5+e*x)*du, v0+(1-t)*dv)); A.append((ao[0]+(ao[1]-ao[0])*t**.8)*(1. if e == 0 else .94))
    I = np.array([t for r in range(rows-1) for c in range(2) for o in (r*3+c,) for t in ((o, o+3, o+1), (o+1, o+3, o+4))]); V, N = np.array(V), np.array(N); n = np.cross(V[I[:, 1]]-V[I[:, 0]], V[I[:, 2]]-V[I[:, 0]]); f = (n*N[I].sum(1)).sum(1) < 0; I[f] = I[f][:, ::-1]; M.add(V, I, N, U, L, A, w)
def curtain(M, C, p, out, k, g, ao, w=0.): C.put(M, LANCE, 3, p, UP, out, k, lambda V: ao*(1-.35*S(p[1]-V[:, 1], 0, k)), lambda V, N: N, .05, g.random() < .5, w)
def thorn(M, p, d, k, r): d = unit(d); hose(M, bez(p-d*r, p+d*k*.3, p+d*k*.7+UP*k*.12, p+d*k+UP*k*.30, 3), [r, r*.55, .004], 4, CORDS, 1, .8, ao=[.6, .95, 1.])
def twist(near, g, C, H, split, lean, discs, curl=1.15, R0=.20, thorns=9, hang=9):
    """cords that wind round each other and part into arms, and every arm carries a flat roof of leaves. discs: (angle, distance, height, radius)"""
    M = Model(); K = [(A3(lean[0], 0, lean[1])+polar(a, d, y), (r, r*.43, r)) for a, d, y, r in discs]; Cr = Crown(K, A3(lean[0], H*.55, lean[1]), .66); order = sorted(range(len(K)), key=lambda i: math.atan2(Cr.c[i][2]-lean[1], Cr.c[i][0]-lean[0])); mid = lambda y: A3(lean[0]*S(y, -.2, split*1.1)*1.0+.16*math.sin(y*1.7), y, lean[1]*S(y, .1, split*1.2)+.12*math.sin(y*2.1+1)); arms = [order[i::3] for i in range(3)]
    ys = np.array([-.35, -.05, .10, .24, .42, .66, *np.linspace(.92, split, 8)] if near else [-.35, .05, .5, 1.3, split]); sides = 8 if near else 5
    for k in range(3):
        a0 = math.atan2(*(Cr.c[arms[k][0]]-mid(split))[[2, 0]])-curl*T if arms[k] else k*T/3; P, R = [], []
        for y in ys: f = math.exp(-max(y, -.3)/.24); a = a0+curl*T*max(y, 0)/split; P.append(mid(y)+polar(a, .155*(1-.25*y/split)+.27*f)); R.append(R0*(1-.34*max(y, 0)/split)*(1+.18*f))
        hose(M, P, R, sides, CORDS, 1, 1.5, ao=[.5+.35*S(y, 0, .8)-.30*S(y, split*.7, split) for y in ys], w=[S(y, 1.3, 0.)*.8 for y in ys], u0=k*.37, shape=lambda th, i: 1+.10*np.sin(th*2+i*.8+k)+.06*np.sin(th*3-i))
        d = unit(P[-1]-P[-2])
        for j, i in enumerate(arms[k]): c, r = Cr.c[i], Cr.r[i]; o = unit((c-P[-1])*[1, 0, 1]+1e-6); limb(M, P[-1]-d*.30, d+o*.12, c-UP*r[1]*.35, o*.55+UP*.45, R[-1]*(.98 if j == 0 else .72), .040, 6 if near else 4, 8 if near else 3, CORDS, 1, (.60, .42), wob=.050 if near else .03, g=g)
        if near:
            for _ in range(thorns//3): i = int(g.integers(5, len(P)-1)); q = polar(g.uniform(0, 6.28), 1, .25); thorn(M, P[i]+q*R[i]*.75, q, g.uniform(.12, .30), .034)
            a = k*T/3+1.0+g.normal(0, .25); p = mid(.34)+polar(a, .05); hose(M, bez(p, p+polar(a, .22, -.18), mid(0)+polar(a+.22, .52, .05), mid(0)+polar(a+.42, .92, -.17), 7), [.05, .13, .135, .115, .09, .06, .025], 6, CORDS, 1, 1.2, ao=[.6, .72, .8, .8, .75, .65, .5], w=.7)
    leaves(M, C, Cr, LANCE, near, 1.10 if near else 1.26, 24 if near else 11, g, .84 if near else .99, tilt=.34, grow=(.30, 1.), spin=.6, flat=not near)
    for i in range(hang if near else 0): k = int(g.integers(len(K))); a = g.uniform(0, 6.28); c, r = Cr.c[k], Cr.r[k]; q = c+polar(a, r[0]*g.uniform(.45, .92), -r[1]*.42); curtain(M, C, q, polar(a), g.uniform(.8, 1.35), g, .62)
    return M.out(lambda V: S(V[:, 1], 1.4, H)*.50+.42*S(np.hypot(V[:, 0], V[:, 2]), .6, 3.4)*S(V[:, 1], 1.6, 3.))
def twist1(q, g, C): return twist(q, g, C, 7.2, 2.6, (.55, -.35), [(.3, 1.75, 4.1, 1.30), (2.3, 1.55, 4.9, 1.26), (4.3, 1.70, 3.8, 1.22), (1.2, .80, 6.0, 1.34), (3.6, .85, 6.35, 1.05), (5.5, 1.15, 5.35, 1.10)])
def twist2(q, g, C): return twist(q, g, C, 6.6, 2.3, (-.60, -.25), [(3.3, 1.95, 3.75, 1.32), (.9, 1.50, 4.35, 1.24), (5.2, 1.55, 4.0, 1.28), (2.4, .95, 5.35, 1.30), (4.6, .55, 5.95, 1.12)], -1.25, .21)
def twist3(q, g, C): return twist(q, g, C, 7.6, 2.9, (.20, .60), [(1.5, 1.70, 4.35, 1.26), (3.4, 1.45, 4.75, 1.20), (5.6, 1.60, 4.15, 1.30), (.4, .95, 5.65, 1.16), (2.6, .75, 6.45, 1.28), (4.7, .95, 6.0, 1.02)], 1.4, .19, 12, 10)
# ---------------------------------------------------------------- mushrooms, dead trees
CAP, STEM = (.75, .25), (.01, .235)
def shroom(M, p, up, h, r, near, w=0., ao=1., cone=.55, stem=True):
    """a mushroom, or without a stem a shelf on a trunk"""
    up = unit(up); x = unit(np.cross(up, [.3, .1, 1.])); z = np.cross(x, up); n = 9 if near else 6; th = np.arange(n)*T/n; ring = lambda q, y: p+up*(h+y*r)+(np.cos(th)[:, None]*x+np.sin(th)[:, None]*z)*q*r; uv = lambda q: np.stack([CAP[0]+np.cos(th)*q*.245, CAP[1]+np.sin(th)*q*.245], 1); rad = np.cos(th)[:, None]*x+np.sin(th)[:, None]*z; f = lambda a, b: np.array([t for i in range(n) for j in ((i+1) % n,) for t in ((a+i, b+i, a+j), (a+j, b+i, b+j))])
    V = np.vstack([p+up*(h+cone*r), ring(.62, cone*.72), ring(1., 0.), ring(.97, -.10)]); I = np.vstack([[(0, 1+i, 1+(i+1) % n) for i in range(n)], f(1, 1+n), f(1+n, 1+2*n)]); N = np.vstack([up, rad*.55+up*.85, rad*.95+up*.35, rad*.7-up*.7]); m = np.cross(V[I[:, 1]]-V[I[:, 0]], V[I[:, 2]]-V[I[:, 0]]); b = (m*N[I].sum(1)).sum(1) < 0; I[b] = I[b][:, ::-1]; M.add(V, I, N, np.vstack([CAP, uv(.55), uv(.93), uv(1.)]), PLANTS, ao, w); M.part[-1]['solid'] = True
    V = np.vstack([p+up*(h-.02*r), ring(.97, -.10)]); I = np.array([(0, 1+i, 1+(i+1) % n) for i in range(n)]); m = np.cross(V[I[:, 1]]-V[I[:, 0]], V[I[:, 2]]-V[I[:, 0]]); b = (m@up) > 0; I[b] = I[b][:, ::-1]; M.add(V, I, np.tile(-up, (n+1, 1)), np.vstack([(.375, .985), np.stack([.375+.115*np.cos(th*3), np.full(n, .53)], 1)]), PLANTS, ao*.85, w); M.part[-1]['solid'] = True
    if stem: k = 5 if near else 3; t2 = np.linspace(0, T, k+1); G = np.stack([p+up*y*h+(np.cos(t2)[:, None]*x+np.sin(t2)[:, None]*z)*r*q for y, q in ((-.12, .30), (.35, .19), (1., .17))]); I, N = skin(G); M.add(G, I, N, np.stack([np.broadcast_to(np.linspace(*STEM, k+1), (3, k+1)), np.broadcast_to(np.array([.985, .8, .53])[:, None], (3, k+1))], -1), PLANTS, np.repeat([.45, .7, .8], k+1)*ao, w); M.part[-1]['solid'] = True
def dead(near, g, C, H, lean, arms, R0=.36, shelves=6):
    """a bare old tree: a hollow, torn-off top and claws. arms: (angle, height on the trunk, reach, rise)"""
    M = Model(); n = 15 if near else 8; hs = [-.35, -.06, .12, .32, .65, 1.2, 1.9, 2.7, H*.60, H*.70] if near else [-.35, .05, .5, 1.6, 2.9, H*.70]; at = lambda y: A3(lean[0]*(max(y, 0)/H)**1.3+.17*math.sin(y*1.35), y, lean[1]*(max(y, 0)/H)**1.3+.13*math.sin(y*1.7+.6)); R = np.array([R0*(1.05-.66*(max(y, 0)/(H*.70))**.9) for y in hs]); rt = rooty(g, n, .76, R, hs, gnarl=.13); tear = g.uniform(-.4, .55, n+1); tear[-1] = tear[0]; G = hose(M, [at(y) for y in hs], R, n, CORDS, 2, 1.6, rt, [.5+.42*S(y, 0, .7) for y in hs], [S(y, 1.4, 0.)*.75 for y in hs]); top = M.part[-1]; top['V'][-(n+1):, 1] += tear; rim = top['V'][-(n+1):]; c = rim[:-1].mean(0)-[0, .5, 0]; V = np.vstack([c[None], rim]); I = np.array([(0, 1+i, 2+i) for i in range(n)]); m = np.cross(V[I[:, 1]]-V[I[:, 0]], V[I[:, 2]]-V[I[:, 0]]); b = m[:, 1] < 0; I[b] = I[b][:, ::-1]; M.add(V, I, np.tile([0, 1., 0], (n+2, 1)), V[:, [0, 2]], CORDS, np.r_[.02, np.full(n+1, .5)])          # the hollow is dark inside
    for a, y, k, up in arms:
        p = at(y); o = polar(a); r = float(np.interp(y, hs, R)); e = p+o*k+UP*up; P = limb(M, p+o*r*.05-UP*.06, o+UP*.15, e, o*.25+UP*.9 if up > .3 else o*.5+UP*.5, r*.60, .012, 6 if near else 4, 8 if near else 4, CORDS, 1, (.62, 1.), wob=.055, g=g)
        for f in ((.42, .60, .78) if near else (.6,)): i = min(int(f*(len(P)-1)), len(P)-2); q = P[i]+(P[i+1]-P[i])*(f*(len(P)-1)-i); b = a+g.choice([-1, 1])*g.uniform(.6, 1.2); d = polar(b)+UP*g.uniform(.25, 1.1); l = k*g.uniform(.34, .55); limb(M, q-unit(d)*.03, d, q+unit(d)*l+UP*l*.25, unit(d)*.5+UP*.6, r*.60*(1-f)*.80+.012, .006, 5 if near else 3, 4 if near else 2, CORDS, 1, (.75, 1.), wob=.06, g=g)
        if near and up < 1.6 and g.random() < .85:
            for f in g.uniform(.25, .85, 3):
                i = int(f*(len(P)-1)); q = P[i]+(P[i+1]-P[i])*(f*(len(P)-1)-i); l = min(g.uniform(.42, .85), q[1]-2.15)          # it ends above the heads of the people below
                if l > .3: curtain(M, C, q+UP*.03, polar(a+1.57+g.normal(0, .5)), l, g, .8, .25)
    g = np.random.default_rng(int(H*100)); a0 = g.uniform(0, 6.28)          # both models carry the same shelves
    for i in range(shelves): y = .75+i*.27+g.uniform(-.05, .05); a = a0+.55*math.sin(i*1.9)+g.normal(0, .12); o = polar(a); r = float(np.interp(y, hs, R)); shroom(M, at(y)+o*r*.80, UP+o*.22, 0, g.uniform(.12, .24)*(1-.06*i), near, cone=.42, stem=False)
    return M.out(lambda V: S(V[:, 1], 1.6, H)*.35+.35*S(np.hypot(V[:, 0], V[:, 2]), .6, 2.6)*S(V[:, 1], 1.6, 3.))
def dead1(q, g, C): return dead(q, g, C, 6.6, (.5, .3), [(.2, 2.5, 1.75, 1.35), (1.9, 3.0, 1.45, 1.75), (3.4, 2.2, 1.80, .95), (4.7, 3.4, 1.35, 1.90), (5.6, 3.9, 1.0, 1.75), (2.8, 4.1, .9, 1.9)])
def dead2(q, g, C): return dead(q, g, C, 7.4, (-.45, .4), [(.9, 2.9, 1.60, 1.70), (2.6, 2.4, 1.70, 1.05), (3.9, 3.6, 1.45, 1.85), (5.3, 3.1, 1.70, 1.30), (1.7, 4.4, 1.0, 2.0)], .33, 7)
# ---------------------------------------------------------------- what grows on the ground
def blossom(M, p, up, r, ao=1., w=.5):
    up = unit(up); x = unit(np.cross(up, [.2, .3, 1.])); z = np.cross(x, up); th = np.arange(6)*T/6; V = np.vstack([p-up*r*.22, p+(np.cos(th)[:, None]*x+np.sin(th)[:, None]*z)*r]); I = np.array([(0, 1+i, 1+(i+1) % 6) for i in range(6)]); m = np.cross(V[I[:, 1]]-V[I[:, 0]], V[I[:, 2]]-V[I[:, 0]]); b = (m@up) < 0; I[b] = I[b][:, ::-1]; M.add(V, I, np.tile(up, (7, 1)), np.vstack([(.25, .25), np.stack([.25+.249*np.cos(th), .25+.249*np.sin(th)], 1)]), PLANTS, ao, w)
def berry(M, p, r, ao=1., w=1.): D = np.array([(1, 0, 0), (0, 0, 1), (-1, 0, 0), (0, 0, -1), (0, 1, 0), (0, -1, 0)], float); M.add(p+D*r, [(4, 1, 0), (4, 2, 1), (4, 3, 2), (4, 0, 3), (5, 0, 1), (5, 1, 2), (5, 2, 3), (5, 3, 0)], D, CAP+D[:, [0, 2]]*.05, PLANTS, ao, w); M.part[-1]['solid'] = True
def bush(near, g, C):
    M = Model(); K = [(A3(0, .52, 0), (.52, .48, .52)), (A3(.36, .36, .20), (.42, .36, .42)), (A3(-.34, .38, .16), (.42, .38, .42)), (A3(.02, .34, -.38), (.42, .35, .42))]; Cr = Crown(K, A3(0, .15, 0), .62); leaves(M, C, Cr, OAK, near, .47 if near else .66, 74 if near else 30, g, .84 if near else .94, tilt=.42, grow=(.85, .75), flat=not near, tile=1.05)
    for i in range(11 if near else 5):
        k = int(g.integers(4)); d = unit(A3(g.normal(), abs(g.normal())*.8+.25, g.normal())); p = Cr.c[k]+d*Cr.r[k]*1.03
        if Cr.deep(p[None], k)[0] < 1.05: continue
        blossom(M, p+d*.055, d+UP*.3, g.uniform(.055, .085)); berry(M, p+d*.03, g.uniform(.020, .034))
    return M.out(lambda V: S(V[:, 1], .1, 1.2)*.75)
def fern(near, g, C):
    M = Model(); n = 10 if near else 6; W = C.frond
    for i in range(n): az = i*T/n*1.0+g.normal(0, .14); k = g.uniform(.58, .76); rise = g.uniform(.80, 1.20); strip(M, OAK, (.5, .5, .5, .5), W, A3(0, -.02, 0)+polar(az, .03), az, k, .92, lambda t, rise=rise: (.88*t-.06*t**3, rise*t-(rise+.05)*t**2.3*.92), g, near, (.32, 1.), .32, rows=5 if near else 3)
    if near:
        for i in range(4): az = i*T/4+.5+g.normal(0, .2); strip(M, OAK, (.5, .5, .5, .5), W, A3(0, 0, 0), az, .52, .80, lambda t: (.52*t, 1.10*t-.46*t**2.4), g, near, (.30, .95), .40, rows=4)
    return M.out(lambda V: S(V[:, 1], 0, .6)*.65)
def plant(near, g, C):
    """broad leaves; on the sunny side flowers stand in them, on the dusky side mushrooms that glow"""
    M = Model(); n = 7 if near else 4
    for i in range(n): az = i*T/n+g.normal(0, .16); k = g.uniform(.30, .42); rise = g.uniform(.95, 1.5); strip(M, PLANTS, (.5, .5, .5, .5), C.blade, A3(0, -.02, 0)+polar(az, .02), az, k, 1.35, lambda t, rise=rise: (.70*t+.18*t*t, rise*t-rise*.80*t**2.1), g, near, (.38, 1.), .36, rows=4 if near else 3)
    for i in range(5 if near else 3):
        a = i*T/5+g.uniform(-.3, .3); h = g.uniform(.34, .60); b = polar(a, .06); e = polar(a, g.uniform(.10, .22), h); P = bez(b, b+UP*h*.5, e-UP*h*.3+polar(a, -.02), e, 4 if near else 2); hose(M, P, [.010, .008, .007, .006][:len(P)], 3, PLANTS, 0, 1e6, w=.5, ao=np.linspace(.45, .9, len(P))); M.part[-1]['U'][:] = (.70, .80); M.part[-1]['solid'] = True; blossom(M, e, polar(a, .55, 1.), g.uniform(.070, .105))
    for i, (a, d, h, r) in enumerate(((.4, .05, .34, .115), (2.4, .15, .22, .085), (4.3, .16, .26, .095), (5.5, .22, .13, .060), (3.2, .27, .10, .050))[:5 if near else 3]): shroom(M, polar(a, d, -.01), UP+polar(a, .22), h, r, near, 1.)
    return M.out(lambda V: S(V[:, 1], .05, .7)*.55)
# ---------------------------------------------------------------- rocks
def boulder(near, g, size, cuts, step, tri):
    """a ball, cut flat on many sides and layered in beds, like something that broke off a cliff"""
    import fast_simplification as fs
    from scipy.spatial import cKDTree
    k = 26; t = np.linspace(-1, 1, k+1); V, I, o = [], [], 0
    for ax in range(3):
        for s in (-1, 1): a, b = np.meshgrid(np.tan(t*math.pi/4), np.tan(t*math.pi/4)); D = np.zeros((k+1, k+1, 3)); D[..., ax] = s; D[..., (ax+1) % 3] = a; D[..., (ax+2) % 3] = b*s; V.append(unit(D).reshape(-1, 3)); i, j = np.meshgrid(np.arange(k), np.arange(k), indexing='ij'); e = (i*(k+1)+j).ravel()+o; I.append(np.stack([e, e+1, e+k+1, e+k+1, e+1, e+k+2], 1).reshape(-1, 3)); o += (k+1)**2
    V = np.vstack(V); I = np.vstack(I); key, inv = np.unique(np.round(V, 6), axis=0, return_inverse=True); V = key.copy(); I = inv.reshape(-1)[I]; m = np.cross(V[I[:, 1]]-V[I[:, 0]], V[I[:, 2]]-V[I[:, 0]]); f = (m*V[I].sum(1)).sum(1) < 0; I[f] = I[f][:, ::-1]
    y = V[:, 1]; b = y < .1; V[b] *= np.stack([1/np.sqrt(np.maximum(1-(y[b]-.1)**2*.80, .3)), np.ones(b.sum()), 1/np.sqrt(np.maximum(1-(y[b]-.1)**2*.80, .3))], 1)
    for n, d in cuts: n = unit(np.array(n, float)); h = V@n; V = V-np.maximum(h-d, 0)[:, None]*n
    for _ in range(9): n = unit(g.normal(0, 1, 3)*[1, .7, 1]); h = V@n; d = np.percentile(h, 100-g.uniform(3, 7)); V = V-np.maximum(h-d, 0)[:, None]*n*.96
    if step: a0 = g.uniform(0, 6.28, 4); an = np.arctan2(V[:, 2], V[:, 0]); y = V[:, 1]*step+.55*V[:, 0]+.35*V[:, 2]+.22*np.sin(an*2+a0[0]); q = y-np.floor(y); some = S(np.sin(an+a0[1])+.6*np.sin(an*2+a0[2]+V[:, 1]*2), -.35, .65); V = V*(1+.085*(S(q, .08, .26)-S(q, .72, .98)-.5)*S(np.hypot(V[:, 0], V[:, 2]), .3, .7)*some)[:, None]
    V = V*np.array(size); V[:, 1] = np.maximum(V[:, 1]+size[1]*.72, -.30); full = V.copy(); v, i = fs.simplify(V.astype(np.float32), I.astype(np.int32), target_count=tri, agg=5 if near else 9); a, b, c = (v[i[:, j]] for j in range(3)); fn = np.cross(b-a, c-a); area = np.linalg.norm(fn, axis=1); keep = area > 1e-7; i, fn, area = i[keep], unit(fn[keep]), area[keep]; flat = a[keep][:, 1] < -.27; flat &= (b[keep][:, 1] < -.27) & (c[keep][:, 1] < -.27); i, fn, area = i[~flat], fn[~flat], area[~flat]; ax = np.abs(fn*[1, 1.15, 1]).argmax(1); M = Model(); P, Nn, U, J, W = [], [], [], [], []; seen = {}; of = [[] for _ in v]
    for f, t in enumerate(i): [of[x].append(f) for x in t]
    for f, t in enumerate(i):
        r = []
        for x in t:
            near_ = [h for h in of[x] if fn[h]@fn[f] > math.cos(math.radians(30))]; n = unit((fn[near_]*area[near_][:, None]).sum(0)); key = (int(x), int(ax[f]), *np.round(n, 2))
            if key not in seen: seen[key] = len(P); p = v[x]; P.append(p); Nn.append(n); U.append(np.array([(p[2], -p[1]), (p[0], -p[2]), (p[0], -p[1])][ax[f]])/1.55)
            r.append(seen[key])
        J.append(r)
    P, Nn = np.array(P), np.array(Nn); M.add(P, J, Nn, U, ROCK, (.50+.50*S(P[:, 1], -.1, .55))*(.80+.20*S(Nn[:, 1], -.6, .4)), S(Nn[:, 1], .45, .92)*(.42+.36*S(P[:, 1], .2, size[1]))); return M.out(lambda V: 0*V[:, 0])
def rock1(q, g, C): return boulder(q, g, (1.72, 1.36, 1.52), [((.2, 1, .1), .80), ((-1, .45, .3), .74), ((.6, .6, -1), .72), ((.5, .3, 1), .80), ((1, .1, .1), .86)], 1.9, 380 if q else 120)
def rock2(q, g, C): return boulder(q, g, (1.62, 1.18, 1.30), [((-.25, 1, .2), .66), ((1, .6, .2), .74), ((-.4, .3, -1), .70), ((-.7, .25, .8), .78)], 1.6, 340 if q else 110)
def rock3(q, g, C): return boulder(q, g, (1.48, 1.46, 1.90), [((.9, .8, 0), .60), ((-1, .5, .15), .66), ((.1, .5, 1), .74), ((-.2, .45, -1), .80)], 2.1, 420 if q else 130)
def grow(kind, near, C): return globals()[kind](near, np.random.default_rng(1000+KINDS.index(kind)), C)
def cards(L): C = Cards(L); C.frond = Cards.wide(L[OAK][512:, 512:, 3]); C.blade = Cards.wide(L[PLANTS][512:, 512:, 3]); return C
# ---------------------------------------------------------------- where everything stands
def place():
    """every plant and stone: x, z (board units), turn, size, kind, tint. The rules of the game know these places (assets/map.json), so the order of the random numbers must never change"""
    sys.path.insert(0, _P.ART); import mapdata as md; from terrain import MAP
    g = np.random.default_rng(77); P = []; dusk = lambda x, z: x > z
    def tree(x, z, s=1., far=False):
        k = g.choice([0, 1, 2, 3, 4, 5, 6], p=[.17, .17, .13, .13, .14, .13, .13] if not far else [.10, .10, .10, .10, .2, .2, .2]) if not dusk(x, z) else g.choice([7, 8, 9, 10, 11, 6, 5], p=[.24, .24, .24, .11, .07, .05, .05] if not far else [.17, .17, .16, .10, .10, .15, .15]); P.append([x, z, g.uniform(0, 6.283), s*g.uniform(.86, 1.16), k, int(g.integers(0, 4))])
    for t in MAP['trees']: tree(t[0], t[1], .92+.10*t[3])
    pts = [np.array(t[:2]) for t in MAP['trees']]; n = 0
    while n < 430:         # the forest beyond the walls
        x, z = g.uniform(-74, 74, 2); e = max(abs(x), abs(z))
        if e < 58.5 or abs(md.river_s(x, z)) < 7.5: continue
        if min(np.hypot(*(p-(x, z))) for p in pts) < 2.7: continue
        pts.append(np.array([x, z])); tree(x, z, g.uniform(1., 1.45), True); n += 1
    for r in MAP['rocks']: P.append([r[0], r[1], g.uniform(0, 6.283), .26*r[3]*g.uniform(.85, 1.2), 15+int(g.integers(0, 3)), int(dusk(r[0], r[1]))])
    for a in np.arange(0, 1, 1/150):      # a broken cliff line round the arena
        p = a*4; s_ = int(p); f = p-s_; e = 59.8+g.uniform(-.6, 1.8); x, z = [(-e+2*e*f, -e), (e, -e+2*e*f), (e-2*e*f, e), (-e, e-2*e*f)][s_]
        if abs(md.river_s(x, z)) < 6.5: continue
        P.append([x, z, g.uniform(0, 6.283), g.uniform(.75, 1.7), 15+int(g.integers(0, 3)), int(dusk(x, z))])
    lane = lambda x, z: float(md.lane_d(np.float32(x), np.float32(z))); path = lambda x, z: float(md.path_d(np.float32(x), np.float32(z))); n = 0
    while n < 620:         # undergrowth hugs the trees and leaves the lanes clear
        t = pts[int(g.integers(0, len(MAP['trees'])))]; x, z = t+g.normal(0, 1.7, 2)
        if max(abs(x), abs(z)) > 60 or lane(x, z) < 4 or path(x, z) < 1.9 or abs(md.river_s(x, z)) < 6.5 or float(md.base_d(np.float32(x), np.float32(z))) < 19: continue
        k = g.choice([12, 13, 14], p=[.36, .40, .24]); P.append([x, z, g.uniform(0, 6.283), g.uniform(.75, 1.3), k, int(dusk(x, z))]); n += 1
    for t in range(-60, 61, 2):          # stones along the river
        for sd in (-1, 1):
            if g.random() < .5: continue
            q = np.array([t/1.414, t/1.414]); s0 = 1.3*math.sin(t*.13)+.7*math.sin(t*.31)+sd*g.uniform(5.2, 6.8); x, z = q[0]+s0*.7071, q[1]-s0*.7071
            if max(abs(x), abs(z)) < 57 and lane(x, z) > 4.6 and path(x, z) > 2.4: P.append([x, z, g.uniform(0, 6.283), g.uniform(.10, .26), 15+int(g.integers(0, 3)), 2])
    return np.array(P, np.float32)
def main():
    L = F.layers(); C = cards(L); mesh = {k: [grow(k, True, C), grow(k, False, C)] for k in KINDS}; P = place(); pickle.dump(dict(kinds=KINDS, mesh=mesh, layers=L, place=P), open(_P.WORLD+'/forest.pkl', 'wb'))
    for i, k in enumerate(KINDS): print(k.ljust(7), '%4d placed ' % (P[:, 4] == i).sum(), *('%5d triangles, %4d of them cut out ' % (len(m['I'])//3, (len(m['I'])-m['cut'])//3) for m in mesh[k]))
if __name__ == '__main__': main()
