"""Gigi, the oracle of the endless knot: mint braids, round golden glasses, an ivory page cape and a floating book sceptre.
Her sculpt has every piece of cloth fused to the body somewhere, so the body is first peeled down to what can be seen from inside it. Cape, robe and front panel are then laid as clean cloth on top."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import figure
from figure import *
from scipy.interpolate import RBFInterpolator
from scipy.ndimage import map_coordinates
from scipy.spatial import Delaunay
from scipy.sparse.linalg import spsolve
interp = np.interp; hyp = np.hypot
# ---------------------------------------------------------------- tools only she needs
def cube(q, res): a = np.abs(q); ax = a.argmax(1); r = np.arange(len(q)); s = q[r, ax]; m = np.maximum(np.abs(s), 1e-9); g = lambda k: np.clip(((q[r, (ax+k) % 3]/m*.5+.5)*res).astype(int), 0, res-1); return (ax*2+(s > 0))*res*res+g(2)*res+g(1)
def seen_from(o, P, V, h=.0008, tol=.003):
    """which of V can be seen from o when P are samples of all surfaces. Near walls go on coarse pictures and far ones on fine pictures, so no gaps open between the samples"""
    q = (P-o).astype(np.float32); d = np.linalg.norm(q, axis=1); e = (V-o).astype(np.float32); de = np.linalg.norm(e, axis=1); ok = np.ones(len(V), bool)
    for res in (32, 64, 128, 256): m = d < (res*h*1.5 if res < 256 else 9); z = np.full(6*res*res, 9., np.float32); np.minimum.at(z, cube(q[m], res), d[m]); z = cv2.erode(z.reshape(6, res, res).transpose(1, 2, 0).copy(), np.ones((3, 3), np.uint8)).transpose(2, 0, 1).ravel() if res > 32 else z; ok &= de < z[cube(e, res)]*(1+.6/res)+tol
    return ok
def peel(b, spots, file):
    """the points of the body that can be seen from inside it. Takes a minute, so the answer is kept"""
    if os.path.exists(file) and os.path.getmtime(file) > os.path.getmtime(f'{F.lib}/body.glb'):
        k = np.load(file)
        if len(k) == len(b.S): return k
    P = mix(b.S, b, *scatter(b, 3000000, 1, b.S)); k = np.zeros(len(b.S), bool); tp, tm = cKDTree(P), cKDTree(b.S)
    for o in np.asarray(spots, float): i = np.array(tm.query_ball_point(o, .40)); i = i[~k[i]]; k[i[seen_from(o, P[tp.query_ball_point(o, .42)], b.S[i])]] = True
    np.save(file, k); return k
def loops(T):
    """the open edges of a mesh, as closed runs of points"""
    e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); _, inv, cn = np.unique(np.sort(e, 1), axis=0, return_inverse=True, return_counts=True); nx = {}; out = []
    for a, c in e[cn[inv.ravel()] == 1]: nx.setdefault(a, []).append(c)
    while nx:
        s = next(iter(nx)); l = [s]; cur = s
        while cur in nx:
            n = nx[cur].pop()
            if not nx[cur]: del nx[cur]
            if n == s: break
            l.append(n); cur = n
        out.append(np.array(l))
    return sorted(out, key=lambda l: -len(l))
def keepviews(p):
    """settles which picture paints what while the sculpt is still whole, and carries that along when points are thrown away"""
    p.weigh(); old = p.drop
    def drop(bad): u = old(bad); p.vw = {k: w[u] for k, w in p.vw.items()}; return u
    p.drop = drop; return p
def add_faces(b, S, T, white, front=0., put=lambda q: q):
    """new points and faces on a sculpt, coloured like the spot `white` of its own texture; front: how much the front picture may paint them; put: from the sculpt's places to those of the pose"""
    n = len(S); uv = white; c = b.look(uv[None])[0]; i = cKDTree(b.S).query(S)[1] if n else np.zeros(0, int)
    for k in ('W', 'seam', 'seamcol', 'tint', 'glow'):
        if getattr(b, k, None) is not None: setattr(b, k, np.concatenate([getattr(b, k), getattr(b, k)[i]]))
    b.P = np.concatenate([b.P, put(S)]); b.S = np.concatenate([b.S, S]); b.F = np.concatenate([b.F, T]); b.C = np.concatenate([b.C, np.broadcast_to(uv, (len(T), 3, 2))]); b.col = np.concatenate([b.col, np.tile(c[:3], (n, 1))]); b.rou = np.concatenate([b.rou, np.full(n, c[4])]); b.met = np.concatenate([b.met, np.full(n, c[5])]); b.vw = {k: np.concatenate([w, np.full(n, front if k == 'front' else 0., np.float32)]) for k, w in b.vw.items()}; b._A = None
def inside(poly, q): c = np.float32(poly).reshape(-1, 1, 2)*1000; return np.array([cv2.pointPolygonTest(c, (float(a*1000), float(d*1000)), True) for a, d in q])/1000
def fill(b, loop, to, back, white, gap=.007, front=lambda S: 0*S[:, 0], rings=3, smooth=1e-7, guide=None, put=lambda q: q):
    """closes a hole with a smooth skin. to(points) -> u, v, height; back(u, v, height) -> points; guide: points it should pass through; front(points): how much the front picture may paint them"""
    u, v, h = to(b.S[loop]); near = np.zeros(len(b.S), bool); near[loop] = True
    for _ in range(rings): near |= (b.links()@near.astype(np.float32)) > 0
    q = np.stack(to(b.S[near]), 1); poly = np.stack([u, v], 1)
    if guide is not None: k = np.stack(to(guide), 1); q = np.concatenate([q, k[inside(poly, k[:, :2]) > .006]])
    f = RBFInterpolator(q[:, :2], q[:, 2], neighbors=80, smoothing=smooth); gu, gv = np.meshgrid(np.arange(u.min(), u.max(), gap), np.arange(v.min(), v.max(), gap)); g = np.stack([gu.ravel(), gv.ravel()], 1); g = g[inside(poly, g) > gap*.55]; Q = np.concatenate([poly, g]); T = Delaunay(Q).simplices; T = T[inside(poly, Q[T].mean(1)) > 0]; a = Q[T]; flip = (a[:, 1, 0]-a[:, 0, 0])*(a[:, 2, 1]-a[:, 0, 1])-(a[:, 1, 1]-a[:, 0, 1])*(a[:, 2, 0]-a[:, 0, 0]) < 0; T[flip] = T[flip][:, ::-1]; S = back(g[:, 0], g[:, 1], f(g)) if len(g) else np.zeros((0, 3)); mp = np.concatenate([loop, len(b.S)+np.arange(len(S))]); T = mp[T]
    e = np.concatenate([b.F[:, [0, 1]], b.F[:, [1, 2]], b.F[:, [2, 0]]]); m = len(b.S)+len(S); have = e[:, 0]*m+e[:, 1]; t = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); T = T[:, ::-1] if np.isin(t[:, 0]*m+t[:, 1], have).sum() > np.isin(t[:, 1]*m+t[:, 0], have).sum() else T; add_faces(b, S, T, white, front(S), put); return len(S), len(T)
