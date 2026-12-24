"""Solenne, the demon queen: pale blue skin, horned black hair, black and gold plate, crimson cloth, bat wings and throwing daggers."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from figure import *
from far import far
from skimage.measure import marching_cubes
# ==== her hands, modelled as solid shapes that melt into each other: black leather with golden plates and claws. The sculpt has a webbed palm and thin claws that will not close round anything.
# Millimetres, in the hand's own frame: x from the wrist towards the fingers, y up (the back of the hand), z towards the thumb. The same for left and right, the right one is mirrored at the end
a3 = lambda *q: np.array(q, np.float32); lin = np.linspace
def smin(a, b, k): h = np.maximum(k-np.abs(a-b), 0)/k; return np.minimum(a, b)-h*h*k*.25
def smax(a, b, k): return -smin(-a, -b, k)
def cone(P, a, b, ra, rb):
    """a rounded limb from a to b, ra thick at one end and rb at the other"""
    ab = b-a; q = P-a; t = np.clip(q@ab/(ab@ab), 0, 1); return np.linalg.norm(q-t[:, None]*ab, axis=1)-(ra+(rb-ra)*t)
def ball(P, c, r): return np.linalg.norm(P-c, axis=1)-r
def smooth(pts, n=6):
    """a round outline through corner points"""
    p = np.asarray(pts, float); a, b, c, d = np.roll(p, 1, 0), p, np.roll(p, -1, 0), np.roll(p, -2, 0); t = (np.arange(n)/n)[:, None, None]; return (.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)).transpose(1, 0, 2).reshape(-1, 2).astype(np.float32)
def poly(x, z, p):
    """distance to the outline of a flat shape, negative inside"""
    d = np.full(len(x), 1e9, np.float32); s = np.ones(len(x), np.float32)
    for i in range(len(p)): a, b = p[i], p[i-1]; e = b-a; wx, wz = x-a[0], z-a[1]; t = np.clip((wx*e[0]+wz*e[1])/max(1e-9, e@e), 0, 1); d = np.minimum(d, (wx-e[0]*t)**2+(wz-e[1]*t)**2); c1, c2, c3 = z >= a[1], z < b[1], e[0]*wz > e[1]*wx; s[(c1 & c2 & c3) | (~c1 & ~c2 & ~c3)] *= -1
    return s*np.sqrt(d)
def flex(f, side=0.):
    """the way a bone points that is bent down by f degrees and leans side degrees towards the thumb"""
    f, s = math.radians(f), math.radians(side); return a3(math.cos(f)*math.cos(s), -math.sin(f), math.cos(f)*math.sin(s))
def yaw(deg): c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); return a3((c, 0, -s), (0, 1, 0), (s, 0, c))          # turns the hand at the wrist, towards the thumb
# index, middle, ring, little: knuckle, the three bones' lengths, thickness at knuckle, middle joint, end joint and tip. The thumb: base, knuckle, joint, start of its end, tip
BASE = a3((86, 2, 25), (90, 4, 8.3), (86, 2.5, -8.4), (77.5, -1.5, -24)); LEN = a3((43, 26, 21), (47, 30, 22), (44, 28, 22), (35, 20.5, 19.5)); FAT = a3((9.8, 8.4, 7.2, 5.3), (10.0, 8.5, 7.3, 5.4), (9.6, 8.2, 7.0, 5.2), (8.7, 7.3, 6.3, 4.7)); THUMB = (12.0, 11.0, 9.6, 8.6, 6.2)
ROOT = a3((10, 1.5, 12.5), (10, 3, 4.5), (10, 2.5, -4), (10, .5, -12.5)); LEAN, MID = .27, 7.          # the ring stands a little aslant: x = its place + LEAN*y. MID: the height of its middle
PLATE = smooth([(19, -11), (17.5, .5), (19, 12), (34, 21.5), (52, 28), (66, 28.5), (73, 19), (79.5, 7), (72.5, -4.5), (68, -16), (57, -26), (43, -24.5), (29, -19)]); BOSS = smooth([(22.5, -4), (22.5, 5), (36, 9), (52, 8.5), (71, 5.5), (52, -5), (36, -8)])          # the golden plate and the leaf on it
def back(J, i): e = unit(J[i+1]-J[i]); s = unit(np.cross(J[1]-J[0], J[3]-J[1])+a3(0, 0, -1e-4)); return unit(np.cross(e, s if s[2] < 0 else -s))          # the way the back of one finger bone faces
def chain(m, ln, dirs): return np.cumsum([m]+[l*d for l, d in zip(ln, dirs)], 0)
class Rim:
    """the outline of the golden ring at the end of a bracer, from its own points: the radius all round, without the bumps"""
    def __init__(s, u, at, wide=(-6, 0)):
        k = u[:, 0]-LEAN*u[:, 1]-at; q = u[(k > wide[0]) & (k < wide[1])]; y, z = q[:, 1]-MID, q[:, 2]; th, r = np.arctan2(y, z), np.hypot(y, z); n = 72; c = (np.arange(n)+.5)/n*2*np.pi-np.pi; r = np.array([np.percentile(r[np.abs((th-t+np.pi) % (2*np.pi)-np.pi) < .14], 80) for t in c]); s.at = at; s.c = [(r*np.exp(-1j*m*c)).mean()*(1 if m == 0 else 2)*(1, 1, 1, .9, .7)[m] for m in range(5)]
    def __call__(s, y, z): th = np.arctan2(y-MID, z); return np.hypot(y-MID, z)-sum((c*np.exp(1j*m*th)).real for m, c in enumerate(s.c)).astype(np.float32)          # how far a place lies outside the outline
class Pose:
    """J: the joints of the four fingers. thumb: its base, knuckle, joint and tip. pad: where its soft side faces. turn: degrees the hand is turned at the wrist towards the thumb"""
    rim = None; grip = None
    def __init__(s, J, thumb, pad, claw=8., turn=0., base=BASE): s.J, s.thumb, s.claw, s.turn, s.base = [np.asarray(j, np.float32) for j in J], np.asarray(thumb, np.float32), claw, turn, np.asarray(base, np.float32); q = a3(*pad); s.pad1, s.pad = [unit(q-e*(q@e)) for e in (unit(s.thumb[2]-s.thumb[1]), unit(s.thumb[3]-s.thumb[2]))]
def finger(P, J, r, bk, k=3.):
    """one finger: its bones, a knuckle on each bent joint and soft pads on the inside"""
    d = None; n = len(J)-1
    for i in range(n): c = cone(P, J[i], J[i+1], r[i], r[i+1]); d = c if d is None else smin(d, c, k)
    for i in range(1, n): a, b = unit(J[i]-J[i-1]), unit(J[i+1]-J[i]); d = smin(d, ball(P, J[i]+(a-b)*r[i]*.20, r[i]*.99), k)
    for i in range(min(2, n)): d = smin(d, ball(P, J[i]*.42+J[i+1]*.58-bk[i]*r[i+1]*.16, r[i]*.42+r[i+1]*.58), 4.)
    return d
def palm(P, p):
    d = None
    for i in range(4): c = cone(P, ROOT[i], p.base[i]-a3(2, 0, 0), (16.5, 17., 17., 15.5)[i], FAT[i, 0]+.5); d = c if d is None else smin(d, c, 9)
    for i in range(4): d = smin(d, ball(P, p.base[i]+a3(-9, -7.0, 0), (8.0, 8., 7.8, 7.2)[i]), 8)          # the pads under the fingers
    return smin(d, cone(P, a3(17, -8, -13), a3(62, -7.5, -24.5), 12.5, 9.5), 9)
def solids(P0, p, soft=False):
    """how far each place is from the leather and from the gold. soft: without the small lips, rims and edges. The mesh is made from that, so its few triangles go into the shape; the small things are painted"""
    P = P0@yaw(p.turn) if p.turn else P0; x, y, z = P.T; z0 = P0[:, 2]; e_ = 3. if soft else 1.; hand = palm(P, p); T, r = p.thumb, THUMB; off, sl = p.rim(P0[:, 1], P0[:, 2]), P0[:, 0]-LEAN*P0[:, 1]-p.rim.at; arm = smax(off+3.2, np.abs(sl+1.)-4.5, 3.)          # the leather that fills the ring
    body = smin(smin(hand, arm, 13), smin(cone(P, T[0], T[1], 14., r[1]+.8), cone(P, a3(17, -7, 12), T[0]*.4+T[1]*.6, 12.5, 10.5), 6), 9); body = smin(body, cone(P, a3(60, -3, 20), T[0]*.25+T[1]*.75, 8., 7.), 9)
    if p.grip is not None:          # the fist is solid inside, and the gaps between its fingers are not deep, so no triangle is spent where nobody can look
        g = a3(*p.grip); q = np.minimum(cone(P0, g+a3(-2, -18, -30), g+a3(-2, -8.5, 15), 13.5, 13.5), cone(P0, g+a3(9, -21.5, -30), g+a3(9, -14, 14), 7.5, 7.5)); body = smin(body, smax(q, np.maximum(-19-z0, z0-34), 2.), 3.)
        for i in range(3): m = [(p.J[i][j]+p.J[i+1][j])/2 for j in range(4)]; m[3] = (m[2]+m[3])/2; body = smin(body, np.minimum.reduce([cone(P, m[j], m[j+1], 4., 4. if j < 2 else 3.) for j in range(3)]), 2.)
    leather, gold = body, np.minimum(np.hypot(off+1.6, sl)-3.5, smax(np.abs(off+2.9+1.1*np.maximum(-sl, 0))-1.3, np.abs(sl+3.)-3.5, 1.))          # palm, wrist, the ball of the thumb and the web beside it; a clean rim for the ring
    def tube(f, a, b, t0, t1, up):
        """a golden tube round one bone, with a raised lip at both ends"""
        d = b-a; L = np.linalg.norm(d); t = (P-a)@(d/L); q = smax((f if soft else np.abs(f))-up, np.maximum(t0*L-t, t-t1*L), e_)
        if not soft: q = smin(q, smax(np.abs(f)-up-.7, np.minimum(np.abs(t-t0*L-1.3), np.abs(t-t1*L+1.3))-1.3, .8), .8)
        return np.where(np.linalg.norm(P-(a+b)/2, axis=1) < L*.95, q, 99.)
    def claw(a, b, ra, rb, long, t0, n, hook=27., m=7):
        """a golden cap that runs out into a short claw, bent towards the soft side n"""
        d = unit(b-a); L = np.linalg.norm(b-a); c = a+d*L*t0; full = L*(1-t0)+long; w = r0 = ra+(rb-ra)*t0+1.2; q = None
        for i in range(m): t = (i+1)/m; h = math.radians(hook)*t**1.5; e = c+unit(d*math.cos(h)+n*math.sin(h))*full/m; w1 = r0*(1-t**1.5)**.85+.45; s = cone(P, c, e, w, w1); q = s if q is None else smin(q, s, 2.); c, w = e, w1
        t = (P-a)@d; q = smax(q, t0*L-t, e_)
        if soft: return q
        s = np.linalg.norm((P-a)-t[:, None]*d, axis=1); return smin(q, np.hypot(s-r0+.4, t-t0*L-1.1)-1.5, 1.)
    for i in range(4):
        J, k = p.J[i], FAT[i]; bk = [back(J, j) for j in range(3)]; f = finger(P, np.stack([J[0], J[1], J[2], J[2]*.5+J[3]*.5]), np.r_[k[:3], (k[2]+k[3])/2], bk); leather = np.minimum(leather, smin(smin(body, cone(P, J[0], J[0]*.6+J[1]*.4, k[0], k[0]*.6+k[1]*.4), 7.), f, 1.)); gold = np.minimum(gold, claw(J[2], J[3], k[2], k[3], p.claw*(1, 1, 1, .85)[i], (.10, .10, .16, .16)[i], -bk[2]))
        if i < 2: gold = np.minimum(gold, tube(f, J[1], J[2], (.18, .38)[i], .93, 1.4))
    f = finger(P, np.stack([T[1], T[2], T[2]*.5+T[3]*.5]), (r[1], r[2], (r[3]+r[4])/2), [-p.pad1, -p.pad]); leather = smin(leather, smin(smin(body, cone(P, T[1], T[1]*.65+T[2]*.35, r[1], r[1]*.65+r[2]*.35), 8.), f, 1.), .8); gold = np.minimum(gold, tube(f, T[1], T[2], .40, .94, 1.5)); gold = np.minimum(gold, claw(T[2], T[3], r[3], r[4], p.claw, .10, p.pad))
    top = -(y+4.); out = poly(x, z, PLATE); on = lambda up, k: smax(hand-up, -1.6-hand, k)
    if soft: return leather, np.minimum(gold, smax(smax(on(1.7, 1.), out, 4.), top, 1.))
    field = smax(smax(on(2.0, .8), out, 1.), top, 1.); rim = smax(np.hypot(out+1.7, (hand-2.0)*.9)-1.9, top, 1.); s = poly(x, z, BOSS); leaf = smax(smax(on(3.2+2.2*np.clip(1+s/6., 0, 1), .8), s, 1.5), top, 1.); return leather, np.minimum(gold, smin(smin(field, rim, 1.), leaf, .8))          # the plate on the back of the hand: curved gold with a raised rim, and a leaf along its middle
def many(f, P, n=400000): return np.concatenate([f(P[i:i+n]) for i in range(0, len(P), n)], -1)
def blur(T, q, n):
    """lets a value per point run into its neighbours"""
    a, b = T.T.ravel(), np.roll(T, -1, 1).T.ravel(); d = np.bincount(a, minlength=len(q))
    for _ in range(n): q = .5*q+.5*np.bincount(a, q[b], len(q))/d
    return q
def calm(P, p): return smin(*solids(P, p, True), 2.)
def facing(V, p, h=1.8): f = lambda d: many(lambda q: calm(q, p), (V+a3(*d)*h).astype(np.float32)); return unit(np.stack([f(d)-f([-i for i in d]) for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1))], 1))          # which way the surface looks, without its small bumps
def build(p, cell=.8, lo=(-26, -92, -54), hi=(192, 50, 62)):
    """the calm surface of leather and gold together: points, faces, and how far each point is from the finer leather and gold. First coarse, then fine where the surface is"""
    lo = np.array(lo, np.float32); C = 5; m = np.ceil((np.array(hi)-lo)/cell).astype(int)//C+2; both = lambda P: calm(P, p); G = np.stack(np.meshgrid(*[lo[i]+np.arange(m[i])*cell*C for i in range(3)], indexing='ij'), -1).reshape(-1, 3).astype(np.float32); c = many(both, G).reshape(m); one = np.ones((C, C, C), np.float32); vol = np.kron(c, one); idx = np.argwhere(np.kron(np.abs(c) < cell*C*1.9, one > 0)); at = lo-cell*(C-1)/2; vol[tuple(idx.T)] = many(both, at+idx.astype(np.float32)*cell)
    V, T, _, _ = marching_cubes(vol, 0.); V = (at+V*cell).astype(np.float32); le, go = many(lambda P: np.stack(solids(P, p)), V); a = V[T]; T = T if np.einsum('ij,ij->i', a[:, 0], np.cross(a[:, 1], a[:, 2])).sum() > 0 else T[:, ::-1]; return V, T.astype(int), le, go
def left(turn=0.): return Pose([chain(BASE[i], LEN[i], [flex(f, sd) for f in q]) for i, (q, sd) in enumerate((((10, 24, 33), 5), ((18, 41, 55), 1), ((24, 53, 71), -4), ((25, 53, 70), -9.5)))], [(21, -8, 19), (54, -21, 38), (82, -31, 43), (107, -37, 41)], (0, -.55, -.83), turn=turn)          # relaxed: each finger a little more bent than the one before, the thumb beside them
def right(grip=(77.5, -13., 16.5), turn=9., bends=((64, 158, 221), (70, 166, 226), (71, 168, 228), (70, 164, 221))):
    """a fist round the dagger. grip: where the dagger's own middle sits. The bends are how far each bone points away from straight, so that every finger just encloses the handle and its end comes back to the palm"""
    R = yaw(turn); base = BASE.copy(); base[2] += a3(0, -1.5, 0); base[3] += a3(0, -5., 0); B = base@R.T; p = Pose([chain(B[i], LEN[i], [flex(f) for f in bends[i]])@R for i in range(4)], [(20, -11, 16), (48, -30, 29.5), (65.5, -57, 27), (88, -60, 8)], (0, 1, 0), claw=5., turn=turn, base=base); p.grip = grip; return p          # the hand turns a little towards the thumb, so that the knuckles run along the handle
