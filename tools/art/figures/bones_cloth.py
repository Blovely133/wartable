"""What hangs on the skeleton mage: the skirts of his long coat, the narrow leather panel in front and the end of his belt.
The skirts take their outer shape from the sculpt: rays from all round find its outermost surface, and a clean even grid is laid through it, so every fold of the sculpt is there, but the cloth is thin, open in front, slit behind, and has an inside. Panel and strap are worked out.
Every place knows where it lies on its cloth (u across, v down, in metres). The outside of the coat asks the painted pictures for its colour at exactly that place, all the rest is painted by rule at full sharpness: lining, leather borders, stitches, mud, the four signs tooled into the leather.
Metres, in the T-pose."""
import numpy as np
from scipy.ndimage import gaussian_filter, gaussian_filter1d
A = lambda *a: np.array(a, float); unit = lambda v: v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9); interp = np.interp; lin = np.linspace
step = lambda v, a, b: (lambda t: t*t*(3-2*t))(np.clip((v-a)/(b-a), 0, 1))
def hash_(*i):
    h = np.zeros(np.shape(i[0]), np.uint64)
    for k, m in zip(i, (0x9E3779B1, 0x85EBCA77, 0xC2B2AE3D, 0x27D4EB2F)): h = (h ^ ((np.asarray(k).astype(np.int64)+100003).astype(np.uint64)*np.uint64(m))) & np.uint64(0xffffffff); h = ((h ^ (h >> np.uint64(15)))*np.uint64(0x2C1B3C6D)) & np.uint64(0xffffffff)
    return ((h ^ (h >> np.uint64(12))) & np.uint64(0xffffff)).astype(float)/0xffffff
def noise(P, f, seed=0):
    q = P*np.asarray(f, float); i = np.floor(q).astype(int); t = q-i; t = t*t*(3-2*t); out = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): out = out+hash_(i[:, 0]+a, i[:, 1]+b, i[:, 2]+c, seed)*np.where(a, t[:, 0], 1-t[:, 0])*np.where(b, t[:, 1], 1-t[:, 1])*np.where(c, t[:, 2], 1-t[:, 2])
    return out*2-1
def smooth(p, n=6):
    """a soft line through points"""
    p = np.asarray(p, float); q = np.vstack([2*p[0]-p[1], p, 2*p[-1]-p[-2]]); out = []
    for i in range(len(p)-1):
        a, b, c, d = q[i:i+4]
        for t in lin(0, 1, n, endpoint=False): out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(out+[p[-1]])
# ---- the four signs, as strokes in a circle of radius 1: flame, wave, stone, wind
SIGNS = dict(
    fire=[smooth([(0, -.95), (-.46, -.80), (-.70, -.38), (-.56, .04), (-.60, .44), (-.30, .26), (-.14, .56), (.02, .99), (.30, .54), (.30, .20), (.50, .36), (.70, -.08), (.62, -.55), (.36, -.84), (0, -.95)]), smooth([(-.02, -.70), (-.27, -.50), (-.20, -.18), (.04, .16), (.14, -.12), (.29, -.42), (.16, -.66), (-.02, -.70)])],
    water=[smooth([(-.98, -.34), (-.62, -.20), (-.30, .18), (.02, .56), (.42, .64), (.70, .38), (.62, .06), (.34, -.02), (.18, .16), (.30, .32)]), smooth([(.22, -.30), (.52, -.44), (.98, -.36)]), smooth([(-.98, -.72), (-.55, -.58), (-.12, -.68), (.30, -.80), (.66, -.72), (.98, -.66)])],
    stone=[A((-.95, -.70), (-.26, .72), (.06, .14), (.34, .50), (.95, -.70), (-.95, -.70)), A((-.26, .72), (-.10, .02), (-.34, -.34), (-.22, -.70)), A((.34, .50), (.40, -.06), (.24, -.34), (.34, -.70))],
    wind=[np.stack([(.08+.88*t)*np.cos(a), (.08+.88*t)*np.sin(a)], 1) for t in [lin(0, 1, 44)] for a in (t*2.3*np.pi+.6, t*2.3*np.pi+.6+np.pi)])
