"""Rowan, the Grove Shepherd: half man, half stag, with skin like carved bark, a face of pale birch, a mane of moss and great antlers, in a kilt and a long mantle of autumn leaves"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import figure
from grown import *
from far import far, inside
QU = lambda n: max(20, n//8) if figure.QUICK else n
def stop(at, *more):
    """STOP=<name> ends here and keeps what there is, to be looked at"""
    if os.environ.get('STOP') != at: return
    pickle.dump([(p.P, p.F, p.col*(1-p.tint[:, 3:])+p.tint[:, :3]*p.tint[:, 3:] if p.tint is not None else p.col, p.glow) for p in [*F.parts, *more]], open(f'{F.lib}/shape.pkl', 'wb')); say('stopped at', at); sys.exit()
F = Figure('rowan', 1.86, 'm'); b = F.body('body.glb', skull=.848, tris=6500); b.thin = True; b.drop(crumbs(b, 900))
dz = -.030-F.dz; b.S[:, 2] += dz; b.P = b.S.copy(); F.dz += dz; b.views(F.lib); keepviews(b)          # his shoulders come where the motions expect them. The sculpt leans its hips far forward: `sway` below takes that back
F.fit(pelvis=(0, .950, .030), spine_01=(0, 1.060, .035), spine_02=(0, 1.185, .045), spine_03=(0, 1.320, .025), neck_01=(0, 1.545, -.035), Head=(0, 1.650, .000), clavicle=(.036, 1.478, -.040), upperarm=(.235, 1.468, -.050), lowerarm=(.515, 1.402, -.058), hand=(.802, 1.414, -.056), knuckle=(.900, 1.410, -.040), thigh=(.122, .950, .030), calf=(.186, .500, -.012), foot=(.224, .118, -.066), ball=(.272, .030, .045))
if os.environ.get('STOP') == 'fit': F.proof(); sys.exit()
# ==== he was sculpted with his palms to the front. The motions want them to the floor: the forearms turn, a little at a time from elbow to wrist
S0 = b.S.copy(); x, y, z = b.S.T; ax = np.abs(x); c = np.stack([np.interp(ax, [.36, .515, .66, .802, .90], q) for q in ([1.426, 1.402, 1.405, 1.414, 1.410], [-.056, -.058, -.066, -.056, -.044])], 1); a = np.radians(66)*step(ax, .52, .80); q = b.S[:, 1:]-c; m = (ax > .50) & (y > 1.2)
b.S[m, 1:] = (c+np.stack([q[:, 0]*np.cos(a)-q[:, 1]*np.sin(a), q[:, 0]*np.sin(a)+q[:, 1]*np.cos(a)], 1))[m]; g = fingers(F, 'r', root=True); fingers(F, 'l', (22, 48, 66), .6, ((.55, .72, .40), (.74, .60, .28)), root=True); say('grip', g)
F.pose(); b.S = S0; b.curl = None
def sway(P, arms=None): s = .075*step(np.atleast_2d(P)[:, 1], 1.42, .97); return s if arms is None else s*(1-arms)
b.P[:, 2] -= sway(b.S, b.W[:, [IDX[n+q] for n in ('upperarm', 'lowerarm', 'hand') for q in ('_l', '_r')]].sum(1))
for k in F.D:
    if k.split('_')[0] in ('thigh', 'calf', 'foot', 'ball'): F.D[k] = F.D[k]-v3(0, 0, .075)
    elif k in BONES[:6]: F.D[k] = F.D[k]-v3(0, 0, sway(F.D[k])[0])
F.proof(pose='P'); stop('pose')
# ==== what is cloth and what is he: the mantle hangs free behind him, the leaves are thin, everything else is wood
def depth(p):
    """how thick the sculpt is under each point, straight inwards"""
    from embreex import rtcore_scene as rtcs; from embreex.mesh_construction import TriangleMesh
    N = p.normals(p.S, 0); sc = rtcs.EmbreeScene(); TriangleMesh(sc, p.S[p.F].astype(np.float32)); r = sc.run((p.S-N*4e-4).astype(np.float32), (-N).astype(np.float32), output=1); return np.where(r['primID'] >= 0, r['tfar'], 9.)
x, y, z = b.S.T; ax = np.abs(x); h, sa, v = b.hsv(); deep = depth(b); zr = z+.030
ea, ec = np.interp(y, [.40, .50, .62, .75, .90, 1.02, 1.12, 1.25], [.31, .33, .31, .31, .30, .26, .25, .25]), np.interp(y, [.40, .50, .62, .75, .90, 1.02, 1.12, 1.25, 1.32], [.20, .23, .235, .20, .205, .15, .13, .105, .125]); free = (np.hypot(ax/ea, np.minimum(zr, 0)/ec) > 1) & (zr < .03) & (y < 1.30) & (ax < .60) | (y >= 1.30) & (zr < -.127) & (ax < .285) & (y < 1.47)
cloak = b.grow((ax < .05) & (np.abs(y-.75) < .02) & (zr < -.25), free & (y > .20)); cloak = b.soften(cloak, 2) > .5; thin = b.soften(deep < .012, 2) > .5
if os.environ.get('STOP') == 'map': b.tint = np.zeros((len(x), 4), np.float32); b.tint[thin] = [1, 0, 0, .8]; b.tint[cloak] = [0, .2, 1, .8]
stop('map')
# ---- the antlers become a part of their own. Mantle, leaves, collar and roots go: they come back new, further down. What stays is wood: skin grown outwards from his belly, belt, clasp and medallion
FINE = os.path.exists(f'{F.lib}/head.glb'); brown = (h > .025) & (h < .112) & (sa > .22) & (sa < .80) & (v > .06)
horn = b.grow((ax > .20) & (ax < .24) & (np.abs(y-1.90) < .04), (y > 1.80) & (ax > np.interp(y, [1.80, 1.83, 1.865, 1.892], [.080, .066, .066, .036])) & ((y > np.interp(ax, [.06, .09, .15, .20], [1.806, 1.818, 1.826, 1.80])))); horn = b.soften(horn, 1) > .5; an = twin(b, 'antlers', 900, 1.2); an.drop(~horn); an.drop(~biggest(an, np.ones(len(an.P), bool), 2)); an.P = an.P.copy(); F.parts.append(an)
whole = twin(b, 'whole', 1); clasp = (ax/.082+np.abs(y-1.066)/.108 < 1.06) & (z > .135); amulet = (np.hypot(ax/.052, (y-1.395)/.062) < 1.05) & (z > .125); belt = (y > 1.022) & (y < 1.150) & (deep < .075) & brown & (ax < .30) & (z > -.13)
zone = (y > .485) & (y < 1.70) & (ax < .46) | (ax < .055) & (y > .30) & (y < .6); wood = brown & (deep > .050) & ~thin & ~cloak & ~((y > np.interp(ax, [.10, .20, .30, .40], [1.475, 1.560, 1.560, 1.53])) & (z < .05)) & ~((y > 1.405) & (z < -.135) & (ax < .30)); seed_ = (ax < .05) & (np.abs(y-1.25) < .03) & (z > .10) | (np.abs(ax-.15) < .03) & (np.abs(y-.66) < .03) & (deep > .09) | (ax < .16) & (np.abs(y-.93) < .03) & (deep > .13) & brown; skin = b.grow(seed_, wood & zone & (y < 1.60)); skin = b.soften(skin, 2) > .5; skin |= islands(b, ~skin & zone & (deep > .03) & ~cloak, 90)
leg_ = np.interp(y, [.05, .20, .30, .38, .46], [.235, .218, .200, .186, .180]); legz = np.interp(y, [.05, .20, .30, .38, .46], [-.040, -.040, -.045, -.030, -.010]); off = np.hypot(ax-leg_, zr-legz); flap = (y > .09) & (y < .47) & (off > np.interp(y, [.09, .14, .24, .30, .36, .47], [.092, .088, .082, .100, .125, .135])) & ~((y < .115) & (v < .35)) & ~cloak
leafish = (h > .115) & (h < .48) & (sa > .20) | ((h < .03) | (h > .93)) & (sa > .62); bud = b.soften(leafish & (y > 1.30) & (y < 1.47) & (ax > .055) & (ax < .28) & (z > .02), 3) > .12; clasp &= ~((h > .17) & (h < .5)); belt &= ~((z < .02) & (y < 1.050)); gone = cloak | flap | bud | zone & ~(skin | clasp | amulet | belt) | (y > 1.52) & (ax < .16) | (y > 1.66); gone |= islands(b, ~gone, 1500)
if os.environ.get('STOP') == 'map2': b.tint = np.zeros((len(x), 4), np.float32); b.tint[skin & zone] = [.2, .9, .3, .7]; b.tint[gone] = [1, 0, 0, .8]; b.tint[cloak] = [0, .2, 1, .8]; b.tint[flap] = [1, 1, 0, .8]; b.tint[clasp | amulet | belt] = [1, 0, 1, .6]; b.tint[horn] = [0, 1, 1, .8]; stop('map2')
# ---- the hips lie under the kilt and are full of holes where its leaves grew. A smooth new pair, measured on what is left of the old one, three millimetres further in
from scipy.ndimage import gaussian_filter, map_coordinates
good = skin & (y > .60) & (y < 1.20) & (deep > .09); goodS, goodW = b.S[good].copy(), b.W[good].copy()
class Round:
    """how thick a limb is in every direction at every height, holes bridged. What sticks out of it does not count: the smallest measure of each place wins"""
    def __init__(s, P, mid, lo, hi, n=60, dy=.012):
        s.lo, s.n, s.dy, s.mid = lo, n, dy, mid; q = P-mid(P[:, 1]); a = np.rint((np.arctan2(q[:, 0], q[:, 2])/(2*np.pi) % 1)*n).astype(int) % n; k = np.rint((P[:, 1]-lo)/dy).astype(int); h = int((hi-lo)/dy)+2; ok = (k >= 0) & (k < h); m = np.full((h, n), 9.); np.minimum.at(m, (k[ok], a[ok]), np.hypot(q[ok, 0], q[ok, 2])); c = (m < 9)*1.; m = np.where(m < 9, m, 0); s.r = np.zeros((h, n)); left = np.ones((h, n))
        for w in ((.8, 1.2), (2, 4), (5, 10), (12, 20)): g, o = (gaussian_filter(v, w, mode=('nearest', 'wrap')) for v in (m, c)); k = left*np.clip(o/.35, 0, 1); s.r += k*g/np.maximum(o, 1e-6); left = left-k
        s.r = gaussian_filter(s.r/np.maximum(1-left, 1e-6), (1.4, 1.6), mode=('nearest', 'wrap'))
    def __call__(s, P): q = P-s.mid(P[:, 1]); a = (np.arctan2(q[:, 0], q[:, 2])/(2*np.pi) % 1)*s.n; return np.hypot(q[:, 0], q[:, 2])-map_coordinates(np.c_[s.r, s.r[:, :1]], [np.clip((P[:, 1]-s.lo)/s.dy, 0, len(s.r)-1), a], order=1, mode='nearest')
trunk = Round(b.S[good & (y > .84)], lambda y: np.stack([0*y, y, np.interp(y, [.84, .92, 1.02, 1.14], [.034, .032, .022, .046])], 1), .84, 1.20); legs_ = Round(np.abs(b.S)[good & (y < .90) & (ax > .03)]*v3(1, 1, 0)+b.S[good & (y < .90) & (ax > .03)]*v3(0, 0, 1), lambda y: np.stack([np.interp(y, [.60, .75, .86], [.146, .128, .108]), y, np.interp(y, [.60, .75, .90], [.030, .034, .034])], 1), .60, .90)
def hips(P): Q = np.abs(P)*v3(1, 0, 0)+P*v3(0, 1, 1); return melt(np.maximum(trunk(P), .865-P[:, 1]), np.maximum(legs_(Q), P[:, 1]-.885), .035)*.8+.003
def hip(P): return np.maximum(np.maximum(hips(P), .70-P[:, 1]), P[:, 1]-1.145)
V, T = sculpt(hip, (-.30, .66, -.25), (.30, 1.18, .30), .008); hp = part('hips', V, T, 300, .6); hp.drop(~biggest(hp, np.ones(len(hp.P), bool))); k_ = np.nonzero(good)[0]; hp.P = hp.S+(b.P-b.S)[k_[cKDTree(b.S[k_]).query(hp.S, k=60)[1]]].mean(1); bark_ = np.median(b.col[skin & (y > .55) & (y < .80)], 0); hp.col[:] = bark_; hp.tint = np.c_[hp.col, np.ones(len(hp.S))].astype(np.float32); say('hips', len(hp.P), hp.P.min(0).round(3), hp.P.max(0).round(3))
low = (y > .845) & (y < 1.03) & ~(clasp | belt) & (ax < .4); old_ = twin(b, 'head', 4000, 1.6); b.drop(gone | low | horn); b.drop(crumbs(b, 400)); say('left', len(b.P))
if not FINE:          # until the head sculpt is made the body's own face has to do
    hh, ss, vv = old_.hsv(); q = old_.S; e = np.abs(q[:, 0]); keep = (q[:, 1] > np.interp(q[:, 2], [-.20, -.05, .05, .20], [1.46, 1.54, 1.50, 1.44])) & (e < np.interp(q[:, 1], [1.50, 1.60, 1.70, 1.85], [.105, .150, .21, .21])) & ~horn; old_.drop(~keep); old_.drop(~biggest(old_, np.ones(len(old_.P), bool)))
def close(p, big=None):
    for l in sorted(loops(p.F), key=lambda l: -len(l)):
        if len(l) > 4: lid(p, l, 12 if len(l) > 200 else 5, 260 if len(l) > 200 else 60, big if len(l) > 200 else None, calm=9 if len(l) > 60 else 0)
say('open edges', [(len(l), b.S[l].mean(0).round(2).tolist(), np.ptp(b.S[l], 0).round(2).tolist()) for l in sorted(loops(b.F), key=lambda l: -len(l))[:40] if len(l) > 6])
F.parts += [hp]+([] if FINE else [old_]); stop('cut')
# ---- every hole gets a skin again. The big one between chest, shoulders and back is where the collar was: a taut skin, with the slopes of its rim, carries leaves and neck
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
flesh = np.median(b.col[(b.S[:, 1] > 1.15) & (b.S[:, 1] < 1.45) & (np.abs(b.S[:, 0]) < .2) & (b.S[:, 2] > .05)], 0); film = np.zeros(len(b.S), bool)
for l in sorted(loops(b.F), key=lambda l: -len(l)):
    c = b.P[l].mean(0); o = len(b.S); wide = len(l) > 200 and c[1] > 1.4
    if wide: even(b, l, 13, 4)
    if len(l) > 4 and not (np.abs(c[1]-.84) < .03 and len(l) > 40): lid(b, l, 14 if wide else 5, 260 if wide else 60, flesh*.9 if wide else None, calm=9 if len(l) > 60 and not wide else 0); film = np.r_[film, np.full(len(b.S)-o, wide)]
m = film
for _ in range(6): m = (b.links()@m.astype(np.float32) > 0) | m
membrane(b, m)
x, y, z = b.S.T; w = step(b.soften(film*1., QU(160)), .62, .97); b.P[:, 1] += w*.075*np.exp(-(np.abs(b.P[:, 0])/.140)**2.4-((b.P[:, 2]+.035)/.120)**2)          # the muscles from the shoulders up to the neck
def mend(p, m):
    """what is in m takes the colours that lie around it"""
    from scipy.sparse.linalg import splu; A = p.links().astype(float).tocsr(); i, o = np.nonzero(m)[0], np.nonzero(~m)[0]; K = (sparse.diags(np.asarray(A.sum(1)).ravel()+1e-9)-A).tocsr()[i]; S = splu(K[:, i].tocsc()); c = p.col if p.tint is None else p.col*(1-p.tint[:, 3:])+p.tint[:, :3]*p.tint[:, 3:]; p.tint = np.zeros((len(p.S), 4), np.float32) if p.tint is None else p.tint; p.tint[i, :3] = S.solve(-(K[:, o]@c[o].astype(float))); p.tint[i, 3] = 1; p.col[i] = p.tint[i, :3]
b.col = np.where(b.tint[:, 3:] > .5, b.tint[:, :3], b.col); h, sa, v = b.hsv(); ax = np.abs(x); mend(b, b.soften(((h > .112) & (h < .50) & (sa > .18) | ((h < .02) | (h > .93)) & (sa > .60) | (sa < .16)) & ((y > .49) & (y < .90) | (y > 1.0) & (y < 1.50) & ~((np.hypot(ax/.056, (y-1.395)/.066) < 1.05) & (z > .11)) & ~((ax/.086+np.abs(y-1.066)/.112 < 1.08) & (z > .12))) & (ax < .46), 3) > .10)
membrane(b, b.soften((b.P[:, 2] > 0) & ((np.hypot(b.P[:, 0]+.183, b.P[:, 1]-1.392) < .032) | (np.hypot(b.P[:, 0]-.190, b.P[:, 1]-1.410) < .024)), 2) > .4)          # where two buds sat
membrane(b, b.soften(np.linalg.norm(b.P-v3(.139, 1.474, .093), axis=1) < .062, 2) > .4, tight=6.)          # and where a flap of the new skin had folded over: from his own eyes it was a dark slit on his chest
q = np.hypot(b.S[:, 0]/.052, (b.S[:, 1]-1.395)/.062); k = b.soften((q > .70) & (q < .97) & (b.S[:, 2] > .125), 1); b.tint[:, :3] = b.tint[:, :3]*(1-k[:, None])+col_(.80, .560, .210)*k[:, None]; b.tint[:, 3] = np.maximum(b.tint[:, 3], k)
# ==== the mantle: one clean sheet with the colours of its drawing. Only its outer side stays, the inner one is made at the very end, with `inside`
F.b = whole; cp = F.sheet(whole, cloak, thick=.006, cell=.011, tris=1200, name='mantle', axis='back', centre=(0, .02), up=.05, smooth=1.8, texel=1.05); F.b = b; a = cp.P[cp.F]; k = unit(np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0])); r = a.mean(1)-v3(0, 0, .02); r[:, 1] = 0; k = (k*unit(r)).sum(1) > .10; cp.F, cp.C = cp.F[k], cp.C[k]; cp.drop(np.zeros(len(cp.P), bool)); cp.drop(~biggest(cp, np.ones(len(cp.P), bool)))
x, y, z = cp.S.T; cp.P = cp.S.copy(); cp.P[:, 2] += -sway(cp.S)+.070*step(y, 1.02, .50); say('mantle', len(cp.P), cp.P.min(0).round(3), cp.P.max(0).round(3)); stop('closed')
# ==== the head finds its place on the body as it was before the cuts
F.b = whole; hd = F.head('head.glb', cut=1.0, tris=5100, keep=lambda p: np.ones(len(p.S), bool)); F.b = b; hd.thin = True; hd.seam = hd.seamcol = None; keepviews(hd); say('head', hd.P.min(0).round(3), hd.P.max(0).round(3)); stop('head')
# ---- the sculptor's rope, his bust and the second pair of horns go. What stays is face, ears, moss, and a neck that ends inside the torc
x, y, z = hd.P.T; ax = np.abs(x); h, sa, v = hd.hsv(); rope_ = lambda z: 1.513-.361*(z-.107); moss_ = (h > .165) & (h < .46) & (sa > .30); birch = (sa < .40) & (h > .03) & (h < .16)
gold = hd.soften((h > .095) & (h < .165) & (sa > .40) & (v > .20) & (y < 1.665) & (y > 1.44) & (np.hypot(x, z+.02) > .085), 4) > .22; back_ = hd.grow((z < -.10) & (y > 1.90) & (ax > .05), (h > .06) & (h < .125) & (sa > .42) & (v < .42) & (z < -.045) & (y > 1.80)); back_ = hd.soften(back_, 2) > .4; bust = hd.soften(~moss_ & (y < 1.66) & (z < np.interp(y, [1.52, 1.60, 1.66], [-.005, -.030, -.050])), 2) > .5; bust |= ~moss_ & (y < rope_(z)-.004) & (y < 1.60)
if os.environ.get('STOP') == 'head2': hd.tint = np.zeros((len(x), 4), np.float32); hd.tint[bust] = [0, .2, 1, .8]; hd.tint[gold] = [1, 0, 0, .8]; hd.tint[back_] = [1, 0, 1, .8]; say('antlers open at', [(len(l), an.P[l].mean(0).round(3).tolist(), np.ptp(an.P[l], 0).round(3).tolist()) for l in loops(an.F)])
stop('head2')
# ---- the torc: three strands of gold, twisted, resting on his shoulders all the way round
def skinned(p, c, rou=.9, met=0.):
    """colour, roughness and metal of every point, for parts that no sculpt gives them to"""
    n = len(p.S); p.col = np.clip(c, 0, 1); p.rou, p.met = np.full(n, 1.)*rou, np.full(n, 1.)*met; p.donor = p; p.donorS, p.donorN = p.S, p.normals(p.S, 1); p.donorC = np.c_[p.col, np.full(n, .5), p.rou, p.met].astype(np.float32); return p
from embreex import rtcore_scene as rtcs; from embreex.mesh_construction import TriangleMesh
def ground(*parts):
    """how high the topmost surface of these parts is at x, z"""
    sc = rtcs.EmbreeScene(); [TriangleMesh(sc, p.P[p.F].astype(np.float32)) for p in parts]
    def at(x, z, top=2.2): o = np.stack([x, np.full(len(x), top), z], 1).astype(np.float32); r = sc.run(o, np.tile(np.float32([0, -1, 0]), (len(x), 1)), output=1); return np.where(r['primID'] >= 0, top-r['tfar'], np.nan)
    return at
from scipy.ndimage import gaussian_filter1d
TH = np.linspace(0, 2*np.pi, 720, endpoint=False); RT = .0225; top_ = ground(b, cp); lie = np.nanmax([top_(k*np.sin(TH)*.150, -.018+k*np.cos(TH)*.128) for k in (.90, 1., 1.10)], 0); lie = np.interp(TH, TH[~np.isnan(lie)], lie[~np.isnan(lie)]); lie = np.maximum(gaussian_filter1d(lie, 40, mode='wrap'), gaussian_filter1d(lie, 14, mode='wrap')-.006)+RT*.72; lie = np.maximum(lie, 1.488+.088*(1-np.cos(TH))/2); ring = np.stack([.150*np.sin(TH), lie, -.018+.128*np.cos(TH)], 1); say('torc in front, left, behind', lie[[0, 180, 360]].round(3)); rt_ = cKDTree(ring); tan_ = unit(np.roll(ring, -1, 0)-np.roll(ring, 1, 0)); rad_ = unit(np.stack([np.sin(TH), 0*TH, np.cos(TH)], 1)); rad_ = unit(rad_-(rad_*tan_).sum(1, keepdims=True)*tan_); bi_ = np.cross(tan_, rad_)
def rope(P, more=False):
    _, i = rt_.query(P); q = P-ring[i]; u, w = (q*rad_[i]).sum(1), (q*bi_[i]).sum(1); d = np.stack([np.hypot(u-.0106*np.cos(TH[i]*7+k*2.0944), w-.0106*np.sin(TH[i]*7+k*2.0944)) for k in range(3)])-.0124; return (np.sort(d, 0) if more else d.min(0)*.9)
eye_ = lambda P: np.hypot(np.hypot(P[:, 1]-lie[0]+.003, P[:, 2]-ring[0, 2])-.0290, P[:, 0]*.62)-.0066; bail = lambda P: melt(rods(P, curve([(0, lie[0]-.016, ring[0, 2]+.026), (0, 1.462, .150), (0, 1.446, .164)], [.0062, .0068, .0080], 14), .004), blob(P, (0, 1.442, .1655), (.0220, .0120, .0120)), .006)          # the link that carries the medallion; it also fills the hollow behind it, which his own eyes would look into
V, T = sculpt(lambda P: np.minimum(np.minimum(rope(P), eye_(P)), bail(P)), (-.19, 1.42, -.19), (.19, 1.64, .19), .0026); tq = part('torc', V, T, 950, 1.5, 1.); d = rope(V, True); k = np.maximum(step(d[1]-d[0], .0, .0075), np.minimum(eye_(V), bail(V)) < .001)[:, None]; F.parts.append(skinned(tq, mix_(col_(.30, .155, .035), col_(.90, .655, .235), k)*(.93+.10*noise(V, 60, 3))[:, None], .30, 1.))
# ---- his neck comes down into it, the antlers go into his skull
hd.drop(gold | back_ | bust); hd.drop(crumbs(hd, 500)); x, y, z = hd.P.T; h, sa, v = hd.hsv(); moss_ = (h > .165) & (h < .46) & (sa > .30); th = np.arctan2(x/.150, (z+.018)/.128) % (2*np.pi); w = hd.soften(~moss_ & (y < 1.66), 2)*step(y-rope_(z), .080, .004); goal = np.stack([np.interp(th, np.r_[TH, 2*np.pi], np.r_[ring[:, i], ring[0, i]]) for i in range(3)], 1); hd.P += w[:, None]*(goal-hd.P)*.96
nk = lambda P: (np.hypot(P[:, 0], P[:, 2]-np.interp(P[:, 1], [1.46, 1.58, 1.68], [-.028, -.030, -.020]))-np.interp(P[:, 1], [1.46, 1.52, 1.58, 1.64, 1.70], [.112, .098, .080, .070, .066]))*.9; V, T = sculpt(lambda P: np.maximum(np.maximum(nk(P), 1.47-P[:, 1]), P[:, 1]-1.69), (-.14, 1.45, -.17), (.14, 1.72, .12), .006); nc = part('neck', V, T, 200, .7); pale = np.median(hd.col[~moss_ & (y < 1.62) & (sa < .35) & (z > 0)], 0); say('birch', pale.round(3)); F.parts.append(skinned(nc, mix_(bark_*1.1, pale, step(V[:, 1], 1.52, 1.60)[:, None])*(.92+.12*noise(V*v3(1, .3, 1), 70, 5))[:, None], .85))          # under hair and beard: nobody looks through him
h_, s_, v_ = an.hsv(); bad = (np.abs(an.P[:, 0]) < .105) & ((h_ < .035) | (h_ > .93)) & (s_ > .5); an.drop(an.soften(bad, 3) > .25); an.drop(crumbs(an, 200))
for l in loops(an.F):
    c = an.P[l].mean(0); sg = np.sign(c[0]); hem(an, l, lambda P: np.stack([sg*.036-P[:, 0], np.minimum(P[:, 1]*.45+.55*1.835, 1.872)-P[:, 1], P[:, 2]*.6+.4*.035-P[:, 2]], 1), 3, col_(.23, .165, .095))
say('head open at', [(len(l), hd.P[l].mean(0).round(3).tolist(), np.ptp(hd.P[l], 0).round(3).tolist()) for l in sorted(loops(hd.F), key=lambda l: -len(l)) if len(l) > 5][:16]); [lid(hd, l, 5, 60, col_(.13, .19, .07) if hd.P[l][:, 1].mean() < 1.70 else None) for l in sorted(loops(hd.F), key=lambda l: -len(l)) if len(l) > 3 and not (hd.P[l][:, 1].mean() < 1.60 and np.ptp(hd.P[l][:, 0]) > .15)]; 
h, sa, v = hd.hsv(); k = hd.soften((h > .085) & (h < .165) & (sa > .33) & (hd.P[:, 1] < 1.67), 2) > .2; hd.tint = np.zeros((len(k), 4), np.float32); hd.tint[k] = [*pale, 1]; green_ = (h > .2) & (h < .42) & (sa > .3) & (hd.P[:, 2] < -.05); mossy = np.median(hd.col[green_], 0); k = hd.soften((np.hypot(np.abs(hd.P[:, 0])-.052, hd.P[:, 1]-1.846) < .044) & (hd.P[:, 2] < -.015) & ~green_, 1) > .3; hd.tint[k] = np.c_[mossy*(1+.25*noise(hd.P[k], 120, 7))[:, None], np.ones(k.sum())]; stop('neck')
# ================================================================ leaves
rng = np.random.default_rng(11); DEEP = [col_(*c) for c in ((.030, .105, .050), (.048, .175, .062), (.085, .265, .070), (.165, .370, .085), (.290, .470, .105), (.420, .560, .140))]; TURN = [col_(*c) for c in ((.055, .175, .055), (.115, .310, .060), (.300, .460, .080), (.840, .620, .110), (.900, .420, .060), (.760, .190, .040))]; CRIM = [col_(*c) for c in ((.160, .028, .030), (.300, .036, .036), (.460, .055, .042), (.610, .085, .045), (.720, .160, .050), (.800, .300, .075))]
GOLD = [col_(*c) for c in ((.660, .430, .050), (.850, .600, .080), (.950, .720, .120), (.960, .760, .170), (.930, .620, .100), (.850, .420, .070))]; FIRE = [col_(*c) for c in ((.430, .035, .020), (.620, .060, .030), (.760, .095, .040), (.830, .150, .050), (.870, .240, .060), (.800, .300, .080))]
lv = Leaves(rng); x, y, z = b.S.T; ax = np.abs(x); X, Y, Z = b.P.T
# ---- the kilt hangs on a surface of its own: from the hips straight down over the widest place above, a little further out with every step
ZC = -.045; YS = np.arange(1.12, .34, -.01); q = np.concatenate([b.P[(Y < .985) & (np.abs(X) < .36) & ~((ax/.095+np.abs(y-1.066)/.125 < 1.08) & (z > .11))], hp.P]); k = np.concatenate([np.full(len(q)-len(hp.P), 0), np.full(len(hp.P), 1)]); a = np.rint(np.arctan2(q[:, 0], q[:, 2]-ZC)/(2*np.pi)*120).astype(int) % 120; j = np.rint((1.12-q[:, 1])/.01).astype(int); ok = (j >= 0) & (j < len(YS)) & ((k == 1) | (q[:, 1] < .985)); KR = np.zeros((len(YS), 120)); np.maximum.at(KR, (j[ok], a[ok]), np.hypot(q[ok, 0], q[ok, 2]-ZC))
for j in range(len(YS)): KR[j] = np.maximum(KR[j]+.010*step(YS[j], 1.05, .97), (KR[j-1]+.0021) if j else 0)
KR = np.maximum(gaussian_filter(KR, (2.5, 3.2), mode=('nearest', 'wrap')), gaussian_filter(KR, (1, 1.2), mode=('nearest', 'wrap'))-.004)
def kilt(az, y): return map_coordinates(np.c_[KR, KR[:, :1]], [np.clip((1.12-np.asarray(y, float))/.01, 0, len(YS)-1), (np.asarray(az, float)/(2*np.pi) % 1)*120], order=1, mode='nearest')
def onkilt(az, y, off=0.): r = kilt(az, y)+off; return np.stack([r*np.sin(az), np.asarray(y)+0*r, ZC+r*np.cos(az)], -1)
def hanging(deg, y0, size, off, wide=1., lift=.05, slant=0., **k):
    """a leaf of the kilt: from the height y0 down, off above the common surface. lift: how far its tip stands away. slant: how far it swings round the hip on its way, in degrees"""
    a0 = math.radians(deg); ys = np.linspace(y0, y0-size*1.1, 90); p = onkilt(np.full(90, a0), ys); way_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    def place(t, w): yy = np.interp(t*size, way_, ys)-w*w*size*.10; r = kilt(np.full(len(yy), a0), yy); az = a0+math.radians(slant)*t-w*size*wide/r; c = step(np.abs((az+np.pi) % (2*np.pi)-np.pi), .50, .30); return onkilt(az, yy, .001+off*(.12+.88*step(yy, 1.065-.080*c, .985-.050*c))+lift*size*t**2*2+size*.42*(.30*np.abs(w)-.75*w*w))
    lv.lay(place, size, tag=('kilt', a0), **k)
for d in (25, 66, 108, 150): [hanging(sg*d+rng.uniform(-4, 4), .985, .47+rng.uniform(-.03, .02), .000, .78, .008, sg*rng.uniform(-3, 3), shape=SAW, hues=CRIM) for sg in (1, -1)]
hanging(180, .985, .44, .000, .85, .008, shape=SAW, hues=CRIM); hanging(1.5, 1.010, .575, .018, .72, .018, shape=SAW, hues=TURN, fall=.75)
for d in (43, 84, 126, 164): [hanging(sg*d+rng.uniform(-4, 4), 1.070, .465+rng.uniform(-.02, .02), .026, .85, .030, sg*rng.uniform(-2, 5), shape=SAW, hues=TURN, fall=rng.uniform(.35, .6)) for sg in (1, -1)]
hanging(0, 1.060, .370, .036, .85, .030, shape=SAW, hues=DEEP); [hanging(sg*d, 1.085, size, .040, 1., .055, sg*sl, shape=SAW, hues=DEEP) for sg in (1, -1) for d, size, sl in ((21, .220, -5), (60, .255, 3), (101, .245, 2), (143, .250, 0))]; hanging(180, 1.085, .26, .040, 1., .055, shape=SAW, hues=DEEP)
# ---- leaves that rise above the belt
for d, size, tilt in ((23, .135, .34), (40, .112, .55), (66, .105, .10), (88, .120, -.25), (112, .105, .20), (150, .110, .0)):
    for sg in (1, -1): a0 = math.radians(sg*(d+rng.uniform(-3, 3))); o = v3(math.sin(a0), 0, math.cos(a0)); lv.leaf(onkilt(np.array([a0]), np.array([1.070]), .006)[0], v3(0, .92, 0)+o*.34+v3(math.cos(a0), 0, -math.sin(a0))*sg*tilt, o, size*rng.uniform(.93, 1.07), -14, 1.05, 0., ('belt', a0), shape=HOLLY, hues=DEEP)
# ---- over the shoulders like thatch, outwards from the torc: the lowest row first
Q_ = b.P; QN = b.normals(b.P, 4); qt = cKDTree(Q_); J = lambda a: rng.uniform(-a, a)
def over(deg, n=52, st=.01):
    """the way over his shoulders from the torc in one direction: places, and which way is up there"""
    th = math.radians(deg) % (2*np.pi); i = int(th/(2*np.pi)*720) % 720; d = unit(v3(math.sin(th), -.15, math.cos(th))); p = ring[i]+d*RT; out = [p]
    for _ in range(n): _, j = qt.query(p, k=40); nn = unit(QN[j].mean(0)); p = p-nn*((p-Q_[j].mean(0))@nn-.012); d = unit(d-nn*(d@nn)); p = p+d*st; out.append(p)
    P = gaussian_filter1d(np.array(out), 4, axis=0, mode='nearest'); T = unit(np.gradient(P, axis=0)); s_ = unit(np.cross(T, v3(0, 1, 0)+T*0)); return P, T, np.cross(s_, T)
def shoulder(deg, at, size, off, lift, wide=1., twist=0., more=0., **k):
    P, T, N = over(deg); i = int(round(at/.01)); j = min(i+int(size/.01), len(P)-1); fall_ = math.degrees(math.acos(np.clip(T[i]@unit(P[j]-P[i]), -1, 1)))*2*np.sign((T[i]-unit(P[j]-P[i]))@N[i]); a = math.radians(lift); d, u = T[i]*math.cos(a)+N[i]*math.sin(a), N[i]*math.cos(a)-T[i]*math.sin(a); c = np.cross(d, u); t = math.radians(twist); lv.leaf(P[i]+N[i]*off, d*math.cos(t)+c*math.sin(t), u, size, fall_+lift*1.25+more, wide, k.pop('fall', 0.), ('side', float(P[i][0]+T[i][0]*size*.4)), **k)
def green(): r = rng.random(); return dict(hues=DEEP, fall=0.) if r < .74 else dict(hues=AUTUMN, fall=rng.uniform(0, .25)) if r < .92 else dict(hues=TURN, fall=.4)
for d in (60, 80, 100, 118): [shoulder(sg*d+J(3), .118+J(.01), .165+J(.012), .010, 17+J(4), 1.10, J(9), 8, shape=HOLLY, **green()) for sg in (1, -1)]
for d in (47, 68, 89, 110, 130): [shoulder(sg*d+J(3), .060+J(.008), .168+J(.012), .026, 24+J(4), 1.10, J(9), 10, shape=HOLLY, **green()) for sg in (1, -1)]
for d in (39, 57, 76, 95, 114, 132): [shoulder(sg*d+J(3), .010, .150+J(.012), .036, 34+J(5), 1.10, J(10), 14, shape=HOLLY, **green()) for sg in (1, -1)]
# ---- and behind, down over the top of the mantle: rows again, each a little higher and further out than the one before
sc_ = rtcs.EmbreeScene(); [TriangleMesh(sc_, p.P[p.F].astype(np.float32)) for p in (b, cp)]; GX, GY = np.linspace(-.34, .34, 69), np.linspace(1.10, 1.62, 53); o = np.stack([np.repeat(GX[None], 53, 0).ravel(), np.repeat(GY[:, None], 69, 1).ravel(), np.full(69*53, -1.)], 1).astype(np.float32); r = sc_.run(o, np.tile(np.float32([0, 0, 1]), (len(o), 1)), output=1); BZ = np.where(r['primID'] >= 0, -1+r['tfar'], np.nan).reshape(53, 69); rim_ = np.array([np.interp(x_, ring[360:541, 0][::-1], ring[360:541, 2][::-1]) if x_ < 0 else np.interp(x_, ring[180:361, 0][::-1], ring[180:361, 2][::-1]) for x_ in GX])-RT; hi_ = 1.500
k = GY <= hi_; BZ[~k] = np.nan; BZ[-6:] = np.where(np.abs(GX) < .148, rim_, -.090)          # from the torc down to the mantle in one slope
for i in range(69): c = BZ[:, i]; m = ~np.isnan(c); BZ[:, i] = np.interp(GY, GY[m], c[m]) if m.any() else -.1
BZ = np.minimum(gaussian_filter(BZ, (2.2, 3.0), mode='nearest'), gaussian_filter(BZ, (1.2, 1.4), mode='nearest')+.006)
def behind(x0, y0, size, off, slant, lift, wide=1.1, **k):
    t0 = math.radians(slant); c, s_ = math.cos(t0), math.sin(t0)
    def place(t, w): X_, Y_ = x0+size*(t*s_+w*wide*c), y0-size*(t*c-w*wide*s_); return np.stack([X_, Y_, map_coordinates(BZ, [(Y_-1.10)/.01, (X_+.34)/.01], order=1, mode='nearest')-off-lift*size*t**2-size*.55*(.30*np.abs(w)-.75*w*w)], 1)
    lv.lay(place, size, tag=('back', x0), **k)
for x0, y0, size, off in ((0, 1.415, .205, .006), (.118, 1.432, .190, .007), (-.118, 1.436, .190, .008), (.212, 1.452, .170, .009), (-.212, 1.450, .170, .008), (.058, 1.490, .190, .016), (-.060, 1.486, .190, .017), (.165, 1.500, .180, .018), (-.168, 1.502, .180, .016), (.250, 1.508, .150, .017), (-.250, 1.510, .150, .018), (.004, 1.556, .170, .026), (.104, 1.560, .165, .027), (-.108, 1.558, .165, .028), (.200, 1.560, .155, .027), (-.200, 1.560, .155, .026), (.052, 1.590, .115, .036), (-.056, 1.590, .115, .037), (.146, 1.592, .115, .037), (-.146, 1.594, .115, .036)): behind(x0+J(.008), y0, size*(1+J(.05)), off, x0*165+J(6), .10+J(.04), shape=HOLLY, **green())
# ---- a few that have turned already, and berries
for d, at, size, hue in ((66, .055, .100, GOLD), (90, .110, .088, GOLD), (50, .085, .082, FIRE), (118, .060, .092, FIRE), (-60, .080, .100, GOLD), (-92, .050, .084, FIRE), (-112, .105, .088, GOLD), (-48, .120, .078, FIRE)): shoulder(d, at, size, .050, 34+J(6), 1.15, J(30), 10, shape=MAPLE, hues=hue, dense=900)
for x0, y0, size, sl, hue in ((-.120, 1.475, .100, -25, GOLD), (.030, 1.425, .100, 12, FIRE), (.160, 1.445, .092, 30, GOLD), (-.055, 1.535, .088, -30, FIRE), (.095, 1.550, .095, 5, GOLD), (-.215, 1.545, .090, -40, FIRE)): behind(x0, y0, size, .046, sl, .16, shape=MAPLE, hues=hue, dense=900)
for sg in (1, -1):
    for at, d, size, hue, sh in (((.062, 1.880, .085), (.10, .75, .70), .078, DEEP, HOLLY), ((.098, 1.862, .080), (.80, .10, .75), .070, DEEP, HOLLY), ((.050, 1.888, -.020), (-.15, .70, -.75), .080, DEEP, HOLLY), ((.082, 1.872, -.050), (.45, .45, -.85), .085, DEEP, HOLLY), ((.100, 1.880, .045), (.55, .85, .10), .062, GOLD if sg > 0 else FIRE, MAPLE)): d = unit(v3(sg*d[0], d[1], d[2])); lv.leaf(v3(sg*at[0], at[1], at[2]), d, unit(v3(sg*.25, .85, .15)-d*(v3(sg*.25, .85, .15)@d)), size*rng.uniform(.92, 1.08), 34, 1.1, 0., ('head', 0), shape=sh, hues=hue, dense=1100)
lf = lv.part(texel=.80); F.parts.append(lf)
# ---- moss under his hair, where the torc lies on the neck; roots that hang from the belt over the kilt; a ring that holds the medallion
near_ = lambda P: (np.linalg.norm((P-ring[rt_.query(P)[1]]*v3(.70, 1, .70)-v3(0, .012, -.006))/v3(1, .85, 1), axis=1)-.034-.007*noise(P, 40, 2)-.004*noise(P, 90, 3))*.8; V, T = sculpt(lambda P: np.maximum(near_(P), P[:, 2]+.030), (-.17, 1.50, -.20), (.17, 1.68, .0), .006); mo = part('moss', V, T, 220, .8); F.parts.append(skinned(mo, mix_(col_(.085, .130, .045), col_(.250, .330, .110), np.clip(.4+.6*noise(V, 90, 6), 0, 1)[:, None])))
ways = [([(10, 1.030, .010), (21, 1.000, .042), (34, .957, .056), (52, .924, .056), (71, .905, .056), (86, .915, .054)], [.0120, .0120, .0105, .0085, .0060, .0030]), ([(26, .982, .052), (28, .940, .056), (24, .895, .056), (17, .860, .056), (12, .862, .056)], [.0095, .0085, .0070, .0052, .0028]), ([(45, .936, .056), (48, .905, .056), (45, .878, .055)], [.0070, .0052, .0026]), ([(5, .985, .010), (9, .948, .046), (12, .918, .064), (10, .892, .067), (14, .870, .066)], [.0088, .0084, .0070, .0054, .0028])]          # angle in degrees, height, how far above the leaves
root_ = [q for sg in (1, -1) for w_, r_ in ways for q in curve(onkilt(np.radians([sg*a_*(1 if sg > 0 else 1.07) for a_, *_ in w_]), np.array([y_-(0 if sg > 0 else .008) for _, y_, _ in w_]), np.array([o_ for *_, o_ in w_])), r_, 8)]; V, T = sculpt(lambda P: rods(P, root_, .006)+.0010*np.sin(P[:, 0]*420+P[:, 1]*260), (-.32, .82, -.10), (.32, 1.10, .24), .0036); rt = part('roots', V, T, 520, .9); k = .5+.5*noise(V*v3(.5, 1, .5), 90, 4); F.parts.append(skinned(rt, mix_(col_(.170, .098, .062), col_(.400, .255, .165), k[:, None]), .8))
import trimesh; ico = trimesh.creation.icosphere(subdivisions=1); BV, BF, BT = [], [], []
def berries(c0, n, r, tag, out=(0, 1, 0)):
    o = unit(v3(*out)); s_ = unit(np.cross(o, v3(.3, .2, 1))); u_ = np.cross(o, s_)
    for i in range(n): a = i*2.4+c0[0]*9; BV.append(ico.vertices*r*(1-.07*i)+v3(*c0)+(s_*math.cos(a)+u_*math.sin(a))*r*1.05+o*r*.25*(i % 2)); BF.append(ico.faces+42*len(BF)); BT.append(tag)
for sg, d, at in ((1, 72, .075), (1, 104, .040), (-1, 54, .045), (-1, 84, .095)): P, T, N = over(sg*d); i = int(at/.01); berries(P[i]+N[i]*.075, 3, .0165, ('side', float(P[i][0])), N[i])
berries((.075, 1.515, -.255), 3, .0165, ('back', .075), (0, .3, -1)); [berries((sg*.074, 1.868, .100), 2, .0125, ('head', 0), (sg*.5, .4, 1)) for sg in (1, -1)]
# ================================================================ the staff: three roots twisted into one. At the top they part like antlers and hold a seed that glows
gp = F.at(g, 'hand_r'); say('grip', gp.round(3)); RZ = lambda z: np.interp(z, [-.66, -.56, -.13, .13, .30, .55, .66], [.0165, .0190, .0170, .0170, .0205, .0245, .0190])
def bent(z): k = step(np.abs(z), .10, .28); return k*(.0050*np.sin(z*7.3+.6)+.0022*np.sin(z*17.)), k*(.0045*np.sin(z*6.1+2.)+.0020*np.sin(z*14.+1.))
CROWN = []
for sg, s_ in ((1, 1.), (-1, .95)):
    c_ = lambda p: [(sg*x_*(1 if sg > 0 else 1.05), y_*sg, .60+(z_-.60)*s_) for x_, y_, z_ in p]
    CROWN += curve(c_([(0, 0, .575), (.034, .006, .660), (.074, .004, .740), (.094, -.004, .835), (.084, -.006, .935), (.052, 0, 1.030)]), [.0190, .0170, .0150, .0125, .0092, .0034], 11)+curve(c_([(.091, -.002, .800), (.122, .006, .838), (.144, .006, .905)]), [.0098, .0074, .0028], 5)+curve(c_([(.090, -.005, .888), (.114, -.010, .930), (.122, -.010, .988)]), [.0080, .0060, .0024], 5)+curve(c_([(.054, .006, .700), (.043, .020, .752), (.036, .024, .805)]), [.0085, .0064, .0026], 5)
CROWN += curve([(0, -.004, .595), (.004, -.036, .690), (.006, -.046, .790), (.002, -.036, .885)], [.0120, .0100, .0074, .0028], 7)+curve([(0, .006, .605), (-.006, .034, .690), (-.008, .043, .760), (-.004, .035, .820)], [.0115, .0092, .0066, .0026], 7)
def shaft(P): x_, y_ = bent(P[:, 2]); a, b_ = P[:, 0]-x_, P[:, 1]-y_; d, c = strands(a, b_, RZ(P[:, 2]), P[:, 2]*8.5, 3); return np.maximum(np.maximum(d, P[:, 2]-.65), -.650-P[:, 2]), c, np.hypot(a, b_)
def metal(P, r):
    """a cap at the foot, a ring above the hand and one under the fork"""
    z = P[:, 2]; q = np.stack([r-.0215+.004*step(z, -.625, -.665), np.abs(z+.625)-.040]); d = np.linalg.norm(np.maximum(q+.004, 0), axis=0)+np.minimum((q+.004).max(0), 0)-.004
    for z0, w in ((-.580, .0062), (.170, .0055), (.186, .0055), (.545, .0062)): d = np.minimum(d, np.hypot(r-RZ(z)*1.02, z-z0)-w)
    return d
mossy_ = lambda P: step(noise(P, 30, 8)+.5*noise(P, 75, 9), .02, .42)*step(P[:, 2], .40, .58)*step(P[:, 2], .82, .70)*(P[:, 2] > .35)
def staff(P): d, c, r = shaft(P); w = melt(d, rods(P, CROWN, .012), .016)-.0010*noise(P*v3(1, 1, .3), 170, 3)-.0050*mossy_(P); return np.minimum(w, metal(P, r))*.8
V, T = sculpt(staff, (-.17, -.07, -.68), (.17, .07, 1.05), .0030); st = part('staff', V, T, 1500, 1.2, .8); d, c, r = shaft(V); gold_ = metal(V, r) < .0012; low_ = 1-step(V[:, 2], .60, .68); n_ = .5+.5*noise(V*v3(1, 1, .16), 150, 4); mo_ = mossy_(V)*(1-gold_)
wood_ = mix_(col_(.120, .072, .046), col_(.430, .290, .175), np.clip(.15+.55*n_+.30*(c*low_+(1-low_)*.7), 0, 1)[:, None]); wood_ = mix_(wood_, col_(.830, .720, .500), (step(V[:, 2], .900, 1.030)*.9)[:, None]+.55*(step(np.abs(V[:, 0]), .118, .146))[:, None]*(step(V[:, 2], .60, .70))[:, None]); cr_ = step(c, .34, .10)*low_*step(V[:, 2], .20, .34)*(1-gold_)*(1-mo_); wood_ = mix_(wood_, col_(.300, .900, .260), (cr_*.85)[:, None]); wood_ = mix_(wood_, mix_(col_(.090, .150, .045), col_(.330, .430, .130), np.clip(.5+.6*noise(V, 120, 6), 0, 1)[:, None]), mo_[:, None]); wood_[gold_] = col_(.900, .650, .230)
F.parts.append(skinned(st, wood_, np.where(gold_, .30, .85), gold_*1.)); st.P = st.S+gp; st.glow = (cr_*(.35+.35*noise(V, 22, 5))).clip(0, 1); say('staff', V.min(0).round(3), V.max(0).round(3))
sd = trimesh.creation.icosphere(subdivisions=3); q = sd.vertices; k = np.abs(np.cos(np.arctan2(q[:, 1], q[:, 0])*3+q[:, 2]*1.4)); V = v3(0, 0, .838)+q*v3(.0385, .0345, .0540)*(1-.10*step(q[:, 2], .3, 1.)[:, None]*v3(1, 1, -.9))*(.955+.045*step(k, .05, .45))[:, None]; se = part('seed', V, sd.faces, 220, 1.3, 1.); F.parts.append(skinned(se, mix_(mix_(col_(.780, .230, .020), col_(1., .700, .160), step(q[:, 2], -.9, .7)[:, None]), col_(.420, .110, .015), step(k, .30, .04)[:, None]), .3)); se.P = se.S+gp; se.glow = .30+.60*step(k, .10, .50)
ls = Leaves(rng)
for az, z0, size, el, hue, sh in ((14, .592, .092, 28, DEEP, HOLLY), (74, .600, .084, 38, AUTUMN, HOLLY), (128, .590, .092, 30, DEEP, HOLLY), (188, .600, .088, 34, DEEP, HOLLY), (246, .592, .086, 40, TURN, HOLLY), (306, .602, .090, 30, DEEP, HOLLY), (48, .560, .066, 55, FIRE, MAPLE), (222, .558, .068, 52, GOLD, MAPLE)): a = math.radians(az); o = v3(math.cos(a), math.sin(a), 0); e = math.radians(el); ls.leaf(o*.019+v3(0, 0, z0), o*math.cos(e)-v3(0, 0, math.sin(e)), o*math.sin(e)+v3(0, 0, math.cos(e)), size, 46, 1.12, .3 if hue is TURN else 0., None, shape=sh, hues=hue, dense=900)
sp = ls.part('sprigs', .75); sp.P = sp.S+gp; F.parts.append(sp)
berries(gp+v3(.030, .022, .612), 3, .0125, ('staff', 0), (.6, .7, .3)); berries(gp+v3(-.032, -.018, .606), 2, .0125, ('staff', 0), (-.7, -.6, .3))
V, T = np.concatenate(BV), np.concatenate(BF); be = part('berries', V, T, 30*len(BV), 1.1, 1.); q = unit(V-np.repeat(np.array([v.mean(0) for v in BV]), 42, 0)); c = mix_(col_(.40, .012, .018), col_(.88, .075, .045), step(q@unit(v3(-.3, .8, .5)), -.6, .8)[:, None]); be.tint = np.c_[c, np.ones(len(c))].astype(np.float32); be.col = c; F.parts.append(be); stop('leaves'); stop('staff')
# ================================================================ shares: who moves with whom
names_ = lambda: [*BONES, *[q[0] for q in F.bones]]; F.bone('scalp', 'Head', F.D['Head']); F.bone('nape', 'spine_03', F.D['neck_01']); F.bone('weapon', 'hand_r', gp)
belt_ = lambda y: (lambda k: (1-k)*of('pelvis')+k*(.65*of('pelvis')+.35*of('spine_01')))(step(np.asarray(y, float), .97, 1.03)[:, None])
x, y, z = b.S.T; ax = np.abs(x); X, Y, Z = b.P.T; follow(b, step(y, .99, 1.03)*step(y, 1.20, 1.14)*(ax < .32), belt_(np.full(len(y), 1.1))); follow(b, b.soften((np.hypot(ax/.052, (y-1.395)/.062) < 1.25) & (z > .11), 3), of('spine_03'))
follow(b, step(ax, .500, .548)*step(ax, .785, .735)*(y > 1.2), both(x, 'lowerarm')); follow(b, step(y, .590, .530)*step(y, .30, .36)*(ax < .42), both(x, 'calf')); ownleg(b, (y < .90) & (ax < .45), x)
AX = np.abs(X); arm = step(AX, .185, .330)[:, None]; col = .50*step(AX, .05, .20)[:, None]*(1-arm); follow(b, step(Y, 1.36, 1.45)*step(AX, .385, .335), arm*both(X, 'upperarm')+col*both(X, 'clavicle')+(1-arm-col)*of('spine_03')); ease(b, step(Y, 1.33, 1.42)*step(AX, .40, .34), QU(120))          # between neck and shoulder collarbone and chest carry the skin. With a share of the upper arm it would be levered up beside the neck as soon as the arm goes down
hp.W = goodW[cKDTree(goodS).query(hp.S, k=60)[1]].mean(1).astype(np.float32); hp.W = hp.W/hp.W.sum(1, keepdims=True); follow(hp, step(hp.P[:, 1], 1.00, 1.05), belt_(np.full(len(hp.P), 1.1))); ownleg(hp, hp.P[:, 1] < .88, hp.P[:, 0]); ease(hp, np.ones(len(hp.P)), 40)
# ---- the mantle hangs from his shoulders on four runs of three links
YM = np.array([1.42, 1.10, .75, .30]); hy = np.arange(.52, 1.48, .04); half = np.array([np.percentile(np.abs(cp.P[np.abs(cp.P[:, 1]-q) < .025, 0]), 98) for q in hy]); wide_ = lambda y: np.interp(y, hy, gaussian_filter1d(half, 1.5, mode='nearest')); US = np.array([-.75, -.25, .25, .75])
def spot(u, y0): xx = u*wide_(y0); i = np.argsort(np.hypot(cp.P[:, 0]-xx, (cp.P[:, 1]-y0)*1.4))[:40]; return v3(xx, y0, cp.P[i, 2].mean())
mruns = [F.chain('clk'+'abcd'[i], [spot(u, q) for q in YM], 'spine_03', stiff=.30, drag=.26, grav=2.0, rad=.15) for i, u in enumerate(US)]; onm = lambda n: np.stack([np.interp(n, US, e) for e in np.eye(4)], -1)
cp.W = np.tile(of('spine_03'), (len(cp.P), 1)).astype(np.float32); swing(F, cp, onm(cp.P[:, 0]/wide_(cp.P[:, 1])).astype(np.float32), mruns)
# ---- the kilt on six: two in front that lie over his thighs, two at the sides, two behind
AK = np.radians([-150, -92, -28, 28, 92, 150]); YK = (1.00, .80, .60, .44); kruns = [F.chain('klt'+'abcdef'[i], onkilt(np.full(4, a_), np.array(YK), .012)[[0, 1, 2, 3] if i not in (0, 5) else [0, 1, 3]].tolist(), 'pelvis', **(dict(stiff=.42, drag=.12, grav=1., rad=.060, kind=4) if i in (2, 3) else dict(stiff=.60, drag=.13, grav=.9, rad=.045))) for i, a_ in enumerate(AK)]
def onk(az): az = (np.asarray(az, float)+np.pi) % (2*np.pi)-np.pi; q = np.r_[AK[-1]-2*np.pi, AK, AK[0]+2*np.pi]; e = np.eye(6)[[5, 0, 1, 2, 3, 4, 5, 0]]; return np.stack([np.interp(az, q, e[:, i]) for i in range(6)], -1)
# ---- every leaf is stiff and goes with what it grows on
def shoulder_(x): a_ = abs(x); arm = .74*step(np.array([a_]), .165, .365)[0]; col = .45*step(np.array([a_]), .06, .21)[0]*(1-arm); sd = 'l' if x > 0 else 'r'; return arm*of('upperarm_'+sd)+col*of('clavicle_'+sd)+(1-arm-col)*of('spine_03')
def hold(tags, sizes, V):
    """shares, and how much the runs of the kilt and of the mantle carry, for things that come in stiff pieces"""
    W, sk, sm = [], [], []; o = 0
    for tag, n in zip(tags, sizes):
        kind, q = tag[:2]; v = V[o:o+n]; o += n; e = np.zeros((n, 6)); c = np.zeros((n, 4)); w = np.tile(of('spine_03'), (n, 1))
        if kind == 'kilt': w = belt_(v[:, 1]); e[:] = onk(q)
        elif kind == 'belt': w = belt_(np.full(n, 1.1))
        elif kind == 'side': w = np.tile(shoulder_(q), (n, 1))
        elif kind == 'back': w = np.tile(shoulder_(q*.8), (n, 1)); c[:] = onm(q/wide_(1.30))
        elif kind == 'head': w = np.tile(of('Head'), (n, 1))
        W.append(w); sk.append(e); sm.append(c)
    return np.concatenate(W).astype(np.float32), np.concatenate(sk).astype(np.float32), np.concatenate(sm).astype(np.float32)
for p, tags, sizes in ((lf, [q for _, q in lv.tags], [len(v) for v in lv.V]), (be, BT, [42]*len(BT))): p.W, sk, sm = hold(tags, sizes, p.P); swing(F, p, sk, kruns); swing(F, p, sm, mruns)
m = np.repeat([q[0] == 'staff' for q in BT], 42); F.rigid(be, m, 'weapon'); rt.W = belt_(rt.P[:, 1]).astype(np.float32); swing(F, rt, onk(np.arctan2(rt.P[:, 0], rt.P[:, 2]-ZC)).astype(np.float32), kruns)
# ---- all that is his head leaves the picture when the player looks through his eyes
def scalp(p, q, n=None):
    """q: how much of each point goes with the head. The rest stays on the chest"""
    w = np.zeros((len(p.P), len(names_())), np.float32); w[:, names_().index('scalp')] = q; w[:, names_().index('nape')] = 1-q; p.W = w
hair = F.chain('mane', [(0, 1.735, -.115), (0, 1.655, -.150), (0, 1.565, -.170)], 'Head', stiff=.6, drag=.3, grav=.6, rad=.07, kind=2); h, sa, v = hd.hsv(); hx, hy_, hz = hd.P.T; hairy = np.clip(hd.soften((h > .17) & (h < .46) & (sa > .3), 4)*1.6-.2, 0, 1); q = step(hy_, 1.525, 1.640); scalp(hd, np.maximum(q, hairy)); swing(F, hd, (hairy*step(hz, -.015, -.080)*step(hy_, 1.76, 1.70))[:, None].astype(np.float32), [hair])
scalp(nc, step(nc.P[:, 1], 1.525, 1.640)); scalp(mo, np.zeros(len(mo.P))); tq.W = np.tile(of('spine_03'), (len(tq.P), 1)).astype(np.float32); an.W = np.tile(of('Head'), (len(an.P), 1)).astype(np.float32); st.bone = se.bone = sp.bone = 'weapon'
# ================================================================ paint: grain along his limbs, and light that runs in thin veins through the bark
from scipy.spatial import cKDTree as KD
BN = b.normals(b.P, 3); bt = KD(b.P); VP, VW = [], []
def vein(pts, w0, w1, out):
    """a furrow with light in it along the surface of his body, past the points given. out: which way it faces there"""
    q = np.array(pts, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; n = max(4, int(t[-1]/.0025)); u = np.linspace(0, t[-1], n); p = np.stack([np.interp(u, t, q[:, i]) for i in range(3)], 1); r = np.random.default_rng(len(VP)*7+3); p += gaussian_filter1d(r.normal(size=p.shape), 6, axis=0)*.013; o = v3(*out)
    ix = np.nonzero(BN@o > .15)[0]; tr = KD(b.P[ix]); p = b.P[ix][tr.query(p, k=6)[1]].mean(1); p = gaussian_filter1d(p, 2.5, axis=0, mode='nearest'); VP.append(p); VW.append(np.linspace(w0, w1, n)*(.86+.14*np.sin(u*46+len(VP))))
for sg in (1, -1):
    f_ = lambda *p: [(sg*x_, y_+(.006 if sg < 0 else 0), z_) for x_, y_, z_ in p]
    vein(f_((.050, 1.406, .13), (.085, 1.424, .12), (.125, 1.438, .10), (.175, 1.440, .07)), 1., .8, (0, 0, 1)); vein(f_((.046, 1.368, .14), (.076, 1.342, .14), (.115, 1.318, .12), (.152, 1.322, .10), (.180, 1.350, .07)), 1., .35, (0, 0, 1)); vein(f_((.115, 1.318, .12), (.128, 1.282, .10), (.118, 1.240, .10), (.130, 1.200, .08)), .75, .2, (0, 0, 1)); vein(f_((.012, 1.292, .13), (.040, 1.268, .13), (.060, 1.232, .12), (.054, 1.190, .11)), .8, .2, (0, 0, 1))
    vein(f_((.215, 1.462, .02), (.275, 1.452, .01), (.335, 1.430, .00), (.395, 1.424, .00), (.470, 1.405, -.01)), .8, .7, (0, .3, 1)); vein(f_((.335, 1.430, .0), (.372, 1.398, .0), (.420, 1.380, .0)), .7, .2, (0, 0, 1)); vein(f_((.250, 1.52, -.05), (.320, 1.50, -.05), (.390, 1.47, -.05), (.465, 1.45, -.05)), .6, .5, (0, 1, .1)); vein(f_((.320, 1.50, -.05), (.360, 1.49, -.085), (.410, 1.46, -.095)), .5, .2, (0, 1, -.5))
    vein(f_((.655, 1.45, -.055), (.695, 1.45, -.045), (.735, 1.45, -.055), (.770, 1.45, -.050)), .8, .8, (0, 1, .1)); vein(f_((.695, 1.45, -.045), (.725, 1.44, -.020), (.760, 1.44, -.018)), .7, .5, (0, .6, .8)); vein(f_((.818, 1.45, -.050), (.850, 1.45, -.045), (.882, 1.45, -.030)), .9, .3, (0, 1, 0)); vein(f_((.835, 1.45, -.048), (.862, 1.45, -.068), (.888, 1.45, -.072)), .7, .25, (0, 1, 0))
    vein(f_((.196, .400, .02), (.203, .345, .02), (.212, .290, .0), (.216, .240, .0)), .9, .5, (0, 0, 1)); vein(f_((.203, .345, .02), (.226, .312, .0), (.234, .262, -.01)), .7, .2, (.4, 0, 1)); vein(f_((.196, .400, .02), (.176, .365, .01), (.180, .318, .0)), .7, .2, (-.3, 0, 1))
vein([(.004, 1.328, .14), (.012, 1.292, .14), (.004, 1.245, .13), (.014, 1.200, .12), (.007, 1.168, .12)], 1., .35, (0, 0, 1)); VP, VW = np.concatenate(VP), np.concatenate(VW); vt = KD(VP); ib, ih, im = (F.parts.index(p) for p in (b, hp, cp)); say('veins', len(VP), 'points')
def light(c, q):
    P, gl = q['P'], q['gl']; k = np.nonzero((q['part'] == ib) | (q['part'] == ih))[0]; p = P[k]; ax = np.abs(p[:, 0]); lum = c[k]; hue = (lum.max(1)-lum.min(1))/np.maximum(lum.max(1), 1e-3); br = (lum[:, 0] > lum[:, 1]*1.12)*(lum[:, 1] > lum[:, 2]*1.02)*step(lum[:, 0], .80, .60)          # brown places only: not moss, not gold
    arm = step(ax, .20, .30)[:, None]; g = lambda f, s_: noise(p*(v3(.15, 1, 1)*arm+v3(1, .15, 1)*(1-arm)), f, s_); n1, n2 = g(105, 21), g(230, 22); crack = np.exp(-(n1/.10)**2)*step(g(38, 23), -.15, .25); c[k] = np.clip(c[k]*(1+br*(.13*n1+.09*n2-.30*crack))[:, None], 0, 1)
    d, j = vt.query(p, distance_upper_bound=.016, workers=-1); on = np.nonzero(np.isfinite(d) & (q['part'][k] == ib))[0]; d, w = d[on], VW[j[on]]; r = .0020+.0012*w; core = step(d, r+.0012, r-.0004)*w; halo = np.exp(-(d/.0085)**2)*w; edge = np.exp(-((d-r-.0032)/.0026)**2)*w; m = k[on]
    c[m] = np.clip((c[m]*(1-.50*edge)[:, None])*(1-.45*halo[:, None])+col_(.200, .560, .110)*.45*halo[:, None], 0, 1)*(1-core[:, None])+col_(.560, 1., .340)*core[:, None]; gl[m, 0] = np.maximum(gl[m, 0], core*.85); return c
def levels(rec, groups):
    """Many small leaves on one large body: cut down together the leaves would go first, and from a dozen metres he would stand there bare; and the mantle would become so stiff that his back comes through. So each group is cut on its own.
    groups: (names of the parts, triangles in the middle level, triangles in the far level); the group without names is everything else"""
    from far import cut, torn, relay, lost, tri
    V, N, U = (np.asarray(rec[k], np.float32) for k in 'VNU'); f0 = tri(rec['lods'][0]); who = rec['who'][f0[:, 0]]; left = np.ones(len(f0), bool); A = np.concatenate([N*.5, U*2.], 1).astype(np.float32); mid, away = [], []
    for names, m_, a_ in sorted(groups, key=lambda g: not g[0]): m = left & (np.isin(who, [rec['parts'].index(n) for n in names]) if names else True); left &= ~m; q = f0[m]; mid.append(figure.chainlods(V, N, U, q, (len(q), m_))[1]); away.append(cut(V, A, q.astype(np.uint32).ravel(), a_)); say('level of', names or 'all else', len(q), len(mid[-1])//3, len(away[-1])//3)
    rec['lods'][1], rec['lods'][2] = np.concatenate(mid).astype(np.uint32), np.concatenate(away).astype(np.uint32); relay(rec, torn(rec)[0], say); say('levels', [len(l)//3 for l in rec['lods']], 'lost', [round(lost(rec, l), 2) for l in (1, 2)], 'torn', round(torn(rec)[2], 3)); return rec
F.proof(pose='P'); cut_ = levels(F.finish(lods=(21000, 7600, 1900), light=light, meta=dict(weapon='staff', solid=1, eye=1.755, sink=(v3(0, 1.500, -.030)-F.D['neck_01']).round(4).tolist(), grip=gp.tolist(), tip=(gp+[0, 0, 1.03]).tolist())), ((('leaves', 'sprigs', 'berries'), 2000, 640), (('mantle',), 330, 110), ((), 5900, 1560)))
inside(cut_, dict(mantle=.75))
