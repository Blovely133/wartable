"""Claudia, the kindled heart: a bright fire sorceress with hair that turns to flame, a sunburst pin, a skirt of petals and a caged ball of living flame to throw."""
import sys, os, inspect, xatlas; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import figure
from figure import *
from scipy.sparse.linalg import splu
from scipy.ndimage import gaussian_filter, map_coordinates
F = Figure('claudia', 1.66, 'f'); b = F.body('body.glb', skull=.905, tris=10800); b.views(F.lib); b.weigh(); unitW = np.eye(len(BONES), dtype=np.float32)
# a large head on a short neck and a short spine: these joints sit lower than the usual proportions say. Hips and shoulders are measured on the bare leggings and sleeves, because petals and hair mislead the finder; `knuckle` keeps her hanging thumb from tilting the hand
F.fit(thigh=(.092, .906, .022), upperarm=(.142, 1.262, -.036), clavicle=(F.R['clavicle'][0], 1.275, F.R['clavicle'][2]), spine_01=(0, .997, -.014), spine_02=(0, 1.088, -.002), spine_03=(0, 1.195, -.002), neck_01=(0, 1.325, -.018), Head=(0, 1.392, -.004), knuckle=(.70, 1.2495, -.060)); F.proof()
def match(p):
    """the sculpt's own paint is redder than the pictures. Fits it to them where both are seen, so the places no picture sees agree with the rest"""
    c, w = p.project(p.S, p.normals(p.S, 1), np.arange(len(p.S))); ok = w > .45; full = lambda q: np.c_[q, q**2, np.ones(len(q))]; A = full(p.col[ok].astype(float)); keep = np.vstack([np.eye(3), np.zeros((4, 3))]); X = keep+np.linalg.solve(A.T@A/len(A)+np.eye(7)*2e-3, A.T@(c[ok]-A@keep)/len(A)); say(p.name, 'paint off by', round(float(np.abs(p.col[ok]-c[ok]).mean()), 3), 'then', round(float(np.abs(np.clip(A@X, 0, 1)-c[ok]).mean()), 3)); q = p.base.reshape(-1, 3); q[:] = np.concatenate([np.clip(full(q[i:i+500000])@X, 0, 1).astype(np.float32) for i in range(0, len(q), 500000)]); p.col = np.clip(full(p.col)@X, 0, 1); p.vgain = np.ones(3)
# ---- hands. Her fingers are webbed a long way up and the little one is short, so fist() sees only their ends: it turns the thumbs, and the fingers are closed here, each from its own knuckle
def close(sd, curl, thumb, bend, bounds):
    sg = 1 if sd == 'l' else -1; F.fist(sd, curl=(0, 0, 0), thumb=thumb, bend=bend); u = b.S[:, 0]*sg; y, z = b.S[:, 1], b.S[:, 2]
    for z1, z0, k, tip, f in zip((.02,)+bounds, bounds+(-.2,), (.678, .676, .674, .664), (.756, .760, .753, .722), (1., 1., 1., .86)):
        ix = np.nonzero((z > z0) & (z <= z1) & (u > k-.02) & ~((z > -.018) & (y < 1.232)))[0]; q = (u[ix]-k)/(tip-k); V = b.curl[ix]
        for n, at, lo, hi in ((2, .75, .68, .82), (1, .44, .35, .53), (0, 0, -.17, .17)): V = spin(V, v3(sg*(k+at*(tip-k)), 1.249, 0), v3(0, 0, 1), -sg*np.radians(curl[n]*f)*step(q, lo, hi))
        b.curl[ix] = V
