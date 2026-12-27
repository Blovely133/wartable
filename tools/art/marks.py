"""The big things one steers by, made from numbers alone with the tools of forest.py and in its paint: one on each of the four hills, one at each end of the river, and a mark of its own along each lane.
They stand on closed ground, where nobody walks, and rise above the woods. Which hill it is one sees from far away: a broken round tower, a giant oak, black splinters of rock, a claw of ribs. The river comes in under a broken water bridge and goes out through a fallen gate. Along the upper lane stand poles with a long cloth, along the middle one wheels of stone, along the lower one three trunks tied together; every one in the colours of its half.
    python marks.py        writes assets/fp/marks.json and marks.bin.gz (needs world/forest.pkl for the outlines of the leaves)
    python marks.py -v out.png [names]    only a picture of them
Every mark has a near model and one for everything further off. Metres, y up, the front to +z. SPOTS says where they stand: turned so that nothing between knee and head hangs over ground one walks on (tests/afar.mjs watches it); `tone` is what stone and cloth are coloured like (TONES in js/marks.js)."""
import paths as _P
import sys, math, json, gzip, pickle, numpy as np
import forest as Fo
from forest import Model, hose, limb, edges, hull, leaves, ball, Crown, A3, UP, polar, S, T, unit, bez, OAKBARK, CORDS, SCALES, OAK, ROCK, MASS
CLOTH, BONE = 10, 11          # two more layers for the page (NATURE in js/field.js): both take the long fibres of the grey bark, the one under the colour of its side, the other under old ivory
GRAIN = 4.6          # metres of stone on one picture of it: large, so that a block shows a face and not a heap
def foot(P, y=.9, low=.45): return low+(1-low)*S(P[:, 1], -.1, y)
def lay(P, N, k=.55, y=3.): return S(N[:, 1], .45, .9)*k+S(P[:, 1], y, 0)*.30          # moss: on everything flat, and creeping up from below
def stone(M, P, g, ao=None, moss=lay, scale=(GRAIN, GRAIN), sharp=30, layer=ROCK): P = np.asarray(P, float); return edges(M, P, hull(P)[0], layer, ao or (lambda P, N: foot(P)*(.80+.20*S(N[:, 1], -.6, .4))), moss, scale, (g.random(), g.random()), sharp)
def brick(M, c, x, y, z, size, g, rough=.05, **k):
    """a hewn block round c with its three directions, its corners a little off"""
    s = np.array(size)/2; Q = np.array([(a, b, d) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)], float)*(1+g.uniform(-rough, rough, (8, 3))); return stone(M, c+(Q*s)@np.array([x, y, z]), g, **k)
def rows(n, corners=()):
    """where the joints of a course lie, 0 to 1 along the wall: one list for even courses, one for odd ones, half a block further on. Corners are always joints"""
    if not len(corners): return [np.arange(n+1)/n, (np.arange(n+1)+.5)/n]
    L = [[], []]
    for a, b in zip(corners, corners[1:]): m = max(1, round((b-a)*n)); L[0] += [a+(b-a)*i/m for i in range(m)]; L[1] += [a]+[a+(b-a)*(i+.5)/m for i in range(m)]
    return [np.array(l+[1.]) for l in L]
