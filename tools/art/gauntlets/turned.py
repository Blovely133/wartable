"""What goes round the arm: cuff, rim, wrist band, buckle, and the leather between band and hand. Cut down from the sculpt their rims came out ragged and full of splinters, so they are laid out here by calculation:
even rings of few triangles, and for each a flat strip in the picture (`flat`, `soft`: bones.py unwraps by it). The sculpt only says how high waves and stones stand.
add(g, left): puts them in the place of the old few triangles of a glove as deliver.py has it. Hand space as in glove.py: u along the fingers, v out of the back, w towards the thumb; the right one is its mirror image"""
from shapes import *; from fingers import FING, UP
ROUND, BAND_, SOFT_, SEAM, L = 28, 24, 14, -np.pi/2, .062          # triangles round cuff, band and leather; where the strips are cut open (the side of the little finger); length of the band
def oval(w, h, sq, a): s, c = np.sin(a), np.cos(a); return w*np.sign(s)*np.abs(s)**(2/sq), h*np.sign(c)*np.abs(c)**(2/sq)
def lip(v, w): return -.262+.046*np.clip(1-(v+.02)/.12, 0, 1)+.016*(w/.14)**2          # where the cuff ends
def cone(u, a, d=0.): """a place on the cuff, d above its skin"""; t = np.clip(-u/.262, 0, 1); w, h = .080+.066*t**1.25, .058+.056*t**1.25; r = 1+d/(np.minimum(w, h)*.93); x, y = oval(w*r, h*r, 2.3, a); return np.stack([u+0*x, y, x], -1)
def edge(a, e, d=0.):
    """the same, e beyond the end of the cuff (negative: before it)"""
    u = np.full(np.shape(a), -.25)
    for _ in range(12): p = cone(u, a, d); u = lip(p[..., 1], p[..., 2])-e
    return cone(u, a, d)
def strap(t, a, d): """a place on the wrist band: t along it from the side of the arm"""; T = t/L; w, h = .0885-.0020*T, .0650-.0025*T; r = 1+d/np.minimum(w, h); x, y = oval(w*r, h*r, 2.35, a); return np.stack([t-.044+0*x, y, x], -1)
def under(u, w, d): """the height of the band's under side there"""; T = (u+.044)/L; a, b = .0885-.0020*T, .0650-.0025*T; r = 1+d/b; return -b*r*np.clip(1-np.abs(w/(a*r))**2.35, 0, 1)**(1/2.35)
turns = lambda n: SEAM+np.arange(n+1)/n*2*np.pi
class Out:
    def __init__(s): s.V, s.T, s.K, s.W, s.Q, s.flag, s.mid, s.far, s.par, s.n, s.x = [], [], [], [], [], [], [], [], [], 0, 0.
    def add(s, name, V, T, W, flat=None, mid=None, far=None, par=None, look=0):
        V = np.asarray(V, float).reshape(-1, 3); T = np.asarray(T).reshape(-1, 3); o = s.n
        if look: a = V[T]; n = np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0]); back = (n*a.mean(1)*[0, 1, 1]).sum()*look < 0; T, mid, far = (t if t is None or not back else np.asarray(t).reshape(-1, 3)[:, ::-1] for t in (T, mid, far))          # look 1: the skin faces away from the arm, -1: towards it
        s.V.append(V); s.T.append(T+o); s.K += [name]*len(V); s.W.append(np.broadcast_to(np.asarray(W, float).reshape(-1, 2), (len(V), 2))); s.n += len(V); s.par.append(np.full((len(V), 2), np.nan) if par is None else np.asarray(par, float).reshape(-1, 2))
        if flat is None: s.Q.append(V); s.flag.append(np.zeros(len(V), bool))
        else: f = np.asarray(flat, float).reshape(-1, 2); s.x += 3.; s.Q.append(np.c_[f, 0*f[:, 0]]+[0, s.x, 0]); s.flag.append(np.ones(len(V), bool))
        s.mid.append(np.asarray(T if mid is None else mid).reshape(-1, 3)+o); s.far.append(np.asarray(far if far is not None else np.zeros((0, 3), int)).reshape(-1, 3).astype(int)+o)
    def rings(s, name, R, W=(1, 0), scale=1., mid=None, far=None, k2=2, k4=4, look=1, even=False):
        """R: (rows, round+1, 3). mid, far: which rows the simpler levels keep. even: the columns stand upright in the picture"""
        R = np.asarray(R, float); m, n = R.shape[0], R.shape[1]-1; ix = np.arange(m*(n+1)).reshape(m, n+1)
        def tri(rows, k): r = ix[np.ix_(rows, np.arange(0, n+1, k))]; a, b, c, d = r[:-1, :-1], r[1:, :-1], r[1:, 1:], r[:-1, 1:]; return np.concatenate([np.stack([a, c, b], -1).reshape(-1, 3), np.stack([a, d, c], -1).reshape(-1, 3)])
        st = np.linalg.norm(np.diff(R, axis=1), axis=2); x = np.concatenate([np.zeros((m, 1)), np.cumsum(st, 1)], 1); x = x-x[:, -1:]/2; x = np.broadcast_to(x.mean(0), x.shape) if even else x; y = np.concatenate([np.zeros((1, n+1)), np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=2), 0)]); rows = np.arange(m); w = np.asarray(W, float); w = np.repeat(w[:, None], n+1, 1) if w.ndim == 2 else w
        s.add(name, R, tri(rows, 1), w, np.stack([x, -y], -1)*scale, tri(rows if mid is None else np.array(mid), k2), None if far is None else tri(np.array(far), k4), np.stack([np.repeat(rows[:, None], n+1, 1)/(m-1), np.repeat(np.arange(n+1)[None]/n, m, 0)], -1), look)