close('r', (66, 96, 58), (-.71, -.57, -.41), 6, (-.046, -.0755, -.107)); close('l', (20, 30, 20), (-.62, -.25, .75), 10, (-.0435, -.0725, -.101)); g = v3(-.6734, 1.2285, -.066)
# ---- what is what on the sculpt
h, sa, v = b.hsv(); x, y, z = b.S.T; ax = np.abs(x); red = (sa > .62) & (b.met < .72) & ((h < .16) | (h > .95))
hair = b.grow((y > 1.56) & red & (z < .05), red & (y > 1.255) & ~((ax < .075) & (z > .02) & (y < 1.36))); collar = (np.hypot(x, z-.005) < .068) & (y > 1.27) & (y < 1.352) & ~hair
def grown(p, m, n): return m if n < 1 else grown(p, m | (p.links()@m.astype(np.float32) > 0), n-1)
hair |= grown(b, hair & (y < 1.36) & (ax > .085), 4) & (ax > .085) & (y > 1.25) & ~collar
petal = b.grow((v > .4) & (y < .80) & (y > .54) & (ax < .33), (v > .34) & (y < .945) & (y > .5) & (ax < .33)); disc = (z < -.085) & (y > .885) & (((x/.056)**2+((y-.970)/.058)**2 < 1) | (((ax-.107)/.054)**2+((y-.95)/.062)**2 < 1))
chest = np.interp(y, [1.156, 1.173, 1.19, 1.207, 1.215, 1.224, 1.232, 1.241, 1.249, 1.258, 1.266, 1.275, 1.284, 1.292], [.158, .168, .175, .174, .171, .1635, .1525, .140, .125, .114, .103, .097, .072, .068]); beak = (ax < .054) & (y > 1.150) & (y < 1.290) & (z > chest+np.where(y > 1.262, .014, .006))          # the sculpt turned her flat brooch into a beak
match(b); b.imp = np.c_[np.stack(list(b.vw.values()), 1), hair, beak, petal, disc, collar].astype(np.float32); seen = list(b.vw)          # carried along when points are thrown away
F.pose(); b.curl = None; F.proof(pose='P'); x, y, z = b.S.T; low = 1-step(y, .785, .845); I = IDX; mid = .62*(1-step(np.abs(x), .0, .055))*step(y, .74, .80)*(1-step(y, .86, .92))          # below the crotch her legs are two separate things; at the crotch the hips hold on longer
for n in ('thigh', 'calf', 'foot', 'ball'): l, r = I[n+'_l'], I[n+'_r']; t = b.W[:, l]+b.W[:, r]; q = b.W[:, l]*(1-low)+t*(x > 0)*low; b.W[:, I['pelvis']] += t*mid; b.W[:, l], b.W[:, r] = q*(1-mid), (t-q)*(1-mid)
# ---- the finely sculpted head, with all of its own hair. It sits inside her old collar, joined under the jaw where the chin hides it
b.W[collar] = unitW[IDX['spine_03']]; lock = lambda p: (p.hsv()[1] > .58) & (p.met > .30) & (p.met < .71)
hd = F.head('head.glb', cut=1., tris=7400, keep=lambda p: (p.P[:, 1] > 1.331) | lock(p)); match(hd); hd.mr[..., 2] = step(hd.mr[..., 2], .66, .76); hd.W = np.tile(unitW[IDX['Head']], (len(hd.P), 1))
b.drop((b.imp[:, 4] > .5) | (b.imp[:, 5] > .5)); lab, c = b.pieces(); b.drop(c[lab] < 800); b.mr[..., 2] = step(b.mr[..., 2], .60, .92); b.tint = np.zeros((len(b.S), 4), np.float32)
def mend(p, inside, paint=None, rings=6, rounds=90):
    """stretches a smooth skin over every open edge whose middle lies `inside`. paint: its colour; without one it shows what the front picture has there"""
    e = np.concatenate([p.F[:, [0, 1]], p.F[:, [1, 2]], p.F[:, [2, 0]]]); _, inv, n = np.unique(np.sort(e, 1), axis=0, return_inverse=True, return_counts=True); rim = e[n[inv.ravel()] == 1]; _, lab = connected_components(sparse.coo_matrix((np.ones(len(rim)), (rim[:, 0], rim[:, 1])), (len(p.S),)*2), directed=False); lab = lab[rim[:, 0]]
    for i in np.unique(lab):
        r = rim[lab == i]; w = np.unique(r); o, k = len(p.S), len(w)
        if k < 3 or not inside(p.S[w].mean(0)): continue
        q = np.searchsorted(w, r); t = np.repeat(np.arange(1, rings)/rings, k)[:, None]; at = lambda j, c: w[c] if j == 0 else o+(j-1)*k+c; uv = p.C[np.nonzero((p.F == w[0]).any(1))[0][0], 0]
        for nm in ('S', 'P', 'col', 'rou', 'met', 'W', 'imp', 'tint'): a = getattr(p, nm); a2 = a.reshape(len(a), -1); m = a2[w].mean(0)[None]; setattr(p, nm, np.concatenate([a2, np.tile(a2[w], (rings-1, 1))*(1-t)+m*t, m]).astype(a.dtype).reshape((-1,)+a.shape[1:]))
        new = [np.stack([at(j, q[:, 1]), at(j, q[:, 0]), at(j+1, q[:, 0])], 1) for j in range(rings-1)]+[np.stack([at(j, q[:, 1]), at(j+1, q[:, 0]), at(j+1, q[:, 1])], 1) for j in range(rings-1)]+[np.stack([at(rings-1, q[:, 1]), at(rings-1, q[:, 0]), np.full(len(q), len(p.S)-1)], 1)]; new = np.concatenate(new); p.F = np.concatenate([p.F, new]); p.C = np.concatenate([p.C, np.tile(uv, (len(new), 3, 1))]); p._A = None
        A = p.links()[o:]; d = np.asarray(A.sum(1)).ravel()[:, None]
        for _ in range(rounds): p.S[o:] = A@p.S/d; p.P[o:] = A@p.P/d
        p.tint[o:] = 0 if paint is None else (*paint, 1); p.imp[o:, :4] = 0 if paint is not None else (1, 0, 0, 0); say('mended', k, 'edges at', p.S[o:].mean(0).round(2))