def courses(M, g, near, place, cuts, ys, stands, deep=.55, thick=.07, gap=.045, holes=(), base=0., back=.16, worn=True):
    """a wall of hewn blocks. place(u, y, o): the point o metres before the wall's face at u (0 to 1 along the wall, which closes there) and y; cuts: see rows(); ys: the heights of the courses; stands(u): how high the wall still stands there; holes: (u, y) where a block is missing. deep: how thick the wall is, seen where nothing lies on it. worn: near by the edges of the blocks run back into the joints; off for what nobody comes close to"""
    P, N, U, I, A, W = [], [], [], [], [], []; put = lambda q, n, uv, ao, w: (P.append(q), N.append(n), U.append((uv[0]/GRAIN, uv[1]/GRAIN)), A.append(ao), W.append(w), len(P)-1)[-1]; done = {}
    flip = np.cross(place(.21, ys[0]+.1, 0)-place(.2, ys[0]+.1, 0), UP)@(place(.2, ys[0]+.1, 1.)-place(.2, ys[0]+.1, 0.)) < 0; quad = lambda q: I.extend([(q[0], q[1], q[2]), (q[0], q[2], q[3])] if not flip else [(q[0], q[2], q[1]), (q[0], q[3], q[2])])
    def over(a, b, r): return sum(max(0, min(b, d+k)-max(a, c+k)) for c, d in done.get(r, ()) for k in (-1, 0, 1))/(b-a)          # how much of a stretch the course r covers
    for r, (y0, y1) in enumerate(zip(ys, ys[1:])):
        for a, b in zip(cuts[r % 2], cuts[r % 2][1:]):
            m = (a+b)/2; y = (y0+y1)/2
            if y > stands(m % 1) or r and over(a, b, r-1) < .45 and not any(y0-(y1-y0) < h < y1 for _, h in holes) or any(a < u+k < b and y0 < h < y1 for u, h in holes for k in (0, 1)): continue          # nothing hangs in the air
            done.setdefault(r, []).append((a, b))
    for r, B in done.items():
        for a, b in B:
            y0, y1 = ys[r], ys[r+1]; o = g.uniform(0, thick); m, y = (a+b)/2, (y0+y1)/2; e = place(b, y, 0)-place(a, y, 0) if abs(b-a) < .9 else UP; s = np.linalg.norm(e); n = unit(np.cross(e, UP)); n = n if (place(m, y, 1)-place(m, y, 0))@n > 0 else -n; t = unit(n+g.normal(0, .07, 3)); off = g.random(2)*GRAIN; k = gap/s*(b-a); dark = base+(1-base)*float(S(y, -.2, 1.4)); w = .30*float(S(y0, 3.2, 0))+.12*g.random(); uv = lambda u, v: ((u-a)/(b-a)*s+off[0], -v+off[1]); c = lambda u: min(max(u, a+1e-4), b-1e-4); at = lambda u, v, o: place(c(u), v, o); f = [(a+k, y0+gap), (b-k, y0+gap), (b-k, y1-gap), (a+k, y1-gap)]; shine = g.uniform(.86, 1.)
            quad([put(at(u, v, o), t, uv(u, v), dark*shine, w) for u, v in f])
            if near and worn:
                h = [(a, y0), (b, y0), (b, y1), (a, y1)]
                for i in range(4): j = (i+1) % 4; mid = unit(n+unit(at((f[i][0]+f[j][0])/2, (f[i][1]+f[j][1])/2, 0)-at(m, y, 0))*.9); quad([put(at(*f[i], o), mid, uv(*f[i]), dark*.8, w), put(at(*h[i], -.05), mid, uv(*h[i]), dark*.22, w*.5), put(at(*h[j], -.05), mid, uv(*h[j]), dark*.22, w*.5), put(at(*f[j], o), mid, uv(*f[j]), dark*.8, w)])
            if over(a, b, r+1) < .97 and deep: quad([put(at(a, y1, o), unit(UP+n*.2), (0, 0), dark, .75), put(at(b, y1, o), unit(UP+n*.2), (s, 0), dark, .75), put(at(b, y1, -deep), UP, (s, deep), dark*.8, .85), put(at(a, y1, -deep), UP, (0, deep), dark*.8, .85)])          # nothing lies on it: its top shows, as deep as the wall is
            for d, u in ((-1, a), (1, b)):          # and where nobody stands beside it, its end
                if not deep or over(u-.004, u+.004, r) > .9: continue
                q = [put(at(u, v, z), unit(e*d), (z+deep, -v), dark*l, w) for v, z, l in ((y0, o, .55), (y1, o, .8), (y1, -deep, .6), (y0, -deep, .4))]; quad(q if d < 0 else q[::-1])
    if P: M.add(P, I, N, U, ROCK, A, W)
    # what one sees through the joints and holes: a dark wall behind them
    c = cuts[0] if near else cuts[0][::2] if len(cuts[0]) > 9 else cuts[0]; c = np.unique(np.r_[c, 1.]); hi = lambda a, b: max(ys[0], min(min(stands(v % 1) for v in np.linspace(a, b, 5))-.5, ys[-1]))
    for a, b in zip(c, c[1:]): h = hi(a, b); Q = [place(a+1e-4, ys[0]-.4, -back), place(b-1e-4, ys[0]-.4, -back), place(b-1e-4, h, -back), place(a+1e-4, h, -back)]; n = unit(np.cross(Q[1]-Q[0], UP)); n = n if (place((a+b)/2, 1, 1)-place((a+b)/2, 1, 0))@n > 0 else -n; M.add(Q, [(0, 1, 2), (0, 2, 3)] if not flip else [(0, 2, 1), (0, 3, 2)], [n]*4, np.array(Q)[:, :2]/GRAIN, ROCK, .13, 0.)
