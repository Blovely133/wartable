# Barkram. Read in by anims.py, with everything it has: on, beast, made, ring, wv, unroll ... (he stands on his hands, so hands and feet are given as places on the ground, and not with the library of those who walk upright)
# He stands on his short legs and on his hands, like a great ape: a long wedge, the hump over the hands, the rump far behind. A ram as old as the wood: everything is slow but the end of a blow, and he never stands up like a man.
# What the player in front of him taught us (he stands 2.34 m away, eyes 1.67 m high): the disc on the forehead is a metre wide. So the head is held up and well back (18 degrees over the player's eyes: less, and the disc fills the view and hides the hoof that is coming), and one looks into his eyes UNDER the disc; before a blow the head flies up and to the side, and the hoof stands beside it for a moment; both blows come from the stone hooves, never from the head; what stands on the ground stands still.
on('barkram')
# ---------------------------------------------------------------- the numbers below are metres of a Barkram whose hips are 1 m high in the T-pose (true metres are 1.0625 times as many); he may be made larger or smaller, his motions go with him
SC = J[0][1]/1.0; J = J/SC; PH = J[0][1]/JH[0][1]
# ---------------------------------------------------------------- nothing of him goes into the ground: hands and hooves stand on it, the chin stays above it, and if the wool of his belly touches it, he lifts his hips
_r = pickle.load(open(f'{_P.OUT}/barkram.pkl', 'rb')); _v = np.asarray(_r['V'], float)/SC; _b = np.asarray(_r['bi'])[np.arange(len(_v)), np.asarray(_r['bw']).argmax(1)].astype(int); _b[(_b == 5) & (np.asarray(_r['bw']).max(1) < .93)] = -1; _u = np.unique(np.asarray(_r['lods'][0])); _v, _b = _v[_u], _b[_u]; _d = np.random.default_rng(1).normal(size=(260, 3)); _d /= np.linalg.norm(_d, axis=1, keepdims=True)
def ends(*b): return [(i, _v[_b == i][np.unique((_v[_b == i]@_d.T).argmax(0))]-J[i]) for i in b if (_b == i).sum() > 3]          # the outermost points of what hangs on a bone, seen from its joint
_s = (_b == 5) & (_v[:, 2] > J[5][2]+.60) & (np.abs(_v[:, 0]) < .36) & (_v[:, 1] < J[5][1]-.40)          # his muzzle and chin
EDGE = dict(rh=ends(13), lh=ends(9), rf=ends(20), lf=ends(16), head=[(5, _v[_s][np.unique((_v[_s]@_d.T).argmax(0))]-J[5])], beard=ends(5), body=ends(0, 1, 2, 3)); SINK = .012; CHIN = [.06]; BELLY = [-.02]; BEARD = -.17; solve_, keyed_ = solve, keyed          # CHIN: so high the chin stays, BELLY: so deep the wool of his belly may be pressed flat
FOLD = 48.5; nod = lambda q: np.degrees(np.arcsin(np.clip(-qrot(q, np.array([0, 0, 1.]))[1], -1, 1)))          # how far something looks down
def placed(L, o):
    D = L.copy(); P = J.copy(); P[0] = J[0]+o
    for i in range(1, NB): D[i] = qmul(D[PARI[i]], L[i]); P[i] = P[PARI[i]]+qrot(D[PARI[i]], J[i]-J[PARI[i]])
    return D, P
def turned(s, g, f):
    """the outermost points of a hand, seen from the wrist, with the thumb side towards g and the fingers towards f"""
    sg = 1 if s == 'l' else -1; g = np.array(g, float); g /= np.linalg.norm(g); f = np.array(f, float); f = f-g*(f@g); f /= np.linalg.norm(f); M = np.stack([f, g, np.cross(f, g)], 1)@np.stack([[sg, 0, 0], [0, 0, 1], np.cross([sg, 0, 0], [0, 0, 1])], 1).T; return EDGE[s+'h'][0][1]@M.T
def roll(now, flat, last):
    """a hand or a hoof that rolls over its tip: how high the joint is, and how far it goes sideways and forward so that the point on which it leaves the ground stays where it is"""
    i = last[:, 1].argmin(); return -now[:, 1].min()-SINK, flat[i, 0]-now[i, 0], flat[i, 2]-now[i, 2]