def away(x, y, lines):
    """how far each place is from the nearest of these strokes"""
    d = np.full(len(x), 9.); P = np.stack([x, y], 1)
    for l in lines:
        for a, b in zip(l[:-1], l[1:]): e = b-a; t = np.clip(((P-a)@e)/max(e@e, 1e-12), 0, 1); d = np.minimum(d, np.linalg.norm(P-a-t[:, None]*e, axis=1))
    return d
def flat(*a): return np.stack(np.broadcast_arrays(*a), -1).astype(float)
def mix(a, b, k): k = np.clip(k, 0, 1)[:, None]; return a*(1-k)+b*k
def stitches(d, along, at, every=.0135, long=.0085, wide=.0016): a = (along/every) % 1; return step(np.abs(d-at), wide*1.4, wide*.5)*step(np.abs(a-.5), long/every/2+.06, long/every/2-.06)
# ---- colours: heavy wool that was dark blue once, brown leather, dark leather, thread, brass, dry mud
WOOL, HOLLOW, LINING, LININGLOW, LEATHER, EDGE, BLACK, WORN, THREAD, BRASS, MUD = A(.170, .195, .245), A(.060, .066, .086), A(.150, .118, .108), A(.205, .172, .140), A(.215, .140, .100), A(.380, .265, .185), A(.150, .135, .128), A(.300, .262, .225), A(.430, .385, .300), A(.500, .420, .280), A(.225, .190, .150)
def leather(u, v, seed, base=LEATHER, edge=EDGE): P = flat(u, v, 0*u); n = noise(P, (26, 26, 1), seed); g = noise(P, (190, 190, 1), seed+1); return mix(np.broadcast_to(base, (len(u), 3)), edge, .14+.42*np.clip(n, 0, 1)+.10*g)*(1+.14*g)[:, None]
class Cloth:
    """name, the places P [rows, columns, 3] on the outer side, U and V [rows, columns] on the cloth, quads that are missing (slits), and paint(u, v, inner) -> colour, roughness, metal"""
    def __init__(s, name, P, U, V, gone, paint, mid, far, thick=.006, way=1): s.name, s.P, s.U, s.V, s.gone, s.paint, s.mid, s.far, s.thick, s.way = name, P, U, V, gone, paint, mid, far, thick, way          # way: 1 or -1, which side of the grid is the outside
    def faces(s, rows=None, cols=None, keep=True):
        """triangles of the grid, or of a coarser one that takes only these rows and columns. Outside as seen from outside"""
        nr, nc = s.P.shape[:2]; rows = np.arange(nr) if rows is None else np.asarray(rows); cols = np.arange(nc) if cols is None else np.asarray(cols); T = []; id_ = np.arange(nr*nc).reshape(nr, nc); Q = s.P.reshape(-1, 3)
        for r0, r1 in zip(rows[:-1], rows[1:]):
            for c0, c1 in zip(cols[:-1], cols[1:]):
                if keep and s.gone[r0:r1, c0:c1].any() and s.gone[min(r1, nr-2), c0:c1].all(): continue
                a, b, c, d = id_[r0, c0], id_[r0, c1], id_[r1, c1], id_[r1, c0]; T += [(a, d, b), (b, d, c)] if np.linalg.norm(Q[b]-Q[d]) <= np.linalg.norm(Q[a]-Q[c]) else [(a, d, c), (a, c, b)]
        T = np.array(T); return T if s.way > 0 else T[:, ::-1]
    def normals(s): return -s.way*unit(np.cross(np.gradient(s.P, axis=1), np.gradient(s.P, axis=0)))