def tower(near, g, C):
    """hill left of the sunny home: a round watchtower nobody has manned for ages. One side still carries its crown, the other has fallen to half its height; green grows out of the breach"""
    M = Model(); r = lambda y: 1.68-.022*min(y, 9)+.16*float(S(y, 1.0, -.2)); ring = lambda k: lambda u, y, o: A3(math.cos(u*T)*(r(y)+k+o), y, math.sin(u*T)*(r(y)+k+o)); far = lambda u, v: abs((u-v+.5) % 1-.5)*2
    top = lambda u: 4.9+7.0*float(S(far(u, .62), .84, .34))+.45*math.sin(u*31)+.3*math.sin(u*57+1); n = 9 if near else 7; ys = np.arange(-2.76 if near else -2.7, 11.5, .72 if near else 1.05); win = [(.27, 3.2), (.60, 7.0), (.92, 3.4)]
    courses(M, g, near, ring(0), rows(n), ys, lambda u: min(top(u), 10.4), holes=win, base=.35)
    inn = lambda u, y, o: A3(math.cos(-u*T)*(r(y)-.56-o), y, math.sin(-u*T)*(r(y)-.56-o)); courses(M, g, False, inn, rows(8 if near else 6), np.arange(3.6, 11., 1.0 if near else 1.6), lambda u: min(top(-u % 1)-.5, 10.1), thick=.03, deep=.0, base=.3, back=.03)
    # the crown: a ring on stone brackets, and three teeth
    crown = [i for i in range(16) if far(i/16, .62) < .50]
    for i in crown:
        a = i*T/16; o, s = polar(a), polar(a+math.pi/2); y = 10.55
        if near: brick(M, o*(r(9)+.20)+UP*(y-.42), s, UP, o, (.32, .66, .66), g)
        brick(M, o*(r(9)+.20)+UP*(y+.14), s, UP, o, (.76, .46, 1.10), g)
        if i % 3 == crown[0] % 3 and i != crown[-1]: brick(M, o*(r(9)+.40)+UP*(y+.86)+s*.1, s, unit(UP+s*g.normal(0, .05)), o, (1.02, 1.10, .56), g)
    for k, (a, y, l) in enumerate(((.02, 5.3, 2.0), (.10, 5.4, 1.4))): d = polar(a*T, 1, .10); hose(M, [polar(a*T, -.6, y-.05), polar(a*T, .5, y), d*l+UP*y], [.13, .13, .10], 6 if near else 4, SCALES, 1, 1.2, ao=[.35, .7, .9])          # beams of a floor that is no longer there
    for i in range(6 if near else 3): a = (.02+.23*(i % 2)-.12*(i//2))*T+.3; brick(M, polar(a, 1.60+.05*(i % 3), .10+.22*(i % 2)), *(lambda q: (unit(np.cross(UP, q)), UP, q))(unit(polar(a+g.normal(0, .5))+UP*g.normal(0, .25))), (g.uniform(.5, .9), g.uniform(.35, .55), g.uniform(.4, .7)), g)
    K = [(polar(.05*T, 1.05, 5.5), (.95, .70, .95)), (polar(.17*T, 1.15, 4.8), (.75, .62, .75)), (polar(.94*T, 1.55, 3.7), (.60, .85, .55)), (polar(.10*T, 1.30, .7), (.60, .85, .58))]; Cr = Crown(K, A3(0, 4., 0), .7); leaves(M, C, Cr, OAK, near, .85 if near else 1.15, 22 if near else 8, g, .82 if near else .98, flat=not near, tile=1.4)
    return M.out(lambda V: 0*V[:, 0]+.12*S(np.hypot(V[:, 0], V[:, 2]), 1.8, 2.6))
def oak(near, g, C):
    """hill below the sunny home: the oldest oak there is"""
    M = Model(); H, fork, R0 = 13.6, 4.7, .80; n = 24 if near else 9; hs = [-.6, -.10, .15, .45, .95, 1.8, 3.2, fork, 6.6, 9.4] if near else [-.6, .1, 1., fork, 9.]; bend = lambda y: A3(.9*(max(y, 0)/H)**1.3+.22*math.sin(y*.8), y, -.5*(max(y, 0)/H)**1.4+.16*math.sin(y*.95+1)); P = np.array([bend(y) for y in hs]); R = np.array([R0*(1.10-.34*float(S(y, 0, fork))-.60*float(S(y, fork*.9, H*.72))) for y in hs])
    root = Fo.rooty(g, n, 1.95, R, [y*.42 for y in hs], 4 if near else 3); hose(M, P, R, n, OAKBARK, 4, 2.0, root, [.45+.45*float(S(y, 0, 1.6))-.40*float(S(y, fork, 8)) for y in hs], w=[float(S(y, 3.4, .2))*.9 for y in hs])
    K = [(bend(y)*[1, 0, 1]+polar(a, d, y), (r, r*f, r)) for a, d, y, r, f in ((.3, 3.5, 7.2, 2.15, .68), (1.45, 3.1, 8.3, 2.05, .70), (2.6, 3.7, 6.9, 2.20, .66), (3.8, 3.2, 8.0, 2.05, .70), (5.0, 3.6, 7.3, 2.15, .68), (.9, 1.7, 10.4, 2.10, .74), (3.0, 1.8, 10.7, 2.05, .74), (5.2, 1.5, 10.2, 2.00, .74), (0, .2, 12.5, 1.85, .72))]; Cr = Crown(K, A3(.3, 8.4, 0), .72)
    for j, (c, r) in enumerate(zip(Cr.c, Cr.r)):
        if j > 7: continue
        a = bend(min(fork*(.86+.09*j), c[1]-1.6)); o = unit((c-a)*[1, .3, 1]+1e-6); limb(M, a-UP*.4-o*.05, o*.8+UP*.7, c-UP*r[1]*.2, o*.4+UP, .40 if j < 5 else .28, .08, 7 if near else 3, 7 if near else 2, OAKBARK, 2 if near else 1, (.62, .40), 1.8, wob=.030 if near else 0, g=g)
    leaves(M, C, Cr, OAK, near, 1.75 if near else 2.35, 9.0 if near else 3.0, g, .88 if near else .99, flat=not near, tile=2.6); return M.out(lambda V: S(V[:, 1], 3., H)*.45+.35*S(np.hypot(V[:, 0], V[:, 2]), 1., 5.5)*S(V[:, 1], 3.5, 6.))
def shard(M, g, p, d, h, w, near, twist=0., flat=.8):
    """a splinter of rock: broken faces, a slanting tip"""
    n = 7 if near else 5; th = g.uniform(0, 6.28)+(np.arange(n)+g.uniform(-.25, .25, n))*T/n; q = g.uniform(.84, 1.08, n); d = unit(d); x = unit(np.cross(d, [.2, .1, 1.])); z = np.cross(x, d); R = []
    for f, k in ((-.06, 1.12), (.30, 1.), (.72, .70), (.93, .30)) if near else ((-.06, 1.12), (.55, .86), (.93, .30)): t = th+twist*f; tip = (np.cos(t)*.55+np.sin(t)*.3)*w*(1.1 if f > .9 else .25*(f > .6)); R.append(p+(f*h+tip)[:, None]*d+(np.cos(t)*q*k*w)[:, None]*x+(np.sin(t)*q*k*w*flat)[:, None]*z)
    P = np.vstack(R); return stone(M, P, g, lambda V, N: (.40+.60*S((V-p)@d, -.1, h*.28))*(.86+.14*S(N[:, 1], -.4, .3)), lambda V, N: S(N[:, 1], .5, .92)*.35, (1.9, 3.4), 24)
def spires(near, g, C):
    """hill above the dusky home: three black splinters that something drove up out of the ground, all leaning one way"""
    M = Model(); lean = A3(.20, 1, .07)
    for p, d, h, w, tw in ((A3(-.20, 0, -.15), lean, 12.4, 1.12, .5), (A3(.90, 0, .50), lean+A3(.13, 0, .06), 8.6, .80, -.4), (A3(-1.10, 0, .35), lean-A3(.06, 0, -.08), 6.2, .66, .6), (A3(.40, 0, -1.1), lean+A3(.04, 0, -.18), 4.4, .56, .2), (A3(1.50, 0, -.30), lean+A3(.30, 0, -.05), 3.0, .46, 0), (A3(-.65, 0, 1.25), lean+A3(-.18, 0, .26), 2.3, .46, .3))[:6 if near else 5]: shard(M, g, p, d, h, w, near, tw)
    if near:
        for i in range(5): a = i*1.3+.4; stone(M, np.array([(x, y, z) for x in (-.3, .3) for y in (-.25, .28) for z in (-.24, .24)])*(1+g.uniform(-.3, .3, (8, 3)))*g.uniform(.7, 1.2)+polar(a, 1.45, .05), g)
    return M.out(lambda V: 0*V[:, 0])
def claw(near, g, C):
    """hill right of the dusky home: the ribs of something that was larger than any beast alive. They still stand as they closed round its heart, one of them is broken"""
    M = Model()
    for i, (a, h, b, e, k0, cut) in enumerate(((.10, 11.6, 3.1, .30, .56, 1.), (1.15, 8.6, 3.3, 1.30, .46, 1.), (2.30, 10.2, 3.0, -.30, .52, 1.), (3.45, 7.6, 3.4, 1.60, .44, 1.), (4.75, 9.4, 3.1, .60, .50, .52))):
        m = 15 if near else 7; o, s = polar(a), polar(a+math.pi/2); P = bez(o*.95-UP*.6, o*b*.84+UP*h*.30+s*.2, o*b*1.38+UP*h*.90+s*.8, o*e+UP*h+s*1.5, m); k = np.linspace(0, 1, m); R = np.interp(k, [0, .10, .45, .80, .94, 1], [k0*1.05, k0*.86, k0*.80, k0*.46, k0*.18, .02])
        if cut < 1: j = max(3, int(m*cut)); P, R, k = P[:j], R[:j], k[:j]; R = R.copy(); R[-1] *= .35
        th = lambda t, j: 1+.26*np.cos(2*t)+.05*np.sin(5*t+j)          # flat like a rib
        hose(M, P, R, 9 if near else 5, BONE, 1, 3.4, th, ao=.30+.70*S(k, .0, .26), w=.75*S(k, .22, 0))
        if near: hose(M, [o*.7-UP*.3, o*1.15+UP*.45-s*.25, o*1.55+UP*.25-s*.7], [k0*.9, k0*.7, .10], 6, BONE, 1, 2., ao=[.4, .7, .8], w=.4)
    for i in range(8 if near else 4): a = i*T/8+.5 if near else i*T/4; stone(M, np.array([(x, y, z) for x in (-.55, .55) for y in (-.4, .46) for z in (-.45, .45)])*(1+g.uniform(-.28, .28, (8, 3)))*g.uniform(.7, 1.25)+polar(a, .65+.45*(i % 2), .16), g)
    return M.out(lambda V: 0*V[:, 0])
def pier(M, g, near, c, w, d, y0, top, high=.8, taper=.02, across=3):
    """a square pillar of blocks: c its middle, w and d how wide and deep, top(u) how high it still stands, u round it"""
    pts = np.array([(-1, 1), (1, 1), (1, -1), (-1, -1)], float); nn = np.array([(0, 1), (1, 0), (0, -1), (-1, 0)], float); L = np.array([w, d, w, d]); e = np.r_[0, np.cumsum(L)]/L.sum()
    def place(u, y, o):
        u = u % 1; i = min(int(np.searchsorted(e, u, 'right'))-1, 3); t = (u-e[i])/(e[i+1]-e[i]); k = 1-taper*(y-y0); q = (pts[i]*(1-t)+pts[(i+1) % 4]*t)*[w/2*k, d/2*k]+nn[i]*o; return A3(c[0]+q[0], y, c[2]+q[1])
    courses(M, g, near, place, rows(2*across+2*max(1, round(across*d/w)), e), np.arange(y0, 40, high), top, deep=.9, thick=.10, gap=.05, base=.45, worn=False)
def arch(M, g, near, c, r, thick, d, a0, a1, n):
    """wedge stones of an arch from a0 to a1 (0 = right, pi = left)"""
    for i in range(n):
        a, b = a0+(a1-a0)*(i+.03)/n, a0+(a1-a0)*(i+.97)/n; k = g.uniform(.0, .12); P = np.array([(c[0]+math.cos(t)*q, c[1]+math.sin(t)*q, c[2]+z*d/2) for t in (a, b) for q in (r, r+thick+k) for z in (-1, 1)]); stone(M, P+g.normal(0, .03, P.shape), g, lambda P, N: .62+.38*S(N[:, 1], -.8, .5), lambda P, N: S(N[:, 1], .5, .9)*.7)
def bridge(near, g, C):
    """the end of the river at the upper left: a water bridge of the old ones. It broke, and what it carried has been falling into the river ever since (the water: js/marks.js)"""
    M = Model(); h = 1.02 if near else 1.7; step = lambda u, s: .5*math.sin(u*23+s)+.4*math.sin(u*41+s*2)
    pier(M, g, near, A3(-5.2, 0, 0), 3.0, 2.8, 2.0, lambda u: 14.9+.3*step(u, 1), h, across=2); pier(M, g, near, A3(5.2, 0, 0), 3.0, 2.8, 2.0, lambda u: 14.9+.3*step(u, 2), h, across=2)
    arch(M, g, near, A3(0, 10.6, 0), 3.55, 1.0, 2.3, math.pi*.985, math.pi*.60, 6 if near else 3); arch(M, g, near, A3(0, 10.6, 0), 3.55, 1.0, 2.3, math.pi*.015, math.pi*.30, 5 if near else 3)
    def run(x0, x1, y, n, down=0.):
        """the channel: a floor and two walls"""
        for i in range(n):
            a, b = x0+(x1-x0)*i/n, x0+(x1-x0)*(i+1)/n; m = (a+b)/2; w = abs(b-a)*.97; q = g.normal(0, .03); brick(M, A3(m, y+.25, 0), A3(1, q, 0), UP, A3(0, 0, 1), (w, .62, 2.7), g, .03)
            for z in (-1.08, 1.08) if near else (1.08, -1.08): brick(M, A3(m, y+.98+g.uniform(-.05, .05), z), A3(1, q, 0), UP, A3(0, 0, 1), (w*.98, .9, .52), g, .04)
    run(-7.6, -1.25, 14.75, 5 if near else 2); run(8.3, 3.0, 14.75, 4 if near else 2)
    pier(M, g, near, A3(-12.4, 0, -.3), 2.6, 2.4, 2.4, lambda u: 9.6+2.4*float(S(abs(u-.75), .30, .0))+.8*step(u, 4), h, across=2)          # one more pillar on the left without its load
    for i in range(6 if near else 3): x = (-3.4, 3.9, -6.6, 6.9, 2.1, -8.8)[i]; brick(M, A3(x, 1.6+.5*(i % 2), 1.9+.4*(i % 3)), *(lambda q: (unit(np.cross(UP, q)), unit(np.cross(q, np.cross(UP, q))), q))(unit(A3(g.normal(0, .6), g.normal(0, .4), 1))), (1.5, .9, 1.1), g)
    return M.out(lambda V: 0*V[:, 0])
def gate(near, g, C):
    """the end of the river at the lower right: a gate for something very tall. One post still stands, the other broke, and the beam that lay on them leans between the two"""
    M = Model(); h = 1.05 if near else 1.75; step = lambda u, s: .5*math.sin(u*23+s)+.4*math.sin(u*41+s*2)
    pier(M, g, near, A3(-5.0, 0, 0), 3.6, 3.2, 2.0, lambda u: 16.4+.3*step(u, 1), h, .012, 2); pier(M, g, near, A3(5.0, 0, 0), 3.6, 3.2, 2.0, lambda u: 8.0+2.6*float(S(abs(u-.42), .34, .05))+.9*step(u, 3), h, .012, 2)
    for y, k in ((16.5, 1.16), (17.2, 1.30)): brick(M, A3(-5.0, y, 0), A3(1, 0, 0), UP, A3(0, 0, 1), (3.0*k, .72, 2.7*k), g, .02)          # what the beam lay on
    a, b = A3(-3.0, 14.2, .1), A3(5.4, 8.9, .3); d = unit(b-a); n = 4 if near else 2; L = np.linalg.norm(b-a)+1.6
    for i in range(n): brick(M, a-d*.8+d*L*(i+.5)/n, d, unit(np.cross(A3(0, 0, 1), d)), A3(0, 0, 1), (L/n*.985, 1.7, 2.3), g, .035)
    for i in range(7 if near else 3): x = (3.0, 6.9, -2.6, 1.6, -7.2, 7.8, 4.4)[i]; brick(M, A3(x, 1.7+.5*(i % 2), 2.0+.4*(i % 3)), *(lambda q: (unit(np.cross(UP, q)), unit(np.cross(q, np.cross(UP, q))), q))(unit(A3(g.normal(0, .6), g.normal(0, .4), 1))), (1.7, 1.0, 1.2), g)
    return M.out(lambda V: 0*V[:, 0])
def cloth(M, near, a, b, long, g, torn=.5, belly=.25):
    """a long cloth that hangs from a to b, split at its end like a swallow's tail. It moves the more the lower it hangs"""
    n, m = (5, 9) if near else (3, 5); u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m)); e = 1-torn*(1-np.abs(u-.5)*2)*.42; out = unit(np.cross(b-a, UP)); P = a+(b-a)*u[..., None]*(1-.16*v[..., None])+(b-a)*.08*v[..., None]-UP*(v*e*long)[..., None]+out*(belly*np.sin(v*2.6+u*1.5)*v+.05*np.sin(u*9+v*5)*v)[..., None]; i, j = np.meshgrid(np.arange(m-1), np.arange(n-1), indexing='ij'); k = (i*n+j).ravel(); I = np.stack([k, k+1, k+n, k+n, k+1, k+n+1], 1).reshape(-1, 3); Q = P.reshape(-1, 3); d = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)).reshape(-1, 3); N = unit(d); U = np.stack([.39+.25*u, .06+.16*long*v], -1).reshape(-1, 2); ao = (.70+.30*np.abs(np.sin(u*6.3+.6)))*(1-.25*v)
    for f in (1, -1): q = np.cross(Q[I[:, 1]]-Q[I[:, 0]], Q[I[:, 2]]-Q[I[:, 0]]); J = I if (q*N[I[:, 0]]).sum()*f > 0 else I[:, ::-1]; M.add(Q+N*f*.012, J, N*f, U, CLOTH, ao.ravel()*(1 if f > 0 else .8), 0., (v**.8).ravel()*.9)