RG, LG = (.90, .10, .30), (-.90, .10, .30); RW, LW_ = (-.12, -.62, .78), (.12, -.62, .78); LONG = .998*(np.linalg.norm(J[8]-J[7])+np.linalg.norm(J[9]-J[8])); TIPTOE = [False]
_a = np.linspace(0, 1.15, 47); _to = lambda s, a: (.12*(1 if s == 'l' else -1), -np.sin(.67+a), np.cos(.67+a)); HEEL = {s: np.array([(lambda r, z: (r[1], r[0]-z, r[2]))(roll(turned(s, g, _to(s, a)), turned(s, g, _to(s, 0)), turned(s, g, _to(s, 1.15))), roll(turned(s, g, _to(s, 0)), turned(s, g, _to(s, 0)), turned(s, g, _to(s, 1.15)))[0]) for a in _a]) for s, g in (('r', RG), ('l', LG))}          # how the wrist goes when the hand rolls over its stone tips
def solve(p, loop_t=0.):
    p = {k: np.array(v, float) for k, v in p.items()}; L, o = solve_(p)
    for _ in range(16):
        D, P = placed(L, o); good = True; low = {k: min(qrot(D[b], q)[:, 1].min()+P[b][1] for b, q in e) for k, e in EDGE.items()}
        if low['body'] < BELLY[0]-.005: p['hip'][1] -= low['body']-BELLY[0]; good = False
        for k in ('rh', 'lh', 'rf', 'lf'):
            if low[k] < -SINK-.004: p[k][1] -= low[k]+SINK; good = False
        deep = min(low['head']-CHIN[0], low['beard']-CHIN[0]-BEARD); fold = nod(D[3])-nod(D[5])-FOLD          # further than this the moss of his hump would slide over the ringed forehead: then the trunk gives way, not the neck
        if fold > .3: p['nk'][1] += fold*.9; good = False
        if deep < -.004: p['sp' if fold > -1.5 else 'nk'][1] += np.degrees(deep/1.1); good = False
        if good: break
        L, o = solve_(p)
    if TIPTOE[0]:          # a standing hand whose arm is too short for where the trunk goes stays where it stands and comes up on its stone tips, instead of being dragged along
        D, P = placed(L, o); some = False
        for s, i in (('r', 11), ('l', 7)):
            w = p[s+'h']
            if w[1] > .423 or np.linalg.norm(P[i]-w) <= LONG: continue
            d = np.linalg.norm(P[i]-(w+HEEL[s]), axis=1)-LONG; k = np.nonzero(d <= 0)[0]; k = k[0] if len(k) else len(d)-1; x = (k-1)+d[k-1]/max(d[k-1]-d[k], 1e-6) if k and d[k] <= 0 else k; a = np.interp(x, range(len(_a)), _a); p[s+'h'] = w+np.array([np.interp(x, range(len(_a)), HEEL[s][:, c]) for c in range(3)]); p[s+'w'] = np.array(_to(s, a)); some = True
        if some: L, o = solve_(p)
    return L, o
def keyed(keys, loop=False, base=STAND, hit=None, tension=.5):
    """as in anims.py, but a hand or a hoof that has arrived stands: everything else may swing on a little after a pose, it would slide"""
    cur = {k: np.atleast_1d(np.array(v, float)) for k, v in base.items()}; T, V, H = [], [], []
    for t, d in keys: d = dict(d); h = d.pop('hold', False); cur = {**cur, **{k: np.atleast_1d(np.array(v, float)) for k, v in d.items()}}; T.append(t); V.append(vec(cur)); H.append(h)
    if loop: V[-1] = V[0]
    T, V = np.array(T, float), np.array(V); n = len(T); M = np.zeros_like(V); firm = np.concatenate([np.full(z, k in ('rh', 'lh', 'rf', 'lf', 'rfr', 'lfr', 'rw', 'lw', 'rg', 'lg')) for k, z in KEYS.items()])
    for i in range(n):
        if H[i]: continue
        if loop and n > 2: a, b = (T[i-1], V[i-1]) if i else (T[-2]-T[-1]+T[0], V[-2]), (T[i+1], V[i+1]) if i+1 < n else (T[-1]+T[1]-T[0], V[1])
        elif i in (0, n-1): continue
        else: a, b = (T[i-1], V[i-1]), (T[i+1], V[i+1])
        s0, s1 = (V[i]-a[1])/max(T[i]-a[0], 1e-4), (b[1]-V[i])/max(b[0]-T[i], 1e-4); w = (T[i]-a[0])/max(b[0]-a[0], 1e-4); m = s0*(1-w)+s1*w; M[i] = np.where(s0*s1 <= 0, m*.35, np.sign(m)*np.minimum(np.abs(m), 3*np.minimum(np.abs(s0), np.abs(s1))))*(2*(1-tension))
        for q in KEYS:
            if q in ('rh', 'lh', 'rf', 'lf'): k = slot[q]; still = min(np.abs(s0[k]).max(), np.abs(s1[k]).max()) < 1e-6; M[i][np.concatenate([np.arange(slot[g].start, slot[g].stop) for g in KIN[q]])] *= 0. if still else 1.
    L, h = [], []
    for t in np.linspace(0, T[-1], max(2, int(round(T[-1]*FPS))+1)):
        i = int(np.clip(np.searchsorted(T, t, 'right')-1, 0, n-2)); dt = T[i+1]-T[i]; x = (t-T[i])/dt; v = (2*x**3-3*x**2+1)*V[i]+(x**3-2*x**2+x)*dt*M[i]+(-2*x**3+3*x**2)*V[i+1]+(x**3-x**2)*dt*M[i+1]; l, o = solve(split(v)); L.append(l); h.append(o)
    return tidy(L), np.array(h)
