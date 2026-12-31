# Hummock (66), the walking hill, his head an old clay hive. How such a line is made: tools/beast/HOW.md.
# His face, his belly and his moss are carved on the raw sculpt itself (`mend`): so relief, hollows and paint of what is new come by themselves, exactly as for what the sculptor made.
NAME, NO, RAW, h = 'hummock', 66, 'hummock_gen2', 3.10          # name, number, folder below wartable-art/gen, metres from the soles to the HIGHEST point

# ---- 1 joints, metres. x > 0 is HIS left
J = dict(pelvis=(0, .86, .02), spine_01=(0, 1.08, .02), spine_02=(0, 1.36, .02), spine_03=(0, 1.66, -.02), neck_01=(0, 2.08, .02), Head=(0, 2.24, .10),
    clavicle=(.22, 2.02, -.06), upperarm=(.74, 2.12, -.08), lowerarm=(1.24, 1.86, -.02), hand=(1.36, 1.50, .30),
    thigh=(.40, .82, .00), calf=(.47, .46, .02), foot=(.47, .16, -.06))
ENDS = dict(Head=(0, 2.70, .30), hand=(1.32, 1.10, .52), foot=(.50, .06, .30))
WIDE = {k: round(v*h, 3) for k, v in dict(pelvis=.17, spine_01=.17, spine_02=.17, spine_03=.15, neck_01=.12, Head=.13, clavicle=.08, upperarm=.065, lowerarm=.055, hand=.05, thigh=.08, calf=.06, foot=.06).items()}
SOFT = {k: round(v*h, 3) for k, v in dict(pelvis=.070, spine_01=.055, spine_02=.055, spine_03=.05, neck_01=.019, Head=.035, clavicle=.052, upperarm=.060, lowerarm=.052, hand=.022, thigh=.080, calf=.034, foot=.018).items()}

# ---- 2 carving. All places in metres on the raw sculpt; a path is a list of (x, y) on his front
EYE = ((-.153, 2.573), (.195, 2.573))          # his right, his left: where it glows
# the mouth and the lids are drawn to where an old, patient face has them: (from x, y) -> (by dx, dy). The zeros hold what stays
PULL = [(-.168, 2.396, -.030, -.082), (-.115, 2.425, -.012, -.060), (-.052, 2.444, 0, -.050), (.004, 2.446, 0, -.048), (.060, 2.446, 0, -.048), (.120, 2.445, 0, -.050), (.172, 2.440, .008, -.060), (.212, 2.412, .022, -.080), (.240, 2.364, .036, -.088),
    (-.190, 2.352, -.030, -.074), (.266, 2.318, .024, -.054), (-.110, 2.330, -.006, -.026), (-.040, 2.330, 0, .004), (.060, 2.325, 0, .010), (.150, 2.322, 0, .000), (.215, 2.322, .010, -.030),
    *[(x, y, 0, 0) for x, y in ((-.245, 2.600), (-.140, 2.548), (-.060, 2.560), (.110, 2.560), (.180, 2.528), (.262, 2.565), (.040, 2.515), (-.020, 2.560), (.070, 2.600), (-.340, 2.360), (-.330, 2.480), (.400, 2.340), (.390, 2.460), (-.200, 2.170), (-.060, 2.165), (.100, 2.165), (.280, 2.190), (-.250, 2.715), (-.100, 2.720), (.060, 2.720), (.220, 2.720), (.340, 2.640), (-.340, 2.620), (-.330, 2.250), (.390, 2.240))]]
BROW = [(((-.022, 2.628), (-.085, 2.654), (-.150, 2.655), (-.215, 2.630), (-.272, 2.586), (-.300, 2.540)), .038, .050), (((.064, 2.628), (.127, 2.654), (.192, 2.655), (.257, 2.630), (.314, 2.586), (.342, 2.540)), .038, .050)]          # a heavy rim of clay over each eye that sinks outwards, as with the very old: path, how wide, how far it stands out
LID = [[(-.246, 2.550), (-.212, 2.580), (-.160, 2.600), (-.105, 2.606), (-.060, 2.594), (-.072, 2.562), (-.118, 2.543), (-.180, 2.536)], [(.288, 2.550), (.254, 2.580), (.202, 2.600), (.147, 2.606), (.102, 2.594), (.114, 2.562), (.160, 2.543), (.222, 2.536)]]          # the outlines of his two eyes: their outer corners hang
FOLD = [(((-.075, 2.492), (-.165, 2.430), (-.232, 2.352), (-.268, 2.262)), .030, .022), (((.140, 2.492), (.235, 2.430), (.305, 2.345), (.335, 2.250)), .030, .022), (((-.262, 2.528), (-.205, 2.503), (-.140, 2.500), (-.085, 2.522)), .017, .015), (((.304, 2.528), (.247, 2.503), (.182, 2.500), (.127, 2.522)), .017, .015)]          # the cheeks hang beside the mouth, and a bag under each eye
HONEY = [(((.058, 2.330), (.070, 2.270), (.066, 2.206), (.078, 2.158), (.080, 2.122)), .033), (((-.108, 2.330), (-.126, 2.280), (-.120, 2.225), (-.126, 2.186)), .023), (((.176, 2.330), (.190, 2.280), (.186, 2.232)), .018)]          # old honey that ran over his lip and set hard: three tongues, none like the other: path, how wide
UP = lambda x: 2.396-.115*abs((x-.035)/.25)**2.2          # his upper lip
LOW = lambda x: UP(x)-.054*(1-np.minimum(1, abs((x-.035)/.25))**2.5)-.002          # and the lower one
def hk_honey(p, k=.012):
    """how far places (n, 2), seen from the front, are from the edge of the honey, metres: below 0 inside it. One thick sheet over his lower lip, deepest a little left of the middle; three tongues run out of it softly"""
    x, y = p.T; u = abs(x-.035)/.25; c = np.maximum(LOW(x)-.022-.080*np.exp(-((x-.050)/.090)**2)-.007*np.cos(x*47+1.)-y, (u-.90)*.25); s = np.exp(-np.clip(c, -.2, .2)/k)
    for K, w in HONEY: d, t = way(p, curve(K)); s = s+np.exp(-np.clip(d-w*(.80+.40*step(t, .55, .95)), -.2, .2)/k)
    return -k*np.log(s)