def flag(near, g, C):
    """upper lane: a pole as high as the trees' first branches, and a long cloth on its yard"""
    M = Model(); hose(M, [A3(0, -.4, 0), A3(.03, 2.2, .02), A3(-.05, 4.6, .0), A3(-.02, 6.1, .03)], [.12, .10, .08, .05], 7 if near else 4, SCALES, 1, 1.5, ao=[.4, .9, 1, 1]); hose(M, [A3(-.62, 5.35, .08), A3(0, 5.42, .10), A3(.66, 5.36, .08)], [.045, .055, .040], 5 if near else 3, CORDS, 1, 1.); cloth(M, near, A3(-.52, 5.33, .13), A3(.52, 5.33, .13), 3.3, g)
    for i in range(5 if near else 3): a = i*1.3; stone(M, np.array([(x, y, z) for x in (-.2, .2) for y in (-.2, .22) for z in (-.17, .17)])*(1+g.uniform(-.3, .3, (8, 3)))*g.uniform(.8, 1.3)+polar(a, .30, .03), g)
    return M.out(lambda V: 0*V[:, 0])
def wheel(near, g, C, moon=False):
    """middle lane: a ring of stone on a post, on the dusky half a crescent"""
    M = Model(); n = (12 if near else 8); a0, a1 = (-1.18*math.pi, .18*math.pi) if moon else (-.5*math.pi, 1.5*math.pi); c = A3(0, 4.15, 0); fat = (lambda t: max(.10, math.cos((t+.5*math.pi)*.70))) if moon else lambda t: 1.
    for i in range(n): a, b = a0+(a1-a0)*(i+.02)/n, a0+(a1-a0)*(i+.98)/n; P = np.array([(c[0]+math.cos(t)*q, c[1]+math.sin(t)*q, z*.21*(.45+.55*fat(t))) for t in (a, b) for q in (1.16-(.64 if moon else .52)*fat(t), 1.16) for z in (-1, 1)]); stone(M, P+g.normal(0, .012, P.shape), g, lambda P, N: .70+.30*S(N[:, 1], -.8, .4), lambda P, N: S(N[:, 1], .5, .9)*.6, (3., 3.))
    for y0, y1, w in ((-.4, 1.35, .46), (1.35, 2.35, .38), (2.35, 3.08, .33)): brick(M, A3(g.normal(0, .02), (y0+y1)/2, 0), A3(1, 0, 0), UP, A3(0, 0, 1), (w*1.5, y1-y0, w*1.05), g, .05)
    if near and not moon: brick(M, c, A3(1, 0, 0), UP, A3(0, 0, 1), (.42, .42, .30), g, .10); [brick(M, c+polar3(a, .43), polar3(a, 1), polar3(a+math.pi/2, 1), A3(0, 0, 1), (.46, .13, .16), g, .05) for a in (0, math.pi/2, math.pi, 1.5*math.pi)]
    if not near and not moon: far = np.random.default_rng(5); [brick(M, c, polar3(a, 1), polar3(a+math.pi/2, 1), A3(0, 0, 1), s, far, .05) for a, s in ((0, (1.32, .13, .16)), (math.pi/2, (1.32, .13, .16)), (0, (.40, .40, .28)))]          # its cross stays there from afar, or it would fill all at once as one comes near
    return M.out(lambda V: 0*V[:, 0])
