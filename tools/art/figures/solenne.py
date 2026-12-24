"""Solenne, the demon queen: pale blue skin, horned black hair, black and gold plate, crimson cloth, bat wings and throwing daggers."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import figure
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
# ==== what she sees of herself when she looks down. None of the four pictures shows what faces up, so the sculpt's own blurry colours stood there. Shoulder plates, spikes, collar, bracers and the top of her breastplate are painted here by hand, in the gold and black of the front picture
SHADES = [0, .10, .25, .50, .75, .90, 1.]; GOLDS = a3((.285, .189, .084), (.380, .271, .136), (.455, .334, .179), (.541, .411, .230), (.641, .516, .309), (.833, .727, .504), (.959, .900, .718)); BLACKS = a3((.024, .019, .022), (.037, .028, .032), (.069, .060, .062), (.105, .094, .091), (.150, .138, .134), (.208, .195, .194), (.32, .305, .30))          # measured in the front picture, well inside golden and black places, from the darkest to the lightest
SUN = unit(v3(0, .75, .66)); LITBY = .87          # where the painted light comes from; how much of a colour the pictures decide elsewhere
ramp = lambda v, C: np.stack([np.interp(v, SHADES, C[:, i]) for i in range(3)], -1)
def gold(n, more=0.):
    """gold for a place that faces n. The light from above is blue and would turn pale gold green, so what faces up is painted warmer"""
    u = .14+.86*np.clip(n[:, 1], 0, 1); v = np.clip(np.interp(n@SUN, [-1, -.35, .15, .50, .72, .86, .95, 1.], [.22, .08, .20, .38, .50, .64, .86, .97])+more, 0, 1)*(1-.10*u); return ramp(v, GOLDS)*(1-u[:, None]*np.stack([0*v, .06+.15*v*v, .15+.30*v], 1))
def black(n, near=9., more=0.): return ramp(np.clip(np.interp(n@SUN, [-1, 0, .5, .8, .93, 1.], [.05, .12, .24, .40, .66, .82])*(1-.62*np.exp(-np.maximum(near, 0)/2.4))+more, 0, 1), BLACKS)          # near: millimetres to the next golden edge, which throws a little shadow
def curve(p, n=14):
    """a smooth line through points; a third number is its width there"""
    p = np.asarray(p, float); q = np.concatenate([2*p[:1]-p[1:2], p, 2*p[-1:]-p[-2:-1]]); a, b, c, d = q[:-3], q[1:-2], q[2:-1], q[3:]; t = (np.arange(n)/n)[:, None, None]; r = (.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)).transpose(1, 0, 2).reshape(-1, p.shape[1]); return np.concatenate([r, p[-1:]])
def inset(p, a): t = np.gradient(p, axis=0); return p+unit(np.stack([-t[:, 1], t[:, 0]], 1))*a          # moves a line sideways
class Sheet:
    """a flat drawing in millimetres, a quarter of one per dot: every shape is a raised piece of gold, rounded off towards its border. The lower half mirrors the upper one"""
    def __init__(s, x0, x1, top, k=4): s.x0, s.top, s.k = x0, top, k; n = (int(2*top*k)+1, int((x1-x0)*k)+1); s.h = np.zeros(n, np.float32); s.d = np.full(n, -99., np.float32)
    def dots(s, p): return np.int32(np.round(np.stack([(p[:, 0]-s.x0)*s.k, (s.top-p[:, 1])*s.k], 1)*16))
    def inside(s, *lines, w=None):
        """distance to the border of a shape in millimetres, more than 0 inside. w: the lines are strokes that wide, otherwise their inside counts"""
        m = np.zeros(s.h.shape, np.uint8)
        for p in lines:
            if w is None: cv2.fillPoly(m, [s.dots(p)], 1, cv2.LINE_8, 4); continue
            L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p[:, :2], axis=0), axis=1))]; u = np.arange(0, L[-1]+.2, .2); p = np.stack([np.interp(u, L, p[:, i]) for i in range(p.shape[1])], 1); r = p[:, 2] if p.shape[1] > 2 else np.full(len(p), w)
            for (x, y), e in zip(s.dots(p), r): cv2.circle(m, (int(x), int(y)), max(1, int(round(e*s.k*8))), 1, -1, cv2.LINE_8, 4)
        m = np.maximum(m, m[::-1]); return ((cv2.distanceTransform(m, cv2.DIST_L2, 5)-cv2.distanceTransform(1-m, cv2.DIST_L2, 5))/s.k).astype(np.float32)
    def lay(s, d, r, high): t = np.clip(1-d/r, 0, 1); s.h = np.maximum(s.h, np.where(d > 0, np.sqrt(np.maximum(1-t*t, 0))*high, 0)); s.d = np.maximum(s.d, d); return s          # high: how far it stands up, r: how wide its rounded border is
    def cut(s, p, w=2.6, deep=1.1): d = s.inside(p, w=.3); s.h = s.h-deep*np.exp(-(np.minimum(d, 0)/(w*.5))**2)*(s.d > 0); return s          # a groove
    def ready(s): blur = lambda im, r: cv2.GaussianBlur(im, (0, 0), r*s.k); gy, gx = np.gradient(blur(s.h, .55), 1/s.k); s.n = unit(np.stack([-gx, gy, np.ones_like(gx)], -1)); s.e = blur(s.d, .5); return s
    def at(s, im, x, y): u, v = ((x-s.x0)*s.k).astype(np.float32), ((s.top-y)*s.k).astype(np.float32); return np.concatenate([cv2.remap(im, u[i:i+30000, None], v[i:i+30000, None], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).reshape(-1, *im.shape[2:]) for i in range(0, len(u), 30000)]) if len(u) else np.zeros((0,)+im.shape[2:], np.float32)
def leaf(x0, x1, w, belly=.38): t = np.linspace(0, 1, 24); h = w*np.sin(np.pi*t**(math.log(.5)/math.log(belly)))**.9; x = x0+(x1-x0)*t; return np.concatenate([np.stack([x, h], 1), np.stack([x, -h], 1)[::-1]])
# a shoulder plate rolled out flat: to the right along the arm, upwards around it, 0 on the crest. Its outline, the inner border of its rim, and the lines on it, after the front picture
RIM = curve([(78, 0), (78, 60), (84, 100), (93, 122), (104, 134), (118, 141), (136, 145), (155, 143), (162, 134), (166, 126), (180, 119), (200, 116), (215, 113), (229, 100), (240, 85), (250, 66), (258, 43), (264, 21), (270, 8), (280, 0)]); FIELD = curve([(113, 0), (112, 40), (110, 80), (112, 104), (118, 122), (132, 129), (146, 127), (152, 117), (160, 101), (172, 90), (186, 86), (202, 85), (216, 81), (229, 69), (240, 49), (247, 26), (249, 0)])
VEE, CURL, SCROLL = curve([(140, 112, 7), (149, 98, 9), (160, 80, 10.5), (173, 61, 11.5), (187, 41, 12), (201, 21, 12.5), (215, 0, 12.5)]), curve([(166, 71, 6), (177, 60, 7), (189, 54, 7), (201, 54, 6.8), (210, 60, 6.4), (212, 69, 6), (206, 76, 5.6), (197, 75, 5.4), (194, 68, 5.4), (199, 64, 6.4)]), curve([(126, 4, 4), (125, 20, 5), (128, 38, 6), (137, 53, 6.4), (150, 57, 6.4), (161, 50, 6.2), (163, 38, 6), (155, 29, 5.8), (144, 31, 5.6), (141, 40, 5.6), (148, 45, 6.6)])
CUFF = curve([(200, 0), (200, 90), (226, 100), (236, 116), (246, 124), (258, 128.5), (271, 130), (281, 127), (286, 112), (291, 80), (298, 45), (303, 15), (305, 0)]); CUFFIN = curve([(232, 102), (243, 112), (256, 116), (265, 113), (270, 102), (275, 78), (281, 45), (286, 15), (287.5, 0)])          # the smaller plate under it
SPIKES = [[(84.1, 1439, 119.7, 3), (81.3, 1448.8, 105.9, 6), (78.3, 1456.8, 91, 9), (75, 1465, 79, 12), (73.5, 1474, 71, 12.5), (69, 1482, 61, 9.5), (66.3, 1485, 50, 8), (64, 1486.5, 43.4, 8.5), (60.3, 1491.7, 33.6, 10), (56, 1497, 24, 12), (53, 1502, 12, 12), (51.5, 1509, 4, 11)], [(-95.8, 1436.7, 124.8, 3), (-93, 1445.9, 110.8, 6), (-90.6, 1454.4, 95.6, 9), (-88, 1465, 81.5, 12), (-87, 1474, 74, 12.5), (-82.6, 1482, 61, 9.5), (-81, 1484.4, 54, 8), (-79.5, 1485, 48.9, 8), (-76.7, 1489.5, 37.5, 10), (-71, 1495, 26, 12), (-69, 1501, 13, 12), (-66, 1508.7, 4.4, 11)], [(18.3, 1456.4, 58.6, 3), (17.7, 1467.5, 46, 6), (16.5, 1479.7, 33.5, 9), (15.4, 1490, 23, 11), (16, 1499, 15.5, 10), (13.4, 1508.6, 5.8, 8)], [(-34.5, 1455.1, 59.6, 3), (-32.7, 1466.6, 46.9, 6), (-30.5, 1478.5, 34.2, 9), (-29.2, 1489.5, 24.6, 11), (-29.6, 1498.2, 16.4, 10), (-24.6, 1506, 6.6, 8)]]          # the middle of each spike on her chest from its tip to its root, and how thick it is there; millimetres
STRUTS = [[(58, 1488, 29, 8), (47, 1470.4, 33.7, 7), (41.6, 1460.4, 38.1, 6.5), (36.9, 1457, 41.2, 5.5), (31, 1452, 44, 4.5), (27.8, 1449.6, 44.2, 3.5)], [(-70, 1487, 30, 8), (-60.8, 1466.1, 35, 7), (-57.8, 1460.9, 36.9, 6.5), (-54, 1457.5, 40.5, 5.5), (-48, 1452.5, 42.7, 4.5), (-43.6, 1449.9, 42.4, 3.5)]]          # the thin arm that holds each long one
def along(P, lines):
    """how far each place lies outside the nearest of these limbs, in millimetres, less than 0 inside"""
    d = np.full(len(P), 99.); q = P*1000
    for l in lines:
        l = np.asarray(l, float)
        for a, c in zip(l[:-1], l[1:]): e = c[:3]-a[:3]; t = np.clip((q-a[:3])@e/(e@e), 0, 1); d = np.minimum(d, np.linalg.norm(q-a[:3]-t[:, None]*e, axis=1)-(a[3]+(c[3]-a[3])*t))
    return d
def drawn():
    """both drawings, and how far each place lies inside the outline of its plate"""
    p = Sheet(70, 290, 150); p.lay(p.inside(np.concatenate([RIM, FIELD[::-1]])), 9., 3.4); [p.lay(p.inside(q, w=1), q[:, 2].max()/2, h) for q, h in ((VEE, 3.), (CURL, 2.4), (SCROLL, 2.2))]; [p.lay(p.inside(q), r, h) for q, r, h in ((leaf(131, 197, 9.5), 9.5, 3.4), (leaf(224, 244, 6., .42), 6., 2.2))]; [p.lay(p.inside(v3(*q)[None].repeat(2, 0)+[[0, 0], [.5, 0]], w=w), w/2, h) for q, w, h in (((126, 0), 17., 4.), ((126, 115), 24., 6.))]; p.cut(inset(FIELD, 5.4)); p.all = p.inside(RIM)
    c = Sheet(196, 312, 140); c.lay(c.inside(np.concatenate([CUFF[28:], CUFFIN[::-1]])), 7., 3.2); c.cut(inset(CUFFIN, 4.6), 2.4, 1.); c.all = c.inside(CUFF); return p.ready(), c.ready()
LEATHERN = [(482, 2), (489, 22), (500, 41), (503, 45), (508, 45), (514, 41.5), (524, 38), (536, 36), (546, 37.5), (556, 40.5), (566, 44), (575, 50), (590, 50), (601, 47.5), (591, 38), (580, 29), (570, 22.5), (562, 16.5), (556, 7), (562, -4), (571, -10), (579, -15), (587, -23.5), (595.5, -33.5), (604, -45), (598, -49), (576, -46), (562, -39), (545, -36.5), (528, -37.5), (516, -41), (508, -45.5), (503, -39), (490, -19)]; WRIST = [(575, 7), (580, 14), (590, 23.5), (602, 33), (611, 42), (621, 49.5), (633, 52.5), (638.5, 43), (642, 26), (645.5, 9), (643, -10), (641, -25), (637, -43), (634, -48.5), (623.5, -44.7), (613.5, -37.4), (606, -28), (597.5, -16.8), (588, -6.8), (578.7, .4)]          # on a bracer rolled out the same way: the leather between its plates, and the middle of the plate at the wrist
class Around:
    """places around an arm: x outwards along it, s around it from the top towards the front, r how far out, all in millimetres. shift: her right plate sits a little further out than the left one"""
    def __init__(s, P, sg, y, z, rr, shift=0.): v, w = P[:, 1]-y, P[:, 2]-z; t = np.arctan2(w, v); s.sg, s.x, s.s, s.r = sg, P[:, 0]*sg*1000-shift, t*rr, np.hypot(v, w)*1000; s.close = s.r < np.where(np.abs(s.s) < 70, 140, 116); s.out, s.way = np.stack([0*t, np.cos(t), np.sin(t)], 1), np.stack([0*t, -np.sin(t), np.cos(t)], 1)
    def bend(s, N, n, k=.85): return unit(N+n[:, :1]*k*v3(s.sg, 0, 0)+n[:, 1:2]*k*s.way)          # the drawn relief on top of the real shape
def topmost(C, x0, x1, s1, mm=1.5):
    """how far out the outermost surface lies around an arm"""
    m = (C.x > x0) & (C.x < x1) & (np.abs(C.s) < s1) & C.close; g = np.zeros((int(2*s1/mm)+1, int((x1-x0)/mm)+1), np.float32); np.maximum.at(g, (((C.s[m]+s1)/mm).astype(int), ((C.x[m]-x0)/mm).astype(int)), C.r[m].astype(np.float32)); e = np.ones((3, 3), np.uint8); g = cv2.morphologyEx(cv2.morphologyEx(g, cv2.MORPH_CLOSE, e), cv2.MORPH_OPEN, e); return lambda q: grab(g, ((q.x-x0)/mm-.5).astype(np.float32), ((q.s+s1)/mm-.5).astype(np.float32))
def tone(c, q, lit):
    """the light and shade that figure.py puts on every colour, once more: what is painted here goes in before it, so that new and old paint meet without a border"""
    m, ao, oc, rd, ny, h = q['met'], q['ao'], q['occ'], q['ridge'], q['N'][:, 1:2], q['h']; mid = np.float32([.3, .59, .11]); c = np.clip(c, 0, 1)**.95*1.10+.018; sh = np.clip(.42*ao+.58*oc, 0, 1)**.85; k = 1-.74*(1-.45*lit)*(1-sh); c = c*(np.float32([.56, .52, .74])*(1-k)+k); up = .5+.5*ny; c = c*(.879+.22*up)*(1+np.float32([.05, 0, -.07])*up*.8)*(1-.20*step(h, .55, 0.)); e, f = np.clip(rd, 0, 1), np.clip(-rd, 0, 1); c = c*(1-f*.42)*(1+e*(1-m)*.13)+e*(1-m)*.010
    c = c+e*m*.286*(np.maximum(c, c.max(1, keepdims=True)*np.float32([1., .80, .42]))*1.12+.03-c); g = (c@mid)[:, None]; c = np.clip(g+(c-g)*1.08, 0, 1)*(1-.14*m); return c*(1-.30*step(c.max(1, keepdims=True), .50, 1.))
def golden(c):
    """how much gold is in a colour, 0 to 1. Its lights are nearly white, brighter than leather ever gets"""
    c = np.asarray(c, np.float32); r, g, v = np.moveaxis(c, -1, 0); l = c@np.float32([.3, .59, .11]); y = np.clip((g/np.maximum(r, 1e-3)-.42)/.2, 0, 1); return np.maximum.reduce([np.clip((r-v-.02)/.20, 0, 1)*y, np.clip((r-v-.015)/.06, 0, 1)*np.clip((l-.55)/.15, 0, 1)*y, np.clip((l-.80)/.08, 0, 1)*(r >= v)])
def inked(p, k=4, mm=1.63):
    """the golden lines of a picture, found again as rows of round dots along their middle: where each dot sits in the picture and how big it is in millimetres; and the leather between the lines, as if there were none"""
    im = np.clip(cv2.resize(p['img'], None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC), 0, 1); m = np.uint8(golden(cv2.GaussianBlur(im, (0, 0), k*.45)) > .5)
    for v, least in ((1, 14), (0, 6)): n, lab, st, _ = cv2.connectedComponentsWithStats(np.uint8(m == v)); m[np.isin(lab, np.nonzero(st[:, 4] < least*k*k)[0]) & (m == v)] = 1-v          # crumbs and pinholes go
    d = cv2.GaussianBlur(cv2.distanceTransform(m, cv2.DIST_L2, 5), (0, 0), 1.2); gy, gx = np.gradient(d); y, x = np.nonzero((m > 0) & (np.hypot(gx, gy) < .80) & (d > 1.6)); t = (x+y) % 2 == 0; y, x = y[t], x[t]; far_ = cv2.resize(cv2.distanceTransform(1-m, cv2.DIST_L2, 5), p['img'].shape[1::-1], interpolation=cv2.INTER_AREA)/k*mm; w = ((far_ > 2.2) & (p['img'].max(2) < .62)).astype(np.float32)+1e-3
    return np.stack([(x+.5)/k-.5, (y+.5)/k-.5, d[y, x]*mm/k], 1), cv2.GaussianBlur(p['img']*w[..., None], (0, 0), 6)/np.maximum(cv2.GaussianBlur(w, (0, 0), 6), 1e-3)[..., None]
def drawn_on(ink, u, v, N, flat, mm=1.63):
    """draws those lines on her real surface with the width they have in the picture, however steeply the picture looks at the place: how far inside gold each place lies, in millimetres, and which way the round line faces there. flat: 1 where the picture itself is kept, so that both fit"""
    e, B = np.full(len(u), -9.), np.array(N); T = cKDTree(ink[:, :2])
    for i in range(0, len(u), 20000):
        o = slice(i, i+20000); _, j = T.query(np.stack([u[o], v[o]], 1), k=56, workers=-1); a = ink[j]; x, y = (u[o][:, None]-a[..., 0])*mm, (a[..., 1]-v[o][:, None])*mm; z = -(N[o, :1]*x+N[o, 1:2]*y)/np.maximum(N[o, 2:], .16)*(1-flat[o][:, None]); L = np.sqrt(x*x+y*y+z*z); t = np.argmax(a[..., 2]-L, 1)[:, None]; g = lambda q: np.take_along_axis(q, t, 1); r, l = g(a[..., 2]), g(L); w = np.minimum(r, 4.); e[o] = np.maximum(r-l, -9)[:, 0]; B[o] = unit(N[o]+.9*np.clip((l-r+w)/w, 0, 1)**1.4*np.concatenate([g(x), g(y), g(z)], 1)/np.maximum(l, .2))
    return e, B
def above(c, q):
    """lays the new paint over the finished picture of her body. c: the colour of every dot of it, q: what the painter knew about that dot"""
    ix = np.nonzero((q['part'] == 0) & (q['P'][:, 1] > .40))[0]; q = {k: v[ix] for k, v in q.items() if k != 'paint'}; P, N = q['P'].astype(float), unit(q['N'].astype(float)); d, j = cKDTree(b.P).query(P, k=4, workers=-1); w = 1/np.maximum(d, 1e-4)**2; w /= w.sum(1, keepdims=True); on = lambda v, w=w: np.einsum('nk,nk...->n...', w, np.asarray(v)[j]); Ns = b.normals(b.S, 1); S, Ns = P+on(b.S-b.P), unit(on(Ns)); names = BONES+[n[0] for n in F.bones]; hair = b.W[:, [i for i, n in enumerate(names[:b.W.shape[1]]) if n == 'Head' or n.startswith('hair')]].sum(1); skin = on(((b.col[:, 2]-b.col[:, 0] > .12) & (b.col[:, 2] > .35)).astype(np.float32)) > .5; free = on(hair) < .5
    col, k = np.zeros((len(P), 3)), np.zeros(len(P)); x, y, z = P.T; ax = np.abs(x)
    def lay(m, rgb, a=1.): m = np.nonzero(m)[0] if np.asarray(m).dtype == bool else m; a = np.broadcast_to(np.asarray(a, float), len(m)); col[m] = col[m]*(1-a[:, None])+rgb*a[:, None]; k[m] = k[m]+(1-k[m])*a
    soft_, calm_ = unit(on(b.normals(b.P, 40))), unit(on(b.normals(b.P, 5)))          # which way her body faces, without its small bumps
    au, rd = on(b.soften(golden(b.col), 1)), q['ridge'][:, 0]          # how much gold the sculpt has there, and whether a place is an edge or a crease
    def stuff(i, k=1., gild=None, more=0.):
        """gold or black leather, whichever the sculpt has there, with a sharp border between the two and light from the real shape. gild: 1 where it must be gold, 0 where it must be leather, less than 0: as in the sculpt"""
        a = step(au[i], .40, .60) if gild is None else np.where(gild < 0, step(au[i], .40, .60), gild); a = np.asarray(a, float)[:, None]; lay(i, black(soft_[i], np.maximum(.5-au[i], 0)*16)*(1-a)+gold(N[i], more+.40*np.clip(rd[i], -.8, 1))*a, k)
    # ---- the top of her breastplate. Four spikes hang in front of it: they stand more than 4 mm off a map of her chest from which everything thin is taken away
    f = b.P[b.F]; f = b.F[(np.abs(f[..., 0]) < .19).all(1) & (f[..., 1] > 1.22).all(1) & (f[..., 1] < 1.62).all(1) & (f[..., 2] > -.02).all(1) & (hair[b.F] < .4).all(1)]; t = type('', (), dict(P=b.P, F=f)); t = mix(b.P, t, *scatter(t, 1500000, 4)); Z = np.full((400, 380), -1., np.float32); px = lambda p: (np.clip((p[:, 0]+.19)*1000, 0, 379).astype(int), np.clip((1.62-p[:, 1])*1000, 0, 399).astype(int)); u, v = px(t); np.maximum.at(Z, (v, u), t[:, 2].astype(np.float32)); disc = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*r+1, 2*r+1)); Z = cv2.morphologyEx(Z, cv2.MORPH_CLOSE, disc(2)); wide = cv2.morphologyEx(Z, cv2.MORPH_OPEN, disc(16)); Z = cv2.morphologyEx(Z, cv2.MORPH_OPEN, disc(10))
    u, v = px(P); off = (z-wide[v, u])*1000; sp = np.maximum(step(along(P, SPIKES), 2.2, -.2), step(along(P, STRUTS), 2.2, -.2)*step((z-Z[v, u])*1000, .4, 2.4))*free
    # ---- collar and the tops of her shoulders, as far as the front picture does not show them, with a round clasp on each strap
    i = np.nonzero((ax < .135) & (y > 1.44) & (y < 1.64) & free & ~skin)[0]; p = [p for p in b.pics if p['name'] == 'front'][0]; _, _, _, cs = b.sees(p, b.place(S[i]), Ns[i], b.zb['front'], 1024); ring = np.hypot(x[i]+.0055, z[i]+.060)*1000; calmer = on(b.soften(golden(b.col), 6))[i]; collar = (ring < 62) & (y[i] > 1.50) | (z[i] > -.030); a = np.where(collar, np.where(ring < 62, step(calmer, .40, .56), step(au[i], .40, .60)), 0.); q_ = np.stack([x[i], z[i]], 1); cl = np.minimum(np.linalg.norm(q_-[.0708, -.0640], axis=1), np.linalg.norm(q_-[-.0803, -.0656], axis=1))*1000; on_ = (cl < 24) & (y[i] > 1.49) & (soft_[i, 1] > .2); a = np.where(on_, np.maximum(a*(cl > 21), step(cl, 18.7, 17.3)), a)
    stuff(i, np.maximum.reduce([step(cs, .45, .25)*np.maximum(step(y[i], 1.524, 1.534), step(z[i], -.02, -.05)), step(y[i], 1.520, 1.532)*step(ax[i], .050, .058), step(z[i], -.018, -.032)*step(y[i], 1.488, 1.50)]), a)
    m = i[on_ & (cl < 18.7)]; r_ = cl[on_ & (cl < 18.7)]; c_ = np.where((x[m] > 0)[:, None], [.0708, -.0640], [-.0803, -.0656]); o_ = unit(np.stack([x[m], 0*x[m], z[m]], 1)-np.stack([c_[:, 0], 0*x[m], c_[:, 1]], 1)); slope = np.interp(r_, [0, 5, 8.6, 9.6, 10.6, 12, 14.5, 17, 18.7], [0, .45, 1.0, .2, -.9, -.25, .15, .7, 1.3]); lay(m, gold(unit(calm_[m]+o_*slope[:, None]), .02-.30*np.exp(-((r_-9.9)/1.0)**2)), step(r_, 18.7, 17.3))
    near = (ax < .150) & (y > 1.22) & (y < 1.545) & free & (z > -.06); i = np.nonzero(near)[0]; u, v, _, cs = b.sees(p, b.place(S[i]), Ns[i], b.zb['front'], 1024); pic, w = b.project(S[i], Ns[i], j[i, 0]); w = (w/(w+.06))[:, None]          # what the pictures decide so far, and how much
    N_ = calm_[i]; calm = np.maximum(cs, soft_[i, 2]); seen = step(calm, .03, .12)*step(off[i], -16, -11)*np.maximum(step(y[i], 1.534, 1.524), step(ax[i], .047, .042)); ink, bare = inked(p); face = np.maximum(step(cs, .55, .80)*seen, step(np.abs(N_[:, 0]), .50, .72)*step(w[:, 0], .3, .8)*step(N_[:, 1], .34, .12)); e, B = drawn_on(ink[(ink[:, 0] > u.min()-4) & (ink[:, 0] < u.max()+4) & (ink[:, 1] > v.min()-4) & (ink[:, 1] < v.max()+4)], u, v, N_, face); e = np.where(seen > .5, e, -9.); g = step(e, -1.4, 1.4)[:, None]; f = (step(cs, .20, .60)*seen)[:, None]; hand = (np.clip(grab(bare, u, v), 0, 1)*f+black(N_, -e)*(1-f))*(1-g)+gold(B)*g; face = face[:, None]
    pic = pic*w+np.clip(grab(p['img'], u, v), 0, 1)*(1-w); warm = np.clip((pic@np.float32([.3, .59, .11])-.45)/.25, 0, 1)*step(golden(pic), .15, .5)*(.15+.85*step(soft_[i, 1], .02, .30)); pic = pic*(1-warm[:, None]*[.02, .25, .52]); lay(i, pic*face+hand*(1-face), step(ax[i], .148, .125)*step(y[i], 1.22, 1.27)*step(z[i], -.06, -.03))          # what faces ahead keeps the picture, what faces up gets the same lines drawn anew: a picture seen so flatly is only a smear
    m = np.nonzero(sp > .3)[0]; lay(m, gold(calm_[m], .05), step(sp[m], .30, .50))
    # ---- shoulder plates, the smaller plates under them, and the bands round her upper arms
    plate, cuff = drawn(); f_, w_ = scatter(b, 3000000, 3, b.P); t = b.P[b.F[f_]]; t = np.einsum('nk,nki->ni', w_, t)[(hair[b.F[f_]] < .3).all(1)]
    for sg in (1, -1):
        mine = np.nonzero((x*sg > .070) & (x*sg < .325) & (y > 1.34) & free)[0]; A = Around(P[mine], sg, 1.470, -.072, 85., 0 if sg > 0 else 5.5); top = topmost(Around(t, sg, 1.470, -.072, 85., A.x[0]*0 if sg > 0 else 5.5), 60, 330, 270.)(A); up = A.r > top-np.where(A.x < 116, 40, np.where(np.abs(A.s) > 92, 14, np.where(A.x > 222, 5, 9))); own = ~skin[mine]; face = (A.out*N[mine]).sum(1); did = np.zeros(len(mine), bool)
        for sh, ok, hid in ((plate, own & up & A.close & (A.r > 60) & (plate.at(plate.all, A.x, A.s) > -.5), step(face, -.05, -.30)), (cuff, own & (A.x > 222) & A.close & (A.r > 40) & (face > -.1) & (cuff.at(cuff.all, A.x, A.s) > -.5), step(top-A.r, 2, 7))): m = ok & ~did; did |= m; e, n = sh.at(sh.e, A.x[m], A.s[m]), sh.at(sh.n, A.x[m], A.s[m]); B = Around(P[mine[m]], sg, 1.470, -.072, 85.); g = step(e, -1.4, 1.4)[:, None]; h_ = hid[m][:, None]; lay(mine[m], (black(calm_[mine[m]], -e)*(1-g)+gold(B.bend(calm_[mine[m]], n), .12*step(A.x[m], 116, 104))*g)*(1-h_)+BLACKS[1]*h_)
        m = ~did & own & (A.x > 199) & (A.x < 243) & (np.abs(A.s) > 96) & (face > .25); bump = lambda at, r: np.exp(-((A.x[m]-at)/r)**2); lay(mine[m], gold(N[mine[m]], .04-.20*bump(220.5, 1.6)+.16*bump(206, 2.2)+.16*bump(235, 2.2)))
    # ---- bracers: the sculpt's own gold and leather, but black between the plates on top, where it had a brown smear, and gold on the strap underneath. The three-cornered plate at the wrist has a darker middle, so that its rim stands out
    for sg in (1, -1):
        A = Around(P, sg, 1.484, -.0757 if sg > 0 else -.0781, 45., 0. if sg > 0 else 1.); i = np.nonzero((A.x > 405) & (A.x < 670) & (y > 1.36))[0]; e, t = A.x[i], A.s[i]; put = lambda p: poly(e.astype(np.float32), t.astype(np.float32), a3(*p)); hole = put(LEATHERN); strap = np.abs(t-1)-np.interp(e, [538, 552, 575, 600, 613], [103, 101, 97, 97, 99]); a = step(au[i], .40, .60); a = np.where(hole < 6, a*step(hole, -1., 1.), a); a = np.where(e > 540, np.maximum(a, step(strap, -1., 1.)), a); a = np.where((e > 612) | ((e > 558) & (put(WRIST) < 0)), 1., a); a = np.where(e < 453, 0, a)
        stuff(i, np.maximum(a, step(e, 412, 452)), a, -.20*step(put(WRIST), 0, -2.5)-.30*step((A.out[i]*N[i]).sum(1), .1, -.3))
    # ---- her knees and the golden border of her boots, where they face up
    i = np.nonzero((y < .95) & (ax < .22) & (z > -.10) & ~skin)[0]; red_ = on(((b.col[:, 0] > .25) & (b.col[:, 1] < .35*b.col[:, 0])).astype(np.float32))[i]; stuff(i, step(calm_[i, 1], .35, .60)*step(red_, .5, .2)*step(y[i], .95, .91))
    m = k > 0; kk = k[m][:, None]; r = {n: v[m] for n, v in q.items()}; c = c.copy(); c[ix[m]] = tone(r['col']*(1-kk)+col[m]*kk, r, r['lit']*(1-kk)+LITBY*kk); return c
# the shoulder plates are the closest thing to her eyes: they get finer paint. The sheet is laid out as if they were half as large again; the shape itself stays
warp0 = figure.warp
def warp1(s, p, tex=False):
    V = warp0(s, p, tex)
    if not tex or p is not b: return V
    x, y, z = b.P.T; ax = np.abs(x); k = step(ax, .035, .075)*step(ax, .42, .34)*step(y, 1.30, 1.37)*.45; far_ = np.interp(ax, [0, .035, .075, .325, .365], [0, .035, .084, .4465, .495])+np.maximum(ax-.365, 0); q = b.P.copy(); q[:, 0] = np.sign(x)*(ax+(far_-ax)*step(y, 1.30, 1.37)); q[:, 1] += (y-1.470)*k; q[:, 2] += (z+.075)*k; return V+(q-b.P)*p.texel
figure.warp = warp1
far(F.finish(light=above, meta=dict(solid=1, eye=1.665, weapon='knife', throw=1, lift=(8, 12), grip=gp.tolist(), tip=(gp+[0, 0, L*.78]).tolist())))
