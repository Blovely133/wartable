"""What grows: wood, bark and leaves by calculation instead of by the sculptor. Rowan's leaves and staff, his treelings and all of Tamaya's hair are made with it.
Shapes are distances: a function gives for every point how far it is from the surface, negative inside. rods, curve, blob: the pieces. melt, carve: joins and cuts with a soft edge. plates: old bark. strands: several roots twisted into one limb.
sculpt: turns such a function into points and faces. part: makes a figure's part of them, to be painted point by point (`tint`). Leaves: any number of flat leaves as one part, painted from a much finer cloud of coloured points. levels: the far versions of a figure with many small parts"""
import pickle, figure
from squad import *
from skimage.measure import marching_cubes
from scipy.interpolate import PchipInterpolator as smooth_
mix_ = lambda a, b, t: a+(b-a)*t; col_ = lambda *c: np.array(c, float)
# ---------------------------------------------------------------- shapes as distances
def rods(P, parts, k):
    """how far each point is from a set of rods that melt into each other within k. A rod: from a to b, ra thick at a and rb at b"""
    d = None
    for a, b, ra, rb in parts:
        a, b = v3(*a), v3(*b); q = P-a; e = b-a; t = np.clip(q@e/(e@e), 0, 1); r = np.linalg.norm(q-t[:, None]*e, axis=1)-(ra+(rb-ra)*t); d = r if d is None else melt(d, r, k)
    return d
def melt(a, b, k): h = np.clip(.5+.5*(a-b)/k, 0, 1); return a*(1-h)+b*h-k*h*(1-h)
def carve(d, hole, k): return -melt(-d, hole, k)
def curve(p, r, n=8):
    """a root or a branch through the points p, r thick at each of them, as short rods"""
    p = np.array(p, float); u = np.linspace(0, 1, len(p)); f, g = smooth_(u, p), smooth_(u, r); t = np.linspace(0, 1, n+1); q, w = f(t), g(t); return [(q[i], q[i+1], w[i], w[i+1]) for i in range(n)]
def blob(P, c, r): q = (P-v3(*c))/v3(*r); return (np.linalg.norm(q, axis=1)-1)*min(r)
def hash_(*i):
    h = np.zeros(np.shape(i[0]), np.uint64)
    for k, m in zip(i, (0x9E3779B1, 0x85EBCA77, 0xC2B2AE3D, 0x27D4EB2F)): h = (h ^ ((np.asarray(k).astype(np.int64)+100003).astype(np.uint64)*np.uint64(m))) & np.uint64(0xffffffff); h = ((h ^ (h >> np.uint64(15)))*np.uint64(0x2C1B3C6D)) & np.uint64(0xffffffff)
    return ((h ^ (h >> np.uint64(12))) & np.uint64(0xffffff)).astype(float)/0xffffff
def noise(P, f, seed=0):
    q = P*f; i = np.floor(q).astype(int); t = q-i; t = t*t*(3-2*t); out = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): out = out+hash_(i[:, 0]+a, i[:, 1]+b, i[:, 2]+c, seed)*np.where(a, t[:, 0], 1-t[:, 0])*np.where(b, t[:, 1], 1-t[:, 1])*np.where(c, t[:, 2], 1-t[:, 2])
    return out*2-1
def plates(u, v, n, seed=0):
    """plates of old bark: u runs once round (0 to 1), v upwards, one row for each whole number. Gives how far from a furrow each place is (0 in it), and a number that tells the plates apart"""
    g = u*n; iu, iv = np.floor(g).astype(int), np.floor(v).astype(int); a = np.full(len(g), 9.); b = a.copy(); who = np.zeros(len(g))
    for du in (-1, 0, 1):
        for dv in (-1, 0, 1):
            ju, jv = (iu+du) % n, iv+dv; d = np.hypot(g-(iu+du+.18+.64*hash_(ju, jv, 1, seed)), (v-(jv+.12+.76*hash_(ju, jv, 2, seed)))*1.05); near = d < a; b = np.where(near, a, np.minimum(b, d)); who = np.where(near, hash_(ju, jv, 3, seed), who); a = np.minimum(a, d)
    return b-a, who