# ---------------------------------------------------------------- the body, peeled
F = Figure('gigi', 1.66, 'f'); b = F.body('body.glb', skull=.95, tris=8600); b.views(F.lib); b.S[:, 0] += .006; b.P = b.S.copy(); F.off = F.off-v3(.006/F.k, 0, 0)          # her middle is a little beside the middle of her reach
leg = [(.66, .083, -.010), (.62, .082, -.006), (.56, .076, -.010), (.50, .070, -.012), (.44, .067, -.018), (.38, .069, -.033), (.32, .069, -.048), (.26, .067, -.052), (.20, .064, -.046), (.14, .059, -.038)]
spots = [(x, y, z) for y, z in ((1.00, 0), (1.04, 0), (1.08, 0), (1.11, .01), (1.14, .01), (1.17, .01), (1.20, .01), (1.23, 0), (1.26, -.02), (1.29, -.03)) for x in ((0, .05, -.05) if y < 1.26 else (0,))]+[(s*x, 1.235, z) for s in (1, -1) for x, z in ((.09, -.048), (.12, -.052), (.15, -.055), (.18, -.058), (.21, -.062), (.24, -.066), (.27, -.069), (.30, -.072), (.34, -.076))]+[(x, y, 0) for y in (.72, .77, .82, .87, .92, .96) for x in (0, .06, -.06, .11, -.11) if not (abs(x) > .1 and y > .93)]+[(s*x, y, z) for s in (1, -1) for y, x, z in leg]
core = peel(b, spots, f'{F.lib}/core.npy'); keepviews(b); x, y, z = b.S.T; ax = np.abs(x); L = b.links(); dg = np.maximum(np.asarray(L.sum(1)).ravel(), 1)
def small(m, least): ix = np.nonzero(m)[0]; _, lab = connected_components(L[ix][:, ix], directed=False); c = np.bincount(lab); o = np.zeros(len(m), bool); o[ix[c[lab] < least]] = True; return o
off = (((y > 1.09) & (y < 1.345) & (ax < .31)) | ((y > .2) & (y < .965))) & ~core; off &= ~small(off, 60); off |= small(~off, 400)
for _ in range(3): off = L@off.astype(np.float32)/dg > .5
say('cloth taken off:', off.sum(), 'of', len(off), 'points')
# ---- the side pictures show a hand in front of the chest and the generator built it into the tunic as two spikes: find the smooth front under them (how far it is from an upright line through her middle), cut them off, close the front again
n = b.normals(b.S, 1).astype(float); da, dy = .025, .00375; ga, gy = np.arange(-1.75, 1.7501, da), np.arange(1.085, 1.301, dy); nx, ny = len(ga), len(gy); D2 = lambda k: sparse.diags([1., -2., 1.], [0, 1, 2], (k-2, k)); B2 = sparse.vstack([sparse.kron(sparse.eye(ny), D2(nx)), sparse.kron(D2(ny), sparse.eye(nx)), sparse.kron(sparse.diags([-1., 1.], [0, 1], (ny-1, ny)), sparse.diags([-1., 1.], [0, 1], (nx-1, nx)))*1.414]); B2 = (B2.T@B2).tocsc(); axis = lambda p: (np.arctan2(p[:, 0], p[:, 2]+.03), hyp(p[:, 0], p[:, 2]+.03))
an, ra = axis(b.S); fr = ~off & (n[:, 0]*np.sin(an)+n[:, 2]*np.cos(an) > .2) & (y > gy[0]) & (y < gy[-1]) & (np.abs(an) < 1.74) & (ra < .24) & ~((y > 1.240) & (ax < .095)); cid = np.round((y-gy[0])/dy).astype(int)*nx+np.round((an-ga[0])/da).astype(int); low = np.full(nx*ny, 9.); np.minimum.at(low, cid[fr], ra[fr]); w = (low < 9).astype(float); low[low > 8] = 0
for lam in (40, 40, 40, 40, 14, 14, 4, 4, .4): h = spsolve(sparse.diags(w)+lam*B2, w*low); w = w*(low-h < (.004 if lam > 1 else 9))
bust = lambda a, Y, h=h.reshape(ny, nx).copy(): map_coordinates(h, [np.clip((Y-gy[0])/dy, 0, len(gy)-1), np.clip((a-ga[0])/da, 0, len(ga)-1)], order=1); spike = (y > 1.10) & (y < 1.265) & (ax > .034) & (np.abs(an) < 1.17) & (ra-bust(an, y) > .0042); spike |= L@spike.astype(np.float32) > 0; off |= spike | (L@spike.astype(np.float32) > 0)
aa, yy = np.meshgrid(np.arange(-1.3, 1.31, .05), np.arange(1.10, 1.232, .008)); rr = bust(aa.ravel(), yy.ravel()); guide = np.stack([rr*np.sin(aa.ravel()), yy.ravel(), rr*np.cos(aa.ravel())-.03], 1)
# ---- the yoke: all that was under collar and cape gives way to one smooth cap, which nobody sees unless the cape flies up
C0 = v3(0, 1.08, -.035); R1 = .2
def polar(p): q = p-C0; r = np.linalg.norm(q, axis=1); f = np.arccos(q[:, 1]/r); t = np.arctan2(q[:, 0], q[:, 2]); return R1*f*np.sin(t), R1*f*np.cos(t), r
def unpolar(u, v, r): f = hyp(u, v)/R1; t = np.arctan2(u, v); return C0+np.stack([np.sin(f)*np.sin(t), np.cos(f), np.sin(f)*np.cos(t)], 1)*r[:, None]
off |= (y > 1.236) & (y < 1.345) & (ax < .11) & (np.abs(an) < 1.0) & (ra > bust(an, np.minimum(y, 1.262))+.005)          # with the old brooch
u, v, r = polar(b.S); f = np.degrees(hyp(u, v)/R1); t = np.degrees(np.arctan2(u, v)); off |= (f < interp(np.abs(t), [0, 40, 80, 180], [37.5, 35, 32, 32])) & (y < 1.36) & (hyp(x, z+.03) < .17); L_ = L
for _ in range(2): off |= L@off.astype(np.float32)/dg > .5
rest = small(~off, 400); off |= rest
q0, w0 = scatter(b, 3000000, 11, b.S); SP, SN, SC = mix(b.S, b, q0, w0), unit(mix(b.normals(b.S, 1), b, q0, w0)), b.look(np.einsum('nki,nk->ni', b.C[q0], w0)); SX = off[b.F[q0]].mean(1) > .5; sh_ = cv2.cvtColor(np.float32(SC[None, :, :3]), cv2.COLOR_RGB2HSV)[0]; SG, SW = (sh_[:, 0] > 90) & (sh_[:, 0] < 190) & (sh_[:, 1] > .32), sh_[:, 1] < .22          # places, facings, colours, cloth or body, green, white
pick = np.nonzero((np.abs(b.S[b.F[:, 0]]-[.05, 1.12, .11]) < [.012, .012, .02]).all(1))[0]; white = b.C[pick].reshape(-1, 2); white = white[np.argsort(b.look(white)[:, :3].min(1))[int(len(white)*.7)]]; b.drop(off); L = b.links()
AX = (lambda p: (axis(p)[0]*.15, p[:, 1], axis(p)[1])), (lambda u, v, r: np.stack([bust(u/.15, v)*np.sin(u/.15), v, bust(u/.15, v)*np.cos(u/.15)-.03], 1))
def fan(b, l): c = b.S[l].mean(0); T = np.stack([np.roll(l, -1), l, np.full(len(l), len(b.S))], 1); add_faces(b, c[None], T, white)
for l in loops(b.F):
    q = b.S[l]; c = q.mean(0)
    if q[:, 1].min() > 1.34: continue                                          # the old head goes away later
    if len(l) < 26: fan(b, l)
    elif c[2] > .09 and c[1] > 1.1: say('chest closed', fill(b, l, *AX, white, front=lambda S: 0*S[:, 0]+.8))
    elif c[1] > 1.1: say('yoke closed', fill(b, l, polar, unpolar, white, gap=.008, guide=guide, front=lambda S: .8*step(S[:, 1], 1.245, 1.225)*step(S[:, 2], .02, .05)))
    else:                                                                       # the narrow gap where the robe hung from the hips
        t = np.unwrap(np.arctan2(q[:, 0], q[:, 2])); poly = np.stack([t*.15, q[:, 1]], 1); T = Delaunay(poly).simplices; T = T[inside(poly, poly[T].mean(1)) > 0]; p = q[T]; m = np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0]); w_ = (m*p.mean(1)*[1, 0, 1]).sum(1) < 0; T[w_] = T[w_][:, ::-1]; add_faces(b, np.zeros((0, 3)), l[T], white); say('hips closed', len(T))
[fan(b, l) for l in loops(b.F) if len(l) < 30 and b.S[l][:, 1].max() < 1.34]
an, ra = axis(b.S); h_, sa_, _ = b.hsv(); m = (b.S[:, 1] > 1.092) & (b.S[:, 1] < 1.250) & (np.abs(an) < 1.25) & (np.abs(b.S[:, 0]) < .142) & (np.abs(ra-bust(an, b.S[:, 1])) < .007) & ~((h_ > .06) & (h_ < .165) & (sa_ > .36)); m = b.soften(m, 2)*.92; ra = ra+(bust(an, b.S[:, 1])+.0012-ra)*m; b.S[:, 0], b.S[:, 2] = np.where(m > .01, ra*np.sin(an), b.S[:, 0]), np.where(m > .01, ra*np.cos(an)-.03, b.S[:, 2]); b.P = b.S.copy()          # the white of the tunic lies smoothly, its golden knot stays raised
# ---------------------------------------------------------------- joints, hands, straight pose
F.fit(pelvis=(0, .885, -.03), spine_01=(0, .985, -.012), spine_02=(0, 1.075, -.008), spine_03=(0, 1.155, -.012), neck_01=(0, 1.300, -.038), Head=(0, 1.402, -.022), clavicle=(.028, 1.248, .004), upperarm=(.138, 1.236, -.053), lowerarm=(.374, 1.227, -.079), hand=(.612, 1.225, -.080), thigh=(.090, .872, -.018), calf=(.069, .465, -.016), foot=(.062, .085, -.046), ball=(.063, .015, .045))
F.proof(); g = F.fist('r'); F.fist('l', curl=(22, 30, 18), thumb=(-.62, -.25, .75), bend=12); F.pose(); F.proof(pose='P'); D = F.D
# ---------------------------------------------------------------- clean cloth
GREEN, IVORY, GOLD = v3(.045, .335, .215), v3(.90, .87, .80), v3(.80, .60, .25)
def surface(q, h, cell, sig):
    """height h over the plane q as a smooth function: always the outermost layer, with the holes filled in"""
    lo = q.min(0)-10*cell; k = np.ceil((q.max(0)+10*cell-lo)/cell).astype(int)+1; i = ((q-lo)/cell).astype(int); H = np.full(k[0]*k[1], -9.); np.maximum.at(H, i[:, 1]*k[0]+i[:, 0], h); H = H.reshape(k[1], k[0]); on = H > -8; G = lambda a, r: cv2.GaussianBlur(a, (0, 0), r); num, den = np.where(on, H, 0), on.astype(float); out = None
    for r in (24, 12, 6, sig/cell): m = G(den, r); f_ = G(num, r)/np.maximum(m, 1e-9); out = f_ if out is None else np.where(m > .25, f_, out); out = G(out, max(.6, r*.35))
    return lambda u, v: map_coordinates(out, [np.clip((v-lo[1])/cell-.5, 0, k[1]-1), np.clip((u-lo[0])/cell-.5, 0, k[0]-1)], order=1)