def polar3(a, r): return A3(math.cos(a)*r, math.sin(a)*r, 0)
def moon(near, g, C): return wheel(near, g, C, True)
def trunks(near, g, C):
    """lower lane: three trunks tied together at the top, a cloth wound round the knot"""
    M = Model(); top = A3(0, 4.3, 0)
    for i in range(3): a = i*T/3+.4; d = unit(top-polar(a, .95)); hose(M, [polar(a, .95)-d*.5, polar(a, .52)+UP*2., top+d*.05*i, top+d*(1.05+.35*i)], [.15, .13, .10, .06], 7 if near else 4, OAKBARK if i else SCALES, 1, 1.4, ao=[.4, .85, .8, 1.])
    for y, r in ((4.05, .26), (4.30, .30), (4.52, .25)) if near else ((4.28, .30),): hose(M, [polar(a, r*.72, y+.03*math.sin(a*2)) for a in np.linspace(0, T, 9 if near else 6)], .11 if near else .2, 5 if near else 3, ROCK, 3, .6, ao=.9)
    cloth(M, near, A3(-.36, 4.15, .24), A3(.36, 4.15, .24), 1.9, g, torn=.8, belly=.18); return M.out(lambda V: 0*V[:, 0])
KINDS = dict(tower=tower, oak=oak, spires=spires, claw=claw, bridge=bridge, gate=gate, flag=flag, wheel=wheel, moon=moon, trunks=trunks)
# Where the big ones stand: x and z in paces, which way they look (0: down the field, along +z), what colour their stone has (0 sunny, 1 dusky, 2 river), and how high, in metres, where it is not simply on the ground.
# clear: within so many metres of it no tree and no bush is drawn, `feet` gives other places than its middle for that; trees of the rules (they stand in woods.json and block) give way only to the marks of the hills, which stand on the same closed ground. sight: up to how many metres away the near model is drawn. leaf: which tone the leaves have
C45 = math.pi/4; SPOTS = [('tower', -61.4, 2.5, 4.36, 0, None), ('oak', -10.5, 51.4, 2.79, 0, None), ('spires', 11., -51.2, 5.24, 1, None), ('claw', 61.2, -2.5, 2.44, 1, None), ('bridge', -97.9, -97.9, C45, 2, 3.0), ('gate', 97.7, 97.7, C45-math.pi, 2, 3.0)]
MORE = dict(tower=dict(clear=1.75, sight=48, hill=1), oak=dict(clear=1.6, sight=40, leaf=4, hill=1), spires=dict(clear=1.6, sight=48, hill=1), claw=dict(clear=1.7, sight=48, hill=1), bridge=dict(clear=2.6, sight=52, feet=[(-5.2, 0), (5.2, 0), (-12.4, -.3), (-9., 0), (8.6, 0)]), gate=dict(clear=2.8, sight=52, feet=[(-5., 0), (5., 0)]), flag=dict(clear=.5, sight=30), wheel=dict(clear=.6, sight=30), moon=dict(clear=.6, sight=30), trunks=dict(clear=.8, sight=30))
def along():
    """the marks of the lanes, about every twenty-five paces, first on one side, then on the other: on closed ground at the edge of the lane, where the crowns leave the most room, away from the lamps, the buildings and every hidden way. Along the upper lane poles, along the middle one wheels (on the dusky side crescents), along the lower one trunks"""
    import planting, mapdata as md, sizes as SZ; J = json.load(open(_P.SITE+'/assets/fp/world.json')); B = gzip.open(_P.SITE+'/assets/fp/world.bin.gz').read(); D = np.frombuffer(B, np.float32, J['place'][1]*6, J['place'][0]).reshape(-1, 6); K = J['kinds']; names = [k['name'] for k in K]
    wide = [float(np.percentile(np.hypot(*(np.frombuffer(B, np.int16, k['n']*4, k['p']).reshape(-1, 4)[:, [0, 2]]/32767*k['s']+[k['c'][0], k['c'][2]]).T), 95))/.7 for k in K]; ix = D[:, 4].astype(int); big = np.array([n.startswith('rock') or i < 12 for i, n in enumerate(names)])[ix]; T = D[big]; crown = np.array(wide)[ix[big]]*T[:, 3]; tree = ix[big] < 12
    hid = np.array([p for h in planting.D['hidden'] for a, b in zip(h['line'], h['line'][1:]) for p in np.linspace(a[:2], b[:2], 9)]); Z = [[int(c) for c in r] for r in planting.D['closed']]; code = lambda x, z: Z[min(199, max(0, int(z+100)))][min(199, max(0, int(x+100)))]; lamp = np.array(J['lamps'])[:, :2]; out = []
    def gap(q): d = np.hypot(T[:, 0]-q[0], T[:, 1]-q[1]); return float(np.where(tree, np.where(d < .95, -9, d-crown*.80), d-crown*.85-.5).min())
    free = lambda q: float(md.river(q[0], q[1])[0]) >= 1.5 and min(math.dist(q, (b[2], b[3]))-md.RAD[b[0]] for b in md.ALLB) >= 4. and float(md.path_d(q[0], q[1])) >= 1.6 and np.hypot(*(hid-q).T).min() >= 4. and np.hypot(*(lamp-q).T).min() >= 3. and all(math.dist(q, o[1:3]) >= 9 for o in out)
    for li, L in enumerate(md.LANES.values()):
        P = np.array(L, float); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P[:, :2], axis=0), axis=1))])
        def at(s): i = min(np.searchsorted(d, s)-1, len(P)-2); p = P[i]+(P[i+1]-P[i])*(s-d[i])/(d[i+1]-d[i]); v = (P[i+1]-P[i])[:2]; v = v/np.linalg.norm(v); return p, np.array([-v[1], v[0]])
        n = round((d[-1]-50)/25); step = (d[-1]-50)/n
        for k in range(n+1):
            side = (1, -1)[(k+li) % 2]; best = None
            for sd, less in ((side, 0), (-side, .5)):
                for e in np.arange(-9, 9.1, .5):
                    p, w = at(min(d[-1]-1, max(1, 25+k*step+e)))
                    if min(math.dist(p[:2], md.BASE_C), math.dist(p[:2], md.P(md.BASE_C))) < md.BASE_R+2: continue
                    for u in np.arange(p[2]-1.2, p[2]+2.6, .2):
                        q = p[:2]+w*sd*u
                        if not all(code(q[0]+a, q[1]+b) for a, b in ((.6, 0), (-.6, 0), (0, .6), (0, -.6), (0, 0))): continue
                        g = gap(q); c = 1.6*min(g, .5)-.06*abs(e)-less-.25*max(0, u-p[2])
                        if g > -.7 and (best is None or c > best[0]) and free(q): best = (c, p, q)
            if best: _, p, q = best; dusk = int(q[0] > q[1]); out.append((('flag', 'moon' if dusk else 'wheel', 'trunks')[li], float(q[0]), float(q[1]), math.atan2(p[0]-q[0], p[1]-q[1]), dusk, None))
    return out