tri = lambda t: 2*np.abs(2*(t-np.floor(t+.5)))-1          # a saw between -1 and 1
def strands(a, b, r, turn_, n): c = np.abs(np.cos(n/2*(np.arctan2(b, a)-turn_)))**.75; return np.hypot(a, b)-r*(.80+.25*c), c
def sculpt(f, lo, hi, cell, block=8):
    """the surface of a distance function, looked at closely only where it is near. Gives points and faces"""
    lo = np.array(lo, float); n = np.ceil((np.array(hi)-lo)/cell/block).astype(int); g = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), -1).reshape(-1, 3); w = block*cell; d = np.concatenate([f(lo+(q+.5)*w) for q in np.array_split(g, max(1, len(g)//60000))]); vol = np.repeat(np.repeat(np.repeat(np.sign(d).reshape(n), block, 0), block, 1), block, 2).astype(np.float32); near = g[np.abs(d) < w*.5*3**.5+.018]; o = np.stack(np.meshgrid(*[np.arange(block)]*3, indexing='ij'), -1).reshape(-1, 3)
    for q in np.array_split(near, max(1, len(near)//500)): i = (q[:, None]*block+o[None]).reshape(-1, 3); vol[i[:, 0], i[:, 1], i[:, 2]] = f(lo+i*cell)
    V, T, _, _ = marching_cubes(vol, 0., spacing=(cell,)*3); V = V.astype(float)+lo; T = T.astype(np.int64); return V, T if np.einsum('ij,ij->', V[T[:, 0]], np.cross(V[T[:, 1]], V[T[:, 2]])) > 0 else T[:, ::-1]
def part(name, V, T, tris, texel=1., spec=.5):
    n = len(V); p = Part(name, tris=tris, texel=texel, spec=spec, data=dict(S=V.copy(), P=V.copy(), F=T, C=np.zeros((len(T), 3, 2)), col=np.full((n, 3), .5), rou=np.full(n, .9), met=np.zeros(n), base=np.full((8, 8, 3), .5, np.float32), mr=np.tile(np.float32([.5, .9, 0]), (8, 8, 1)))); p.bone = p.binder = None; return p
# ---------------------------------------------------------------- leaves
# half of an outline: (how far along the leaf, how wide there), as shares of its length. And where the triangles meet the middle rib
HOLLY = np.array([(0, .035), (.15, .270), (.23, .205), (.42, .335), (.52, .235), (.72, .185), (1., 0)]), np.array([0, .23, .52, 1.])
SAW = np.array([(0, .045), (.10, .155), (.155, .135), (.27, .250), (.325, .205), (.45, .285), (.505, .220), (.62, .245), (.67, .170), (.79, .155), (.83, .100), (1., 0)]), np.array([0, .155, .325, .505, .67, .83, 1.])
MAPLE = np.array([(0, .030), (.05, .330), (.18, .200), (.40, .520), (.44, .190), (.68, .215), (.72, .110), (1., 0)]), np.array([0, .18, .44, .72, 1.])
AUTUMN = [col_(.085, .230, .050), col_(.165, .420, .080), col_(.360, .600, .120), col_(.920, .660, .140), col_(.870, .350, .070), col_(.600, .095, .050)]
def painted(t, w, ww, size, fall, hues, low):
    """the colours of a leaf: along it from hues[0] to hues[5], a light rib, veins that run into the teeth. low: which points lie on its pale under side"""
    hue = np.clip(t+.10*np.abs(w)+.07*np.sin(t*23+w*5+size*90)-.02, 0, 1); stops = np.interp(fall, [0, .5, 1], [1.02, .80, .36]); pos = np.array([0, .22, .50, .80, .93, 1.])*np.array([1, 1, 1, stops, stops, stops])+(1-np.array([1, 1, 1, stops, stops, stops]))*np.array([0, 0, 0, .12, .30, .45]); pos = np.maximum.accumulate(pos+np.arange(6)*1e-4); C = np.stack([np.interp(hue, pos, [a[i] for a in hues]) for i in range(3)], 1)
    rib = np.exp(-(np.abs(ww)/.016)**2); vein_ = np.exp(-((tri(t*5.2-np.abs(ww)*3.6)+1)/.30)**2)*step(np.abs(ww), .015, .05); C = C*(1+.55*rib+.26*vein_-.14*np.abs(w)**3)[:, None]; C[low] = mix_(C[low], C[low].mean(1, keepdims=True)*col_(1.02, 1.25, .66), .35)*1.12; return C
def woven(shape):
    """points and triangles of one side of a flat leaf"""
    OUT_, MID = shape; pts = np.array([(t, 0.) for t in MID]+[(t, w) for t, w in OUT_[:-1]]+[(t, -w) for t, w in OUT_[:-1]]); nm, no = len(MID), len(OUT_)-1; T = []
    for sd in (0, 1):
        o_ = [nm+sd*no+i for i in range(no)]+[nm-1]; i = j = 0
        while i < nm-1 or j < no:
            if j < no and (i == nm-1 or pts[o_[j+1]][0] <= (MID[i+1]+MID[i])/2+.04): t_ = (i, o_[j], o_[j+1]); j += 1
            else: t_ = (i, o_[j], i+1); i += 1
            if len(set(t_)) == 3: T.append(t_ if sd == 0 else t_[::-1])
    return pts, np.array(T)
class Leaves:
    """add leaves with `leaf`, then `part` makes one part of them all. tags: what was given with each leaf, and how far along it every one of its points lies"""
    def __init__(s, rng, dense=1500): s.rng, s.dense, s.V, s.F, s.S, s.N, s.C, s.tags = rng, dense, [], [], [], [], [], []
    def leaf(s, at, d, up, size, bend, wide=1., fall=0., tag=None, curl=.0, shape=HOLLY, hues=AUTUMN, round_=None, dense=None):
        """at: where it grows, d: which way, up: its upper side. bend: how far its tip has turned down, in degrees. fall: 0 green to 1 deep autumn. round_: the radius of what it lies on, so that a wide leaf bends round a hip"""
        OUT_, MID = shape; outline = lambda t: np.interp(t, OUT_[:, 0], OUT_[:, 1]); d = unit(v3(*d)); up = unit(v3(*up)-d*(v3(*up)@d)); side = np.cross(d, up); h = math.radians(bend); o = v3(*at)
        def place(t, w):
            a = h*t; k = np.where(np.abs(h) < 1e-3, t, np.sin(a)/max(abs(h), 1e-3)*np.sign(h) if abs(h) > 1e-3 else t); j = (1-np.cos(a))/h if abs(h) > 1e-3 else 0*t; fold = .32*np.abs(w)-.55*w*w; x = w*wide; dip = 0*w
            if round_: q = x*size/round_; x, dip = np.sin(q)*round_/size, (1-np.cos(q))*round_/size; fold = fold*.45
            return o+size*(k[:, None]*d-j[:, None]*up+x[:, None]*side+(fold-dip)[:, None]*(np.cos(a)[:, None]*up+np.sin(a)[:, None]*d)+(curl*w*t)[:, None]*up)
        n0 = sum(len(v) for v in s.V); pts, T = woven(shape); V = place(pts[:, 0], pts[:, 1])
        q = V[T]; nn = np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0]).sum(0); T = T if nn@up > 0 else T[:, ::-1]; k = len(V); th = size*.006+.0012; V2 = V-unit(up+d*.2)*th; s.V.append(np.concatenate([V, V2])); s.F.append(np.concatenate([T, T[:, ::-1]+k])+n0); s.tags.append((np.r_[pts[:, 0], pts[:, 0]], tag))
        # the finer cloud: colours along the leaf, a light rib and veins that run into the teeth
        rng = s.rng; m = (dense or s.dense)//(3 if figure.QUICK else 1); t = rng.random(m*2)**.85; w = (rng.random(m*2)*2-1)*1.04; ww = w*outline(t); S = place(t, ww); low = np.arange(m*2) >= m; C = painted(t, w, ww, size, fall, hues, low); a_ = np.sin(h*t)[:, None]*d+np.cos(h*t)[:, None]*up
        if round_: q = ww*wide*size/round_; a_ = np.cos(q)[:, None]*a_+np.sin(q)[:, None]*side
        s.S.append(S-np.where(low, th, 0)[:, None]*unit(up+d*.2)); s.N.append(np.where(low[:, None], -a_, a_)); s.C.append(np.clip(C, 0, 1))
    def lay(s, place, size, fall=0., tag=None, shape=HOLLY, hues=AUTUMN, dense=None, thick=None):
        """a leaf on any surface. place(t, w) says where the point goes that lies t along the leaf and w beside its rib, both as shares of its length. Its upper side is the one from which t runs up and w to the left"""
        OUT_ = shape[0]; outline = lambda t: np.interp(t, OUT_[:, 0], OUT_[:, 1]); e = 2e-3; way = lambda t, w: unit(np.cross(place(t, w+e)-place(t, w-e), place(t+e, w)-place(t-e, w))); th = size*.006+.0012 if thick is None else thick; n0 = sum(len(v) for v in s.V); pts, T = woven(shape); V, N = place(pts[:, 0], pts[:, 1]), way(pts[:, 0], pts[:, 1])
        q = V[T]; nn = np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0]).sum(0); T = T if nn@N.sum(0) > 0 else T[:, ::-1]; k = len(V); s.V.append(np.concatenate([V, V-N*th])); s.F.append(np.concatenate([T, T[:, ::-1]+k])+n0); s.tags.append((np.r_[pts[:, 0], pts[:, 0]], tag))
        rng = s.rng; m = (dense or s.dense)//(3 if figure.QUICK else 1); t = rng.random(m*2)**.85; w = (rng.random(m*2)*2-1)*1.04; ww = w*outline(t); low = np.arange(m*2) >= m; N = way(t, ww); s.S.append(place(t, ww)-N*np.where(low, th, 0)[:, None]); s.N.append(np.where(low[:, None], -N, N)); s.C.append(np.clip(painted(t, w, ww, size, fall, hues, low), 0, 1))
    def part(s, name='leaves', texel=.72, spec=.55):
        V, T = np.concatenate(s.V), np.concatenate(s.F); p = part(name, V, T, len(T)+9, texel, spec); p.donor = p; p.donorS = np.concatenate(s.S); p.donorN = unit(np.concatenate(s.N)); q = np.concatenate(s.C); p.donorC = np.c_[q, np.full(len(q), .5), np.full(len(q), .62), np.zeros(len(q))].astype(np.float32); p.col = p.donorC[cKDTree(p.donorS).query(V)[1]][:, :3]; say(name, len(s.V), 'with', len(T), 'triangles'); return p
# ---------------------------------------------------------------- the levels for further away
def levels(rec, groups):
    """A body with many small or thin things on it (a mantle of leaves, a skirt of panels, the cord of a lantern): cut down together those would go first, and from a dozen metres it would stand there bare, or so stiff that it comes through its own cloth. So each group is cut on its own.
    groups: (names of the parts, triangles in the middle level, triangles in the far level); the group without names is everything else. Saves the figure anew"""
    from far import cut, torn, relay, lost, tri
    V, N, U = (np.asarray(rec[k], np.float32) for k in 'VNU'); f0 = tri(rec['lods'][0]); who = rec['who'][f0[:, 0]]; left = np.ones(len(f0), bool); A = np.concatenate([N*.5, U*2.], 1).astype(np.float32); mid, away = [], []
    for names, m_, a_ in sorted(groups, key=lambda g: not g[0]): m = left & (np.isin(who, [rec['parts'].index(n) for n in names]) if names else True); left &= ~m; q = f0[m]; mid.append(figure.chainlods(V, N, U, q, (len(q), m_))[1]); away.append(cut(V, A, q.astype(np.uint32).ravel(), a_)); say('level of', names or 'all else', len(q), len(mid[-1])//3, len(away[-1])//3)
    rec['lods'][1], rec['lods'][2] = np.concatenate(mid).astype(np.uint32), np.concatenate(away).astype(np.uint32); relay(rec, torn(rec)[0], say); say('levels', [len(l)//3 for l in rec['lods']], 'lost', [round(lost(rec, l), 2) for l in (1, 2)], 'torn', round(torn(rec)[2], 3)); pickle.dump(rec, open(f'{figure._P.OUT}/{rec["name"]}.pkl', 'wb')); return rec
