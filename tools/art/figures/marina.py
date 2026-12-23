"""Marina, the deep sea sorceress: royal blue hair to the hips under a whale fluke, a wave skirt with foam edges, a coat tail like a whale and an ocean trident."""
import sys, os, pickle, xatlas; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import figure; from figure import *
F = Figure('marina', 1.68, 'f'); b = F.body('body.glb', skull=.918, tris=9400)
# the long hair and the tail pull the automatic centring forward, and they hang in the way of knees and ankles: both by hand
d = v3(.009, 0, -.070); b.S += d; b.P = b.S.copy(); F.off = F.off-v3(d[0], 0, 0)/F.k; F.dz += d[2]; b.views(F.lib); b.weigh(); b.gain.update({k: np.ones(3)*w for k, w in (('left', .98), ('right', .98), ('back', .97))}); b.vgain = b.vgain*1.07          # the pictures already agree in brightness; compared at their edges, side and back came out too dark
F.fit(spine_01=(0, .995, -.020), spine_02=(0, 1.090, -.012), spine_03=(0, 1.200, -.012), neck_01=(0, 1.372, -.040), Head=(0, 1.450, -.018), thigh=(.082, .905, -.026), calf=(.0585, .515, -.030), foot=(.0495, .085, -.040)); F.proof()
g = F.fist('r', curl=(46, 70, 55), thumb=(-1., -.5, -.05), bend=35)+v3(.021, -.009, 0); F.fist('l', curl=(22, 30, 18), thumb=(-.62, -.25, .75), bend=12); F.pose()
# while she waits her free hand would hang inside the flare of the skirt: that arm goes a few degrees further out
arm = b.W[:, [IDX[n+'_l'] for n in ('upperarm', 'lowerarm', 'hand')]].sum(1)[:, None]; lift = lambda q: spin(np.atleast_2d(q), F.D['upperarm_l'].copy(), (0, 0, 1), math.radians(5.5)); b.P = b.P*(1-arm)+lift(b.P)*arm; F.D['lowerarm_l'], F.D['hand_l'] = lift(F.D['lowerarm_l'])[0], lift(F.D['hand_l'])[0]; F.proof(pose='P')
E = np.eye(len(BONES), dtype=np.float32); of = lambda n: E[IDX[n]]; tone = lambda p: (lambda h, sa, v: ((h > .50) & (h < .603) & (sa > .40), (h >= .603) & (h < .76) & (sa > .40), ((h < .12) | (h > .94)) & (sa >= .16)))(*p.hsv())          # hair, blue cloth, skin
def trim(p, bad):
    """drop() that also keeps each picture's share in step"""
    u = p.drop(bad); p.vw = {k: w[u] for k, w in p.vw.items()}
def split(p, m, name, tris, texel=1.):
    """cuts points out into a part of their own. It takes the bordering triangles along, so no gap opens"""
    q = Part(name, tris=tris, texel=texel, data={k: w for k, w in p.__dict__.items() if k not in ('name', 'tris', 'texel', '_A')}); trim(q, ~(m | (p.links()@m.astype(np.float32) > 0))); trim(p, m); F.parts.append(q); return q
def paint(p):
    """the colour each point will get, before light and shade"""
    c, w = p.project(p.S, p.normals(p.S, 1), np.arange(len(p.S))); k = (w/(w+.06))[:, None]*p.believe; return np.clip(p.col*p.vgain, 0, 1)*(1-k)+np.clip(c, 0, 1)*k, k[:, 0]
def reach(p, q, V, N, far=.032, r=10):
    """the smooth way from the masked points of a part to another surface that faces the same way"""
    M = p.normals(p.P); q = np.nonzero(q)[0]; dd, i = cKDTree(np.c_[V, N*.02]).query(np.c_[p.P[q], M[q]*.02]); ok = (dd < far) & ((N[i]*M[q]).sum(1) > .3); D = np.zeros((len(p.P), 4)); D[q[ok], :3] = (V[i]-p.P[q])[ok]; D[q[ok], 3] = 1; D = np.stack([p.soften(D[:, k], r) for k in range(4)], 1); return D[:, :3]/np.maximum(D[:, 3:], .02)*np.clip(D[:, 3:]*4, 0, 1)