def high(g, k, left):
    """how high the sculpt stands above the bare cuff: (u, a) -> metres"""
    fl = A(1 if left else -1, 1, 1); F = np.asarray(g['F']); f = F[np.asarray(g['piece'])[F[:, 0]] == k]; R = Rays(np.asarray(g['V'], float)*fl, f)
    def ask(u, a): o, e = cone(u, a, .05), cone(u, a, -.02); d = unit(e-o); s = o.shape; p, t, _, _ = R.cast(o.reshape(-1, 3), d.reshape(-1, 3)); q = np.linalg.norm(e-o, axis=-1); return np.where((p >= 0).reshape(s[:-1]) & (t.reshape(s[:-1]) < q), .05-t.reshape(s[:-1])*.07/q, 0.)
    return ask
def within(g, k, left, u, a, deep):
    """a ring inside piece k (the hand) at u, `deep` under its skin all round, so that nothing of it shows through"""
    fl = A(1 if left else -1, 1, 1); q = np.asarray(g['near']); q = q[np.asarray(g['piece'])[q[:, 0]] == k]; R = Rays(np.asarray(g['V'], float)*fl, q); x, y = oval(1., .62, 2.2, a); d = unit(np.stack([0*x, y, x], -1)); r = []
    for e in (-.004, 0, .004): o = np.broadcast_to(A(u+e, -.002, -.002), d.shape)+d*.16; p, t, _, _ = R.cast(o, -d); r.append(np.where(p >= 0, .16-t, .05))
    return A(u, -.002, -.002)+d*(np.min(r, 0)-deep)[:, None]