# ==== the outermost surface of a sculpt, seen from all round an upright axis
class Shell:
    """r[row, angle]: how far out the sculpt reaches at each height and angle (0 is ahead, a quarter turn is his left)"""
    def __init__(s, V, F, y, zc, n=900):
        from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
        s.y, s.zc, s.a = np.asarray(y, float), zc, np.arange(n)*2*np.pi/n; sc = rs.EmbreeScene(); TriangleMesh(sc, V[F].astype(np.float32)); Y, B = np.meshgrid(s.y, s.a, indexing='ij'); d = np.stack([np.sin(B), 0*B, np.cos(B)], -1).reshape(-1, 3); o = d*1.5+np.stack([0*B, Y, 0*B+zc], -1).reshape(-1, 3); h = sc.run(o.astype(np.float32), (-d).astype(np.float32), output=1); r = np.where(h['primID'] >= 0, 1.5-h['tfar'], np.nan).reshape(Y.shape); s.holes = int(np.isnan(r).sum())
        for i, q in enumerate(r):
            bad = np.isnan(q)
            if bad.any() and not bad.all(): r[i] = interp(s.a, s.a[~bad], q[~bad], period=2*np.pi)
        s.r = r; s.ends()
    def ends(s, fall=.030, back=6, rise=.35):
        """rows go down from the waist. Where the cloth ends and only boots are left, it goes on the way it came"""
        r = s.r; m = len(r); dy = abs(s.y[1]-s.y[0]); dead = np.zeros(r.shape, bool)
        for i in range(1, m): j = max(0, i-back); dead[i] = dead[i-1] | ((r[i] < r[j]-fall) & (i > m//3))
        first = np.where(dead.any(0), dead.argmax(0), m); first = np.minimum.reduce([np.roll(first, k) for k in range(-3, 4)]); s.first = first
        for k in np.nonzero(first < m)[0]: a = max(first[k]-back, 1); b = max(a-24, 0); g = np.clip((r[a, k]-r[b, k])/max(a-b, 1), 0, rise*dy); r[a:, k] = r[a, k]+g*np.arange(m-a)
    def at(s, y, a, r=None):
        """the place on the surface at these heights and angles"""
        r = s.r if r is None else r; n = len(s.a); j = np.clip((np.asarray(y)-s.y[0])/(s.y[-1]-s.y[0])*(len(s.y)-1), 0, len(s.y)-1.001); k = (np.asarray(a)/(2*np.pi)*n) % n; j0, k0 = np.floor(j).astype(int), np.floor(k).astype(int); fj, fk = j-j0, k-k0; k1 = (k0+1) % n; k0 = k0 % n
        q = (r[j0, k0]*(1-fk)+r[j0, k1]*fk)*(1-fj)+(r[j0+1, k0]*(1-fk)+r[j0+1, k1]*fk)*fj; return np.stack([q*np.sin(a), np.asarray(y, float), s.zc+q*np.cos(a)], -1)
class Coat:
    """the skirts. left and right: the front edges on the sculpt as (height, x), from the waist to the hem. slit: height where the cloth is open behind"""
    def __init__(s, V, F, zc, left, right, top, hem, slit, cols=22, rows=14, slim=.86, flatter=.92, deeper=1.35):
        s.zc, s.top, s.hem, s.slit = zc, top, hem, slit; s.dy = lin(top, hem, 200); s.sh = Shell(V, F, s.dy, zc); sh = s.sh; r = sh.r; n = len(sh.a); s.tab = []          # for each half: arc length and angle, row by row
        half = n//2; w = lin(0, 1, 400)
        for sg, e in ((1, left), (-1, right)):
            ph = sh.a[:half+1]; e = np.asarray(e, float); ex = np.abs(interp(-s.dy, -e[:, 0], e[:, 1])); an = np.zeros((len(s.dy), len(w))); ln = np.zeros(len(s.dy)); q = r[:, :half+1] if sg > 0 else r[:, (-np.arange(half+1)) % n]; q0 = gaussian_filter1d(q, 14, axis=1, mode='nearest')
            for i in range(len(s.dy)):
                x = q[i]*np.sin(ph); k0 = int(np.argmax(x >= ex[i])); a0 = ph[max(k0-1, 0)]+(ph[1]-ph[0])*np.clip((ex[i]-x[k0-1])/max(x[k0]-x[k0-1], 1e-6), 0, 1); a = lin(a0, np.pi, 500); rr = interp(a, ph, q0[i]); p = np.stack([rr*np.sin(a), rr*np.cos(a)], 1); l = np.append(0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))); an[i] = interp(w*l[-1], l, a); ln[i] = l[-1]
            an = gaussian_filter1d(an, 3, axis=0, mode='nearest'); s.tab.append((an, gaussian_filter1d(ln, 3, mode='nearest')))
        s.w = w; s.build(cols, rows, slim, flatter, deeper)
    def spots(s, side, w, y, r=None):
        """places on the sculpt: side 1 his left, -1 his right; w 0 at the front edge to 1 behind"""
        an = s.tab[0 if side > 0 else 1][0]; j = np.clip((s.top-y)/(s.top-s.hem)*(len(s.dy)-1), 0, len(s.dy)-1.001); j0 = np.floor(j).astype(int); f = j-j0; k = np.clip(w, 0, 1)*(len(s.w)-1); k0 = np.minimum(np.floor(k).astype(int), len(s.w)-2); g = k-k0; a = (an[j0, k0]*(1-g)+an[j0, k0+1]*g)*(1-f)+(an[j0+1, k0]*(1-g)+an[j0+1, k0+1]*g)*f; return s.sh.at(y, a if side > 0 else 2*np.pi-a, r), a
    def build(s, cols, rows, slim, flatter, deeper):
        sh = s.sh; soft = gaussian_filter(sh.r, (4, 5), mode=('nearest', 'wrap')); plain = gaussian_filter(sh.r, (8, 34), mode=('nearest', 'wrap')); s.soft, s.plain = soft, plain; v = np.concatenate([[0, .03], lin(.10, 1, rows-2)])*(s.top-s.hem); H = []
        for side in (1, -1):          # the columns stand on the crests and in the hollows, so few triangles hold every fold
            w = lin(0, 1, cols); q = lin(0, 1, 600); low = np.mean([(lambda a: sh.at(np.full(600, y), a if side > 0 else 2*np.pi-a, soft)-sh.at(np.full(600, y), a if side > 0 else 2*np.pi-a, plain))(s.spots(side, q, np.full(600, y))[1])@A(0, 0, 0)+(lambda P0, P1: np.hypot(P0[:, 0], P0[:, 2]-s.zc)-np.hypot(P1[:, 0], P1[:, 2]-s.zc))(s.spots(side, q, np.full(600, y), soft)[0], s.spots(side, q, np.full(600, y), plain)[0]) for y in lin(s.hem+.02, s.hem+.45*(s.top-s.hem), 9)], 0); d = gaussian_filter1d(low, 5); ex = [i for i in range(6, 594) if (d[i]-d[i-5])*(d[i+5]-d[i]) < 0]; ex = [i for k, i in enumerate(ex) if k == 0 or i-ex[k-1] > 6]; used = set()
            for i in sorted(ex, key=lambda i: -abs(d[i])):
                k = 1+int(np.argmin(np.abs(w[1:-1]-q[i])))
                if k not in used and abs(w[k]-q[i]) < .62/(cols-1): w[k] = q[i]; used.add(k)
            w = np.sort(w); gap = .45/(cols-1)          # no two columns closer than that
            for _ in range(20): d_ = np.diff(w); j = np.nonzero(d_ < gap)[0]; w[j[j > 0]] -= .25*(gap-d_[j[j > 0]]); w[j[j+1 < cols-1]+1] += .25*(gap-d_[j[j+1 < cols-1]])
            H.append(w); s.crests = getattr(s, 'crests', [])+[len(used)]
        nr = len(v); P = []; S = []; U = []
        for side, w in zip((1, -1), H):
            y = s.top-v; W_, Y_ = np.meshgrid(w, y); q0, a = s.spots(side, W_.ravel(), Y_.ravel()); a1 = s.spots(side, W_.ravel(), Y_.ravel(), soft)[0]; a2 = s.spots(side, W_.ravel(), Y_.ravel(), plain)[0]; t = np.repeat(v, len(w))/(s.top-s.hem); k = (1+(deeper-1)*step(t, .05, .7))[:, None]; p = a2+(a1-a2)*k; p[:, 0] *= 1+(slim-1)*step(t, .0, 1.); p[:, 2] = s.zc+(p[:, 2]-s.zc)*(1+(flatter-1)*step(t, 0., 1.)); L = interp(np.repeat(v, len(w)), s.top-s.dy, s.tab[0 if side > 0 else 1][1]); P.append(p.reshape(nr, -1, 3)); S.append(q0.reshape(nr, -1, 3)); U.append((side*(1-W_.ravel())*L).reshape(nr, -1))
        # his left half from the front edge to the middle of the back, then the right half back to the front
        P = np.concatenate([P[0], P[1][:, ::-1]], 1); s.S3 = np.concatenate([S[0], S[1][:, ::-1]], 1); U = np.concatenate([U[0], U[1][:, ::-1]], 1); V = np.repeat(v[:, None], P.shape[1], 1); c = cols; s.mid_ = c
        open_ = step(s.top-v, s.slit+.02, s.slit-.10); P[:, c-1] += np.stack([-.014*open_, 0*open_, -.009*open_], 1); P[:, c-2] += np.stack([-.004*open_, 0*open_, -.005*open_], 1); U[:, c-1] = .002; U[:, c] = -.002; n0 = unit(P*A(1, 0, 1)-A(0, 0, s.zc)); tuck = interp(v, [0, .03, .07], [.011, .005, 0]); P -= n0*tuck[:, None, None]          # behind, his left half lies a little over the right one
        jag = .010*noise(flat(np.arange(P.shape[1])*.45, 0, 0), 1., 3)+.007*(hash_(np.arange(P.shape[1]), np.full(P.shape[1], 2))-.5); P[-1, :, 1] += jag; P[-2, :, 1] += jag*.4; V[-1] -= jag; V[-2] -= jag*.4
        gone = np.zeros((nr-1, P.shape[1]-1), bool); gone[(s.top-v[:-1]) <= s.slit+.01, c-1] = True; cm = np.unique(np.r_[0, np.arange(2, c-1, 2), c-1, c, np.arange(c+2, 2*c-1, 2), 2*c-1]); cf = np.unique(np.r_[0, np.arange(4, c-2, 4), c-1, c, np.arange(c+4, 2*c-2, 4), 2*c-1]); r = np.arange(nr); s.cloth = Cloth('coat', P, U, V, gone, s.paint, (np.unique(np.r_[0, 1, r[3::2], nr-1]), cm), (np.unique(np.r_[0, r[4::4], nr-1]), cf), .007); s.H = H; q = -np.append(0, np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2).mean(0))); q[c:] -= .012; s.cloth.flat = np.stack(np.broadcast_arrays(q[None], -V, 0.), -1).reshape(-1, 3)          # spread out on the picture as one straight rectangle
        s.lenL, s.lenR = (lambda y: interp(s.top-y, s.top-s.dy, s.tab[0][1])), (lambda y: interp(s.top-y, s.top-s.dy, s.tab[1][1]))
    look = None          # look(places, normals) -> colours of the pictures and how much they can be believed
    def ways(s, u, v):
        """side, share of the way from the front edge to the back, distance to the front edge, height"""
        y = np.clip(s.top-v, s.hem, s.top); L = np.where(u >= 0, s.lenL(y), s.lenR(y)); w = 1-np.abs(u)/L; return np.where(u >= 0, 1, -1), np.clip(w, 0, 1), L-np.abs(u), y
    def where(s, u, v):
        side, w, e, y = s.ways(u, v); P = np.zeros((len(u), 3)); N = np.zeros((len(u), 3))
        for sd in (1, -1):
            i = np.nonzero(side == sd)[0]
            if not len(i): continue
            P[i], a = s.spots(sd, w[i], y[i]); a = a if sd > 0 else 2*np.pi-a; d = .012; q = lambda da, dy: s.sh.at(np.clip(y[i]+dy, s.hem, s.top), a+da, s.soft); N[i] = unit(np.cross(q(d*2.5, 0)-q(-d*2.5, 0), q(0, d)-q(0, -d)))
        return P, N, side, w, e, y
    def fold(s, u, v):
        """1 on a crest, 0 in a hollow"""
        side, w, e, y = s.ways(u, v); o = np.zeros(len(u))
        for sd in (1, -1): i = np.nonzero(side == sd)[0]; a = s.spots(sd, w[i], y[i], s.soft)[0]; b = s.spots(sd, w[i], y[i], s.plain)[0]; o[i] = np.hypot(a[:, 0], a[:, 2]-s.zc)-np.hypot(b[:, 0], b[:, 2]-s.zc)
        return np.clip(.5+o/.022*.5, 0, 1)
    def paint(s, u, v, inner=False):
        P = flat(u, v, 0*u); n = .55*noise(P, (5.5, 3.2, 1), 11)+.30*noise(P, (17, 9, 1), 12); fine = noise(P, (330, 120, 1), 13)*.6+noise(P, (120, 330, 1), 14)*.4; rou, met = np.full(len(u), .86), np.zeros(len(u)); f = s.fold(u, v); low = np.clip(s.top-v-s.hem, 0, None); mud = step(low+.05*noise(P, (7, 4, 1), 41)+.03*noise(P, (31, 18, 1), 42), .21, .0)
        if inner:          # what was outside a crest is a hollow inside
            c = mix(np.broadcast_to(LINING, (len(u), 3)), LININGLOW, .25+.4*np.clip(n, -.4, 1))*(1+.15*fine)[:, None]; c = mix(c, HOLLOW, step(f, .45, 1.)*.62); c = mix(c, MUD*.75, mud*.55); e = s.ways(u, v)[2]; b = step(e, .040, .037); c = mix(c, leather(u, v, 75)*.80, b); c = mix(c, c*.35, step(np.abs(e-.0405), .005, .001)*.8); return np.clip(c*.80, 0, 1), rou, met
        X, N, side, w, e, y = s.where(u, v); c = mix(np.broadcast_to(WOOL, (len(u), 3)), WOOL*1.5, .15+.4*np.clip(n, -.3, 1))*(1+.16*fine)[:, None]; c = mix(c, HOLLOW, step(f, .55, .0)*.7)
        if s.look is not None: q, k = s.look(X, N); c = mix(c, q, k)
        return s.finish(c, rou, met, u, v, e, f, low, mud, P, fine)
    def finish(s, c, rou, met, u, v, e, f, low, mud, P, fine):
        """a border of leather round the hem and along the slit behind, and what the road left on it"""
        y = s.top-v; g = c.mean(1); c = mix(c, WOOL*1.05*(.72+.5*f)[:, None], np.maximum(step(low, .30, .16)*step(c[:, 0]-c[:, 2], -.030, .020), .75*step(e, .060, .030)*step(g, .17, .30))); low = low+.0035*noise(P, (22, 1, 1), 51);          # no flakes of dried mud from the drawing, no pale streak down the front edges: the cloth beside them goes on
        back = np.where(y < s.slit+.004, np.abs(u), 9.); d = np.minimum(low, back); along = np.where(low < back, u, v); k = step(d, .0255, .0240); c = mix(c, leather(u, v, 77, A(.145, .108, .090), A(.280, .205, .160))*(.95+.10*fine)[:, None], k); c = mix(c, c*.36, step(np.abs(d-.0262), .0030, .0008)); c = mix(c, THREAD*.70, stitches(d, along, .0190, every=.0145, long=.0088, wide=.0015)*.80); c = mix(c, EDGE, step(d, .0048, .0010)*(.30+.35*np.clip(fine, 0, 1))); rou = np.where(k > .5, .62, rou)
        at = .017; q = (along/.115) % 1-.5; r = np.hypot(q*.115, d-at); on = (back < .05) & (low > .05); c = mix(c, c*.35, step(r, .0105, .0068)*on); c = mix(c, BRASS*(1.10-.55*step(r, .0010, .0062))[:, None], step(r, .0070, .0058)*on); met = np.where((r < .0064) & on, .8, met); rou = np.where((r < .0064) & on, .42, rou)
        c = mix(c, MUD*(.52+.30*np.clip(low/.20, 0, 1))[:, None]*(1+.20*fine)[:, None], mud*.74); worn = step(d, .012, 0)*np.clip(noise(P, (60, 60, 1), 53), 0, 1); return np.clip(mix(c, WORN*1.2, worn*.35), 0, 1), np.where(mud > .5, .92, rou), met*(1-mud*.6)
