"""two_legs: the common ground for the motions of animals on two legs, heavy or quick. A beast is worked out on its own joints, in its own metres, starting from the pose in which its sculpt was grown (that pose is its T-pose: no turn anywhere).
moves/<name>.py describes poses and leaves the finished clips in b.clips. anims.py takes them from there into the game, live.py pose draws them by rays, without the game.

    from two_legs import Beast, wv, ring, mirror
    b = Beast('gloamcap')                               reads WARTABLE_ART/out/gloamcap.pkl. It has to be called b
    b.base = dict(...)                                  how it stands; every other pose says only what differs
    c = b.keyed([(0, {}), (.3, dict(...)), ...], hit=.44)           poses at times, joined smoothly
    c = b.made(f, 2.4)                                  a loop whose every moment is worked out: f(0..1) gives what differs
    c = b.lag(c, 'cap', loop=True)                      something heavy that comes a little later than what carries it
    b.put('gc_idle', c, loop=True)                      the finished clip under its name: the first letters are the figure's own (`wild` in its line of live.py), then idle run atkA atkB slam roar hit stun rise death
    b.told()                                            of every clip (or of one, by its name): says what goes into the ground, which foot slides, how near arm and cap come

A pose, all of it in the space of the animal (y up, z where it looks, x to its left; metres and degrees):
  hip (x, y, z)     how far the hips are from where they are in the sculpt
  hr sp nk          turns of the hips, of the trunk (shared out over three joints), of neck and head: (to the left, forward/down, over to its right side)
  <name>            the same for a bone of its own (cap, jaw ...), against what it hangs on
  ra la             the arms, as the chest sees them: (forward: 0 straight out to the side, 90 straight ahead; up: -90 hanging, 0 level; how far stretched, 1 = straight). Between two poses they go round in a bow, never through the belly
  rp lp             where the elbows point, as the chest sees it.   rc lc: shoulder (up, forward)
  rb lb             the hand against the forearm: (fingers down, fingers inward, roll). ROLL ABOVE 0 SHOWS THE OPEN PALM TO WHOEVER STANDS IN FRONT, and an open palm looks like a shrug or a prayer; below 0 he shows the back of his hand. A beast hangs, winds up and strikes with -30 to -60 and the fingers down (20 to 50): that is a fist, a paw, a claw
  rf lf             the feet: (x, how high above the ground, z).   rfr lfr: (toes outward or inward: to the left, heel up; below 0 the toes come up). A foot rolls over its toes or its heel by itself, so it does not slide
  rk lk             where the knees point
  rft lft           a foot tipped sideways, degrees, like the third number of hr (over to its right side): for whoever falls on his side
  touch             1: the trunk may not sink into the ground, it is lifted until it lies on it (for falling)

    b.lay(dict(..., touch=1))                           the same pose with head and arms fallen to the ground, whatever the trunk does: for the last poses of `death`

What the eyes of the player taught us (t/rules.mjs measures all of it):
  - he stands 2.3 m in front of a great one and 1.8 m in front of a small one. The striking hand must be seen from the first moment: out to the SIDE at the height of the shoulder, never behind the back
  - a blow has to END where the hero stands. Short arms do not reach: he steps or springs into it, hips and feet, and back again
  - who dies falls BACKWARD or to the side, never forward through his killer's eyes
  - a foot that has arrived stands still: two keys with the same rf / lf hold it"""
import pickle, numpy as np, paths
FPS = 30; NB = 22; qi = np.array([-1, -1, -1, 1.])
def qmul(a, b):
    ax, ay, az, aw = np.moveaxis(np.asarray(a, float), -1, 0); bx, by, bz, bw = np.moveaxis(np.asarray(b, float), -1, 0); return np.stack([aw*bx+ax*bw+ay*bz-az*by, aw*by-ax*bz+ay*bw+az*bx, aw*bz+ax*by-ay*bx+az*bw, aw*bw-ax*bx-ay*by-az*bz], -1)