def way(p, K):
    """how far places (n, 2) are from a path through the points K, and how far along it their nearest place lies, 0 to 1"""
    K = np.array(K, float); d0 = np.full(len(p), 9.); t0 = np.zeros(len(p)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(K, axis=0), axis=1))]
    for a, b, s, e in zip(K, K[1:], L, L[1:]): t = np.clip(((p-a)@(b-a))/((b-a)@(b-a)), 0, 1); d = np.linalg.norm(p-a-t[:, None]*(b-a), axis=1); m = d < d0; d0[m] = d[m]; t0[m] = (s+(e-s)*t[m])/L[-1]
    return d0, t0
def curve(K, n=6):
    """the same path, rounded"""
    from scipy.interpolate import CubicSpline
    K = np.array(K, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(K, axis=0), axis=1))]; return CubicSpline(s, K)(np.linspace(0, s[-1], (len(K)-1)*n+1))
def within(p, K):
    """how far places (n, 2) are from a closed outline, metres: below 0 inside it"""
    K = np.array(K, float); d, _ = way(p, np.r_[K, K[:1]]); x, y = p.T; o = np.zeros(len(p), bool)
    for (x0, y0), (x1, y1) in zip(K, np.roll(K, -1, 0)): c = (y0 > y) != (y1 > y); o ^= c & (x < (x1-x0)*(y-y0)/(y1-y0+1e-12)+x0)
    return np.where(o, -d, d)
def outside(W, lo, hi, cell=.012):
    """how far the outermost skin of his front lies ahead (z) over every place of a box in x and y, as a function of (x, y)"""
    from scipy.ndimage import maximum_filter, gaussian_filter, distance_transform_edt, map_coordinates
    lo, hi = np.array(lo, float), np.array(hi, float); n = np.ceil((hi-lo)/cell).astype(int); k = np.floor((W[:, :2]-lo)/cell).astype(int); m = ((k >= 0) & (k < n)).all(1) & (W[:, 2] > .2); H = np.full(n, -9.); np.maximum.at(H, tuple(k[m].T), W[m, 2]); _, i = distance_transform_edt(H < -1, return_indices=True); H = gaussian_filter(maximum_filter(H[tuple(i)], 5), 1.2)
    return lambda p: map_coordinates(H, ((p-lo)/cell-.5).T, order=1, mode='nearest')
def hk_face(W, J, q):
    from scipy.interpolate import RBFInterpolator
    x, y, z = W.T; m = np.nonzero((z > .34) & (y > 2.14) & (y < 2.74) & (abs(x) < .46))[0]; k = step(z[m], .36, .46)*step(y[m], 2.150, 2.175)*step(y[m], 2.73, 2.70)*step(abs(x[m]-.02), .43, .36); H = np.array(PULL); d = RBFInterpolator(H[:, :2], H[:, 2:], kernel='thin_plate_spline', smoothing=1e-5)(W[m][:, :2]); W[m, :2] += d*k[:, None]
    # the honey: its splashes are smoothed away, and it fills the mouth 5 cm behind the lips instead of leaving a black hole
    x, y, z = W.T; u = (x-.035)/.25; lip = 2.396-.115*abs(u)**2.2; chin = step(abs(u), 1.0, .8)*step(y, 2.375, 2.33)*step(y, 2.175, 2.20)*step(z, .50, .58); m = np.nonzero((abs(x) < .40) & (y > 2.12) & (y < 2.50) & (z > .30))[0]; P, b_ = np.unique(np.round(W[m], 5), axis=0, return_inverse=True); b_ = np.ravel(b_); of = np.full(len(W), -1); of[m] = b_; I = of[J]; I = I[(I >= 0).all(1)]; I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]; M = ring(I, len(P)); k_ = np.zeros(len(P)); k_[b_] = chin[m]*.8
    for _ in range(40): P = P+(M@P-P)*k_[:, None]
    W[m] = P[b_]; S = outside(W, (-.6, 2.1), (.6, 3.1)); x, y, z = W.T; hole = (abs(u) < 1.02) & (y < lip+.03) & (y > lip-.11) & (z > .28); plug = S(W[:, :2])-.050-.030*u*u; W[hole, 2] = np.maximum(z[hole], np.minimum(plug[hole], .66))
    # rims over the eyes and hanging cheeks: the outer skin comes forward; and both eyes the same: a slanting hollow with its own outline, its floor 5 cm behind the skin above and 9 below, so that it looks to the ground and no sun falls on it, whatever lay there before
    p = W[:, :2].copy(); S = outside(W, (-.6, 2.1), (.6, 3.1)); up = np.zeros(len(W)); skin = step(S(p)-W[:, 2], .070, .035)*(W[:, 2] > .3)
    for K, w, u_ in BROW+FOLD: d, t = way(p, curve(K)); up = np.maximum(up, u_*step(d/w, 1.35, .15)*step(t, 0, .15)*step(t, 1, .85))
    done_ = np.zeros(len(W), bool)
    for K in LID:
        K = curve(K+K[:1], 5)[:-1]; s = within(p, K); a = np.nonzero((s > .032) & (s < .085) & (skin > .95) & (p[:, 1] < 2.70) & (p[:, 1] > 2.47))[0]; X = lambda p: np.c_[np.ones(len(p)), p-K.mean(0), (p-K.mean(0))**2, (p-K.mean(0)).prod(1)]; w = np.ones(len(a))
        for _ in range(6): c_ = np.linalg.lstsq(X(p[a])*w[:, None], W[a, 2]*w, rcond=None)[0]; w = 1/np.maximum(abs(X(p[a])@c_-W[a, 2])/.006, 1)
        g = np.nonzero((s < .030) & (W[:, 2] > .30))[0]; f = X(p[g])@c_+up[g]; k = step(s[g], .030, .012); deep = f-(.054+.95*np.clip(K[:, 1].mean()+.021-p[g, 1], 0, .046))*step(-s[g], -.001, .015); z = W[g, 2]+up[g]*skin[g]; out = z*(1-k)+f*k; W[g, 2] = np.where(s[g] < .012, np.minimum(deep, f), np.where(z < f-.02, f-.002, out)); done_[g] = True
    W[~done_, 2] += (up*skin)[~done_]
    # and its tongues: thick, blunt, each a little longer or shorter
    m = np.nonzero((abs(p[:, 0]-.035) < .30) & (p[:, 1] > 2.02) & (p[:, 1] < UP(p[:, 0])-.012) & (skin > 0))[0]; d = np.clip(-hk_honey(p[m])/.030, 0, 1); W[m, 2] += .026*np.sqrt(1-(1-d)**2)*skin[m]*(.85+.25*clouds(W[m].astype(F), .07, 21))
    return W
