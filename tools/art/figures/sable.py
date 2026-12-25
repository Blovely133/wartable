"""Sable, the Nightblade: a hooded assassin behind a smooth black mask with two glowing slits for eyes, black leather, torn violet cloth, and a curved dagger in each fist."""
import sys, os, inspect, heapq, pickle; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import figure
from figure import *
from far import far, lost
from skimage.measure import marching_cubes
from scipy.sparse.csgraph import dijkstra
from embreex import rtcore_scene as rtcs
from embreex.mesh_construction import TriangleMesh
from scipy.interpolate import CubicSpline
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
E22 = np.eye(len(BONES), dtype=np.float32); of = lambda n: E22[IDX[n]]; interp = np.interp
VIO = .88          # how much of its brightness the violet cloth keeps
F = Figure('sable', 1.78, 'f'); b = F.body('body.glb', skull=.98, tris=8100); b.S[:, 2] += .068; F.dz += .068; b.P = b.S.copy(); b.views(F.lib)          # the cloth behind her pulls the automatic centring forward
F.fit(neck_01=(0, 1.505, -.034), Head=(0, 1.572, -.012)); F.proof(); b.weigh()
# ==== 1 tools
def keepviews(p):
    """which picture paints what was settled while the sculpt was whole; this carries it along when points are thrown away"""
    old = p.drop
    def drop(bad): u = old(bad); p.vw = {k: w[u] for k, w in p.vw.items()}; return u
    p.drop = drop; return p
def match(p):
    """the sculpt's own paint is redder and brighter than the pictures. Fits it to them where both are seen, so the places no picture sees agree with the rest"""
    c, w = p.project(p.S, p.normals(p.S, 1), np.arange(len(p.S))); ok = w > .45; full = lambda q: np.c_[q, q**2, np.ones(len(q))]; A = full(p.col[ok].astype(float)); keep = np.vstack([np.eye(3), np.zeros((4, 3))]); X = keep+np.linalg.solve(A.T@A/len(A)+np.eye(7)*2e-3, A.T@(c[ok]-A@keep)/len(A)); say(p.name, 'paint off by', round(float(np.abs(p.col[ok]-c[ok]).mean()), 3), 'then', round(float(np.abs(np.clip(A@X, 0, 1)-c[ok]).mean()), 3)); q = p.base.reshape(-1, 3); q[:] = np.concatenate([np.clip(full(q[i:i+500000])@X, 0, 1).astype(np.float32) for i in range(0, len(q), 500000)]); p.col = np.clip(full(p.col)@X, 0, 1); p.vgain = np.ones(3)
def loops(T):
    """the open edges of a mesh, as closed runs of points"""
    e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); _, inv, cn = np.unique(np.sort(e, 1), axis=0, return_inverse=True, return_counts=True); nx = {}; out = []
    for a, c in e[cn[inv.ravel()] == 1].tolist(): nx.setdefault(a, []).append(c)
    while nx:
        s = next(iter(nx)); l = [s]; cur = s
        while cur in nx:
            n = nx[cur].pop()
            if not nx[cur]: del nx[cur]
            if n == s: break
            l.append(n); cur = n
        out.append(np.array(l))
    return out
def sew(p, inside=lambda c: True):
    """closes open edges without new points, like a zip: of all the points on the edge, the two that lie closest together with one between them are joined first"""
    new = []; k = 0
    for l in loops(p.F):
        if len(l) < 3 or not inside(p.P[l].mean(0)): continue
        n = left = len(l); V = p.P[l]; nx, pv, ver, on = [(i+1) % n for i in range(n)], [(i-1) % n for i in range(n)], [0]*n, [True]*n; cost = lambda i: float(np.linalg.norm(V[pv[i]]-V[nx[i]])); h = [(cost(i), i, 0) for i in range(n)]; heapq.heapify(h); k += 1
        while left > 2:
            _, i, v = heapq.heappop(h)
            if not on[i] or v != ver[i]: continue
            a, c = pv[i], nx[i]; new.append((l[c], l[i], l[a])); on[i] = False; nx[a], pv[c] = c, a; left -= 1
            for j in (a, c): ver[j] += 1; heapq.heappush(h, (cost(j), j, ver[j]))
    if new: new = np.array(new); uv = p.C[np.unique(p.F.ravel(), return_index=True)[1]//3, np.unique(p.F.ravel(), return_index=True)[1] % 3]; at = np.unique(p.F.ravel()); full = np.zeros((len(p.S), 2)); full[at] = uv; p.F = np.concatenate([p.F, new]); p.C = np.concatenate([p.C, full[new]]); p._A = None
    say(p.name, 'sewed', k, 'edges with', len(new), 'faces')
def split(p, m, name, tris, texel=1.):
    """cuts points out into a part of their own. It takes the bordering triangles along, so both sides keep the same edge"""
    q = Part(name, tris=tris, texel=texel, data={k: w for k, w in p.__dict__.items() if k not in ('name', 'tris', 'texel', '_A', 'drop')}); keepviews(q); q.drop(~(m | (p.links()@m.astype(np.float32) > 0))); p.drop(m); F.parts.append(q); return q
def scraps(p, least): lab, c = p.pieces(); p.drop(c[lab] < least)
def skin(p, inside, rings=8, rounds=120):
    """stretches a smooth skin over every open edge whose middle lies `inside`. Gives the numbers of the new points"""
    first = len(p.S)
    for l in loops(p.F):
        if len(l) < 3 or not inside(p.P[l].mean(0)): continue
        o, k = len(p.S), len(l); c0 = np.arange(k); c1 = np.roll(c0, -1); t = np.repeat(np.arange(1, rings)/rings, k)[:, None]; at = lambda j, c: l[c] if j == 0 else o+(j-1)*k+c; new = [np.stack([at(j, c1), at(j, c0), at(j+1, c0)], 1) for j in range(rings-1)]+[np.stack([at(j, c1), at(j+1, c0), at(j+1, c1)], 1) for j in range(rings-1)]+[np.stack([at(rings-1, c1), at(rings-1, c0), np.full(k, o+(rings-1)*k)], 1)]; new = np.concatenate(new); near = np.r_[np.tile(l, rings-1), l[0]]; uv = p.C[np.nonzero((p.F == l[0]).any(1))[0][0], 0]
        S, P = [np.concatenate([np.tile(V[l], (rings-1, 1))*(1-t)+V[l].mean(0)*t, V[l].mean(0)[None]]) for V in (p.S, p.P)]
        for nm in ('col', 'rou', 'met', 'W', 'tint', 'glow', 'imp'):
            if getattr(p, nm, None) is not None: setattr(p, nm, np.concatenate([getattr(p, nm), getattr(p, nm)[near]]))
        p.S, p.P = np.concatenate([p.S, S]), np.concatenate([p.P, P]); p.vw = {q: np.r_[w, np.zeros(len(S), w.dtype)] for q, w in p.vw.items()}; p.F = np.concatenate([p.F, new]); p.C = np.concatenate([p.C, np.broadcast_to(uv, (len(new), 3, 2))]); p._A = None; A = p.links()[o:]; d = np.asarray(A.sum(1)).ravel()[:, None]
        for V in (p.S, p.P):
            for _ in range(rounds): V[o:] = A@V/d
        say(p.name, 'skin over', k, 'edges at', p.P[l].mean(0).round(3))
    return np.arange(first, len(p.S))
# ==== 2 the body: straight, and rid of everything that gets a better one
# ---- the drawing lights the breastplate like two shining bowls. He has a flat chest: the two plates get an even, angular sheen and keep their seams
def flatten_chest(c):
    H_, W_ = c.shape[:2]; m = np.zeros((H_, W_), np.uint8); half_ = np.array([(192, 190), (205, 160), (250, 118), (330, 178), (420, 236), (429, 250), (429, 366), (400, 378), (335, 404), (290, 412), (240, 402), (201, 375), (173, 337), (165, 300), (180, 240)], float)
    for sg in (0, 1): p = half_.copy(); p[:, 0] = p[:, 0] if sg == 0 else 870-p[:, 0]; cv2.fillPoly(m, [np.int32(np.round((p/3+[520, 290])*16))], 255, shift=4)
    m = cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3), np.uint8)).astype(np.float32)/255, (0, 0), 1.6)[..., None]; py, px = np.mgrid[0:H_, 0:W_].astype(np.float32); X, Y = np.abs(px-665)/92, (py-332)/88; ridge = Y-.34-.30*X; v = np.where(ridge < 0, .215-.05*Y-.05*X, .132-.03*(Y-.5)); v = cv2.GaussianBlur(v.astype(np.float32), (0, 0), 3.)+.060*np.exp(-(ridge/.045)**2)*np.clip(1.15-X, 0, 1); fine = np.clip(c-cv2.GaussianBlur(c, (0, 0), 4), -.03, .03)*.35; return c*(1-m)+m*np.clip(v[..., None]*np.float32([1., .945, 1.17])+fine, 0, 1)