def qinv(a): return a*qi
def qrot(q, v): t = 2*np.cross(q[..., :3], v); return v+q[..., 3:]*t+np.cross(q[..., :3], t)
def qnorm(q): return q/np.linalg.norm(q, axis=-1, keepdims=True)
def aa(axis, deg): a = np.asarray(axis, float); a = a/np.linalg.norm(a); h = np.radians(deg)/2; return np.append(a*np.sin(h), np.cos(h))
def eul(yaw=0, pitch=0, roll=0): return qmul(qmul(aa((0, 1, 0), yaw), aa((1, 0, 0), pitch)), aa((0, 0, 1), roll))
def slerp(a, b, t):
    d = (a*b).sum(-1, keepdims=True); b = np.where(d < 0, -b, b); d = np.abs(d).clip(0, 1); o = np.arccos(d); s = np.sin(o); t = np.asarray(t, float); t = t[..., None] if t.ndim else t; lo = s < 1e-4; s = np.where(lo, 1, s); return qnorm(np.where(lo, a+(b-a)*t, np.sin((1-t)*o)/s*a+np.sin(t*o)/s*b))
def q2m(q): x, y, z, w = np.moveaxis(np.asarray(q, float), -1, 0); return np.stack([np.stack([1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], -1), np.stack([2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], -1), np.stack([2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)], -1)], -2)
def m2q(M):
    t = np.trace(M)
    if t > 0: s = np.sqrt(t+1)*2; q = [(M[2, 1]-M[1, 2])/s, (M[0, 2]-M[2, 0])/s, (M[1, 0]-M[0, 1])/s, s/4]
    else: i = int(np.argmax(np.diag(M))); j, k = (i+1) % 3, (i+2) % 3; s = np.sqrt(max(1e-12, 1+M[i, i]-M[j, j]-M[k, k]))*2; q = [0]*4; q[i] = s/4; q[3] = (M[k, j]-M[j, k])/s; q[j] = (M[j, i]+M[i, j])/s; q[k] = (M[k, i]+M[i, k])/s
    return qnorm(np.array(q, float))
unit = lambda v: np.asarray(v, float)/max(np.linalg.norm(v), 1e-9)
def frame(a, n): a = unit(a); n = np.asarray(n, float); n = unit(n-a*(n@a)); return np.stack([a, n, np.cross(a, n)], 1)
wv = lambda p, at=0.: np.cos(2*np.pi*(p-at))                                       # 1 at the moment `at` of a round
hump = lambda x, a, b, c: float(np.interp(x, (a, b, c), (0, 1, 0)))
def ring(p, *K):
    """a value that goes round: K are (moment 0..1, value), smoothly joined, the last to the first"""
    K = sorted(K, key=lambda k: k[0]); T = np.array([k[0]+r for r in (-1, 0, 1) for k in K]); V = np.array([np.atleast_1d(np.array(k[1], float)) for _ in range(3) for k in K]); i = int(np.clip(np.searchsorted(T, p % 1, 'right')-1, 1, len(T)-3)); a, b = T[i], T[i+1]; x = (p % 1-a)/(b-a); m0 = (V[i+1]-V[i-1])/(T[i+1]-T[i-1])*(b-a); m1 = (V[i+2]-V[i])/(T[i+2]-T[i])*(b-a); r = (2*x**3-3*x*x+1)*V[i]+(x**3-2*x*x+x)*m0+(3*x*x-2*x**3)*V[i+1]+(x**3-x*x)*m1; return r if len(r) > 1 else float(r[0])
def mirror(d):
    """the same pose with left and right exchanged"""
    o = {}
    for k, v in d.items():
        q = {'r': 'l', 'l': 'r'}.get(k[0], k[0])+k[1:] if k in Beast.SIDED else k
        o[q] = v if k in ('ra', 'la', 'rc', 'lc', 'rb', 'lb', 'touch', 'hold') else -np.asarray(v, float) if k in ('rft', 'lft') else (-v[0], v[1]) if k in ('rfr', 'lfr') else (-v[0], v[1], v[2]) if k in ('hip', 'rp', 'lp', 'rf', 'lf', 'rk', 'lk') else (-v[0], v[1], -v[2])
    return o
def stride(u, stay, D, lift, toe=26, heel=10):
    """one foot through one round. The first part `stay` it stands and goes back exactly as fast as the ground does, then it swings forward and is already going back when it comes down. D: metres of ground a round. Gives z, height, pitch"""
    u = u % 1; R = D*stay/2
    if u < stay: v = u/stay; return R*(1-2*v), 0., -heel*max(0, 1-v/.16)**2+toe*(max(0, v-.66)/.34)**1.6
    t = (u-stay)/(1-stay); m = -D*(1-stay); return (2*t**3-3*t*t+1)*-R+(t**3-2*t*t+t)*m+(3*t*t-2*t**3)*R+(t**3-t*t)*m, lift*np.sin(np.pi*t**.85)**1.0, toe*(1-t)**3-heel*t**3