# the belly is earth: roots run over it from under the moss, a few small stones stick in it, in groups. Paths and stones as seen from the front: (path, how wide at both ends, how far it stands out), (x, y, half long, half high, turned by degrees)
ROOT = [(((.050, 1.90), (.080, 1.74), (.020, 1.58), (.055, 1.42), (-.015, 1.26), (.030, 1.10), (-.020, .90)), .038, .024, .034), (((.055, 1.42), (.155, 1.31), (.205, 1.17), (.300, 1.02), (.330, .92)), .028, .016, .024), (((.020, 1.58), (-.110, 1.50), (-.200, 1.37), (-.215, 1.22), (-.300, 1.07), (-.310, .95)), .030, .016, .026),
    (((.450, 1.74), (.370, 1.54), (.415, 1.38), (.360, 1.22), (.410, 1.06)), .034, .018, .030), (((.372, 1.52), (.275, 1.455), (.225, 1.35)), .021, .009, .016), (((-.350, 1.70), (-.405, 1.47), (-.345, 1.30), (-.405, 1.13), (-.370, 1.00)), .032, .018, .028), (((-.015, 1.26), (-.090, 1.18), (-.095, 1.08)), .018, .008, .013)]
STONE = [(-.165, 1.115, .058, .043, 15), (-.100, 1.020, .036, .028, 60), (-.185, 1.030, .026, .021, 0), (.205, 1.610, .060, .044, -25), (.292, 1.640, .033, .027, 10), (.150, 1.500, .028, .023, 40), (.115, 1.120, .046, .035, -10), (.150, 1.030, .027, .021, 0), (-.290, 1.450, .040, .031, 30)]
def hk_even(v, M, rounds):
    for _ in range(rounds): v = M@v
    return v
def hk_moss(q, J, n):
    """1 where the sculptor painted moss, for every point of the raw sculpt"""
    A = lab(lin(q.col.astype(F)/255)); g = (step(chroma(A), .032, .055)*step(hue(A), 88, 100)*step(A[:, 0], .10, .16)).astype(F); m = np.bincount(J.reshape(-1), minlength=n).astype(F); return np.bincount(J.reshape(-1), np.repeat(g, 3), n).astype(F)/np.maximum(m, 1)
def hk_body(W, J, q):
    M = ring(J, len(W)); N = nz(hk_even(q.n.astype(F), M, 12)); g = hk_moss(q, J, len(W)); g = step(hk_even(g, M, 8), .30, .62); x, y, z = W.T
    # moss: thicker than the sculptor made it, or its rags are gone when the skin is cut down; on shoulders, back and arms it lies in hummocks: that is what makes a hill of him
    a = clouds(W.astype(F), .30, 41); b = clouds(W.astype(F), .13, 42); hill = np.clip(.42+.62*a+.28*b, 0, 1.15)*step(y, 1.45, 1.95); high = np.maximum(hill, .30); arm = step(abs(x), .80, .98); up = g*(.012+np.where(arm > 0, .034, .056)*high*step(N[:, 1], -.75, .05)); up *= 1-step(z, .35, .50)*step(abs(x), .55, .45)*step(y, 1.85, 1.95)          # not where his chin needs its room
    # the belly
    p = np.c_[x, y]; S = outside(W, (-.62, .80), (.62, 2.0)); skin = step(S(p)-z, .060, .025)*(z > .22)*(g < .35)*(y < 1.95)*(y > .82); ear = np.zeros(len(W))
    for K, w0, w1, h_ in ROOT: d, t = way(p, curve(K, 8)); w = w0+(w1-w0)*t; ear = np.maximum(ear, h_*(w/w0)*np.sqrt(np.clip(1-(d/w)**2, 0, 1))*(1+.16*np.cos(d/w*7.5+3*np.sin(t*9)))*step(t, 1, .90))
    for sx, sy, a_, b_, r in STONE: c, s = np.cos(np.radians(r)), np.sin(np.radians(r)); u, v = ((x-sx)*c+(y-sy)*s)/a_, (-(x-sx)*s+(y-sy)*c)/b_; f = np.arctan2(v, u); d = np.hypot(u, v)*(1+.07*np.cos(3*f+sx*40)+.05*np.cos(5*f+sy*30)); ear = np.maximum(ear, .62*b_*np.clip(1-d**4, 0, 1)**.5)
    return W+N*(up+ear*skin)[:, None]
RUNGS = [((1.15, 1.35, .04), (.19, .13, .23), (-.64, -.76, .06), 18, lambda p: step(p[:, 0]-1.022-p[:, 2]/1.15, -.004, .018)), ((.60, 1.30, .19), (.09, .19, .15), (.96, -.2, .15), 8, lambda p: 1.)]
def hk_calm(W, J):
    """fine rungs, 1 cm apart, that the sculptor left where nobody looked: under his left forearm, which stands before the player's eyes when both fists go up, and on the flank beside it. Points of the same place move together until the rungs are gone; (middle, radii, which way the skin looks, rounds, what else)"""
    for c, r, d, rounds, only in RUNGS:
        m = np.nonzero((abs(W-np.array(c, F)) < 1.25*np.array(r, F)).all(1))[0]; P, b = np.unique(np.round(W[m], 5), axis=0, return_inverse=True); b = np.ravel(b); of = np.full(len(W), -1); of[m] = b; I = of[J]; I = I[(I >= 0).all(1)]; I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]; M = ring(I, len(P)); N = smooth_dirs(P.astype(F), I)
        for _ in range(6): N = M@N
        k = step(np.linalg.norm((P-np.array(c))/np.array(r), axis=1), 1.08, .82)*step(nz(N)@np.array(d, F), .15, .50)*only(P); rim = np.zeros(len(P), bool); q = np.sort(np.r_[I[:, :2], I[:, 1:], I[:, ::2]], 1); e, n = np.unique(q, axis=0, return_counts=True); rim[e[n == 1].ravel()] = True; k = (k*~rim)[:, None]; P0 = P.copy()
        for _ in range(rounds): P = P+(M@P-P)*k*.8
        W[m] = P[b]; say(f'{int((k > .5).sum())} points of the raw skin smoothed, they moved {np.linalg.norm(P-P0, axis=1)[k[:, 0] > .5].mean()*1000:.1f} mm, at most {np.linalg.norm(P-P0, axis=1).max()*1000:.1f}')
    return W