def ground():
    """heights in metres and closed ground of the field as it is packed: h(x, z), shut(x, z), both for lists of places in paces"""
    J = json.load(open(_P.SITE+'/assets/fp/world.json')); N = J['height'][1]; H = np.frombuffer(gzip.open(_P.SITE+'/assets/fp/world.bin.gz').read(), np.int16, N*N, J['height'][0]).reshape(N, N)/1500*.7; Z = np.array([[int(c) for c in r] for r in json.load(open(_P.SITE+'/assets/map.json'))['blocked']]); o = (N-1)/2; m = len(Z)//2
    def h(x, z): X, Y = np.clip(np.asarray(x, float)+o, 0, N-1.001), np.clip(np.asarray(z, float)+o, 0, N-1.001); i, j = X.astype(int), Y.astype(int); f, g = X-i, Y-j; return (H[j, i]*(1-f)+H[j, i+1]*f)*(1-g)+(H[j+1, i]*(1-f)+H[j+1, i+1]*f)*g
    return h, lambda x, z: Z[np.clip(np.floor(z).astype(int)+m, 0, 2*m-1), np.clip(np.floor(x).astype(int)+m, 0, 2*m-1)] != 0
def rooted(M, h, spots=None):
    """the marks of the hills stand at the edge of a cliff: what would hang in the air over it reaches down to the ground there, as roots do"""
    for n, x, z, a, side, y in spots or SPOTS:
        if not MORE[n].get('hill') or n not in M or n == 'tower': continue
        q = MORE[n]['clear']*.36/.7; t = np.arange(8)*math.pi/4; foot = min(float(h(x, z)), float(h(x+np.cos(t)*q, z+np.sin(t)*q).min())+.25)-.05; c, s = math.cos(a), math.sin(a)          # as js/marks.js sets it down
        for l in M[n]: V = l['V']; V[:, 1] -= np.maximum(0, foot-h(x+(c*V[:, 0]+s*V[:, 2])/.7, z+(c*V[:, 2]-s*V[:, 0])/.7))*S(V[:, 1], 1.7, .45)
    return M
