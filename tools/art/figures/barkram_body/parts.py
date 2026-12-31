"""the calculated pieces in his T-pose, each as a fine closed mesh: locks of wool, cushions of moss, horns, sawn disc with bark, hooves. All lengths in metres"""
import numpy as np, math
from lib_wool import noise, hash_, Way
from scipy.spatial import cKDTree
unit = lambda v: v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9); step = lambda v, a, b: (lambda t: t*t*(3-2*t))(np.clip((np.asarray(v, float)-a)/(b-a), 0, 1)); UP = .70
def tube(P, R, capr=True):
    """rings of points R (n rings, m points, 3) closed at both ends by a middle point: vertices, triangles"""
    n, m, _ = R.shape; V = np.concatenate([R.reshape(-1, 3), P]); i, j = np.meshgrid(np.arange(n-1), np.arange(m), indexing='ij'); a = i*m+j; b = i*m+(j+1) % m; F = np.concatenate([np.stack([a, b, b+m], -1).reshape(-1, 3), np.stack([a, b+m, a+m], -1).reshape(-1, 3)]); k = np.arange(m); F = np.concatenate([F, np.stack([np.full(m, n*m), (k+1) % m, k], 1), np.stack([np.full(m, n*m+1), (n-1)*m+k, (n-1)*m+(k+1) % m], 1)]); return V, F
def outward(V, F):
    """turns a closed mesh the right way out"""
    a = V[F]; return F if np.einsum('ij,ij->i', a[:, 0], np.cross(a[:, 1], a[:, 2])).sum() > 0 else F[:, ::-1]
# ---------------------------------------------------------------- wool
def locks(tree, SV, SN, p0, flow, long, wide, thick, rise, seed=0, K=13, M=20, wave=.20, curl=.5, strands=(3, 6), sink=.045, tip=.16):
    """matted clumps that start at p0 on the smooth skin (SV, SN: its points, tree: looks them up) and lie down along flow(p). long, wide, thick, rise (how far the middle stands off): one number a clump. Each has its own strands, its own bend and a tip that turns"""
    g = np.random.default_rng(seed); n = len(p0); p = np.array(p0, float); L = []; Nn = []; ds = (np.broadcast_to(long, n)/(K-1))[:, None]; ph = g.uniform(0, 6.28, n); w1 = g.uniform(.5, 1.2, n)*np.where(g.random(n) < .5, -1, 1); d = None
    for k in range(K):
        _, j = tree.query(p); nn = SN[j]; q = SV[j]; p = p-nn*((p-q)*nn).sum(1, keepdims=True); f = flow(p); f = f-nn*(f*nn).sum(1, keepdims=True); f = unit(f); side = np.cross(nn, f); s = k/(K-1); f = unit(f+side*(wave*w1*np.cos(ph+s*4.4)+wave*curl*w1*3.2*max(0, s-.55))[:, None]); d = f if d is None else unit(.45*d+.55*f); L.append(p.copy()); Nn.append(nn); p = p+d*ds
    L, Nn = np.stack(L, 1), np.stack(Nn, 1); s = np.linspace(0, 1, K)[None, :]; up = -sink+(np.broadcast_to(rise, n)[:, None]+sink)*step(s, 0, .30)*(1-.55*step(s, .45, 1.0)); up = up+.35*np.broadcast_to(rise, n)[:, None]*g.uniform(-.6, 1.5, n)[:, None]*step(s, .6, 1.); C = L+Nn*up[..., None]; t = unit(np.gradient(C, axis=1)); b = unit(np.cross(Nn, t)); nn = np.cross(t, b)
    W = np.broadcast_to(wide, n)[:, None]*(.45+.55*step(s, 0, .28))*(1-(1-tip)*step(s, .42, 1.0)**1.25); T = np.broadcast_to(thick, n)[:, None]*(.55+.45*step(s, 0, .3))*(1-(1-tip*1.2)*step(s, .5, 1.0)**1.4); a = np.linspace(0, 2*np.pi, M, endpoint=False)[None, None, :]; ks = g.integers(strands[0], strands[1]+1, n)[:, None, None]; fa = g.uniform(0, 6.28, n)[:, None, None]+s[..., None]*g.uniform(-2.2, 2.2, n)[:, None, None]; gr = np.cos(ks*a+fa); deep = g.uniform(.10, .20, n)[:, None, None]; r = 1+deep*(np.sign(gr)*np.abs(gr)**.7)-.05; r = r*(1+.05*np.sin(s[..., None]*g.uniform(9, 16, n)[:, None, None]+fa*2)); X, Y = np.cos(a)*r, np.sin(a)*r; Y = np.where(Y < 0, Y*.55, Y); R = C[:, :, None]+b[:, :, None]*(W[..., None]*X*.5)[..., None]+nn[:, :, None]*(T[..., None]*Y*.5)[..., None]
    i, j = np.meshgrid(np.arange(K-1), np.arange(M), indexing='ij'); A_ = i*M+j; B_ = i*M+(j+1) % M; F = np.concatenate([np.stack([A_, B_, B_+M], -1).reshape(-1, 3), np.stack([A_, B_+M, A_+M], -1).reshape(-1, 3)]); m = np.arange(M); F = np.concatenate([F, np.stack([np.full(M, K*M), (m+1) % M, m], 1), np.stack([np.full(M, K*M+1), (K-1)*M+m, (K-1)*M+(m+1) % M], 1)])
    V = np.concatenate([R.reshape(n, -1, 3), C[:, :1], C[:, -1:]+t[:, -1:]*(W[:, -1]*.35)[:, None, None]], 1); one = V[0][F]; F = F if np.einsum('ij,ij->i', one[:, 0]-V[0].mean(0), np.cross(one[:, 1]-V[0].mean(0), one[:, 2]-V[0].mean(0))).sum() > 0 else F[:, ::-1]; nv = K*M+2; FF = (F[None]+np.arange(n)[:, None, None]*nv).reshape(-1, 3); along = np.concatenate([np.repeat(s, n, 0)[..., None].repeat(M, 2).reshape(n, -1), np.zeros((n, 1)), np.ones((n, 1))], 1).ravel(); root = np.repeat(np.arange(n), nv); return V.reshape(-1, 3), FF, along, root