b.pics[0]['img'] = flatten_chest(b.pics[0]['img'])
match(b); keepviews(b); F.pose(); F.proof(pose='P'); b.tint = np.zeros((len(b.S), 4), np.float32); x, y, z = b.P.T; ax = np.abs(x); h, sa, v = b.hsv(); violet = (h > .66) & (h < .90) & (sa > .42)
rod = (ax < .014) & (np.abs(y-1.358) < .014) & (z > .106); b.P[rod, 2] = .1045; say('rod on the chest pushed in:', int(rod.sum()))
tail = b.soften(b.grow(violet & (y > .5) & (y < .7) & (z < -.10) & (ax > .06), violet & (y < 1.04) & (z < -.02) & (y > .3)), 3) > .5
front = b.grow((y > .55) & (y < .93) & (z > .088) & (ax < .062), (y < 1.0) & (z > .074) & (ax < .105) & (y > .3) & ~((h > .08) & (h < .20) & (sa > .3))); say('tails', int(tail.sum()), 'front strips', int(front.sum()))
b.imp = tail*1.; b.drop(front | (ax > .4285)); scraps(b, 3000); tail = b.imp > .5; b.imp = None
# ==== 3 cloth off, holes shut
x, y, z = b.P.T; tail &= ~((np.abs(x) < .076) & (y > .553) & (y < .885) & (z > -.162)); b.imp = tail*1.; b.drop((b.imp < .5) & (np.abs(x) < .080) & (y > .545) & (y < .89) & (z > -.166) & (z < -.13)); scraps(b, 3000); tails = split(b, b.imp > .5, 'tails', 1500); scraps(tails, 1500); scraps(b, 3000); b.imp = tails.imp = None
tails.drop((np.abs(tails.P[:, 0]) < .0035) & (tails.P[:, 1] < .60)); tails.drop((np.abs(tails.P[:, 0]) < .0035) & (tails.P[:, 1] < .60)); tails.drop((np.abs(tails.P[:, 0]) < .0035) & (tails.P[:, 1] < .60)); tails.drop((np.abs(tails.P[:, 0]) < .0035) & (tails.P[:, 1] < .60)); tails.drop((np.abs(tails.P[:, 0]) < .0035) & (tails.P[:, 1] < .60)); tails.drop((np.abs(tails.P[:, 0]) < .0035) & (tails.P[:, 1] < .60)); tails.drop((np.abs(tails.P[:, 0]) < .0035) & (tails.P[:, 1] < .60)); sew(b, lambda c: abs(c[0]) < .4); sew(tails)
# ---- what was sculpted inside the hood makes room for the mask: a dark hollow. And the hood opens wider, as in the drawing
POLE = v3(0, 1.60, 0); th_ = np.radians([0, 20.5, 32.7, 47, 63.6, 90, 108, 125, 145]); r0_ = np.array([.1055, .0840, .0713, .0672, .0675, .0740, .0865, .0950, .0900]); r1_ = np.array([.1215, .0975, .0872, .0795, .0765, .0820, .0955, .0985, .0900])
def round_(P): q = P-POLE; return np.hypot(q[:, 0], q[:, 1]), np.arctan2(np.abs(q[:, 0]), q[:, 1])
def widen(P): r, t = round_(P); a, c, o = interp(t, th_, r0_), interp(t, th_, r1_), interp(t, th_, [.185, .165, .145, .130, .125, .125, .130, .135, .130]); new = np.where(r < a, r*c/a, np.where(r < o, c+(r-a)*(o-c)/(o-a), r)); w = step(P[:, 2], .030, .062)*(P[:, 1] > 1.49)*step(np.abs(P[:, 0]), .16, .12); k = 1+(new/np.maximum(r, 1e-6)-1)*w; return np.c_[P[:, 0]*k, POLE[1]+(P[:, 1]-POLE[1])*k, P[:, 2]]
n = b.normals(b.P, 1); x, y, z = b.P.T; r, t = round_(b.P); lip = (r > interp(t, th_, r0_)-interp(t, [0, .35, .7, 1.1], [.018, .013, .009, .006])) & (z > interp(y, [1.545, 1.57, 1.60, 1.63, 1.66, 1.69, 1.7055], [.058, .060, .071, .086, .099, .118, .129])-.028)
face = b.grow((np.abs(x) < .012) & (np.abs(y-1.66) < .02) & (z > .03) & (n[:, 2] > .3), (n[:, 2] > -.12) & (y > 1.542) & (y < 1.765) & (np.abs(x) < .078) & (z > .012) & ~lip) | ((r < interp(t, th_, r0_)-.010) & (z > .045) & (y > 1.548) & (y < 1.72))
edge = np.exp(-((r-interp(t, th_, r0_))/.006)**2)*lip; b.P = widen(b.P); say('face taken out:', int(face.sum()), 'points'); b.imp = edge; b.drop(face); scraps(b, 3000); edge = b.soften(b.imp, 2)[:, None]; b.imp = None; A = b.links(); d = 1/np.maximum(np.asarray(A.sum(1)).ravel(), 1)[:, None]; [setattr(b, 'P', b.P+.6*edge*(d*(A@b.P)-b.P)) for _ in range(14)]; print('rims', [(len(l), b.P[l].mean(0).round(3).tolist()) for l in loops(b.F)])
new = skin(b, lambda c: abs(c[0]) < .3); b.tint[new] = (.045, .030, .085, 1)
# ---- the shoulder pieces are steel. Cut along their own grooves into three plates each, which slide over each other like a fan when the arm moves. Places to start from, on four pictures of the left one (yaw, pitch; pixels of 560, .34 m wide, middle at AT)
AT, FR, UP, SI, BA = v3(.19, 1.43, -.04), (0, 0), (0, 60), (90, 10), (180, 10)
SEED = dict(
    A={FR: [(230, 110), (270, 150), (200, 190), (290, 130), (180, 130), (160, 200), (190, 75), (165, 265), (145, 290), (130, 245), (320, 150), (260, 215), (205, 250)], UP: [(220, 200), (250, 130), (270, 250), (175, 110), (165, 200), (165, 280), (130, 415), (165, 400), (310, 120)], SI: [(280, 110), (200, 160), (380, 130), (300, 50), (170, 130), (300, 150), (122, 240)], BA: [(340, 170), (380, 220), (300, 140), (380, 130), (420, 250), (395, 290), (360, 280), (250, 170), (300, 240)]},
    B={FR: [(350, 190), (290, 225), (400, 200), (330, 240), (430, 180), (250, 262)], UP: [(350, 200), (370, 160), (310, 300), (400, 250), (430, 200)], SI: [(300, 190), (380, 190), (200, 220), (300, 220), (420, 240)], BA: [(200, 210), (250, 260), (180, 190), (300, 300), (150, 215), (230, 290), (380, 335)]},
    C={FR: [(380, 260), (330, 290), (430, 270), (300, 300), (440, 300), (400, 370), (465, 265), (300, 315), (370, 345), (240, 300)], UP: [(430, 280), (410, 330), (440, 350), (380, 395)], SI: [(300, 260), (250, 270), (390, 260), (300, 295), (200, 350), (430, 340), (195, 300)], BA: [(150, 280), (200, 330), (120, 260), (140, 380), (180, 390), (250, 370)]},
    sleeve={FR: [(500, 350), (260, 340), (470, 400), (365, 385), (300, 375), (540, 400), (470, 315), (485, 300)], UP: [(500, 250), (530, 330), (520, 200)], SI: [(300, 360), (250, 350), (300, 385), (365, 370), (290, 326), (250, 330), (340, 328)], BA: [(60, 380), (150, 420), (330, 390), (40, 330), (100, 365), (115, 395), (80, 330)]},
    rest={FR: [(100, 200), (60, 250), (60, 330), (180, 340), (200, 420), (110, 260), (40, 160), (20, 240), (140, 320), (180, 310)], UP: [(60, 380), (90, 180), (100, 300), (40, 420), (170, 480)], SI: [(170, 350), (300, 10)], BA: [(500, 200), (450, 400), (480, 330), (440, 330), (500, 100), (430, 420), (380, 400)]})
def ease(p, V, n): A = p.links(); d = 1/np.maximum(np.asarray(A.sum(1)).ravel(), 1)[:, None]; V = V.copy(); [V := .4*V+.6*d*(A@V) for _ in range(n)]; return V
def plates(p):
    """which plate each point belongs to: walking along a plate is cheap, crossing a groove is dear, and every point goes to the seed with the shortest way"""
    n = p.normals(p.S, 0); g = lambda r, d: np.clip(-((p.S-ease(p, p.S, r))*n).sum(1)/d, 0, 1); gr = np.maximum(g(6, .0012), .6*g(30, .0045)+.4*g(90, .007)); T = p.F; e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); L = np.linalg.norm(p.S[e[:, 0]]-p.S[e[:, 1]], axis=1); G = sparse.coo_matrix((L*(1+260*((gr[e[:, 0]]+gr[e[:, 1]])/2)**2)+1e-6, (e[:, 0], e[:, 1])), (len(p.S),)*2).tocsr(); G = G.maximum(G.T); sc = rtcs.EmbreeScene(); TriangleMesh(sc, p.S[T].astype(np.float32)); src, nm = [], []
    for sg in (1, -1):
        for k, vs in enumerate(SEED.values()):
            for (a, q), px in vs.items():
                a, q = math.radians(a), math.radians(q); d = v3(math.sin(a)*math.cos(q), math.sin(q), math.cos(a)*math.cos(q)); r = unit(np.cross((0, 1, 0), d)); u = np.cross(d, r); m = np.array(px)/280-1; O = (AT+.17*(m[:, :1]*r-m[:, 1:]*u)+4*d)*[sg, 1, 1]; D = np.broadcast_to(-d*[sg, 1, 1], O.shape); R = sc.run(O.astype(np.float32), D.astype(np.float32), output=True); ok = R['primID'] >= 0; f = T[R['primID'][ok]]; at = (O+D*R['tfar'][:, None])[ok]; src += f[np.arange(len(f)), ((p.S[f]-at[:, None])**2).sum(2).argmin(1)].tolist(); nm += [k]*len(f)
    x, y, _ = p.S.T; ax = np.abs(x); out = (ax < .085) | (ax > .37) | (y < 1.33) | (y > 1.60) | ((y > 1.44) & (ax < .0985+.30*(y-1.451))) | ((y < 1.415) & (ax < .125)); _, _, s = dijkstra(G, directed=False, indices=np.array(src), min_only=True, return_predecessors=True); m = np.full(len(p.S)+1, 4); m[np.array(src)] = nm; m = m[s]; m[out] = 4; return m