def fair(p, m, rings):
    """bends a mended place so that it carries on the curve of what lies round it"""
    u = grown(p, m, rings); A = p.links().astype(float); L = (sparse.identity(len(m))-sparse.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(), 1))@A).tocsr()[np.nonzero(grown(p, u, 1))[0]].tocsc(); i, k = np.nonzero(u)[0], np.nonzero(grown(p, u, 2) & ~u)[0]; Lu, Lk = L[:, i], L[:, k]; sol = splu((Lu.T@Lu+1e-9*sparse.identity(len(i))).tocsc())
    for V in (p.S, p.P): V[i] = sol.solve(-(Lu.T@(Lk@V[k])))
def repaint(p, what, rings=4):
    """colours a place with what lies round it. what: picks the points, given the colours they show now"""
    c, w = p.project(p.S, p.normals(p.S, 1), np.arange(len(p.S))); k = (w/(w+.06)*p.believe)[:, None]; t = (p.col*(1-k)+c*k).astype(float); m = what(t); u = grown(p, m, rings); A = p.links().astype(float); L = (sparse.diags(np.asarray(A.sum(1)).ravel()+1e-9)-A).tocsr(); i, o = np.nonzero(u)[0], np.nonzero(grown(p, u, 1) & ~u)[0]; p.tint[i, :3] = splu(L[i][:, i].tocsc()).solve(-(L[i][:, o]@t[o])); p.tint[:, 3] = np.maximum(p.tint[:, 3], np.where(u, np.maximum(m, step(p.soften(m, 2*rings), .02, .45)), 0))