def spread(P, w, gap, seed=0):
    """places among the points P, no two nearer than gap(point); w: 0 nowhere, 1 everywhere"""
    g = np.random.default_rng(seed); ix = np.nonzero(w > g.random(len(P))*.999)[0]; g.shuffle(ix); r = np.broadcast_to(gap, len(P)); t = cKDTree(P[ix]); done = np.zeros(len(ix), bool); out = []
    for k, i in enumerate(ix):
        if done[k]: continue
        out.append(i); done[t.query_ball_point(P[i], r[i])] = True
    return np.array(out, int)
# ---------------------------------------------------------------- horns, .70 as thick as before. His left one is broken
HP = np.array([(.27, 2.30, .92, .205), (.66, 2.80, .95, .192), (1.16, 3.11, .84, .170), (1.63, 3.11, .74, .142), (1.93, 2.91, .76, .115), (1.95, 2.68, .92, .090), (1.80, 2.57, 1.12, .066), (1.62, 2.66, 1.27, .040)])
BROKE = 2.17                                                                               # metres along his left horn
def hornway(sd):
    k = HP.copy()
    if sd < 0: k[:, 1] += [.0, -.01, .02, .03, .01, -.02, -.03, .00]; k[:, 2] += [0, .02, .03, .02, 0, .03, .04, .05]; k[4:7, 0] -= .03          # no two horns of an old beast are alike
    k[:, 0] *= sd; k[:, 1] += UP; from scipy.interpolate import splprep, splev; t, _ = splprep(k.T, s=.0012, k=3); q = np.array(splev(np.linspace(0, 1, 60), t)).T; return Way(q[:, :3], q[:, 3], n=400, up=(0, 0, -1))