def tuck(p, m, axis, turn_, sink, rows=6):
    """draws the marked edge of a plate further in, under the plate above it: a strip turned about the hinge"""
    for l in sorted(loops(p.F), key=len)[-1:]:
        k = len(l); on = m[l]; i = np.nonzero(on & on[(np.arange(k)+1) % k])[0]; j = (i+1) % k; use = np.unique(np.r_[i, j]); to = np.full(k, -1); to[use] = np.arange(len(use)); o, c, q = len(p.S), len(use), l[use]; a, d = axis; d = unit(d); new = lambda r, w: q[w] if r == 0 else o+(r-1)*c+w; S = []
        for r in range(1, rows+1): t = turn_*r/rows; v = p.S[q]-a; h = (v@d)[:, None]*d; v = (v-h)*(1-(sink[0]+sink[1]/np.maximum(np.linalg.norm(v-h, axis=1, keepdims=True), .02))*(r/rows)**.6); S.append(a+h+v*math.cos(t)+np.cross(d, v)*math.sin(t))
        add_(p, q, S, np.concatenate([np.concatenate([np.stack([new(r, to[j]), new(r, to[i]), new(r+1, to[i])], 1), np.stack([new(r, to[j]), new(r+1, to[i]), new(r+1, to[j])], 1)]) for r in range(rows)])); return np.arange(o, len(p.S))
def add_(p, q, S, f):
    """more points for a part, each like one it has"""
    w = np.tile(q, len(S)); near = np.zeros((len(p.S), 2)); near[p.F.ravel()] = p.C.reshape(-1, 2); near = np.concatenate([near, near[w]])
    for nm in ('col', 'rou', 'met', 'W', 'tint', 'glow', 'imp'):
        if getattr(p, nm, None) is not None: setattr(p, nm, np.concatenate([getattr(p, nm), getattr(p, nm)[w]]))
    p.vw = {a_: np.r_[u, u[w]*0] for a_, u in p.vw.items()}; p.S = np.concatenate([p.S, *S]); p.P = np.concatenate([p.P, *S]); p.F = np.concatenate([p.F, f]); p.C = np.concatenate([p.C, near[f]]); p._A = None
def thick(p, t, ink):
    """gives a sheet a second, smoother side, so it is a plate from below too"""
    n = p.normals(p.S, 12); o = len(p.S); e = np.concatenate([p.F[:, [0, 1]], p.F[:, [1, 2]], p.F[:, [2, 0]]]); _, inv, c = np.unique(np.sort(e, 1), axis=0, return_inverse=True, return_counts=True); r = e[c[inv.ravel()] == 1]; V = ease(p, p.S-n*t, 14); add_(p, np.arange(o), [V], np.concatenate([p.F[:, ::-1]+o, np.stack([r[:, 1], r[:, 0], r[:, 0]+o], 1), np.stack([r[:, 1], r[:, 0]+o, r[:, 1]+o], 1)])); p.tint[o:] = ink
def rims(p, n, keep=0.):
    """irons the ragged open edges a cut leaves"""
    e = np.concatenate([p.F[:, [0, 1]], p.F[:, [1, 2]], p.F[:, [2, 0]]]); _, inv, c = np.unique(np.sort(e, 1), axis=0, return_inverse=True, return_counts=True); r = e[c[inv.ravel()] == 1]; m = len(p.S); A = sparse.coo_matrix((np.ones(len(r)), (r[:, 0], r[:, 1])), (m, m)).tocsr(); A = A+A.T; d = np.asarray(A.sum(1)).ravel(); on = d > 0; V = p.S.copy()
    for _ in range(n): V[on] = .5*V[on]+.5*(A@V)[on]/d[on, None]
    p.S = V
lab = plates(b); say('shoulder plates', {k: int((lab == i).sum()) for i, k in enumerate(SEED)}); SHARE = (.16, .44, .80); pads = []; b.imp = lab.astype(float); last = None
for sd, sg in (('l', 1), ('r', -1)):
    hinge = v3(sg*.120, 1.439, .057), v3(0, -.015, -.212); arm = F.Js[f'upperarm_{sd}'], unit(F.Js[f'lowerarm_{sd}']-F.Js[f'upperarm_{sd}'])
    for k in range(3):
        n = b.normals(b.S, 2); m = (np.rint(b.imp) == k) & (b.S[:, 0]*sg > 0) & (b.soften((n*unit(b.S-v3(sg*.135, 1.425, -.05))).sum(1), 3) > -.12)
        if k == 0: w = b.S-hinge[0]; u_ = w@unit(hinge[1]); m &= ~((np.arctan2(w[:, 0]*sg, w[:, 1]) < -.03) & (u_ > .025) & (u_ < .178))          # a stray arc behind its upper edge
        if k == 2: w = b.S-arm[0]; w = w-(w@arm[1])[:, None]*arm[1]; m &= ~((np.linalg.norm(w, axis=1) < .064) & ((n*unit(w)).sum(1) > .1))
        q = split(b, m, f'plate{k}_{sd}', (420, 250, 340)[k], 1.35); L_, c_ = q.pieces(); q.drop(c_[L_] < c_.max()); edge = q.S.copy(); rims(q, 24)
        c_, w = q.project(q.S, q.normals(q.S, 1), np.arange(len(q.S))); c_ = np.median(np.clip(c_[w > .3], 0, 1), 0); o = len(q.S)
        if k: tuck(q, last.query(edge)[0] < 1e-6, hinge, -sg*math.radians((0, 23, 28)[k]), ((0, 0), (.04, .003), (.13, .010))[k]); q.tint[o:] = np.r_[c_*.9, 1]; [q.S.__setitem__(slice(o, None), q.S[o:]-above[1][i]*(np.clip(((q.S[o:]-above[0][i])*above[1][i]).sum(1)+.0075, 0, .02)*step(d, .035, .025))[:, None]) for _ in range(2) for d, i in [cKDTree(above[0]).query(q.S[o:])]]          # everywhere below the plate above it
        last = cKDTree(edge); q.imp = None; above = q.S[:o].copy(), q.normals(q.S, 3)[:o]; q.back = len(q.S); thick(q, .004, (.052, .045, .070, 1)); q.W = np.tile((1-SHARE[k])*of(f'clavicle_{sd}')+SHARE[k]*of(f'upperarm_{sd}'), (len(q.S), 1)).astype(np.float32); q.P = F.move(q.S, q.W); pads.append(q)
at = np.concatenate([q.S for q in pads]); d, i = cKDTree(at).query(b.S, workers=-1); n = b.normals(b.S, 2); x, y, z = b.S.T; ax = np.abs(x); back = b.soften((n*unit(at[i]-b.S)).sum(1)*(d < .022), 2); b.drop((b.imp < 2.5) | ((back < -.45) | (d < .007)) & (ax > .09) & (ax < .36) & (y > 1.34)); scraps(b, 5000); b.imp = None          # the old inner walls of the hollow shoulder pieces: they turn their back on the plates
new = skin(b, lambda c: .08 < abs(c[0]) < .36 and c[1] > 1.3, 8); b.W[new] = F.bind(b.S[new]); b.P[new] = F.move(b.S[new], b.W[new]); b.tint[new] = (.062, .046, .090, 1)
# ==== 4 the mask: smooth and black, a brow plate over two slits that glow
STRAND = v3(-.0560, 1.6525, .072); r, t = round_(b.P); q = b.soften(((np.linalg.norm(b.P-STRAND, axis=1) < .017) & (r < interp(t, th_, r1_)-.0008))*1., 1) > .3; b.drop(q); scraps(b, 3000); new = skin(b, lambda c: np.linalg.norm(c-STRAND) < .03); b.tint[new] = (.045, .030, .085, 1)          # one strand of the old face still hangs between the hollow and the hood
r, t = round_(b.P); q = b.soften(((np.linalg.norm(b.P-STRAND, axis=1) < .020) & (r < interp(t, th_, r1_)+.0006))*1., 1)[:, None]; A = b.links(); d = 1/np.maximum(np.asarray(A.sum(1)).ravel(), 1)[:, None]; [setattr(b, 'P', b.P+.8*q*(d*(A@b.P)-b.P)) for _ in range(60)]; b.tint[q[:, 0] > .5] = (.045, .030, .085, 1)
x, y, z = b.P.T; r, t = round_(b.P); n = b.normals(b.P, 3); q = b.soften((((n[:, :2]*unit(b.P[:, :2]-POLE[:2])).sum(1) < -.25) & (r < .125) & (y > 1.555) & (y < 1.78) & (z > -.06) & (r < interp(t, th_, r1_)+.03))*1., 2)[:, None]; b.tint = np.where(b.tint[:, 3:] > .9, b.tint, np.concatenate([np.broadcast_to(np.float32([.055, .036, .105]), (len(b.P), 3)), .92*q], 1)).astype(np.float32)          # the inner side of the hood lies in the dark
def smin(a, c, k): h = np.maximum(k-np.abs(a-c), 0)/k; return np.minimum(a, c)-h*h*k*.25
def slot(poly, x, y):
    """distance to the edge of a closed outline, metres, positive inside"""
    q = np.float32(np.asarray(poly)*1e4).reshape(-1, 1, 2); return np.array([cv2.pointPolygonTest(q, (float(a), float(c)), True) for a, c in zip(x.ravel()*1e4, y.ravel()*1e4)]).reshape(x.shape)*1e-4