def lid(p, bad, rings=7, dome=.003):
    """cuts the masked points out of a closed sculpt and shuts the hole with a small smooth lid. Returns the points of the lid"""
    trim(p, bad); lab, c = p.pieces(); trim(p, c[lab] < c.max()*.01); F_ = p.F; n = len(p.S); e = np.concatenate([F_[:, [0, 1]], F_[:, [1, 2]], F_[:, [2, 0]]]); rim = e[~np.isin(e[:, 0]*n+e[:, 1], e[:, 1]*n+e[:, 0])]; nx = dict(rim.tolist()); lp = [int(rim[0, 0])]
    while nx[lp[-1]] != lp[0] and len(lp) <= len(nx): lp.append(nx[lp[-1]])
    say('hole with', len(rim), 'edges, longest way round', len(lp)); m = len(lp); lp = np.array(lp); R = np.eye(m); T = [lp]; New = []
    for j in range(1, rings): R = .5*R+.25*np.roll(R, 1, 0)+.25*np.roll(R, -1, 0); New.append(R*(1-j/rings)+j/rings/m); T.append(n+(j-1)*m+np.arange(m))
    New = np.concatenate(New+[np.full((1, m), 1/m)]); top = n+len(New)-1; rho = np.r_[np.repeat(1-np.arange(1, rings)/rings, m), 0.]; up = p.normals(p.P)[lp].mean(0); fs = []
    for a, c_ in zip(T[:-1], T[1:]): b_, d_ = np.roll(a, -1), np.roll(c_, -1); fs += [np.stack([b_, a, c_], 1), np.stack([b_, c_, d_], 1)]
    fs.append(np.stack([np.roll(T[-1], -1), T[-1], np.full(m, top)], 1)); uv = p.C[np.nonzero((F_ == lp[0]).any(1))[0][0], 0]; k = sum(len(f) for f in fs)
    for q in ('S', 'P', 'col', 'rou', 'met', 'glow', 'tint', 'imp'): v_ = getattr(p, q); setattr(p, q, np.concatenate([v_, New@v_[lp]]))
    p.P[n:] += up*(dome*(1-rho**2))[:, None]; p.vw = {q: np.r_[w, np.zeros(len(New), w.dtype)] for q, w in p.vw.items()}; p.F = np.concatenate([F_]+fs); p.C = np.concatenate([p.C, np.broadcast_to(uv, (k, 3, 2))]); p._A = None; return np.arange(len(p.S)) >= n
# ---- the finely sculpted head. head() only finds its place: hair, collar, neck and fluke each end somewhere else, so what stays and what goes is decided here
full = b.W
def trust(p, r=.011, tol=.17):
    """the drawings are sharper than the colours of the sculpt, but near folds and edges they are left out to be safe. Here they count again wherever their colour also occurs on the sculpt close by"""
    a = (p.place or (lambda q: q))(p.S); N = p.normals(p.S, 1); own = np.concatenate([np.clip(p.col*p.vgain, 0, 1), [[9., 9., 9.]]]); nb = cKDTree(p.S).query(p.S, k=48, distance_upper_bound=r, workers=-1)[1]; more = 0
    for q in p.pics:
        qx, qy, vis, cs = p.sees(q, a, N, p.zb[q['name']], 1024); c = np.clip(grab(q['img'], qx, qy), 0, 1)*p.gain[q['name']]; ok = vis & (cs > .35) & (grab(q['mask'], qx, qy) > .95); ok[ok] = np.abs(own[nb[ok]]-c[ok][:, None]).max(2).min(1) < tol
        w = p.soften(ok, 2); w = np.where(ok & (w > .5), np.clip((cs-.20)/.80, 0, 1)**1.8*q['w']*step(w, .5, .8), 0); old = p.vw[q['name']]; more += int(((w > .1) & (old < .05)).sum()); p.vw[q['name']] = np.maximum(old, w).astype(np.float32)
    say(p.name, 'drawings count on', more, 'more points')