RIDGE = np.array([.10, .155, .245, .29, .385, .495, .555, .655, .73, .84, .94, 1.05])       # where the old ridges stand: uneven gaps of 4 to 11 cm, only in the lowest third
NOTCH = {1: ((1.42, .6, .032, .15), (1.86, 2.6, .026, .11)), -1: ((1.34, 2.2, .036, .17), (1.98, 5.6, .026, .12), (2.46, 3.6, .018, .09))}          # old wounds: how far along, on which side, how deep, how long
def hornskin(sd, u, a, r):
    """radius of the horn at u metres along and angle a (0: towards the back)"""
    c = np.stack([np.cos(a)*.5, np.sin(a)*.5, u*1.0], -1).reshape(-1, 3); sh = u.shape; q = r*(1+.06*np.cos(a-.4)+.035*np.cos(3*a+.5+sd)); k = np.zeros(sh); RD = RIDGE*(1 if sd > 0 else 1.04)+(0 if sd > 0 else .012*np.sin(RIDGE*40))
    e = u+.020*np.cos(a-1.3)+.012*noise(c*[3, 3, 5], 1, 64+sd).reshape(sh); hi = .30+.70*hash_(np.arange(len(RD)), 0*np.arange(len(RD)), 0*np.arange(len(RD)), 6+sd)
    for x, h in zip(RD, hi): d = e-x-.016*np.cos(a-h*37)-.010*np.cos(2*a+h*91); k = np.maximum(k, h*(.62+.38*np.cos(a-h*57)*np.cos(a*.5+h*13))*np.where(d < 0, np.exp(d/.036), np.exp(-(d/.016)**2)))          # a slow rise, a sharp fall towards the tip
    q = q*(1-.045*step(u, 1.15, .9))+.0215*k*step(u, 1.16, 1.02)*step(u, -.02, .06); f = step(u, .75, 1.25); q = q+r*f*(.040*noise(c*[7, 7, .9], 1, 70+sd)+.024*noise(c*[17, 17, 1.3], 1, 71+sd)).reshape(sh)+.0035*noise(c*[30, 30, 22], 1, 72).reshape(sh)
    for x, ang, deep, long in NOTCH[sd]: da = (a-ang+np.pi) % (2*np.pi)-np.pi; q = q-deep*np.clip(1-np.abs(u-x+.45*da*r+.02*np.sin(da*9))/(long*.5), 0, 1)*np.clip(1-(da/.95)**2, 0, 1)*(.7+.3*np.sin(da*7+x*9))
    return q