def parts(g, left):
    o = Out(); names = list(g['names']); a = turns(ROUND); ask = high(g, names.index('cuff'), left); end = edge(a, -.0192)[..., 0]
    # the cuff from under the band to its rim. Every corner stands on the stones and crests close by, not in the cracks
    rows = np.array([0, .24, .45, .64, .83, 1.]); u = -.0350+(end+.0350)*rows[:, None]; A_ = np.repeat(a[None], len(rows), 0); near = np.stack([ask(u+du, A_+da) for du in (-.007, 0, .007) for da in (-.07, 0, .07)]); h = np.clip(np.percentile(near, 70, axis=0), -.001, .0125); h[0] = -.0010; h[-1] = np.minimum(h[-1], .004); h[:, -1] = h[:, 0]; o.rings('Cuff', cone(u, A_, h), mid=[0, 2, 3, 5], far=[0, 3, 5])
    o.rings('Rim', np.stack([edge(a, e, d) for e, d in ((-.0194, .0008), (-.0158, .0098), (-.0022, .0104), (.0026, .0040), (.0004, -.0085))]), mid=[0, 1, 2, 4], far=[0, 2, 4])
    deep = np.stack([edge(a, .0004, -.0085), cone(np.full(len(a), -.196), a, -.0135)]); o.rings('Inside', deep, scale=.30, look=-1, even=True); mid_ = A(-.196, 0, 0); n = len(a)-1; f = deep[1]; V = np.concatenate([f, mid_[None]]); o.add('Inside', V, out(V, [(i, n+1, i+1) for i in range(n)], A(0, 0, 0)), (1, 0), np.concatenate([np.stack([f[:, 2], f[:, 1]], 1), [[0, 0]]])*.12, out(V, [(i, n+1, i+2) for i in range(0, n, 2)], A(0, 0, 0)))
    # the band: a hoop at each end, the belt sunk between them
    b = turns(BAND_); prof = [(.0004, -.0045), (.0032, .0042), (.0098, .0042), (.0132, .0006), (L-.0130, .0006), (L-.0098, .0040), (L-.0030, .0040), (L-.0002, -.0030), (L-.0030, -.0140)] if left else [(.0004, -.0045), (.0025, .0040), (.0086, .0040), (.0112, .0004), (L-.0188, .0004), (L-.0158, .0036), (L-.0025, .0036), (L-.0002, -.0030), (L-.0030, -.0140)]
    o.rings('Band', np.stack([strap(t, b, d) for t, d in prof]), mid=[0, 1, 3, 4, 6, 8], far=[0, 1, 6])
    # soft leather from deep inside the band to the hand, or the band gapes like an empty tube when he bends his hand; it is long enough not to be drawn out
    c = turns(SOFT_); last = within(g, names.index('hand'), left, .033, c, .0026); first, mid = strap(L-.0360, c, -.0165), strap(L-.0040, c, -.0155); o.rings('Bellows', np.stack([first, mid, last]), ((1, 0), (.5, .5), (0, 1)), scale=.6, mid=[0, 2])
    # the buckle on the under side: a frame of iron and its pin, on the strap that is painted on the belt
    cu, cw = L*.5-.044, .012; loop = lambda hu, hw, d: [(lambda p, q: A(p, under(p, q, d), q))(cu+i*hu, cw+j*hw) for i, j in ((-1, -1), (-1, 0), (-1, 1), (1, 1), (1, 0), (1, -1))]; V = np.array(loop(.0225, .0205, .0004)+loop(.0197, .0177, .0086)+loop(.0160, .0140, .0010)); t = [(k*6+i, k*6+(i+1) % 6, (k+1)*6+(i+1) % 6) for k in (0, 1) for i in range(6)]+[(k*6+i, (k+1)*6+(i+1) % 6, (k+1)*6+i) for k in (0, 1) for i in range(6)]; o.add('Buckle', V, out(V, t, A(cu, 0, cw), down=True), (1, 0), mid=[])
    V = np.array([A(cu+p, under(cu+p, cw+q, d), cw+q) for q in (-.0185, .0185) for p, d in ((-.0027, .0040), (0, .0092), (.0027, .0040))]); t = [(0, 1, 4), (0, 4, 3), (1, 2, 5), (1, 5, 4)]; o.add('Buckle', V, out(V, t, A(cu, 0, cw), down=True), (1, 0), mid=[])
    if not left:          # the tongue of leather over the back of the cuff, the fang on it, the cord below
        q = np.linspace(-1, 1, 11); wt = q*.0745; pt = -.046-.040*np.clip(1-np.abs(wt)/.0745, 0, 1)**.92; an = lambda u, w: np.arcsin(np.clip(np.sign(w)*np.abs(w/((.080+.066*np.clip(-u/.262, 0, 1)**1.25)*1.09))**1.15, -1, 1)); top = lambda u, d: cone(u, an(u, wt), d); V = np.stack([top(np.full(11, -.0385), .0015), top(np.maximum(-.0475, pt+.0056), .0078), top(pt+.0052, .0098), top(pt+.0010, .0112), top(pt-.0016, .0000)]); ix = np.arange(55).reshape(5, 11); a_, b_, c_, d_ = ix[:-1, :-1], ix[1:, :-1], ix[1:, 1:], ix[:-1, 1:]; t = np.concatenate([np.stack([a_, c_, b_], -1).reshape(-1, 3), np.stack([a_, d_, c_], -1).reshape(-1, 3)]); o.add('Tongue', V, out(V.reshape(-1, 3), t, A(-.06, 0, 0)), (1, 0), np.stack([V[..., 2], np.concatenate([np.zeros((1, 11)), np.cumsum(np.linalg.norm(np.diff(V, axis=0), axis=2), 0)])], -1), far=t[:0])
        base = lambda u: np.interp(u, [-.090, -.084, -.050, -.0445, -.0415, -.0330, -.0320, .0020, .0035, .0155], [.0690, .0785, .0755, .0742, .0690, .0690, .0650, .0640, .0668, .0665]); shape = np.array([(.0165, -.0130), (.0165, .0130), (.0010, .0145), (-.0215, .0040), (-.0215, -.0040), (.0010, -.0145)]); V = [A(-.0135+p, base(-.0135+p)-.0010, z) for p, z in shape]+[A(-.0135+p*.86, base(-.0135+p*.86)+.0062, z*.80) for p, z in shape]+[A(-.0135+p, .0640+d, 0) for p, d in ((.0095, .0098), (-.0155, .0108))]; t = [(i, (i+1) % 6, 6+(i+1) % 6) for i in range(6)]+[(i, 6+(i+1) % 6, 6+i) for i in range(6)]+[(6, 7, 12), (7, 8, 12), (8, 9, 13), (8, 13, 12), (9, 10, 13), (10, 11, 13), (11, 12, 13), (11, 6, 12)]; V = np.array(V); o.add('Fang', V, out(V, t, A(-.0135, .05, 0)), (1, 0), mid=out(V, t, A(-.0135, .05, 0)))
        V = []; [V.extend([A(u, base(u)+d, z) for z, d in ((-r, .0002), (0, hh), (r, .0002))]) for u, r, hh in ((-.0345, .0040, .0046), (-.0480, .0050, .0060), (-.0640, .0044, .0060), (-.0830, .0050, .0058), (-.0900, .0014, .0006))]; t = [(3*i+j, 3*i+j+1, 3*i+j+4) for i in range(4) for j in (0, 1)]+[(3*i+j, 3*i+j+4, 3*i+j+3) for i in range(4) for j in (0, 1)]; V = np.array(V); o.add('Cord', V, out(V, t, A(-.06, .04, 0)), (1, 0), mid=[])
    return o