mend(b, lambda c: abs(c[0]) < .06 and 1.13 < c[1] < 1.30 and c[2] > .05); n0 = len(b.S); mend(b, lambda c: not (abs(c[0]) < .03 and c[1] > 1.34), paint=(.90, .83, .72)); fair(b, np.arange(len(b.S)) >= n0, 5)
x, y, z = b.S.T; m = b.soften((np.abs(x) < .052) & (y > 1.155) & (y < 1.274) & (z > .06), 8)[:, None]; A = b.links(); d = np.maximum(np.asarray(A.sum(1)).ravel(), 1)[:, None]
for _ in range(60): b.S += .6*m*(A@b.S/d-b.S); b.P += .6*m*(A@b.P/d-b.P)          # irons the chest flat where the beak stood
n1 = step(y, 1.285, 1.325)[:, None]; n2 = step(y, 1.312, 1.350)[:, None]; k = b.imp[:, 8:9]; b.W = b.W*(1-k)+k*(unitW[IDX['spine_03']]*(1-n1)+n1*(unitW[IDX['neck_01']]*(1-n2)+unitW[IDX['Head']]*n2)); petal = b.imp[:, 6] > .5; disc = b.imp[:, 7] > .5; b.vw = dict(zip(seen, b.imp[:, :4].T.astype(np.float32))); b.imp = None
x, y, z = b.S.T; repaint(b, lambda t: (np.arange(len(b.S)) >= n0) | ((np.hypot(x, y-1.236) < .040) & (z > .06)) | ((np.abs(x) > .14) & (np.abs(x) < .212) & (y > 1.262) & (z > -.02) & (t[:, 0]-t[:, 2] > .40*t[:, 0]) & (t[:, 1]-t[:, 2] < .47*(t[:, 0]-t[:, 2]))), 5)          # sleeves where hair lay on them or coloured them; the brooch the picture has painted on her chest
# ---- her brooch: the crisp golden sunburst from the close-up, laid on the slope under her throat
br = F.add('brooch', 'head.glb', 460, texel=1.5, bone='spine_03'); q = br.S-v3(.020, -.367, .060); br.drop((np.hypot(q[:, 0], q[:, 1]) > .076) | (q[:, 2] < -.010) | (br.met < .60)); lab, c = br.pieces(); br.drop(c[lab] < c.max()*.2); br.mr[..., 2] = 1.; q = (br.S-v3(.020, -.367, .050))*.62; br.P = q@turn(v3(1, 0, 0), [math.radians(-44)])[0].T+v3(-.002, 1.249, .137); br.glow = .34*step(np.hypot(q[:, 0], q[:, 1]), .040, .012)
# ---- things that swing
polar = lambda a, *p, mid=0.: [(r*math.sin(math.radians(a)), h, mid+r*math.cos(math.radians(a))) for h, r in p]          # places in the direction a (degrees from straight ahead, + to her left): (height, distance from the middle), ...
def swing(part, share, runs, root=.35):
    """share: (points, runs), how much of each point every run carries. What is left over, and the top of each run, stays with the bones it had"""
    n = len(BONES)+len(F.bones); W0 = np.concatenate([part.W, np.zeros((len(part.W), n-part.W.shape[1]), np.float32)], 1); out = W0*(1-share.sum(1, keepdims=True))
    for c, w in zip(runs, share.T): part.W = W0.copy(); F.hang(part, w > 1e-4, [c], root=root); out += w[:, None]*part.W
    part.W = out.astype(np.float32)
# the skirt. Lower down its petals hang apart, and each has its own bones; up at the belt they are one piece and share them smoothly. The front ones ride on the thighs, so a raised knee lifts them
ix = np.nonzero(petal)[0]; A = b.links()[ix][:, ix].astype(float); q = b.S[ix]; b.P[ix] = q; way = np.degrees(np.arctan2(q[:, 0], q[:, 2])); mids = np.array([0, 52, -53, 95, -91, 119, -119, 180]); L = np.full(len(q), -1)
for top in (.828, .745):          # the back petals part lower down than the rest
    j = np.nonzero((q[:, 1] < top) & (L < 0))[0]; _, lab = connected_components(A[j][:, j], directed=False)
    for i in range(lab.max()+1):
        w = j[lab == i]
        if len(w) > 60 and (top < .8 or q[w, 1].min() > .66): L[w] = np.abs((math.degrees(math.atan2(q[w, 0].mean(), q[w, 2].mean()))-mids+180) % 360-180).argmin()