LEATHER, GOLD, LIGHT, DARK = a3(.128, .117, .114), a3(.58, .435, .22), a3(.92, .70, .455), a3(.205, .133, .064); LEATHERY, METAL, BLEND = .40, .32, (3, 30)          # colours; roughness of leather and gold; where the wrist bends, in millimetres from the ring
def paint(V, p, le, go, T):
    """colour, roughness and metal by hand: lighter on the knuckles and along the back of each finger, darker in the folds and between the fingers, lines in the palm, and gold with a bright and a dark side"""
    n = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]); N0 = unit(np.stack([sum(np.bincount(T[:, c], n[:, i], len(V)) for c in range(3)) for i in range(3)], 1)).astype(np.float32); R = yaw(p.turn); P, N = V@R, N0@R; x, y, z = P.T; hi, lo = np.zeros(len(P)), np.zeros(len(P)); Q, r = p.thumb, THUMB; bump = lambda c, s: np.exp(-((P-c)**2).sum(1)/(2*s*s)); near = np.full(len(P), 1e9); up = N[:, 1].copy(); tip, way = np.zeros(len(P), bool), np.zeros(len(P))
    for J, k, bk in [(p.J[i], FAT[i], [back(p.J[i], j) for j in range(3)]) for i in range(4)]+[(Q[1:], r[1:], [-p.pad1, -p.pad])]:
        for j in range(len(J)-1):
            a, b = J[j], J[j+1]; L = np.linalg.norm(b-a); d = (b-a)/L; t = (P-a)@d; s = np.linalg.norm(P-a-t[:, None]*d, axis=1); on = step(s, k[j]+4, k[j]+1)*step(t, -3, 3)*step(t, L+3, L-3); f = N@bk[j]; hi = np.maximum(hi, on*step(f, .45, 1.)*.36); hi = np.maximum(hi, on*step(-f, .35, 1.)*.16*np.exp(-((t-L*.5)/(L*.34))**2)); q = np.linalg.norm(P-a-np.clip(t, 0, L+12*(j == len(J)-2))[:, None]*d, axis=1); m = q < near; up = np.where(m, f, up); tip = np.where(m, j == len(J)-2, tip); way = np.where(m, np.degrees(np.arctan2(np.abs(N@np.cross(d, bk[j])), f+.6*np.maximum(N@d, 0))), way); near = np.minimum(q, near)          # its back, and the soft pad inside
            if j: hi = np.maximum(hi, .80*bump(a+bk[j]*k[j]*.75+bk[j-1]*k[j]*.35, 4.4)*(N@unit(bk[j]+bk[j-1]) > 0)); lo = np.maximum(lo, step(s, k[j]+5, k[j]+2)*np.exp(-(t/1.3)**2)*step(-f, -.1, .6)*.75)          # the knuckle, and the crease on its inner side
    for i in range(4): hi = np.maximum(hi, .80*bump(p.base[i]+a3(0, FAT[i, 0], 0), 6.)); hi = np.maximum(hi, .20*bump(p.base[i]+a3(-10, -15, 0), 7.5))
    for c, s, k in ((a3(36, -24, 22), 13, .26), (a3(34, -20, -20), 14, .22)): hi = np.maximum(hi, k*bump(c, s))
    for q in ([(62, 34), (58, 18), (46, 8), (30, 3), (15, 2)], [(64, 30), (60, 12), (52, -6), (46, -26)], [(76, 14), (70, 2), (67, -14), (68, -32)]):          # the lines of the palm
        d = np.full(len(P), 1e9)
        for a, b in zip(q[:-1], q[1:]): e = v3(b[0]-a[0], b[1]-a[1]); t = np.clip(((x-a[0])*e[0]+(z-a[1])*e[1])/(e@e), 0, 1); d = np.minimum(d, np.hypot(x-a[0]-t*e[0], z-a[1]-t*e[1]))
        lo = np.maximum(lo, step(-N[:, 1], .25, .65)*np.exp(-(d/1.5)**2)*.6)
    shut = sum(np.clip(1-many(lambda q: np.minimum(*solids(q, p)), V+N0*h)/h, 0, 1)*w for h, w in ((2.5, .30), (6., .40), (12., .30)))          # how closed in a place is, from the shape itself: the gaps between the fingers
    rise = -np.minimum(le, go); cell = np.median(np.linalg.norm(V[T[:3000, 0]]-V[T[:3000, 1]], axis=1)); rise = np.clip((blur(T, rise, 1)-blur(T, rise, int(np.clip((2.4/cell)**2*1.6, 4, 60))))/.45, -1.2, 1.2)          # the lips, rims and edges that the mesh does not have: light on top, dark beside them
    L = LEATHER*(1+1.9*hi[:, None])*(1-.6*np.clip(-rise, 0, 1))[:, None]*(1-.72*lo[:, None])*(1-.80*step(shut, .05, .50))[:, None]
    out, leaf, hand = poly(x, z, PLATE), poly(x, z, BOSS), palm(P, p); plate = (hand < 8)*(y > 2)*(out < 1.5); field = (plate*step(out, -3.0, -4.6)*step(leaf, -.6, 1.0))[:, None]; up = np.where(plate > 0, .16+.72*np.exp(-((out+1.5)/1.0)**2), up); up = np.where(plate*(leaf < .1) > 0, .45-.55*np.sign(z-2)*step(np.abs(z-2), 0, 1.6), up)
    v = np.interp(up, [-1, -.72, -.45, -.12, .18, .42, .62, .74, .86, 1.], [-.60, .12, -.45, -.95, -.40, .02, .85, 1., .45, .08]); v = np.where(tip, np.interp(way, [0, 8, 15, 38, 58, 85, 115, 145, 180], [1., .85, -.05, .45, .10, -.65, -.95, -.35, .05]), v); v = np.where(plate > .5, np.interp(up, [0, .3, .6, 1], [-.35, .12, .75, 1.]), v); v = np.clip(v+np.where(rise > 0, .75, 1.)*rise, -1, 1)[:, None]; g = np.where(v > 0, GOLD+(LIGHT-GOLD)*v, GOLD+(DARK-GOLD)*-v)*(1-field)+(DARK*.95+(GOLD*.95-DARK*.95)*(.85*np.exp(-((x-45+.55*z)/9.5)**2)+.45*np.exp(-((x-71+.55*z)/4.)**2))[:, None])*field; g = g*(1-.55*step(shut, .10, .80))[:, None]          # polished metal: a bright streak, a dark band beside it, and light from below. The claws have a keel along the back
    k = step(le-go, -.6, .6); return np.clip(L*(1-k[:, None])+g*k[:, None], 0, 1), np.maximum(LEATHERY*(1-k)+METAL*k, np.maximum(step(shut, .08, .35), .8*lo)), k          # nothing shines deep between the fingers