def horn(sd, nu=230, nv=72):
    w = hornway(sd); end = BROKE if sd > 0 else w.long; a = np.linspace(0, 2*np.pi, nv, endpoint=False); fine = np.linspace(0, 1, nu)
    if sd > 0: slant = .10*np.cos(a-2.2)+.030*np.cos(3*a+1)+.014*np.array([hash_(np.array([i//2]), np.array([3]), np.array([1]), 9)[0] for i in range(nv)]); top = end+slant
    else: top = np.full(nv, end)
    U = fine[:, None]*top[None, :]; ui = np.clip(U, 0, w.long); I = lambda A: np.stack([np.interp(ui, w.u, A[:, c]) for c in range(3)], -1); C, ax, bx = I(w.c), unit(I(w.a)), unit(I(w.b)); r = np.interp(ui, w.u, w.r); A = np.broadcast_to(a, U.shape); R = hornskin(sd, U, A, r)
    if sd < 0: over = np.clip((U-(end-.055))/.055, 0, 1); R = R*np.sqrt(np.maximum(1-over**2*.93, 0))          # a blunt, worn tip
    P = C+ax*(np.cos(A)*R)[..., None]+bx*(np.sin(A)*R)[..., None]; t = unit(np.interp(end, w.u, np.arange(len(w.u)))*0+w.t[np.searchsorted(w.u, min(end, w.long-1e-3))]); ends = np.stack([P[0].mean(0), P[-1].mean(0)])
    if sd > 0:          # the break: solid, full of torn fibres, no hole
        m = P[-1].mean(0); rings = [P[-1]]
        for q in (.86, .68, .48, .26): s_ = m+(P[-1]-m)*q; s_ = s_+t*(.010-.030*(1-q)+.030*noise(np.concatenate([s_], 0)*[1, 1, 1], 26, 81)[:, None]); rings.append(s_)
        P = np.concenate([P, np.stack(rings[1:])]) if False else np.concatenate([P, np.stack(rings[1:])]); ends[1] = m-t*.012
    V, F = tube(ends, P); F = outward(V, F); u = np.concatenate([np.concatenate([U, np.full((len(P)-nu, nv), 9.)]).ravel(), [0, 9.]]); return V, F, u          # u: metres from the root, 9 on the break
def splinters():
    """four slivers that still stand on the break"""
    w = hornway(1); k = np.searchsorted(w.u, BROKE); t, a, b, c, r = w.t[k], w.a[k], w.b[k], w.c[k], w.r[k]; out = []
    for ang, long, wide, th, lean in ((2.3, .22, .098, .050, .02), (1.25, .12, .080, .040, -.04), (3.45, .16, .076, .042, .06), (.2, .09, .072, .036, .0)):
        o = a*math.cos(ang)+b*math.sin(ang); s = np.cross(t, o); base = c+o*r*.74+t*(.10*math.cos(ang-2.2)-.05); K, M = 12, 14; q = np.linspace(0, 1, K); x = np.linspace(0, 2*np.pi, M, endpoint=False); W = wide*(1-q**1.25*.93); T = th*(1-q*.85); mid = base+t*(q*(long+.05))[:, None]+o*(lean*q**2*long)[:, None]+s*(.012*np.sin(q*7+ang*3))[:, None]; R = mid[:, None]+s*(np.cos(x)[None]*W[:, None]*.5*(1+.12*np.cos(5*x+ang)[None]*(1-q[:, None]*.6)))[..., None]+o*(np.sin(x)[None]*T[:, None]*.5)[..., None]; V, F = tube(np.stack([mid[0], mid[-1]+t*.004]), R); out.append((V, outward(V-V.mean(0), F)))
    n = np.cumsum([0]+[len(v) for v, _ in out]); return np.concatenate([v for v, _ in out]), np.concatenate([f+k for (_, f), k in zip(out, n)])
# ---------------------------------------------------------------- the sawn trunk on his forehead
DISC = np.array([0, 2.285+UP, 1.335]); TILT = math.radians(5); RIM, WOOD = .575, .485; RINGS = np.array([.082, .137, .222, .297, .392]); HEART = np.array([-.036, -.022]); DN = np.array([0, math.sin(TILT), math.cos(TILT)]); DU = np.array([1., 0, 0]); DV = np.cross(DN, DU)
def ringof(a, b):
    """how old the wood is at this place, in metres of growth: the rings are not quite round and stand round a heart off the middle"""
    r = np.hypot(a, b); k = np.clip(1-r/WOOD, 0, 1); x, y = a-HEART[0]*k, b-HEART[1]*k; r = np.hypot(x, y); t = np.arctan2(y, x); c = np.stack([np.cos(t), np.sin(t), 0*t], -1).reshape(-1, 3); return r*(1+(.060*noise(c, 1.1, 46)+.022*noise(c, 3.1, 47)).reshape(r.shape)*step(r, .02, .2))
CRACK = ((math.radians(112), .06, .50, .015, 43), (math.radians(-58), .00, .50, .019, 44), (math.radians(203), .27, .50, .010, 45), (math.radians(20), .34, .50, .007, 47))
def crackat(a, b):
    """deepest crack here: 0 none, 1 in the middle of it"""
    out = np.zeros(a.shape)
    for ang, r0, r1, w, s in CRACK: u = a*math.cos(ang)+b*math.sin(ang); v = -a*math.sin(ang)+b*math.cos(ang); q = np.stack([u, 0*u, 0*u], -1).reshape(-1, 3); v = v-(.024*noise(q, 8, s)+.008*noise(q, 24, s+5)).reshape(a.shape); k = step(u, r0, r0+.10)*step(u, r1+.06, r1)*w*(.45+.55*step(u, r0, r1)); out = np.maximum(out, np.clip(1-np.abs(v)/np.maximum(k, 1e-4), 0, 1)*(k > .0012))
    return out
def grooveat(a, b): g = ringof(a, b); return np.exp(-((g[..., None]-RINGS)/.0135)**2).max(-1)
def woodface(a, b): r = np.hypot(a, b); q = np.stack([a, b*0, b*0], -1).reshape(-1, 3); return .014*(1-(r/WOOD)**2)-.017*grooveat(a, b)-.060*crackat(a, b)**.7-.003*np.abs(noise(q, 55, 48)).reshape(a.shape)
def rimshape(t):
    """the bark round it: outer radius, how far it stands before the wood, inner radius. Uneven plates, twice broken away"""
    c = np.stack([np.cos(t), np.sin(t), 0*t], -1).reshape(-1, 3); sh = t.shape; u = (t/(2*np.pi) % 1)*17+1.3*noise(c, 1.7, 58).reshape(sh)+.4*noise(c, 5, 57).reshape(sh); j = np.floor(u); s = u-j; f = np.minimum(s, 1-s)*2; e = np.where(s < .5, j, j+1); g = hash_(e.ravel(), 0*e.ravel()+2, 0*e.ravel(), 5).reshape(sh); h = hash_(j.ravel(), 0*j.ravel(), 0*j.ravel(), 5).reshape(sh); split = g**1.6*np.clip(1-f/.30, 0, 1); gone = np.maximum(step(np.abs((t-2.05+np.pi) % (2*np.pi)-np.pi), .20, .12), step(np.abs((t+.62+np.pi) % (2*np.pi)-np.pi), .15, .08)); big = noise(c, 1.3, 41).reshape(sh); fine = noise(c, 9, 42).reshape(sh); return RIM+.030*big+.012*fine-.020*h-.034*split-.060*gone, .034+.018*noise(c, 2.2, 43).reshape(sh)+.012*h-.040*split-.048*gone, WOOD+.010*fine-.004
def disc(nr=150, nt=420):
    """wood and bark in one closed mesh. Also: 0 wood, 1 bark"""
    t = np.linspace(0, 2*np.pi, nt, endpoint=False); ro, hi, ri = rimshape(t); r = np.concatenate([np.linspace(.004, 1, nr)[:, None]*ri[None]]); T = np.broadcast_to(t, r.shape); a, b = r*np.cos(T), r*np.sin(T); w = woodface(a, b); rows = [(a, b, w, 0*a)]
    k = np.linspace(0, 1, 16)[1:, None]; c = np.stack([np.cos(t), np.sin(t), 0*t], -1); q = ri+(ro-ri)*np.sin(k*np.pi/2)**.8; prof = np.where(k < .22, k/.22, 1-.9*((k-.22)/.78)**2.4); n1 = noise(np.concatenate([np.stack([np.cos(t), np.sin(t), 0*t+x*1.2], 1) for x in k[:, 0]]), 14, 49).reshape(len(k), nt); q = q+.010*n1*(k > .3); z = w[-1]+(hi-w[-1])*prof+.012*n1; rows.append((q*np.cos(t), q*np.sin(t), z, 0*q+1))
    k = np.linspace(0, 1, 14)[1:, None]; n2 = noise(np.concatenate([np.stack([np.cos(t), np.sin(t), 0*t+x*.5], 1) for x in k[:, 0]]), 11, 50).reshape(len(k), nt); q = q[-1]+(.016*n2-.05*k); z = z[-1]-k*.30; rows.append((q*np.cos(t), q*np.sin(t), z, 0*q+1)); A, B, W, K = (np.concatenate([x[i] for x in rows]) for i in range(4)); R = DISC+A[..., None]*DU+B[..., None]*DV+W[..., None]*DN; V, F = tube(np.stack([DISC+DN*woodface(np.zeros((1, 1)), np.zeros((1, 1)))[0, 0], DISC-DN*.30]), R); return V, outward(V-DISC, F), np.concatenate([K.ravel(), [0, 1]])
# ---------------------------------------------------------------- hooves: two halves with a cleft, a thick worn wall, rough and split at the lower edge
def hoof(sd, at, yaw=0., nt=96, nh=26):
    out = []
    for half in (-1, 1):
        t = np.linspace(0, 2*np.pi, nt, endpoint=False); ca, sa = np.cos(t), np.sin(t); big = 1.05 if half*sd > 0 else .97; L, W = .355*big, .150; x = W*np.sign(ca)*np.abs(ca)**.62*np.where(ca*half < 0, .80, 1.05); z = L*np.sign(sa)*np.abs(sa)**.80; x = x+half*.022*step(z, -.1, .28)-half*.030*step(z, .10, .30)*np.abs(z/L)          # the two tips lean together
        front = step(z, -.16, .24); h = .185+.100*front; y = np.linspace(0, 1, nh)[:, None]; lean = (1-y); X = x[None]*(.70+.30*lean**.8)+half*.018*lean; Z = z[None]*(.60+.40*lean**.85)-.070*y*front[None]; c = np.stack([np.broadcast_to(ca*.5+half, X.shape), y*1.0+0*X, np.broadcast_to(sa, X.shape)], -1).reshape(-1, 3); g = noise(c*[1, 7.5, 1], 1, 91+int(sd)).reshape(X.shape); r = 1+.020*g*(y > .1)+.018*noise(c, 5, 92).reshape(X.shape); chip = np.clip(noise(np.stack([ca*2+half, sa*2, 0*ca], 1), 2.2, 95+int(sd))-.25, 0, 1); Y = y*h[None]+(.050*chip)[None]*(1-y)**3; X, Z = X*r, Z*r; edge = np.clip(1-y/.10, 0, 1); X, Z = X*(1-.05*edge), Z*(1-.05*edge); P = np.stack([X+half*.157, Y, Z], -1); co, si = math.cos(yaw), math.sin(yaw); P = np.stack([P[..., 0]*co+P[..., 2]*si, P[..., 1], -P[..., 0]*si+P[..., 2]*co], -1)+at; V, F = tube(np.stack([P[0].mean(0), P[-1].mean(0)+[0, .01, 0]]), P); out.append((V, outward(V-V.mean(0), F)))
    n = np.cumsum([0]+[len(v) for v, _ in out]); return np.concatenate([v for v, _ in out]), np.concatenate([f+k for (_, f), k in zip(out, n)])
def join(*M):
    n = np.cumsum([0]+[len(m[0]) for m in M]); return np.concatenate([m[0] for m in M]), np.concatenate([m[1]+k for m, k in zip(M, n)])
# ---------------------------------------------------------------- moss: one closed carpet of cushions over hump and shoulders
def finer(V, F, X=(), rounds=1):
    """every triangle in four. X: more numbers a point"""
    X = list(X)
    for _ in range(rounds):
        e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); s = np.sort(e, 1); q, inv = np.unique(s, axis=0, return_inverse=True); inv = inv.ravel()+len(V); m = len(F); a, b, c = inv[:m], inv[m:2*m], inv[2*m:]; F = np.concatenate([np.stack([F[:, 0], a, c], 1), np.stack([a, F[:, 1], b], 1), np.stack([c, b, F[:, 2]], 1), np.stack([a, b, c], 1)]); V = np.concatenate([V, (V[q[:, 0]]+V[q[:, 1]])/2]); X = [np.concatenate([x, (x[q[:, 0]]+x[q[:, 1]])/2]) for x in X]
    return V, F, X
def cushions(P, cover, seed=0, sizes=((.29, .19, .115), (.17, .125, .070), (.095, .072, .040), (.055, .042, .022))):
    """height of the moss over the points P, how far to the edge of its cushion (0 middle, 1 edge), and which cushion. cover: 1 where moss grows, 0 where none does. sizes: radius, gap, thickness"""
    g = np.random.default_rng(seed); h = np.full(len(P), -9.); e = np.ones(len(P)); w = np.full(len(P), -1); n = 0; q = P+.030*np.stack([noise(P, 5.5, 101+i) for i in range(3)], 1)+.012*np.stack([noise(P, 15, 111+i) for i in range(3)], 1); t = cKDTree(q); base = 0.
    for k, (r, gap, thick) in enumerate(sizes):
        c = spread(P, np.clip(cover*1.0-.12*k, 0, 1)*(cover > .30+.05*k), gap*(1.55 if k < 2 else 2.1), seed+k); rr = r*g.uniform(.62, 1.12, len(c)); th = thick*(rr/r)*g.uniform(.75, 1.2, len(c))
        for i, x, y in zip(c, rr, th):
            j = np.array(t.query_ball_point(P[i], x), int); d = np.linalg.norm(q[j]-P[i], axis=1)/x; v = y*(1-d**2.6)+(.012 if k == 0 else .020+.012*k); m = v > h[j]; j = j[m]; h[j] = v[m]; e[j] = d[m]; w[j] = n; n += 1
    return h, e, w
# ---------------------------------------------------------------- the same pieces with few triangles, for the figure in the game
def polar(rows, mid0, mid1=None):
    """rows of points round an axis, closed at the first (and the last) row by a middle point"""
    R = np.stack(rows); n, m, _ = R.shape; V = [R.reshape(-1, 3), mid0[None]]; i, j = np.meshgrid(np.arange(n-1), np.arange(m), indexing='ij'); a = i*m+j; b = i*m+(j+1) % m; F = [np.stack([a, b, b+m], -1).reshape(-1, 3), np.stack([a, b+m, a+m], -1).reshape(-1, 3)]; k = np.arange(m); F.append(np.stack([np.full(m, n*m), (k+1) % m, k], 1))
    if mid1 is not None: V.append(mid1[None]); F.append(np.stack([np.full(m, n*m+1), (n-1)*m+k, (n-1)*m+(k+1) % m], 1))
    return np.concatenate(V), np.concatenate(F)
def smoothhorn(sd, u, a, r):
    q = r*(1+.06*np.cos(a-.4)+.035*np.cos(3*a+.5+sd))*(1-.045*step(u, 1.15, .9))+.0065*step(u, 1.16, 1.02)
    for x, ang, deep, long in NOTCH[sd]: da = (a-ang+np.pi) % (2*np.pi)-np.pi; q = q-deep*.6*np.clip(1-np.abs(u-x)/(long*.6), 0, 1)*np.clip(1-(da/.95)**2, 0, 1)
    return q
def horn_low(sd, nv=10, us=(.06, .22, .40, .60, .80, 1.0, 1.18, 1.36, 1.54, 1.70, 1.84, 1.97, 2.10, 2.22, 2.34, 2.46, 2.58, 2.69, 2.79, 2.87)):
    w = hornway(sd); a = np.linspace(0, 2*np.pi, nv, endpoint=False); end = BROKE if sd > 0 else w.long; us = np.array(us); us = us[us < end-.06]
    slant = .10*np.cos(a-2.2)+.030*np.cos(3*a+1) if sd > 0 else 0*a; rows = []; I = lambda A, u: np.stack([np.interp(u, w.u, A[:, c]) for c in range(3)], -1)
    for u in np.r_[us, end]:
        uu = np.full(nv, u)+(slant if sd > 0 else 0)*step(u, end-.45, end); uu = np.clip(uu, 0, w.long); r = np.interp(uu, w.u, w.r); R = smoothhorn(sd, uu, a, r)
        if sd < 0: over = np.clip((uu-(end-.055))/.055, 0, 1); R = R*np.sqrt(np.maximum(1-over**2*.75, 0))
        rows.append(I(w.c, uu)+unit(I(w.a, uu))*(np.cos(a)*R)[:, None]+unit(I(w.b, uu))*(np.sin(a)*R)[:, None])
    t = w.t[np.searchsorted(w.u, min(end, w.long-1e-3))]; V, F = polar(rows, rows[0].mean(0), rows[-1].mean(0)+t*(-.012 if sd > 0 else .012)); return V, outward(V, F)
def splinters_low():
    V, F = splinters(); n = 12*14+2; vs, fs = [], []
    for k in range(4):
        v = V[k*n:(k+1)*n]; R = v[:12*14].reshape(12, 14, 3); ring = [0, 3, 7, 10]; rows = [R[0][ring], R[6][ring]]; mid0, mid1 = v[12*14], v[12*14+1]; a, b = polar(rows, mid0, mid1); b = b[:-0 or None]; keep = ~(b == 8).any(1); vs.append(a); fs.append(outward(a-a.mean(0), b)[keep])
    return join(*zip(vs, fs))
def disc_low(n=30):
    t = np.linspace(0, 2*np.pi, n, endpoint=False)+.05; T = t[:, None]+np.linspace(-.06, .06, 9)[None]; ro, hi, ri = (np.quantile(x.reshape(n, 9), .62, 1) for x in rimshape(T)); P = lambda r, z: DISC+(r*np.cos(t))[:, None]*DU+(r*np.sin(t))[:, None]*DV+(np.broadcast_to(z, n))[:, None]*DN; V0, F0 = polar([P(ri*1.0, .003), P(ri*.55, .012)][::-1], DISC+DN*.016); F0 = outward(V0-DISC+DN, F0); rows = [P(ri*.985, .000), P(ri+.012, hi*.85), P(ro-.022, hi*.95), P(ro, hi*.25-.02), P(ro-.012, -.15), P(ro-.055, -.30)]; V, F = polar(rows, DISC-DN*.01); F = outward(V-DISC, F); F = F[~(F == len(V)-1).any(1)]; V = V[:-1]; return join((V0, F0), (V, F))          # the wood has points of its own: its face is flat, not hollow like a dish
def hoof_low(sd, at, yaw=0., nt=11):
    V, F = hoof(sd, at, yaw); n = 96*26+2; vs, fs = [], []
    for k in range(2):
        v = V[k*n:(k+1)*n]; R = v[:96*26].reshape(26, 96, 3); ix = np.round(np.linspace(0, 96, nt, endpoint=False)+3).astype(int) % 96; a, b = polar([R[0][ix], R[3][ix], R[13][ix], R[25][ix]], v[96*26], v[96*26+1]); vs.append(a); fs.append(outward(a-a.mean(0), b))
    return join(*zip(vs, fs))
FEET = ((1, np.array([.455, 0, .035]), .10), (-1, np.array([-.455, 0, .035]), -.10))
PARTS = ['wool', 'horn', 'break', 'disc', 'hoof']          # what the figure is made of; in the picture the soft skin is told apart again: old wool, new wool, moss
def dense_hard():
    """(name, V, F, extra number a point)"""
    a, b, s, d = horn(1), horn(-1), splinters(), disc(); h = [hoof(*f) for f in FEET]; return [('horn', *a), ('horn', *b), ('break', *s, None), ('disc', *d)]+[('hoof', *x, None) for x in h]
def far_hard():
    """the same once more for far away: round horns, a sawn disc of fourteen corners, blunt hooves, the two largest splinters"""
    us = (.10, .52, .92, 1.28, 1.58, 1.84, 2.08, 2.32, 2.56, 2.78); n = 14; t = np.linspace(0, 2*np.pi, n, endpoint=False)+.05; T = t[:, None]+np.linspace(-.12, .12, 9)[None]; ro, hi, ri = (np.quantile(x.reshape(n, 9), .62, 1) for x in rimshape(T)); P = lambda r, z: DISC+(r*np.cos(t))[:, None]*DU+(r*np.sin(t))[:, None]*DV+(np.broadcast_to(z, n))[:, None]*DN
    a = polar([P(ri, .003)], DISC+DN*.012); a = (a[0], a[1][-n:]); a = (a[0], outward(a[0]-DISC+DN, a[1])); b = polar([P(ri*.99, .0), P(ro-.012, hi*.95), P(ro-.03, -.26)], DISC-DN*.01); f = outward(b[0]-DISC, b[1]); f = f[~(f == len(b[0])-1).any(1)]; b = (b[0][:-1], f); s, g = splinters(); q = 12*14+2; vs, fs = [], []
    for k in (0, 2): v = s[k*q:(k+1)*q]; R = v[:12*14].reshape(12, 14, 3); vs.append(np.concatenate([R[0][[0, 5, 9]], v[12*14+1][None]])); fs.append(outward(vs[-1]-vs[-1].mean(0), np.array([[0, 1, 3], [1, 2, 3], [2, 0, 3]])))
    feet = []
    for f_ in FEET:
        v, _ = hoof(*f_); m = 96*26+2; R = np.concatenate([v[k*m:(k+1)*m][:96*26].reshape(26, 96, 3) for k in range(2)], 1); rows = []
        for h in (0, 5, 25): p = R[h]; c = p.mean(0); ang = np.arctan2(p[:, 2]-c[2], p[:, 0]-c[0]); r = np.hypot(p[:, 0]-c[0], p[:, 2]-c[2]); x = np.arange(8)*np.pi/4; j = [np.where(np.abs((ang-y+np.pi) % (2*np.pi)-np.pi) < .42, r, -1).argmax() for y in x]; rows.append(p[j])
        v, f = polar(rows, rows[0].mean(0), rows[-1].mean(0)); feet.append((v, outward(v-v.mean(0), f)))
    return [('horn', *horn_low(1, 6, us)), ('horn', *horn_low(-1, 6, us)), ('break', *join(*zip(vs, fs))), ('disc', *join(a, b))]+[('hoof', *x) for x in feet]
def low_hard(): return [('horn', *horn_low(1)), ('horn', *horn_low(-1)), ('break', *splinters_low()), ('disc', *disc_low())]+[('hoof', *hoof_low(*f)) for f in FEET]