def out(V, T, c, down=False):
    """turns every triangle so that it looks away from c (down: towards the under side)"""
    T = np.asarray(T).reshape(-1, 3).copy(); a = V[T]; n = np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0]); m = a.mean(1)-c
    if down: m = np.broadcast_to(A(0, -1, 0), m.shape)+.02*unit(m)
    w = (n*m).sum(1) < 0; T[w] = T[w][:, ::-1]; return T
def slim(g, left):
    """the root of the hand goes into the band and no longer through it: the ball of the thumb narrows down to the wrist"""
    V = np.asarray(g['V'], float).copy(); k = np.asarray(g['piece']) == list(g['names']).index('hand'); u, v, w = V[k].T; u = u*(1 if left else -1); r = ((np.abs(w)/.0790)**2.35+(np.abs(v)/.0565)**2.35)**(1/2.35); t = np.clip((.056-u)/.040, 0, 1); t = t*t*(3-2*t); to = np.where(r > .92, .92+(r-.92)*.12, r)/np.maximum(r, 1e-6); q = 1+(to-1)*t; V[k] = np.stack([V[k][:, 0], v*q, w*q], 1); print('root of the hand narrowed by at most', round(float((np.hypot(v, w)*(1-q)).max()), 4), 'm'); return dict(g, V=V.astype(np.asarray(g['V']).dtype))