class Beast:
    SIDED = ('ra', 'la', 'rp', 'lp', 'rc', 'lc', 'rb', 'lb', 'rf', 'lf', 'rfr', 'lfr', 'rk', 'lk', 'rft', 'lft')
    def __init__(s, name, out=None, rec=None):
        r = s.rec = rec or pickle.load(open(f'{out or paths.OUT}/{name}.pkl', 'rb')); s.name = name; s.J = np.asarray(r['J'][:NB], float); s.par = [int(x) for x in r['par'][:NB]]; s.names = list(r['names'][:NB]); s.own = [i for i in (17, 21) if not s.names[i].startswith('ball')]; s.toes = {17: s.names[17] == 'ball_l' and s.par[17] == 16 and np.linalg.norm(s.J[17]-s.J[16]) > .02, 21: s.names[21] == 'ball_r' and s.par[21] == 20 and np.linalg.norm(s.J[21]-s.J[20]) > .02}
        s.V, s.N = np.asarray(r['V'], float), np.asarray(r['N'], float); s.bi, s.bw = np.asarray(r['bi']).astype(int), np.asarray(r['bw'], float); s.first = s.bi[np.arange(len(s.V)), s.bw.argmax(1)]; up = lambda i: i if i < NB else up(int(r['par'][i])); s.first = np.array([up(i) for i in s.first]); s.lods = [np.asarray(l).reshape(-1, 3).astype(int) for l in r['lods']]; s.f0, s.foot = {}, {}
        for k, h, f, t in (('l', 9, 16, 17), ('r', 13, 20, 21)):
            q = s.V[s.first == h]; s.f0[k] = unit(q.mean(0)-s.J[h]) if len(q) else np.array([1. if k == 'l' else -1, 0, 0]); q = s.V[(s.first == f) | (s.toes[t] & (s.first == t))]; q = q[q[:, 1] < s.J[f][1]*.7+.02] if len(q) else np.array([[0, 0, -.1], [0, 0, .2]])+s.J[f]*[1, 0, 1]; a, b = np.percentile(q[:, 2], (2, 98)); s.foot[k] = (a+(b-a)*.10-s.J[f][2], (s.J[t][2] if s.toes[t] else b-(b-a)*.05)-s.J[f][2])          # heel and toes, seen from the ankle: the lines it rolls over
        s.base = {}; s.clips = {}; s.fist = .10*s.J[0][1]; s.legs = [np.linalg.norm(s.J[15]-s.J[14]), np.linalg.norm(s.J[16]-s.J[15])]; s.low = 0.
        s.zero = dict(hip=(0, 0, 0), hr=(0, 0, 0), sp=(0, 0, 0), nk=(0, 0, 0), rc=(0, 0), lc=(0, 0), rb=(0, 0, 0), lb=(0, 0, 0), rp=(-.35, -1, -.5), lp=(.35, -1, -.5), rk=(-.3, 0, 1), lk=(.3, 0, 1), rfr=(0, 0), lfr=(0, 0), rft=0, lft=0, ra=s.arm('r'), la=s.arm('l'), rf=(s.J[20][0], 0, s.J[20][2]), lf=(s.J[16][0], 0, s.J[16][2]), touch=0, **{s.names[i]: (0, 0, 0) for i in s.own}); s.keys = list(s.zero); s.outer = {}
        for i in range(NB):
            q = s.V[s.first == i]
            if len(q) > 3: d = np.random.default_rng(1).normal(size=(200, 3)); s.outer[i] = q[np.unique((q@d.T).argmax(0))]-s.J[i]
    def arm(s, k):
        """how the sculpt holds its arm, in the words of a pose"""
        c = 7 if k == 'l' else 11; v = s.J[c+2]-s.J[c]; d = np.linalg.norm(v); x = v[0]*(1 if k == 'l' else -1); return (np.degrees(np.arctan2(v[2], x)), np.degrees(np.arcsin(v[1]/d)), d/(np.linalg.norm(s.J[c+1]-s.J[c])+np.linalg.norm(s.J[c+2]-s.J[c+1])))
    # ---------------------------------------------------------------- from a pose to turns
    def full(s, *d):
        o = dict(s.zero)
        for x in (s.base, *d): o.update({k: v for k, v in x.items() if k != 'hold'})
        return {k: np.atleast_1d(np.array(v, float)) for k, v in o.items()}
    def limb(s, S, T, a, b, c, pole, n0):
        """two bones from S to T (joints a, b, c of the sculpt), the middle one towards pole"""
        A, B = s.J[b]-s.J[a], s.J[c]-s.J[b]; l1, l2 = np.linalg.norm(A), np.linalg.norm(B); d = np.asarray(T, float)-S; L = np.linalg.norm(d); M = np.clip(L, abs(l1-l2)+.01, (l1+l2)*.9985); u = d/max(L, 1e-6); T = S+u*M; p = unit(pole-u*(pole@u)); k = (l1*l1+M*M-l2*l2)/(2*l1*M); E = S+u*l1*k+p*l1*np.sqrt(max(0, 1-k*k)); n = np.cross(E-S, T-E); n = np.cross(-p, u) if np.linalg.norm(n) < 1e-5 else n
        return m2q(frame(E-S, n)@frame(A, n0).T), m2q(frame(T-E, n)@frame(B, n0).T), T
    def solve(s, p):
        """turns of the 22 bones against the bone before, and how far the hips are moved"""
        p = {k: np.array(v, float) for k, v in p.items()}
        for _ in range(8 if p['touch'][0] > .5 else 1):
            L, D, P = s._solve(p)
            if p['touch'][0] < .5: break
            low = min(qrot(D[i], s.outer[i])[:, 1].min()+P[i][1] for i in (0, 1, 2, 3) if i in s.outer)
            if low > s.low-.004: break
            p['hip'][1] += s.low-low
        return L, P[0]-s.J[0]
    def _solve(s, p):
        J = s.J; D = np.zeros((NB, 4)); D[:, 3] = 1; P = J.copy(); D[0] = eul(*p['hr']); P[0] = J[0]+p['hip']; put = lambda i, j: P[j]+qrot(D[j], J[i]-J[j])
        for i, w in ((1, .30), (2, .34), (3, .36)): D[i] = qmul(D[i-1], eul(*(p['sp']*w))); P[i] = put(i, i-1)
        for i, w in ((4, .4), (5, .6)): D[i] = qmul(D[i-1], eul(*(p['nk']*w))); P[i] = put(i, i-1)
        for k, g, c in (('l', 1, 6), ('r', -1, 10)):
            D[c] = qmul(D[3], qmul(aa((0, 0, 1), g*p[k+'c'][0]), aa((0, 1, 0), -g*p[k+'c'][1]))); P[c] = put(c, 3); P[c+1] = put(c+1, c); fw, up, ln = p[k+'a']; fw, up = np.radians(fw), np.radians(up); ln *= np.linalg.norm(J[c+2]-J[c+1])+np.linalg.norm(J[c+3]-J[c+2]); T = P[c+1]+qrot(D[3], np.array([g*np.cos(up)*np.cos(fw), np.sin(up), np.cos(up)*np.sin(fw)])*ln); T[1] = max(T[1], s.low+s.fist); D[c+1], D[c+2], T = s.limb(P[c+1], T, c+1, c+2, c+3, qrot(D[3], p[k+'p']), (0, -g, 0)); P[c+2] = put(c+2, c+1); P[c+3] = put(c+3, c+2); b = p[k+'b']; f = unit(J[c+3]-J[c+2]); n = frame(f, (0, -g, 0)); q = qmul(qmul(aa(n[:, 2]*-g, b[0]), aa(n[:, 1], b[1])), aa(f, -g*b[2])); D[c+3] = qmul(D[c+2], q)
            if abs(b[2]) > .5: D[c+2] = qmul(D[c+2], aa(f, -g*b[2]*.5))                  # half of the roll of a hand is done by its forearm
        for k, t in (('l', 14), ('r', 18)):
            yaw, pitch = p[k+'fr']; F = J[t+2]; at = np.array([p[k+'f'][0], F[1]+p[k+'f'][1], p[k+'f'][2]]); Y, R = eul(yaw), eul(yaw, pitch, p[k+'ft'][0]); a, b = s.foot[k]; v = np.array([0, -F[1], b if pitch > 0 else a]); at = at+qrot(Y, v)-qrot(R, v); P[t] = put(t, 0); D[t], D[t+1], T = s.limb(P[t], at, t, t+1, t+2, p[k+'k'], (1, 0, 0)); P[t+1] = put(t+1, t); P[t+2] = put(t+2, t+1); D[t+2] = R
            if s.par[t+3] == t+2: P[t+3] = put(t+3, t+2); D[t+3] = Y if s.toes[t+3] and pitch > 0 and p[k+'f'][1] < .03 else eul(yaw, pitch*.4) if s.toes[t+3] else R
        for i in s.own: j = s.par[i]; D[i] = qmul(D[j], eul(*p[s.names[i]])); P[i] = put(i, j)
        L = D.copy()
        for i in range(1, NB): L[i] = qmul(qinv(D[s.par[i]]), D[i])
        return L, D, P
    def spots(s, d, *c):
        """where the outermost points of the bones c lie in one pose, metres"""
        L, h = s.solve(s.full(d)); D, P = s.world(np.asarray(L)[None], np.asarray(h)[None]); return np.concatenate([qrot(D[0, i], s.outer[i])+P[0, i] for i in c if i in s.outer] or [np.zeros((1, 3))]), D[0]
    def lay(s, d):
        """a lying pose whose head and arms have fallen to the ground: the head goes back (or down, if he lies on his face), then each arm, until something of it touches"""
        d = dict(d); up = qrot(s.spots(d, 0)[1][3], np.array([0, 0, 1.]))[1] > 0; low = lambda q, *c: s.spots(q, *c)[0][:, 1].min()
        for k, c, order in (('nk', (4, 5), np.linspace(0, -54, 19) if up else np.linspace(0, 40, 14)), ('ra', (12, 13), np.linspace(50, -90, 29) if up else np.linspace(-50, 120, 29)), ('la', (8, 9), np.linspace(50, -90, 29) if up else np.linspace(-50, 120, 29))):
            a = np.array(s.full(d)[k], float); best = None
            for t in order:
                q = {**d, k: (a[0], a[1]+t, a[2]) if k == 'nk' else (t, a[1], a[2])}; y = low(q, *c)
                if best is None or y < best[0]-1e-3: best = (y, q[k])
                if y <= s.low+.02: break
            d[k] = tuple(float(v) for v in best[1])
        return d
    # ---------------------------------------------------------------- from poses to clips
    def keyed(s, K, loop=False, hit=0., tension=.5):
        """each key starts from the one before; hold=True: still through this key; `...` instead of a pose: back to the base"""
        size = [np.atleast_1d(np.array(s.zero[k], float)).size for k in s.keys]; vec = lambda d: np.concatenate([d[k] for k in s.keys]); cur = {}; T, V, H = [], [], []
        for t, d in K: cur = {} if d is ... else cur; d = {} if d is ... else dict(d); h = d.pop('hold', False); cur = {**cur, **d}; T.append(t); V.append(vec(s.full(cur))); H.append(h)
        if loop: V[-1] = V[0]
        T, V = np.array(T, float), np.array(V); n = len(T); M = np.zeros_like(V); feet = np.concatenate([np.full(z, k in ('rf', 'lf', 'rfr', 'lfr', 'rft', 'lft')) for k, z in zip(s.keys, size)])          # a foot that has arrived stands: everything else may swing on a little after a pose, a foot would slide
        for i in range(n):
            if H[i]: continue
            if loop and n > 2: a, b = (T[i-1], V[i-1]) if i else (T[-2]-T[-1]+T[0], V[-2]), (T[i+1], V[i+1]) if i+1 < n else (T[-1]+T[1]-T[0], V[1])
            elif i in (0, n-1): continue
            else: a, b = (T[i-1], V[i-1]), (T[i+1], V[i+1])
            s0, s1 = (V[i]-a[1])/max(T[i]-a[0], 1e-4), (b[1]-V[i])/max(b[0]-T[i], 1e-4); w = (T[i]-a[0])/max(b[0]-a[0], 1e-4); m = s0*(1-w)+s1*w; M[i] = np.where(s0*s1 <= 0, m*.35, np.sign(m)*np.minimum(np.abs(m), 3*np.minimum(np.abs(s0), np.abs(s1))))*(2*(1-tension)); M[i][feet & (np.minimum(np.abs(s0), np.abs(s1)) < 1e-6)] = 0
        L, h = [], []; cuts = np.cumsum(size)[:-1]
        for t in np.linspace(0, T[-1], max(2, int(round(T[-1]*FPS))+1)):
            i = int(np.clip(np.searchsorted(T, t, 'right')-1, 0, n-2)); dt = T[i+1]-T[i]; x = (t-T[i])/dt; v = (2*x**3-3*x**2+1)*V[i]+(x**3-2*x**2+x)*dt*M[i]+(-2*x**3+3*x**2)*V[i+1]+(x**3-x**2)*dt*M[i+1]; l, o = s.solve(dict(zip(s.keys, np.split(v, cuts)))); L.append(l); h.append(o)
        return s.tidy(L), np.array(h)
    def made(s, f, T):
        N = int(round(T*FPS))+1; r = [s.solve(s.full(f(k/(N-1) % 1))) for k in range(N)]; return s.tidy([l for l, _ in r]), np.array([o for _, o in r])
    @staticmethod
    def tidy(L):
        L = np.array(L)
        for k in range(1, len(L)): f = (L[k]*L[k-1]).sum(-1) < 0; L[k][f] *= -1
        return qnorm(L)
    def world(s, L, h):
        """turn and place of every bone, frame by frame"""
        L = np.asarray(L); D = L.copy(); P = np.zeros((len(L), NB, 3)); P[:, 0] = s.J[0]+h
        for i in range(1, NB): j = s.par[i]; D[:, i] = qmul(D[:, j], L[:, i]); P[:, i] = P[:, j]+qrot(D[:, j], np.repeat((s.J[i]-s.J[j])[None], len(L), 0))
        return D, P
    def lag(s, clip, bone, loop=False, w=8.5, z=.42, push=1.2, most=9.):
        """a heavy part that hangs on by a joint: it wants to stand as the clip says, but comes later and swings past. w: how fast (radians a second), z: how soon it is still (1: at once), push: how much it is left behind when its joint is thrown about; most: never further off than about so many degrees (or a gap opens where it is grown on)"""
        i = s.names.index(bone); j = s.par[i]; L, h = np.array(clip[0]), clip[1]; D, P = s.world(L, h); aim, at = D[:, i], P[:, i]; n = len(L); m = n-1; sub = 6; dt = 1/FPS/sub
        if loop: acc = np.stack([np.roll(at[:m], -1, 0)-2*at[:m]+np.roll(at[:m], 1, 0)], 0)[0]*FPS*FPS; acc = np.r_[acc, acc[:1]]
        else: g = np.pad(at, ((1, 1), (0, 0)), 'edge'); acc = (g[2:]-2*g[1:-1]+g[:-2])*FPS*FPS; acc[0] = acc[-1] = 0
        q = aim[0].copy(); om = np.zeros(3); out = [None]*n
        for r in range(5 if loop else 1):
            for k in range(m):
                if r == (4 if loop else 0): out[k] = q.copy()
                for e in range(sub):
                    t = (e+1)/sub; a = slerp(aim[k], aim[k+1], t); d = qmul(a, qinv(q)); d = d if d[3] > 0 else -d; f = np.linalg.norm(d[:3]); v = d[:3]/max(f, 1e-9)*2*np.arctan2(f, d[3]); x = acc[k]*(1-t)+acc[k+1]*t; om = om+(w*w*v-2*z*w*om+push*np.cross(qrot(q, np.array([0, .3, 0])), -x)*2)*dt; g = np.linalg.norm(om); q = qmul(aa(om/max(g, 1e-9), np.degrees(g*dt)), q) if g > 1e-7 else q; q = qnorm(q)
        out[m] = out[0].copy() if loop else q
        for k in range(n): d = qmul(out[k], qinv(aim[k])); d = d if d[3] > 0 else -d; f = np.linalg.norm(d[:3]); g = np.degrees(2*np.arctan2(f, d[3])); out[k] = qmul(aa(d[:3]/f, most*np.tanh(g/most)), aim[k]) if f > 1e-6 else out[k]
        L[:, i] = qmul(qinv(D[:, j]), np.array(out)); return s.tidy(L), h
    def put(s, name, clip, loop=False, hit=0., speed=0.): s.clips[name] = (clip, loop, hit, speed); return clip
    # ---------------------------------------------------------------- is it right?
    def skin(s, L, h, pick=None):
        """points of the figure in one frame"""
        D, P = s.world(np.asarray(L)[None], np.asarray(h)[None]); R = q2m(D[0]); T = P[0]-np.einsum('bij,bj->bi', R, s.J); pick = np.arange(len(s.V)) if pick is None else pick; o = np.zeros((len(pick), 3)); m = np.zeros((len(pick), 3)); real = np.asarray(s.rec['par']); up = np.arange(len(real)); k = up >= NB
        while k.any(): up[k] = real[up[k]]; k = up >= NB
        for a in range(4): b = up[s.bi[pick, a]]; w = s.bw[pick, a, None]; o += w*(np.einsum('nij,nj->ni', R[b], s.V[pick])+T[b]); m += w*np.einsum('nij,nj->ni', R[b], s.N[pick])
        return o, m/np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-9)
    quiet = False
    def told(s, name=None, say=print):
        """for every other frame of a clip: how deep each part goes into the ground, how near the arms come to the cap (below 0: through it), torn triangles (an edge over 6 cm and over 2.5 times its length at rest: tools/dev/stretch.mjs), and whether the soles stay where they stand"""
        if s.quiet: return
        if name is None: return [s.told(k, say) for k in s.clips]
        from scipy.spatial import cKDTree
        (L, h), loop, hit, speed = s.clips[name]; f = s.first; cap = 17 in s.own; G = [np.isin(f, g) for g in ((16, 20, 15, 19), (0, 1, 2, 3), (7, 8, 9, 11, 12, 13), (4, 5), (17,) if cap else ())]; arm = np.nonzero(np.isin(f, (8, 9, 12, 13)))[0][::3]; roof = np.nonzero(f == 17)[0]; low, near = [], []; torn = [(0, 0., '')]*3; slip = []; old = None
        for k in range(0, len(L), 1 if speed or len(L) < 50 else 2):
            q, n = s.skin(L[k], h[k]); low.append([q[g, 1].min() if g.any() else 9 for g in G])
            if cap: d, j = cKDTree(q[roof]).query(q[arm]); m = d < .30; near.append(((q[arm]-q[roof][j])*n[roof][j]).sum(1)[m].min() if m.any() else .30)
            for l, I in enumerate(s.lods):
                bad = np.zeros(len(I), bool); far = 0.
                for a, b in ((0, 1), (1, 2), (2, 0)): e = np.linalg.norm(q[I[:, a]]-q[I[:, b]], axis=1); w = (e > .06) & (e > 2.5*np.linalg.norm(s.V[I[:, a]]-s.V[I[:, b]], axis=1)); bad |= w; far = max(far, e[w].max() if w.any() else 0)
                if bad.sum() > torn[l][0]: u = np.unique(f[I[bad]].ravel(), return_counts=True); torn[l] = (int(bad.sum()), round(k/FPS, 2), '+'.join(s.names[i] for i in u[0][np.argsort(-u[1])[:3]]))
            if speed:
                y = q[:, 1]
                if old is not None: on = G[0] & (y < .012) & (old[:, 1] < .012); slip += list((q[on, 2]-old[on, 2])*FPS+speed)
                old = q
        low = np.array(low); t = f'{name}: {len(L)} frames, {(len(L)-1)/FPS:.2f} s; lowest, cm: feet {low[:, 0].min()*100:.1f}, trunk {low[:, 1].min()*100:.1f}, arms {low[:, 2].min()*100:.1f}, head {low[:, 3].min()*100:.1f}'+(f', cap {low[:, 4].min()*100:.1f}; arm to cap at least {min(near)*100:.1f}' if cap else '')+f'; torn near/middle/far {" ".join(f"{a} at {b} ({c})" if a else "0" for a, b, c in torn)}'
        if speed: x = abs(np.array(slip)); t += f'; soles on the ground slip {x.mean():.2f} m a second in the middle, nine tenths below {np.percentile(x, 90):.2f} (he goes {speed:.2f}); a foot is down in {len(slip)} moments'
        say(t); return low