def made(names=None):
    """near and further off, with the same dice for both"""
    C = Fo.cards(pickle.load(open(_P.WORLD+'/forest.pkl', 'rb'))['layers']); return {n: [KINDS[n](q, np.random.default_rng(4000+i), C) for q in (True, False)] for i, n in enumerate(KINDS) if not names or n in names}
def pack():
    """one file: four bytes with the length of its table, the table (kinds as in world.json, and `at`: kind, x, z, turn, side, how high or null), then the numbers"""
    import struct; from pack import Bin; M = rooted(made(), ground()[0]); B = Bin(); J = dict(kinds=[], at=[]); r = lambda v: None if v is None else round(float(v), 3)
    for n, lv in M.items():
        o, ids = 0, []
        for i, l in enumerate(lv): ids += [l['I'][:l['cut']]+o, l['I'][l['cut']:]+o] if not i else [l['I']+o]; o += len(l['V'])
        q = {k: np.concatenate([l[k] for l in lv]) for k in ('V', 'N', 'U', 'L', 'ao', 'sw', 'w')}; V = q['V']; c = (V.max(0)+V.min(0))/2; s = float(np.abs(V-c).max())*1.0001; p = np.zeros((len(V), 4), np.int16); p[:, :3] = np.round((V-c)/s*32767); nn = np.zeros((len(V), 4), np.int8); nn[:, :3] = np.round(unit(q['N'])*127); assert np.abs(q['U']).max() < 8, n
        J['kinds'].append(dict(name=n, **MORE[n], thin=int(lv[1]['cut'] < len(lv[1]['I'])), n=len(V), c=[round(float(x), 4) for x in c], s=s, p=B.add(p), nm=B.add(nn), uv=B.add(np.int16(q['U']/8*32767)), x=B.add(np.stack([q['L'], q['ao']*255, q['sw']*255, q['w']*255], 1).astype(np.uint8)), lod=[[B.add(l.astype(np.uint16)), len(l)] for l in ids], us=8.)); print('%-7s near %5d further off %4d triangles, %.1f m high' % (n, len(lv[0]['I'])//3, len(lv[1]['I'])//3, V[:, 1].max()))
    for n, x, z, a, side, y in SPOTS+along(): J['at'].append([list(KINDS).index(n), r(x), r(z), r(a), side, y])
    h = json.dumps(J, separators=(',', ':')).encode(); h += b' '*(-(len(h)+4) % 4); d = gzip.compress(struct.pack('<I', len(h))+h+bytes(B.b), 9, mtime=0); open(_P.SITE+'/assets/fp/marks.bin.gz', 'wb').write(d); print('marks.bin.gz', len(d), 'bytes,', len(J['at']), 'marks'); return J
def look(out, names=None):
    import forest_look as Lo, cv2
    M = made(names); paint = Lo.Paint(pickle.load(open(_P.WORLD+'/forest.pkl', 'rb'))['layers']); R = []; side = dict(spires=1, claw=1, moon=1, bridge=0)
    for n, m in M.items():
        h = max(float(m[0]['V'][:, 1].max()), 4.); row = []
        for q in m: q['L'] = np.where(q['L'] >= CLOTH, 1, q['L'])
        for k, (e, q) in enumerate((((.55, .30, 1.25), 0), ((-1.1, .12, .75), 0), ((.55, .30, 1.25), 1))): p, _ = Lo.picture([(m[q], 0, 0, 0, 1., 2, side.get(n, 0))], paint, (h*e[0], max(1.6, h*e[1]), h*e[2]), (0, h*.48, 0), 420, 480, 46, 2); row.append(cv2.putText(p[..., ::-1].copy(), '%s %d' % (n, len(m[q]['I'])//3), (6, 16), 0, .5, (255, 255, 255), 1))
        R.append(np.hstack(row))
    while len(R) % 2: R.append(R[0]*0)
    cv2.imwrite(out, np.vstack([np.hstack(R[i:i+2]) for i in range(0, len(R), 2)]))
if __name__ == '__main__':
    if '-v' in sys.argv: i = sys.argv.index('-v'); look(sys.argv[i+1], sys.argv[i+2:] or None)
    elif '-at' in sys.argv: [print('%-7s %6.1f %6.1f  %5.2f %d' % a[:5]) for a in along()]
    else: pack()