def hk_mend(W, J, q):
    W = hk_calm(hk_face(hk_body(W, J, q), J, q), J)
    # in the holes of his eyes the sculpt had several skins behind each other (lid, eyeball, back wall). They all lie on one now: whatever of them is turned inside out goes, or it sparkles at the rims
    s = np.minimum(*(within(W[:, :2], curve(K+K[:1], 5)[:-1]) for K in LID)); near = ((s < .030) & (W[:, 2] > .36))[J].all(1); f = W[J[near]]; back = np.cross(f[:, 1]-f[:, 0], f[:, 2]-f[:, 0]); back = back[:, 2] < .10*np.linalg.norm(back, axis=1); stay = np.ones(len(J), bool); stay[np.nonzero(near)[0][back]] = False; return W, stay
def hk_hive(p, honey=True):
    """which places belong to the hive: above a plane that rises from the chin towards his back, level under the chin itself, and not further out than its rings; and the two long tongues of honey"""
    x, y, z = p.T; o = y > np.maximum(2.170-.50*(z-.52), 2.162)+.08*step(abs(x), .30, .55); o |= honey & (z > .545) & ((abs(x-.080) < .052) & (y > 2.055) | (abs(x+.124) < .036) & (y > 2.135)); return o & (np.hypot(x/np.where(x > 0, .67, .635), (z-.20)/.645) < 1)
def hk_own(q):
    """the hive is one stiff thing that follows the head alone. The rim of the collar round it, 9 cm, hangs on the neck, which turns with the head less than half as far: so the moss gives a little where the hive nods, and nothing tears"""
    from scipy.spatial import cKDTree
    H = hk_hive(q.p); d, _ = cKDTree(q.p[H]).query(q.p, distance_upper_bound=.090); l = np.where(H, q.i['Head'], np.where(np.isfinite(d) | (q.l == q.i['Head']), q.i['neck_01'], q.l)); x, y, z = q.p.T
    for side, on in (('l', x > .10), ('r', x < -.10)):          # what hangs down behind his legs goes with the leg, not with the hips: or his heels slide and sink
        for b, lo, hi in (('foot_', -1, .17), ('calf_', .17, .46), ('thigh_', .46, .55)): l = np.where(on & (y > lo) & (y <= hi) & np.isin(l, [q.i[k] for k in ('pelvis', 'spine_01')]), q.i[b+side], l)
    return l
def hk_shape(s):
    """what the thin body needs clearer than the raw one: threads and root ends between his legs and under his elbows go (whatever is thinner than 6 cm there); both eyes open; the honey hangs over his chin in stout tongues"""
    from scipy import ndimage as ni
    for lo, hi in (((-.30, .38, -.62), (.30, .90, .60)), ((-1.42, 1.10, -.60), (-.62, 1.86, .14)), ((.62, 1.10, -.60), (1.42, 1.86, .14))):
        G, p = s.box(lo, hi); B = G > .5; k = ni.distance_transform_edt(B); core = ni.distance_transform_edt(~(k > 3.)) <= 3.6; G[~core] = 0
    P = s.P[(s.P[:, 2] > .3) & (s.P[:, 1] > 2.05) & (s.P[:, 1] < 2.8) & (abs(s.P[:, 0]) < .5)].astype(float)
    for K in LID:
        K = curve(K+K[:1], 5)[:-1]; mid = K.mean(0); X = lambda p: np.c_[np.ones(len(p)), p-mid, (p-mid)**2]; d = within(P[:, :2], K); a = (d < -.022) & (P[:, 2] > .45); c_ = np.linalg.lstsq(X(P[a, :2]), P[a, 2], rcond=None)[0]; G, p = s.box((K[:, 0].min()-.02, K[:, 1].min()-.02, .42), (K[:, 0].max()+.02, K[:, 1].max()+.02, .82)); q = p.reshape(-1, 3); d = within(q[:, :2], K); floor = X(q[:, :2])@c_+.070*(1-step(-d, -.002, .013)); G[:] = np.where((d < .006).reshape(G.shape), np.minimum(G, np.clip((floor-q[:, 2])/s.cell+.5, 0, 1).reshape(G.shape)), G)
    S = outside(P, (-.6, 2.05), (.6, 2.9))
    for K, w in HONEY[:2]:
        c_ = curve(K, 6); t = np.linspace(0, 1, len(c_)); r = w*(.78+.30*step(t, .55, .95)); z = S(c_)-r*.55; z = np.where(c_[:, 1] < 2.175, z[np.argmax(c_[:, 1] < 2.175)] if (c_[:, 1] < 2.175).any() else 0, z); pts = np.c_[c_, z]
        for a, b, r0, r1 in zip(pts, pts[1:], r, r[1:]): s.rod(a, b, max(r0, .022), max(r1, .024)) if a[1] < 2.27 else 0
    B = s.G > .5; full = ni.binary_fill_holes(B); s.G[full & ~B] = 1
    G, p = s.box((-.36, 1.84, .44), (-.02, 2.20, .82)); x, y, z = np.moveaxis(p, -1, 0); k = step(x, -.31, -.25)*step(x, -.06, -.10); G[(z > .515+.45*(2.04-y)+.16*(1-k)) & (y > 1.88) & (y < 2.125)] = 0          # a grey log hung under his chin on the right
    # the hive is a stone of its own that rests in a collar of moss: a gap of 2 cm goes round it and under it, wider under his chin, inside only a neck holds it. So nothing tears where it nods
    G, p = s.box((-.80, 1.90, -.62), (.80, 3.05, 1.05)); q = p.reshape(-1, 3); H = hk_hive(q).reshape(G.shape); H0 = hk_hive(q, False).reshape(G.shape); d = ni.distance_transform_edt(~H0); a, b = np.array([0, 2.02, .02]), np.array([0, 2.56, .20]); t = np.clip((p-a)@(b-a)/((b-a)@(b-a)), 0, 1); r = np.linalg.norm(p-a-t[..., None]*(b-a), axis=-1); ragged = (clouds(q.astype(F), .10, 91)+.7*clouds(q.astype(F), .045, 92)).reshape(G.shape); front = (step(p[..., 2], .22, .46)*step(abs(p[..., 0]-.02), .46, .26)); wide = 2.3+np.clip(1.1*ragged, 0, 1.6)+4.2*front*(1+.45*ragged); wide = wide+3.2*np.maximum.reduce([step(np.linalg.norm(p-np.array(c_), axis=-1), r_, r_*.5) for c_, r_ in (((.50, 2.25, .36), .15), ((-.55, 2.65, -.24), .14), ((.53, 2.52, -.20), .11), ((-.04, 2.10, .65), .09), ((.42, 2.20, .42), .10))]); neck = .13+.035*np.clip(ragged, -1, 1)+.05*step(p[..., 2], .06, .20); G[~H & (r > neck) & (d < np.where(r < .40, wide+12*step(r, .40, .24), wide))] = 0; G[~H & (ni.distance_transform_edt(~(H & ~H0)) < 1.6)] = 0
    # crumbs that now hang on nothing would lie on the collar and still follow the head: away with them
    lab, n = ni.label(G > .5); size = np.bincount(lab.ravel()); size[0] = 0; cy = ni.mean(p[..., 1], lab, np.arange(n+1)); away = np.isin(lab, [k for k in range(1, n+1) if k != size.argmax() and cy[k] < 2.66]); print('hummock: crumbs beside the hive', sorted(size[np.unique(lab[away])].tolist())[::-1][:12]); G[ni.binary_dilation(away) & (lab != size.argmax())] = 0
