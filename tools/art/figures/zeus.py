"""Zeus, king of the gods: grey curls and a long beard under a crown of oak leaves, a blue cloak over one shoulder, a pleated skirt with a key pattern and a bronze thunderbolt to throw."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import figure
from figure import *
from scipy.sparse.linalg import splu
from scipy.interpolate import RBFInterpolator
from scipy.spatial import Delaunay
from scipy.ndimage import map_coordinates, gaussian_filter, distance_transform_edt
hyp, lin, interp = np.hypot, np.linspace, np.interp
F = Figure('zeus', 1.92, 'm'); b = F.body('body.glb', skull=.978, tris=9800)
# the cloak behind him pulls the automatic centring forward, and his middle is a little beside the middle of his reach
d = v3(-.012, 0, -.118-F.dz); b.S += d; b.P = b.S.copy(); F.off = F.off-v3(d[0], 0, 0)/F.k; F.dz += d[2]; b.views(F.lib)
def keepviews(p):
    """settles which picture paints what while the sculpt is still whole, and carries that along when points are thrown away"""
    p.weigh(); old = p.drop
    def drop(bad): u = old(bad); p.vw = {k: w[u] for k, w in p.vw.items()}; return u
    p.drop = drop; return p
keepviews(b)
# ==== 1 what is what on the sculpt
x, y, z = b.S.T; r = z+.118; ax = np.abs(x); h, sa, v = b.hsv(); I = IDX
blue, grey, skin, gold = (h > .52) & (h < .74) & (sa > .35), (sa < .24) & (v > .12), (h < .10) & (sa > .42) & ~((h > .075) & (sa < .62)), (h > .085) & (h < .19) & (sa > .28)
def grown(p, m, n): return m if n < 1 else grown(p, m | (p.links()@m.astype(np.float32) > 0), n-1)
behind = interp(y, [.5, 1.0, 1.25, 1.36, 1.40], [-.107, -.107, -.095, -.140, -.155]); cloak = b.grow(blue & (r < -.18) & (y < 1.2) & (y > .6), (y < 1.50) & ((r < behind) | ((x < -.292) & (y < 1.32)) | (blue & (x < -.17) & (r < -.10) & (y > 1.28))) & (blue | (y < 1.0) | (r < -.165)))
tongue = (ax > .18) & (ax < .31) & (y > .115) & (y < .175) & (r > .078)
leg = b.grow((y < .45) & (y > .2) & (ax > .08) & ~cloak, ~cloak & ~tongue & ((y < .53) | (skin & (y < 1.02) & (ax < .30) & (r < .19))))
belt = b.grow(gold & (y > 1.10) & (y < 1.15) & (ax < .2), gold & (y > np.where(ax < .075, .985, 1.05)) & (y < 1.24) & (ax < .26)); cloth = ~cloak & ~leg & ~belt & (y > .48) & (y < 1.066) & (ax < .36)
top = b.grow((y > 1.72) & (ax < .3), (y > 1.66) & (ax < .3) & ~((x < -.095) & (y < 1.70) & (h > .06) & (h < .35)))
beard = b.grow(grey & (ax < .05) & (y > 1.45) & (y < 1.58) & (r > .15), (grey | (sa < .33)) & (y > 1.40) & (ax < .135) & (r > .02)); mane = b.grow(grey & (ax < .05) & (y > 1.50) & (y < 1.66) & (r < -.10), (grey | (sa < .33)) & (y > 1.40) & (y < 1.74) & (r < .02) & (x > -.125-.35*np.maximum(0, y-1.60)) & (x < .19))
patch = b.grow(blue & (np.abs(x-.01) < .03) & (np.abs(y-1.44) < .03) & (r < -.10), (blue | mane) & (y > 1.34) & (y < 1.53) & (x > -.060) & (x < .095) & (r < -.10)) & ~mane; hands = ax > .803
# ==== 2 off with everything that gets a better one: cloak, skirt, head, hair, beard and hands
whole = Part('whole', data={k: w for k, w in b.__dict__.items() if k not in ('name', 'tris', 'texel', '_A', 'drop')}); whole.S = b.S.copy(); whole.vw = dict(b.vw)
old = cloak | ((x < -.10) & (x > -.345) & (y > 1.49) & (y < 1.665) & (z < -.150) & ~top & ~mane); f_, w_ = scatter(b, 2500000, 5, b.S); u_ = old[b.F[f_]].all(1); CLOAK = mix(b.S, b, f_[u_], w_[u_]); say('samples of the old cloak', len(CLOAK))
b.tint = np.zeros((len(b.S), 4), np.float32); bad = cloak | tongue | cloth | (leg & (y > .775)) | (blue & (y < .57) & (y > .36) & (ax < .2)) | top | beard | mane | (~gold & ~blue & (y > 1.580) & (x > -.112) & (hyp(x+.006, z+.085) < .125)) | (grey & (y > 1.60) & (x > -.112) & (ax < .17)) | patch | hands; bad = b.soften(bad, 2) > .5; b.drop(bad); lab, c = b.pieces(); b.drop(c[lab] < 400)
def loops(T):
    """the open edges of a mesh, as closed runs of points, longest first"""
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
def extend(p, S, F_, near, uv, P=None):
    """new points and faces on a sculpt. near: the old points whose paint each new one takes, uv: the spot of the texture they show"""
    n = len(S)
    for k in ('col', 'rou', 'met', 'tint', 'W', 'glow'):
        if getattr(p, k, None) is not None: setattr(p, k, np.concatenate([getattr(p, k), getattr(p, k)[near]]))
    p.S = np.concatenate([p.S, S]); p.P = np.concatenate([p.P, S if P is None else P]); p.vw = {k: np.r_[w, np.zeros(n, w.dtype)] for k, w in p.vw.items()}; p.F = np.concatenate([p.F, F_]); p.C = np.concatenate([p.C, np.broadcast_to(uv, (len(F_), 3, 2))]); p._A = None
def mend(p, inside, rings=6, rounds=90):
    """stretches a smooth skin over every open edge whose middle lies `inside`"""
    for l in loops(p.F):
        if len(l) < 3 or not inside(p.P[l].mean(0)): continue
        o, k = len(p.S), len(l); q = np.stack([np.arange(k), np.roll(np.arange(k), -1)], 1); t = np.repeat(np.arange(1, rings)/rings, k)[:, None]; at = lambda j, c: l[c] if j == 0 else o+(j-1)*k+c; new = [np.stack([at(j, q[:, 1]), at(j, q[:, 0]), at(j+1, q[:, 0])], 1) for j in range(rings-1)]+[np.stack([at(j, q[:, 1]), at(j+1, q[:, 0]), at(j+1, q[:, 1])], 1) for j in range(rings-1)]+[np.stack([at(rings-1, q[:, 1]), at(rings-1, q[:, 0]), np.full(k, o+(rings-1)*k)], 1)]
        S, P = [np.concatenate([np.tile(V[l], (rings-1, 1))*(1-t)+V[l].mean(0)*t, V[l].mean(0)[None]]) for V in (p.S, p.P)]; extend(p, S, np.concatenate(new), np.r_[np.tile(l, rings-1), l[0]], p.C[np.nonzero((p.F == l[0]).any(1))[0][0], 0], P); A = p.links()[o:]; d = np.asarray(A.sum(1)).ravel()[:, None]
        for V in (p.S, p.P):
            for _ in range(rounds): V[o:] = A@V/d
        say('mended', k, 'edges at', p.P[l].mean(0).round(2))
def fair(p, m, rings):
    """bends a mended place so that it carries on the curve of what lies round it"""
    u = grown(p, m, rings); A = p.links().astype(float); L = (sparse.identity(len(m))-sparse.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(), 1))@A).tocsr()[np.nonzero(grown(p, u, 1))[0]].tocsc(); i, k = np.nonzero(u)[0], np.nonzero(grown(p, u, 2) & ~u)[0]; Lu, Lk = L[:, i], L[:, k]; p.S[i] = splu((Lu.T@Lu+1e-9*sparse.identity(len(i))).tocsc()).solve(-(Lu.T@(Lk@p.S[k]))); p.P[i] = p.S[i]
def shown(p):
    """the colour each point will get, before light and shade"""
    c, w = p.project(p.S, p.normals(p.S, 1), np.arange(len(p.S))); k = (w/(w+.06)*p.believe)[:, None]; c = np.clip(p.col*p.vgain, 0, 1)*(1-k)+np.clip(c, 0, 1)*k; t = p.tint[:, 3:] if p.tint is not None else 0; return (c*(1-t)+(p.tint[:, :3]*t if p.tint is not None else 0)).astype(float)
def repaint(p, m, rings=4, like=None):
    """colours the masked points with what lies round them. like: which of the points round them may lend their colour"""
    t = shown(p); like = np.ones(len(m), bool) if like is None else like; u = grown(p, m, rings) & (m | like); o = grown(p, u, 1) & ~u & like; A = p.links().astype(float); i, o = np.nonzero(u)[0], np.nonzero(o)[0]; Ai, Ao = A[i][:, i], A[i][:, o]; L = sparse.diags(np.asarray(Ai.sum(1)+Ao.sum(1)).ravel()+1e-9)-Ai; p.tint[i, :3] = splu(L.tocsc()).solve(Ao@t[o]+1e-9*t[i]); p.tint[:, 3] = np.maximum(p.tint[:, 3], np.where(u, np.maximum(m, step(p.soften(m, 2*rings), .02, .45)), 0))
def inside(poly, q): c = np.float32(poly).reshape(-1, 1, 2)*1000; return np.array([cv2.pointPolygonTest(c, (float(a*1000), float(d*1000)), True) for a, d in q])/1000
def fill(b, loop, to, back, guide, gap=.006, rings=3, smooth=1e-7):
    """closes a hole with a smooth skin. to(points) -> u, v, height; back(u, v, height) -> points; guide: points it should pass through"""
    u, v, h = to(b.S[loop]); near = np.zeros(len(b.S), bool); near[loop] = True; near = grown(b, near, rings); poly = np.stack([u, v], 1); k = np.stack(to(guide), 1); q = np.concatenate([np.stack(to(b.S[near]), 1), k[inside(poly, k[:, :2]) > .010]])
    f = RBFInterpolator(q[:, :2], q[:, 2], neighbors=90, smoothing=smooth); gu, gv = np.meshgrid(np.arange(u.min(), u.max(), gap), np.arange(v.min(), v.max(), gap)); g = np.stack([gu.ravel(), gv.ravel()], 1); g = g[inside(poly, g) > gap*.55]; Q = np.concatenate([poly, g]); T = Delaunay(Q).simplices; T = T[inside(poly, Q[T].mean(1)) > 0]; mp = np.concatenate([loop, len(b.S)+np.arange(len(g))]); T = mp[T]; S = back(g[:, 0], g[:, 1], f(g))
    e = np.concatenate([b.F[:, [0, 1]], b.F[:, [1, 2]], b.F[:, [2, 0]]]); m = len(b.S)+len(S); have = np.unique(e[:, 0]*m+e[:, 1]); a = Q[np.concatenate([np.arange(len(loop)), np.arange(len(g))+len(loop)])]; ix = np.full(m, -1); ix[mp] = np.arange(len(mp)); q = a[ix[T]]; s_ = (q[:, 1, 0]-q[:, 0, 0])*(q[:, 2, 1]-q[:, 0, 1])-(q[:, 1, 1]-q[:, 0, 1])*(q[:, 2, 0]-q[:, 0, 0]) < 0; T[s_] = T[s_][:, ::-1]; t = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
    if np.isin(t[:, 0]*m+t[:, 1], have).sum() > np.isin(t[:, 1]*m+t[:, 0], have).sum(): T = T[:, ::-1]
    extend(b, S, T, loop[cKDTree(poly).query(g)[1]], b.C[np.nonzero((b.F == loop[0]).any(1))[0][0], 0]); say('filled', len(loop), 'edges with', len(T), 'faces')
# the neck, round its own axis: near the axis of the flat picture of the hole is its top, further out lower down
NECK = v3(-.006, 0, -.085); TIP = .060
def flatneck(q): a, d = q[:, 0]-NECK[0], q[:, 2]-NECK[2]; r = np.maximum(hyp(a, d), 1e-6); k = np.maximum(1.76-q[:, 1], TIP); return a/r*k, d/r*k, r
def upneck(u, v, h): k = np.maximum(hyp(u, v), 1e-6); r = h*np.minimum(k/TIP, 1); return np.stack([NECK[0]+u/k*r, 1.76-np.maximum(k, TIP)+.010*(1-np.minimum(k/TIP, 1)**2), NECK[2]+v/k*r], 1)
n0 = len(b.S); w = np.radians(np.arange(0, 360, 10)); ring = np.concatenate([np.stack([NECK[0]+.0745*np.sin(w), np.full(36, y_), NECK[2]+.078*np.cos(w)], 1) for y_ in (1.655, 1.67, 1.685, 1.6999)]+[np.stack([NECK[0]+q*np.sin([-.5, 0, .5]), np.full(3, y_), NECK[2]+q*np.cos([-.5, 0, .5])], 1) for y_, q in ((1.63, .0755), (1.60, .083), (1.57, .100), (1.54, .121), (1.51, .142))])
fill(b, loops(b.F)[0], flatneck, upneck, ring)
hole = lambda *at: lambda c: any(np.linalg.norm(c-v3(*q)) < q_ for *q, q_ in at)
mend(b, hole((.02, 1.45, -.26, .08), (-.12, 1.417, -.273, .05), (.114, 1.573, -.263, .05), (.24, .136, -.05, .06), (-.24, .14, -.05, .06), (.14, .50, -.19, .10))); new = np.arange(len(b.S)) >= n0; fair(b, new & (b.S[:, 1] < 1.60), 4)
mend(b, lambda c: abs(c[0]) > .75); mend(b, lambda c: c[1] > 1.52 and abs(c[0]) < .2)
i = np.nonzero((np.arange(len(b.S)) >= n0) & (b.S[:, 1] > 1.52) & (b.S[:, 1] < 1.695) & (np.abs(b.S[:, 0]) < .3))[0]; A = b.links()[i]; dg = np.asarray(A.sum(1)).ravel()[:, None]
for _ in range(60): b.S[i] = .4*b.S[i]+.6*(A@b.S/dg)          # irons out the lumps where the neck runs into the shoulders
b.P = b.S.copy()
# paint: the mended skin like the chest beside it; the cloth on his back, which the sculpt took for bronze because the cloak hides it; and all the plates of the shoulder piece in one metal
x, y, z = b.S.T; ax = np.abs(x); new = np.arange(len(b.S)) >= n0; h, sa, v = b.hsv(); bare = (h < .10) & (sa > .42) & (b.met < .3); repaint(b, new, 5, bare | new); q = shown(b); bright = np.median(q[(x > .02) & (x < .15) & (y > 1.38) & (y < 1.46) & (z > .0) & ~new], 0); w = step(b.soften(new, 14), .55, .95)*(y > 1.40)*(ax < .3); b.tint = np.where((w > 0)[:, None], np.c_[b.tint[:, :3]*(1-w[:, None])+bright*w[:, None], np.maximum(b.tint[:, 3], w)], b.tint)
x, y, z = b.S.T; q = shown(b); c = cv2.cvtColor(np.float32(np.clip(q, 0, 1))[None], cv2.COLOR_RGB2HSV)[0]; m = (np.abs(x) < .125) & (y > 1.44) & (y < 1.60) & (z > -.02) & (b.met < .3) & (c[:, 0] < 60) & ((c[:, 1] < .42) | (c[:, 2] < .42)); m |= (np.abs(x) < .125) & (y > 1.44) & (y < 1.60) & (z > -.02) & (b.met < .3) & (c[:, 0] > 60) & (c[:, 0] < 200); say('spots on the chest', int(m.sum())); repaint(b, grown(b, m, 2), 3, bare)
def dip(p, m, spot):
    """gives the masked points the plain paint of one spot of the sculpt: colour, roughness and metal"""
    f = m[p.F].sum(1) > 1; p.C[f] = p.C[np.nonzero((p.F == spot).any(1))[0][0], 0]; p.tint[m, 3] = 0; p.vw = {k: np.where(m, 0, w) for k, w in p.vw.items()}; c = p.col[spot]; p.col[m], p.rou[m], p.met[m] = c, p.rou[spot], p.met[spot]
tin = (b.met > .40) & (y > 1.205) & (y < 1.60) & (z < .02); under = b.grow(tin & (x < -.10) & (x > -.22) & (y > 1.33) & (y < 1.48) & (z < -.2), tin & (x < .07) & (x > -.29) & (y < np.where(x > -.105, 1.515, 1.56))); under = b.soften(under | (new & (y > 1.38) & (y < 1.45) & (x < -.09) & (x > -.3)), 4) > .4
royal = np.nonzero((x < -.05) & (x > -.12) & (y > 1.28) & (y < 1.36) & (z > 0) & (h > .60) & (h < .65) & (sa > .75))[0]; royal = royal[np.argsort(b.col[royal].sum(1))[len(royal)*6//10]]; dip(b, under, royal)
q = shown(b); c = cv2.cvtColor(np.float32(np.clip(q, 0, 1))[None], cv2.COLOR_RGB2HSV)[0]; x, y, z = b.S.T; blue_ = (c[:, 0] > 208) & (c[:, 0] < 246) & (c[:, 1] > .60); m = (b.met < .4) & (y > 1.20) & (y < 1.56) & (z > -.02) & (x > -.20) & (x < .22) & ~blue_ & (((c[:, 0] > 150) & (c[:, 0] < 330)) | (c[:, 1] < .30)) & grown(b, blue_, 7); flesh_ = (c[:, 0] < 40) & (c[:, 1] > .45); m = grown(b, m, 3) & ~flesh_; say('pale spots on the blue cloth', int(m.sum())); repaint(b, m, 2, blue_)
m = (z < -.20) & (x > -.04) & (x < .13) & (y > np.where(x > .02, 1.36, 1.43)) & (y < 1.53) & (b.met < .4) & ~flesh_; say('blue specks on his back', int(m.sum())); repaint(b, grown(b, m, 1), 2, flesh_)
def twin(p, V, ix, far=.02):
    """how far each of the points ix is from the nearest one that faces the other way: small where something is thin"""
    n = p.normals(V, 2); return cKDTree(np.concatenate([V, n*far], 1)).query(np.concatenate([V[ix], -n[ix]*far], 1), workers=-1)[0]
n = b.normals(b.S, 2); i = np.nonzero(blue_ & (y > 1.17) & (y < 1.46) & (x > -.05) & ((n[:, 0]*x+n[:, 2]*(z+.10)) < -.25*hyp(x, z+.10)))[0]; m = np.zeros(len(x), bool); m[i[twin(b, b.S, i) < .009]] = True; m = b.soften(m, 2) > .5; say('inner skin of the cloth across his belly', int(m.sum())); b.drop(m); lab, c = b.pieces(); b.drop(c[lab] < 400)          # two skins 2 mm apart would tangle in the simpler meshes, and nobody can see the inner one
# ==== 4 the skeleton, by hand: he stands with splayed legs and leans back a little, the motions want him straight
F.fit(spine_01=(0, 1.150, -.035), spine_02=(0, 1.271, -.045), spine_03=(0, 1.410, -.072), neck_01=(0, 1.621, -.112), Head=(0, 1.707, -.082), clavicle=(.036, 1.550, -.053), upperarm=(.243, 1.525, -.130), upperarm_r=(-.267, 1.525, -.130), lowerarm=(.518, 1.392, -.128), lowerarm_r=(-.542, 1.390, -.130), hand=(.788, 1.388, -.059), hand_r=(-.812, 1.390, -.083), knuckle=(.878, 1.388, -.059), knuckle_r=(-.902, 1.390, -.083),
      thigh=(.110, 1.020, -.055), calf=(.179, .550, -.083), calf_r=(-.162, .550, -.090), foot=(.238, .095, -.123), foot_r=(-.240, .095, -.133), ball=(.300, .016, -.015), ball_r=(-.305, .016, -.026))
def shift(names, d):
    for n in names.split(): F.D[n] = F.D[n]+v3(*d)
shift('spine_01', (0, 0, .020)); shift('spine_02', (0, 0, .043)); shift('spine_03 neck_01 Head clavicle_l clavicle_r', (0, 0, .070)); shift('upperarm_l lowerarm_l hand_l', (.012, 0, .072)); shift('upperarm_r lowerarm_r hand_r', (.012, 0, .072))
E = np.eye(len(BONES), dtype=np.float32); of = lambda n: E[I[n]]
def straighten(p):
    """who follows which bone, with the hard pieces each on one bone, and then the straight pose"""
    x, y, z = p.S.T; ax = np.abs(x); W = F.bind(p.S); hard = p.met > .5
    for m, n in ((hard & (y > .98) & ((y < 1.205) | ((ax < .075) & (y < 1.245) & (z > .05))) & (ax < .3), 'pelvis'), (hard & (y < .56) & (y > .085) & (x > 0), 'calf_l'), (hard & (y < .56) & (y > .085) & (x < 0), 'calf_r'), (hard & (x > .55) & (x < .82), 'lowerarm_l'), (hard & (x < -.55) & (x > -.82), 'lowerarm_r')): k = step(p.soften(m, 4), .3, .7)[:, None]; W = W*(1-k)+k*of(n)
    p.W = W.astype(np.float32); p.P = F.move(p.S, p.W)
straighten(b); F.nb = len(BONES)
# the soles were tilted: level them, and set him on the ground
for sd in 'lr':
    k = (b.W[:, I['foot_'+sd]]+b.W[:, I['ball_'+sd]])[:, None]; at = F.D['foot_'+sd]; R7 = turn((1, 0, 0), [math.radians(7.4)])[0]; b.P = b.P+k*((b.P-at)@R7.T+at-b.P); F.D['ball_'+sd] = (F.D['ball_'+sd]-at)@R7.T+at
UP = -np.percentile(b.P[(b.P[:, 1] < .06)][:, 1], 1); b.P[:, 1] += UP; say('raised by', round(float(UP), 4)); [F.D.__setitem__(n, F.D[n]+v3(0, UP, 0)) for n in F.D]
# ==== 5 the finely sculpted head. head() finds its size and place by the face of the old one; what stays of it is decided here
whole.W = F.bind(whole.S); whole.P = F.move(whole.S, whole.W); F.b = whole; hd = F.head('head.glb', cut=1.0, tris=5800, keep=lambda p: np.ones(len(p.S), bool)); F.b = b; hd.seam = hd.seamcol = hd.W = None; keepviews(hd)
# its golden collar and its shoulders go, the body has its own. Its neck stays, and dives into the body where the two meet
NAPE = v3(-.006, 0, -.015); CUT = 1.640; hd.tint = np.zeros((len(hd.S), 4), np.float32); x, y, z = hd.P.T; h, sa, v = hd.hsv(); iron, flesh = hd.met > .5, (h < .10) & (sa > .38)
hd.drop(hd.soften((iron & (y < 1.665)) | (flesh & (y < CUT) & (z < .10)) | grown(hd, (sa > .30) & (y < 1.60) & (z > .04), 2), 2) > .4); lab, c = hd.pieces(); hd.drop(c[lab] < 300)
bt = cKDTree(b.P); bn = b.normals(b.P, 3); x, y, z = hd.P.T; h, sa, v = hd.hsv(); flesh = (h < .10) & (sa > .34) & (hd.met < .5); hd.tint = np.c_[np.tile(bright, (len(x), 1)), hd.soften(flesh & (z < .085), 3)*step(y, 1.750, 1.700)].astype(np.float32)
# his hair falls to a point between the shoulder blades, and his beard ends in a curl. The sculpt of the head stops at its collar, so both are drawn out to the length they have on the body
x, y, z = hd.P.T; hair = (1-hd.soften(flesh, 2))*(hd.met < .5); back = hair*step(z, .035, -.030)*step(y, 1.795, 1.775); t = np.clip((1.79-y)/.205, 0, 1.05); wide = np.abs(x); drop = (1.585-interp(wide, [0, .03, .07, .12, .17, .20], [1.448, 1.468, 1.508, 1.560, 1.590, 1.592]))*t**1.35*back
z1 = z-back*interp(wide, [0, .10, .135, .19], [1, 1, .72, 0])*interp(y, [1.585, 1.62, 1.66, 1.72, 1.785], [.088, .080, .060, .022, 0])+back*step(y-drop, 1.50, 1.44)*.016; hd.P = np.stack([x*(1-.30*back*t**2*np.exp(-(x/.11)**2)), y-drop, z1], 1)
x, y, z = hd.P.T; s_ = np.clip((1.600-y)/.112, 0, 1)*hair*(z > .06); k = 1-.84*s_**3; hd.P = np.stack([.004+.016*s_**2+(x-.004)*k, y-.054*s_**2, .152+.010*s_**2+(z-.152)*k], 1)
def clear(p, m, gap, rounds=9, far=45, on=None):
    """moves the masked points out of the body until they keep `gap` from it. Neighbours go along, so locks keep their shape. on: something else than the body, as (tree, points, normals)"""
    tree, V, N = on or (bt, b.P, bn); A = p.links(); dg = 1/np.maximum(np.asarray(A.sum(1)).ravel(), 1)[:, None]; ix = np.nonzero(m > .02)[0]
    for _ in range(rounds):
        d, i = tree.query(p.P[ix]); h_ = ((p.P[ix]-V[i])*N[i]).sum(1); need = np.clip(gap-h_, 0, .03)*(d < .09)*(1 if on is None else d**2-h_**2 < .012**2)*m[ix]; u = np.zeros((len(p.P), 3)); u[ix] = need[:, None]*N[i]; top = np.linalg.norm(u, axis=1).max()
        for _ in range(far): u = .4*u+.6*dg*(A@u)
        p.P = p.P+u*min(2.2, top/max(1e-6, np.linalg.norm(u, axis=1).max()))
    say('cleared, still inside', int((need > .003).sum()), 'of', len(ix))
clear(hd, hd.soften(hair*(hd.P[:, 1] < 1.70)*(hd.P[:, 2] < .03)*step(hd.P[:, 0], -.115, -.075), 6), .010)          # over his right shoulder the hair may sink into the armour
def lip(p, l, reach=.045, rings=4):
    """the lower edge of hair and beard: even, resting on the body where it is near, and closed by a funnel that ends inside the neck"""
    k = len(l); L = p.P[l]
    for _ in range(12): L = .5*L+.25*(np.roll(L, 1, 0)+np.roll(L, -1, 0))
    d, i = bt.query(L); L = L+(b.P[i]-bn[i]*.004-L)*(step(d, reach, reach*.6)*(((L-b.P[i])*bn[i]).sum(1) > -.004))[:, None]; u = np.zeros((len(p.P), 3)); u[l] = L-p.P[l]; w = np.zeros(len(p.P)); w[l] = 1; A = p.links(); dg = 1/np.maximum(np.asarray(A.sum(1)).ravel(), 1); fix = u[l].copy()
    for _ in range(10): u, w = dg[:, None]*(A@u), dg*(A@w); u[l], w[l] = fix, 1
    p.P = p.P+u*np.minimum(1, w*1.0)[:, None]**.5; p.P[l] = L; a, r = np.arctan2(L[:, 0]-NAPE[0], L[:, 2]-NAPE[2]), hyp(L[:, 0]-NAPE[0], L[:, 2]-NAPE[2]); o = len(p.S); P = []
    for j in range(1, rings+1): t = j/rings; q = r*(1-t**.6)+.045*t**.6; P.append(np.stack([NAPE[0]+q*np.sin(a), L[:, 1]*(1-t**1.6)+1.700*t**1.6, NAPE[2]+q*np.cos(a)], 1))
    at = lambda j, c: l[c] if j == 0 else o+(j-1)*k+c; q0, q1 = np.arange(k), np.roll(np.arange(k), -1); T = np.concatenate([np.concatenate([np.stack([at(j, q1), at(j, q0), at(j+1, q0)], 1), np.stack([at(j, q1), at(j+1, q0), at(j+1, q1)], 1)]) for j in range(rings)]); extend(p, np.tile(p.S[l], (rings, 1)), T, np.tile(l, rings), p.C[np.nonzero((p.F == l[k//2]).any(1))[0][0], 0], np.concatenate(P)); p.tint[o:] = (.17, .17, .19, 1.); h, sa, v = p.hsv(); fl = ((h < .10) & (sa > .34) & (p.met < .5))[l]*(np.abs(a) > .75)*(np.abs(a) < 2.4)
    for _ in range(6): fl = (fl+np.roll(fl, 1)+np.roll(fl, -1))/3
    p.curl = np.zeros(len(p.S)); p.curl[o:] = 1; p.drop(np.r_[np.zeros(o, bool), np.tile(fl > .45, rings)])          # under bare skin it needs no funnel: that edge lies in the body. `curl` marks the funnel
x, y, z = hd.P.T; h, sa, v = hd.hsv(); m = hd.soften((h < .10) & (sa > .34) & (hd.met < .5) & (z < .10) & (y < 1.74) & (hyp(x-NAPE[0], z-NAPE[2]) < .13), 4)*step(y, 1.712, 1.668); i = np.nonzero(m > .02)[0]
for _ in range(3): d, j = bt.query(hd.P[i], k=6); h_ = ((hd.P[i][:, None]-b.P[j])*bn[j]).sum(2).mean(1); u = np.zeros_like(hd.P); u[i] = -(np.maximum(h_, -.006)+.006)[:, None]*unit(bn[j].mean(1))*(d[:, :1] < .05); hd.P = hd.P+np.stack([hd.soften(u[:, k], 3) for k in range(3)], 1)*m[:, None]
x, y, z = hd.P.T; m = hd.soften((h < .10) & (sa > .34) & (hd.met < .5) & (z < .09) & (y < 1.75) & (hyp(x-NAPE[0], z-NAPE[2]) < .13), 4)*step(y, 1.745, 1.715); A = hd.links(); dg = 1/np.maximum(np.asarray(A.sum(1)).ravel(), 1)[:, None]
for _ in range(24): hd.P = hd.P+(.6*m)[:, None]*(dg*(A@hd.P)-hd.P)
x, y, z = b.P.T; r_ = hyp(x-NAPE[0], z-NAPE[2]); k = 1-.27*step(y, 1.668, 1.700)*step(r_, .16, .12); b.P[:, 0], b.P[:, 2] = NAPE[0]+(x-NAPE[0])*k, NAPE[2]+(z-NAPE[2])*k
say('the neck of the head goes in by up to', round(float(np.abs(u).max()), 3))
L_ = loops(hd.F); say('edges of the head', [len(l) for l in L_]); mend(hd, lambda c: len(L_) and np.linalg.norm(c-hd.P[L_[0]].mean(0)) > .001); lip(hd, loops(hd.F)[0])
# the pale spots the pictures left: the end of the golden band, and a grey wedge on the blue cap
def dye(p, m, c, soft=3): w = p.soften(m, soft)[:, None]; k = np.maximum(p.tint[:, 3:], w); p.tint = np.concatenate([p.tint[:, :3]*(1-w)+np.asarray(c)*w, k], 1).astype(np.float32)
x, y, z = hd.P.T; q = shown(hd); lum = q@v3(.3, .59, .11); hs = cv2.cvtColor(np.float32(np.clip(q, 0, 1))[None], cv2.COLOR_RGB2HSV)[0]; band = (hd.met > .5) & (y > 1.775) & (y < 1.86) & (hyp(x, z) > .085); dye(hd, band & (np.abs(x) > .070) & (hs[:, 1] < .42) & (lum > .30), (.50, .35, .15)); cap = (z < .02) & (y > 1.83) & (hd.met < .5); dye(hd, grown(hd, cap & (hs[:, 1] < .50), 5), np.median(q[cap & (hs[:, 1] > .6) & (lum > .22)], 0), 5)
# ==== 6 his hands. In the sculpt they are open and flat, with fingers that will not close, so he borrows the good hands of another figure
arm = np.nonzero((np.abs(b.P[:, 0]) > .45) & (np.abs(b.P[:, 0]) < .60))[0]; q = shown(b)[arm]; l = q@v3(.3, .59, .11); TAN = np.median(q[(l > np.percentile(l, 45)) & (l < np.percentile(l, 85))], 0); say('skin of the arms', TAN.round(2)); CUFF = {}
for sd, sg in (('l', 1), ('r', -1)):          # where each bracer ends. The skin that closes it is moved a little way in
    u = b.P[:, 0]*sg; m = (b.met > .5) & (u > .6); e = np.percentile(u[m], 99.8); q = b.P[m & (u > e-.012)]; CUFF[sd] = v3(e, *((q.min(0)+q.max(0))/2)[1:]); b.drop(b.soften((b.met <= .5) & (u > e-.05), 2) > .5); lab, c = b.pieces(); b.drop(c[lab] < 400); n = len(b.S); l = next(l for l in loops(b.F) if b.P[l, 0].mean()*sg > e-.05); c, R = b.P[l].mean(0), hyp(*(b.P[l]-b.P[l].mean(0))[:, 1:].T).mean(); q = b.P[l].copy()
    for _ in range(10): q = .5*q+.25*(np.roll(q, 1, 0)+np.roll(q, -1, 0))
    b.P[l] = q; mend(b, lambda q: q[0]*sg > e-.06, 4, 40); r = hyp(*(b.P[n:]-c)[:, 1:].T); b.P[n:, 0] = sg*(np.abs(b.P[n:, 0])*.2+.8*abs(c[0])-.020*step(r/R, .98, .80)); b.tint[n:] = (.13, .085, .05, 1)          # dark inside
k = step(np.abs(b.P[:, 0]), .655, .69)[:, None]; b.W = (b.W*(1-k)+k*np.where(b.P[:, :1] > 0, of('lowerarm_l'), of('lowerarm_r'))).astype(np.float32)          # the bracers and what closes them stay stiff
def palm(sd, tris):
    sg = 1 if sd == 'l' else -1; p = F.add('hand_'+sd, 'maelis/body.glb', tris, texel=1.5); q = p.S-v3(0, p.S[:, 1].min(), 0); h, sa, v = p.hsv(); skin_ = (h > .42) & (h < .62) & (sa > .4) & (q[:, 1] > .5); p.drop(~p.grow(skin_ & (q[:, 0]*sg > .44), skin_ & (q[:, 0]*sg > .399))); lo = p.box[0][1]; e, cy, cz = CUFF[sd]
    u = (np.abs(p.S[:, 0])-.402)*2.20; k = .76+.24*step(u, .004, .060); p.P = np.stack([sg*(e-.022+u), cy+(p.S[:, 1]-lo-.635)*1.79*k, cz+(p.S[:, 2]+.034)*1.72*k], 1); q = np.abs(F.D['hand_'+sd][0]); k = step(np.abs(p.P[:, 0]), q-.026, q+.022)[:, None]; p.W = (k*of('hand_'+sd)+(1-k)*of('lowerarm_'+sd)).astype(np.float32);          # the cut edge stays inside the bracer
    l = p.col@v3(.3, .59, .11); p.tint = np.c_[np.clip(TAN*(l/np.median(l))[:, None]**.35, 0, 1), np.ones(len(l))].astype(np.float32); p.mr[...] = (0, .62, 0); p.met[:] = 0; return p
hl, hr = palm('l', 720), palm('r', 760)
def close(p, sd, **k):
    """fist() works on the body, so for a moment this hand is the body. Afterwards the creases it leaves are smoothed"""
    keep, j, S = F.b, F.Js['hand_'+sd], p.S; F.b, F.Js['hand_'+sd], p.S = p, F.D['hand_'+sd], p.P.copy(); g = F.fist(sd, **k); V = p.curl; p.S, p.curl = S, None; F.b, F.Js['hand_'+sd] = keep, j; A = p.links(); dg = 1/np.maximum(np.asarray(A.sum(1)).ravel(), 1)[:, None]
    for r in (.5, -.52)*7: V = V+r*(dg*(A@V)-V)
    p.P = V; return g
def hollow(p, g, half=.030):
    """middle and size of the thickest round bar along Z that fits into the closed hand near g"""
    N = p.normals(p.P, 1); m = np.abs(p.P[:, 2]-g[2]) < half; q, n = p.P[m][:, :2], N[m][:, :2]; X, Y = np.meshgrid(np.arange(-.03, .05, .001), np.arange(-.02, .05, .001)); c = np.stack([X.ravel(), Y.ravel()], 1)+g[:2]; d, i = cKDTree(q).query(c, k=9); free = (((c[:, None]-q[i])*n[i]).sum(2) > 0).mean(1) > .8; ray = np.zeros(len(c), bool)
    for j in np.nonzero(free)[0]: w = q-c[j]; o = np.hypot(*w.T); a = np.arctan2(w[:, 1], w[:, 0])[o < .045]; ray[j] = (np.histogram(a, 18, (-np.pi, np.pi))[0] > 0).sum() >= 15
    j = np.argmax(np.where(free & ray, d[:, 0], 0)); return np.r_[c[j], g[2]], float(d[j, 0])
grip = close(hr, 'r', curl=(45, 90, 60), thumb=(-.85, -.40, -.30), bend=45); grip, BAR = hollow(hr, grip); say('grip', grip.round(3), 'room for a bar of', round(BAR, 4))
# ==== 7 clean cloth: breeches under the skirt, the skirt with its front panel, and the cloak
def plain(name, V, T, c, tris=None, texel=.6, rough=.8, metal=0.): n = len(V); return Part(name, tris=tris or len(T), texel=texel, data=dict(S=V, P=V.copy(), F=T, C=np.zeros((len(T), 3, 2)), col=np.tile(np.asarray(c, float), (n, 1)), rou=np.full(n, rough), met=np.full(n, float(metal)), base=np.tile(np.float32(c), (8, 8, 1)), mr=np.tile(np.float32((0, rough, metal)), (8, 8, 1))))
q = shown(b); x, y, z = b.S.T; hs = cv2.cvtColor(np.float32(np.clip(q, 0, 1))[None], cv2.COLOR_RGB2HSV)[0]; m = (hs[:, 0] > 205) & (hs[:, 0] < 250) & (hs[:, 1] > .5) & (y > 1.24) & (y < 1.46) & (z > 0) & (b.met < .4); ROYAL = np.median(q[m], 0); m = (b.met > .6) & (np.abs(x) < .3) & (y > 1.08) & (y < 1.18); GOLD = np.median(q[m], 0); say('blue', ROYAL.round(3), 'gold', GOLD.round(3)); TRIM = np.clip(GOLD*1.45, 0, 1)
def quads(rows, cols, wrap=False, o=0):
    i, j = np.meshgrid(np.arange(rows-1), np.arange(cols if wrap else cols-1), indexing='ij'); a = i*cols+j; c = i*cols+(j+1) % cols; return o+np.concatenate([np.stack([a, a+cols, c], 2).reshape(-1, 3), np.stack([c, a+cols, c+cols], 2).reshape(-1, 3)])
def breech(sg, n=16):
    P = b.P[(b.P[:, 0]*sg > -.01) & (b.P[:, 1] > .66) & (b.P[:, 1] < .80)]; a = np.radians(np.arange(n)*360/n); c0 = v3(sg*.112, 0, -.021); rows = []
    def ring(y_):
        q = P[np.abs(P[:, 1]-y_) < .007]-c0; w = np.arctan2(q[:, 0], q[:, 2]); r = hyp(q[:, 0], q[:, 2]); return np.array([(lambda m: np.percentile(r[m], 95) if m.sum() > 3 else np.nan)(np.abs((w-t+np.pi) % (2*np.pi)-np.pi) < .22) for t in a])
    top = np.nanmax([ring(q) for q in (.735, .75, .765)], 0)+.006
    for y_, k in ((.698, None), (.702, 0), (.735, 1), (.79, 1), (.88, 1), (.97, 1), (1.065, 1)):
        r = ring(.702)-.002 if k is None else ring(.705)+.005 if k == 0 else top; s_ = interp(y_, [.735, .79, .88, .97, 1.065], [1, .95, .84, .72, .50]); c = c0+v3(sg*interp(y_, [.79, 1.065], [0, -.020]), y_, interp(y_, [.79, 1.065], [0, -.024])); rows.append(c+np.stack([r*np.sin(a)*s_, 0*a, r*np.cos(a)*s_], 1))
    return np.concatenate(rows), quads(len(rows), n, True)
V0, T0 = breech(1); V1, T1 = breech(-1); br = plain('breeches', np.concatenate([V0, V1]), np.concatenate([T0, T1+len(V0)]), ROYAL*.55); a = br.P[br.F]; c = np.stack([np.where(br.F[:, 0] < len(V0), .112, -.112), a[:, :, 1].mean(1), np.full(len(a), -.021)], 1); w = (np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0])*(a.mean(1)-c)).sum(1) < 0; br.F[w] = br.F[w][:, ::-1]; sd = (np.arange(len(br.P)) < len(V0))[:, None]; k = step(br.P[:, 1], .88, 1.05)[:, None]; br.W = (k*of('pelvis')+(1-k)*np.where(sd, of('thigh_l'), of('thigh_r'))).astype(np.float32); F.parts.append(br)          # each leg of it goes with its own thigh
f_, w_ = scatter(br, 60000); q = mix(br.P, br, f_, w_); a = br.P[br.F]; n = unit(np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0]))[f_]; i = np.nonzero((np.abs(b.P[:, 0]) < .30) & (b.P[:, 1] > .702) & (b.P[:, 1] < .95) & (b.met < .5))[0]; j = cKDTree(q).query(b.P[i])[1]; h_ = ((b.P[i]-q[j])*n[j]).sum(1); b.P[i] -= (np.maximum(0, h_+.006)*step(b.P[i, 1], .702, .716))[:, None]*n[j]; say('thighs drawn in under the breeches', int((h_ > 0).sum()))
def cloth(name, V, away, kr, kc, thick, extra, soft=None, texel=1., mid=None, far=None, tall=None):
    """A panel of cloth from rows x columns of places on its outer side. All of them carry the paint, every kr-th row and kc-th column makes the real mesh, so it bends evenly, and its lining (a part of its own, with less paint) has the same triangles, so it never shows through.
    soft: the same places without steps, for the light. mid, far: (rows, columns) of the simpler meshes. tall: how high each row of the real mesh is on the picture, in metres. extra: more numbers per place, for the painter. `at`: height above the hem, share of the way down, extra"""
    nr, nc = V.shape[:2]; face = lambda G: unit(np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0))); turned = lambda n: n*np.sign((n*away).sum(-1).mean()); n = turned(face(V if soft is None else soft)); P = np.concatenate([V.reshape(-1, 3), (V-n*thick).reshape(-1, 3)]); g = turned(face(V)).reshape(-1, 3); n = n.reshape(-1, 3); N = nr*nc; id_ = np.arange(N).reshape(nr, nc)
    def tri(a, c):
        k = id_[np.ix_(a, c)]; p, q, r, t = k[:-1, :-1].ravel(), k[:-1, 1:].ravel(), k[1:, 1:].ravel(), k[1:, :-1].ravel(); s_ = (np.linalg.norm(P[p]-P[r], axis=1) < np.linalg.norm(P[q]-P[t], axis=1))[:, None]; T = np.concatenate([np.where(s_, np.stack([p, q, r], 1), np.stack([p, q, t], 1)), np.where(s_, np.stack([p, r, t], 1), np.stack([q, r, t], 1))]); a_ = P[T]; w = (np.cross(a_[:, 1]-a_[:, 0], a_[:, 2]-a_[:, 0])*g[T[:, 0]]).sum(1) < 0; T[w] = T[w][:, ::-1]
        e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); _, inv, cn = np.unique(np.sort(e, 1), axis=0, return_inverse=True, return_counts=True); e = e[cn[inv.ravel()] == 1]; return np.concatenate([T, np.stack([e[:, 1], e[:, 0], e[:, 0]+N], 1), np.stack([e[:, 1], e[:, 0]+N, e[:, 1]+N], 1)]), T[:, ::-1]
    (T, B), (L, LB) = tri(np.arange(nr), np.arange(nc)), tri(np.arange(0, nr, kr), np.arange(0, nc, kc)); p = plain(name, P, T, (.5, .5, .5), tris=len(L), texel=texel); p.low = L; q = plain(name+'_in', P[N:].copy(), B, ROYAL*.5, tris=len(LB), texel=.45); q.low = LB
    d = np.vstack([np.zeros(nc), np.cumsum(np.linalg.norm(np.diff(V, axis=0), axis=2), 0)]); one = np.concatenate([(d[-1]-d)[..., None], np.repeat(lin(0, 1, nr)[:, None, None], nc, 1), extra], 2).reshape(-1, 2+extra.shape[2]); p.at = np.concatenate([one, one]); q.at = one; p.half_, p.shape, p.inner = N, (nr, nc), q; r_, c_ = np.indices((nr, nc)); q.S = np.stack([c_*(np.linalg.norm(np.diff(V, axis=1), axis=2).sum(1).mean()/(nc-1)), -r_*(d[-1].mean()/(nr-1)), 0.*r_], -1).reshape(-1, 3); p.S = np.concatenate([q.S, q.S+v3(0, 0, .05)]); nn = np.concatenate([n, -n]); p.normals = lambda V, rounds=2: nn; q.normals = lambda V, rounds=2: -n; p.donor = b; p.spec = q.spec = .6
    for k, g_ in (('mid', mid), ('far', far)): t_ = tri(*[np.asarray(i) for i in g_])[1]; setattr(q, k, t_); setattr(p, k, t_[:, ::-1])
    lens = np.linalg.norm(np.diff(V, axis=1), axis=2).max(0); u_ = np.append(0, np.cumsum(lens)); v_ = interp(np.arange(nr), np.arange(0, nr, kr), -np.asarray(tall)) if tall is not None else -d.mean(1); flat = np.stack(np.broadcast_arrays(u_[None], v_[:, None], 0.), -1).reshape(-1, 3)+v3(9*len(F.parts), 0, 0); r_, c_ = np.indices((nr, nc)); rim_ = .004*np.stack([(c_ == nc-1)*1.-(c_ == 0), (r_ == 0)*1.-(r_ == nr-1), 0*r_], -1).reshape(-1, 3); p.flat_ = np.concatenate([flat, flat+rim_]); q.flat_ = flat          # spread out on the picture as one straight rectangle
    F.parts.extend([p, q]); say(name, len(L), '+', len(LB), 'triangles'); return p          # S is only for looking up colours, here by row and column: so a hem follows the edge of the simple mesh, and the lining is never mistaken for the outside
def painted(p, rule, n=1500000): f_, w_ = scatter(p, n, 5, p.S); p.donorS, p.donorN, p.donorC = mix(p.S, p, f_, w_), unit(mix(p.normals(p.S), p, f_, w_)), rule(mix(p.at, p, f_, w_)).astype(np.float32); q = rule(p.at); p.col, p.rou, p.met = q[:, :3], q[:, 4], q[:, 5]; return p
def paint(c, *layers):
    """layers of (mask 0..1, colour, roughness, metal) over a colour. Returns what the baker wants: rgb, 1, roughness, metal"""
    n = len(layers[0][0]); o = np.concatenate([np.broadcast_to(c, (n, 3)), np.ones((n, 1)), np.full((n, 1), .80), np.zeros((n, 1))], 1)
    for m, k, r, t in layers: m = np.clip(m, 0, 1)[:, None]; o = o*(1-m)+m*np.concatenate([np.broadcast_to(k, (n, 3)), np.ones((n, 1)), np.full((n, 1), r), np.full((n, 1), t)], 1)
    return o
KEY = np.array([[1, 1, 1, 1, 1, 0], [1, 0, 0, 0, 1, 0], [1, 0, 1, 1, 1, 0], [1, 0, 0, 0, 0, 0], [1, 1, 1, 1, 1, 1]], float)          # one turn of the Greek key, five lines high
def meander(u, v): """u: along the band, 1 for each turn; v: 0 at its lower edge, 1 at its upper"""; j, i = np.floor(u*6).astype(int) % 6, np.floor((1-v)*5).astype(int); return KEY[np.clip(i, 0, 4), j]*((v > 0) & (v < 1))
band = lambda v, a, c, e=.0006: step(v, a-e, a+e)*step(v, c+e, c-e)
# ---- the two rims of the golden collar go on across his throat, where the sculpt has the beard. Only he himself sees that, looking down
def rim(name, pts, r, n=15, k=6):
    pts = np.array(pts); t = lin(0, len(pts)-1, n); xy = np.stack([gaussian_filter(interp(lin(0, len(pts)-1, 90), np.arange(len(pts)), pts[:, i]), 5, mode='nearest')[np.round(lin(0, 89, n)).astype(int)] for i in (0, 1)], 1); m = (b.P[:, 2] > 0) & (b.P[:, 1] > 1.45) & (b.P[:, 1] < 1.66); q = b.P[m]; z_ = np.array([np.percentile(q[np.hypot(*(q[:, :2]-c).T) < .007][:, 2], 90) for c in xy]); z_ = gaussian_filter(z_, 1.2, mode='nearest')-r*(.35+1.1*step(np.minimum(np.arange(n), np.arange(n)[::-1]), 2.6, 0)); P = np.column_stack([xy, z_]); d = unit(np.gradient(P, axis=0)); u = unit(np.cross(d, v3(0, 0, 1))); w = np.cross(u, d); a = np.arange(k)*2*np.pi/k; s_ = np.minimum(1, .55+.45*np.minimum(np.arange(n), np.arange(n)[::-1]))[:, None, None]; V = (P[:, None]+r*s_*(np.cos(a)[None, :, None]*u[:, None]+np.sin(a)[None, :, None]*w[:, None])).reshape(-1, 3); T = quads(n, k, True); c = V[T].mean(1)-P[T[:, 0]//k]; t = V[T]; f = (np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0])*c).sum(1) < 0; T[f] = T[f][:, ::-1]; p = plain(name, V, T, RING, texel=.9, rough=.36, metal=.85); p.W = b.W[cKDTree(b.P).query(V)[1]]; F.parts.append(p); return p
x, y, z = b.P.T; RING = np.median(shown(b)[(b.met > .6) & (np.abs(x) < .13) & (np.abs(x) > .06) & (y > 1.50) & (y < 1.60) & (z > .05)], 0); say('collar', RING.round(2))
rims = rim('rim1', [(-.100, 1.5365), (-.070, 1.5305), (-.040, 1.527), (-.005, 1.524), (.030, 1.525), (.070, 1.5305), (.096, 1.539)], .0088), rim('rim2', [(-.112, 1.583), (-.085, 1.573), (-.055, 1.561), (-.020, 1.553), (.005, 1.5515), (.040, 1.556), (.066, 1.566), (.092, 1.583)], .0080)
# ---- the skirt: a pleated ring, open in front, where it is pale blue, and a panel that hangs over the opening. So each leg can lift its own half. Places are given by direction from the middle (degrees, 0 in front) and height
AXZ = -.05; ways, tall = [0, 30, 45, 60, 90, 120, 150, 180], [1.09, 1.05, .97, .85, .74, .61, .50]; RAD = np.array([[.156, .148, .156, .166, .174, .162, .126, .102], [.160, .162, .172, .180, .190, .178, .140, .114], [.174, .186, .198, .205, .216, .202, .162, .138], [.181, .206, .218, .226, .236, .219, .180, .156], [.184, .215, .229, .241, .252, .236, .192, .165], [.187, .222, .238, .256, .277, .260, .206, .178], [.189, .226, .244, .266, .293, .277, .216, .186]])
g0, g1 = np.meshgrid(interp(-lin(1.10, .46, 129), [-q for q in tall], np.arange(7)), interp(np.arange(181), ways, np.arange(8)), indexing='ij'); RAD = gaussian_filter(map_coordinates(RAD, [g0, g1], order=1), (6, 8), mode=('nearest', 'mirror')); base = lambda a, y_: map_coordinates(RAD, [(1.10-y_)/.64*128, np.abs(a)], order=1, mode='nearest')
KR, KC, NH = 9, 8, 14; rows = [1.09, 1.045, .97, .88, .79, .70]; gr = np.arange(6*KR+1)/KR; half = NH-np.abs(np.arange(2*NH*KC+1)/KC-NH); sgn = np.sign(NH*KC-np.arange(len(half))+1e-9); across = (np.arange(4*KC+1)/KC-2)/2          # half: columns from the front opening (0) to the middle of the back (14), first down her left side; across: -1 to 1 over the panel
hem = lambda a: interp(np.abs(a), [0, 36, 60, 95, 125, 150, 180], [.618, .620, .612, .606, .574, .550, .545]); way = lambda x_: np.degrees(np.arctan2(x_, .180)); wide = lambda s_: .104+.018*s_
def height(g_, h_): k = min(int(g_), 5); return (rows[k] if k < 5 else rows[5])+((rows[k+1] if k < 5 else h_)-rows[k])*(g_-k)
def ring(s_):
    """one row: the direction of every column, how far it stands out from the ring, and that without the step at the front edge. s_: 0 at the belt, 1 at the hem"""
    e = wide(s_); w = e+.010+.060*s_; a = [way(e-.050), way(e+.006), way(w), way(w+.004)]; a = np.array(a+list(a[-1]+(180-a[-1])*np.arange(1, NH-2)/(NH-3))); fold = .007+.0085*s_**1.3*np.where(half >= 3, np.cos((half-3)*np.pi), 1); flat = interp(half, [0, 1, 2], [-.006-.020*s_, -.004-.010*s_, -.003-.003*s_]); return interp(half, np.arange(NH+1), a), np.where(half <= 2, flat, np.where(half <= 3, flat+(fold-flat)*(half-2), fold)), np.where(half <= 2, 0, np.where(half <= 3, fold*(half-2), fold))
def lay(across_, u, U0, y_, sg): A = np.radians(across_); r = base(across_, y_); return [np.stack([sg*(r+q)*np.sin(A), y_, AXZ+(r+q)*np.cos(A)], 1) for q in (u, U0)]
V, soft, ex, Vp, xp = [], [], [], [], []
for g_ in gr:
    s_ = float(np.clip((1.05-height(g_, .60))/.45, 0, 1)); A, U, U0 = ring(s_); Y = height(g_, hem(ring(1)[0]))+0*half; q = lay(A, U, U0, Y, sgn); V.append(q[0]); soft.append(q[1]); d = np.append(0, np.cumsum(np.linalg.norm(np.diff(V[-1], axis=0), axis=1))); d = np.minimum(d, d[-1]-d); ex.append(np.stack([half, d-d[half == 3].mean()], 1))          # how far behind the front edge
    x_ = across*wide(s_); q = lay(way(np.abs(x_)), .013+0*x_, 0*x_, height(g_, .583)+0*x_, np.sign(across+1e-9)); Vp.append(q[0]); xp.append(np.stack([across, wide(s_)-np.abs(x_)], 1))
V, soft, ex, Vp, xp = [np.array(q) for q in (V, soft, ex, Vp, xp)]; out_ = lambda V: np.stack([V[..., 0], 0*V[..., 0], V[..., 2]-AXZ], -1); TALL = np.array([0, .018, .045, .080, .120, .165, .300]); lo_ = lambda *r: [KR*i for i in r]; every = lambda p_, k: np.arange(0, p_.shape[1], k*KC)
sk = cloth('skirt', V, out_(V), KR, KC, .006, ex, soft, 1.25, (lo_(0, 2, 4, 6), every(V, 1)), (lo_(0, 4, 6), every(V, 2)), TALL); pn = cloth('panel', Vp, out_(Vp), KR, KC, .006, xp, None, 1.25, (lo_(0, 2, 4, 6), every(Vp, 2)), (lo_(0, 6), every(Vp, 4)), TALL)
def pleats(at):
    up, down, h_, in_ = at.T; side = h_ >= 2.5; wave = np.cos((h_-3)*np.pi); lit = np.where(side, 1+(np.where(wave > 0, .10, .34)*wave-.05)*step(down, 0, .75), .74+.30*down); c = np.where(side[:, None], ROYAL, v3(.36, .57, .76))*lit[:, None]
    gold = np.maximum.reduce([band(up, -.01, .0200)*side, meander((in_-.0140)/.0475, (up-.0245)/.045)*(in_ > .0140)*side, band(in_, -.01, .0110)*side*step(up, .109, .107), band(up, .0740, .0795)*side, step(hyp(in_-.022, up-.099), .0118, .0104)*side]); return paint(c, (gold, TRIM, .38, .85))
def front(at):
    up, down, a_, e = at.T; x_ = np.maximum(0, .1220-e); c = ROYAL*(1+.07*np.cos(a_*np.pi*4)*(.3+.7*down))[:, None]
    gold = np.maximum.reduce([band(e, -.01, .0150), band(e, .0225, .0300)*(up > .0215), band(up, -.01, .0200), band(up, .0740, .0805)*(e > .0225), meander(x_/.0455, (up-.0245)/.045)*(e > .0310), step(hyp(e-.047, up-.097), .0118, .0104)]); return paint(c, (gold, TRIM, .38, .85))
painted(sk, pleats); painted(pn, front)
# ---- the cloak: from a golden seam on the ridge of the shoulder it runs over the back of the shoulder, and then down through the outermost folds of the old one
def surface(q, h, cell, sig):
    """height h over the plane q as a smooth function: always the outermost layer, with the holes filled in"""
    lo = q.min(0)-10*cell; k = np.ceil((q.max(0)+10*cell-lo)/cell).astype(int)+1; i = ((q-lo)/cell).astype(int); H = np.full(k[0]*k[1], -9.); np.maximum.at(H, i[:, 1]*k[0]+i[:, 0], h); H = H.reshape(k[1], k[0]); on = H > -8; G = lambda a, r: cv2.GaussianBlur(a, (0, 0), r); num, den = np.where(on, H, 0), on.astype(float); out = None
    for r in (24, 12, 6, sig/cell): m = G(den, r); f_ = G(num, r)/np.maximum(m, 1e-9); out = f_ if out is None else np.where(m > .25, f_, out); out = G(out, max(.6, r*.35))
    return lambda u, v: map_coordinates(out, [np.clip((v-lo[1])/cell-.5, 0, k[1]-1), np.clip((u-lo[0])/cell-.5, 0, k[0]-1)], order=1)
OY, OZ = 1.50, -.055; polar = lambda P: (np.degrees(np.arctan2(OZ-P[:, 2], P[:, 1]-OY)), hyp(P[:, 2]-OZ, P[:, 1]-OY))          # round a line through both shoulders: 0 is up, 90 straight back
lean = lambda y_: interp(y_, [.90, 1.41], [.022, .070]); Q = CLOAK+np.stack([0*CLOAK[:, 0], np.full(len(CLOAK), UP), lean(CLOAK[:, 1])], 1); folds = surface(Q[:, :2], -Q[:, 2], .004, .009); m = (b.P[:, 1] > .95) & (b.P[:, 1] < 1.70) & (np.abs(b.P[:, 0]) < .42) & (np.abs(b.P[:, 0]) < np.where(b.P[:, 1] < 1.38, .30, .42)); q = np.concatenate([b.P[m], sk.P[:sk.half_][sk.P[:sk.half_, 1] < 1.04]]); solid = surface(q[:, :2], -q[:, 2], .006, .014)
an, rr = polar(b.P); m = (b.P[:, 0] < .06) & (b.P[:, 0] > -.42) & (an > -45) & (an < 125) & (rr < .26) & (hyp(b.P[:, 0]+.006, b.P[:, 2]+.015) > .098); over = surface(np.stack([b.P[m, 0], an[m]*.0025], 1), rr[m], .005, .012)
ey = [.20, .35, .50, .68, .85, 1.05, 1.20, 1.32, 1.40, 1.45, 1.50]; right = lambda y_: interp(y_, ey, [-.33, -.36, -.415, -.412, -.382, -.357, -.342, -.337, -.333, -.333, -.335]); left = lambda y_: interp(y_, ey, [.175, .185, .182, .173, .158, .135, .113, .088, .045, .005, -.030])
ch = [0, .12, .26, .45, .66, .85, 1.0]; foot = lambda t: interp(t, ch, [.525, .455, .375, .295, .225, .225, .252]); nu, nd, nc = 3*8, 10*8, 12*8+1; nr = nu+nd+1; t_ = np.tile(lin(0, 1, nc), (nr, 1)); r_ = np.repeat(np.arange(nr)[:, None], nc, 1); f_ = np.clip(r_/nu, 0, 1); PHI = 8+82*f_
Xu = (-.302-.033*f_**.7)*(1-t_)+(-.074+.044*f_**1.5)*t_; Ru = over(Xu, PHI*.0025)+.011; g_ = np.clip((r_-nu)/nd, 0, 1); Y = OY+(foot(t_)-OY)*g_; Xd = right(Y)+(left(Y)-right(Y))*t_; Zd = np.maximum(folds(Xd, Y), solid(Xd, Y)+.016); Zd = Zd+(gaussian_filter(Zd, 9, mode='nearest')+.004-Zd)*step(Y, 1.30, 1.44); up_ = r_ <= nu; w = np.radians(PHI)
V = np.stack([np.where(up_, Xu, Xd), np.where(up_, OY+Ru*np.cos(w), Y), np.where(up_, OZ-Ru*np.sin(w), -Zd)], -1); soft = np.stack([gaussian_filter(V[..., k], (7, 5), mode='nearest') for k in range(3)], -1); k = (step(r_, 2, nu*.6)*step(r_, nu+nd*.34, nu+nd*.12))[..., None]; V = V+(soft-V)*k
el = np.concatenate([np.zeros((nr, 1)), np.cumsum(np.linalg.norm(np.diff(V, axis=1), axis=2), 1)], 1); from_top = np.vstack([np.zeros(nc), np.cumsum(np.linalg.norm(np.diff(V, axis=0), axis=2), 0)]); Zs = -V[..., 2]; deep = np.clip((Zs-gaussian_filter(Zs, (10, 5), mode='nearest'))/.010, -1, 1)*step(r_, nu*.7, nu*1.4)
cl = cloth('cloak', V, np.stack([0*r_, np.where(up_, np.cos(w), 0), np.where(up_, -np.sin(w), -1)], -1), 8, 8, .008, np.stack([t_, el, deep, from_top], -1), None, .95, ([0, 8, 16, 24, 40, 56, 72, 88, 104], np.arange(0, 97, 8)), ([0, 16, 40, 72, 104], np.arange(0, 97, 24)))
def mantle(at):
    up, down, t, a, deep, high = at.T; trim = np.maximum.reduce([band(up, -.01, .0190)*step(t, .60, .50), band(a, -.01, .0130)*step(up, .16, .13), band(high, -.01, .0170)]); return paint(ROYAL*(1+np.where(deep > 0, .12, .24)*deep)[:, None], (trim, TRIM, .38, .85))
painted(cl, mantle)
for p in (sk, pn, cl): a_ = p.at[:p.half_]; p.inner.tint = np.c_[np.where((p is sk) & (a_[:, 2:3] < 2.5), v3(.20, .33, .46), ROYAL*.52)*(1+.25*(a_[:, 4] if p is cl else np.cos((a_[:, 2]-3)*np.pi)*(a_[:, 2] > 2.5)*a_[:, 1] if p is sk else 0*a_[:, 0]))[:, None], np.ones(p.half_)].astype(np.float32)
# what is left of the old cloak on his shoulder and back sinks under the new one
G = cl.P[:cl.half_].reshape(nr, nc, 3); a_, r0 = polar(G[:nu+9].reshape(-1, 3)); lid = surface(np.stack([G[:nu+9, :, 0].ravel(), a_*.0025], 1), r0, .008, .008); x, y, z = b.P.T; an, rr = polar(b.P); f_ = np.clip((an-8)/82, 0, 1); t = (x-(-.302-.033*f_**.7))/(.228+.044*f_**1.5+.033*f_**.7); need = np.maximum(0, rr-(lid(x, an*.0025)-.008-.004))*step(an, 7, 11)*step(an, 96, 90)*step(t, .0, .03)*step(t, 1.0, .97)*(rr < .30); b.P[:, 1:] -= (need/np.maximum(rr, 1e-6))[:, None]*np.stack([y-OY, z-OZ], 1); n1 = (need > .001).sum(), need.max()
lid = surface(G[nu:, :, :2].reshape(-1, 2), -G[nu:, :, 2].ravel(), .008, .008); x, y, z = b.P.T; t = (x-right(y))/(left(y)-right(y)); need = np.maximum(0, -z-(lid(x, y)-.008-.007))*step(t, .0, .04)*step(t, 1.0, .96)*step(y, 1.51, 1.49)*step(y, 1.02, 1.05)*(z < -.08); b.P[:, 2] += need; say('pushed under the cloak', n1, int((need > .001).sum()), 'by up to', round(float(need.max()), 3))
# the ends of his hair lie on the cloak, not in it
G, Gn = cl.P[:cl.half_], cl.normals(None)[:cl.half_]; tree = cKDTree(G); fun = hd.curl > 0; old = hd.P[fun].copy(); clear(hd, hd.soften((hd.P[:, 2] < -.10) & (hd.P[:, 1] < 1.66) & (hd.met < .5), 5), .007, on=(tree, G, Gn)); hd.P[fun] = old
d, i = tree.query(hd.P); h_ = ((hd.P-G[i])*Gn[i]).sum(1); m = fun & (h_ < .02) & (d**2-h_**2 < .025**2); d, i = cKDTree(b.P).query(hd.P); m |= fun & (np.abs(np.arctan2(hd.P[:, 0]-NAPE[0], hd.P[:, 2]-NAPE[2])) > .75) & (np.abs(((hd.P-b.P[i])*b.normals(b.P, 3)[i]).sum(1)) < .014) & (d < .03); say('of the funnel under his hair', int(fun.sum()), 'points,', int(m.sum()), 'would come through cloak or skin'); hd.drop(m); lab, c = hd.pieces(); m = c[lab] < 500; say('scraps of the head', int(m.sum())); hd.drop(m); hd.curl = None
d, i = tree.query(hd.P); h_ = ((hd.P-G[i])*Gn[i]).sum(1); foot = (d**2-h_**2 < .012**2) & (np.abs(h_) < .09); ix = np.nonzero(~foot | (h_ > -.0015))[0]; lab = connected_components(hd.links()[ix][:, ix], directed=False)[1]; m = np.zeros(len(d), bool); m[ix] = np.bincount(lab)[lab] < 900; m &= foot; hd.P[m] -= Gn[i[m]]*(h_[m]+.012)[:, None]; say('islands of hair on the cloak', int(m.sum()))
# whatever of the head lies hidden, hair well under the cloak and neck under the skin of the body, is left out: so it cannot come through when he moves
def buried(p, V, N, zone, deep, keep, least, side=None):
    """points of p in zone that lie `deep` under the surface (V, N) and more than `keep` rings away from what can be seen. Small islands count as hidden"""
    d, i = cKDTree(V).query(p.P, k=4); h_ = ((p.P[:, None]-V[i])*N[i]).sum(2).mean(1); low = zone & (h_ < -deep) & (d[:, 0]**2-h_**2 < .012**2) & (d[:, 0] < .09)
    if side is not None: low &= side[i[:, 0]]
    ix = np.nonzero(~low)[0]; lab = connected_components(p.links()[ix][:, ix], directed=False)[1]; up = np.zeros(len(low), bool); up[ix] = np.bincount(lab)[lab] >= least; return ~grown(p, up, keep)
rc = np.indices(cl.shape).reshape(2, -1); x, y, z = hd.P.T; m = buried(hd, G, Gn, (y < 1.72) & (z < 0) & (hd.met < .5), .002, 6, 900, (rc[0] > 2) & (rc[1] > 3) & (rc[1] < 93)); say('hair hidden under the cloak', int(m.sum())); hd.drop(m)
x, y, z = hd.P.T; h, sa, v = hd.hsv(); m = buried(hd, b.P, b.normals(b.P, 3), (h < .10) & (sa > .34) & (hd.met < .5) & (z < .10) & (y < 1.72) & (hyp(x-NAPE[0], z-NAPE[2]) < .14), .0005, 3, 900); say('neck hidden under the body', int(m.sum())); hd.drop(m); lab, c = hd.pieces(); hd.drop(c[lab] < 500)
# two crumbs of the belt beside the foot of the buckle sink into the skirt
x, y, z = b.P.T; ax = np.abs(x); b.P[:, 2] -= .035*b.soften((y > 1.0145) & (y < 1.037) & (ax > .017) & (ax < .056) & (z > .09), 2)
# the lower edge of the belt was cut out of the sculpt: even it, and let it dive under the skirt
for l in loops(b.F):
    if len(l) < 40 or not (.95 < b.P[l, 1].mean() < 1.10) or np.abs(b.P[l, 0]).max() > .3: continue
    L = b.P[l].copy()
    for _ in range(14): L = .5*L+.25*(np.roll(L, 1, 0)+np.roll(L, -1, 0))
    u = np.zeros_like(b.P); u[l] = L-b.P[l]; w = np.zeros(len(b.P)); w[l] = 1; A = b.links(); dg = 1/np.maximum(np.asarray(A.sum(1)).ravel(), 1)
    for _ in range(6): u, w = dg[:, None]*(A@u), dg*(A@w); u[l], w[l] = L-b.P[l], 1
    b.P = b.P+u; say('evened an edge of', len(l), 'points at', b.P[l].mean(0).round(2))
# ==== 8 what swings: the cloak on four runs of four bones, the skirt on six of two, the beard on two bones and the back hair on three
spot = lambda p, r, c: p.P[:p.half_].reshape(*p.shape, 3)[r, c]; hand_over = lambda W: np.concatenate([W, np.zeros((len(W), len(BONES)+len(F.bones)-W.shape[1]), np.float32)], 1); ALL = lambda: BONES+[q[0] for q in F.bones]; E = np.eye(len(BONES), dtype=np.float32); of = lambda n: E[I[n]]
def swing(p, runs, T, along, hold=.35, start=-.10):
    """T: how much of each point every run carries. along: how many links below the start of its run a point lies. Above the start it stays with the bones it had"""
    W0 = hand_over(p.W); g_ = step(along, start, hold); W = W0*(1-(g_*T.sum(1))[:, None]); names = ALL()
    for (ns, _), t in zip(runs, T.T):
        for j, nm in enumerate(ns): W[:, names.index(nm)] += t*g_*(step(along, j-.5, j+.5) if j else 1)*(1-step(along, j+.5, j+1.5) if j < len(ns)-1 else 1)
    p.W = W.astype(np.float32)
hats = lambda v, at: np.stack([interp(v, at, np.eye(len(at))[i]) for i in range(len(at))], 1)
def beside(P, zone, k=40): i = np.nonzero(zone)[0]; return b.W[i[cKDTree(b.P[i]).query(P, k=k)[1]]].mean(1)
# the skirt: in front each half rides on its thigh, so a raised knee lifts it, its sides go half with them, its back hangs from the hips. The panel goes with both
sR = (8, 30, 54); side_of = lambda c: -1 if c < 0 else 1; col = lambda h_: int(h_*KC) if h_ >= 0 else sk.shape[1]-1-int(-h_*KC); sruns = [F.chain('sk'+n, [spot(sk, r, col(h_)) for r in sR], par, stiff=st, drag=.14, grav=gr_, rad=rd) for n, h_, par, st, gr_, rd in (('FL', 2., 'thigh_l', 1.1, .7, .045), ('SL', 6.6, 'pelvis', .40, 1.2, .045), ('BL', 10.7, 'pelvis', .36, 1.4, .055), ('BR', -10.7, 'pelvis', .36, 1.4, .055), ('SR', -6.6, 'pelvis', .40, 1.2, .045), ('FR', -2., 'thigh_r', 1.1, .7, .045))]
r_, c_ = [q.ravel() for q in np.indices(sk.shape)]; turnd = c_/KC; al = lambda r_: interp(r_, [0, sR[0], sR[1], sR[2]], [-.4, 0, 1, 2]); hq = np.minimum(turnd, 2*NH-turnd); left_ = turnd < NH; gives = .5+.5*interp(hq, [0, 1.4, 2.6], [.70, .90, 1.])
T = hats(turnd, [0, 3.3, 6.6, 10.7, 2*NH-10.7, 2*NH-6.6, 2*NH-3.3, 2*NH]); T = np.stack([T[:, 0]+T[:, 1], T[:, 2], T[:, 3], T[:, 4], T[:, 5], T[:, 6]+T[:, 7]], 1); k = np.where(hq < 2.6, gives, 1); T[:, [0, 5]] = np.where(left_[:, None], np.stack([T[:, 0]*k, T[:, 0]*(1-k)], 1), np.stack([T[:, 5]*(1-k), T[:, 5]*k], 1))
sk.W = np.tile(of('pelvis'), (sk.half_, 1)); swing(sk, sruns, T, al(r_)); k = (interp(hq, [0, 2.6, 3.3, 5, 6.6, 8.6, 10.7, 14], [.30, .45, .55, .58, .52, .38, .22, .08])*step(al(r_), .05, 1.1))[:, None]; sk.W = sk.W*(1-k)+k*hand_over(np.where(left_[:, None], of('thigh_l'), of('thigh_r')))
r_, c_ = [q.ravel() for q in np.indices(pn.shape)]; k = .5+.25*(c_/(pn.shape[1]-1)*2-1); pn.W = np.tile(of('pelvis'), (pn.half_, 1)); swing(pn, [sruns[0], sruns[5]], np.stack([k, 1-k], 1), al(r_))
def spread(p, m, rounds):
    """lets the weights of the masked points run into each other, so that nothing has to stretch over a few millimetres"""
    A = p.links(); dg = 1/np.maximum(np.asarray(A.sum(1)).ravel(), 1)[:, None]; i = np.nonzero(np.asarray(m) > .01)[0]; k = .6*np.asarray(m, float)[i, None]; A, dg = A[i], dg[i]; W = p.W.astype(float)
    for _ in range(rounds): W[i] += k*(dg*(A@W)-W[i])
    p.W = (W/W.sum(1, keepdims=True)).astype(np.float32)
# the feet bend under the stiff greaves: shin, foot and toes are told apart by place
x, y, z = b.P.T; ax = np.abs(x)
for sd, sg in (('l', 1), ('r', -1)): f_, t_ = F.D['foot_'+sd], F.D['ball_'+sd]; m = (step(y, .150, .120)*(x*sg > 0))[:, None]; shin = step(y-.45*np.maximum(0, z-f_[2]-.045), .080, .120)[:, None]; toes = step(z, t_[2]-.035, t_[2]+.030)[:, None]; b.W = b.W*(1-m)+m*(shin*of('calf_'+sd)+(1-shin)*(toes*of('ball_'+sd)+(1-toes)*of('foot_'+sd)))
spread(b, y < .16, 12); spread(b, b.soften((ax > .15) & (ax < .44) & (y > 1.36) & ~((x < 0) & (y > 1.46)), 10), 90); spread(b, b.soften((ax > .49) & (ax < .64) & (b.met < .5), 6), 40); spread(b, b.soften((y > .50) & (y < .68) & (b.met < .5), 6), 40)
# his shoulder piece is stiff: it gives way slowly from neck to arm, and never follows the neck
x, y, z = b.P.T; m = b.soften((x < -.12) & (x > -.345) & (y > 1.46) & (b.S[:, 1] > 1.42), 10)[:, None]; A = b.links(); dg = 1/np.maximum(np.asarray(A.sum(1)).ravel(), 1)[:, None]; nk = b.W[:, I['neck_01']]*step(x, -.10, -.14); b.W[:, I['neck_01']] -= nk; b.W[:, I['clavicle_r']] += nk
for _ in range(260): b.W = b.W+.6*m*(dg*(A@b.W)-b.W)
b.W = (b.W/b.W.sum(1, keepdims=True)).astype(np.float32)
# the cloak: on the shoulder it moves like what lies under it, below the shoulder blades it hangs
cR, cT = (30, 48, 66, 85, 104), (.05, .36, .67, .95); cruns = [F.chain('clk'+'abcd'[i], [spot(cl, r, int(round(t*96))) for r in cR], 'spine_03', stiff=.3, drag=.28, grav=2.3, rad=(.15, .14, .11, .095)[i]) for i, t in enumerate(cT)]
r_, c_ = [q.ravel() for q in np.indices(cl.shape)]; W = beside(cl.P[:cl.half_], (b.P[:, 1] > 1.10) & (np.abs(b.P[:, 0]) < .40)); W = gaussian_filter(W.reshape(*cl.shape, -1), (4, 15, 0), mode='nearest').reshape(cl.half_, -1)
arm_ = I['upperarm_r'], I['lowerarm_r']; k = 1-.6*step(r_, 18, 34); W[:, I['spine_03']] += W[:, arm_].sum(1)*(1-k); W[:, arm_] *= k[:, None]; cl.W = W.astype(np.float32); swing(cl, cruns, hats(c_/96, list(cT)), interp(r_, [0, *cR], [-1.6, 0, 1, 2, 3, 4]), .8)
i = np.nonzero((b.P[:, 1] > 1.36) & (b.P[:, 0] < .02) & (b.P[:, 0] > -.40) & (b.P[:, 2] < -.02))[0]; G = cl.P[:cl.half_]; q = cl.P[cl.half_:]; d, j = cKDTree(q).query(b.P[i], k=6); k = step(d[:, 0], .045, .030)*step(interp(j[:, 0] % 97, [0, 96], [0, 1]), .0, .10)*step(j[:, 0]//97, 1, 6)*step(b.P[i, 1], 1.36, 1.45); b.W = hand_over(b.W); b.W[i] = b.W[i]*(1-k[:, None])+cl.W[j].mean(1)*k[:, None]          # what lies hidden under the cloak moves with it, so nothing comes through
# the head. The skin of its neck goes with the neck, like the body under it
x, y, z = hd.P.T; h, sa, v = hd.hsv(); rn = hyp(x-NAPE[0], z-NAPE[2]); n_ = hd.soften((h < .10) & (sa > .34) & (hd.met < .5) & (rn < .125) & (y < 1.71), 4)*step(y, 1.735, 1.680); i = np.nonzero(n_ > .002)[0]; nw = np.tile(of('neck_01'), (len(x), 1)); nw[i] = beside(hd.P[i], (b.P[:, 1] > 1.50) & (np.abs(b.P[:, 0]) < .26), 8)[:, :len(BONES)]; hd.W = np.tile(of('Head'), (len(x), 1))*(1-n_[:, None])+n_[:, None]*nw/nw.sum(1, keepdims=True); k = (step(b.P[:, 1], 1.680, 1.735)*(hyp(b.P[:, 0]-NAPE[0], b.P[:, 2]-NAPE[2]) < .13))[:, None]; b.W = b.W*(1-k)+k*hand_over(of('Head')[None])
bruns = [F.chain('beard', [(.004, 1.590, .120), (.008, 1.515, .152), (.018, 1.432, .165)], 'Head', stiff=.4, drag=.28, grav=2.2, rad=.03, kind=2)]; swing(hd, bruns, (step(z, -.015, .050)*(1-n_))[:, None], interp(-y, [-1.68, -1.59, -1.515, -1.432], [-1, 0, 1, 2]), .6, -1.)          # long firm links: short soft ones fold up when he throws his head back
mruns = [F.chain('mane', [(0, 1.655, -.120), (0, 1.585, -.172), (0, 1.515, -.202), (0, 1.445, -.222)], 'Head', stiff=.6, drag=.3, grav=.6, rad=.09, kind=2)]; swing(hd, mruns, (step(z, -.005, -.065)*step(np.abs(x), .205, .115)*(1-n_))[:, None], interp(-y, [-1.725, -1.655, -1.585, -1.515, -1.445], [-1, 0, 1, 2, 3]), .8, -1.); k = .75*(step(z, -.005, -.065)*step(y, 1.68, 1.56)*(1-n_))[:, None]; hd.W = (hd.W*(1-k)+k*hand_over(of('spine_03')[None])).astype(np.float32); spread(hd, (y < 1.74)*(1-n_), 14)
for p in (sk, pn, cl): p.inner.W = p.W; p.W = np.concatenate([p.W, p.W])          # both sides of a cloth always move as one
# ==== 9 the thunderbolt, held in the middle. Its crystals glow softly and steadily, his eyes only a little
gp = np.asarray(grip, float); F.bone('weapon', 'hand_r', gp); LONG = .66; bolt = F.add('bolt', 'weapons/w_zeus.glb', 1200, texel=1.5, bone='weapon'); bolt.views(f'{GEN}/weapons', names=('front',), prefix='w_zeus_')
x, y, z = bolt.S.T; mid_ = np.abs(y+.015) < .10; q = (bolt.S-v3(x[mid_].mean(), -.015, z[mid_].mean()))*LONG; slim = 1-(1-(BAR+.0006)/(.0225*LONG))*step(np.abs(q[:, 1]), .078, .052); bolt.P = gp+np.stack([q[:, 0]*slim, -q[:, 2]*slim, q[:, 1]], 1)
h, sa, v = bolt.hsv(); ice = (h > .44) & (h < .72) & (sa > .22); ends = np.abs(y) > .285; bolt.glow = (bolt.soften(ice & ends & (hyp(x, z) < .062), 1)*.70).astype(np.float32); bronze = np.median(bolt.col[mid_ & ~ice], 0); bolt.tint = np.c_[np.tile(bronze, (len(x), 1)), step(bolt.soften(grown(bolt, ice & ~ends, 4), 2), .1, .6)].astype(np.float32)
x, y, z = hd.P.T; hd.glow = (.10*np.maximum(step(hyp(x-.0311, y-1.7872), .0075, .0055), step(hyp(x+.0411, y-1.7866), .0075, .0055))*(z > .09)).astype(np.float32)
# ---- painted at full sharpness: the fish scales of the shoulder piece, where the sculpt has grey plates
PLATE = np.array([(-60, -.172), (-30, -.180), (0, -.181), (20, -.172), (40, -.160), (55, -.143), (66, -.124), (80, -.118), (97, -.16), (97, -.25), (95, -.285), (86, -.306), (60, -.315), (30, -.318), (0, -.321), (-30, -.321), (-60, -.316)])*[.0026, 1]
def calm(c, P, m, px=.0012, size=19):
    """dark crumbs on cloth that is seen from the front take the middle colour of what lies round them"""
    i = np.nonzero(m)[0]; u = np.floor((P[i, :2]-P[i, :2].min(0))/px).astype(int); n = np.zeros(u.max(0)+1); s_ = np.zeros((*n.shape, 3)); np.add.at(n, tuple(u.T), 1); np.add.at(s_, tuple(u.T), c[i]); s_ = (s_/np.maximum(n, 1)[..., None])[tuple(distance_transform_edt(n == 0, return_distances=False, return_indices=True))]; q = (cv2.medianBlur((np.clip(s_, 0, 1)*255).astype(np.uint8), size)/255.)[tuple(u.T)]; w = v3(.3, .59, .11); bad = c[i]@w < .66*(q@w); c = c.copy(); c[i[bad]] = q[bad]; say('dark crumbs on the blue cloth', int(bad.sum()), 'of', len(i)); return c
def fine(c, q):
    x, y, z = q['P'].T; me = q['part'] == 0; c = calm(c, q['P'], me & (z > .02) & (x > -.22) & (x < .26) & (y > 1.20) & (y < 1.52) & (c[:, 2] > 1.25*c[:, 0])); a = np.degrees(np.arctan2(z-OZ, y-OY)); i = np.nonzero(me & (x < -.10) & (x > -.34) & (y > 1.42) & (a > -60) & (a < 100))[0]; a, x_ = a[i], x[i]; d = inside(PLATE, np.stack([a*.0026, x_], 1)); m = me & (y > 1.08) & (y < 1.18) & (np.abs(x) < .28) & (q['met'][:, 0] > .5); metal = np.median(c[m], 0); say('bronze', metal.round(3))
    u, v = a*.0026/.034, (-x_-.125)/.0255; j = np.floor(v); du = lambda j: (lambda w: w-np.round(w))(u-.5*(j % 2)); tip_ = lambda j: j+1+.66*np.sqrt(np.maximum(0, 1-4*du(j)**2)); up = v < tip_(j-1); k = np.where(up, j-1, j); e = (tip_(k)-v)*.0255; gap = np.where(up, 9, (v-tip_(j-1))*.0255); tone = (.62+.62*step(e, .030, .002))*(1+.16*du(k))*(1-.62*step(gap, .0065, 0)); edge_ = step(e, .0030, .0018)
    s_ = metal*tone[:, None]*1.12; s_ = s_*(1-edge_[:, None])+edge_[:, None]*metal*1.75; rim = step(d, .0135, .0120); s_ = s_*(1-.5*step(np.abs(d-.0145), .0022, .0008))[:, None]; s_ = s_*(1-rim[:, None])+rim[:, None]*metal*(1.18+.55*step(np.abs(d-.0070), .0045, .0010))[:, None]; s_ = s_*(.62+.38*np.clip(q['ao'][i], 0, 1)); w = step(d, .0, .0012)*step(((a-80)/17)**2+((x_+.175)/.058)**2, .98, 1.06)
    c = c.copy(); c[i] = c[i]*(1-w[:, None])+s_*w[:, None]; return c.astype(np.float32)
# ---- cloth keeps its even mesh and lies on the picture as straight rectangles. The middle and far levels take a coarser grid of the same points, outside and lining alike, so neither comes through the other
warp0, reduce0, unwrap0, lods0, shade0 = figure.warp, figure.reduce, figure.unwrap, figure.chainlods, figure.shade; kept, back_, cut_ = [], [], {}
def warp1(s, p, tex=False): return p.flat_*p.texel if tex and hasattr(p, 'flat_') else warp0(s, p, tex)
def reduce1(V, N, T, tris): p = F.parts[len(kept)]; I = p.low if hasattr(p, 'low') else reduce0(V, N, T, tris); kept.append((p, np.unique(I), len(I))); return I
def unwrap1(Q, T, N, size): soft = np.concatenate([np.full(len(u), hasattr(p, 'low')) for p, u, _ in kept]); vm, T1, uv = unwrap0(Q, T, np.where(soft[:, None], v3(0, 0, 1), N), size); n = np.bincount(vm, minlength=len(Q)); assert (n[soft] == 1).all(), 'a cloth was cut up'; back_[:] = [np.argsort(vm, kind='stable')[np.append(0, np.cumsum(n))[:-1]]]; return vm, T1, uv
def lods1(V, N, U, T, tris):
    start = np.append(0, np.cumsum([len(u) for _, u, _ in kept])); soft = np.concatenate([np.full(k, hasattr(p, 'low')) for p, _, k in kept]); solid = T[~soft]; g_ = cl.P[:cl.half_]; d, i = cKDTree(g_).query(V); r_, c_ = i//cl.shape[1], i % cl.shape[1]; h_ = ((V-g_[i])*cl.normals(None)[i]).sum(1); hid = (r_ > 2) & (r_ < 38) & (c_ > 4) & (c_ < 92) & (h_ < -.003) & (h_ > -.08) & (d**2-h_**2 < .012**2); solid = solid[~hid[solid].all(1)];          # what the cloak hides on his shoulder is left out far away
    grid = {l: np.concatenate([back_[0][start[i]+np.searchsorted(u, getattr(p, l))] for i, (p, u, _) in enumerate(kept) if hasattr(p, 'low')]).ravel().astype(np.uint32) for l in ('mid', 'far')}
    L = lods0(V, N, U, solid, [2*len(solid), tris[1]-len(grid['mid'])//3, tris[2]-len(grid['far'])//3]); cut_.update(solid=L[0], far=grid['far'], farsolid=L[2]); say('cloth takes', len(T)-len(solid), len(grid['mid'])//3, len(grid['far'])//3, 'triangles'); return [T.ravel().astype(np.uint32), np.concatenate([L[1], grid['mid']]), np.concatenate([L[2], grid['far']])]
def shade1(parts):
    shade0(parts)
    for p in parts:
        if p.name == 'breeches': p.ao, p.occ, p.ridge = .60+0*p.ao, .60+0*p.occ, 0*p.ridge
        if hasattr(p, 'low'): p.ao, p.occ, p.ridge = .45+.55*p.soften(p.ao, 6), .45+.55*p.soften(p.occ, 6), .5*p.soften(p.ridge, 4)          # soft folds, no black ones
figure.warp, figure.reduce, figure.unwrap, figure.chainlods, figure.shade = warp1, reduce1, unwrap1, lods1, shade1
b.drop((np.abs(b.P[:, 0]) < .30) & (b.P[:, 1] > .772) & (b.P[:, 1] < .95) & (b.met < .5))          # the ends of his thighs, deep in the breeches
# where something is thin, like the leaves of the crown, its two sides are looked up a little apart, so that the paint of one never lands on the other
for p in (b, hd): k = np.ptp(p.S, 0).max()/np.ptp(p.P, 0).max(); m = p.soften((twin(p, p.S/k, np.arange(len(p.S))) < .010) & (p.P[:, 1] > (1.845 if p is hd else 0)), 3); p.S = p.S+p.normals(p.S, 2)*(.005*k*m)[:, None]; say(p.name, 'thin places', round(float((m > .5).mean()), 3))
import pickle; from far import far
rec = F.finish(light=fine, meta=dict(eye=1.787, weapon='bolt', throw=1, grip=gp.tolist(), tip=(gp+[0, 0, .30]).tolist())); near = rec['lods'][0]; rec['lods'][0], rec['lods'][2] = cut_['solid'], cut_['farsolid']; rec = far(rec, save=False); rec['lods'][0], rec['lods'][2] = near, np.concatenate([rec['lods'][2], cut_['far']]).astype(np.uint32); pickle.dump(rec, open(f'{figure._P.OUT}/zeus.pkl', 'wb')); say('levels', [len(l)//3 for l in rec['lods']])