def mask(cell=.0008):
    X, Y = np.arange(-.0720, .0721, cell), np.arange(1.520, 1.722, cell); x, y = np.meshgrid(X, Y); u = np.sqrt(x*x+.0007**2)-.0005; a = np.abs(x); t = 1.6195-y
    edge = .0382-.33*t; low = smin(.1080-.35*t, .1086+.60*t, .003)-.45*u; low = smin(low, low-1.05*(u-edge), .0025); low = smin(low, .278-4*u, .006); jaw = interp(a, [0, .0163, .0335, .0455, .062, .08], [1.5535, 1.5656, 1.5888, 1.606, 1.6267, 1.650]); low = smin(low, low-5*(jaw-y), .0016)          # cheeks in two facets, meeting in a keel; below the jaw it turns under
    up = .1098-.58*(y-1.6195)-.36*u; up = smin(up, .1545-.30*(y-1.6195)-1.7*u, .005); up = smin(up, .278-4*u, .006); up += .0016*np.exp(-(x/.0034)**2)*step(y, 1.6195, 1.632)*step(y, 1.675, 1.655)          # the brow, with a fine ridge down the nose
    plate = slot([(0, 1.6886), (.036, 1.6640), (.0335, 1.6560), (.0253, 1.6495), (.0196, 1.6425), (.0170, 1.6365), (0, 1.6190), (-.0170, 1.6365), (-.0196, 1.6425), (-.0253, 1.6495), (-.0335, 1.6560), (-.036, 1.6640)], x, y)
    m = step(plate, -.0007, .0009); above = step(y, 1.638, 1.650); base = low*(1-above)+(up-.0022)*above; z = base*(1-m)+np.maximum(up, base)*m
    e = np.array([(51.6, 16.5), (47.8, 17.3), (43.3, 16.2), (33.9, 12.4), (25.3, 6.6), (19.6, 0), (27, -1.5), (37.3, -1.5), (44.2, 3.1), (49.4, 10)])*[.90, .66]*1e-3+[.0012, 1.6432]; eye = np.maximum(slot(e, a, y), -.02); z -= .0022*np.exp(-np.maximum(-eye, 0)/.0045)+.0026*step(eye, -.0007, .0007); V = np.stack([x, y, z], -1).reshape(-1, 3)
    i = np.arange(len(Y)-1)[:, None]*len(X)+np.arange(len(X)-1)[None]; q, r = i.ravel(), i.ravel()+1; s, w = q+len(X), r+len(X); left = (x[:-1, :-1].ravel() < 0)[:, None]; T = np.concatenate([np.where(left, np.stack([q, r, s], 1), np.stack([q, r, w], 1)), np.where(left, np.stack([r, w, s], 1), np.stack([q, w, s], 1))])
    front = step(edge-u, -.001, .0012)*step(y-jaw, -.0004, .0012)*(1-m)*(1-above); side = step(y-jaw, -.0004, .0012)*(1-m)*(1-above)*(1-front)*step(a, .066, .058); keel = np.exp(-(x/.0011)**2)*step(y-jaw, 0, .002)*(1-m)*(1-above); rim = np.exp(-(plate/.0011)**2)*(y < 1.6395)*(a < .0178)
    ink, coal, iron = np.array([.034, .027, .062]), np.array([.076, .071, .100]), np.array([.139, .135, .174]); c = np.broadcast_to(ink, x.shape+(3,)).copy(); mixin = lambda c, k, w: c*(1-w[..., None])+np.asarray(k)*w[..., None]; c = mixin(c, coal, side*.85); top = step(y, 1.565, 1.640); c = mixin(c, coal*(1-.5)+iron*.5, front); c = mixin(c, iron*1.15, front*top*.55)
    c = mixin(c, coal*(.55)+iron*.45, m); c = mixin(c, iron*1.75, m*np.exp(-(x/.0030)**2)*step(y, 1.622, 1.634)*step(y, 1.668, 1.650)*.75); c = mixin(c, iron*1.8, m*np.exp(-((plate-.0012)/.0010)**2)*(y > 1.660)*.5); c = mixin(c, iron*2.4, keel*.7); c = mixin(c, [.62, .61, .70], np.clip(rim, 0, 1)); dusk = interp(y, [1.55, 1.632, 1.650, 1.668, 1.684], [.84, .80, .60, .26, .07]); c = c*dusk[..., None]          # the hood throws its shadow over the brow, down into the dark of the hollow
    hot = np.exp(-np.maximum(-eye, 0)/.0032)*(eye < 0); c = mixin(c, [.26, .05, .46], hot*.60); core = step(eye, .0002, .0030)[..., None]; lit = step(eye, -.0004, .0005); c = c*(1-lit[..., None])+(np.array([.50, .09, .92])*(1-core)+np.array([.70, .36, 1.0])*core)*lit[..., None]
    k = V[:, 2] > .022; T = T[k[T].all(1)]; on = np.unique(T); to = np.cumsum(np.isin(np.arange(len(V)), on))-1; return V[on], to[T], c.reshape(-1, 3)[on], (.46-.10*(front+m)+.5*(1-dusk)).ravel()[on], (lit*(.80+.20*core[..., 0])).ravel()[on]          # what lies deeper than the hollow behind it is not needed
def made(name, V, T, tris, texel, col, rou, bone=None, W=None, met=0., spec=1.):
    """a part that was modelled here: places, faces, and paint, roughness and metal per point"""
    n = len(V); k = lambda q: (np.clip(np.full(n, 1.)*q, 0, 1)*63+.5)/64; ramp = np.linspace(0, 1, 64); mr = np.stack(np.broadcast_arrays(.5, ramp[::-1, None], ramp[None]), -1).astype(np.float32); p = Part(name, tris=tris, texel=texel, spec=spec, data=dict(S=np.asarray(V, float), P=np.asarray(V, float).copy(), F=np.asarray(T, int), C=np.stack([k(met), k(rou)], -1)[T], col=np.asarray(col, float), rou=np.full(n, 1.)*rou, met=np.full(n, 1.)*met, base=np.full((8, 8, 3), .5, np.float32), mr=mr, tint=np.c_[col, np.ones(n)].astype(np.float32))); p.bone = bone; p.binder = None
    if W is not None: p.W = W
    F.parts.append(p); return p
V, T, c, ro, gl = mask(.0012 if QUICK else .0008); mk = made('mask', V, T, 760, 2.4, c, ro, 'Head'); mk.glow = gl; mk.spec = .4          # black, and it hardly shines: what light finds it under the hood would turn it grey
# ==== 5 the arms, modelled here and not sculpted: a gloved fist round the handle, a leather bracer and the dagger. Everything for the LEFT arm, in millimetres from the wrist joint: x to the fingers, y the back of the hand, z to the thumb
f3 = lambda *q: np.array(q, np.float32)
def smax(a, c, k): return -smin(-a, -c, k)
def cone(P, a, c, ra, rb): ab = c-a; q = P-a; t = np.clip(q@ab/(ab@ab), 0, 1); return np.linalg.norm(q-t[:, None]*ab, axis=1)-(ra+(rb-ra)*t)
def ball(P, c, r): return np.linalg.norm(P-c, axis=1)-r
# index, middle, ring and little finger: the knuckle, the lengths of the three bones, how thick at knuckle, middle joint, end joint and tip. ROOT: where the bones of the palm start
BASE = f3((87, 1.5, 24.5), (90.5, 4, 8.0), (86, 2.5, -8.8), (77.5, -1.5, -24.4)); LEN = f3((44, 26, 21), (48, 30, 22), (44.5, 28, 22), (35.5, 21, 19.5)); FAT = f3((9.6, 8.6, 7.7, 6.2), (9.8, 8.8, 7.9, 6.3), (9.4, 8.4, 7.5, 6.0), (8.5, 7.5, 6.7, 5.4)); ROOT = f3((10, 0, 12), (10, 1.5, 4.5), (10, 1, -4), (10, -1, -12)); RR = (15.0, 15.5, 15.5, 14.0)
BAR, WAY, THICK = f3(75, -28., 0), f3(.14, .14, 1), 12.4          # the handle runs through BAR along WAY, a little across the palm, as people hold things. THICK: its radius
THUMB = f3((17, -8, 17), (46, -30, 31), (65, -57.5, 29), (90, -62, 10)); TR = (12.5, 11.0, 9.7, 8.9, 6.6)
def wrap(m, ln, r, bar):
    """bends a finger so that its bones lie against the handle. Gives the direction of each bone, down from straight"""
    p, out = m[:2].astype(float), []; g = (BAR+WAY*m[2])[:2].astype(float)
    for i in range(3): d = g-p; D = np.linalg.norm(d); R = min(D*.999, bar+(r[i]+r[i+1])/2-.5); f = math.atan2(-d[1], d[0]) % (2*math.pi)-math.asin(R/D); f = max(f, out[-1]) if out else f; out.append(f); p = p+ln[i]*np.array([math.cos(f), -math.sin(f)])
    return out
JF = [np.cumsum([BASE[i]]+[l*f3(math.cos(a), -math.sin(a), 0) for l, a in zip(LEN[i], wrap(BASE[i], LEN[i], FAT[i], THICK))], 0).astype(np.float32) for i in range(4)]
backs = lambda J: [unit(np.cross(f3(0, 0, 1), unit(J[i+1]-J[i]))) for i in range(3)]          # which way the back of each finger bone looks
def fingers(P):
    """each of the four fingers by itself: bones, a harder knuckle on every bent joint, soft pads inside"""
    out = []
    for i in range(4):
        J, r, bk = JF[i], FAT[i], backs(JF[i]); tip = J[2]+(J[3]-J[2])*.80; d = cone(P, J[0], J[1], r[0]*.98, r[1]*.98); d = smin(d, cone(P, J[1], J[2], r[1]*.98, r[2]), 2.5); d = smin(d, cone(P, J[2], tip, r[2], r[3]+.7), 2.5)
        for j in (1, 2): d = smin(d, ball(P, J[j]+unit(bk[j-1]+bk[j])*r[j]*.17, r[j]*.97), 4.)
        for j in (0, 1): m = J[j]*.45+J[j+1]*.55; d = smin(d, ball(P, m-bk[j]*r[j+1]*.10, (r[j]+r[j+1])/2*.985), 5.)
        out.append(d)
    return out
def thumb(P): T = THUMB; tip = T[2]+(T[3]-T[2])*.82; d = cone(P, T[1], T[2], TR[1], TR[2]); d = smin(d, cone(P, T[2], tip, TR[2]*.97, TR[4]+1.2), 3.); return smin(d, ball(P, T[2]+f3(-.35, -.85, .4)*1.4, TR[2]*.94), 4.)
def rib(P):
    """how far a place lies beside the nearest of three lines that run from between the knuckles towards the wrist"""
    x, z = P[:, 0], P[:, 2]; t = np.clip((x-18)/62, 0, 1.2); d = np.stack([z-(a+(c-a)*t) for a, c in ((6.5, 16.2), (.5, -.4), (-5.5, -16.5))]); return d[np.argmin(np.abs(d), 0), np.arange(len(x))]