def cloth(name, V, away, kr, kc, size, mid, far, thick=.008, under=True):
    """A closed panel from rows x columns of places on its outer side. All of them carry the paint, every kr-th row and kc-th column makes the real mesh, so it bends evenly, and still coarser choices of those (mid, far) make
    the levels for further away: both sides always share their triangles, so the lining never shows through. size: its picture in the atlas, in 2048ths. under: whether its lower side is ever seen"""
    nr, nc = V.shape[:2]; n = unit(np.cross(np.gradient(V, axis=1), np.gradient(V, axis=0))); n *= np.sign((n*away).sum(-1).mean()); P = np.concatenate([V.reshape(-1, 3), (V-n*thick).reshape(-1, 3)]); n = n.reshape(-1, 3); N = nr*nc; id_ = np.arange(N).reshape(nr, nc)
    def tri(a, c):
        k = id_[np.ix_(a, c)]; p, q, r, t = k[:-1, :-1].ravel(), k[:-1, 1:].ravel(), k[1:, 1:].ravel(), k[1:, :-1].ravel(); s_ = (np.linalg.norm(P[p]-P[r], axis=1) < np.linalg.norm(P[q]-P[t], axis=1))[:, None]; T = np.concatenate([np.where(s_, np.stack([p, q, r], 1), np.stack([p, q, t], 1)), np.where(s_, np.stack([p, r, t], 1), np.stack([q, r, t], 1))]); a_ = P[T]; m = np.cross(a_[:, 1]-a_[:, 0], a_[:, 2]-a_[:, 0]); T = T[np.linalg.norm(m, axis=1) > 1e-10]; a_ = P[T]; w = (np.cross(a_[:, 1]-a_[:, 0], a_[:, 2]-a_[:, 0])*n[T[:, 0]]).sum(1) < 0; T[w] = T[w][:, ::-1]
        e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); _, inv, cn = np.unique(np.sort(e, 1), axis=0, return_inverse=True, return_counts=True); e = e[cn[inv.ravel()] == 1]; return T, (T[:, ::-1]+N)[:len(T)*under], np.concatenate([np.stack([e[:, 1], e[:, 0], e[:, 0]+N], 1), np.stack([e[:, 1], e[:, 0]+N, e[:, 1]+N], 1)])
    r0, c0 = np.arange(0, nr, kr), np.arange(0, nc, kc); T = np.concatenate(tri(np.arange(nr), np.arange(nc))); lv = dict(near=tri(r0, c0), mid=tri(r0[mid[0]], c0[mid[1]]), far=tri(r0[far[0]], c0[far[1]])); low = np.concatenate(lv['near']); p = Part(name, tris=len(low), texel=1., data=dict(S=P, P=P.copy(), F=T, C=np.zeros((len(T), 3, 2)), col=np.full((len(P), 3), .7), rou=np.full(len(P), .8), met=np.zeros(len(P)), base=np.full((8, 8, 3), .5, np.float32), mr=np.full((8, 8, 3), .5, np.float32)))
    dr, dc = np.linalg.norm(np.diff(V, axis=0), axis=2), np.linalg.norm(np.diff(V, axis=1), axis=2); up = np.vstack([np.zeros(nc), np.cumsum(dr, 0)]); lf = np.hstack([np.zeros((nr, 1)), np.cumsum(dc, 1)]); one = np.stack([up[-1]-up, np.minimum(lf, lf[:, -1:]-lf), np.linspace(0, 1, nr)[:, None]*np.ones(nc), np.ones((nr, 1))*np.linspace(-1, 1, nc)], -1).reshape(-1, 4)          # how far to the hem, how far to the side edges, down the cloth 0..1, across it -1..1
    fl = [np.append(0, np.cumsum(q.mean(k))) for q, k in ((dc, 0), (dr, 1))]; p.flat = np.stack(np.meshgrid(fl[0]/fl[0][-1], fl[1]/fl[1][-1]), -1).reshape(-1, 2); p.size, p.lv, p.under, p.half_ = size, lv, under, N
    p.S[N:] -= n*.035          # only for looking up colours: so the lining is never mistaken for the outside
    p.at = np.hstack([np.vstack([one, one]), (np.arange(2*N) >= N)[:, None]]); nn = np.concatenate([n, -n]); p.normals = lambda V, rounds=2: nn; p.low = low; p.donor = b; p.spec = .6; F.parts.append(p); say(name, [sum(len(q) for q in v) for v in lv.values()], 'triangles'); return p
def from_sculpt(p, m):
    """coloured by the old cloth m (a choice of samples) and by the pictures, but never where something stood in front of it"""
    p.donorS, p.donorN, p.donorC = SP[m], SN[m], SC[m]; p.pics, p.place, p.D, p.t, p.half, p.believe = b.pics, b.place, b.D, b.t, b.half, b.believe; p.col = SC[m][cKDTree(np.concatenate([SP[m], SN[m]*.004], 1)).query(np.concatenate([p.S, p.normals(p.S)*.004], 1))[1]][:, :3]; p.weigh(); K_ = p.links(); k_ = 1/np.maximum(np.asarray(K_.sum(1)).ravel(), 1)
    for q in p.pics:
        o = p.sees(q, p.place(p.S), p.normals(p.S), b.zb[q['name']], 1024)[2].astype(np.float32)
        for _ in range(4): o = np.minimum(o, k_*(K_@o)*1.3-.3)
        p.vw[q['name']] = p.vw[q['name']]*np.clip(o, 0, 1)
    p.zb = b.zb; return p