def add(g, left, say=print):
    g = slim(g, left); o = parts(g, left); V, T, W = np.concatenate(o.V), np.concatenate(o.T), np.concatenate(o.W); names = list(g['names']); new = [k for k in dict.fromkeys(o.K)]; K = np.array([len(names)+new.index(k) for k in o.K])
    a = V[T]; n = np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0]); N = np.zeros_like(V); [np.add.at(N, T[:, j], n) for j in range(3)]; _, inv = np.unique(np.c_[np.round(V*2e4), K], axis=0, return_inverse=True); S = np.zeros((inv.max()+1, 3)); np.add.at(S, inv.ravel(), N); N = unit(S[inv.ravel()])          # both ends of a strip meet in the same place: they share their direction
    fl = A(1 if left else -1, 1, 1); turn = (lambda t: t) if left else (lambda t: t[:, ::-1]); at = len(g['V']); n_ = len(V); F = np.asarray(g['F']); old = np.asarray(g['piece'])[np.asarray(g['near'])[:, 0]]; gone = np.isin(old, [names.index('cuff'), names.index('band')]); near = np.asarray(g['near'])[~gone]; dull = np.argwhere(np.asarray(g['gl']) < .01)[0]; H = g['gl'].shape[0]; uv = [(dull[1]+.5)/H, 1-(dull[0]+.5)/H]
    w12 = np.zeros((n_, np.asarray(g['W']).shape[1]), np.float32); w12[:, :2] = W; cat = lambda k, x: np.concatenate([np.asarray(g[k]), np.asarray(x, np.asarray(g[k]).dtype)])
    r = dict(g, V=cat('V', V*fl), N=cat('N', N*fl), F=cat('F', turn(T)+at), C=cat('C', np.tile(uv, (len(T), 3, 1))), col=cat('col', np.full((n_, np.asarray(g['col']).shape[1]), .12)), rou=cat('rou', np.full(n_, .7)), met=cat('met', np.zeros(n_)), glow=cat('glow', np.zeros(n_)), W=cat('W', w12), piece=cat('piece', K), names=names+new, near=np.concatenate([near, turn(T)+at]), mid=turn(np.concatenate(o.mid))+at, far=turn(np.concatenate(o.far))+at, made=np.concatenate([np.zeros(at, bool), np.ones(n_, bool)]), soft=np.concatenate([np.zeros(at, bool), np.concatenate(o.flag)]), flat=np.concatenate([np.asarray(g['V'], float)*0, np.concatenate(o.Q)]), par=np.concatenate([np.full((at, 2), np.nan), np.concatenate(o.par)]))
    c = {k: int((K[T[:, 0]] == len(names)+i).sum()) for i, k in enumerate(new)}; say('laid out by calculation:', c, 'triangles', len(T), 'instead of', int(gone.sum()), '; all few triangles', len(r['near']), '; the simpler levels of these', len(r['mid']), len(r['far'])); return r