# ==== the long narrow leather panel in front, pointed below
def panel(top=1.235, corner=.507, tip=.393, wide=((1.235, .116), (1.150, .114), (1.115, .100), (.507, .100)), z=((1.22, .150), (1.10, .170), (.80, .182), (.40, .186)), rows=10, look=None):
    """look(x, y) -> colours, belief: where the approved drawing shows it. Without it four signs are tooled into the leather"""
    wy, wx = A(*[q[0] for q in wide]), A(*[q[1] for q in wide])
    sx = A(-1, -.5, 0, .5, 1); nc = len(sx); z = np.asarray(z, float); y0 = np.concatenate([[top], lin(top-.06, corner+.05, rows-2), [corner]]); nr = len(y0); P = np.zeros((nr, nc, 3)); U = np.zeros((nr, nc)); Vv = np.zeros((nr, nc))
    for i, y in enumerate(y0): w = interp(-y, -wy, wx); yy = y-(corner-tip)*(1-np.abs(sx))*(i == nr-1); P[i] = np.stack([sx*w, yy, interp(-yy, -z[:, 0], z[:, 1])-.016*sx**2+.004*np.cos(sx*7.4)*step(top-yy, .05, .3)], 1); U[i] = sx*w; Vv[i] = top-yy
    def paint(u, v, inner=False):
        Q = flat(u, v, 0*u); w = interp(v, top-wy, wx); g = noise(Q, (210, 210, 1), 112); n = noise(Q, (15, 9, 1), 111); c = leather(u, v, 113, BLACK, WORN)*(1+.10*n)[:, None]; rou, met = np.full(len(u), .58), np.zeros(len(u))
        if inner: return c*.30, np.full(len(u), .9), met          # as dark as the lining: it shows when he runs
        ytip = (tip+(corner-tip)*np.abs(u)/w); e = np.minimum(w-np.abs(u), (top-v-ytip)*.75); line = np.minimum(np.abs(e-.0135), np.abs(e-.0205)); cut_ = step(line, .0022, .0008); c = mix(c, c*.38, cut_); c = mix(c, WORN*1.25, step(np.abs(e-.0170), .0024, .0012)*.35); c = mix(c, THREAD*.80, stitches(e, v+u, .0070, every=.0125, long=.0075, wide=.0013)*.8); c = mix(c, WORN*1.5, step(e, .0045, .0008)*(.45+.35*n))
        d = np.full(len(u), 9.)
        if look is not None: q, k = look(u, top-v); c = mix(c, q, k); return np.clip(mix(c, MUD*.7, step(top-v-tip+.05*noise(Q, (9, 6, 1), 114), .16, .0)*.35), 0, 1), rou, met
        for k, name in enumerate(('wind', 'fire', 'water', 'stone')):
            at = .225+.130*k; r = .038; i = np.nonzero((np.abs(v-at) < r*1.4))[0]
            if len(i): x_, y_ = (u[i]-.017)/r, -(v[i]-at)/r; d[i] = np.minimum(d[i], np.minimum(away(x_, y_, SIGNS[name])*r-.0022, np.abs(np.hypot(x_, y_)-1.28)*r-.0011))
        c = mix(c, c*.34, step(d, .0016, .0002)); c = mix(c, WORN*1.45, step(np.abs(d-.0030), .0022, .0008)*(.42+.30*g)); rou = np.where(d < .001, .8, rou); mud = step(top-v-tip+.05*noise(Q, (9, 6, 1), 114), .16, .0); return np.clip(mix(c, MUD*.7, mud*.35), 0, 1), rou, met
    r = np.arange(nr); return Cloth('panel', P, U, Vv, np.zeros((nr-1, nc-1), bool), paint, (np.unique(np.r_[0, r[2::2], nr-1]), (0, 2, 4)), (np.unique(np.r_[0, nr//2, nr-1]), (0, 2, 4)), .006)
# ==== the end of his belt
def strap(top=1.285, tip=.633, x=-.072, wide=.0215, lay=None, rows=9, look=None):
    y0 = np.concatenate([lin(top, tip+.045, rows-1), [tip]]); nr = len(y0); P = np.zeros((nr, 3, 3)); U = np.zeros((nr, 3)); Vv = np.zeros((nr, 3)); bend = lambda y: x-.004*np.sin((top-y)*7)-.010*(top-y)
    for i, y in enumerate(y0): w = wide*(1 if i < nr-1 else .28); s_ = A(-1, 0, 1); P[i] = np.stack([bend(y)+s_*w, 0*s_+y, lay(bend(y)+s_*w, 0*s_+y)+.0075+.0016*(s_ == 0)], 1); U[i] = s_*w; Vv[i] = top-y
    def paint(u, v, inner=False):
        c = leather(u, v, 171, A(.215, .115, .090), A(.360, .205, .155)); rou, met = np.full(len(u), .55), np.zeros(len(u))
        if inner: return c*.5, rou, met
        if look is not None: q, k = look(u, top-v); c = mix(c, q, k)
        y = top-v; w = wide*np.where(y > tip+.045, 1, .28+.72*(y-tip)/.045); e = w-np.abs(u); c = mix(c, c*.42, step(np.abs(e-.0052), .0016, .0005)); c = mix(c, EDGE*1.35, step(e, .0034, .0006)*.55); h = step(np.hypot(u, (v-.10) % .058-.029), .0036, .0024)*(v > .12)*(v < .42); c = mix(c, c*.14, h); s_ = (v+.012) % .145-.0725; r = np.hypot(u, s_); stud = step(r, .0072, .0060)*(v > .44); c = mix(c, c*.35, step(r, .0105, .0070)*(v > .44)); c = mix(c, BRASS*(1.15-.6*step(r, .001, .0062))[:, None], stud); return np.clip(c, 0, 1), np.where(stud > .5, .42, rou), np.where(stud > .5, .8, met)
    r = np.arange(nr); return Cloth('strap', P, U, Vv, np.zeros((nr-1, 2), bool), paint, (np.unique(np.r_[0, r[2::2], nr-1]), (0, 2)), (np.unique(np.r_[0, nr//2, nr-1]), (0, 2)), .005)