fx, fr = L >= 0, L < 0; T = np.zeros((len(q), 8)); T[np.nonzero(fx)[0], L[fx]] = 1; K = (sparse.diags(np.asarray(A.sum(1)).ravel()+1e-9)-A).tocsc(); T[fr] = splu(K[fr][:, fr].tocsc()).solve(-(K[fr][:, fx]@T[fx])); T = np.clip(T, 0, 1); T /= T.sum(1, keepdims=True)
def layers(v):
    """the same value for every layer of cloth at one height and direction. The lining lies 2 mm under the outside: with weights of its own it slips through in a pose and throws a jagged shadow"""
    a, u = (way+180)/3, (q[:, 1]-.50)/.005; n = np.c_[v, np.ones(len(q))]; m = np.zeros((100, 120, n.shape[1])); np.add.at(m, (np.clip(np.rint(u).astype(int), 0, 99), np.rint(a).astype(int) % 120), n); m = [gaussian_filter(m[..., i], 1.2, mode=('nearest', 'wrap')) for i in range(n.shape[1])]; return np.stack([map_coordinates(k/np.maximum(m[-1], 1e-6), [u, a], order=1, mode='grid-wrap') for k in m[:-1]], 1)
k = step(q[:, 1], .815, .86)[:, None]; T = T*(1-k)+layers(T)*k; T /= T.sum(1, keepdims=True); say('petals', [int((L == i).sum()) for i in range(8)], 'shared', int(fr.sum()))
t = (b.W[ix, IDX['thigh_l']]+b.W[ix, IDX['thigh_r']])*np.interp(np.abs(way), [0, 60, 100], [.7, .7, .4]); t = layers(t)[:, 0]; w = step(q[:, 0], -.03, .03); b.W[ix] = unitW[IDX['pelvis']]*(1-t[:, None])+unitW[IDX['thigh_l']]*(t*w)[:, None]+unitW[IDX['thigh_r']]*(t*(1-w))[:, None]; F.rigid(b, b.soften(disc, 2), 'pelvis')
cl = lambda n, a, pts, parent='pelvis', **k: F.chain(n, polar(a, *pts), parent, **{**dict(stiff=.58, drag=.10, grav=.9, rad=.02), **k}); h = step(way, -48, 48); sh = np.zeros((len(b.S), 9), np.float32); sh[ix] = np.stack([T[:, 0]*h, T[:, 0]*(1-h), *T[:, 1:].T], 1)*(1-b.soften(disc, 6)[ix])[:, None]
swing(b, sh, [cl('skFL', 16, ((.925, .155), (.81, .192), (.69, .202)), 'thigh_l', stiff=.48, grav=1.2), cl('skFR', -16, ((.925, .155), (.81, .192), (.69, .202)), 'thigh_r', stiff=.48, grav=1.2), cl('skLF', 52, ((.925, .158), (.81, .217), (.69, .260)), 'thigh_l'), cl('skRF', -54, ((.925, .160), (.81, .222), (.70, .264)), 'thigh_r'), cl('skLS', 95, ((.925, .160), (.79, .262)), rad=.01), cl('skRS', -91, ((.925, .165), (.80, .278)), rad=.01), cl('skLB', 119, ((.905, .146), (.80, .190), (.68, .240)), rad=.045), cl('skRB', -119, ((.905, .160), (.80, .192), (.68, .245)), rad=.045), cl('skB', 180, ((.905, .140), (.79, .163), (.675, .178), (.560, .172)), rad=.045)])
m = petal[b.F].sum(1); weld = (m > 0) & (m < 3) & (b.S[b.F][:, :, 1].mean(1) < .905); b.F, b.C = b.F[~weld], b.C[~weld]; b._A = None          # where a petal touched her leg the sculpt had welded them together
# the lining lay 2 mm under the outside. Unseen itself, it slipped in front wherever the skirt bends and threw jagged shadows. So it moves 1 cm further in, except at the rims, and the skirt is cut into triangles with an eye on the bones: many where one petal hands over to the next (`see`: which way the cloth bones of a point lie)
rd = unit(b.P*[1, 0, 1]); m = b.soften(step(-(b.normals(b.P)@v3(0, .4, 0)+(b.normals(b.P)*rd).sum(1)*.9), .10, .45)*petal, 10); b.P = b.P-rd*(.010*petal*np.clip(m*1.25-.25, 0, 1)*step(b.P[:, 1], .66, .80))[:, None]
see = sum(b.W[:, [len(BONES)+i]]*unit(q[2]*[1, 0, 1])[[0, 2]]*(1. if q[0][-1] == '0' else 1.5) for i, q in enumerate(F.bones) if q[0][:2] == 'sk'); plain = figure.reduce
figure.reduce = lambda V, N, f, tris: chainlods(V, N*2.333, see, f, (10**9, tris))[1].reshape(-1, 3).astype(int) if len(V) == len(see) else plain(V, N, f, tris)
# hair: what lies buried in her neck and shoulders goes. From the jaw down it swings from her head; her face, the core round the neck and the stiff outer flicks do not
gx = lambda q: tuple(np.clip(((q[:, i]+.4)/.005).astype(int), 0, 159) for i in (0, 2)); lid = np.zeros((160, 160), np.float32); m = b.P[:, 1] > 1.; np.maximum.at(lid, gx(b.P[m]), b.P[m, 1]); lid = cv2.morphologyEx(lid, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); hd.drop(hd.P[:, 1] < np.where(np.hypot(hd.P[:, 0], hd.P[:, 2]-.005) < .064, 1.352, np.minimum(lid[gx(hd.P)], 1.356))-.010); lab, c = hd.pieces(); hd.drop(c[lab] < 400); hd.vw = None          # what each point takes from the picture is worked out afresh, now that points are gone
x, y, z = hd.P.T; skin = hd.grow(~lock(hd) & (np.abs(x) < .05) & (z > .07) & (y > 1.37) & (y < 1.44), ~lock(hd) & (np.abs(x) < .118) & (z > -.02)); free = (1-step(y, 1.365, 1.435))*(1-hd.soften(skin, 14))*step(np.hypot(x, z), .040, .066)*(1-step(np.abs(x), .17, .27))
way = np.degrees(np.arctan2(x, z)) % 360; at = np.array([62, 136, 180, 224, 298]); w = []
for i, a in enumerate(at): d = (way-a+180) % 360-180; up, dn = (at[(i+1) % 5]-a) % 360, (a-at[i-1]) % 360; w.append(np.where(d > 0, 1-step(d/up, .06, .94), 1-step(-d/dn, .06, .94)))
hr = lambda n, a, *pts, **k: F.chain(n, polar(a, *pts), 'Head', **{**dict(stiff=.52, drag=.04, grav=1.6, rad=.004, kind=2), **k}); swing(hd, np.stack(w, 1).astype(np.float32)*free[:, None], [hr('flL', 63, (1.428, .149), (1.345, .149), (1.250, .135)), hr('bkL', 136, (1.430, .190), (1.350, .185), (1.268, .170)), hr('bkC', 180, (1.430, .172), (1.350, .165), (1.268, .140)), hr('bkR', -136, (1.430, .190), (1.350, .185), (1.268, .170)), hr('flR', -63, (1.428, .155), (1.345, .155), (1.250, .140))])
F.hang(hd, step(y, 1.735, 1.80)*step(x, -.17, -.12), [F.chain('top', [(-.050, 1.735, -.100), (-.040, 1.862, -.150)], 'Head', stiff=.62, drag=.04, grav=.15, rad=.01, kind=3)])
# ---- a soft, steady glow: where the hair turns to flame, and on the sunburst pin
h, sa, v = hd.hsv(); s = hd.S; flame = step(h, .040, .078)*step(sa, .62, .80)*step(v, .55, .85)*(hd.met < .71)*(((np.abs(s[:, 0]) > .10) & (s[:, 1] < -.10) & (s[:, 2] > -.02)) | ((s[:, 0] < -.16) & (s[:, 1] > .08))); pin = (hd.met > .71)*(s[:, 1] > .05)*step(np.linalg.norm(s-v3(-.165, .165, .17), axis=1), .13, .05); hd.glow = hd.soften(np.maximum(flame*.55, pin*.30), 3)
# ---- the flame in its golden cage. The sculpt is a flat lamp, hollow behind, with a stub of a handle: here both faces swell into a ball of fire, and the handle reaches through her fist
gp = F.at(g, 'hand_r'); F.bone('weapon', 'hand_r', gp)
if os.path.exists(f'{GEN}/weapons/w_claudia.glb'):
    w = F.add('fire', 'weapons/w_claudia.glb', 1500, texel=1.4, bone='weapon'); lab, c = w.pieces(); w.drop(c[lab] < c.max()*.05); w.views(f'{GEN}/weapons', prefix='w_claudia_'); x, y, z = w.S.T; r = np.hypot(x, y+.03); inner = w.grow((r < .08) & (z < .045), (r < .172) & (z < .047)); core = ((r < .19) & (z > 0) & (w.met < .40)) | inner; z = np.where(inner, -.112+.85*r**2, z+.050*np.clip(1-(r/.172)**2, 0, 1)*step(z, .035, .055)); t = (y+.448)/.128; up = step(y, -.33, -.20); k = .31; out = np.where(t < 1, -.108+.160*t, .052+(y+.32)*k); a = math.radians(40); side, face = v3(math.cos(a), math.sin(a), 0), v3(math.sin(a), -math.cos(a), 0)
    w.P = gp+x[:, None]*side*k*(1+.08*(1-up))[:, None]+z[:, None]*face*k*(1+.9*up)[:, None]+out[:, None]*v3(0, 0, 1); gold = step(w.met, .74, .88)*(1-inner); w.glow = w.soften(np.where(core, 1., np.where(y > .12, .85, np.where(y > -.29, .30, 0))*(1-gold)), 2); w.mr[..., 2] = step(w.mr[..., 2], .74, .92)