# ---- 3 colours. The sculptor's own light and dark is what somebody liked: part by part it is laid on a scale of its own, and only what he left open (mouth, eyes, honey, earth) is painted by rule
def hk_green(q): return np.maximum(np.clip(q.soft(step(chroma(q.R)/np.maximum(q.R[:, 0], .12), .060, .105)*step(hue(q.R), 80, 95), 1.6), 0, 1), .95*step(np.linalg.norm((q.at-np.array([.42, 2.54, -.33], F))/np.array([.26, .15, .22], F), axis=1), 1.1, .8))*(1-hk_hive(q.at))          # in the dark moss is as green as in the light, only its colour is weaker: so its share counts
def hk_ball(p): x, y, z = p.T; return step(np.hypot((x-.03)/.55, (y-1.36)/.54), 1.04, .94)*step(z, .26, .36)          # the earth of his belly
def hk_parts(q):
    """0 bark and roots, 1 moss, 2 the clay of the hive, 3 the earth of his belly"""
    return np.where(hk_hive(q.at), 2, np.where(hk_green(q) > .5, 1, np.where(hk_ball(q.at) > .5, 3, 0)))
def hk_cracks(at, size, wide, seed):
    """dried earth: 1 on the borders between pieces of about `size` metres, `wide` metres broad, their lines bent a little"""
    from scipy.spatial import cKDTree
    g = np.random.default_rng(seed); lo, hi = at.min(0)-size, at.max(0)+size; n = np.ceil((hi-lo)/size).astype(int); c = (np.stack(np.meshgrid(*map(np.arange, n), indexing='ij'), -1).reshape(-1, 3)+g.random((int(np.prod(n)), 3)))*size+lo; w = at+np.stack([clouds(at, size*.45, seed+k) for k in (1, 2, 3)], 1)*size*.10; d, _ = cKDTree(c).query(w, k=2); return step(d[:, 1]-d[:, 0], wide*1.5, wide*.4)