# ==== the figure
F = Figure('solenne', 1.80, 'f'); b = F.body('body.glb', skull=.925, tris=7450); b.views(F.lib); F.fit()
# ---- crimson cloth: one panel in front, a split cape behind. What is left of it under the belt stays put
h, sa, v = b.hsv(); x, y, z = b.S.T; belt = F.R['pelvis'][1]; red = ((h < .045) | (h > .93)) & (sa > .42); gold = (h > .05) & (h < .15) & (sa > .3)
front = (np.abs(x) < .083) & (z > .040) & (y < belt-.02); cape = b.grow(red & (z < -.05) & (y < belt-.05), (red | gold | (v < .22)) & (z < -.02) & (y < belt-.03) & ((np.abs(x) > .20) | (z < -.115)))
F.pose(); fr = F.sheet(b, front, thick=.009, tris=520, name='tabard', up=.055); cp = F.sheet(b, cape, thick=.009, tris=1500, name='cape', smooth=1.4, axis='back', centre=(0, .02), up=.05); b.drop(front | cape | (red & (y > belt-.17) & (y < belt+.005) & (np.abs(x) < .15) & (np.abs(z) > .03)))
for p in (fr, cp): p.P = F.move(p.S, np.eye(len(BONES), dtype=np.float32)[[IDX['pelvis']]*len(p.S)]); p.W = np.zeros((len(p.S), len(BONES)), np.float32); p.W[:, IDX['pelvis']] = 1
py = F.D['pelvis'][1]; r1 = F.chain('tab', [(0, py-.03, .066), (0, py-.24, .072), (0, py-.44, .072), (0, py-.63, .070)], 'pelvis', stiff=.50, drag=.12, grav=.9, rad=.012); F.hang(fr, np.ones(len(fr.P)), [r1])
runs = [F.chain(n, [(sx*.10, py-.03, -.15), (sx*.17, py-.24, -.19), (sx*.215, py-.45, -.20), (sx*.25, py-.66, -.20)], 'pelvis', stiff=.46, drag=.12, grav=.9, rad=.006) for n, sx in (('capeL', 1), ('capeR', -1))]; F.hang(cp, np.ones(len(cp.P)), runs)
# ---- hair falling down the back. The back plate of her belt is as dark as the hair: below the shoulder blades only what hangs clear of her back counts, and nothing below the tip, or the plate is torn up with the hair
x, y, z = b.P.T; h, sa, v = b.hsv(); dark = v < .42; tip = F.D['neck_01'][1]-.50; hair = b.grow(dark & (z < -.17) & (y < F.D['neck_01'][1]-.05) & (np.abs(x) < .16) & (y > tip), dark & (z < -.10-.065*(1-step(y, 1.25, 1.45))) & (np.abs(x) < .19) & (y > tip)); m = b.soften(hair, 6)*step(y, F.D['Head'][1]+.03, F.D['neck_01'][1]-.02); ny = F.D['neck_01'][1]
hi = step(y, ny-.03, ny+.05)[:, None]; E = np.eye(b.W.shape[1], dtype=np.float32); b.W = b.W*(1-hair[:, None])+hair[:, None]*(E[IDX['Head']]*hi+E[IDX['spine_03']]*(1-hi)); F.hang(b, m, [F.chain('hair', [(0, ny+.03, -.17), (0, ny-.16, -.215), (0, ny-.36, -.235), (0, ny-.56, -.215)], 'Head', stiff=.30, drag=.06, grav=1., rad=.05, kind=2)])
# ---- the finely sculpted head
if os.path.exists(f'{F.lib}/head.glb'): hd = F.head('head.glb'); eyes = (hd.hsv()[1] > .55) & (hd.hsv()[0] > .09) & (hd.hsv()[0] < .17) & (hd.P[:, 2] > .03) & (hd.P[:, 1] > F.D['Head'][1]+.04) & (np.abs(hd.P[:, 0]) < .06); hd.glow = hd.soften(eyes, 1)*.10
# ---- wings, folded and opened by the game
W2 = f'{F.lib}/wing_2.png'; mk = cv2.imread(f'{F.lib}/m_wing_2.png', 0); hh, ww = mk.shape; cv2.fillPoly(mk, [np.int32([[0, .80*hh], [.27*ww, .775*hh], [.36*ww, .79*hh], [.50*ww, .99*hh], [0, hh]])], 0); cv2.imwrite(f'{F.lib}/m_wing.png', mk); sy = F.D['spine_03'][1]
ribs = lambda im: (im.max(2) < .26).astype(np.float32); root = v3(.055, sy+.02, -.125)
for sd, sg in (('L', 1), ('R', -1)):
    p = F.flat('wing'+sd, W2, f'{F.lib}/m_wing.png', root=(.315, .775), scale=1.02, shape=lambda u, vv: .03+.16*np.clip(u/.6, 0, 2)**1.4+.05*np.clip(-u/.2, 0, 1)-.035*np.sin(np.clip(vv/.7, 0, 1)*3.1), tris=1000, texel=.62, ribs=ribs, mirror=sg < 0)
    p.P = p.S+root*[sg, 1, 1]; a = F.bone('wing'+sd+'0', 'spine_03', root*[sg, 1, 1]); c = F.chain('wing'+sd+'x', [root*[sg, 1, 1]+v3(sg*.16, .42, -.06), root*[sg, 1, 1]+v3(sg*.42, .36, -.12), root*[sg, 1, 1]+v3(sg*.68, .28, -.22)], a, stiff=.80, drag=.16, grav=.10, rad=.02, kind=2)
    names = BONES+[q[0] for q in F.bones]; p.W = np.zeros((len(p.P), len(names)), np.float32); p.W[:, names.index(a)] = 1; u = np.abs(p.P[:, 0]-root[0]*sg); F.hang(p, step(u, .14, .30), [c], root=.6)
