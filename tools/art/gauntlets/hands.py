"""The giant hands of his powers, third version: cut like a statue out of one block. Every bone, pad and sinew is a block with flat faces (the hull of a few points), so planes stay planes and edges stay edges when the hand gets small.   python hands.py [--quick] [--pack] [--only open|fist]
1 = from the wrist to the tip of the middle finger. Open: wrist in the origin, fingers +Y, palm +Z, thumb +X, arm down to about -.45. Fist: its middle in the origin, knuckles +Z, back of the hand +Y, thumb +X (across below), arm to about z = -1"""
import sys, time, pickle; import place; from shapes import *; from fast import surface; from scipy.spatial import ConvexHull
def rot(ax, a): k = unit(A(*ax)); c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); return np.eye(3)*c+(1-c)*np.outer(k, k)+s*A([0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0])
class Block:
    """the hull of some points: the distance is measured to its planes; outside a ball round it nothing is worked out"""
    def __init__(s, pts, grow=0.):
        p = np.array(pts, float); e = np.unique(ConvexHull(p).equations.round(7), axis=0); s.n, s.d = e[:, :3], e[:, 3]-grow; s.c = p.mean(0); s.r = np.linalg.norm(p-s.c, axis=1).max()
    def __call__(s, P, best, soft=0.):
        far = np.linalg.norm(P-s.c, axis=1)-s.r; k = far < np.maximum(best, .0)+.05; out = np.maximum(far, .05); out[k] = (P[k]@s.n.T+s.d).max(1); return melt(best, out, soft) if soft else np.minimum(best, out)
class Hand:
    def __init__(s, seed, far=False): s.g = np.random.default_rng(seed); s.b = []; s.cuts = []; s.far = far; s.soft = 0.
    def add(s, pts, grow=0.): b = Block(pts, grow); b.soft = s.soft; s.b.append(b); return s
    def bone(s, a, b, up, w0, w1, t0, t1, belly=1.05, chip=.05, tip=1.):
        """a finger bone: six-sided, flat on its back, fuller in the middle, every corner a little off. up looks out of the back of the hand"""
        a, b, up = A(*a), A(*b), A(*up); d = unit(b-a); up = unit(up-d*(up@d)); x = np.cross(d, up); L = np.linalg.norm(b-a); p = []
        for q, w, t, k in ((0., w0, t0, .90), (.20, w0+(w1-w0)*.2, t0+(t1-t0)*.2, belly), (.82, w0+(w1-w0)*.82, t0+(t1-t0)*.82, 1.), (1., w1, t1, .86*tip)):
            for cx, cz in ((.62, 1.), (1., .18), (.66, -.95), (-.66, -.95), (-1., .18), (-.62, 1.)): j = 1+s.g.uniform(-chip, chip, 2); p.append(a+d*L*(q+s.g.uniform(-.02, .02)*(0 < q < 1))+x*w*k*cx*j[0]+up*t*k*cz*j[1])
        return s.add(p)
    def lump(s, c, r, R=None, n=22, chip=.06, flat=None):
        """a cut lump: a ball of some points, pulled long. flat: (direction, share) cuts it off there"""
        i = np.arange(n)+.5; y = 1-2*i/n; q = np.sqrt(1-y*y); a = i*2.399963+s.g.uniform(0, 6); p = np.stack([np.cos(a)*q, y, np.sin(a)*q], 1)*(1+s.g.uniform(-chip, chip, (n, 1)))*A(*r); return s.add((p@(np.eye(3) if R is None else R).T)+A(*c))
    def plate(s, c, n, along, l, w, t, turn=0., sides=6, taper=.8):
        """a broken slab lying on the hand: middle, the way it faces, the way it points, half length, half width, thickness"""
        n = unit(A(*n)); d = A(*along); d = unit(d-n*(d@n)); x = np.cross(d, n); c_, s_ = np.cos(np.radians(turn)), np.sin(np.radians(turn)); d, x = d*c_+x*s_, x*c_-d*s_; a = (np.arange(sides)+.5)/sides*2*np.pi+s.g.uniform(-.22, .22, sides); o = [(np.cos(q)*l*s.g.uniform(.86, 1.12), np.sin(q)*w*s.g.uniform(.86, 1.12)*(1 if np.cos(q) < 0 else taper)) for q in a]
        return s.add([A(*c)+d*u*k+x*v*k+n*h for u, v in o for h, k in ((t, .90), (-t*1.6, 1.))])
    def __call__(s, P):
        d = np.full(len(P), 9.)
        for b in sorted(s.b, key=lambda b: (-b.soft, -b.r)): d = b(P, d, b.soft)
        for kind in s.cuts: d = np.maximum(d, np.min([(P-A(*at))@unit(A(*n)) for at, n in kind], 0))          # each: planes of which the least counts, so the break has teeth
        return d