def palm(P):
    d = None; T = THUMB
    for i in range(4): c = cone(P, ROOT[i], BASE[i]-f3(1.5, 0, 0), RR[i], FAT[i, 0]+.4); d = c if d is None else smin(d, c, 7)
    for i in range(4): d = smin(d, ball(P, BASE[i]+f3(-10, -6.5, 0), (8.2, 8.2, 8., 7.4)[i]), 8)          # the pads under the fingers
    d = smin(d, cone(P, f3(16, -7, -13), f3(60, -8, -25), 12.5, 9.5), 9)          # the heel of the hand
    d = smin(d, cone(P, T[0], T[1], 14.5, TR[1]+.8), 9); d = smin(d, cone(P, f3(16, -7, 12), T[0]*.35+T[1]*.65, 13, 11.5), 7); return smin(d, cone(P, f3(62, -4, 21), T[0]*.2+T[1]*.8, 8.5, 7.5), 10)          # the ball of the thumb, and the web between it and the hand
def turned():
    """the hand turns so that the handle comes to lie along z; its middle stays where the hand carries it. Gives the turn and the middle of the grip"""
    z = unit(WAY.astype(float)); y = unit(np.array([0, 1, 0])-z*z[1]); R = np.stack([np.cross(y, z), y, z]); return R.astype(np.float32), R@BAR.astype(float)
TURN, GRIP = turned()
def solid(P0):
    """distance to the glove. P0: as the arm lies; the hand itself is turned a little on the wrist"""
    P = P0@TURN; x, y, z = P.T; X = P0[:, 0]; hand = palm(P); az, ay = (interp(X, (-34, -4, 14, 30, 44), q).astype(np.float32) for q in ((26.5, 26, 27.5, 27, 20), (20.5, 19.5, 18, 13, 6))); q = np.hypot((P0[:, 1]+1)/ay, (P0[:, 2]-.5)/az); wrist = smax((q-1)*np.minimum(ay, az)*np.where(q > 1, 1.1, 1), np.abs(X-4)-37., 4.); hand = smin(hand, wrist, 14)
    for i in range(4): hand = smin(hand, cone(P, JF[i][0], JF[i][0]*.62+JF[i][1]*.38, FAT[i, 0], FAT[i, 0]*.62+FAT[i, 1]*.38), 5.5)
    hand = smin(hand, np.minimum.reduce(fingers(P)), 1.0); hand = smin(hand, cone(P, THUMB[1], THUMB[1]*.6+THUMB[2]*.4, TR[1], TR[1]*.6+TR[2]*.4), 9); hand = hand-.75*np.exp(-(rib(P)/1.35)**2)*step(y, 2, 9)*step(x, 20, 30)*step(x, 80, 70); return smin(hand, thumb(P), .9)
def many(f, P, n=300000): return np.concatenate([f(P[i:i+n]) for i in range(0, len(P), n)], -1)
def fist_shape(cell=.8, lo=(-36, -84, -46), hi=(126, 34, 50)):
    """the surface of the glove: first a coarse look where it is, then fine cells only there"""
    lo = np.array(lo, np.float32); n = np.ceil((np.array(hi)-lo)/cell).astype(int); C = 5; m = n//C+2; G = np.stack(np.meshgrid(*[lo[i]+np.arange(m[i])*cell*C for i in range(3)], indexing='ij'), -1).reshape(-1, 3).astype(np.float32); c = many(solid, G).reshape(m); one = np.ones((C, C, C), np.float32); vol = np.kron(c, one); idx = np.argwhere(np.kron(np.abs(c) < cell*C*1.9, one > 0)); at = lo-cell*(C-1)/2
    vol[tuple(idx.T)] = many(solid, (at+idx*cell).astype(np.float32)); V, T, _, _ = marching_cubes(vol, 0.); V = (at+V*cell).astype(np.float32); a = V[T]; return V, (T if np.einsum('ij,ij->i', a[:, 0], np.cross(a[:, 1], a[:, 2])).sum() > 0 else T[:, ::-1]).astype(int)
def normals(V, T): n = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]); return unit(np.stack([sum(np.bincount(T[:, c], n[:, i], len(V)) for c in range(3)) for i in range(3)], 1)).astype(np.float32)
LEATHER, SHEEN, STEEL, BRIGHT, DARK = f3(.120, .112, .150), f3(.40, .38, .50), f3(.45, .45, .51), f3(.80, .79, .87), f3(.16, .15, .20)
def grain(P, seed=5):
    """the fine unevenness of leather: soft noise of one and three millimetres, about -1 to 1"""
    r = np.random.default_rng(seed); out = 0
    for size, k in ((1.3, .6), (2.8, .4)):
        q = P/size+100.; i = np.floor(q).astype(int); f = q-i; f = f*f*(3-2*f); T = r.random((64, 64, 64)).astype(np.float32); v = 0
        for c in np.ndindex(2, 2, 2): v = v+np.prod([f[:, d] if c[d] else 1-f[:, d] for d in range(3)], 0)*T[tuple((i[:, d]+c[d]) % 64 for d in range(3))]
        out = out+k*(v*2-1)*1.7
    return out