def painted(p, rule, n=1200000): f_, w_ = scatter(p, n, 5, p.S); p.donorS, p.donorN, p.donorC = mix(p.S, p, f_, w_), unit(mix(p.normals(p.S), p, f_, w_)), rule(mix(p.at, p, f_, w_), mix(p.S, p, f_, w_)).astype(np.float32); p.col = rule(p.at, p.S)[:, :3]; return p
def stick(p, bone='pelvis'): p.W = np.zeros((len(p.P), len(BONES)), np.float32); p.W[:, IDX[bone]] = 1; return p
x, y, z = SP.T; ax = np.abs(x); lin = np.linspace; EV = lambda n, k: np.arange(0, n+1, k)
# ---- the robe: from one golden front edge round the back to the other. xe, ze: where that edge runs on the sculpt
ye = [.262, .28, .33, .40, .50, .60, .66, .69, .72, .76, .80, .84, .87, .90, .93, .965, 1.0]; xe = lambda q: interp(q, ye, [.202, .201, .192, .181, .165, .151, .141, .136, .127, .118, .107, .095, .087, .079, .070, .060, .052]); ze = lambda q: interp(q, ye, [.033, .037, .047, .058, .075, .087, .094, .099, .102, .106, .107, .106, .108, .105, .104, .094, .082])
tabs = (ax < .118) & (z > .105) & (y > .44) & (y < .97) & SX; body = ~SX & (y > .68) & (y < .985) & ((z < 0) | (ax > xe(y)-.002)); an, ra = np.arctan2(x, -z), hyp(x, z); wide = surface(np.stack([an*.18, y], 1)[body], ra[body], .006, .006); robe = (SX & (y > .24) & (y < .97) & ~tabs) | (body & (ra > wide(an*.18, y)-.006))
rad_ = surface(np.stack([an*.18, y], 1)[robe], ra[robe], .004, .007); low = SX & robe & (y < .5); bins = np.radians(np.arange(-108, 109, 3)); hem = np.array([np.percentile(y[low & (np.abs(an-a) < .03)], .4) if (low & (np.abs(an-a) < .03)).sum() > 30 else np.nan for a in bins]); ok = ~np.isnan(hem); hem = np.convolve(np.pad(interp(bins, bins[ok], hem[ok]), 2, 'edge'), [.1, .2, .4, .2, .1], 'valid')
s_, t_ = np.meshgrid(lin(0, 1, 97), lin(-1, 1, 177), indexing='ij'); th = lambda q: np.arctan2(xe(q), -ze(q)); Y = 1.0+(interp(t_*th(.262), bins, hem)-1.0)*s_; A = t_*th(Y); r = rad_(A*.18, np.minimum(Y, .972))-np.clip(Y-.972, 0, 1)*.9; V = np.stack([r*np.sin(A), Y, -r*np.cos(A)], -1); rb = stick(from_sculpt(cloth('robe', V, V*[1, 0, 1], 8, 4, (560, 330), (EV(12, 2), EV(44, 2)), (EV(12, 4), EV(44, 4))), robe)); rb.P[:, [0, 2]] *= (1-.07*step(rb.P[:, 1], .52, .66)*step(rb.P[:, 1], .94, .80))[:, None]          # a little narrower at the hips than sculpted, or her left hand would hang inside it
say('robe hem', hem.min().round(3), hem.max().round(3))
# ---- the front panel
xt = lambda q: interp(q, [.50, .60, .66, .69, .72, .76, .80, .84, .87, .90, .93, .965, 1.0], [.109, .104, .099, .097, .095, .092, .089, .087, .085, .082, .079, .075, .070]); front = tabs | (~SX & (y > .92) & (y < .985) & (ax < xt(y)) & (z > .07)); zf = surface(np.stack([x, y], 1)[front], z[front], .004, .007); tip = np.array([np.percentile(y[tabs & (np.abs(ax-a) < .005)], .5) for a in lin(0, .104, 9)]); say('front panel ends at', tip.round(3))
s_, t_ = np.meshgrid(lin(0, 1, 73), lin(-1, 1, 41), indexing='ij'); Y = 1.0+(interp(np.abs(t_)*.109, lin(0, .104, 9), tip)-1.0)*s_; X = t_*xt(Y); V = np.stack([X, Y, zf(X, np.minimum(Y, .972))-np.clip(Y-.972, 0, 1)*.9], -1); tb = stick(from_sculpt(cloth('tabard', V, V*0+[0, 0, 1], 8, 5, (130, 320), (EV(9, 3), EV(8, 2)), (EV(9, 3), EV(8, 4))), front))
# what the robe lay on stays on the body as a short green skirt, drawn in close to the legs so it stays inside the cloth when they move
x, y, z = b.P.T; m = (y > .50) & (y < .97) & (np.abs(x) < .26); zc = interp(y, [.50, .872, .97], [.000, -.018, -.022]); hug = interp(y, [.50, .56, .62, .84, .90, .95, .97], [.10, .080, .075, .075, .085, .108, .13]); cx = np.clip(x, -.090, .090); dx, dz = x-cx, z-zc; d = np.maximum(hyp(dx, dz), 1e-6); k = np.where(m, np.minimum(0, hug-d), 0); L = b.links(); dg = 1/np.maximum(np.asarray(L.sum(1)).ravel(), 1)
for _ in range(6): k = np.minimum(k, .5*k+.5*dg*(L@k))
k = b.soften(k, 5)*step(y, .97, .945)*step(y, .50, .56); b.P = b.P+np.stack([dx/d*k, 0*k, dz/d*k], 1); an, ra = np.arctan2(b.P[:, 0], -b.P[:, 2]), hyp(b.P[:, 0], b.P[:, 2]); behind_ = step(np.abs(an), 2.30, 2.05)*(np.abs(x) < .26); room = rad_(an*.18, np.minimum(y, .972))*(1-.07*step(y, .52, .66)*step(y, .94, .80))-.008-.009; k2 = b.soften(np.minimum(0, room-ra)*behind_, 1)*step(y, .981, .971)*step(y, .55, .62); b.P[:, [0, 2]] *= (1+k2/np.maximum(ra, 1e-6))[:, None]; say('and under the robe by up to', round(-k2.min()*1000), 'mm'); say('skirt and thighs drawn in by up to', round(-k.min()*1000), 'mm'); h_, sa_, _ = b.hsv(); m = (y > .712) & (y < .978) & (np.abs(x) < .25); b.tint = np.concatenate([GREEN+(IVORY-GREEN)*step(np.abs(an), 2.25, 2.15)[:, None], b.soften(m, 1)[:, None]], 1).astype(np.float32)          # white where only the white robe lies over it
for p, nm in ((rb, 'robe'), (tb, 'tabard')): inn = p.at[:, 4]*step(np.minimum(p.at[:, 0], p.at[:, 1]), .016, .024)*.85; p.tint = np.concatenate([np.tile(GREEN, (len(inn), 1)), inn[:, None]], 1).astype(np.float32)
# ---------------------------------------------------------------- the cape: ivory pages over the shoulders, golden hem, green inside
x, y, z = SP.T; u, w, r = polar(SP); f = np.degrees(hyp(u, w)/R1); t = np.degrees(np.arctan2(np.abs(u), w)); HT = [38, 44, 52, 60, 68, 76, 84, 92, 100, 108, 116, 124, 132, 148, 164, 180]; HF = [35, 43, 53.4, 57, 59.5, 60.5, 59, 56.5, 57, 63, 72.5, 77.5, 80.5, 84, 85.3, 85.8]; hemf = lambda a: interp(a, HT, HF)          # where its hem runs: angle from straight up, by angle round the neck (0 = front)
m = SX & ~SG & (y > 1.12) & (y < 1.33) & (t > 46) & (t < 122) & (f > 38) & (f < hemf(t)-.5) & ~((z > .085) & (y < 1.25)); q = np.stack([np.abs(u[m]), w[m], r[m]], 1); c = np.floor(q[:, :2]/.008).astype(int); id_ = c[:, 0]*1000+c[:, 1]+500; o = np.lexsort((-q[:, 2], id_)); q = q[o[np.unique(id_[o], return_index=True)[1]]]
round_ = lambda a, f_: np.stack([R1*np.radians(f_)*np.sin(np.radians(a)), R1*np.radians(f_)*np.cos(np.radians(a))], -1); bx, by = np.meshgrid([0, .035, .07, .105, .14], [1.095, 1.12, 1.15, 1.18, 1.21, 1.235, 1.258]); bz = interp(by, [1.095, 1.15, 1.20, 1.235, 1.258], [-.152, -.149, -.143, -.132, -.118])+.5*bx**2; back_ = np.stack(polar(np.stack([bx.ravel(), by.ravel(), bz.ravel()], 1)), 1)
over = np.hstack([round_(v3(88, 94, 100, 106), v3(56, 56, 56, 58)), v3(.350, .352, .352, .345)[:, None]]); under = np.stack(polar(np.array([[.112, 1.306, -.03], [.108, 1.298, -.075], [.108, 1.297, .012], [.085, 1.268, .060], [.075, 1.255, .078]])), 1); fix = np.concatenate([q, back_, over, under]); fix = np.concatenate([fix, fix*[-1, 1, 1]]); fix = fix[np.unique(np.round(fix[:, :2]*2000).astype(int), axis=0, return_index=True)[1]]; K = RBFInterpolator(fix[:, :2], fix[:, 2], smoothing=6e-3, neighbors=90); say('cape laid through', len(fix), 'places')
x, y, z = b.P.T; b.P = b.P+np.stack([0*x, 0*x, b.soften((z < -.055) & (np.abs(x) < .155) & (y > 1.105) & (y < 1.285), 12)*.012], 1)          # her back makes room for the cape
qb = b.P[(b.P[:, 1] > 1.12) & (np.abs(b.P[:, 0]) < .40)]; ub, wb, rb_ = polar(qb); fb = hyp(ub, wb)/R1 < 1.35; skin_ = surface(np.stack([ub, wb], 1)[fb], rb_[fb], .005, .007); gg = np.arange(-.30, .3001, .005); gu, gw = np.meshgrid(gg, gg); gf, gt = np.degrees(hyp(gu, gw)/R1), np.degrees(np.arctan2(np.abs(gu), gw)); lift = np.where((gf < hemf(gt)+5) & (gf > 20) & (gt > 36), np.maximum(0, skin_(gu, gw)+.0125-K(np.stack([gu.ravel(), gw.ravel()], 1)).reshape(gu.shape)), 0).astype(np.float32); say('cape lifted off the skin by up to', round(float(lift.max())*1000), 'mm'); lift = cv2.GaussianBlur(cv2.dilate(np.minimum(lift, .03), np.ones((5, 5), np.uint8)), (0, 0), 3.0); lie = lambda q: K(q)+map_coordinates(lift, [(q[:, 1]+.30)/.005, (q[:, 0]+.30)/.005], order=1, mode='nearest')
q = lin(38, 180, 500); k = np.append(0, np.cumsum(1+1.7*np.exp(-((q[1:]-111)/14)**2))); q = interp(lin(0, k[-1], 73), k, q); TC = np.append(q, 360-q[-2::-1])          # more columns behind the shoulders, where the hem drops steeply
s_, t_ = np.meshgrid(lin(0, 1, 57), TC, indexing='ij'); a_ = np.minimum(t_, 360-t_); f_ = interp(a_, [38, 60, 90, 120, 150, 180], [33, 33, 30, 30, 27, 25]); f_ = f_+(hemf(a_)-f_)*s_; uv = round_(t_, f_).reshape(-1, 2); tier = lambda s, a: step(s, .565, .53)*step(a, 122, 96)*step(a, 40, 58); far_ = (1-s_.ravel())*np.radians((hemf(a_)-25).ravel())*R1
V = unpolar(uv[:, 0], uv[:, 1], lie(uv)+.0042*tier(s_.ravel(), a_.ravel())+.0016*step(far_, .0125, .009)).reshape(57, 145, 3); cp = cloth('cape', V, V-C0, 8, 4, (1180, 150), ([0, 2, 4, 7], EV(36, 2)), ([0, 4, 7], EV(36, 4)), thick=.0075)
cp.at[:, 3] = np.tile((np.sign(t_-180)*(180-a_)/142).ravel(), 2); q = V[-1]; q = np.concatenate([q[:-1]*(1-k)+q[1:]*k for k in lin(0, 1, 24)]); cp.at[:, 0] = np.tile(cKDTree(q).query(V.reshape(-1, 3))[0], 2)          # the golden hem is measured across, so it keeps its width where it runs steeply
def pages(at, q): d_, e_, s, a, inn = at.T; a = 180-np.abs(a)*142; t1 = step(np.abs(s-.548), .030, .012)*step(a, 122, 96)*step(a, 40, 58); c = np.where(inn[:, None] > .5, GREEN*1.05, IVORY*(1-.03*t1[:, None])); m_ = np.maximum(step(d_, .0118, .0102), step(e_, .0060, .0045)); c = c*(1-m_[:, None])+GOLD*m_[:, None]; return np.concatenate([c, np.ones((len(c), 1)), (.82-.5*m_)[:, None], m_[:, None]], 1)
painted(cp, pages)
# ---------------------------------------------------------------- the finely sculpted head, with its glasses and collar taken apart from it
hd = F.head('head.glb', cut=1.10, tris=5000, nudge=(.0035, 0, 0)); b.drop((b.P[:, 1] > 1.300) | ((b.P[:, 1] > 1.285) & (np.abs(b.P[:, 0]) > .075)))          # with the last scraps of the old hair
far_ = hd.P[:, 1] > 1.45; X_ = np.linalg.lstsq(np.hstack([hd.S[far_], np.ones((far_.sum(), 1))]), hd.P[far_], rcond=None)[0]; put = lambda q: np.hstack([q, np.ones((len(q), 1))])@X_
RINGS = [(v3(-.0975, .0205, .2652), unit(v3(-.141, -.038, 1)), .0742), (v3(.1079, .0198, .2593), unit(v3(.200, -.049, 1)), .0747)]          # middle, facing and size of the two rings, in the head sculpt's own units
def ring(i, n): c, d, r = RINGS[i]; e = unit(np.cross([0, 1, 0], d)); f_ = np.cross(d, e); a = np.arange(n)*2*np.pi/n; return c+r*(np.cos(a)[:, None]*e+np.sin(a)[:, None]*f_), d
ends = [c+r*s*unit(np.cross([0, 1, 0], d)) for (c, d, r), s in zip(RINGS, (-1, 1))]; BARS = [np.array([[-.0262, .0135, .2715], [-.012, .0152, .2755], [.005, .0158, .2765], [.022, .0152, .2745], [.0362, .0135, .2690]]), np.array([ends[0], [-.1845, .0207, .2520], [-.1855, .0215, .2050], [-.1875, .0235, .1300], [-.1960, .0270, .0600]]), np.array([ends[1], [.1935, .0200, .2430], [.1935, .0215, .1980], [.1935, .0235, .1250], [.2030, .0280, .0550]])]
def tube(line, r, sides, closed=False, face=None):
    """a pipe along a line"""
    n = len(line); t = unit(np.roll(line, -1, 0)-np.roll(line, 1, 0)) if closed else unit(np.gradient(line, axis=0)); u = np.tile(face, (n, 1)); u = unit(u-(u*t).sum(1)[:, None]*t); w = np.cross(t, u); a = (np.arange(sides)+.5)*2*np.pi/sides; V = (line[:, None]+r*(np.cos(a)[None, :, None]*u[:, None]+np.sin(a)[None, :, None]*w[:, None])).reshape(-1, 3); T = []
    for i in range(n if closed else n-1):
        for j in range(sides): p, q, k, l = i*sides+j, i*sides+(j+1) % sides, (i+1) % n*sides+(j+1) % sides, (i+1) % n*sides+j; T += [(p, q, k), (p, k, l)]
    if not closed: T += [(0, j+1, j) for j in range(1, sides-1)]+[((n-1)*sides, (n-1)*sides+j, (n-1)*sides+j+1) for j in range(1, sides-1)]
    T = np.array(T); a_ = V[T]; c = line[T[:, 0]//sides]; return V, (T if ((np.cross(a_[:, 1]-a_[:, 0], a_[:, 2]-a_[:, 0])*(a_.mean(1)-c)).sum(1) > 0).mean() > .5 else T[:, ::-1])
def spectacles(name, n, sides, bar, r, texel, arms=True):
    """the glasses built anew, so they stay whole at every distance"""
    V, T, o = [], [], 0
    for q in [tube(ring(i, n)[0], r, sides, True, ring(i, n)[1]) for i in (0, 1)]+[tube(BARS[0][::1 if arms else 4], r*.95, bar, face=v3(0, 0, 1))]+[tube(q, r*1.02, 4 if sides > 4 else 3, face=v3(1, 0, 0)) for q in BARS[1:]]*arms: V.append(q[0]); T.append(q[1]+o); o += len(q[0])
    V, T = np.concatenate(V), np.concatenate(T); p = Part(name, tris=99999, texel=texel, data=dict(S=put(V), P=put(V), F=T, C=np.zeros((len(T), 3, 2)), col=np.tile(GOLD, (len(V), 1)), rou=np.full(len(V), .3), met=np.ones(len(V)), base=np.full((8, 8, 3), .5, np.float32), mr=np.full((8, 8, 3), .5, np.float32))); f_, w_ = scatter(p, 60000, 5, p.S); p.donor = p; p.donorS, p.donorN, p.donorC = mix(p.S, p, f_, w_), unit(mix(p.normals(p.S), p, f_, w_)), np.tile(np.float32([*GOLD, 1, .28, 1]), (len(f_), 1)); p.W = np.zeros((len(V), len(BONES)), np.float32); p.W[:, IDX['Head']] = 1; F.parts.append(p); return p
gl = [spectacles('glasses', 26, 6, 6, .0069, 1.6), spectacles('glassesM', 18, 4, 4, .0084, .7), spectacles('glassesF', 9, 3, 3, .0110, .5, False)]
def to_line(q, line, closed=False):
    l = np.vstack([line, line[:1]]) if closed else line; d = np.full(len(q), 9.)
    for a, c in zip(l[:-1], l[1:]): t = np.clip((q-a)@(c-a)/((c-a)@(c-a)), 0, 1); d = np.minimum(d, np.linalg.norm(q-a-t[:, None]*(c-a), axis=1))
    return d
near = (np.abs(hd.S[:, 1]-.02) < .11) & (hd.S[:, 2] > .04); q = hd.S[near]; old = np.zeros(len(hd.S), bool); old[near] = np.minimum.reduce([to_line(q, ring(i, 60)[0], True)-.0118 for i in (0, 1)]+[to_line(q, BARS[0])-.0125]+[to_line(q, l)-.0140 for l in BARS[1:]]) < 0; say('old glasses', old.sum(), 'points')
# the picture of the face without them, for painting the skin behind
im = hd.pics[0]; hole = np.zeros(im['mask'].shape, np.uint8); hd.D, hd.t = hd.half/math.tan(math.radians(10)), math.tan(math.radians(10)); pix = lambda q: (lambda e: np.stack([((q[:, 0]/e/hd.half*.5+.5)*1024-.5-im['M'][0, 2])/im['M'][0, 0], ((.5-q[:, 1]/e/hd.half*.5)*1024-.5-im['M'][1, 2])/im['M'][1, 1]], 1))((hd.D-q[:, 2])/hd.D); wide = int(round(.0225/hd.half*.5*1024/im['M'][0, 0]*1.25))
for l, c in [(ring(i, 80)[0], True) for i in (0, 1)]+[(l, False) for l in BARS]: cv2.polylines(hole, [np.int32(np.round(pix(l)))], c, 255, wide)
bare = np.float32(cv2.inpaint(np.uint8(np.clip(im['img'], 0, 1)*255), hole, 7, cv2.INPAINT_TELEA))/255
NECK = (.001, -.018); x, y, z = hd.P.T; h, sa, v = hd.hsv(); green = (h > .27) & (h < .53) & (sa > .30); pale = sa < .24; skin = (h < .075) & (sa > .30); golden = (h > .075) & (h < .17) & (sa > .3); rn = hyp(x-NECK[0], z-NECK[1]); ax = np.abs(x); hn = hd.normals(hd.P, 1); out = (hn[:, 0]*(x-NECK[0])+hn[:, 2]*(z-NECK[1]))/np.maximum(rn, 1e-6); top = (y > 1.345) & ~((pale | golden) & (y < 1.362) & (rn < .092)); u, w, r = polar(hd.P); f = np.degrees(hyp(u, w)/R1); t = np.degrees(np.arctan2(np.abs(u), w))
lock = green & (y > 1.322) & (z > .045) & (ax > .06); neck = (rn < .064) & (skin | (y > 1.33)) & (y > 1.27) & ~green & ~golden & ~pale; L = hd.links(); dg = np.maximum(np.asarray(L.sum(1)).ravel(), 1)
stand = (f < interp(t, [0, 31, 38, 46, 180], [45, 45, 42, 26, 25.5])) & (y > 1.243) & ~top & ~lock & ~neck & ~(green & (ax > .028)) & (r < interp(f, [0, 24, 27], [.33, .265, .245])+.05*(t < 40))          # the high white collar with its golden edges, the brooch and its two golden balls
for _ in range(3): stand = (L@stand.astype(np.float32)/dg > .5) & ~top & ~lock & ~neck
stand &= ~small(stand, 1500); say('high collar', stand.sum(), 'points'); back = (out < -.12) & (rn < .088) & (y > 1.283) & (y < 1.362) & (stand | neck)          # the collar's inner side lies so close behind its outer one that they would flicker through each other
def twin(p, name, tris, texel): q = Part(name, data=dict(p.__dict__)); q.name, q.tris, q.texel, q._A = name, tris, texel, None; return q
co = twin(hd, 'collar', 800, 1.5); co.drop(~stand | back); k = co.pieces(); co.drop(k[1][k[0]] < 400); F.parts.append(co); hd.drop(old | stand | back | (~top & ~lock & ~neck)); keep = hd.pieces(); hd.drop(keep[1][keep[0]] < 300)
# the skin that was hidden behind the glasses
hd.weigh(); cheek = np.nonzero((np.abs(hd.S[hd.F[:, 0]]-[.10, -.085, .23]) < [.02, .012, .05]).all(1))[0]; cheek = hd.C[cheek].reshape(-1, 2); cheek = cheek[np.argsort(hd.look(cheek)[:, :3].sum(1))[len(cheek)//2]]; gaps = []
for l in loops(hd.F):
    q = hd.S[l]; c = q.mean(0)
    if c[1] < -.12 or len(l) < 3: continue
    side = abs(c[0]) > .155; to = (lambda p: (p[:, 2], p[:, 1], p[:, 0])) if side else (lambda p: (p[:, 0], p[:, 1], p[:, 2])); ba = (lambda u, v, r: np.stack([r, v, u], 1)) if side else (lambda u, v, r: np.stack([u, v, r], 1)); gaps.append((len(l), *c.round(3), *fill(hd, l, to, ba, cheek, gap=.0045, front=lambda S: 0*S[:, 0]+(.15 if side else .9), rings=2, smooth=1e-9, put=put)))
say('skin closed behind the glasses:', gaps); hd.pics = [dict(im, img=bare)]
# the brooch comes back to the chest, the white cloth round it lies down on the tunic, and the body draws back where the collar covers it
x, y, z = co.P.T; co.P = co.P-np.stack([0*x, 0*x, .012*step(z, .030, .100)*step(y, 1.355, 1.305)], 1); an, ra = axis(co.P); h, sa, v = co.hsv(); m = co.soften((sa < .30) & (y < 1.275) & (np.abs(x) < .062) & (z > .03), 1)*step(y, 1.272, 1.256); ra = ra+(bust(an, y)+.0018-ra)*m; co.P = np.stack([ra*np.sin(an), y, ra*np.cos(an)-.03], 1)
u, w, r = polar(b.P); f = np.degrees(hyp(u, w)/R1); t = np.degrees(np.arctan2(np.abs(u), w)); k = b.pieces(); say('loose bits dropped', (k[1][k[0]] < 100).sum(), 'points'); b.P = unpolar(u, w, r-.024*step(interp(t, [0, 30, 44], [38, 37.5, 24])-f, 0, 6)*(b.P[:, 1] > 1.20))
b.drop(k[1][k[0]] < 100)
# ---- the green collar that lies on the cape like a cushion, from one golden ball round the neck to the other
s_, t_ = np.meshgrid(lin(0, 1, 33), lin(31, 329, 145), indexing='ij'); a_ = np.minimum(t_, 360-t_); LT = [33, 42, 54, 68, 84, 100, 116, 130, 150, 165, 180]; fi, fo = interp(a_, LT, [35, 28, 23.5, 22, 22, 21.5, 21, 21, 21, 21.5, 21.5]), interp(a_, LT, [38.5, 38.5, 39.5, 39.5, 38.5, 37.5, 38, 38, 36, 34.5, 34]); f_ = fi+(fo-fi)*s_; uv = round_(t_, f_).reshape(-1, 2); far_ = ((1-s_)*np.radians(fo-fi)*R1).ravel()
low = interp(a_, [0, 24, 36, 48, 60, 75, 90, 105, 120, 135, 150, 165, 180], [.234, .234, .229, .233, .236, .239, .237, .229, .215, .208, .194, .181, .181]).ravel()+.002; puff = (interp(a_, [33, 50, 70, 110, 140, 180], [.006, .014, .021, .021, .012, .009])*np.sin(np.pi*s_**.8)**.7).ravel(); g_ = step(s_.ravel(), 0, .30); r_ = (1-g_)*low+g_*(lie(uv)+.0085+puff)+.0016*step(far_, .0135, .010); V = unpolar(uv[:, 0], uv[:, 1], r_).reshape(33, 145, 3); lp = cloth('lapel', V, V-C0, 8, 6, (800, 90), ([0, 2, 4], EV(24, 2)), ([0, 2, 4], EV(24, 4)), thick=.007, under=False)
def leaf(at, q): m_ = step(at[:, 0], .0128, .0112); c = GREEN*(1-m_[:, None])+GOLD*m_[:, None]; return np.concatenate([c, np.ones((len(c), 1)), (.62-.3*m_)[:, None], m_[:, None]], 1)
painted(lp, leaf)
# the generator guessed the back of her head too deep: the side pictures know better
x, y, z = hd.P.T; d = np.maximum(0, -.03-z); hd.P[:, 2] = z+d*d/(d+.10)*.35*step(y, 1.33, 1.40)
# ---------------------------------------------------------------- swinging bones: robe 6 x 3, front panel 2 x 3, cape 3, hair 2 x 2
def line_of(p, across, ys, rows, cols): k = p.P[:rows*cols].reshape(rows, cols, 3)[:, int(round((across+1)/2*(cols-1)))]; return [k[np.abs(k[:, 1]-q).argmin()] for q in ys]
RUN = [-1, -.68, -.22, .22, .68, 1]; ry = [.93, .71, .49]; robes = [F.chain(f'robe{"abcdef"[i]}', line_of(rb, a, ry+[.2], 97, 177), 'pelvis', stiff=.48, drag=.12, grav=.9, rad=.008) for i, a in enumerate(RUN)]
py = [.93, .78, .63]; tabs_ = [F.chain(f'tab{"ab"[i]}', line_of(tb, a, py+[.4], 73, 41), 'pelvis', stiff=.46, drag=.12, grav=.9, rad=.008) for i, a in enumerate((-.62, .62))]
capes = [F.chain(f'cape{"abc"[i]}', [(x_, 1.226, z0), (x_*.96, 1.105, z1)], 'spine_03', stiff=.5, drag=.12, grav=.8, rad=.008) for i, (x_, z0, z1) in enumerate(((-.122, -.122, -.132), (0, -.138, -.150), (.122, -.122, -.132)))]
locks = [F.chain(f'lock{"rl"[i]}', [(s_*.119, 1.450, .034), (s_*.112, 1.393, .042), (s_*.088, 1.335, .066)], 'Head', stiff=.6, drag=.14, grav=.7, rad=.012, kind=2) for i, s_ in enumerate((-1, 1))]
gp = F.at(g, 'hand_r'); F.bone('weapon', 'hand_r', gp); ALL = BONES+[q[0] for q in F.bones]; nb = len(ALL); wide_ = lambda W: np.concatenate([W, np.zeros((len(W), nb-W.shape[1]), np.float32)], 1) if W.shape[1] < nb else W
def swing(p, m, runs, across, along, hold=.35):
    """hands the part over to its hanging runs: across = 0 at the first run, 1 at the second and so on, along = how many links below their start"""
    W0 = wide_(p.W); W = np.zeros_like(W0); g_ = m*step(along, -.10, hold); k = np.clip(np.floor(across), 0, len(runs)-2); fr_ = np.clip(across-k, 0, 1); fr_ = fr_*fr_*(3-2*fr_)
    for i, (ns, _) in enumerate(runs):
        share = np.where(k == i, 1-fr_, 0)+np.where(k+1 == i, fr_, 0)
        for j, nm in enumerate(ns): W[:, ALL.index(nm)] += share*g_*(step(along, j-.32, j+.32) if j else 1)*(1-step(along, j+.68, j+1.32) if j < len(ns)-1 else 1)
    p.W = (W+W0*(1-g_)[:, None]).astype(np.float32)
def like_body(P, zone, k=24): i = np.nonzero(zone)[0]; W = b.W[i[cKDTree(b.P[i]).query(P, k=k)[1]]].mean(1); return W
waist = (b.P[:, 1] > .84) & (b.P[:, 1] < 1.10) & (np.abs(b.P[:, 0]) < .2)
for p, runs, ys, nr in ((rb, robes, ry+[.27], 6), (tb, tabs_, py+[.48], 2)):
    W = like_body(p.P, waist); up = step(p.P[:, 1], .90, .985)[:, None]; hip = np.zeros_like(W); hip[:, IDX['pelvis']] = 1
    for sd in 'lr': W[:, IDX['pelvis']] += W[:, IDX['thigh_'+sd]]; W[:, IDX['thigh_'+sd]] = 0
    p.W = W*up+hip*(1-up); a = p.at[:, 3]; swing(p, 1., runs, interp(a, RUN, np.arange(6)) if nr == 6 else np.clip((a+.62)/1.24, 0, 1), interp(-p.P[:, 1], [-1.15]+[-q for q in ys], [-1, 0, 1, 2, 3]))
x, y, z = rb.P.T; k = .6*step(np.abs(np.arctan2(x, -z))/2, .10, .38)*step(y, .94, .80)*(.4+.6*step(y, .34, .62)); rb.W *= (1-k)[:, None]; rb.W[:, IDX['thigh_l']] += k*(x > 0); rb.W[:, IDX['thigh_r']] += k*(x <= 0)          # each half of the robe also goes along with the leg under it, so no knee comes through
def drape(p, front=.2, behind=.5):
    """the cape goes with the arms like the skin under it, a little less where it hangs free in front of the shoulder or behind it"""
    i = np.nonzero(b.P[:, 1] > 1.10)[0]; W0 = b.W[i[cKDTree(b.P[i]).query(p.P, k=40)[1]]].mean(1); L = p.links(); dg = 1/np.maximum(np.asarray(L.sum(1)).ravel(), 1)[:, None]; A = np.stack([W0[:, IDX['upperarm_l']]+W0[:, IDX['lowerarm_l']], W0[:, IDX['upperarm_r']]+W0[:, IDX['lowerarm_r']], W0[:, IDX['clavicle_l']], W0[:, IDX['clavicle_r']]], 1)
    for _ in range(110): A = .5*A+.5*dg*(L@A)
    A[:, :2] *= (1-step(p.P[:, 1], 1.262, 1.205)*interp(p.P[:, 2], [-.10, -.04, .02], [behind, (front+behind)/2, front]))[:, None]; W = np.zeros((len(p.P), len(BONES)), np.float32); W[:, [IDX[q] for q in ('upperarm_l', 'upperarm_r', 'clavicle_l', 'clavicle_r')]] = A; W[:, IDX['spine_03']] = 1-A.sum(1); return W
cp.W = drape(cp); lp.W, co.W = [cp.W[cKDTree(cp.P).query(p.P, k=6)[1]].mean(1) for p in (lp, co)]          # the collar moves exactly like the cape under it
x, y, z = cp.P.T; swing(cp, step(180-np.abs(cp.at[:, 3])*142, 0, 1)*step(np.degrees(np.arctan2(np.abs(x), z-C0[2])), 104, 126), capes, np.clip(x/.122+1, 0, 2), (1.226-y)/.121, .5)
for p in (cp, rb, tb): p.W[p.half_:] = p.W[:p.half_]          # lining and outside always move as one, or the lining would come through in the folds
x, y, z = co.P.T; n_ = .5*step(y, 1.292, 1.335)*step(hyp(x-NECK[0], z-NECK[1]), .095, .080); co.W *= (1-n_)[:, None]; co.W[:, IDX['neck_01']] += n_
x, y, z = hd.P.T; h, sa, v = hd.hsv(); green = (h > .27) & (h < .53) & (sa > .30); n_ = hd.soften(step(hyp(x-NECK[0], z-NECK[1]), .068, .052)*~green*(1-step(y, 1.325, 1.392)), 6); hd.W = np.zeros((len(x), len(BONES)), np.float32); hd.W[:, IDX['Head']] = 1-n_; hd.W[:, IDX['neck_01']] = n_
strand = hd.soften(green & (z > .0) & (np.abs(x) > .078) & (y < 1.450), 5); swing(hd, strand, locks, (x > 0).astype(float), interp(-y, [-1.75, -1.450, -1.393, -1.335], [-1, 0, 1, 2]), .5)
# ---------------------------------------------------------------- a very soft, steady glow in the gems
HAND = (.668, -.053)          # where the little gem on the back of each glove belongs
CUFF = [(.5738, -.0570, .0122, .0365), (-.5665, -.0445, .0120, .0350)]          # middle and half size of the long stones on the two cuffs
def stone(q, grow=0.):
    """how far inside one of them (above 0), and where across it"""
    e = [np.maximum(np.abs(q[:, 0]-cx)-hx, np.abs(q[:, 2]-cz)-hz) for cx, cz, hx, hz in CUFF]; return grow-np.minimum(*e), np.where(q[:, 0] > 0, (q[:, 0]-CUFF[0][0])/CUFF[0][2], (q[:, 0]-CUFF[1][0])/CUFF[1][2]), np.where(q[:, 0] > 0, (q[:, 2]-CUFF[0][1])/CUFF[0][3], (q[:, 2]-CUFF[1][1])/CUFF[1][3])
def gem(p, m, k=.25): h, sa, v = p.hsv(); p.glow = np.maximum(p.glow if p.glow is not None else 0, p.soften(m & (h > .27) & (h < .53) & (sa > .42), 1)*k).astype(np.float32)
x, y, z = b.P.T; gem(b, (np.abs(x) < .030) & (y > 1.0) & (y < 1.072) & (z > .11)); b.glow = np.maximum(b.glow, .25*step(stone(b.P)[0], -.002, .002)*(y > 1.255)); b.glow = np.maximum(b.glow, .2*((hyp(np.abs(x)-HAND[0], z-HAND[1]) < .0062) & (y > 1.25))).astype(np.float32); x, y, z = co.P.T; gem(co, (np.abs(x) < .022) & (z > .075) & (y < 1.29))
# ---------------------------------------------------------------- the floating book sceptre, upright in the right fist
LONG = 1.0; wp = None; wf = f'{GEN}/weapons/w_gigi.glb'
if os.path.exists(wf):
    wp = F.add('weapon', 'weapons/w_gigi.glb', 1500, texel=1.5, bone='weapon'); wp.views(f'{GEN}/weapons', names=('front',), prefix='w_gigi_'); x, y, z = wp.S.T; shaft = (y > -.24) & (y < .07); fx, fz = np.polyfit(y[shaft], x[shaft], 1), np.polyfit(y[shaft], z[shaft], 1); up = unit(v3(fx[0], 1, fz[0])); q = turn(*[(lambda k, a: (k, [a]))(*figure.arc(up, v3(0, 1, 0)))][0])[0]; hold = v3(np.polyval(fx, -.03), -.03, np.polyval(fz, -.03)); V = (wp.S-hold)@q.T; slim = 1-.27*step(V[:, 1], -.265, -.225)*step(V[:, 1], .125, .090); V = V*np.stack([slim, 1+0*slim, slim], 1)*LONG; wp.P = gp+np.stack([-V[:, 2], -V[:, 0], V[:, 1]], 1); gem(wp, np.ones(len(V), bool), .30); say('sceptre from', V[:, 1].min().round(2), 'to', V[:, 1].max().round(2), 'of the grip')
# ---------------------------------------------------------------- three levels. Cloth keeps its even mesh, the glasses get simpler but never break, and what is seen from far away is cut from the sculpt anew
for p, n_, tx in ((b, 540, .40), (hd, 450, .62), (co, 80, .5))+(((wp, 300, .5),) if wp is not None else ()): F.parts.append(twin(p, p.name+'F', n_, tx))
bf = F.parts[[p.name for p in F.parts].index('bodyF')]; x, y, z = bf.P.T; bf.P = bf.P.copy(); bf.P[:, [0, 2]] *= (1-.022/np.maximum(hyp(x, z), .03)*step(np.abs(np.arctan2(x, -z)), 2.35, 2.10)*step(y, .985, .966)*step(y, .62, .70)*(np.abs(x) < .26))[:, None]          # so few triangles need more room under the robe
reduce0, unwrap0, bake0, lods0 = figure.reduce, figure.unwrap, figure.bake, figure.chainlods; kept, owner, sheets, near_ = [], [], {}, {}; TOP = 344
def reduce1(V, N, T, tris):
    p = F.parts[len(kept)]
    if hasattr(p, 'low'): I = p.low
    elif p.name in ('bodyF', 'headF', 'collarF', 'weaponF'): I = lods0(V, N, np.zeros((len(V), 2)), near_[p.name[:-1]], [len(near_[p.name[:-1]])*2]*2+[tris])[2].reshape(-1, 3).astype(int); a = V[I]; w = (np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0])*N[I].sum(1)).sum(1) < 0; I[w] = I[w][:, ::-1]
    else: I = near_[p.name] = reduce0(V, N, T, tris)
    kept.append((p, np.unique(I))); return I
def unwrap1(Q, T, N, size):
    """the cloth gets plain rectangles in a strip along one edge of the atlas, all else is unfolded as usual"""
    own = np.repeat(np.arange(len(kept)), [len(u) for _, u in kept]); start = np.append(0, np.cumsum([len(u) for _, u in kept])); soft = np.array([hasattr(p, 'low') for p, _ in kept]); T0 = T[~soft[own[T[:, 0]]]]; u = np.unique(T0); mp = np.full(len(Q), -1); mp[u] = np.arange(len(u)); vm, T1, uv = unwrap0(Q[u], mp[T0], N[u], size); vm = [u[vm]]; uv = [uv*[1, 1-TOP/2048]]; T1 = [T1]; at = {'robe': ((4, 6), (702, 162, 280, 170)), 'tabard': ((568, 6), (986, 162, 66, 150)), 'cape': ((702, 6), (1056, 162, 400, 70)), 'lapel': ((1056, 238), None)}; o = len(vm[0])
    for i in np.nonzero(soft)[0]:
        p, u = kept[i]; N_ = p.half_; new = {}
        def lay(ids, box, flat): k = box[2]-5, box[3]-5; new_ = np.full(2*N_, -1); new_[ids] = o_[0]+np.arange(len(ids)); vm.append(start[i]+np.searchsorted(u, ids)); uv.append((np.array(box[:2])+2.5+p.flat[flat]*k+[0, 2048-TOP])/2048); o_[0] += len(ids); return new_
        o_ = [o]; a, c = at[p.name]; A = lay(u[u < N_], (*a, *p.size), u[u < N_]); e = np.unique(p.lv['near'][2]); e = e[e >= N_]; E = lay(e, (*a, *p.size), e-N_); B = lay(u[u >= N_], c, u[u >= N_]-N_) if p.under else None; o = o_[0]; lev = {}
        for k, (fr, bk, wl) in p.lv.items(): lev[k] = np.concatenate([A[fr], B[bk] if p.under else np.zeros((0, 3), int), np.where(wl < N_, A[wl], E[wl])])
        sheets[p.name] = lev; T1.append(lev['near'])
    return np.concatenate(vm), np.concatenate(T1), np.concatenate(uv)
def bake1(s, G, V, S, N, who, *a): owner[:] = [who]; return bake0(s, G, V, S, N, who, *a)
def lods1(V, N, U, T, tris):
    nm = [p.name for p in F.parts]; w = np.array(nm)[owner[0][T[:, 0]]]; flat = lambda k: [q[k].ravel().astype(np.uint32) for q in sheets.values()]; pick = lambda m: [T[m].ravel().astype(np.uint32)]; far = np.char.endswith(w, 'F'); mid = w == 'glassesM'; solid = ~(far | mid | (w == 'glasses') | np.isin(w, list(sheets))); left = tris[1]-mid.sum()-sum(len(q)//3 for q in flat('mid'))
    L = lods0(V, N, U, T[solid], [int(solid.sum()), int(left)]); return [np.concatenate(q) for q in ([L[0]]+pick(w == 'glasses')+flat('near'), [L[1]]+pick(mid)+flat('mid'), pick(far)+flat('far'))]
shade0 = figure.shade
def shade1(parts):
    shade0(parts)
    for p in parts:
        if p.name in ('collar', 'collarF'): p.ao, p.occ, p.ridge = p.soften(p.ao, 30), p.soften(p.occ, 30), p.soften(p.ridge, 3)          # white cloth in white cloth: no blotches
figure.reduce, figure.unwrap, figure.bake, figure.chainlods, figure.shade = reduce1, unwrap1, bake1, lods1, shade1
def crisp(c, q):
    """painted by hand: the gems on the gloves and cuffs, too small for the sculpt, and the white of the high collar, where the sculpt is blotchy"""
    x, y, z = q['P'].T; nm = [p.name for p in F.parts]; me = np.isin(q['part'], [0, nm.index('bodyF')]); dx, dz = np.abs(x)-HAND[0], z-HAND[1]; d = np.max([np.abs(dx), np.abs(.5*dx+.866*dz), np.abs(.5*dx-.866*dz)], 0); on = (y > 1.25) & me; lit = np.clip((c@v3(.3, .59, .11))/.75, .5, 1.1)[:, None]; g_ = (step(d, .0112, .0104)*on)[:, None]; e_ = (step(d, .0080, .0072)*on)[:, None]; c = c*(1-g_)+g_*lit*v3(.80, .58, .20); c = c*(1-e_)+e_*lit*v3(.05, .52, .33)*(1+.5*step(dx+dz, .004, -.006))[:, None]
    w = ((1-step(hyp(dx, dz), .026, .036))*step(d, .0108, .0120)*(q['N'][:, 1] > .1)*(y > 1.225)*me)[:, None]; c = c*(1-w)+w*np.clip(c@v3(.3, .59, .11), .58, .72)[:, None]*v3(1.035, .995, .935)          # no yellow stain round the little gem
    d, u, v = stone(q['P']); on = (y > 1.255) & (q['N'][:, 1] > .1) & me; g_ = (step(d, -.0034, -.0024)*on)[:, None]; e_ = (step(d, -.0004, .0006)*on)[:, None]; c = c*(1-g_)+g_*v3(.62, .43, .15); face_ = np.where(d < .0040, np.where(u+.35*v > 0, .72, 1.12), .92+.20*step(np.abs(u+.25*v-.15), .30, .10)); c = c*(1-e_)+e_*v3(.055, .50, .34)*face_[:, None]
    base = q['col']; hi, lo = base.max(1), base.min(1); sat = (hi-lo)/np.maximum(hi, 1e-6); rn = hyp(x-NECK[0], z-NECK[1]); own_ = np.isin(q['part'], [nm.index('collar'), nm.index('collarF')]); i = np.nonzero(own_ | (me & (y > 1.236) & (rn < .130) & ((z < .070) | (np.abs(x) > .030))))[0]; other = ((sat > .36) & (base[:, 0] > base[:, 1]) & (base[:, 1] > base[:, 2]*1.25)) | ((base[:, 1] > base[:, 0]*1.25) & (sat > .3)) | (q['met'][:, 0] > .45)
    if len(i): at_ = np.stack([x[i], y[i], z[i], 9.*own_[i]], 1); w = 1-step(other[i][cKDTree(at_).query(at_, k=48, workers=-1)[1]].mean(1), .35, .62); w = np.where(own_[i], w, w*step(y[i], 1.236, 1.246)*step(rn[i], .130, .120)); k = interp(y[i], [1.236, 1.262, 1.298, 1.36], [.76, .71, .83, .80]); c[i] = c[i]*(1-w[:, None])+(w*k)[:, None]*v3(.86, .825, .775)
    return c.astype(np.float32)
F.finish(light=crisp, meta=dict(solid=1, eye=1.507, weapon='staff', grip=gp.tolist(), tip=(gp+[0, 0, .46]).tolist()))