# ---------------------------------------------------------------- open: fingers apart, a little bent, the palm hollow
def chain(k, lean, L, bend, side=(0, 0, 1)):
    d = rot((0, 0, 1), lean)@A(0, 1, 0); ax = unit(np.cross(d, A(*side))); p = [A(*k)]; up = []; a = 0
    for l, b in zip(L, bend): a += b; e = rot(ax, a)@d; up.append(np.cross(ax, e)); p.append(p[-1]+e*l)
    return p, up          # up looks out of the back (-Z)
OPEN = [((.186, .470, -.012), -13.5, (.232, .142, .116), (9, 13, 10), (.080, .072, .064, .052)), ((.062, .497, -.018), -4., (.252, .158, .122), (7, 13, 11), (.084, .076, .067, .054)), ((-.066, .484, -.014), 6., (.234, .148, .118), (9, 15, 12), (.080, .072, .064, .052)), ((-.182, .436, -.002), 18., (.182, .114, .100), (13, 17, 13), (.069, .062, .055, .045))]
def openhand(far=False):
    h = Hand(4, far); h.soft = .030; arm = [(-.150, -.060, -.066), (.150, -.060, -.066), (.162, -.060, .020), (.092, -.060, .082), (-.092, -.060, .082), (-.162, -.060, .020)]
    h.add([(-.128, .000, -.074), (.128, .000, -.074), (.166, .010, .010), (-.166, .010, .010), (.110, .000, .066), (-.110, .000, .066), (.262, .400, -.052), (.150, .492, -.074), (-.020, .505, -.078), (-.170, .455, -.062), (-.250, .380, -.030), (.262, .400, .030), (-.250, .370, .030), (.165, .470, .046), (-.160, .440, .046)])          # the middle of the hand
    h.soft = .012; h.add(arm+[(x*1.06, .060, z*.96) for x, _, z in arm]+[(x*1.02, -.20, z*1.05) for x, _, z in arm]); h.add([(x*1.02, -.17, z*1.05) for x, _, z in arm]+[(x*1.24, -.62, z*1.22) for x, _, z in arm])          # wrist and arm
    h.soft = .040; h.lump((.122, .206, .036), (.112, .206, .092), rot((0, 0, 1), -27), 30); h.lump((-.158, .200, .026), (.098, .208, .080), rot((0, 0, 1), 6), 28)          # the balls of the thumb and of the little finger
    for x, y, r in ((.192, .418, .062), (.064, .444, .060), (-.066, .432, .058), (-.186, .388, .054)): h.lump((x, y, .034), (r*1.24, r*1.05, r*.84), None, 18)          # the pads below the fingers
    h.soft = .006
    for i, (k, lean, L, b, w) in enumerate(OPEN):
        p, up = chain(k, lean, L, b)
        for j in range(3): e = p[j+1]-p[j]; h.bone(p[j]-e*(.16 if j == 0 else .015), p[j+1]+e*(.02 if j < 2 else 0), up[j], w[j], w[j+1], w[j]*.88, w[j+1]*(.88 if j < 2 else .80), 1.05, .045, 1. if j < 2 else .82)
        if far: continue
        for j in (1, 2): h.lump(p[j]+up[j]*w[j]*.30, (w[j]*1.02, w[j]*.52, w[j]*.70), np.stack([np.cross(unit(p[j+1]-p[j-1]), up[j]), unit(p[j+1]-p[j-1]), up[j]], 1), 14, .05)          # the joints
        kn = p[0]+up[0]*w[0]*.42; h.lump(kn, (w[0]*.98, w[0]*1.02, w[0]*.74), np.stack([np.cross(unit(p[1]-p[0]), up[0]), unit(p[1]-p[0]), up[0]], 1), 18, .05)          # the knuckle
        q = A((.058, .018, -.022, -.060)[i], .040, -.050); d = p[0]+A(0, 0, -.052)-q; x = unit(np.cross(d, A(0, 0, -1))); h.add([q+x*.020, q-x*.020, q+A(0, 0, -.020), q+d+x*w[0]*.50, q+d-x*w[0]*.50, q+d*.97+x*w[0]*.26+A(0, 0, -.030), q+d*.97-x*w[0]*.26+A(0, 0, -.030), q+A(0, 0, .04), q+d+A(0, 0, .04)])          # its sinew, running to the wrist
    T = [A(.106, .078, .020), A(.318, .276, .066), A(.468, .392, .100), A(.580, .500, .130)]; o = unit(A(.40, -.46, -.80))          # the thumb, o looks out of its back
    h.soft = .020; h.bone(T[0], T[1], o, .108, .094, .092, .080, 1.04); h.soft = .006; h.bone(T[1]-(T[2]-T[1])*.03, T[2], o, .092, .082, .078, .070); h.bone(T[2]-(T[3]-T[2])*.03, T[3], o, .084, .066, .070, .052, 1.06, .045, .82)
    for j, r in () if far else ((1, .090), (2, .080)): e = unit(T[j+1]-T[j-1]); h.lump(T[j]+o*r*.34, (r*1.0, r*.62, r*.70), np.stack([np.cross(e, o), e, o], 1), 14, .05)
    h.soft = 0.
    if not far: h.plate((-.020, -.215, -.088), (0, -.05, -1), (0, 1, 0), .150, .128, .020, 6, 6, .74); h.plate((.030, -.395, -.094), (.05, -.10, -1), (0, 1, 0), .150, .140, .022, -9, 6, .8); h.plate((-.170, .210, -.052), (-.30, -.04, -1), (.20, 1, 0), .118, .052, .014, 4, 5, .8); h.plate((.020, -.300, .088), (0, -.06, 1), (0, 1, 0), .170, .096, .018, -5, 6, .8)
    h.cuts = [[((0, -.40, 0), (-.75, -1, .10)), ((.0, -.435, 0), (.95, -1, -.2)), ((.10, -.52, 0), (.1, -1, .5))]]; return h