# ---- her hands: the old ones go, with all that lies beyond the golden ring
def hand(sd, p, at, tris):
    sg = 1 if sd == 'l' else -1; J = F.D['hand_'+sd]; u = (b.P-J)*[sg, 1, 1]*1000; near = u[:, 0] > -60; p.rim = Rim(u[near], at); b.drop(near & (u[:, 0]-LEAN*u[:, 1] > at+.5)); b.W[:, IDX['lowerarm_'+sd]] += b.W[:, IDX['hand_'+sd]]; b.W[:, IDX['hand_'+sd]] = 0          # the ring and the bracer stay stiff
    V, T, le, go = build(p, 1.1 if QUICK else .6); c, ro, m = paint(V, p, le, go, T); N = facing(V, p)*[sg, 1, 1]; sl = V[:, 0]-LEAN*V[:, 1]-at; deep = (p.rim(V[:, 1], V[:, 2])+2.9+1.1*np.maximum(-sl, 0) < 0) & (sl < -3.2); k = step(V[:, 0]-LEAN*V[:, 1]-at, *BLEND); P = V/1000*[sg, 1, 1]+J; T = T if sg > 0 else T[:, ::-1]; W = np.zeros((len(V), len(BONES)), np.float32); W[:, IDX['hand_'+sd]], W[:, IDX['lowerarm_'+sd]] = k, 1-k
    strip = np.zeros((8, 64, 3), np.float32); strip[..., 2] = lin(0, 1, 64); strip[..., 1] = lin(0, 1, 8)[:, None]; C = np.stack([(m[T]*63+.5)/64, 1-(ro[T]*7+.5)/8], -1)          # a small picture to look roughness and metal up in: rougher downwards, more metal to the right
    q = Part('hand_'+sd, tris=tris, texel=2.9, spec=1.2, data=dict(S=P, P=P.copy(), F=T, C=C, col=c, rou=ro, met=m, W=W, base=np.full((8, 8, 3), .5, np.float32), mr=strip, tint=np.c_[c, np.ones(len(c))].astype(np.float32))); q.N = N; q.drop(deep); lab, n = q.pieces(); q.drop(lab != n.argmax()); N = q.N; q.normals = lambda V, rounds=2: N; F.parts.append(q); say(q.name, len(q.P), 'points', len(q.F), 'faces'); return J          # what lies inside the bracer or closed up in the fist goes; and it is lit as the calm shape is, whatever triangles are left
hand('l', left(), 1., 900); fist = right(); gp = hand('r', fist, 4., 900)+v3(*fist.grip)*[-.001, .001, .001]
# ---- the dagger in her fist
F.bone('weapon', 'hand_r', gp); L = .42
if os.path.exists(f'{F.lib}/dagger.glb'): d = F.add('dagger', 'dagger.glb', 760, texel=1.7, bone='weapon', scale=L, turn_=[[1, 0, 0], [0, 0, -1], [0, 1, 0]], at=gp, centre=(.5, .20, .5)); d.views(F.lib, prefix='d_')
far(F.finish(meta=dict(solid=1, eye=1.665, weapon='knife', throw=1, lift=(8, 12), grip=gp.tolist(), tip=(gp+[0, 0, L*.78]).tolist())))