def sewn(pts, gap=.4, n=14):
    """a smooth line through points, slid onto the glove"""
    pts = np.asarray(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; q = np.asarray(CubicSpline(s, pts)(np.arange(0, s[-1], gap)), np.float32)
    for _ in range(n): g = np.stack([solid(q+e)-solid(q-e) for e in np.eye(3, dtype=np.float32)*.5], 1); q = q-solid(q)[:, None]*unit(g)
    return q
def fist_paint(V, T):
    """black leather with enough light and dark on it that every finger can be told apart: colour and roughness per point"""
    N0 = normals(V, T); P, N = V@TURN, N0@TURN; x, y, z = P.T; hi, lo = np.zeros(len(P)), np.zeros(len(P)); bump = lambda c, s: np.exp(-((P-c)**2).sum(1)/(2*s*s)); H = THUMB; pad = unit(f3(-.1, 1, -.15))
    for J, r, bk in [(JF[i], FAT[i], backs(JF[i])) for i in range(4)]+[(H[1:], TR[1:], [-unit(pad-e*(pad@e)) for e in (unit(H[2]-H[1]), unit(H[3]-H[2]))])]:
        for j in range(len(J)-1):
            a, c = J[j], J[j+1]; Ln = np.linalg.norm(c-a); d = (c-a)/Ln; t = (P-a)@d; s = np.linalg.norm(P-a-t[:, None]*d, axis=1); on = step(s, r[j]+4, r[j]+1)*step(t, -3, 3)*step(t, Ln+4, Ln-2); f = N@bk[j]; hi = np.maximum(hi, on*step(f, .35, 1.)*(.30+.12*np.cos((t/Ln-.5)*np.pi*2))); hi = np.maximum(hi, on*step(-f, .45, 1.)*.14)          # the back of each bone catches light, more in its middle; a little on the soft side
            if j: k = unit(bk[j]+bk[j-1]); hi = np.maximum(hi, .55*bump(a+k*r[j]*.95, 4.2)*(N@k > 0)); lo = np.maximum(lo, step(s, r[j]+5, r[j]+2)*np.exp(-(t/1.2)**2)*step(-f, -.25, .5)*.8); w = np.abs(np.abs(t)-4.6); lo = np.maximum(lo, step(s, r[j]+5, r[j]+2)*np.exp(-(w/.8)**2)*step(f, .1, .8)*.34)          # the knuckle; the crease inside; two fine wrinkles over it
    for i in range(4): hi = np.maximum(hi, .46*bump(BASE[i]+f3(1, FAT[i, 0], 0), 6.5))          # the row of big knuckles
    hi = np.maximum(hi, .30*bump(f3(38, -22, 34), 13)); hi = np.maximum(hi, .20*step(N[:, 1], .5, 1.)*step(x, 6, 26)*step(x, 74, 55)); s = np.abs(rib(P)); on = step(N[:, 1], .35, .7)*step(x, 20, 30)*step(x, 80, 72); lo = np.maximum(lo, .55*np.exp(-((s-2.0)/.8)**2)*on); hi = np.maximum(hi, .62*np.exp(-(s/.9)**2)*on)          # the ball of the thumb, the back of the hand, three stitched ribs
    at = lambda i, j, a, side: JF[i][j]+(JF[i][j+1]-JF[i][j])*a+f3(0, 0, side*FAT[i, j]); lines = [[at(0, 0, -.55, 1), at(0, 0, .1, 1), at(0, 0, .8, 1), at(0, 1, .5, 1), at(0, 2, .4, 1), at(0, 2, .9, .7)], [at(3, 0, -.75, -1), at(3, 0, .1, -1), at(3, 0, .8, -1), at(3, 1, .5, -1), at(3, 2, .5, -1)], [f3(66, 2, 32), f3(52, -6, 36), f3(42, -18, 41), f3(36, -30, 38), f3(32, -38, 26), f3(36, -34, 12), f3(46, -28, 6), f3(56, -20, 4)]]
    for l in lines: q = sewn(np.array(l)@TURN.T); dd, j = cKDTree(q).query(V); e = step(np.minimum(j, len(q)-1-j)*.4, 0, 7); lo = np.maximum(lo, .68*e*np.exp(-(dd/.75)**2)); hi = np.maximum(hi, .30*e*np.exp(-((dd-1.7)/.7)**2)); hi = np.maximum(hi, .55*e*np.exp(-(((j*.4) % 3.4-1.7)/.75)**2)*np.exp(-((dd-2.1)/.55)**2))          # seams: a dark line, swollen edges, light stitches
    shut = sum(np.clip(1-many(solid, V+N0*q)/q, 0, 1)*w for q, w in ((2.5, .30), (6., .40), (12., .30))); gr = grain(V); hi = np.clip(hi+.035*gr, 0, 1); c = LEATHER+(SHEEN-LEATHER)*hi[:, None]; c = c*(1+.09*gr[:, None]); c = c*(1-.70*lo[:, None])*(1-.80*step(shut, .06, .72))[:, None]; return np.clip(c, 0, 1), .62-.10*hi+.12*gr          # shut: how closed in a place is, so the gaps between the fingers are dark
# ---- the bracer, turned like a pot round the forearm and embossed: a silver rim at the elbow, a leather body with a silver Y and rivets, a band at the wrist and a flared cuff
AT = np.array([-240, -207, -179, -159, -139, -119, -99, -79, -59, -39, -14, 0.]); RY = np.array([54, 52.4, 47.6, 43.8, 40.4, 37.2, 34.6, 32.6, 31.7, 32., 33.4, 33.4]); RZ = np.array([56, 54.4, 48.6, 44.8, 41.8, 39.2, 37., 35., 33.8, 33.2, 33.2, 33.2]); CY = np.array([-2.5, -2.4, -2., -1., -1.3, -1.6, -1.6, -1.8, -1.8, -1.4, -.4, 0]); CZ = np.array([9, 8, 4., 1.6, .8, 0, .4, .4, -1., -2., -1., -.5]); arm = lambda u, A: np.interp(u, AT, A)
# its outline from the elbow to the wrist: place, how far outside the forearm's own shape (or, for the first and last points, how thick), and what it is made of: 0 dark inside, 1 leather, 2 silver
INNER = [(-250, 22), (-236, 33), (-222, 39), (-217, 41), (-216, 50)]; END = [(-27, 24), (-27.5, 12), (-27.6, .5)]; BODY = (-206.5, -44.)
RIM = [(-218, 1.0, 0), (-228, 1.6, 0), (-234.5, 2.4, 0), (-236.6, 4.2, 2), (-236.2, 6.4, 2), (-234, 7.6, 2), (-231.4, 7.4, 2), (-229.8, 5.9, 2), (-228.4, 5.3, 2), (-222, 4.9, 2), (-215.5, 4.2, 2), (-214.2, 4.9, 2), (-212.4, 5.4, 2), (-210.4, 4.9, 2), (-209.2, 3.2, 2), (-208.4, 1.0, 1), (-207.4, 0, 1)]
BAND = [(-43.4, 0, 1), (-42.8, 1.7, 1), (-41.6, 2.6, 1), (-39.6, 2.9, 1), (-30, 2.7, 1), (-22, 3.1, 1), (-17.5, 4.3, 1), (-13.8, 6.6, 1), (-12.4, 8.2, 2), (-11.4, 9.6, 2), (-9.8, 10.2, 2), (-8.3, 9.3, 2), (-8.4, 7.6, 2), (-10.4, 5.8, 0), (-14.5, 2.4, 0), (-20, .2, 0), (-25, -1.5, 0)]
def emboss(u, th):
    """height in millimetres and what it is made of, on the leather body. th: the way round, 0 = the back of the hand, +90 = the thumb. The same picture is on the inner side of the arm"""
    a = (np.degrees(th)+90) % 180-90; t = (u-BODY[0])/(BODY[1]-BODY[0]); s = np.radians(a)*interp(u, AT, (RY+RZ)/2); g = np.abs(s); t0 = .30; half = np.where(t < t0, 34*np.clip((t0-t)/t0, 0, 1)**1.25, 0.); y = np.abs(g-half); wide = interp(t, (0, .06, t0, 1), (3.4, 3.2, 2.5, 2.1)); ridge = np.clip(1-(y/wide)**2, 0, 1)**.5*1.9*step(t, 1.0, .985)          # the Y: a raised line that splits towards the rim. t: 0 at the rim, 1 at the wrist
    inside = (t < t0)*step(g-half, -.4, -2.4); edge = interp(t, (0, .10, .30, .55, 1), (46, 41, 27.5, 21, 18.5)); up = step(g-edge, 1.1, -1.1); lip = np.exp(-((g-edge+2.1)/1.1)**2); q = 1.7*up+.7*lip*up+ridge-.5*inside; met = np.where(inside > .5, 1., 0.); riv = np.zeros_like(u)          # the plate that carries it, with a thickened border
    for rt, rs in ((.93, 9.5), (.36, 16.), (.72, 28.), (.17, 48.)): d = np.hypot((t-rt)*(BODY[1]-BODY[0]), g-rs); q = q+np.clip(1-(d/2.5)**2, 0, 1)**.5*1.5-.35*np.exp(-((d-3.1)/.7)**2); riv = np.maximum(riv, (d < 2.6)*1.)
    return q, np.maximum(met, riv), dict(ridge=ridge/1.9, lip=lip*up, crack=np.exp(-((g-edge-.6)/1.0)**2), rivet=riv, inside=inside)
def bracer_shape(n=300, fine=1.):
    """points, faces, material, which points lie on the embossed body, and the way round of each"""
    seg = lambda q, m: np.concatenate([np.linspace(q[i], q[i+1], max(2, int(np.ceil(np.linalg.norm(np.array(q[i+1][:2])-np.array(q[i][:2]))/(m*fine)))+1))[:-1] for i in range(len(q)-1)]+[np.array(q[-1:])]); th = np.arange(n)/n*2*np.pi; rows, mats, on = [], [], []
    def ring(u, ry, rz, m, o=0): rows.append(np.stack([np.full(n, u), arm(u, CY)+ry*np.cos(th), arm(u, CZ)+rz*np.sin(th)], 1)); mats.append(np.full(n, 1.)*m); on.append(o)
    for u, r in seg(INNER, 4.): ring(u, r, r, 0)
    for u, o, m in seg(RIM, .8): ring(u, arm(u, RY)+o, arm(u, RZ)+o, m)
    for u in np.arange(BODY[0], BODY[1], .9*fine): q, m, _ = emboss(np.full(n, u), th); q = q*step(u, BODY[0], BODY[0]+2.)*step(u, BODY[1], BODY[1]-2.); ring(u, arm(u, RY)+q, arm(u, RZ)+q, 1+m, 1)
    for u, o, m in seg(BAND, .8): ring(u, arm(u, RY)+o, arm(u, RZ)+o, m)
    for u, r in seg(END, 4.): ring(u, r, r, 0)
    V = np.concatenate(rows).astype(np.float32); k = len(rows); i, j = np.arange(k-1)[:, None]*n, np.arange(n)[None]; q, r = (i+j).ravel(), (i+(j+1) % n).ravel(); one = np.repeat(np.sin(2*(j+.5)/n*2*np.pi) > 0, k-1, 0).ravel()[:, None]; T = np.concatenate([np.where(one, np.stack([q, q+n, r], 1), np.stack([q, q+n, r+n], 1)), np.where(one, np.stack([r, q+n, r+n], 1), np.stack([q, r+n, r], 1))]); way = np.tile(th, k)
    for row, first in ((0, 1), (k-1, 0)): c = len(V); V = np.vstack([V, V[row*n:(row+1)*n].mean(0)]); a, d = row*n+np.arange(n), row*n+(np.arange(n)+1) % n; T = np.vstack([T, np.stack([np.full(n, c), a, d] if first else [np.full(n, c), d, a], 1)]); way = np.append(way, 0)
    a = V[T]; T = T if np.einsum('ij,ij->i', a[:, 0], np.cross(a[:, 1], a[:, 2])).sum() > 0 else T[:, ::-1]; return V, T.astype(int), np.round(np.append(np.concatenate(mats), [0, 0])).astype(int), np.append(np.repeat(on, n), [0, 0]).astype(bool), way
def bracer_paint(V, T, m, on, way):
    N = normals(V, T); u = V[:, 0]; n = len(V); _, _, ln = emboss(u, way); hi = np.where(on, np.maximum(.62*ln['lip'], .45*ln['ridge']), 0.); lo = np.where(on, .75*ln['crack'], 0.); hi = np.maximum(hi, np.where(m == 1, .07+.13*(.5+.5*np.sin(np.degrees(way)*.06+1.2)), 0)); edge = np.exp(-((u+42)/1.2)**2)+np.exp(-((u+12.6)/1.4)**2); hi = np.maximum(hi, np.where(~on & (m == 1), .5*np.clip(edge, 0, 1), 0)); lo = np.maximum(lo, np.where(m == 1, .7*np.exp(-((u+44.4)/1.3)**2)+.7*np.exp(-((u+206.6)/1.6)**2), 0))
    gr = grain(V, 7)*(m == 1); c = LEATHER+(SHEEN-LEATHER)*np.clip(hi+.03*gr, 0, 1)[:, None]; c = c*(1+.08*gr)[:, None]*(1-.72*np.clip(lo, 0, 1))[:, None]
    # silver: a bright streak, a dark band beside it and light from below
    v = interp(N[:, 1]*.8+N[:, 0]*.35, [-1, -.7, -.42, -.1, .2, .45, .68, .85, 1.], [-.5, .15, -.35, -.75, -.1, .35, .95, .6, .2])[:, None]; s = np.where(v > 0, STEEL+(BRIGHT-STEEL)*v, STEEL+(DARK-STEEL)*-v); s = np.where((on & (ln['inside'] > .5) & (ln['rivet'] < .5))[:, None], s*(.50+.25*np.clip(ln['ridge'], 0, 1)[:, None]), s); s = np.where((on & (ln['rivet'] > .5))[:, None], STEEL*1.25, s); c = np.where((m == 2)[:, None], s, np.where((m == 0)[:, None], np.where((u < -218.5) & (np.hypot(V[:, 1]-arm(u, CY), V[:, 2]-arm(u, CZ)) < 41), 1-step(u, -240, -221), 0.)[:, None]*(np.array([.205, .118, .255])-f3(.030, .026, .042))+f3(.030, .026, .042), c)); return np.clip(c, 0, 1), np.where(m == 2, .30, .48), (m == 2)*1.          # the funnel inside the elbow end has the colour of the sleeve: where a straight arm pushes it through, it looks like more sleeve
# ---- the dagger, put straight
LONG = .52          # metres for one unit of the sculpt: .45 from the middle of the fist to the point, .10 to the end of the pommel
def straight(V):
    """points of the sculpted dagger: handle slim and along z through the origin, the blade in the x-z plane with its cutting edge away from the wrist (+x) and its point curving back to the wrist. For the left hand"""
    mid, n, h = v3(.0826, -.2452, .1338), unit(v3(.165, .522, .837)), v3(-.075, .862, -.501); Z = unit(h-n*(h@n)); X = np.cross(Z, n); x, y, z = ((V-mid)@np.stack([X, -n, Z]).T).T; x = (x-.001)*interp(z, (-.20, -.112, -.088, .068, .10, .16, .22), (.84, .80, .73, .73, .84, .88, 1.)); y = (y-.002)*interp(z, (-.2, -.088, .068, .12), (.92, .93, .93, 1.)); z = z+.020*step(z, -.03, -.085)          # its own axes were measured on the blade and the black grip; the handle ends just below the little finger
    q = np.linspace(-.3, 1., 1301); a = np.radians(5.5)*step(q, .10, .24); cx, cz = np.cumsum(np.sin(a))*.001, np.cumsum(np.cos(a))*.001; i = np.searchsorted(q, 0.); cx -= cx[i]; cz -= cz[i]; t = interp(z, q, a); return np.stack([interp(z, q, cx)+x*np.cos(t), y, interp(z, q, cz)-x*np.sin(t)], 1)*LONG          # the blade starts out a little straighter
JL, JR = F.D['hand_l'].copy(), F.D['hand_r'].copy(); gripL = JL+GRIP/1000; gripR = JR+GRIP/1000*[-1, 1, 1]; two = lambda a, c, w: a[None]*(1-w[:, None])+c[None]*w[:, None]
V, T = fist_shape(1.2 if QUICK else .8); c, ro = fist_paint(V, T); fist = made('fist', V/1000+JL, T, 2000, 2.6, c, ro, W=two(of('lowerarm_l'), of('hand_l'), step(V[:, 0], -8, 26)), spec=.95); say('glove', len(V), 'points')
V, T, m, on, way = bracer_shape(200 if QUICK else 300, 1.5 if QUICK else 1.); c, ro, met = bracer_paint(V, T, m, on, way); brace = made('bracer', V/1000+JL, T, 760, 1.9, c, ro, 'lowerarm_l', met=met, spec=.95); say('bracer', len(V), 'points')
F.bone('weapon', 'hand_r', gripR); F.bone('weapon2', 'hand_l', gripL); W3 = f'{GEN}/weapons'; dag = Part('dagger', f'{W3}/w_sable.glb', 720, 2.0); dag.P = straight(dag.S)+gripL; dag.bone = 'weapon2'; dag.binder = None; dag.views(W3, prefix='w_sable_'); F.parts.append(dag); tip = dag.P[np.argmax(dag.P[:, 2])]; say('dagger from', (dag.P[:, 2].min()-gripL[2]).round(3), 'to', (tip-gripL).round(3))
# ==== 6 a flat chest, and what hangs
x, y, z = b.P.T; n = b.normals(b.P, 1); g = .005; q = (n[:, 2] > .2) & (z > .02) & (np.abs(x) < .20) & (y > 1.18) & (y < 1.50); ix, iy = ((x[q]+.20)/g).astype(int), ((y[q]-1.18)/g).astype(int); most = np.zeros((66, 82)); np.maximum.at(most, (iy, ix), z[q]); have = most > 0; most = cv2.dilate(most.astype(np.float32), np.ones((3, 3), np.uint8)); most[most == 0] = .03; most = gaussian_filter(most, 1.6); gx, gy = np.meshgrid(-.20+(np.arange(82)+.5)*g, 1.18+(np.arange(66)+.5)*g); wide = interp(gy, [1.24, 1.26, 1.35, 1.42], [.125, .128, .155, .165]); flat_ = interp(gy, [1.18, 1.24, 1.28, 1.34, 1.40, 1.44, 1.50], [.094, .098, .103, .104, .103, .099, .09])-.05*np.clip(np.abs(gx)/wide, 0, 1.2)**2.5+.0055*np.exp(-((np.abs(gx)-.068)/.042)**2-((gy-1.362)/.040)**2)
k = np.clip(flat_/most, .6, 1.12)*(1-step(np.abs(gx), .125, .155))+step(np.abs(gx), .125, .155); k = 1+(k-1)*step(gy, 1.215, 1.285)*step(gy, 1.455, 1.405); k = gaussian_filter(k, 1.); at_ = lambda A: map_coordinates(A, [(y-1.18)/g-.5, (x+.20)/g-.5], order=1, mode='nearest'); on = (np.abs(x) < .19) & (y > 1.185) & (y < 1.50) & (z > 0); say('chest pushed in by up to', round(float((z*(1-at_(k)))[on].max()*1000), 1), 'mm'); b.P[on, 2] = (z*(1+(at_(k)-1)*step(z, 0, .035)))[on]
# ---- the hood goes with the head. Whatever is tied to the head is hidden for the player inside
x, y, z = b.P.T; hood = (np.abs(x) < interp(y, [1.47, 1.52, 1.56], [.11, .135, .150])) & (y > 1.47); k = (step(y, 1.482, 1.556)*hood)[:, None]; b.W = b.W*(1-k)+k*of('Head')
# ---- hand-overs between bones, evened out over a wider stretch: collar, crotch, knees, ankles, and where the hip plates come out from under the belt. No arm pulls at the collar
def calm(p, m, soft, rounds):
    A = p.links(); d = 1/np.maximum(np.asarray(A.sum(1)).ravel(), 1)[:, None]; m = p.soften(m, soft)[:, None]
    for _ in range(rounds): p.W = p.W+.7*m*(d*(A@p.W)-p.W)
ax = np.abs(x)
for sd in 'lr': k = b.W[:, IDX['upperarm_'+sd]]*step(ax, .165, .125)*(y > 1.40); b.W[:, IDX['upperarm_'+sd]] -= k; b.W[:, IDX['clavicle_'+sd]] += k
calm(b, (ax > .05) & (ax < .17) & (y > 1.45) & (y < 1.565), 8, 120); calm(b, (ax < .065) & (y > .84) & (y < .985) & (z < .07), 8, 160); calm(b, (y > .47) & (y < .64), 8, 60); calm(b, (y > .05) & (y < .12) & (z < -.02), 5, 30); calm(b, (ax > .04) & (y > .89) & (y < .985) & (z > .02), 5, 60); b.W = (b.W/b.W.sum(1, keepdims=True)).astype(np.float32)
# ---- the torn cloth in front, cut out of the drawing. Its top reaches up under the belts, where the drawing shows only belts: there the cloth from below is mirrored upwards. It slips behind the slanting belt just above the belt's lower edge
X0, X1, Y0, Y1 = 560, 780, 560, 1030; art = cv2.imread(f'{F.lib}/front.png')[Y0:Y1, X0:X1]; art = cv2.resize(art, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC); hh, ww = art.shape[:2]; pts = lambda q: np.int32(np.round((np.array(q, float)-[X0, Y0])*3*8))
OUT = [(612, 572), (611, 605), (609, 650), (608, 700), (608, 830), (608.5, 925), (609, 940), (613, 948), (618, 951), (624, 957), (625.5, 949), (622, 940), (625.5, 934), (627, 925), (627.8, 904), (630.5, 906), (634, 922), (638.5, 940), (640, 952), (643, 961), (648, 965), (654, 963), (655.5, 970), (655, 979), (659, 984), (665, 989), (668, 996), (669.5, 1003), (673, 1012), (676, 1006), (677.5, 996), (676, 988), (680.5, 984), (678, 973), (680, 960), (679, 944), (681, 929), (680, 914), (683, 899), (684, 880), (685, 859), (687, 865), (690, 858), (693, 867), (696, 857), (700, 868), (702, 900), (702.5, 925), (704, 938), (707, 947), (710, 937), (713, 929), (717, 933), (720, 924), (724, 929), (727, 912), (728, 890), (727.5, 865), (727, 840), (726, 800), (724, 750), (722, 700), (720, 660), (718.5, 630), (717, 600), (716, 572)]
m = np.zeros((hh, ww), np.uint8); cv2.fillPoly(m, [pts(OUT)], 255, shift=3); yb = np.interp((np.arange(ww)+.5)/3+X0, [608, 612, 657, 660, 690, 717, 728], [619, 617, 601, 601, 615, 630, 634]); my, mx = np.mgrid[0:hh, 0:ww].astype(np.float32); lim = np.float32((yb-Y0)*3)[None]; art = cv2.remap(art, mx, np.where(my < lim, lim+(lim-my)*.8, my), cv2.INTER_LINEAR)
big = art.astype(int); good = cv2.erode(m, np.ones((9, 9), np.uint8)) > 0; good &= ~((big.min(2) > 80) | ((big.max(2) < 34) & (my > (775-Y0)*3) & (mx > (664-X0)*3)) | (big[..., 0]-big[..., 1] < 12)); good = cv2.erode(np.uint8(good), np.ones((3, 3), np.uint8)) > 0; ij = distance_transform_edt(~good, return_distances=False, return_indices=True); art = art[ij[0], ij[1]]; soft_ = cv2.medianBlur(art, 25); spot = cv2.dilate(np.uint8((np.abs(art.astype(int)-soft_).max(2) > 9) & (my > 540)), np.ones((5, 5), np.uint8)) > 0; art[spot] = soft_[spot]; art = np.uint8(art*VIO); cv2.imwrite(f'{F.lib}/tabard.png', art); cv2.imwrite(f'{F.lib}/m_tabard.png', m)          # white specks, black holes and the grey behind the torn edge become cloth again
PX = .001548; TOP = 1.686-(572-175.3)*PX; tab = F.flat('tabard', f'{F.lib}/tabard.png', f'{F.lib}/m_tabard.png', root=((666.3-X0)/(X1-X0), (572-Y0)/(Y1-Y0)), scale=(X1-X0)*PX, shape=lambda u, v: 0*u, tris=560, texel=1.15, thick=.005, cell=.006); u, h_ = tab.uvw[:, 0], tab.uvw[:, 1]+TOP; tab.P = tab.S+np.c_[0*u, 0*u+TOP, interp(h_, [.39, .50, .60, .70, .80, .90, .95, 1.0], [.120, .124, .126, .126, .123, .1185, .1145, .1098])-interp(h_-(1.033-.41*u), [-.003, .010, .040], [0, .012, .028])-1.7*u*u+.0042*np.cos(2*np.pi*(u-.004)/.047)*step(h_, 1.02, .86)]; tab.mr[...] = (.5, .85, 0)
def swing(p, on, runs, soft=.8):
    """ties a sheet to hanging runs [(run, its share of every point), ...]: straight across from run to run and gently from link to link, so it never tears. on: how much of it hangs at all"""
    names = BONES+[q[0] for q in F.bones]; W = np.concatenate([p.W, np.zeros((len(p.W), len(names)-p.W.shape[1]), np.float32)], 1)*(1-on)[:, None]
    for (ns, pts), share in runs:
        c = interp(-p.P[:, 1], [-q[1] for q in pts], np.arange(len(pts)))-.5; k = len(ns)
        for i, nm in enumerate(ns): W[:, names.index(nm)] += on*share*(1. if i == 0 else step(c, i-.5-soft/2, i-.5+soft/2))*(1. if i == k-1 else 1-step(c, i+.5-soft/2, i+.5+soft/2))
    p.W = (W/W.sum(1, keepdims=True)).astype(np.float32)
tab.W = np.tile(of('pelvis'), (len(tab.P), 1)); swing(tab, step(h_, 1.02, .985), [(F.chain('tab', [(0, 1.005, .089), (0, .83, .1026), (0, .64, .1058), (0, .42, .101)], 'pelvis', stiff=.65, drag=.12, grav=.9, rad=.06), 1.)])          # one run down the middle: with two of them a raised thigh pushed one across the other, and the cloth wound up like a ribbon
# ---- the two tails behind
x, y, z = tails.P.T; k = step(y, .97, 1.02)[:, None]; tails.W = tails.W[:, :22]*k+of('pelvis')*(1-k); swing(tails, step(y, 1.02, .96), [(F.chain(f'tail{n_}', [(sg*.12, 1.0, -.118), (sg*.12, .83, -.145), (sg*.12, .68, -.158), (sg*.12, .50, -.178)], 'pelvis', stiff=.50, drag=.12, grav=.9, rad=.035), (x*sg > 0)*1.) for n_, sg in (('L', 1), ('R', -1))])          # one run each, right behind the leg: a leg that swings back takes the whole tail along
# ==== 7 paint
def metal(p, iron=.75):
    """the generator called everything metal: only bright grey is, dark leather a little, cloth is not"""
    c = cv2.cvtColor(np.clip(p.base, 0, 1).astype(np.float32), cv2.COLOR_RGB2HSV); s, v = c[..., 1], c[..., 2]; g = step(s, .34, .20)*step(v, .24, .42); p.mr = np.stack([p.mr[..., 0]*0+.5, np.clip(.72-.30*g, 0, 1), iron*g], -1).astype(np.float32)
metal(b); tails.mr = np.full((8, 8, 3), .5, np.float32); tails.mr[...] = (.5, .85, 0)
def violet(im, whole=False):
    """the violet cloth a little deeper, as in the drawing under this light. whole: everything is that cloth, whatever colour a side view or the light gave it"""
    c = cv2.cvtColor(np.clip(im, 0, 1).astype(np.float32), cv2.COLOR_RGB2HSV); h, sa, v = c[..., 0], c[..., 1], c[..., 2]; w = np.ones_like(h) if whole else step(h, 240, 252)*step(h, 318, 300)*step(sa, .30, .42)
    if whole: h, sa, v = np.full_like(h, 264.), np.clip(sa, .56, .68), np.minimum(v, .52)
    return cv2.cvtColor(np.stack([h, sa, v*(1-w*(1-VIO))], -1).astype(np.float32), cv2.COLOR_HSV2RGB)
tails.pics = [dict(p, img=violet(p['img'], True)) for p in tails.pics]; tails.base = violet(tails.base, True); own = violet(b.base); done = {}
for q in [b]+pads: q.pics = [dict(p, img=done.setdefault(id(p['img']), violet(p['img']))) for p in q.pics]; q.base = own
c = cv2.cvtColor(np.clip(dag.base, 0, 1).astype(np.float32), cv2.COLOR_RGB2HSV); g = step(c[..., 1], .42, .25)*step(c[..., 2], .30, .50); v = step(c[..., 2], .10, .22); dag.mr = np.stack([g*0+.5, .60-.32*np.maximum(g, .6*v), .85*g+.50*(1-g)*v], -1).astype(np.float32)
mk.name = 'head'; warp0 = figure.warp          # the hood gets a little more of the triangles and of the paint than the rest of the body
def warp(s, p, tex=False):
    V = warp0(s, p, tex)
    if p is b: V = V+(step(b.P[:, 1], 1.50, 1.56)*(np.abs(b.P[:, 0]) < .15))[:, None]*(b.P-v3(0, 1.5, -.02))*(.40 if tex else .55)
    return V
figure.warp = warp
def light(c, q):
    """what hangs has the same strong violet as the hood, also in the shade and from behind"""
    k = np.isin(q['part'], [i for i, p in enumerate(F.parts) if p in (tab, tails)])[:, None]; g = (c@np.float32([.3, .59, .11]))[:, None]; return np.where(k, np.clip(g+(c-g)*1.38, 0, 1)*1.06, c)
# ==== 8 finish
src, old = inspect.getsource(figure.bake), "tm = cKDTree(p.S); _, j = tm.query(Ps[ix], workers=-1)"          # the baker looks for each texel's place on the sculpt by nearness alone; on thin cloth that is now and then the lining. Here it asks for the side that faces the same way
if old in src: exec(src.replace(old, "tm = cKDTree(np.concatenate([p.P, p.N*.012], 1)); _, j = tm.query(np.concatenate([Pt[ix], Nt[ix]*.012], 1), workers=-1)"), figure.__dict__)
def twins(rec, parts):
    """her right arm is the mirror image of the left one: it shares the same paint, so both hands get twice as much of it"""
    V = rec['V']; own = cKDTree(np.concatenate([p.P for p in parts])).query(V)[0] < 1e-6; ids = np.nonzero(own)[0]; to = np.full(len(V), -1); to[ids] = len(V)+np.arange(len(ids)); nm = rec['names']; other = {'weapon': 'weapon2', 'weapon2': 'weapon'}; swap = np.array([nm.index(other.get(n, n[:-2]+{'_l': '_r', '_r': '_l'}[n[-2:]] if n[-2:] in ('_l', '_r') else n)) for n in nm], np.uint8); move = JR-JL*[-1, 1, 1]
    new = dict(V=V[ids]*[-1, 1, 1]+move, N=rec['N'][ids]*[-1, 1, 1], U=rec['U'][ids], bi=swap[rec['bi'][ids]], bw=rec['bw'][ids], ao=rec['ao'][ids], **({'who': rec['who'][ids]} if 'who' in rec else {})); before = [len(l)//3 for l in rec['lods']]; full = lambda l: (lambda f: np.concatenate([f, to[f[own[f].all(1)]][:, ::-1]]).astype(np.uint32))(np.asarray(l).reshape(-1, 3).astype(int)); rec.update({k: np.concatenate([rec[k], v.astype(rec[k].dtype)]) for k, v in new.items()}); rec['lods'] = [full(l).ravel() for l in rec['lods']]; rec['I'] = full(rec['I']); say('second arm:', len(ids), 'points; triangles', before, 'to', [len(l)//3 for l in rec['lods']]); return rec
tipR = JR+(tip-JL)*[-1, 1, 1]
rec = twins(F.finish(light=light, lods=(21000, 6500, 1650), meta=dict(solid=1, eye=1.65, weapon='daggers', grip=gripR.tolist(), tip=tipR.tolist(), grip2=gripL.tolist(), tip2=tip.tolist())), [fist, brace, dag])
def even(rec, part, k, shine=False):
    """held this close, the edge between two colours is a stair of texels. A breath of blur inside the part's own paint makes a line of it"""
    S = rec['tex'].shape[0]; f = np.asarray(rec['lods'][0]).reshape(-1, 3).astype(int); own = cKDTree(part.P).query(rec['V'])[0] < 1e-6; on = np.zeros((S, S), np.float32); [cv2.fillConvexPoly(on, np.round(q*S-.5).astype(np.int32), 1.) for q in rec['U'][f[own[f].all(1)]]]
    t = rec['tex'].astype(np.float32); g = lambda a: cv2.GaussianBlur(a, (7, 7), k); q = g(t*on[..., None])/np.maximum(g(on), 1e-3)[..., None]; n = 4 if shine else 3; t[..., :n] = np.where(on[..., None] > 0, q[..., :n], t[..., :n]); rec['tex'] = np.clip(t+.5, 0, 255).astype(np.uint8); say(part.name, 'paint evened over', int(on.sum()), 'texels')
even(rec, dag, .8, True); even(rec, mk, .7)
def farther(rec, tris, big=1.4, feet=1.3):
    """the far level. The inner sides of the shoulder plates are left out of it: nobody sees them from there, and they would peep through the few triangles that are left. For the cut the head and the feet are blown up, so they keep more triangles: the lining stays inside the hood, and a boot stays a boot"""
    near = rec['lods'][0]; f = np.asarray(near).reshape(-1, 3).astype(int); V = rec['V'].copy(); n = len(V); hid = cKDTree(np.concatenate([q.P[q.back:] for q in pads])).query(V)[0] < 1e-6; rec['lods'][0] = f[~hid[f].all(1)].astype(np.uint32).ravel(); rec['V'] = (V+big*(step(V[:, 1], 1.50, 1.56)*(np.abs(V[:, 0]) < .16))[:, None]*(V-v3(0, 1.5, -.02))+feet*step(V[:, 1], .17, .11)[:, None]*(V-np.c_[np.sign(V[:, 0])*.12, 0*V[:, 0], 0*V[:, 0]-.05])).astype(np.float32)
    far(rec, tris, save=False); rec['V'] = np.concatenate([V, V[cKDTree(rec['V'][:n]).query(rec['V'][n:])[1]]]); rec['lods'][0] = near; say('far level without', int(hid[f].all(1).sum()), 'hidden triangles; lost altogether', round(lost(rec), 3)); pickle.dump(rec, open(f'{figure._P.OUT}/sable.pkl', 'wb')); return rec
farther(rec, 1950)