def hummock(q):
    """an old hill that has stood up: moss like a hide over back and arms, bark and roots grey-brown, a belly of dark earth with roots and stones in it, and a hive of dry, cracked clay for a head, the lightest thing on him; honey as dark and dull as resin"""
    tone = lambda v: (np.asarray(v, F)+16)/116; x, y, z = q.at.T; g = q.part; own = np.zeros(len(g), F); L0 = q.A[:, 0]; dot = q.dot; ones = np.ones(len(g), F)
    bend = q.crease(); line = np.clip(-q.soft(bend, .7)/75, 0, 1); edge = np.clip(q.soft(bend, 1.2)/70, 0, 1)*(1-line); open_ = q.soft(q.fine, 1.2); fine_ = L0-q.soft(L0, .02/dot)
    def scale(m, *to): k = np.percentile(L0[m], (2, 5, 25, 50, 75, 95, 98)); return np.interp(L0, k+np.arange(7)*1e-6, tone(to)).astype(F)          # his light and dark of one part, laid on the brightnesses `to`
    ab = lambda C, H: np.stack([C*np.cos(np.radians(H)), C*np.sin(np.radians(H))], 1).astype(F); dye = lambda L, C, H: np.c_[L*ones, ab(C*ones, H*ones)].astype(F)
    green, hive, ball = hk_green(q), (g == 2).astype(F), hk_ball(q.at)*(g != 2); hand, foot, leg = q.who('hand_l', 'hand_r'), q.who('foot_l', 'foot_r'), q.who('thigh_l', 'thigh_r', 'calf_l', 'calf_r')
    # bark and roots: grey-brown; his hands browner and lighter, for they strike; the legs darker towards the ground
    L = scale(g == 0, 5, 7, 14, 20, 28, 39, 44); m = (g == 0) & (hand > .5); L = mix(L[:, None], scale(m, 7, 9, 20, 28, 34, 41, 45)[:, None], hand)[:, 0]; L = L*(1-.16*leg*step(y, .95, .45))*(1+.12*foot*step(z, .10, .36))*(1-.30*step(z, .28, .40)*step(abs(x), .52, .40)*step(y, 1.90, 2.02)); own_ = q.R[:, 1:]-np.median(q.R[g == 0, 1:], 0); A = np.c_[L, ab(np.interp(L, tone((8, 20, 32, 46)), (.0105, .0195, .0230, .0200))+.001*hand, 56.+9*hand)+.40*np.clip(own_, -.02, .02)].astype(F)
    olive = q.soft(step(hue(q.R), 64, 84)*step(chroma(q.R)/np.maximum(q.R[:, 0], .12), .040, .080), 2.4)*(g == 0)*(1-hand); A = mix(A, np.c_[L, ab(np.interp(L, tone((8, 14, 20, 28, 36, 46)), (.0120, .0175, .0226, .0290, .0340, .0350)), 91.+0*L)].astype(F), .92*np.clip(olive, 0, 1))
    # the belly: dark earth, dry, in a few places split; roots run over it, stones stick in it
    p = np.c_[x, y]; E = dye(scale(g == 3, 9, 10, 13.5, 16.5, 19.5, 24, 27), .0175, 57.); E[:, 0] *= 1+.09*clouds(q.at, .28, 61); near = ball > .02; cr = np.zeros(len(g), F); cr[near] = hk_cracks(q.at[near], .17, .012, 7)*step(clouds(q.at[near], .30, 63), -.05, .40); root, stone = np.zeros(len(g), F), np.zeros(len(g), F); idx = np.nonzero(near)[0]
    for K, w0, w1, h_ in ROOT: d, t = way(p[idx], curve(K, 8)); w = w0+(w1-w0)*t; root[idx] = np.maximum(root[idx], step(d/w, 1.05, .80)*step(t, 1.02, .93))
    for sx, sy, a_, b_, r in STONE: c, s = np.cos(np.radians(r)), np.sin(np.radians(r)); u, v = ((x-sx)*c+(y-sy)*s)/a_, (-(x-sx)*s+(y-sy)*c)/b_; f = np.arctan2(v, u); stone = np.maximum(stone, step(np.hypot(u, v)*(1+.07*np.cos(3*f+sx*40)+.05*np.cos(5*f+sy*30)), 1.02, .86)*ball)
    cr *= (1-root)*(1-stone); hem = np.clip(q.soft(np.maximum(root, stone), 5)*1.7, 0, 1)*(1-np.maximum(root, stone)); E[:, 0] *= (1-.40*cr)*(1-.32*hem); E = mix(E, dye(tone(25.5)+.7*np.clip(fine_, -.05, .03)+.016*clouds(q.at*np.array([1, .22, 1], F), .030, 64), .019, 56.), root); E = mix(E, dye(tone(30)+.5*np.clip(fine_, -.05, .03)+.016*clouds(q.at, .05, 65), .006, 80.), stone); A = mix(A, E, ball*(1-green*.9))
    # moss: his own light and dark; the dark is cold and green, the light warm, here and there it has dried brown; short tufts
    tuft = clouds(q.at, .030, 51)*.5+clouds(q.at, .014, 52)*.4+clouds(q.at, .0075, 57)*.3; M_ = scale(g == 1, 8, 11, 20, 29, 38, 47.5, 53); M_ = M_*(1-.12*step(y, 1.75, 1.15))+.015*tuft*(M_/.42); dry = step(clouds(q.at, .42, 53), .25, .85)*.7; dm = np.clip(q.R[:, 1:]-np.median(q.R[g == 1, 1:], 0), -.02, .02); M_ = np.c_[M_*(1-.06*dry), ab(np.interp(M_, tone((8, 22, 34, 50)), (.016, .032, .042, .044))*(1-.15*dry), np.interp(M_, tone((10, 30, 50)), (127, 120, 114))-20*dry)+.20*dm].astype(F); A = mix(A, M_, green)
    thin = (g == 0)*(1-green)*step(clouds(q.at, .24, 91)+.55*clouds(q.at, .085, 92)+.35*clouds(q.at, .030, 93)+.5*olive, .22, .62)*step(q.N[:, 1], -.50, .05)*step(z, .06, -.12)*step(y, .72, 1.10)*step(abs(x), .95, .80); TL = np.clip(L*1.10+tone(3.)-tone(0.)+.016*tuft, tone(8), tone(44)); A = mix(A, np.c_[TL, ab(np.interp(TL, tone((8, 22, 34, 50)), (.014, .028, .037, .041)), 117.+0*L)].astype(F), .88*thin)
    fl = np.maximum(2.170-.50*(z-.52), 2.162)+.08*step(abs(x), .30, .55)-y; rr = np.hypot(x/.68, (z-.18)/.64); sock = (1-hive)*(1-green)*step(fl, -.05, -.01)*step(fl, .27, .16)*step(rr, 1.22, 1.08)*(1-step(z, .36, .46)*step(abs(x-.02), .36, .26)); deep_ = sock*step(rr, 1.0, .60); sock = np.maximum(sock, (1-hive)*step(np.linalg.norm((q.at-np.array([-.185, 2.01, .56], F))/np.array([.14, .13, .16], F), axis=1), 1.1, .85)); lump = clouds(q.at, .060, 55)*.6+clouds(q.at, .026, 56)*.4; SL = tone(27.-15.*deep_)+.050*lump+.012*tuft; A = mix(A, np.c_[SL, ab(np.interp(SL, tone((8, 22, 34)), (.015, .031, .040)), 119.+0*SL)].astype(F), sock*.92)
    # the hive: old dry clay; rain has drawn dark streaks from its rings; what the sculptor painted as a bluish shine is gone
    CL = lambda L: np.c_[L, ab(np.interp(L, tone((8, 14, 36, 56)), (.016, .023, .031, .032)), np.interp(L, tone((14, 36, 56)), (58., 65., 74.)))].astype(F)
    blue = q.soft(((hue(q.R) > 100) | (hue(q.R) < 12) | (chroma(q.R) < .012)) & (q.R[:, 0] > .34) & (g == 2), 2.5); K_ = scale(g == 2, 8, 12, 26, 36, 43.5, 50, 55); K_ = K_+(tone(35)+.6*fine_-K_)*np.clip(blue*2, 0, 1); an = np.arctan2(x-.02, z-.18); rain = step(clouds(np.c_[np.cos(an)*.9, y*.16, np.sin(an)*.9].astype(F), .060, 71), .15, 1.)*step(clouds(q.at, .35, 72), -.4, .5); K_ = K_*(1-.13*rain*(q.N[:, 1] < .6))*(1+.05*clouds(q.at, .20, 73)+.03*clouds(q.at, .05, 74)); K_ = K_*(1+.092*step(z, .34, .44)-.05*step(y, 2.42, 2.20))
    # where he had honey, holes or splashes and now there is skin, clay by rule, with cracks
    face = hive*step(z, .34, .44); s = np.minimum(within(p, curve(LID[0]+LID[0][:1], 5)[:-1]), within(p, curve(LID[1]+LID[1][:1], 5)[:-1])); hs = np.full(len(g), .3, F); m = np.nonzero((z > .36) & (abs(x) < .40) & (y > 2.0) & (y < 2.45))[0]; hs[m] = hk_honey(p[m]); red = q.soft((hue(q.R) < 47) & (chroma(q.R) > .030) | (q.R[:, 0] < .22), 2.); lipz = face*step(abs((x-.035)/.25), 1.15, 1.0)*step(y, LOW(x)+.014, LOW(x)-.002)*step(y, 2.13, 2.16)*np.clip(red*2.2, 0, 1); ring_ = face*step(s, .055, .024)*step(s, -.004, .004); new = np.maximum(lipz, ring_); c2 = np.zeros(len(g), F); idx = np.nonzero(lipz > .01)[0]
    if len(idx): c2[idx] = hk_cracks(q.at[idx], .13, .010, 9)*step(clouds(q.at[idx], .22, 75), -.3, .3)
    rule = tone(36)*(1+.07*clouds(q.at, .09, 76)+.05*clouds(q.at, .025, 77))*(1-.55*c2); K_ = CL(K_+(rule-K_)*new); lich = step(clouds(q.at, .11, 78)+.9*clouds(q.at, .030, 79)-.6*line, .55, 1.75)*step(q.N[:, 1], .10, .70); K_ = mix(K_, dye(K_[:, 0]*.86, .024, 98.), lich*.80); damp = np.clip(step(clouds(q.at, .30, 172)+.6*clouds(q.at, .10, 173)-1.3*q.N[:, 1], .0, 1.1)*.75, 0, 1); K_ = mix(K_, dye(K_[:, 0]*.80, .020, 66.), damp); A = mix(A, K_, hive)
    # old honey fills his mouth, has run over his lip and set hard: dark, dull as resin; where it is thin, at its edges, brown light comes through; dust lies on it
    m = np.nonzero((z > .28) & (abs(x) < .62) & (y > 2.0) & (y < 2.95))[0]; deep = np.zeros(len(g), F); deep[m] = outside(q.at[m].astype(float), (-.62, 2.0), (.62, 2.95))(p[m].astype(float))-z[m]          # how far something lies behind the outermost skin of his front, metres
    u = abs((x-.035)/.25); mouth = face*step(u, 1.08, 1.0)*step(y, UP(x)+.020, UP(x)+.008)*step(y, LOW(x)-.020, LOW(x)-.008)*step(deep, .008, .020); front = step(z, .44, .52)*(1-green)*step(y, 1.99, 2.03); drip = step(np.hypot((x-.060)/.080, (y-2.02)/.22), 1.05, .88)*step(z, .46, .54)*(1-green)*(1-hive)*(y < 2.16); run = front*step(hs, .004, -.004)*step(y, UP(x)+.004, UP(x)-.012); honey = np.maximum(np.maximum(mouth, run), drip*.9); thin_ = step(hs, -.022, -.002)*run*(1-mouth)
    R_ = dye(tone(12.5)+(tone(25)-tone(12.5))*thin_**1.6+.40*np.clip(fine_, -.05, .02)*(1-new)*(1-run)+.022*clouds(q.at*np.array([1, .35, 1], F), .045, 81), np.interp(thin_, (0, 1), (.036, .070)), np.interp(thin_, (0, 1), (54., 60.))); dust = step(q.N[:, 1], .15, .8)*step(clouds(q.at, .05, 82), -.6, .8); R_ = mix(R_, np.c_[R_[:, 0]+.06, R_[:, 1:]*.6].astype(F), dust*.7); A = mix(A, R_, honey); A[:, 0] *= 1-.30*np.clip(q.soft(honey, 3)*2, 0, 1)*(1-honey)*hive
    # cracks and folds dark, dirt about them, worn edges a little paler
    c_ = 1-honey; A[:, 0] *= 1-c_*(.42*line+.22*np.clip(q.soft(line, 4)*1.5, 0, 1)); A[:, 0] += c_*.020*edge*(A[:, 0]/.38)
    A[:, 0] *= 1-.70*hk_inside(q.at)*(1-.85*sock)
    most = np.interp(A[:, 0], tone((8, 14, 20, 28, 36, 46)), (.0110, .0158, .0203, .0264, .0323, .0400)); A[:, 1:] *= (1-(1-green)*(1-thin)*(1-sock)*(1-hive)*c_*(1-np.minimum(1, most/np.maximum(chroma(A), 1e-4))))[:, None]          # what lies in the dark does not get stronger in colour for it
    # the light in his holes: a dull ember far inside, that never touches the rim. How strong it is and how light it is painted fade together, so it has no steps; below .20 the game takes it for a shine, therefore nothing between. A little of it lies behind the honey in his mouth and in the hole over his brow: only his deed brings that out
    def lit(m, v, C, H, l0, l1):
        """light where m holds, v 0..1 from the faintest to the strongest; painted from l0 to l1"""
        nonlocal A
        k = m > .5; own[k] = np.maximum(own[k], .20+v[k].astype(F)); A[k] = dye(tone(l0+(l1-l0)*np.clip(v/.45, 0, 1)), C, H)[k]
    def glow(e, a, b, top_, C, H, l0, l1):
        """light with a soft rim: below a nothing; from a to b it comes out of the dark (between .08 and .20 the game mixes light and skin), then up to top_ where e is 1; painted from l0 to l1"""
        nonlocal A
        e = np.asarray(e, F); k = e > a; own[k] = np.maximum(own[k], np.interp(e[k], (a, b, 1.), (.08, .21, top_)).astype(F)); A[k] = dye(tone(l0+(l1-l0)*np.clip((e-a)/(1-a), 0, 1)**.8), C, H)[k]
    e = halo = 0; far = q.afar; s = s*face+(1-face); inn = step(s, .007, -.003); A = mix(A, dye(tone(5.5), .022, 50.), inn)
    for ex, ey in EYE:
        n_ = np.nonzero((np.hypot((x-ex)/.030, (y-ey)/.012) < 1) & (z > .3))[0]; ez = float(np.median(z[n_])); d = lambda a, b, c: ((x-ex)/a)**2+((y-ey)/b)**2+((z-ez-.95*(1-far)*(y-ey))/c)**2; e = np.maximum(e, np.exp(-d(.050*(1+.25*far), .0168*(1+.85*far), .026*(1+2.2*far)))*np.maximum(step(q.n[:, 1], .10, -.25), far)); halo = np.maximum(halo, np.exp(-d(.072, .027, .055)))
    A = mix(A, dye(tone(6+17*step(halo, .06, .70)), np.interp(halo, (.05, .7), (.014, .070)).astype(F), 52.), inn*(z > .3)); glow(np.clip(1.30*e, 0, 1)*(1-far), .06, .22, .90, .042, 64., 13, 66); lit(step(e, .24, .30)*far, .57+.05*e, .040, 62., 29, 37); A[:, 0] *= 1-.40*step(s, .034, .002)*(1-inn)*face*step(y, 2.545, 2.575)
    top = hive*step(np.hypot((x-.165)/.110, (y-2.845)/.075), 1.05, .85)*step(np.maximum(deep, .10*step(open_, .62, .40)), .020, .040); A = mix(A, dye(tone(7)+.10*step(open_, .15, .5), .022, 56.), top); t3 = np.exp(-((x-.185)/.044)**2-((y-2.853)/.017)**2)*top*step(deep, .030, .060)*step(q.n[:, 1], .55, .10); A = mix(A, dye(tone(7+12*step(np.exp(-((x-.185)/.085)**2-((y-2.850)/.036)**2), .15, .80)), .046, 50.), top*step(deep, .030, .060)); glow(t3, .10, .36, .46, .050, 58., 9, 30)
    v = np.clip((y-LOW(x))/np.maximum(UP(x)-LOW(x), 1e-3), 0, 1); behind = mouth*np.exp(-((v-.60-.06*u*u)/.19)**2-(u/.55)**2)*step(deep, .018, .036)*step(q.n[:, 1], -.10, -.32)*(1-far); A = mix(A, dye(tone(9+8*behind), .026+.040*behind, 55.), mouth*step(deep, .012, .030)*step(v, .12, .40)); glow(.80*behind, .08, .90, .30, .045, 57., 9, 17)
    shine = (.02+.02*(g == 0)*step(open_, .6, .95)).astype(F)*(1-green*.6)*(1-line); shine = mix(shine[:, None], np.full((len(g), 1), .15, F), honey*(1-.6*dust)*(1-mouth*.85)*(1-far))[:, 0]
    q.rough = (.07+.05*np.maximum(green, sock)+.02*ball)*(1-.75*honey)*(1-.6*line)*(1-inn); q.lift = (.0028*tuft*np.maximum(green, sock)+.0130*lump*sock+(.0045+.0022*tuft)*thin-.0070*cr*ball-.0055*c2*new).astype(F)
    A[:, 0] = np.clip(A[:, 0], tone(5.5), tone(60)); return A.astype(F), shine, own.astype(F)