_e = np.cumsum([0]+list(KEYS.values())); slot = {k: slice(_e[i], _e[i+1]) for i, k in enumerate(KEYS)}; KIN = dict(rh=('rh', 'rg', 'rw'), lh=('lh', 'lg', 'lw'), rf=('rf', 'rfr'), lf=('lf', 'lfr'))
WALK = dict(hip=(0, -.22, -1.24), hr=(0, 48, 0), sp=(0, 2, 0), nk=(0, -48, 0), rh=(-1.42, .42, .42), rg=RG, rw=RW, rp=(-1, .5, -.5), rc=(0, 0), lh=(1.42, .42, .56), lg=LG, lw=LW_, lp=(1, .5, -.5), lc=(0, 0), rf=(-.58, .25, -1.74), rfr=(-16, 0), lf=(.54, .25, -1.42), lfr=(16, 0), rk=(-.35, 0, 1), lk=(.35, 0, 1))
HERO = np.array([0, 1.67, 2.34])/SC          # the eyes of whoever he strikes
def far(s, g, f):
    """from the wrist to the stone tips of a hand whose fingers point towards f"""
    q = turned(s, g, f); f = np.array(f, float); f = f/np.linalg.norm(f); return q[(q@f).argmax()]
def neck(N, a):
    """the turns of the neck (shared out over its two joints as solve does) that carry the head to N, seen from the chest"""
    def off(a): q = qmul(qinv(N), qmul(eul(*(a*.4)), eul(*(a*.6)))); q = q if q[3] > 0 else -q; return q[:3]*2
    a = np.array(a, float)
    for _ in range(6): e = off(a); M = np.stack([(off(a+d)-e)/.5 for d in np.eye(3)*.5], 1); a = a-np.linalg.solve(M, e)
    return a
def pose(y, z, x=0., hr=(0, 40, 0), sp=(0, 2, 0), face=(0, -7, 0), R=None, L=None, at=True, **d):
    """a pose in the words one thinks in. y, z: how high and how far forward the joint between his shoulders is (the hips go where they must), x: how far his hips go to his left: they stay over his hooves, or those are dragged along. hr, sp: turns of hips and trunk (to his left, down, over to his right).
    face: where the head looks, whatever the trunk does (to his left, down, over to his right), measured from the hero's eyes if `at`, else from straight ahead. R, L: a hand in the air: (where its stone tips are, where the fingers point, where the thumb side points)"""
    o = dict(d)
    for s, q in (('r', R), ('l', L)):
        if q: t, f, g = q; o[s+'h'] = tuple(np.round(np.array(t, float)-far(s, g, f), 3)); o[s+'w'] = f; o[s+'g'] = g
    p = {k: np.atleast_1d(np.array(v, float)).copy() for k, v in {**STAND, **BK, **o, 'hr': hr, 'sp': sp}.items() if k != 'hold'}; p['hip'][0] = x
    for _ in range(5):
        D, P = placed(*solve_(p)); p['hip'][1:] += np.array([y, z])-P[3][1:]; D, P = placed(*solve_(p)); to = HERO-P[5]; w = np.array(face, float)+([np.degrees(np.arctan2(to[0], to[2])), 0, 0] if at else [0, 0, 0]); p['nk'] = neck(qmul(qinv(D[3]), eul(*w)), p['nk'])
    return {**o, 'hr': hr, 'sp': sp, 'hip': tuple(np.round(p['hip'], 3)), 'nk': tuple(np.round(p['nk'], 1))}