trust(b); b.believe = 1.; b.vw = {k: b.soften(np.minimum(w*6, 1), 2)*step(b.soften(w > 0, 4), .55, .95) for k, w in b.vw.items()}          # and where they count, they count fully: the sculpt's own paint is speckled
def everything(p): b.W = np.zeros_like(full); return np.ones(len(p.S), bool)
hd = F.head('head.glb', cut=1.0, keep=everything); b.W = full; hd.seam = hd.seamcol = hd.W = None; hd.weigh(); hd.P = spin(hd.P, v3(0, 1.60, -.05), (1, 0, 0), math.radians(3.)); JOIN = 1.468
x, y, z = b.P.T; aqua, blue, skin = tone(b); hair = b.soften(b.grow(aqua & (y > 1.) & (z < -.20), aqua & (y < 1.70)), 4) > .5; crown = b.grow(blue & (y > 1.74), ~aqua & (y > 1.665) & (np.abs(x) < .17)); face = b.grow(skin & (np.abs(x) < .03) & (y > 1.42) & (z > .02), ~hair & ~blue & (y > 1.403) & (np.abs(x) < .16)) | (~hair & ~crown & (y > JOIN))
hc, hk = paint(b); old = np.nonzero(hair)[0]; oldP, oldN, oldC = b.P[old], b.normals(b.P)[old], hc[old]
X, Y, Z = hd.P.T; aq, bl, sk = tone(hd); jaw = hd.grow(sk & (np.abs(X) < .03) & (Y > 1.42) & (Y < 1.46) & (Z > .03), sk & (Y > 1.352) & (np.abs(X) < .10)); fin = hd.grow(bl & (Y > 1.72), ~aq & (Y > 1.60) & (Z < -.08)); own, pk = paint(hd); fin |= ((hd.P-v3(-.005, 1.665, -.150))**2).sum(1) < .026**2; q = aq & (Y < 1.56); newP, newN = hd.P[q], hd.normals(hd.P)[q]
hd.imp = np.select([hd.soften(aq & (Y > 1.35), 3) > .5, jaw], [2., 3.], 0.); hd.glow = pk; hd.tint = np.concatenate([own, np.zeros((len(own), 1))], 1)
# its own fluke was cut off by the picture frame: that comes off and the scalp is closed. The whole one from the body stands on top
new = lid(hd, fin); hd.imp[new] = 1.; trim(hd, ~((hd.P[:, 1] > JOIN-.004) | (hd.imp == 3)))
b.imp = np.select([hair, crown, face], [1, 2, 3], 0); b.glow = (~hair & (b.links()@hair.astype(np.float32) > 0)).astype(float); trim(b, (b.imp == 3) & (b.P[:, 1] > JOIN+.006)); hl = split(b, b.imp == 1, 'hair', 2900); fl = split(b, b.imp == 2, 'fluke', 420); hl.P = hl.S.copy(); fl.P = fl.S.copy(); trim(hl, hl.P[:, 1] > JOIN+.006)
# fine hair and old hair meet half way, and the fine blue is led over into the old blue
fin = hd.imp == 1; Y = hd.P[:, 1]; Z = hd.P[:, 2]; hr = (hd.imp == 2) | fin; y = hl.P[:, 1]; to_old = reach(hd, hr & (Y < 1.61), oldP, oldN); to_new = reach(hl, y > 1.33, newP, newN); hl.P = hl.P+to_new*(.5*step(y, 1.34, JOIN)*np.clip(1-hl.soften(hl.imp != 1, 6)*2.2, 0, 1)*(hl.imp == 1))[:, None]; hd.P = hd.P+to_old*(.5*step(Y, np.where(Z < -.03, 1.60, 1.535), JOIN+.004)*hr)[:, None]; hd.P += hd.normals(hd.P)*(.0008*step(Y, 1.50, JOIN)*hr)[:, None]
for p, w in ((hd, step(Y, JOIN+.05, JOIN+.012)*hr), (hl, step(y, JOIN-.05, JOIN-.012)*(hl.imp == 1))): n = p.normals(p.P); p.P = p.P+n*(((np.stack([p.soften(p.P[:, i], 40) for i in range(3)], 1)-p.P)*n).sum(1)*w)[:, None]          # the strands of the two do not meet, so they run out flat towards the join
# the fine hair comes down straight and the old hair flares: that would leave a kink all along the join, so the bend is spread over ten centimetres
polar = lambda p: (np.arctan2(p.P[:, 0], -(p.P[:, 2]+.05)), np.hypot(p.P[:, 0], p.P[:, 2]+.05)); lip = []
for p, m, lo, hi in ((hd, hr, JOIN+.012, JOIN+.055), (hl, hl.imp == 1, JOIN-.055, JOIN-.012)): az, ra = polar(p); n = p.normals(p.P); lip.append((az, ra, p.P[:, 1], m & (n[:, 0]*p.P[:, 0]+n[:, 2]*(p.P[:, 2]+.05) > .3*ra) & (p.P[:, 1] > lo) & (p.P[:, 1] < hi)))
bins = np.linspace(-np.pi, np.pi, 25)[:-1]; slope = lambda l, a: np.polyfit(l[2][k], l[1][k], 1)[0] if (k := l[3] & (np.abs(np.angle(np.exp(1j*(l[0]-a)))) < .2)).sum() > 40 else 0.
kink = np.clip([slope(lip[0], a)-slope(lip[1], a) for a in bins], 0, .35)*(np.abs(bins) < 2.2)
for _ in range(2): kink = .5*kink+.25*np.roll(kink, 1)+.25*np.roll(kink, -1)
for p, m in ((hd, hr), (hl, hl.imp == 1)): az, ra = polar(p); o = np.interp(az, np.r_[bins, np.pi], np.r_[kink, kink[0]])/.20*np.clip(.05-np.abs(p.P[:, 1]-JOIN), 0, None)**2*m; p.P[:, [0, 2]] += (o/np.maximum(ra, 1e-6))[:, None]*np.c_[p.P[:, 0], p.P[:, 2]+.05]
say('kink at the join evened out, degrees round the head', np.degrees(kink).round(0).astype(int).tolist()); hd.spec, hl.spec = .92, 1.10
q = np.nonzero(hr)[0]; own_ = hd.tint[q, :3]; i = cKDTree(oldP).query(hd.P[q], k=60, workers=-1)[1]; m2 = own_[cKDTree(hd.P[q]).query(hd.P[q], k=200, workers=-1)[1]].mean(1); gain = np.clip((oldC[i].mean(1)+.02)/(m2+.02), .5, 2.); a = step(Y[q], 1.56, 1.476)[:, None]; pk = hd.glow; hd.glow = None; say('blue led over by', gain.mean(0).round(2))
t = np.zeros(len(Y)); t[q] = np.maximum(step(Y[q], 1.58, JOIN+.012), (1-pk[q]/.92)*step(Z[q], .02, -.04)*step(Y[q], 1.74, 1.66)); hd.tint[:, 3] = np.maximum(hd.soften(t, 4)*hr, fin); hd.tint[q, :3] = np.clip(own_*gain, 0, 1)*(1-a)+oldC[i[:, :5]].mean(1)*a
# ---- who follows which bone: chin and face with the head, the throat with the neck, the hair on her back with the back
chin = lambda V: np.maximum(step(V[:, 1]+.9*V[:, 2], 1.392, 1.432), step(V[:, 1], 1.44, 1.468))[:, None]; hd.W = chin(hd.P)*of('Head')+(1-chin(hd.P))*of('neck_01'); rim = b.glow > 0; b.glow = None; b.P[rim] = b.S[rim]; s = (b.soften((b.imp == 3) & (b.soften(rim, 8) < .02), 6)*~rim)[:, None]; b.W = b.W*(1-s)+s*(chin(b.P)*of('Head')+(1-chin(b.P))*of('neck_01')); b.P = b.P+s*np.c_[-.12*b.P[:, 0], np.zeros(len(s)), np.full(len(s), -.016)]          # the old jaw stays, a little deeper, as the ground behind the new one
fl.W = np.repeat(of('Head')[None], len(fl.P), 0); y, z = hl.P[:, 1], hl.P[:, 2]; k = step(y, 1.35, JOIN)[:, None]; hl.W = k*of('Head')+(1-k)*of('spine_03')
runs = [F.chain('hairC', [(0, 1.28, -.190), (0, 1.13, -.245), (0, .98, -.272), (0, .84, -.275), (0, .69, -.250)], 'spine_03', stiff=.55, drag=.10, grav=1.4, rad=.05, kind=2)]+[F.chain(n, [(sx*.100, 1.28, -.178), (sx*.105, 1.13, -.231), (sx*.105, .985, -.264), (sx*.095, .84, -.254)], 'spine_03', stiff=.55, drag=.10, grav=1.4, rad=.05, kind=2) for n, sx in (('hairL', 1), ('hairR', -1))]
F.hang(hl, step(y, 1.35, 1.26)*step(z, -.08, -.12), runs, power=1., root=.6)
# royal blue that runs out into aqua. Where the old cheek and ear left their colour on the hair, the blue from beside it goes over
c, _ = paint(hl); hs = cv2.cvtColor(np.float32(c)[None], cv2.COLOR_RGB2HSV)[0]; good = (hs[:, 0] > 180) & (hs[:, 0] < 222) & (hs[:, 1] > .45); bad = hl.soften(~good, 3); gp_ = np.nonzero(good)[0]; near = c[gp_[cKDTree(hl.P[gp_]).query(hl.P, k=40, workers=-1)[1]]].mean(1); bad = step(bad, .10, .35)*(y > 1.02); tip = .36*step(y, 1.02, .74); hl.tint = np.c_[np.where(bad[:, None] > 0, near, v3(.20, .76, .84)), np.maximum(bad, tip)]
# ---- the wave skirt and the coat tail
x, y, z = b.P.T; leg = b.grow((y < .5) & (z > -.10) & (np.abs(x) < .2), (y < .95) & (np.abs(x) < .4)); cloth = (y < .95) & (np.abs(x) < .4) & ~leg; b.W[cloth] = of('pelvis'); u = step(y, .80, .87)*leg
for n in ('thigh', 'calf', 'foot', 'ball'): i, j = IDX[n+'_l'], IDX[n+'_r']; a = b.W[:, i]+b.W[:, j]; k = np.where(leg, b.W[:, i]/np.maximum(a, 1e-6)*u+(x > 0)*(1-u), b.W[:, i]/np.maximum(a, 1e-6)); b.W[:, i], b.W[:, j] = a*k, a*(1-k)          # the legs stand so close that each would drag the other along
ring = lambda deg, y, r: (r*math.sin(math.radians(deg)), y, r*math.cos(math.radians(deg))-.025)
def slim(q): q = np.array(q, float); w = .036*step(np.abs(q[..., 0]), .10, .20)*step(q[..., 1], .93, .79)*step(q[..., 1], .50, .70); q[..., 0] -= np.sign(q[..., 0])*w; return q          # a little narrower at the sides, for the same reason
b.P = np.where(cloth[:, None], slim(b.P), b.P)
skirt = [F.chain('sk%d' % i, [slim(ring(a, .985, r[0])), slim(ring(a, .90, r[1])), slim(ring(a, .805, r[2]))], 'pelvis', stiff=.72, drag=.10, grav=.8, rad=.02) for i, (a, r) in enumerate((sg*a, r) for a, r in ((20, (.110, .130, .168)), (58, (.132, .162, .200)), (98, (.147, .188, .228)), (137, (.120, .184, .224))) for sg in (1, -1))]
tail = F.chain('tail', [(0, .97, -.135), (0, .79, -.191), (0, .64, -.239), (0, .50, -.292), (0, .36, -.349), (0, .12, -.385)], 'pelvis', stiff=.70, drag=.11, grav=1.3, rad=.015); F.hang(b, b.soften(cloth | ((y >= .95) & (y < 1.02) & (np.abs(x) < .3)), 2), skirt+[tail], power=1., root=.6)
# ---- paint laid over the body where drawings and sculpt fall short
x, y, z = b.P.T; c, k = paint(b); hs = cv2.cvtColor(np.float32(c)[None], cv2.COLOR_RGB2HSV)[0]; ruddy = ((hs[:, 0] < 48) | (hs[:, 0] > 325)) & (hs[:, 1] > .12); b.tint = np.zeros((len(c), 4)); edge = lambda m: b.soften(b.soften(m, 1) > .35, 1)
def lay(col, w): b.tint = np.where((w > b.tint[:, 3])[:, None], np.c_[np.broadcast_to(col, c.shape), w], b.tint)
# foam, skin and cloth in clean flat colours where no drawing reaches: the sculpt's own paint is speckled there. Hair colour on the arms and white on the gloves are mistakes. The arms are painted all over, and
# their skin a little darker: bright skin would run into the painter's upper limit and turn yellow
stray = (np.abs(x) > .22) & (hs[:, 0] > 175) & (hs[:, 0] < 212) & (hs[:, 1] > .35) & (hs[:, 2] > .35); foam = step(hs[:, 1], .48, .26)*step(hs[:, 2], .35, .50)*~ruddy; stray |= (foam > .3) & (np.abs(x) > .655); kinds = [foam*~stray, 1.*(ruddy & ~stray), (1-foam)*(~ruddy & ~stray)]
mean = [np.stack([b.soften(c[:, i]*m, 8) for i in range(3)], 1)/np.maximum(b.soften(m, 8), 1e-3)[:, None] for m in kinds]; part = np.stack([b.soften(m, 5)**4 for m in kinds], 1)+1e-9; part /= part.sum(1, keepdims=True); k2 = (np.clip(k, 0, 1)**2*(b.soften(stray, 2) < .02))[:, None]; best = c*k2+sum(m*part[:, i:i+1] for i, m in enumerate(mean))*(1-k2)
best *= 1-part[:, 1:2]*(np.abs(x) > .2)[:, None]*(1-v3(.84, .80, .85)); lay(best, np.maximum(b.soften((b.imp != 3) & ~leg, 2)*(1-k2[:, 0]), step(np.abs(x), .24, .27)))
# the bodice is closed: skin between the collar flaps and beside the shoulder blades becomes cloth
bare = ruddy & (np.abs(x) < .155) & (y > 1.15) & (y < 1.386); silk = np.median(c[(np.abs(x) < .05) & (y > 1.12) & (y < 1.20) & (z > .02)], 0)*.92; lay(silk, b.soften(b.soften(bare, 2) > .15, 1)); say('throat closed over', int(bare.sum()), 'points with', silk.round(2))
# no drawing sees what is under the skirt, and the sculpt guessed skin and white there: the leggings go all the way up
pale = ((hs[:, 1] < .5) | ruddy) & (hs[:, 2] > .3); up = leg & (y > .80); up |= b.grow(up & pale, pale & (y > .80) & (y < 1.0) & (np.hypot(x, z+.025) < .125)); wool = np.median(c[leg & (y > .5) & (y < .75)], 0); lay(wool, edge(up)); say('leggings carried up over', int(up.sum()), 'points with', wool.round(2))
# the skirt is so thin that places on its outside pick up paint and shade from the inside, as specks. So the inside gets the paint and the shade of the outside
n = b.normals(b.P); out = n[:, 0]*x+n[:, 2]*(z+.025); hem = (np.abs(x) < .32) & ~leg & (y > .72) & (y < 1.01); inner = np.nonzero(hem & (out < -.01))[0]; outer = np.nonzero(hem & (out > .03))[0]; twin = outer[cKDTree(b.P[outer]).query(b.P[inner], workers=-1)[1]]; best = c*(1-b.tint[:, 3:])+b.tint[:, :3]*b.tint[:, 3:]; b.tint[inner] = np.c_[best[twin], np.ones(len(inner))]; shade0 = figure.shade
def shade(parts):
    shade0(parts)
    for k in ('ao', 'occ', 'ridge'): getattr(b, k)[inner] = getattr(b, k)[twin]