# ---- the levels seen from further away. Both are normally cut from the near one and share its paint, but that paint is in a thousand islands: in the middle level her mouth drifts, and in the far one almost every triangle would smear across islands.
# So the middle one is cut again with her face blown up, and the far one gets points of its own and a small patch of paint of its own, kept free by a little card hidden in her belly
area = lambda V, f: float(np.linalg.norm(np.cross(V[f[:, 1]]-V[f[:, 0]], V[f[:, 2]]-V[f[:, 0]]), axis=1).sum()/2); card = v3(0, .93, .01)+np.array([[-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0]])*.012; side = math.sqrt(sum(area(warp(F, p, True), p.F) for p in F.parts)*.065); grey = np.full((8, 8, 3), .5, np.float32)
q = Part('card', tris=2, texel=side/.024, data=dict(S=card, P=card.copy(), F=np.array([[0, 1, 2], [0, 2, 3]]), C=np.zeros((2, 3, 2)), col=np.full((4, 3), .5), rou=np.full(4, .8), met=np.zeros(4), base=grey, mr=grey)); q.W = unitW[[IDX['pelvis']]*4]; F.parts.append(q)
def levels(rec, tris=(21000, 7600, 1900)):
    V, N, U, T = rec['V'], rec['N'], rec['U'], rec['tex']; size = len(T); at = [np.nonzero(np.abs(V-c).max(1) < 1e-5)[0] for c in card]; assert all(len(a) == 1 for a in at), at; at = np.concatenate(at); I = np.asarray(rec['lods'][0]).reshape(-1, 3).astype(int); I = I[~np.isin(I, at).any(1)]
    w = step(V[:, 2], .02, .07)*(1-step(np.abs(V[:, 0]), .10, .15))*step(V[:, 1], 1.32, 1.36)*(1-step(V[:, 1], 1.56, 1.62)); mid = chainlods(V+w[:, None]*(V-v3(0, 1.45, 0))*1.6, N, U, I, tris)[1]
    # cut the far one from the uncut surface, unfold it into the patch
    _, one, back = np.unique(V, axis=0, return_index=True, return_inverse=True); f = back.ravel()[I]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; hw = step(V[one, 1], 1.33, 1.40)[:, None]; f = reduce(V[one]+hw*(V[one]-v3(0, 1.36, 0))*.35, N[one], f, tris[2]); u = np.unique(f); one = one[u]; f = np.searchsorted(u, f); Q = V[one]+(step(V[one, 1], 1.33, 1.40)*.4+w[one]*1.2)[:, None]*(V[one]-v3(0, 1.36, 0))
    o, ex, ey = U[at[0]], U[at[1]]-U[at[0]], U[at[3]]-U[at[0]]; px = min(np.linalg.norm(ex), np.linalg.norm(ey))*size; K = int(px)-6; den = math.sqrt(.80*K*K/area(Q, f))
    while True:
        a = xatlas.Atlas(); a.add_mesh(Q.astype(np.float32), f.astype(np.uint32), N[one].astype(np.float32)); k = xatlas.PackOptions(); k.padding = 2; k.resolution = K; k.texels_per_unit = den; k.bruteForce = True; a.generate(xatlas.ChartOptions(), k)
        if a.atlas_count == 1: break
        den *= .95
    vm, f, uv = a[0]; vm, f = vm.astype(int), f.astype(int); uv = o+((3+uv[:, :1]*K)/px)*ex+((3+uv[:, 1:]*K)/px)*ey; one = one[vm]
    # paint it with what the near level shows in the same places
    tri, bc = raster(f, uv, size); ys, xs = np.nonzero(tri >= 0); b = bc[ys, xs]; t = f[tri[ys, xs]]; P = np.einsum('nk,nki->ni', b, V[one][t]); n = unit(np.einsum('nk,nki->ni', b, N[one][t])); near = Part('near', data=dict(P=V, F=I)); g, c = scatter(near, 1500000, 5); q = mix(U, near, g, c)*size-.5; look = T[np.clip(np.rint(q[:, 1]).astype(int), 0, size-1), np.clip(np.rint(q[:, 0]).astype(int), 0, size-1)]; _, j = cKDTree(np.concatenate([mix(V, near, g, c), unit(mix(N, near, g, c))*.012], 1).astype(np.float32)).query(np.concatenate([P, n*.012], 1).astype(np.float32), k=16, workers=-1)
    new = np.concatenate([look[j][:, :, :3].mean(1), look[j[:, 0], 3:]], 1); x0, y0 = np.floor(np.minimum(np.minimum(U[at[0]], U[at[1]]), np.minimum(U[at[2]], U[at[3]]))*size).astype(int); L = int(px)+1; box = np.zeros((L, L), np.uint8); box[np.clip(ys-y0, 0, L-1), np.clip(xs-x0, 0, L-1)] = 1; pic = np.zeros((L, L, 4)); pic[np.clip(ys-y0, 0, L-1), np.clip(xs-x0, 0, L-1)] = new
    _, lab = cv2.distanceTransformWithLabels(1-box, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); zy, zx = np.nonzero(box); fl = np.zeros(lab.max()+1, int); fl[lab[zy, zx]] = zy*L+zx; pic = pic.reshape(-1, 4)[fl[lab.ravel()]].reshape(L, L, 4); T[y0:y0+L, x0:x0+L] = np.uint8(np.clip(pic+.5, 0, 255))[:size-y0, :size-x0]
    m = len(V); rec.update({k: np.concatenate([rec[k], rec[k][one]]) for k in ('V', 'N', 'bi', 'bw', 'ao')}); rec['U'] = np.concatenate([U, uv]).astype(np.float32); rec['I'] = I.astype(np.uint32); rec['lods'] = [I.astype(np.uint32).ravel(), mid, (f+m).astype(np.uint32).ravel()]; pickle.dump(rec, open(f'{figure._P.OUT}/{rec["name"]}.pkl', 'wb')); say('levels', [len(l)//3 for l in rec['lods']], 'far patch', L, 'texels wide, islands', a.chart_count, 'points', len(rec['V']))
# the baker looks for each texel's place on the sculpt by nearness alone. On a thin petal that is now and then the lining, and leaves dark specks and wedges: here it asks for the side that faces the same way
src, old = inspect.getsource(figure.bake), "tm = cKDTree(p.S); _, j = tm.query(Ps[ix], workers=-1)"
if old in src: exec(src.replace(old, "tm = cKDTree(np.concatenate([p.P, p.N*.012], 1)); _, j = tm.query(np.concatenate([Pt[ix], Nt[ix]*.012], 1), workers=-1)"), figure.__dict__)
levels(F.finish(meta=dict(solid=1, eye=1.49, weapon='knife', throw=1, lift=(8, 12), grip=gp.tolist(), tip=(gp+[0, 0, .27]).tolist())))