# ---------------------------------------------------------------- how he stands: propped on straight arms, the chest high and well back, the nose a little up, so that his eyes are seen under the disc
RH, LH = (-1.30, .42, -.17), (1.30, .42, -.06); RF, LF = (-.58, .25, -1.76), (.54, .25, -1.44)
BK = dict(WALK, rh=RH, lh=LH, rf=RF, lf=LF); BK = {**BK, **pose(1.88, -.50, hr=(0, 37, 0), sp=(0, 1, 0), face=(0, -18, 0))}
def by(b=None, **d):
    """a pose, with something added to some of it"""
    b = b or BK; return {k: tuple(np.add(b[k], v)) for k, v in d.items()}
# ---------------------------------------------------------------- at rest: he breathes, the hump rises and sinks a hand's width every three seconds, the head a moment later; now and then his weight goes over to the other hand and he looks about
def rest(p):
    b, c = wv(2*p, .0), wv(2*p, .14); w = ring(p, (0, 0), (.16, 0), (.34, 1), (.52, 1), (.70, 0)); up = ring(p, (0, 0), (.30, 0), (.37, 1), (.44, 0)); look = ring(p, (0, 0), (.18, -.2), (.34, 1), (.50, .8), (.64, -.7), (.78, -.6), (.92, 0)); snort = ring(p, (0, 0), (.74, 0), (.79, 1), (.86, 0))
    return by(hip=(.055*w, .005*b, 0), hr=(1.0*w, -.30*b, -1.6*w), sp=(1.5*w, -.34*b, -1.0*w), nk=(-2.5*w+7*look, 1.1*c-2*abs(look)+7*snort, 1.0*w+2.5*look), rc=(1.5*b, 0), lc=(1.5*b, 0), rh=(.05*up, .17*up, .10*up), rw=(0, -.14*up, 0))
beast('bk_idle', made(rest, 6., BK), True)
def toes(s, a, at=None, yaw=16):
    """a hoof on its toes: the heel lifted by a degrees, the tip stays where it stood"""
    k = 1 if s == 'l' else -1; x, _, z = at or (RF if s == 'r' else LF); y, dx, dz = roll(*(qrot(eul(yaw*k, b), EDGE[s+'f'][0][1]) for b in (a, 0, max(a, 1)))); return {s+'f': (x+dx, y, z+dz), s+'fr': (yaw*k, a)}
def at_(at, **d):
    """a pose given by where his chest is (the joint between the shoulders): the hips go where they must"""
    p = {**{k: np.atleast_1d(np.array(v, float)) for k, v in {**STAND, **BK, **d}.items() if k != 'hold'}}; p['hip'] = p['hip'].astype(float).copy()
    for _ in range(4): L, o = solve_(p); p['hip'] = p['hip']+np.array(at, float)-placed(L, o)[1][3]
    return {**d, 'hip': tuple(np.round(p['hip'], 3))}
def pace(u, st, D, z0, up, meet=1.):
    """one hand or hoof through one stride: on the ground it goes back as fast as the ground does. Gives z, lift, and how far it is on the ground (0..1) or in the air (1..2). meet: 1 if it already goes back with the ground when it comes down"""
    R = D*st/2
    if u < st: v = u/st; return z0+R*(1-2*v), 0., v
    v = (u-st)/(1-st); e = v*v*(3-2*v); return z0+R*(2*e-1)-D*(1-st)*meet*v*(1-v)*(1-2*v), up*np.sin(np.pi*v**.85), 1+v
def reach(s, u, st, D, x, z0, up, stiff=.62, over=.55, meet=1.):
    """a hand: it lands flat, stands, and leaves the ground over its finger tips"""
    k = 1 if s == 'l' else -1; z, h, v = pace(u, st, D, z0, up, meet); a = stiff+over*max(0, v-.45)/.55 if v <= 1 else stiff+over*(1-(v-1))**2-.55*np.sin(np.pi*(v-1))*(v-1); to = lambda a: (.12*k, -np.sin(a), np.cos(a)); g = LG if s == 'l' else RG; w, dx, dz = roll(*(turned(s, g, to(b)) for b in (a, stiff, stiff+over))); e = 1 if v <= 1 else (2-v)**2; return {s+'h': (x*k+dx*e, w+h, z+dz*e), s+'w': to(a), s+'g': g}