# ---------------------------------------------------------------- the fist
KN = [((.186, .096, .100), .073), ((.062, .118, .122), .077), ((-.066, .106, .110), .073), ((-.184, .070, .074), .064)]
def fist(far=False):
    h = Hand(9, far); h.soft = .020; arm = [(-.150, .066, 0), (.150, .066, 0), (.166, -.010, 0), (.100, -.100, 0), (-.100, -.100, 0), (-.166, -.010, 0)]; ring = lambda k, z, dy=0.: [(x*k, y*k+dy, z) for x, y, _ in arm]
    h.add([(-.128, .072, -.420), (.128, .072, -.420), (.160, -.010, -.400), (-.160, -.010, -.400), (.262, .040, .070), (.150, .146, .060), (-.010, .162, .080), (-.160, .128, .050), (-.246, .050, .040), (.255, -.070, .040), (-.235, -.080, .020), (.110, -.110, -.380), (-.110, -.110, -.380), (.200, -.150, -.02), (-.180, -.150, -.02)])          # the back and the body of the hand
    h.soft = .012; h.add(ring(1.03, -.500)+ring(1.0, -.360)+ring(1.02, -.640)); h.add(ring(1.02, -.610)+ring(1.26, -1.14)); h.soft = .035; h.lump((.158, -.078, -.215), (.110, .100, .200), rot((0, 1, 0), 14), 28); h.lump((-.182, -.050, -.170), (.084, .112, .190), None, 26); h.soft = .004
    for i, (k, w) in enumerate(KN):
        k = A(*k); s = (1., 1.07, 1., .80)[i]; sp = (i-1.5)*-.012; q1 = k+A(sp, -.232*s, .052*s); q2 = q1+A(sp*.4, -.018, -.150*s); q3 = q2+A(0, .100*s, -.012)
        h.bone(k+A(0, .020, -.010), q1+A(0, -.016, 0), (0, .20, 1), w*.98, w*.92, w*.98, w*.88, 1.04, .05); h.bone(q1+A(0, .004, .030), q2, (0, -1, .10), w*.92, w*.84, w*.84, w*.76, 1.04, .05); h.bone(q2, q3, (0, 0, -1), w*.82, w*.70, w*.70, w*.60)
        if far: continue
        h.lump(k+A(0, .016, .006), (w*1.02, w*.84, w*.92), None, 18, .05); h.lump(q1+A(0, -.004, .012), (w*.98, w*.74, w*.80), None, 16, .05)
        q = A((.062, .020, -.022, -.062)[i], .052, -.385); d = k+A(0, .052, -.010)-q; x = unit(np.cross(d, A(0, 1, 0))); h.add([q+x*.020, q-x*.020, q+A(0, .022, 0), q+d+x*w*.50, q+d-x*w*.50, q+d*.96+x*w*.26+A(0, .032, 0), q+d*.96-x*w*.26+A(0, .032, 0), q-A(0, .05, 0), q+d-A(0, .05, 0)])          # the sinews stand out of the back of a closed hand
    T = [A(.150, -.055, -.300), A(.290, -.128, -.085), A(.212, -.222, .072), A(.030, -.246, .110)]; h.soft = .012; h.bone(T[0], T[1], (.78, -.42, -.10), .104, .092, .092, .082); h.soft = .006; h.bone(T[1]-(T[2]-T[1])*.04, T[2], (.72, -.60, .36), .090, .083, .080, .074); h.bone(T[2]-(T[3]-T[2])*.05, T[3], (.10, -.88, .46), .085, .068, .072, .056, 1.05, .045, .84)
    if not far: h.lump(T[1]+A(.030, -.012, .006), (.082, .078, .086), None, 16); h.lump(T[2]+A(.024, -.026, .018), (.078, .074, .078), None, 16)
    h.soft = 0.
    if not far: h.plate((-.012, .084, -.610), (0, 1, -.04), (0, 0, 1), .150, .126, .020, 5, 6, .76); h.plate((.030, .098, -.800), (.05, 1, -.10), (0, 0, 1), .150, .140, .022, -8, 6, .8); h.plate((-.176, .098, -.160), (-.42, 1, 0), (-.18, 0, 1), .120, .050, .014, 4, 5, .8); h.plate((.0, -.112, -.700), (0, -1, -.06), (0, 0, 1), .170, .096, .018, -4, 6, .8); h.plate((-.250, -.020, -.120), (-1, .1, 0), (0, 0, 1), .110, .062, .014, 6, 5, .8)
    h.cuts = [[((0, 0, -.90), (-.75, .1, -1)), ((0, 0, -.94), (.95, -.2, -1)), ((.10, 0, -1.03), (.1, .5, -1))]]; return h