figure.shade = shade
# ---- a very soft light in the eyes
X, Y, Z = hd.P.T; hs = cv2.cvtColor(np.float32(hd.tint[:, :3])[None], cv2.COLOR_RGB2HSV)[0]; iris = (hs[:, 0] > 175) & (hs[:, 0] < 235) & (hs[:, 1] > .42) & (hs[:, 2] > .30) & (hd.imp != 2) & (Y > 1.49) & (Y < 1.54) & (np.abs(X) > .018) & (np.abs(X) < .062) & (Z > .02); say('iris points', int(iris.sum()), [hd.P[iris & (X*sg > 0)].mean(0).round(3).tolist() for sg in (1, -1)]); hd.glow = hd.soften(iris, 1)*.10
for p in (b, hd, hl, fl): p.imp = None
# ---- the trident in her fist
gp = F.at(g, 'hand_r'); F.bone('weapon', 'hand_r', gp); L = 1.69; W3 = f'{GEN}/weapons'
if os.path.exists(f'{W3}/w_marina.glb') and os.path.exists(f'{W3}/w_marina_frames.json'):
    st = F.add('staff', 'weapons/w_marina.glb', 1700, texel=1.2, bone='weapon', scale=L, turn_=[[0, 0, 1], [1, 0, 0], [0, 1, 0]], at=gp, centre=(.5, .39, .5)); q = st.P-gp; m = np.abs(q[:, 2]) < .25; q[:, :2] -= (q[m, :2].min(0)+q[m, :2].max(0))/2; q[:, :2] *= (.50+.50*step(q[:, 2], .30, .43))[:, None]          # the shaft runs through the middle of the fist, and is no thicker than her fingers reach round
    st.P = q+gp; st.views(W3, prefix='w_marina_'); h, sa, v = st.hsv(); pearl = (h > .40) & (h < .54) & (sa > .35) & (q[:, 2] > .38) & (q[:, 2] < .82) & (np.abs(q[:, 1]) < .07); st.glow = st.soften(pearl, 2)*.45; say('pearl', int(pearl.sum()), 'points', q[pearl].mean(0).round(3) if pearl.any() else '')
