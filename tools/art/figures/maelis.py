"""Maelis, the Tidemender: a kindly old sea hermit with teal skin, a beard like sea foam, coral on his brow and a mantle of shells, and a staff of driftwood that curls like a breaking wave"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import figure
from squad import *
from far import far, inside
QU = lambda n: max(20, n//8) if figure.QUICK else n
F = Figure('maelis', 1.80, 'm'); b = F.body('body.glb', skull=.940, tris=7400); b.thin = True; b.drop(crumbs(b, 9000))
# his belly pulls the automatic centring forward: hips and shoulders belong over his feet
d = v3(-.011, 0, -.090); b.S += d; b.P = b.S.copy(); F.off = F.off-v3(d[0], 0, 0)/F.k; F.dz += d[2]; b.views(F.lib); keepviews(b)
# CUT 0
F.fit(pelvis=(0, .925, -.030), spine_01=(0, 1.030, -.015), spine_02=(0, 1.145, -.008), spine_03=(0, 1.275, -.030), neck_01=(0, 1.480, -.050), Head=(0, 1.570, -.020), clavicle=(.034, 1.425, -.058), upperarm=(.208, 1.425, -.066), lowerarm=(.530, 1.402, -.085), hand=(.822, 1.410, -.080), knuckle=(.955, 1.365, -.052), thigh=(.112, .900, -.015), calf=(.166, .495, -.045), foot=(.214, .102, -.083), ball=(.255, .030, .032))
if os.environ.get('STOP') == 'fit': F.proof(); sys.exit()
g = fingers(F, 'r', root=True)+v3(.014, .006, 0); fingers(F, 'l', (26, 56, 78), .6, ((.55, .72, .40), (.74, .60, .28)), root=True); say('grip', g)
F.pose(); X, Y, Z = b.P.T
# CUT 1
# ==== the sculpt is one skin from the sandals to the coral. It comes apart into what moves on its own: skirt, front panel, beard and back hair. Cloth is told from limbs by how thin it is
def depth(p):
    """how thick the sculpt is under each point, straight inwards"""
    from embreex import rtcore_scene as rtcs; from embreex.mesh_construction import TriangleMesh
    N = p.normals(p.S, 0); sc = rtcs.EmbreeScene(); TriangleMesh(sc, p.S[p.F].astype(np.float32)); r = sc.run((p.S-N*4e-4).astype(np.float32), (-N).astype(np.float32), output=1); return np.where(r['primID'] >= 0, r['tfar'], 9.)
x, y, z = b.S.T; ax = np.abs(x); h, sa, v = b.hsv(); deep = depth(b); white = (sa < .26) & (v > .55); teal = (h > .42) & (h < .60) & (sa > .25)
rope = (h > .05) & (h < .115) & (sa > .55) & (y > .93) & (y < 1.09) & (ax < .3); BELT = np.polyfit(z[rope], y[rope], 1); belt = np.polyval(BELT, z); say('rope belt', BELT.round(3), 'spread', float(np.abs(y[rope]-belt[rope]).max().round(3)))
skirt = b.soften((deep < .012) & (y < belt) & (y > .15), 3) > .5; skirt &= ~islands(b, skirt, 400); skirt |= islands(b, ~skirt & (y < belt-.02) & (y > .15), 200)
panel = b.grow((z > .18) & (ax < .05) & (np.abs(y-.5) < .02), ~skirt & (y < belt) & (z > np.interp(y, [.20, .58, .62, .70, .80, .92, 1.00], [.098, .098, .102, .104, .108, .112, .120])) & (ax < np.interp(y, [.2, .9], [.24, .20]))); panel = b.soften(panel, 2) > .5; panel &= ~(b.soften(rope, 2) > .3); panel &= ~islands(b, panel, 400)
wide = np.interp(y, [1.08, 1.24, 1.30, 1.36, 1.42, 1.47, 1.52, 1.56], [.12, .175, .175, .170, .166, .163, .158, .15]); beard = b.grow(white & (ax < .03) & (np.abs(y-1.30) < .02) & (z > .2), white & (z > np.interp(y, [1.08, 1.20, 1.34, 1.40, 1.46, 1.52], [.180, .185, .150, .095, .060, .040])+.05*step(ax, .125, .155)*(y < 1.47)) & (y < 1.56) & (ax < wide) & (y > 1.05)); beard = b.soften(beard, 3) > .5
mane = b.grow(white & (ax < .03) & (np.abs(y-1.62) < .02) & (z < -.08), white & (z < .02) & (y > 1.47) & (y < 1.76) & (ax < .17) & (z > np.interp(y, [1.50, 1.55, 1.58, 1.62, 1.72], [-.21, -.205, -.19, -.17, -.10]))); mane = b.soften(mane, 6) > .5; mane |= islands(b, ~mane & (y > 1.5) & (z < 0), 60)
red = ((h < .06) | (h > .95)) & (sa > .40); head = (y > 1.655) & (ax < .24) & (z > -.165) | (y > 1.555) & (z > .055) & (ax < .175) | (y > 1.49) & (z > .10) & (ax < .150) | teal & (y > 1.49) & (ax < .20) | red & (y > 1.55) & (ax < .20) & (z > -.06) | white & (ax < .150) & (y > 1.45) & (z > -.06); head |= b.soften(head, 3) > .35; head &= ~beard & ~mane
whole = twin(b, 'whole', 1); sk, pn, br, mn = twin(b, 'skirt', 1200), twin(b, 'panel', 540, 1.1), twin(b, 'beard', 480, 1.2), twin(b, 'mane', 420, 1.2); spot = np.median(b.col[(y > .36) & (y < .6) & (ax > .12) & (ax < .2) & (z < -.10) & ~skirt], 0); robe = np.median(b.col[(y > 1.1) & (y < 1.3) & (ax > .1) & (z > .05) & ~white], 0); say('trousers', spot.round(3), 'robe', robe.round(3))
dirty = b.soften(~white, 1) > .4; sk.drop(~skirt); pn.drop(~panel); br.drop(~beard | (y > 1.405) | dirty); mn.drop(~mane | dirty | (z > -.045) & (y < 1.665)); AX = np.abs(X); wear = (Y > .300) & (Y < np.where(z > 0, np.maximum(.945, belt-.026), .945)) | (Y > .225) & (Y <= .300) & ((np.hypot(AX-.124, Z+.031) > .071) | (h > .535) & (v < .45) & (Y > .268)); u = b.drop(skirt | mane | head | panel | wear & (ax < .45)); film = beard[u]; parts = dict(b=b, sk=sk, pn=pn, br=br, mn=mn)
for p in parts.values():
    u = p.drop(crumbs(p, 400)); film = film[u] if p is b else film; p.thin = True; p.P = p.P if p is b else p.S.copy()
F.parts += [sk, pn, br, mn]
def even(p, l, wide, times=4):
    """combs a ragged rim straight, and the first rows behind it follow"""
    from scipy.ndimage import uniform_filter1d; V = p.P[l]
    for _ in range(times): V = uniform_filter1d(V, wide, axis=0, mode='wrap')
    p.P[l] = V; q = np.zeros(len(p.P), bool); q[l] = True; m = q.copy()
    for _ in range(4): m = (p.links()@m.astype(np.float32) > 0) | m
    m &= ~q; A = p.links()[m]; d = np.asarray(A.sum(1)).ravel()[:, None]
    for _ in range(30): p.P[m] = A@p.P/d
def membrane(p, m, dark=1., tight=.05):
    """what is in m shrinks to a smooth skin between its borders, like a soap film with a little stiffness at the edge, and takes their colours"""
    from scipy.sparse.linalg import splu; A = p.links().astype(float).tocsr(); i, o = np.nonzero(m)[0], np.nonzero(~m)[0]; K = (sparse.identity(len(p.P))-sparse.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(), 1))@A).tocsr(); K = (K@K+tight*K).tocsr()[i]; S = splu(K[:, i].tocsc()); c = p.col if p.tint is None else p.col*(1-p.tint[:, 3:])+p.tint[:, :3]*p.tint[:, 3:]
    p.P[i] = S.solve(-(K[:, o]@p.P[o].astype(float))); p.tint = np.zeros((len(p.S), 4), np.float32) if p.tint is None else p.tint; p.tint[i, :3] = S.solve(-(K[:, o]@c[o].astype(float)))*dark; p.tint[i, 3] = 1; say(p.name, 'membrane', len(i), 'points')
# ---- the skirt: two skins a millimetre apart, and the inner one torn where a leg touched it. Only the outer one stays, cut straight behind the front panel. The inside of all open cloth is made at the very end, with `inside`
def covered(p, mid, far_=.05):
    """what has more of the same cloth outside of it, seen from an upright axis"""
    from embreex import rtcore_scene as rtcs; from embreex.mesh_construction import TriangleMesh
    d = p.P-v3(mid[0], 0, mid[1]); d[:, 1] = 0; d = unit(d); sc = rtcs.EmbreeScene(); TriangleMesh(sc, p.P[p.F].astype(np.float32)); r = sc.run((p.P+d*7e-4).astype(np.float32), d.astype(np.float32), output=1); return (r['primID'] >= 0) & (r['tfar'] < far_)
pn.drop(pn.soften(covered(pn, (0, -.40), .12), 4) > .5); pn.drop(~biggest(pn, np.ones(len(pn.P), bool)))          # the panel was sculpted as a hollow box: its back wall goes
sk.drop(sk.soften(covered(sk, (0, -.08)), 4) > .5); sk.drop(~biggest(sk, np.ones(len(sk.P), bool))); sk.drop(sk.P[:, 2] > .084); sk.drop(~biggest(sk, np.ones(len(sk.P), bool)))
for l in loops(sk.F):
    if len(l) > 40: even(sk, l, 15, 5)
    else: lid(sk, l, 3, 40)
for p in (br, mn):
    p.drop(~biggest(p, np.ones(len(p.P), bool)))
    if p is mn: [even(p, l, 5, 3) if len(l) > 40 else lid(p, l, 3, 40) for l in loops(p.F)]
for p in parts.values(): say(p.name, len(p.P), 'open edges', [(len(l), p.P[l].mean(0).round(3).tolist(), np.ptp(p.P[l], 0).round(3).tolist()) for l in sorted(loops(p.F), key=lambda l: -len(l))[:12] if len(l) > 6])
# CUT 2
def mend(p, m):
    """what is in m takes the colours that lie around it"""
    from scipy.sparse.linalg import splu; A = p.links().astype(float).tocsr(); i, o = np.nonzero(m)[0], np.nonzero(~m)[0]; K = (sparse.diags(np.asarray(A.sum(1)).ravel()+1e-9)-A).tocsr()[i]; S = splu(K[:, i].tocsc()); c = p.col if p.tint is None else p.col*(1-p.tint[:, 3:])+p.tint[:, :3]*p.tint[:, 3:]; p.tint = np.zeros((len(p.S), 4), np.float32) if p.tint is None else p.tint; p.tint[i, :3] = S.solve(-(K[:, o]@c[o].astype(float))); p.tint[i, 3] = 1; p.col[i] = p.tint[i, :3]
mend(sk, sk.soften(~((sk.hsv()[0] > .44) & (sk.hsv()[0] < .66) & (sk.hsv()[1] > .35)), 2) > .12)
for p in (br, mn): p.col = p.col*0+np.clip(p.col.max(1, keepdims=True), .55, 1)*[.985, .99, 1.]; p.tint = np.c_[p.col, np.ones(len(p.S))].astype(np.float32)
br.keep_ = (br.P.copy(), br.normals(br.P, 6)); br.P = br.P-br.keep_[1]*(.014*step(br.P[:, 1], 1.350, 1.410))[:, None]
# ---- everything that is open now gets closed, so nobody looks into him when cloth or beard swing aside
n0, film0 = len(b.S), film.copy()
for l in sorted(loops(b.F), key=lambda l: -len(l)):
    c = b.P[l].mean(0); o = len(b.S)
    if c[1] > 1.25 and len(l) > 200: even(b, l, 13, 4)
    if len(l) > 5: lid(b, l, 12 if len(l) > 200 else 5, 260 if len(l) > 200 else 60, spot if c[1] < .95 else robe*.55 if c[1] < 1.2 else robe*.8, calm=9 if len(l) > 100 and c[1] < 1.2 else 0); film = np.r_[film, np.full(len(b.S)-o, c[1] > 1.25 and len(l) > 200)]
m = film
for _ in range(6): m = (b.links()@m.astype(np.float32) > 0) | m
membrane(b, m, .9); k = step(b.soften(m, 3), .35, .65)[:, None]; b.tint[:, :3] = np.where(b.tint[:, 3:] > 0, b.tint[:, :3]*(1-k)+robe*.62*k, b.tint[:, :3])
h, sa, v = b.hsv(); x, y, z = b.P.T; m = (np.arange(len(y)) < n0) & (y > 1.44) & (z < .05) & ((b.tint[:, 3] > .01) | (np.abs(x) < .27) & (h > .19) & (h < .75) & (sa > .10)); m[:n0] &= ~film0; good = ((h < .20) & (h > .03) & (sa < .50) & (sa > .06) & (v > .55)) & (b.tint[:, 3] < .01) & (y > 1.40) & (z < .10); c = b.col[good][cKDTree(b.P[good]).query(b.P, k=60)[1]].mean(1); k = b.soften(m, 2)[:, None]; b.tint[:, :3] = b.tint[:, :3]*(1-k)+c*k; b.tint[:, 3] = np.maximum(b.tint[:, 3], k[:, 0])          # the shells round the neck stay shells down to the ring where the robe begins
# ==== his trousers show in the slits and in a run only, and the robe has to swing around them: a plain new pair, slimmer than the sculpted one, with folds of their own
def pipe(P, a, b, r0, r1): a, b = v3(*a), v3(*b); t = np.clip(((P-a)@(b-a))/((b-a)@(b-a)), 0, 1)[:, None]; q = P-a-t*(b-a); l = np.linalg.norm(q, axis=1); return l-(r0+(r1-r0)*t[:, 0])
def folds(P): x, y, z = P.T; s = np.where(x < 0, -1, 1); a = np.arctan2((x-s*.110)*s, z+.005); return step(y, .84, .66)*(.0040*np.sin(a*6+9*y)+.0036*np.sin(y*44+2.4*np.cos(a-.6)))
def breeches(P):
    d = np.stack([pipe(P, (-.088, .915, -.010), (.088, .915, -.010), .118, .118)]+[f for s in (1, -1) for f in (pipe(P, (s*.100, .880, -.008), (s*.112, .49, .008), .106, .083), pipe(P, (s*.112, .49, .008), (s*.117, .25, -.026), .083, .092))]); return np.maximum(np.maximum(np.maximum(-.016*np.log(np.exp(-d/.016).sum(0))+folds(P), .286-P[:, 1]), P[:, 1]-.985), -np.maximum(np.abs(P[:, 0])-.011, P[:, 1]-.790))
def cast(F, name, sdf, lo, hi, cell, tris, texel=1.):
    """a new solid part from its distance function"""
    from skimage.measure import marching_cubes; G = np.stack(np.meshgrid(*[np.arange(a, b, cell) for a, b in zip(lo, hi)], indexing='ij'), -1); V, T = marching_cubes(sdf(G.reshape(-1, 3)).reshape(G.shape[:3]), 0., spacing=(cell,)*3)[:2]; V = V.astype(float)+lo; T = T.astype(np.int64); T = T if np.einsum('ij,ij->i', V[T[:, 0]], np.cross(V[T[:, 1]], V[T[:, 2]])).sum() > 0 else T[:, ::-1]; n = len(V)
    p = Part(name, tris=tris, texel=texel, data=dict(S=V.copy(), P=V, F=T, C=np.zeros((len(T), 3, 2)), col=np.full((n, 3), .5), rou=np.full(n, .8), met=np.zeros(n), base=np.full((8, 8, 3), .5, np.float32), mr=np.full((8, 8, 3), .5, np.float32))); p.bone = p.binder = None; p.thin = True; F.parts.append(p); say(name, n, 'points', len(T), 'faces'); return p
y = b.P[:, 1]; b.P[:, 1] += .035*step(y, .245, .285)*(y < .32)
tr = cast(F, 'trousers', breeches, (-.27, .262, -.17), (.27, 1.0, .17), .0085, 950, .8); x, y, z = tr.P.T; c = np.clip(spot*1.5+.012, 0, 1)*(1+16*folds(tr.P)-.30*step(y, .62, .90))[:, None]; q = step(y, .330, .324)[:, None]; tr.col = np.clip(c*(1-q)+robe*.62*q, 0, 1); tr.tint = np.c_[tr.col, np.ones(len(y))].astype(np.float32)
for l in sorted(loops(pn.F), key=lambda l: -len(l)):
    if len(l) > 100: even(pn, l, 11, 4)
    elif len(l) > 5: lid(pn, l, 4, 40, robe*.8)
# ==== the head finds its place on the body as it was before the cuts. No part of the mantle turns with it
k = b.W[:, [IDX['Head'], IDX['neck_01']]].sum(1); b.W[:, IDX['Head']] = b.W[:, IDX['neck_01']] = 0; b.W[:, IDX['spine_03']] += k
F.b = whole; hd = F.head('head.glb', cut=1.0, tris=5400, keep=lambda p: np.ones(len(p.S), bool)); F.b = b; hd.thin = True; hd.seam = hd.seamcol = None; keepviews(hd)
x, y, z = hd.P.T; ax = np.abs(x); h, sa, v = hd.hsv(); white = (sa < .26) & (v > .50); teal = (h > .42) & (h < .62) & (sa > .25); cream = (h > .05) & (h < .20) & (sa > .10) & (v > .55)
spiral = hd.grow(cream & (np.abs(ax-.23) < .02) & (np.abs(y-1.48) < .03) & (z > .08), (ax > np.interp(y, [1.40, 1.44, 1.50, 1.56], [.160, .168, .172, .160])) & (ax < .305) & (y > 1.402) & (y < 1.58) & (z > np.interp(y, [1.40, 1.44, 1.50, 1.56], [.105, .055, .020, .010])) & (sa > .13) & (h > .07) & (h < .19)); spiral = hd.soften(spiral, 4) > .5
shell = (ax > .150) & (y < 1.64) & (z < -.035) & cream | (ax > .205) & (y < 1.66) | spiral
foam = (y > 1.343+.020*step(ax, .07, .15)+.038*np.abs(np.sin(np.pi*(x/.042+.30*np.sin(x*38))))) & (y < 1.56) & (z > np.where(ax < .10, .128, .128-.045*step(ax, .10, .15))) & (ax < .175) & ~spiral & (white | (ax < .13))
face = (y > 1.505) & (z > np.interp(y, [1.50, 1.56, 1.64, 1.655], [-.03, -.10, -.10, -.4])) & (ax < np.interp(y, [1.50, 1.54, 1.60, 1.66, 1.70], [.150, .185, .205, .24, .40])) & ~shell & ~(teal & (v < .60) & (y < 1.53) & (ax > .11))
throat = (y > 1.470) & (y < 1.53) & (np.hypot(ax, z-.02) < .115) & teal; keep = hd.soften(foam | face | throat, 2) > .5; keep &= ~islands(hd, keep, 900); keep |= islands(hd, ~keep, 150)
sh = twin(hd, 'shells', 900, 1.5); sh.drop(~spiral); sh.drop(crumbs(sh, 700))
s_ = np.sign(sh.P[:, 0]); q = sh.P*np.c_[s_, s_*0+1, s_*0+1]-v3(.178, 1.408, .128); u = unit(v3(.070, .108, -.095)); q = q-(q@u)[:, None]*u; sh.drop(sh.soften((sh.normals(sh.P, 2)*np.c_[s_, s_*0+1, s_*0+1]*unit(q)).sum(1), 3) < .34); sh.drop(~biggest(sh, np.ones(len(sh.P), bool), 2)); F.parts.append(sh)          # without the strip of mantle they sat on
hd.drop(~keep); hd.drop(crumbs(hd, 700))
# ---- the drawing was seen from the front only, and the sculptor made a hat of his headband. It is a ring of rope around a bald head again
x, y, z = hd.P.T; h, sa, v = hd.hsv(); a = math.radians(28.6); q = hd.P-v3(-.004, 1.742, -.027); up = q[:, 1]*math.cos(a)-q[:, 2]*math.sin(a)+.013; r = np.hypot(q[:, 0], q[:, 1]*math.sin(a)+q[:, 2]*math.cos(a)); brown = (h < .09) & (sa > .42) & (v < .66); bald = hd.soften((r < .1035) & (up > -.012) & brown, 2); skin = np.median(hd.col[(y > 1.725) & (y < 1.76) & (z > .08) & (np.abs(x) < .05) & (h > .42) & (h < .60)], 0); lum = hd.col.mean(1); lum = np.clip(lum/np.median(lum[bald > .5]), .75, 1.35)[:, None]; say('skin', skin.round(3), 'bald', int((bald > .5).sum()))
def dye(p, how, color):
    """lays a colour over the points, as far as `how` says"""
    how = np.clip(np.asarray(how, np.float32), 0, 1); p.tint = np.zeros((len(p.S), 4), np.float32) if p.tint is None else p.tint; a = p.tint[:, 3]*(1-how)+how; k = how/np.maximum(a, 1e-6); p.tint[:, :3] = p.tint[:, :3]*(1-k[:, None])+np.asarray(color, np.float32)*k[:, None]; p.tint[:, 3] = a
dye(hd, step(bald, .25, .6), skin*(.7+.3*lum))
# ---- two beards become one: the fine one lies on the long one and ends in tufts, the upper rim of the long one dives under it
for l in loops(hd.F):
    if len(l) > 300:
        from scipy.ndimage import uniform_filter1d; V = hd.P[l]; k = step(V[:, 1], 1.47, 1.44)[:, None]*(V[:, 2:] > .10)
        for _ in range(3): V = uniform_filter1d(V, 5, axis=0, mode='wrap')
        hd.P[l] += (V-hd.P[l])*k
o_ = br.keep_; Q, N = o_; low = (hd.P[:, 1] < 1.47) & (hd.P[:, 2] > .095); i = np.nonzero(low)[0]; d, j = cKDTree(Q).query(hd.P[i]); e = hd.P[i]-Q[j]; s_ = (e*N[j]).sum(1); w = np.zeros(len(hd.P)); w[i] = np.linalg.norm(e-s_[:, None]*N[j], axis=1) < .010; c = np.zeros(len(hd.P)); c[i] = np.clip(np.interp(hd.P[i, 1], [1.35, 1.40], [.0005, .005])-s_, -.03, .03)*w[i]; w, c = hd.soften(w, 26), hd.soften(c, 26); c = c/np.maximum(w, .12)*step(hd.P[:, 1], 1.465, 1.40)*low; say('beards apart by up to', np.abs(c).max().round(4)); hd.P += hd.normals(hd.P, 8)*c[:, None]
for p in (hd, sh): say(p.name, len(p.P), 'open edges', [(len(l), p.P[l].mean(0).round(3).tolist(), np.ptp(p.P[l], 0).round(3).tolist()) for l in sorted(loops(p.F), key=lambda l: -len(l))[:14] if len(l) > 6])
# CUT 3
# ==== who follows which bone. The mantle lies on his shoulders: its middle keeps to the chest, its sides go down with the arms, and the great shells behind stay where they are
x, y, z = b.S.T; ax = np.abs(x); h, sa, v = b.hsv(); X, Y, Z = b.P.T; AX = np.abs(X); shellish = (h < .20) & (sa < .62) & (v > .30) | (sa < .22) | ((h > .92) | (h < .05)) & (sa > .3); mantle = b.soften((y > 1.315) & (ax < .40) & (AX < .40) & shellish | (y > 1.47) & (ax < .33), 3) > .5; mantle &= ~islands(b, mantle, 500); mantle |= islands(b, ~mantle & (y > 1.36) & (ax < .36), 400); b.mark = 1.*mantle
arm = .74*step(AX, .165, .365)*np.maximum(step(z, -.215, -.150), step(AX, .17, .37)); col_ = .45*step(AX, .06, .21)*(1-arm); follow(b, mantle, arm[:, None]*both(x, 'upperarm')+col_[:, None]*both(x, 'clavicle')+(1-arm-col_)[:, None]*of('spine_03'))
rope = b.soften((h > .05) & (h < .115) & (sa > .55) & (y > .93) & (y < 1.09) & (ax < .3), 2); follow(b, np.clip(rope*1.5, 0, 1), .65*of('pelvis')+.35*of('spine_01'))
legs = (y < .97) & (ax < .40); ownleg(b, legs, X); x, y, z = tr.P.T; hip, knee, low = (step(y, .965, .80)*(1-.80*np.exp(-(x/.055)**2)*step(y, .64, .77)))[:, None], step(y, .565, .425)[:, None], step(y, .86, .78); q = (step(x, -.05, .05)*(1-low)+(x > 0)*low)[:, None]; tr.W = (of('pelvis')*(1-hip)+hip*(q*((1-knee)*of('thigh_l')+knee*of('calf_l'))+(1-q)*((1-knee)*of('thigh_r')+knee*of('calf_r')))).astype(np.float32); x, y, z = b.S.T
q = step(AX, .50, .70)[:, None]; follow(b, step(AX, .46, .50)*step(AX, .76, .70), q*both(x, 'lowerarm')+(1-q)*both(x, 'upperarm')); cuff = step(AX, .36, .44)*step(AX, .575, .560)*(np.hypot(Y-1.425, Z+.07) > .062); follow(b, cuff*.85, both(x, 'upperarm'))
edge = b.soften(mantle, 10); edge = np.clip(4*edge*(1-edge), 0, 1); ease(b, np.clip(edge*1.6, 0, 1)*(y > 1.28), QU(300)); pit = np.exp(-((AX-.230)**2+(Y-1.325)**2)/(2*.07**2)); ease(b, np.clip(pit*1.4, 0, 1)*~mantle, QU(420))
# ---- head, beard and hair: what hangs down from the head ends on the chest, so he sees his own beard when he looks down
x, y, z = hd.P.T; ax = np.abs(x); h, sa, v = hd.hsv(); lo, hi = np.interp(z, [-.02, .06], [1.52, 1.385]), np.interp(z, [-.02, .06], [1.64, 1.560]); q = step(y, lo, hi)[:, None]; hd.W = (q*of('Head')+(1-q)*of('spine_03')).astype(np.float32); fast = hd.soften((h > .42) & (h < .60) & (sa > .30) & (y > 1.575) | ((h < .05) | (h > .95)) & (sa > .45) & (y > 1.56), 1); follow(hd, fast, of('Head')); neck_ = hd.soften((h > .42) & (h < .62) & (sa > .30) & (y < 1.56) & (z < .17), 3); follow(hd, neck_, of('Head'))
# for his own eyes the head is not drawn: all it holds shrinks to one place. That is the chin for the beard (`sink` below). The hair is held by two bones of its own that move like head and chest, and both are hidden: nothing of it is left in his view
F.bone('scalp', 'Head', F.D['Head']); F.bone('nape', 'spine_03', F.D['neck_01'])
def scalp(p, m): k = p.W[:, [IDX['Head'], IDX['spine_03']]]*np.reshape(m, (-1, 1)); p.W[:, [IDX['Head'], IDX['spine_03']]] -= k; p.W = np.c_[p.W, k].astype(np.float32)
scalp(hd, 1.*(z < .055))
q = step(mn.P[:, 1], 1.575, 1.665)[:, None]; mn.W = (q*of('Head')+(1-q)*of('spine_03')).astype(np.float32); scalp(mn, np.ones(len(mn.P))); br.W = np.tile(of('spine_03'), (len(br.P), 1))
i = np.nonzero(b.mark > .5)[0]; sh.W = np.zeros((len(sh.P), len(BONES)), np.float32)
for sg in (1, -1): k = sh.P[:, 0]*sg > 0; c = sh.P[k].mean(0); sh.W[k] = b.W[i[cKDTree(b.P[i]).query(c, k=300)[1]]].mean(0)
bd = F.chain('beard', [(.005, 1.420, .195), (.006, 1.325, .222), (.004, 1.215, .232), (.012, 1.090, .232)], 'spine_03', stiff=.66, drag=.20, grav=1.1, rad=.120, kind=2); swing(F, br, np.ones((len(br.P), 1), np.float32), [bd])
# ---- the robe: seven runs of three links all round, and two for the panel in front. Closer to his straight legs than it was sculpted over the spread ones
k_ = lambda y: 1-.17*step(np.asarray(y, float), 1.0, .3)
GY = [.20, .30, .40, .50, .60, .70, .80, .90, .98]; GX, GB = [.371, .357, .338, .320, .300, .281, .262, .243, .227], [-.300, -.298, -.277, -.257, -.242, -.222, -.204, -.188, -.174]
def gown(a, y0): a = math.radians(a); return v3(np.interp(y0, GY, GX)*float(k_(y0))*math.sin(a), y0, -.02+(-.02-np.interp(y0, GY, GB))*math.cos(a))
x, y, z = sk.P.T; way = np.degrees(np.arctan2(x/np.interp(y, GY, GX), (z+.02)/(-.02-np.interp(y, GY, GB)))); sk.P[:, 0] *= k_(y); DIR = np.array([66, 104, 142, 180, -142, -104, -66.]); u = np.clip(np.where(way < 0, way+360, way), 66, 294); s_ = np.exp(-((u[:, None]-(66+38*np.arange(7)))/42)**2/2); s_ = s_/s_.sum(1, keepdims=True)
t = .30*step(np.abs(way), 165, 105); w = step(x, -.03, .03); sk.W = (of('pelvis')*(1-t[:, None])+of('thigh_l')*(t*w)[:, None]+of('thigh_r')*(t*(1-w))[:, None]).astype(np.float32)
runs = [F.chain(f'robe{i}', [gown(a, y0) for y0 in (.99, .72, .45, .20)], 'pelvis', stiff=.60, drag=.13, grav=.9, rad=.045) for i, a in enumerate(DIR)]; swing(F, sk, s_.astype(np.float32), runs); ease(sk, .97*step(y, .22, .32)*step(y, .74, .62), QU(500))
x, y, z = pn.P.T; pn.W = np.tile(of('pelvis'), (len(pn.P), 1)).astype(np.float32); w = step(x, -.10, .10); tabs = [F.chain('tab'+n, [(sg*.095, .99, .175), (sg*.098, .75, .195), (sg*.104, .48, .215), (sg*.110, .20, .225)], 'pelvis', stiff=.42, drag=.12, grav=1., rad=.060, kind=4) for n, sg in (('l', 1), ('r', -1))]; swing(F, pn, np.stack([w, 1-w], 1).astype(np.float32), tabs)
# CUT 4
# ==== the staff: driftwood that curls like a breaking wave around an orb of sea light
gp = F.at(g, 'hand_r'); F.bone('weapon', 'hand_r', gp); W3 = 'weapons/w_maelis.glb'; M = upright(W3)[0]; st = F.add('staff', W3, 1750, texel=1.25, bone='weapon'); st.drop(st.soften(st.col.max(1) < .045, 1) > .3); st.drop(crumbs(st, 300))
q = st.S@M.T; h, sa, v = st.hsv(); m = (q[:, 2] > -.30) & (q[:, 2] < .05); q[:, :2] -= (np.percentile(q[m, :2], 2, axis=0)+np.percentile(q[m, :2], 98, axis=0))/2; L = 1.69/np.ptp(q[:, 2]); t_ = (q[:, 2]-q[:, 2].min())*L-.66
orb = st.grow((h > .44) & (h < .60) & (v > .75) & (np.abs(q[:, 2]-.33) < .03), (h > .42) & (h < .66) & (sa > .30) & (v > .30) & (np.hypot(q[:, 0]-.005, q[:, 2]-.325) < .092) & (q[:, 2] > .235)); orb = st.soften(orb, 2); say('orb', int((orb > .5).sum()), 'of', len(q)); wood = (h > .52) & (h < .80) & (orb < .1) | (q[:, 2] < .16) & ((h > .30) & (h < .90)); wood = st.soften(wood, 2); own = np.median(st.col[(q[:, 2] < .1) & (h < .12) & (h > .04)], 0); lum = st.col.mean(1); lum = np.clip(lum/np.median(lum[wood > .5]), .6, 1.5)[:, None]; dye(st, np.clip(wood*1.5, 0, 1), own*lum)
k = (.62+.18*step(t_, .20, .55)+.12*step(-t_, .42, .56))[:, None]; q[:, :2] *= L*k*np.c_[np.ones(len(q)), 1+.35*step(t_, .30, .60)]; q[:, 2] = t_; st.P = q+gp; st.thin = True; st.glow = (np.clip(orb, 0, 1)*.80).astype(np.float32); say('staff', q.min(0).round(3), q.max(0).round(3), 'thick', np.abs(q[np.abs(q[:, 2]) < .05, :2]).max(0).round(3))
# CUT 5
picture = None; F.proof(pose='P'); cut = far(F.finish(lods=(21000, 7100, 1900), meta=dict(weapon='staff', solid=1, own=dict(s={b: [.55, .72, .6] for b in (24, 25, 26)}), eye=1.683, sink=[0, 0, .05], grip=gp.tolist(), tip=(gp+[0, 0, 1.03]).tolist())))
inside(cut, dict(skirt=.8, panel=.8, beard=.85, mane=.75, head=(.8, lambda P: (np.abs(P[:, 0]) < .19) & (P[:, 1] < 1.438) & (P[:, 2] > .095))))