def tramp(s, u, st, D, x, z0, up, yaw=10, toe=30, meet=1.):
    k = 1 if s == 'l' else -1; z, h, v = pace(u, st, D, z0, up, meet); p = toe*max(0, v-.55)/.45 if v <= 1 else toe*(2-v)**2-16*np.sin(np.pi*(v-1))*(v-1); y, dx, dz = roll(*(qrot(eul(yaw*k, b), EDGE[s+'f'][0][1]) for b in (p, 0, toe))); e = 1 if v <= 1 else (2-v)**2 if p > 0 else 0; return {s+'f': (x*k+dx*e, y+h, z+dz*e), s+'fr': (yaw*k, p)}
# ---------------------------------------------------------------- a heavy, rolling walk on all fours, hand and hind leg across
def lope(p, D=2.6):
    c, s = wv(p, .02), np.sin(2*np.pi*(p-.02)); h = wv(2*p, .20); y, z = BK['hip'][1:]; tilt = BK['nk'][1]
    return dict(hip=(-.06*s, y-.02-.035*h, z+.05), hr=(4*c, 40+1.6*h, -3*s), sp=(8*c, 2+2*h, 3*s), nk=(-9*c, tilt+1-2.6*h, -1*s), rc=(3*s, 8*c), lc=(-3*s, -8*c), **reach('r', p % 1, .42, D, 1.32, .06, .24), **reach('l', (p-.5) % 1, .42, D, 1.32, .06, .24), **tramp('r', (p-.56) % 1, .38, D, .55, -1.60, .20), **tramp('l', (p-.06) % 1, .38, D, .55, -1.60, .20))
beast('bk_run', made(lope, .81, BK), True, speed=round(2.6/.81/PH, 3))
# ---------------------------------------------------------------- the charge: a long wedge close over the ground, the forehead straight ahead; the hands half a stride after the hooves, the left ones a little after the right ones
def rush(p, D=4.0, st=.32, off=.17):
    th = ring(p, (0, 62), (.25, 52), (.50, 50), (.75, 58)); sp = ring(p, (0, 14), (.25, 4), (.50, 2), (.75, 10)); s = np.sin(2*np.pi*p)
    return at_((0, 1.67+.06*np.sin(2*np.pi*(p-.05)), -.30), hr=(0, th-sp, 0), sp=(2*s, sp, 0), nk=(-2*s, 4-th, 0), rp=(-1, .5, -.5), lp=(1, .5, -.5), rc=(0, 6), lc=(0, 6), **reach('r', (p-.50) % 1, st, D, 1.24, .52, .30, .62, .5, .8), **reach('l', (p-.50-off) % 1, st, D, 1.24, .52, .30, .62, .5, .8), **tramp('r', p % 1, st, D, .56, -1.36, .26, 8, 34, .8), **tramp('l', (p-off) % 1, st, D, .56, -1.36, .26, 8, 34, .8))