# ---- the level seen from far away. It is normally cut from the near one and shares its paint, but that lies in a thousand islands, and nearly every large triangle would smear across several.
# So it gets points of its own and a small patch of paint of its own (the way claudia.py does it). A little card hidden in her belly keeps that patch free
area = lambda V, f: float(np.linalg.norm(np.cross(V[f[:, 1]]-V[f[:, 0]], V[f[:, 2]]-V[f[:, 0]]), axis=1).sum()/2); card = v3(0, .93, -.02)+np.array([[-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0]])*.012; grey = np.full((8, 8, 3), .5, np.float32)
q = Part('card', tris=2, texel=math.sqrt(sum(area(warp(F, p, True), p.F) for p in F.parts)*.065)/.024, data=dict(S=card, P=card.copy(), F=np.array([[0, 1, 2], [0, 2, 3]]), C=np.zeros((2, 3, 2)), col=np.full((4, 3), .5), rou=np.full(4, .8), met=np.zeros(4), base=grey, mr=grey)); q.W = np.repeat(of('pelvis')[None], 4, 0); F.parts.append(q)
def distant(rec, tris=1900):
    V, N, U, T = rec['V'], rec['N'], rec['U'], rec['tex']; size = len(T); at = np.concatenate([np.nonzero(np.abs(V-c).max(1) < 1e-5)[0] for c in card]); assert len(at) == 4, at; near, mid = [(lambda I: I[~np.isin(I, at).any(1)])(np.asarray(l).reshape(-1, 3).astype(int)) for l in rec['lods'][:2]]
    # cut it from the uncut surface, with the head blown up so that it keeps its shape, and unfold it into the patch
    _, one, back = np.unique(V, axis=0, return_index=True, return_inverse=True); f = back.ravel()[near]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; big = lambda V, k: V+(k*step(V[:, 1], 1.38, 1.44)*(np.abs(V[:, 0]) < .3))[:, None]*(V-v3(0, 1.40, -.02))
    f = reduce(big(V[one], .4), N[one], f, tris); u = np.unique(f); one = one[u]; f = np.searchsorted(u, f); Q = big(V[one], .6); o, ex, ey = U[at[0]], U[at[1]]-U[at[0]], U[at[3]]-U[at[0]]; px = min(np.linalg.norm(ex), np.linalg.norm(ey))*size; K = int(px)-6; den = math.sqrt(.80*K*K/area(Q, f))
    while True:
        a = xatlas.Atlas(); a.add_mesh(Q.astype(np.float32), f.astype(np.uint32), N[one].astype(np.float32)); k = xatlas.PackOptions(); k.padding = 2; k.resolution = K; k.texels_per_unit = den; k.bruteForce = True; a.generate(xatlas.ChartOptions(), k)
        if a.atlas_count == 1: break
        den *= .95
    vm, f, uv = a[0]; f = f.astype(int); one = one[vm.astype(int)]; uv = o+((3+uv[:, :1]*K)/px)*ex+((3+uv[:, 1:]*K)/px)*ey
    # paint it with what the near level shows in the same places, a little blurred, and spread that over the gaps
    tri, bc = raster(f, uv, size); ys, xs = np.nonzero(tri >= 0); w = bc[ys, xs]; t = f[tri[ys, xs]]; at3 = lambda A: np.einsum('nk,nki->ni', w, A[one][t]); src = Part('near', data=dict(P=V, F=near)); g, c = scatter(src, 1500000, 5); q = mix(U, src, g, c)*size-.5; look = T[np.clip(np.rint(q[:, 1]).astype(int), 0, size-1), np.clip(np.rint(q[:, 0]).astype(int), 0, size-1)]
    j = cKDTree(np.concatenate([mix(V, src, g, c), unit(mix(N, src, g, c))*.04], 1).astype(np.float32)).query(np.concatenate([at3(V), unit(at3(N))*.04], 1).astype(np.float32), k=16, workers=-1)[1]; x0, y0 = np.floor(U[at].min(0)*size).astype(int); L = min(int(px)+1, size-x0, size-y0); ys, xs = np.clip(ys-y0, 0, L-1), np.clip(xs-x0, 0, L-1); hit = np.zeros((L, L), bool); hit[ys, xs] = True; pic = np.zeros((L, L, 4)); pic[ys, xs] = np.concatenate([look[j][:, :, :3].mean(1), look[j[:, 0], 3:]], 1); T[y0:y0+L, x0:x0+L] = np.uint8(np.clip(bleed(pic, hit)+.5, 0, 255))
    m = len(V); rec.update({k: np.concatenate([rec[k], rec[k][one]]) for k in ('V', 'N', 'bi', 'bw', 'ao')}); rec['U'] = np.concatenate([U, uv]).astype(np.float32); rec['I'] = near.astype(np.uint32); rec['lods'] = [l.astype(np.uint32).ravel() for l in (near, mid, f+m)]; pickle.dump(rec, open(f'{figure._P.OUT}/{rec["name"]}.pkl', 'wb')); say('levels', [len(l)//3 for l in rec['lods']], 'far patch', L, 'texels wide in', a.chart_count, 'islands, points', len(rec['V']))
distant(F.finish(meta=dict(solid=1, slide=.36, eye=1.515, weapon='staff', grip=gp.tolist(), tip=(gp+[0, 0, L*.61]).tolist())))