def hk_inside(p):
    """1 where nobody looks: under the hive and in the socket it rests in"""
    x, y, z = p.T; return step(abs(y-(2.158-.50*(z-.52)+.08*step(abs(x), .30, .55))), .19, .10)*step(np.hypot(x/.60, (z-.16)/.56), .98, .80)*step(z, .46, .34)
def hk_matter(P, N): return 1-.88*hk_inside(P)
def hk_room(p, n):
    """more of the picture for his face, then the hands; less for soles and for what looks to the ground"""
    x, y, z = p.T; face = step(np.linalg.norm((p-[.02, 2.44, .52])/[.46, .34, .40], axis=1), 1.25, .85); hand = step(abs(x), 1.05, 1.18)*step(y, 1.75, 1.60); sole = (y < .05) & (n[:, 1] < -.6); low = (n[:, 1] < -.55) & (y < 1.3); return np.where(sole, .35, np.where(low, .62, 1+.60*face+.15*hand))*(1-.62*hk_inside(p))
between = lambda b, k=.45: tuple(round(u+(v-u)*k, 3) for u, v in zip(J[b], ENDS[b]))          # a place between a joint and the end of its bone
T[NAME] = dict(no=NO, raw=RAW, high=h, tris=(11700, 4400, 1300), px=2048, J=J, ends=ENDS, wide=WIDE, soft=SOFT, mend=hk_mend, shape=hk_shape, gaps=1, extra=dict(ball_l=('hive', 'Head')), stiff=('Head',), own=hk_own, parts=hk_parts, paint=hummock, room=hk_room, matter=hk_matter, hollow=1.5, relief=.45, clean=.15,
    face=(0, .78*h, .12*h, .20*h),
    big=[((.02, 2.46, .50), .40, 1.6), ((.192, 2.575, .60), .13, 2.4), ((-.150, 2.575, .56), .13, 2.4), ((0, 2.86, .10), .50, 3.2), ((0, 2.08, .50), .34, 2.2), ((1.0, 1.75, -.05), .30, 1.5), ((.040, 2.27, .66), .17, 1.45), ((.076, 2.14, .66), .10, 2.4), ((-.124, 2.20, .64), .07, 2.0), (between('hand'), .12*h, 2.0), (between('foot'), .11*h, 1.6)],
    meta=dict(eye=2.57, weapon='hive', wild='hk_', solid=1, great=1, lamp=[.02, 2.48, .86, 1.35, 17]))