beast('bk_charge', made(rush, .40, WALK), True, speed=round(4.0/.40/PH, 3))
# ---------------------------------------------------------------- first blow: he opens himself to the right, the hoof goes out wide and sweeps in flat across the front, against your hip. The left hand stays planted; its shoulder sinks (DOWN), so that the arm reaches the ground
TIPTOE[0] = True; BELLY[0] = -.12; DOWN = (-14, 10); G_ = (.92, .30, .15)
W1 = pose(1.90, -.58, .05, hr=(-3, 37, -4), sp=(-9, -2, -4), face=(0, -19, -5), R=((-1.36, 1.32, .86), (.05, .05, .99), G_), rp=(-1, .1, -.4), rc=(10, -4))
W2 = pose(1.88, -.66, .10, hr=(-6, 37, -8), sp=(-22, -2, -7), face=(0, -20, -11), R=((-1.34, 2.16, .74), (.16, .30, .94), G_), rp=(-1, .3, -.4), rc=(20, -12))
W3 = pose(1.78, -.46, .04, hr=(0, 42, -3), sp=(-4, 1, -3), face=(0, -14, -4), R=((-1.32, 1.15, 1.50), (.35, -.10, .93), G_), rp=(-1, -.2, -.3), rc=(6, 4), lc=(-4, 4))
W4 = pose(1.72, -.37, .00, hr=(5, 43, -1), sp=(14, 2, -2), face=(0, -15, 3), R=((-.12, .98, 1.94), (.50, -.20, .84), (.80, .40, -.40)), rp=(-1, -.5, -.2), rc=(0, 18), lc=DOWN)
W5 = pose(1.70, -.36, .00, hr=(7, 43, -1), sp=(18, 2, -3), face=(0, -16, 6), R=((.42, .62, 1.70), (.80, -.35, .50), (.50, .60, -.62)), rp=(-1, -.5, -.2), rc=(0, 22), lc=DOWN)
beast('bk_atkA', keyed([(0, BK), (.12, W1), (.24, W2), (.315, by(W2, sp=(-3, 0, 0), rh=(-.05, .05, -.07))), (.385, W3), (.44, W4), (.52, W5), (.64, dict(W5, **by(W5, sp=(-2, -1, 0), rh=(-.04, -.01, -.02)))), (.90, pose(1.84, -.46, 0, hr=(1, 39, 0), sp=(2, 1, 0), face=(0, -18, 0), R=((-1.0, .62, 1.30), (-.05, -.45, .90), RG), rc=(0, 4), lc=(-4, 4))), (1.12, pose(1.89, -.51, 0, hr=(0, 38, 0), sp=(0, 0, 0), face=(0, -18, 0), rh=RH, rw=RW, rg=RG, rc=(0, 0), lc=(0, 0))), (1.20, pose(1.88, -.51, hr=(0, 38, 0), sp=(0, 0, 0), face=(0, -18, 0), rh=RH, rw=RW, rg=RG)), (1.40, dict(BK))]), False, .44)
# ---------------------------------------------------------------- second blow: everything rises, the other hoof goes up beside the horn, hangs there a moment and comes down in front of you
H_ = (-.95, .12, .28)
U1 = pose(1.98, -.57, -.03, hr=(-3, 34, 4), sp=(5, -1, 3), face=(0, -19, 5), L=((1.30, 1.62, .92), (-.05, .15, .98), H_), lp=(1, .1, -.5), lc=(14, 0))
U2 = pose(2.00, -.62, -.08, hr=(-4, 31, 8), sp=(9, -4, 8), face=(0, -21, 11), L=((1.10, 2.36, .86), (-.10, -.66, .74), H_), lp=(1, .4, -.4), lc=(22, -4))
U3 = pose(1.92, -.46, -.04, hr=(-5, 36, 4), sp=(-4, 1, 3), face=(0, -16, 5), L=((.74, 2.12, 1.70), (-.10, -.30, .95), H_), lp=(1, .4, -.2), lc=(12, 10), rc=(-4, 4))
U4 = pose(1.82, -.39, .00, hr=(-7, 39, 1), sp=(-12, 3, 2), face=(0, -14, -4), L=((.24, 1.05, 1.92), (-.10, -.72, .70), H_), lp=(1, .3, .2), lc=(0, 20), rc=DOWN)
U5 = pose(1.76, -.41, .00, hr=(-8, 40, 1), sp=(-13, 1, 2), face=(0, -17, -5), L=((.28, .06, 1.52), (-.05, -.72, .69), H_), lp=(1, .3, .2), lc=(-6, 24), rc=DOWN)
beast('bk_atkB', keyed([(0, BK), (.12, U1), (.25, U2), (.32, by(U2, sp=(1, -1, 0), lh=(.02, .02, -.06))), (.385, U3), (.44, U4), (.505, U5), (.64, dict(U5, **by(U5, hip=(0, .010, 0)))), (.92, pose(1.86, -.49, 0, hr=(-1, 39, 0), sp=(-2, 1, 0), face=(0, -18, 0), L=((1.02, .66, 1.36), (.05, -.45, .90), LG), lc=(0, 4), rc=(-4, 4))), (1.14, pose(1.89, -.51, 0, hr=(0, 38, 0), sp=(0, 0, 0), face=(0, -18, 0), lh=LH, lw=LW_, lg=LG, lc=(0, 0), rc=(0, 0))), (1.22, pose(1.88, -.51, hr=(0, 38, 0), sp=(0, 0, 0), face=(0, -18, 0), lh=LH, lw=LW_, lg=LG)), (1.42, dict(BK))]), False, .44)
# ---------------------------------------------------------------- his deed: the head sinks, the right hand scrapes once, he settles back on his haunches and points the disc at you. In this second the rings fill from the middle outwards (js/actors.js does it by the time of this clip: from .1 s to the blow at 1.45). Then the forehead goes down under your eyes and the whole ram comes; at the place where he strikes his head stays .75 m from them
CHIN[0] = .03; BELLY[0] = -.25; BEARD = -.42; W_ = dict(rw=(-.12, -.80, .56), rg=RG, rp=(-1, .8, -.6), lp=(1, .8, -.6))
S1 = pose(1.86, -.57, .02, hr=(2, 40, 2), sp=(4, 1, 2), face=(0, -10, 2), R=((-1.40, .36, .92), (-.12, -.50, .86), RG), lc=(-6, 4))
S2 = pose(1.78, -.62, .02, hr=(1, 42, 2), sp=(2, 3, 1), face=(0, -5, 1), rh=(-1.40, .42, .30), rw=RW, rg=RG, lc=(0, 0))
S3 = pose(1.66, -.74, 0, hr=(-1, 44, 0), sp=(-3, 2, 0), face=(0, -3, 0), rh=(-1.42, .42, -.34), **W_)
S4 = pose(1.61, -.80, 0, hr=(0, 44, 0), sp=(0, 3, 0), face=(0, -2, 0), rh=(-1.42, .42, -.34), **W_, rc=(5, 0), lc=(5, 0))
S5 = pose(1.58, -.84, 0, hr=(0, 44, 0), sp=(0, 4, 0), face=(0, -1, 0), rh=(-1.42, .42, -.34), **W_, rc=(8, 0), lc=(8, 0))
S6 = pose(1.68, -.46, 0, hr=(0, 48, 0), sp=(0, 4, 0), face=(0, 30, 0), rh=(-1.42, .62, .20), rw=(-.12, -.50, .84), rg=RG, lh=(1.42, .60, .34), lw=(.12, -.50, .84), rc=(0, 4), lc=(0, 4), **toes('r', 24), **toes('l', 10))
S7 = pose(1.70, -.21, 0, hr=(0, 48, 0), sp=(0, 5, 0), face=(0, 44, 0), rh=(-1.44, .42, .52), rw=RW, rg=RG, lh=(1.44, .42, .60), lw=LW_, lg=LG, rp=(-1, .5, -.5), lp=(1, .5, -.5), rc=(0, 4), lc=(0, 4), **toes('r', 44), **toes('l', 28))
S8 = pose(1.70, -.30, 0, hr=(1, 47, 1), sp=(2, 4, 0), face=(0, 34, 1), rh=(-1.44, .42, .52), rw=RW, rg=RG, lh=(1.44, .42, .60), lw=LW_, lg=LG, rp=(-1, .5, -.5), lp=(1, .5, -.5), rc=(0, 2), lc=(0, 2), **toes('r', 34), **toes('l', 20))
beast('bk_slam', keyed([(0, BK), (.16, S1), (.28, S2), (.52, S3), (.80, S4), (1.22, S5), (1.35, S6), (1.45, S7), (1.54, dict(S7, **by(S7, hip=(0, -.015, .015)))), (1.72, S8), (1.96, pose(1.74, -.40, .03, hr=(2, 44, 2), sp=(3, 3, 1), face=(0, 2, 0), R=((-1.42, .32, .90), (-.12, -.50, .86), RG), lh=(1.44, .42, .60), **toes('r', 12), **toes('l', 5))), (2.14, pose(1.80, -.45, -.03, hr=(-2, 42, -2), sp=(-3, 2, -1), face=(0, -5, 0), rh=RH, rw=RW, rg=RG, L=((1.42, .36, .92), (.12, -.50, .86), LG), **toes('r', 0), **toes('l', 0))), (2.32, pose(1.89, -.51, 0, hr=(0, 39, 0), sp=(0, 1, 0), face=(0, -13, 0), rh=RH, rw=RW, rg=RG, lh=LH, lw=LW_, lg=LG, rc=(0, 0), lc=(0, 0))), (2.56, dict(BK))]), False, 1.45)
CHIN[0] = .06; BELLY[0] = -.12; BEARD = -.17
# ---------------------------------------------------------------- he has noticed you: slowly the head goes up, and the horns with it, one hand is lifted; then he stamps, once, and looks at you
R1 = pose(1.86, -.55, .02, hr=(0, 41, 0), sp=(0, 3, 0), face=(0, 0, 0))
R2 = pose(1.98, -.56, .05, hr=(-2, 30, 4), sp=(-3, -5, 3), face=(0, -21, 5), R=((-1.44, .92, .80), (-.05, -.35, .93), RG), rc=(6, 0))
R3 = pose(1.99, -.57, .05, hr=(-2, 29, 4), sp=(-3, -5, 3), face=(0, -23, 3), R=((-1.44, 1.06, .76), (-.05, -.28, .95), RG), rc=(8, 0))
R4 = pose(1.84, -.47, 0, hr=(1, 41, 0), sp=(3, 2, 0), face=(0, -8, -2), rh=RH, rw=RW, rg=RG, rc=(0, 0))
R5 = pose(1.81, -.47, 0, hr=(1, 42, 0), sp=(3, 3, 0), face=(0, -7, -2), rh=RH, rw=RW, rg=RG)
beast('bk_roar', keyed([(0, BK), (.14, R1), (.52, R2), (.66, R3), (.78, R4), (.88, R5), (1.12, dict(R5, **by(R5, hip=(0, .012, 0), nk=(0, -1, 0)))), (1.50, dict(BK))]), False, .78)
# ---------------------------------------------------------------- struck hard: three tons do not give way, only the head is thrown aside
beast('bk_hit', keyed([(0, BK), (.07, by(hip=(.02, -.03, -.05), hr=(2, 1, -2), sp=(5, 2, -3), nk=(13, 4, -9))), (.18, by(hip=(.02, -.03, -.04), hr=(1, 1, -1), sp=(2, 2, -1), nk=(4, 3, -3))), (.32, by(hip=(-.01, -.01, -.01), sp=(-2, 0, 1), nk=(-4, 0, 2))), (.55, dict(BK))]), False)
# ---------------------------------------------------------------- stunned: his head goes round, his hands and hooves stand
def dizzy(p): c, s = wv(p), np.sin(2*np.pi*p); return by(hip=(.07*s, -.045-.025*c, .02*c), hr=(2*s, 2, 3*s), sp=(5*s, 3+2*c, 4*s), nk=(13*s, 4+6*c, 10*c), rc=(3*s, 0), lc=(-3*s, 0))
beast('bk_stun', made(dizzy, 1.6, BK), True)
# ---------------------------------------------------------------- he falls: the head flies up, the front gives way, he sinks on his knees, and the whole mountain rolls over onto its right shoulder, away from you; the head falls last
CHIN[0] = -9.; BELLY[0] = -.30; FOLD = 180.; TIPTOE[0] = False; BACK = -.22
away = lambda d: {k: (v[0], v[1], v[2]+BACK) if k in ('hip', 'rh', 'lh', 'rf', 'lf') else v for k, v in d.items()}
K1 = pose(1.97, -.64, .02, hr=(2, 35, 2), sp=(4, -3, 4), face=(4, -15, 7), rc=(6, 0), lc=(4, 0))
K2 = {**pose(1.52, -.36, -.02, hr=(0, 48, 6), sp=(0, 8, 5), face=(0, 4, 8)), **dict(rh=(-1.58, .36, .16), rw=(-.60, -.16, .78), rg=(.82, .40, .30), rp=(-.7, .9, -.3), lh=(1.58, .36, .22), lw=(.60, -.16, .78), lg=(-.82, .40, .30), lp=(.7, .9, -.3), **toes('r', 10), **toes('l', 10))}
K3 = away(dict(hip=(.389, -.136, -1.449), hr=(11.9, 63.8, 60.0), sp=(-2.4, -14.0, -16.0), nk=(9, -45, -9), rh=(-.68, .35, .26), rg=(.89, .12, .43), rw=(-.34, -.62, .70), rp=(1.162, -6.062, 2.561), rc=(0, 4), lh=(.375, .40, 1.179), lg=(-.90, .14, .30), lw=(.20, -.62, .76), lp=(1.148, -.559, -.097), lc=(0, 12), rf=(.481, .485, -2.372), rfr=(-38.0, 37.4), lf=(1.108, .511, -1.46), lfr=(-21.3, 42.4), rk=(-1.421, -4.892, 2.378), lk=(-.336, -.308, .908)))
K4 = dict(nk=(7, -57, -3))
between = lambda a, b, k: {n: tuple((1-k)*x+k*y for x, y in zip(a[n], b[n])) for n in b if n in a and not np.isscalar(b[n])}          # on the way from one pose to the next
beast('bk_death', keyed([(0, BK), (.18, K1), (.50, K2), (.60, dict(by(K2, hip=(0, .05, .02), nk=(0, -5, 0)))), (.74, dict(by(K2, hip=(.06, .03, .00), hr=(0, 0, 6), sp=(0, 0, 2)))), (.92, {**between({**BK, **K2}, K3, .38), 'lh': (1.12, .80, .78), 'rh': (-1.22, .42, -.10)}), (1.10, K3), (1.20, dict(by(K3, hip=(0, .035, 0), hr=(0, 0, -2.5), nk=(2, 6, -3)))), (1.32, dict(hip=K3['hip'], hr=K3['hr'], nk=(9, -44, -8))), (1.48, K4), (1.56, dict(nk=(7, -55, -4))), (1.66, K4), (2.4, dict(hold=True))]), False)
for c_ in ('bk_atkA', 'bk_atkB', 'bk_slam', 'bk_roar', 'bk_death'): unroll(c_)
solve, keyed = solve_, keyed_          # for whoever comes after him