def mesh(which, c, far=False): h = openhand(far) if which == 'open' else fist(far); lo, hi = ((-.44, -.66, -.26), (.70, 1.06, .44)) if which == 'open' else ((-.44, -.44, -1.18), (.48, .34, .36)); return largest(*surface(h, lo, hi, c, reach=.012))
if __name__ == '__main__':
    from see_clay import show; from pack_hands import pack; from PIL import Image; t = time.time(); c = .0085 if '--quick' in sys.argv else .0046; H = {}; VW = dict(open=((.0, .12), (.75, .15), (3.14, .12), (-2.3, .25)), fist=((.30, .20), (.95, .25), (3.0, .60), (-.75, -.35)))
    for w in ('open', 'fist'): H[w+'_far'] = mesh(w, max(c, .007), True); H[w] = mesh(w, c); V, F = H[w]; print(w, len(V), len(F), round(time.time()-t, 1), 's', V.min(0).round(3), V.max(0).round(3), flush=True)
    pickle.dump(H, open('hands.pkl', 'wb')); ims = []
    for w in ('open', 'fist'): show(*H[w], f'h3_{w}.jpg', views=VW[w], size=520, ao=True); ims.append(Image.open(f'h3_{w}.jpg'))
    if '--pack' in sys.argv:
        K = pack(H, './hands.bin.gz'); pickle.dump(K, open('packed3.pkl', 'wb'))
        for w in ('open', 'fist'):
            for k in (0, 1): P, Nn, o, e, I = K[w][k]; col = np.clip(.36*(.45+.55*o)+.13*e, .04, .9)[:, None]*np.ones(3); show(P, I, f'tmp3_{w}{k}.jpg', col=col, N=Nn, views=VW[w], size=520, ao=False); ims.append(Image.open(f'tmp3_{w}{k}.jpg'))
    w, h = ims[0].size; o = Image.new('RGB', (w, h*len(ims))); [o.paste(im, (0, i*h)) for i, im in enumerate(ims)]; o.save('h3.jpg', quality=88); print('pictures', round(time.time()-t, 1))
