"""Tamaya, the Firework Witch: a pilot of rockets in a white jacket with a high red collar, a skirt of four panels painted with fireworks, a tail of black hair almost down to her knees, and a festival rocket on a stick for a staff"""
import sys, os, pickle; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import figure
from grown import *
from far import far, inside
from scipy import ndimage
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import RegularGridInterpolator
QU = lambda n: max(20, n//8) if figure.QUICK else n
def stop(at, *parts):
    """STOP=<name> ends here and keeps what there is, to be looked at"""
    if os.environ.get('STOP') != at: return
    out = []
    for p in (parts or F.parts): c = p.col if p.tint is None else p.col*(1-p.tint[:, 3:])+p.tint[:, :3]*p.tint[:, 3:]; out.append((p.P.copy(), p.F.copy(), np.clip(c, 0, 1), None if p.glow is None else np.broadcast_to(p.glow, len(p.P)).copy()))
    pickle.dump(out, open(f'{GEN}/tamaya/shape.pkl', 'wb')); say('stopped at', at, [(p.name, len(p.F)) for p in (parts or F.parts)]); sys.exit()
F = Figure('tamaya', 1.74, 'f'); b = F.body('body.glb', skull=.932, tris=8200); b.thin = True; b.drop(crumbs(b, 3000))
# her long tail of hair pulls the automatic centring forward: hips and shoulders belong over her feet
d = v3(-.0035, 0, -.063); b.S += d; b.P = b.S.copy(); F.off = F.off-v3(d[0], 0, 0)/F.k; F.dz += d[2]; b.views(F.lib); keepviews(b)
# CUT 0
F.fit(pelvis=(0, .945, -.032), spine_01=(0, 1.055, -.036), spine_02=(0, 1.160, -.042), spine_03=(0, 1.280, -.060), neck_01=(0, 1.440, -.074), Head=(0, 1.530, -.042), clavicle=(.030, 1.395, -.078), upperarm=(.158, 1.360, -.116), lowerarm=(.405, 1.341, -.139), hand=(.660, 1.345, -.139), knuckle=(.745, 1.335, -.141), thigh=(.092, .915, -.018), calf=(.127, .545, -.016), foot=(.180, .105, -.022), ball=(.194, .030, .092))
for s_ in 'lr':          # she was sculpted with her arms set far back
    for n_ in ('upperarm_', 'lowerarm_', 'hand_'): F.D[n_+s_][2] += .034
    F.D['clavicle_'+s_][2] += .018
if os.environ.get('STOP') == 'fit': F.proof(); sys.exit()
# the sculpt's fingers are grown together at their roots, so all four roll up in one row: the right hand shut round the shaft, the left one at rest. The ball of the right thumb is tucked in, and the thumb lies against the shaft. Middle and ring finger of the right hand are one lump in the sculpt: first a groove between them, and in the end a dark line in it (cleft)
fingers(F, 'r', None, .25, ((.96, .22, -.12), (.94, -.25, -.18))); CLEFT = -.1565; S0 = b.S.copy(); s_, y_, z_ = -S0[:, 0], S0[:, 1], S0[:, 2]; digits = (s_ > .764) & (y_ > 1.322); b.S[:, 1] += (1.3595-y_)*.62*np.exp(-((z_-CLEFT)/.0022)**2)*step(s_, .768, .782)*digits; g = roll(F, 'r', .760, .0125, 1.322); b.S[:] = S0; fingers(F, 'l', None, .25, ((.55, .72, .40), (.74, .60, .28))); roll(F, 'l', .764, .036, 1.322, .6, lean=.40); q = b.S; b.curl[:, 1] += .019*step(-q[:, 0], .670, .735)*step(q[:, 1], 1.350, 1.302)*step(q[:, 2], -.165, -.125); say('grip', g)
F.pose(); X, Y, Z = b.P.T; stop('pose')
# CUT 1
# ==== head, hair and collar come from the finely sculpted bust, the body gives up its own
SK_, LT_ = np.array([.70, .41, .31]), np.array([.60, .62, .75])          # her skin, and the pale blue light in the drawing on the edge of her face
def veil(c):
    """how much skin and how much of that light a colour is made of, and what is left over"""
    q, *_ = np.linalg.lstsq(np.stack([SK_, LT_], 1), np.asarray(c, float).reshape(-1, 3).T, rcond=None); return q[0], q[1], np.abs(c-q[0][:, None]*SK_-q[1][:, None]*LT_).max(1)
def temple(im):
    """The light on the edge of her face lies over everything there, skin, brow and red alike, as one veil: colour = own*(1-a)+light*a. Where there is skin a can be read off. It runs down along the line of the hair and always fades the same way, so brow and wing get the values between, and then it is taken off"""
    y0, y1, x0, x1 = 486, 872, 780, 884; c = im[y0:y1, x0:x1].astype(np.float64); h, w = c.shape[:2]; yy, xx = np.mgrid[y0:y1, x0:x1]; L = cv2.GaussianBlur(c, (0, 0), .8)@np.array([.3, .59, .11])
    g = np.interp(np.arange(y0, y1), [490, 510, 530, 545, 557, 569, 581, 593, 605, 641, 689, 713, 737, 761, 780, 805, 830, 850, 870], [815, 827, 842, 856.7, 860, 864.4, 868, 870.5, 872, 872.8, 871, 868.5, 864.4, 858.5, 854, 847, 839, 830, 820]); edge = np.zeros(h)
    for i in range(h): lo = max(0, int(g[i])-x0-4); up = min(w-3, int(g[i])-x0+5); edge[i] = x0+lo+np.argmax(L[i, lo:up]-L[i, lo+2:up+2])+.5
    edge = ndimage.gaussian_filter1d(ndimage.median_filter(edge, 21, mode='nearest'), 5, mode='nearest'); u = edge[:, None]-xx; s, a, err = (t.reshape(h, w) for t in veil(c.reshape(-1, 3))); ok = (err < .05) & (s > .2) & (u > 1.5) & (u < 58) & ~((u > 33) & (yy > 655) & (yy < 730)); rows = np.arange(y0+6, y1, 6); fit = np.zeros((len(rows), 3)); wt = np.zeros(len(rows))
    for n, r in enumerate(rows):          # strength, where it ends and where it is full, row by row
        k = ok & (np.abs(yy-r) < 7); uu, aa = u[k], np.clip(a[k], 0, 1); best = 9e9
        if len(uu) < 60 or (uu < 8).sum() < 8: continue
        for far in np.arange(14, 46, 1.5):
            for wide in np.arange(12, 36, 2.):
                f = step(uu, far, far-wide); A = (f@aa)/max(f@f, 1e-9); e = np.abs(A*f-aa).mean()
                if e < best: best = e; fit[n] = A, far, far-wide
        wt[n] = len(uu)/(.01+best)
    sm = lambda t, sg=3.: ndimage.gaussian_filter1d(t*wt, sg, mode='nearest')/np.maximum(ndimage.gaussian_filter1d(wt, sg, mode='nearest'), 1e-9); A, far, full = (np.interp(np.arange(y0, y1), rows, sm(fit[:, i])) for i in range(3)); a = np.clip(A, 0, .72)[:, None]*step((u-far[:, None])/(full-far)[:, None], 0, 1)*step(u, -1.4, .2); a *= step(yy.astype(float), y0, y0+16)*step(yy.astype(float), y1, y1-16)
    out = np.clip((c-a[..., None]*LT_)/(1-a[..., None]), 0, 1); s, l, err = (t.reshape(h, w) for t in veil(out.reshape(-1, 3))); k = (step(err, .10, .05)*step(s, .22, .36)*step(a, .01, .08))[..., None]; s = s+.7*l; s = s+(np.maximum(s, .84)-s)*step(u, 40, 4)          # what is skin gets the very tone of her skin, and no shadow where the drawing ends
    im[y0:y1, x0:x1] = (out*(1-k)+s[..., None]*SK_*k).astype(im.dtype); v = im[y0:y1, x0:x1]; v[..., 2] = np.where((a > .02) & (v.max(2) < .30), np.minimum(v[..., 2], 1.2*np.maximum(v[..., 0], v[..., 1])+.015), v[..., 2])          # and the hair of the brow stays black
hd = F.head('head.glb', cut=1.0, tris=7000, nudge=(0, .018, 0), keep=lambda p: np.ones(len(p.S), bool)); hd.thin = True; temple(hd.pics[0]['img']); hd.seam = hd.seamcol = None; keepviews(hd); stop('head0', hd); stop('both0', b, hd)
WHITE = (.900, .880, .870)
def paint_(p, m, c):
    """paints the points m (0 to 1 each) in one colour"""
    m = np.asarray(m, np.float32); p.tint = np.zeros((len(p.S), 4), np.float32) if p.tint is None else p.tint; a = np.maximum(p.tint[:, 3], m); k = (m/np.maximum(a, 1e-6))[:, None]; p.tint[:, :3] = p.tint[:, :3]*(1-k)+np.float32(c)*k; p.tint[:, 3] = a
# ---- the jacket without its old collar. What opens is closed with a smooth white skin
lab, n = b.pieces(); far_ = np.array([b.P[lab == i, 2].max() < -.15 for i in range(len(n))]); b.drop(far_[lab] | (n[lab] < 3000))          # the old tail of hair hangs free
X, Y, Z = b.P.T; ax = np.abs(X); h, sa, v = b.hsv(); white = (sa < .30) & (v > .45); red = ((h < .035) | (h > .95)) & (sa > .55)
near = (Y > 1.255) & (ax < .212) & ~((ax > .176) & (Y < 1.4165)); old = b.grow(red & (Y > 1.36) & (ax < .15), ~white & near) | (Y > np.interp(Z, [-.12, -.08, -.02], [1.366, 1.380, 1.392])) & (ax < .165) | (Y > 1.4165) & (ax < .24); old = b.soften(old, 3) > .25; b.drop(old); b.drop(crumbs(b, 3000))
film = None
for l in sorted(loops(b.F), key=lambda l: -len(l)):
    if len(l) > 8: new = lid(b, l, 22 if len(l) > 200 else 4, 260 if len(l) > 200 else 50, WHITE, .010 if len(l) > 200 else 0., 9 if len(l) > 200 else 0); film = new if film is None else film
stop('jacket', b)
# ---- the bust without its short tail of hair, its white shoulders, its star and its ragged hair ring
EC, ER = v3(.004, 1.619, -.061), v3(.1107, .1157, .1141); RC, RA = v3(.0055, 1.7345, -.0848), unit(v3(.036, .948, -.316))          # the skull is an egg; the ring lies on it, leaning back
def kinds(p): h, sa, v = p.hsv(); return dict(skin=(h > .03) & (h < .10) & (sa > .35) & (v > .30), purple=(h > .74) & (h < .97) & (sa > .4), black=v < .24, red=((h < .03) | (h > .97)) & (sa > .6) & (v > .25), gold=(h > .07) & (h < .17) & (sa > .25) & (v > .40), white=(sa < .25) & (v > .40))
x, y, z = hd.P.T; q = kinds(hd); d = (np.linalg.norm((hd.P-EC)/ER, axis=1)-1)*ER.mean(); up = (hd.P-RC)@RA
tail = (z < -.075) & (y > 1.503) & (d > .0095) & (q['purple'] | q['black']) | (up > -.012) & (np.linalg.norm(hd.P-RC, axis=1) < .30) & (z < -.02) & (y > 1.618) | (z < -.10) & (y > 1.418) & q['purple'] | (z < -.150) & (y > 1.543) | q['gold'] & (y > 1.68) | q['gold'] & (z < -.15) & (np.abs(x) < .024) & (y > 1.44); tail = hd.soften(tail, 2) > .3
h, sa, v = hd.hsv(); star = hd.grow(q['gold'] & (np.abs(x) < .02) & (np.abs(y-1.32) < .02) & (z > .02), ((h > .088) & (h < .20) & (v > .40) | (sa < .20) & (v > .45)) & (np.abs(x) < .062) & (y < 1.386) & (y > 1.262) & (z > np.interp(y, [1.28, 1.335, 1.352, 1.386], [-.02, -.012, -.022, -.024]))); star = hd.soften(star, 1) > .4
hd.drop(tail | star); hd.drop(crumbs(hd, 400)); stop('bust', hd)
# ---- the collar bent to her shoulders. Round the neck, in degrees from straight ahead: how far forward, how far out it goes, how much its outer corners rise
x, y, z = hd.P.T; q = kinds(hd); az = np.abs(np.degrees(np.arctan2(x, z+.060))); r = np.hypot(x, z+.060); neck = hd.grow((r < .075) & (np.abs(y-1.44) < .01) & (az > 90), (q['skin'] | q['black']) & ~q['red'] & (r < .083) & (y > 1.392)); neck |= (r < .064) & (y > 1.385) & (az < 95); face = (az < 48) & (y > 1.425) | q['skin'] & (y > 1.428) & (r < .125) & (az < 100) | (y > 1.455) & (r < .115) & (az > 55) & (az < 128) & ~q['red']; cloth = (y < np.where(az > 100, 1.545, 1.51)) & ~neck & ~q['purple'] & ~face & ~((z > -.17) & (y > 1.47) & ~q['red'] & (np.hypot(x, z+.075) < .10)); cloth = hd.grow(cloth & (r > .12) & (y < 1.45), cloth); cloth = hd.soften(cloth, 5)
low = 1-step(y, 1.400, 1.485); go = np.maximum(cloth, low); fw = np.interp(az, [0, 15, 30, 50, 75, 100, 130, 180], [.030, .036, .045, .046, .026, .016, .024, .030])
out = np.where(r > .10, .10+(r-.10)*np.interp(az, [55, 80, 120, 150, 180], [1., .80, .74, .60, .56]), r); k = 1+(out/np.maximum(r, 1e-6)-1)*cloth; V = hd.P.copy(); V[:, 0] = x*k; V[:, 2] = (z+.060)*k-.060+fw*go; V[:, 1] += cloth*(.030*step(r, .11, .21)*np.interp(az, [55, 80, 110, 140], [0, 1, 1, 0])); hd.P = V; stop('collar', hd)
# ---- white shoulders go. Holes where the hair grew into things are closed, the back of the head in the shape of the skull
x, y, z = hd.P.T; q = kinds(hd); white = hd.grow(q['white'] & (y < 1.31), (q['white'] | (hd.hsv()[1] < .30)) & (y < 1.425) & ~q['gold']); hd.drop(hd.soften(white, 1) > .4); hd.drop(crumbs(hd, 700))
INK = (.050, .042, .062); base = []
for l in sorted(loops(hd.F), key=lambda l: -len(l)):
    c = hd.P[l].mean(0); w = np.ptp(hd.P[l], 0); say('loop', len(l), c.round(3), 'wide', w.round(3))
    if len(l) < 4: continue
    if c[1] < 1.41 and w[2] > .09: base.append(l); continue          # the way down into the jacket stays open
    new = lid(hd, l, 14 if len(l) > 90 else 4, 200 if len(l) > 90 else 60, INK if c[1] > 1.54 or c[1] < 1.36 else None)
    if len(l) > 90 and c[1] > 1.55 and c[1] < 1.68: q_ = (hd.P[new]-EC)/ER; far_ = np.linalg.norm(q_, axis=1, keepdims=True); hd.P[new] = (EC+q_/far_*ER*1.012)*.75+.25*(EC+q_*ER)
stop('bare', hd); stop('worn', b, hd)
# ---- two parts of it: lapel, chest and the red edges below her throat, which she sees of herself, and everything above that, which is hidden from her own eyes
CAZ = [0, 30, 38, 44, 50, 60, 75, 88, 100, 115, 130, 155, 180]; CR = [.100, .135, .138, .130, .125, .118, .106, .099, .095, .090, .082, .071, .063]; CY = [1.352, 1.352, 1.358, 1.370, 1.380, 1.394, 1.406, 1.411, 1.419, 1.421, 1.418, 1.417, 1.417]
def fold(V):
    """seen from the fold between the standing collar and the lapel: how far up the collar a point lies, which points are lapel, which are neck and the inside of the collar"""
    x, y, z = V.T; az = np.abs(np.degrees(np.arctan2(x, z+.060))); r = np.hypot(x, z+.060); rc, yc = np.interp(az, CAZ, CR), np.interp(az, CAZ, CY); th = np.radians(np.interp(az, CAZ, [90, 90, 85, 80, 70, 55, 48, 47, 50, 48, 52, 58, 60])); lap = (r > rc) & (np.degrees(np.arctan2(y-yc, r-rc)) < np.interp(az, CAZ, [12, 12, 12, 12, 12, 22, 36, 37, 35, 28, 28, 28, 28])) & (az > 34)
    return (r-rc)*np.cos(th)+(y-yc)*np.sin(th), lap, (r < np.interp(az, [0, 50, 75, 100, 130, 155, 180], [.100, .088, .078, .072, .058, .050, .045])+.003) | (r < rc-.004) & (az > 45), az, r
def flat(p, m, rounds):
    """smooths the masked points of a part (0 to 1 each)"""
    A = p.links(); d = 1/np.maximum(np.asarray(A.sum(1)).ravel(), 1)[:, None]; m = np.asarray(m, float)[:, None]; V = p.P
    for _ in range(rounds): V = V*(1-.6*m)+.6*m*d*(A@V)
    p.P = V
RED = (.620, .070, .085); s_, lap, inn, az, r = fold(hd.P); q = kinds(hd); m = hd.soften((az > 92) & (r > np.where(hd.P[:, 1] > 1.468, np.interp(az, [92, 130, 180], [.128, .100, .085]), .085)) & (hd.P[:, 1] > 1.452) & ((hd.P[:, 1] < 1.503) | (np.linalg.norm((hd.P-EC)/ER, axis=1) > 1.16) & (hd.P[:, 1] < 1.53)) & (s_ > .045), 3); paint_(hd, np.clip(m*1.6, 0, 1), RED); flat(hd, m, QU(60))          # the hair had left its marks on the edge behind her neck
x, y, z = hd.P.T; m = hd.soften((y > 1.470) & (y < 1.515) & (z < -.125) & (r > .078) & (x > -.105) & (x < .060) & (m > .02), 6); flat(hd, np.clip(m*1.5, 0, 1), 420)          # and a fold on the right of it, which only much smoothing undoes
s_, lap, inn, az, r = fold(hd.P); lp = twin(hd, 'collar', 1900, 1.5); F.parts.append(lp); low = np.minimum(np.interp(az, [0, 30, 60, 75], [1.356, 1.356, 1.362, 1.374]), 1.3455+1.6*hd.P[:, 0]**2); up = hd.P[:, 1];          # just below the edge of the shirt, see neckline()
lp.drop(~lap & ((s_ > np.where(az > 86, .011, .004)) | (az > 36) & (az < 86) | inn & (up > low))); lp.drop(crumbs(lp, 900)); e, on_, _, a_, _ = fold(lp.P); lp.P -= lp.normals(lp.P, 2)*(.0018*step(e, .0005, .006)*(a_ > 80)*~on_)[:, None]          # behind her it reaches a centimetre up inside the standing collar, or one sees through between the two when she runs
x, y, z = lp.P.T; q = kinds(lp); m = (np.abs(np.degrees(np.arctan2(x, z+.060))) < 42) & (y < 1.375) & (np.hypot(x, z+.060) < .128) & (y > 1.27); red_ = lp.soften(q['red'] & m, 2) > .45; skin_ = lp.grow(q['skin'] & m & (y > 1.352), q['skin'] & m & (y > 1.345)); paint_(lp, lp.soften(m & ~red_ & ~skin_ & (np.abs(x) < np.interp(y, [1.28, 1.375], [.012, .100])), 1), (.155, .135, .160)); far_ = np.hypot(r-np.interp(az, CAZ, CR), up-np.interp(az, CAZ, CY)); n_ = hd.normals(hd.P, 10); tongue = lap & (az > 78) & (far_ < .013) & (n_[:, 1] > .10); hd.P = hd.P-n_*((.0030+.42*far_)*step(far_, .0005, .004)*tongue)[:, None]; hd.drop(lap & ~tongue | ~((s_ > -.007) | (az > 33) | inn & (up > low-.009))); hd.drop(crumbs(hd, 300))          # the standing collar runs on a little way below the lapel, as sewn cloth does, or with fewer triangles a slit opens between the two
def inner(p):
    """the sculpt's throat and chest are a hollow shell, two skins a millimetre apart, and with fewer triangles they would cut through each other. Which points belong to the one inside"""
    x, y, z = p.P.T; r = np.hypot(x, z+.060); n = p.normals(p.P, 4); return (y-(1.3986-.252*z-.038*x) < -.0115) & (r < .145) & (z > -.075) & (np.abs(x) < .095) & ~p.grow(kinds(p)['red'] & (r > .10), kinds(p)['red']) & ((n[:, 0]*x+n[:, 2]*(z+.060))/r*.6+n[:, 1]*.8 < -.10)
for p in (hd, lp): m = p.soften(inner(p), 2) > .5; say('inner skin of the', p.name, int(m.sum())); p.drop(m); p.drop(crumbs(p, 300))
# where throat and shirt overlap, each dives under the other at its own end, so they meet in one line instead of a zigzag
for p, up_ in ((hd, -1), (lp, 1)): x, y, z = p.P.T; t = (y-(1.3410+1.6*x*x))/.0045; p.P -= p.normals(p.P, 3)*(.0032*step(up_*t, -1, 1)*step(np.abs(x), .080, .068)*step(z, -.03, -.015)*(np.hypot(x, z+.060) < .130)*(y < 1.372)*(1-p.soften(kinds(p)['red'], 2)))[:, None]
WINE = v3(.300, .040, .050); L = sorted(loops(lp.F), key=lambda l: -len(l)); top = max((l for l in L if len(l) > 90), key=lambda l: lp.P[l][:, 1].mean()); say('open edges of the collar', [(len(l), lp.P[l].mean(0).round(3).tolist()) for l in L if len(l) > 7])
for l in L:
    if l is top: rim_ = cKDTree(lp.P[l]); new = well_ = lid(lp, l, 9, 200, WINE, .016, 7); k = step(rim_.query(lp.P[new])[0], .0, .045)[:, None]; lp.tint[new, :3] = lp.col[new] = WINE*(1-.80*k)          # looking down past her chin she sees into a dark collar, not into herself
    elif len(l) > 60 and np.ptp(lp.P[l][:, 2]) > .12: hem(lp, l, lambda V: np.stack([-.10*V[:, 0], -.026+.014*step(V[:, 2], .02, .05), -.10*(V[:, 2]+.06)-.020*step(V[:, 2], 0, .03)], 1), 2)          # and the lapel reaches on down into the jacket
    elif 3 < len(l) < 40: lid(lp, l, 3, 40)
# that dark skin lies under the skin of her neck and shoulders, and the jacket's own skin under both
j_ = np.nonzero(kinds(hd)['skin'] & (hd.P[:, 1] < 1.44))[0]; n_ = hd.normals(hd.P, 3)[j_]; tr = cKDTree(hd.P[j_]); free = step(rim_.query(lp.P[well_])[0], .001, .010)
for _ in range(6): e, j = tr.query(lp.P[well_]); off = ((lp.P[well_]-hd.P[j_[j]])*n_[j]).sum(1); lp.P[well_] -= n_[j]*(np.clip(off+.013, 0, .02)*(e < .040)*free)[:, None]; flat(lp, np.isin(np.arange(len(lp.P)), well_)*1., 3)
say('the dark skin lies under hers by', np.percentile(off, [2, 50, 98]).round(4)); e, j = cKDTree(lp.P[well_][:, [0, 2]]).query(b.P[film][:, [0, 2]]); b.P[film, 1] = np.where(e < .012, np.minimum(b.P[film, 1], lp.P[well_[j], 1]-.007), b.P[film, 1])
far_ = np.ones(len(b.P), bool); far_[film] = False; e = cKDTree(b.P[far_]).query(b.P[film])[0]; b.P[film] -= b.normals(b.P, 3)[film]*(.011*step(e, .001, .018))[:, None]          # the jacket's own skin under all this sinks a little, or it peeks through the shirt
n_ = lp.normals(lp.P, 2); e, j = cKDTree(lp.P).query(b.P); off = ((b.P-lp.P[j])*n_[j]).sum(1); dark_ = lp.soften((lp.tint[:, 3] > .5) & (lp.tint[:, 0] < .2), 1); m = b.soften((e < .014) & (off > -.003) & (dark_[j] > .5) & (np.abs(b.P[:, 0]) < .070) & (b.P[:, 2] > 0) & (b.P[:, 1] > 1.29), 1); b.P -= n_[j]*((off+.005)*np.clip(m*1.6, 0, 1)*(off > -.005))[:, None]; say('peeked through the shirt', int((m > .5).sum()))
# the lapel: how far out it reaches on each side, how wide its golden border is
RIM = {}
for sg in (1, -1):
    x, y, z = lp.P.T; az = np.degrees(np.arctan2(x*sg, z+.060)); r = np.hypot(x, z+.060); g_ = np.arange(24, 181, 3.); w = [r[(np.abs(az-a) < 2.4) & (y > 1.30)] for a in g_]; RIM[sg] = (g_, gaussian_filter1d(np.array([np.percentile(q, 99.6) for q in w]), .8, mode='nearest'))
far_out = lambda P: (lambda az, r: np.where(P[:, 0] > 0, np.interp(az, *RIM[1]), np.interp(az, *RIM[-1]))-r)(np.degrees(np.arctan2(np.abs(P[:, 0]), P[:, 2]+.060)), np.hypot(P[:, 0], P[:, 2]+.060))
# behind her the sculpt laid the lapel in a little ledge: gone, and which side of it is the upper one goes by the cloth as a whole
az = np.degrees(np.arctan2(np.abs(lp.P[:, 0]), lp.P[:, 2]+.060)); flat(lp, step(az, 84, 100)*step(far_out(lp.P), .021, .028)*(lp.P[:, 1] > 1.33)*~np.isin(np.arange(len(lp.P)), well_), QU(90)); wide_ = lp.normals(lp.P, 60)[:, 1]
# under the lapel one could look right past her neck: a band of dark cloth stands there, round the back from shoulder to shoulder. And a red strip lies under the fold, where the two collars part a little in every stride
def band(a, b, out, paint):
    """cloth between two rows of points of the same number. out: a point it turns its back on"""
    n = len(a); o = len(lp.P); i = np.arange(n-1); F_ = np.concatenate([np.stack([i, i+1, i+n], 1), np.stack([i+n, i+1, i+n+1], 1)]); V = np.r_[a, b]; t = V[F_]; m = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); F_ = F_[:, ::-1] if ((t.mean(1)-out)*m).sum() < 0 else F_; return more(lp, cKDTree(lp.P).query(V)[1], V, F_+o, paint)
round_ = lambda f, r, y: np.stack([np.sin(f)*r, np.broadcast_to(y, f.shape), -.060+np.cos(f)*r], 1); f_ = np.radians(np.linspace(58, 302, 37)); r_ = np.where(np.cos(f_) > 0, .080, .055*np.cos(f_)**2+.080*np.sin(f_)**2); neck_ = band(round_(f_, r_, 1.355), round_(f_, r_, 1.425), v3(0, 1.39, -.060), v3(.300, .035, .045)); sheet_ = np.concatenate([round_(f_, r_, y) for y in np.linspace(1.355, 1.425, 24)])
fold_ = []
for sg in (1, -1): g_ = np.linspace(45, 85, 11); rr, yy, f_ = np.interp(g_, CAZ, CR), np.interp(g_, CAZ, CY), np.radians(g_)*sg; fold_ += [band(round_(f_, rr-.006, yy+.004), round_(f_, rr+.018, yy-.007), v3(0, 1.20, -.060), RED)]
fold_ = np.concatenate(fold_); wide_ = np.r_[wide_, np.zeros(len(neck_)), np.ones(len(fold_))]
# ---- what is cut and forged: the star on her chest, the ring that holds her hair
GOLD = v3(.930, .640, .190); LAMP = unit(v3(-.40, .78, .48))
def forged(name, V, T, tris, texel, c): p = part(name, V, T, tris, texel, 1.); p.mr = np.tile(np.float32([.5, .30, 1.]), (8, 8, 1)); p.met[:] = 1; p.rou[:] = .30; p.tint = np.c_[np.clip(c, 0, 1), np.ones(len(V))].astype(np.float32); p.col = np.clip(c, 0, 1); F.parts.append(p); return p
def gem(name, at, up, out, tips, high, deep, bend=0., texel=1.3):
    """a cut star: flat facets from its middle down to the outline `tips` (x, y), every facet with points of its own, so the edges stay sharp. bend: how far its sides lean back round the body"""
    up, out = unit(v3(*up)), unit(v3(*out)); side = np.cross(up, out); tips = np.array(tips, float); n = len(tips); lay = lambda x, y, z: v3(*at)+x*side+y*up+(z-bend*x*x)*out; f = []
    for i in range(n): a, b_ = tips[i], tips[(i+1) % n]; A0, B0, A1, B1 = lay(*a, 0), lay(*b_, 0), lay(*a*.94, -deep), lay(*b_*.94, -deep); C0, C1 = lay(0, tips[:, 1].mean()*.6, high), lay(0, 0, -deep); f += [(C0, A0, B0), (A0, A1, B1), (A0, B1, B0), (C1, B1, A1)]
    V = np.array(f).reshape(-1, 3); T = np.arange(len(V)).reshape(-1, 3); m = lay(0, 0, -deep*.4); nn = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]); flip = (nn*(V[T].mean(1)-m)).sum(1) < 0; T[flip] = T[flip][:, ::-1]; nn = unit(np.where(flip[:, None], -nn, nn)); k = np.clip(nn@LAMP, 0, 1); c = np.stack([np.interp(k, [0, .5, 1], q) for q in ((.690, .930, 1.), (.360, .630, .880), (.070, .165, .480))], 1); p = forged(name, V, T, len(T)+9, texel, np.repeat(c, 3, 0)[np.argsort(T.ravel(), kind='stable')]); p.cut = True; return p
star = gem('star', (.0015, 1.3215, .0735), (0, .835, -.55), (0, .55, .835), [(0, .066), (.017, .020), (.050, .002), (.018, -.020), (0, -.052), (-.018, -.020), (-.050, .002), (-.017, .020)], .017, .010, 1.5, 1.6)
def torus(at, axis, R, ra, rb, n, m):
    """ra: half as thick as it is, rb: half as high"""
    axis = unit(v3(*axis)); u = unit(np.cross(axis, v3(0, .2, 1))); w = np.cross(axis, u); a, b_ = [q.ravel() for q in np.meshgrid(np.arange(n)*2*np.pi/n, np.arange(m)*2*np.pi/m, indexing='ij')]; d = np.cos(a)[:, None]*u+np.sin(a)[:, None]*w; V = v3(*at)+(R+ra*np.cos(b_))[:, None]*d+(rb*np.sin(b_))[:, None]*axis; i, j = [q.ravel() for q in np.meshgrid(np.arange(n), np.arange(m), indexing='ij')]; k = lambda i, j: (i % n)*m+j % m; T = np.concatenate([np.stack([k(i, j), k(i+1, j), k(i+1, j+1)], 1), np.stack([k(i, j), k(i+1, j+1), k(i, j+1)], 1)]); nn = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]); mid = v3(*at)+R*d; T = T if (nn*(V[T].mean(1)-mid[T[:, 0]])).sum() > 0 else T[:, ::-1]; return V, T, np.cos(b_), np.sin(b_)
V, T, co, si = torus(RC+.004*RA, RA, .0485, .0105, .0155, 26, 10); ring = forged('ring', V, T, 520, 1.2, GOLD*(.72+.34*np.clip(si, -1, 1)+.10*np.clip(co, 0, 1))[:, None]+v3(.16, .15, .10)*(np.clip(.8*si+.5*co, 0, 1)**8)[:, None])
# ---- her tail of hair: nine locks out of the ring, up, over and down to a point just above her knees. C: its middle line, half as wide and half as thick
TP = np.array([(.0045, 1.722, -.0805), (.0065, 1.768, -.096), (.006, 1.818, -.124), (.003, 1.846, -.168), (0, 1.824, -.224), (0, 1.745, -.258), (0, 1.60, -.270), (0, 1.40, -.274), (0, 1.20, -.272), (0, 1.00, -.266), (0, .80, -.256), (0, .62, -.246)]); q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(TP, axis=0), axis=1))]; TL = q[-1]; way_ = smooth_(q/TL, TP); say('her hair is', round(TL, 2), 'long')
broad = smooth_([0, .035, .10, .17, .27, .40, .60, .78, .90, 1], [.034, .040, .085, .108, .098, .086, .074, .064, .044, .012]); thick_ = smooth_([0, .035, .10, .17, .27, .40, .60, .78, .90, 1], [.034, .038, .044, .048, .052, .050, .046, .040, .028, .010])
def course(s): C = way_(s); T_ = unit(way_(np.clip(s+.004, 0, 1))-way_(np.clip(s-.004, 0, 1))); return C, np.cross(np.tile([1., 0, 0], (len(s), 1)), T_)
LOCKS = [(-1., 1, .90), (-.52, 1, .955), (.02, 1, 1.), (.50, 1, .97), (1., 1, .915), (-.96, -1, .80), (-.34, -1, .90), (.32, -1, .93), (.96, -1, .84), (0, 0, .70)]          # where each lies across, outside or inside of the bend, where it ends. The last one fills the middle
def lock(i, s): u, o, e = LOCKS[i]; b_, t_ = broad(s), thick_(s); r = (b_*(.262-.018*(i % 2)) if o > 0 else b_*.235 if o else np.minimum(b_*.55, t_*.62))*np.clip((e-s)/.13, 0, 1)**.62+.0015; sway = .06*np.sin(s*11+i*2.1)*step(s, .15, .4); return (u+sway*(abs(u) < .9))*(b_-r), (o*(1-.50*u*u*(o > 0)))*np.maximum(t_-r, 0)+(.007 if i == 2 else .003 if i == 1 else 0)*step(s, .04, .12)*(1-step(s, .5, .9)), r
st_ = np.linspace(0, 1, 46); Cs, Ns = course(st_); rods_ = []
for i in range(len(LOCKS)):
    u, v, r = lock(i, st_); q = Cs+u[:, None]*v3(1, 0, 0)+v[:, None]*Ns; on = st_ <= LOCKS[i][2]+1e-6; rods_.append([(q[k], q[k+1], r[k], r[k+1]) for k in range(len(st_)-1) if on[k+1]])
near_ = cKDTree(Cs)
def tailshape(P):
    d = None; j = near_.query(P)[1]          # only the stretch of hair around each point counts
    for R_ in rods_:
        e = np.full(len(P), 9.)
        for k in range(-3, 3): i = np.clip(j+k, 0, len(R_)-1); a, b_, ra, rb = (np.array([q[c] for q in R_])[i] for c in range(4)); w = b_-a; t_ = np.clip(((P-a)*w).sum(1)/(w*w).sum(1), 0, 1); e = np.minimum(e, np.linalg.norm(P-a-t_[:, None]*w, axis=1)-(ra+(rb-ra)*t_))
        d = e if d is None else melt(d, e, .0030)
    return d
V, T = sculpt(tailshape, (-.135, .59, -.36), (.135, 1.92, -.03), .0085 if figure.QUICK else .0050); tl = part('tail', V, T, 2300, 1.0, .9); F.parts.append(tl); tl.col[:] = tl.tint = None; tl.col = np.tile(np.float32([.09, .075, .11]), (len(V), 1)); s_ = cKDTree(way_(np.linspace(0, 1, 500))).query(tl.P)[1]/499; say('tail', len(T), 'faces')
stop('top')
# CUT 2
# ==== the skirt. The painted patterns of the sculpt are smeared, so all four panels are made anew, in the shape the old ones had
X, Y, Z = b.P.T; ax = np.abs(X); h, sa, v = b.hsv(); teal = (h > .40) & (h < .62) & (sa > .22); say('dark legs', np.percentile(v[(Y > .84) & (Y < .90) & (np.hypot(ax-.105, Z+.02) < .10)], [1, 50, 99]).round(3), 'lining', np.percentile(v[(Y > .84) & (Y < .88) & (ax > .205)], [1, 50, 99]).round(3))
cloth = (Y < 1.078) & (Y > .765) & (ax < .29) & (v > .235) & ~teal; cloth = b.grow(cloth & (Y < .86) & (np.hypot(ax-.105, Z+.02) > .13), cloth); cloth = b.soften(cloth, 2) > .35; b.drop(cloth); b.drop(crumbs(b, 2500))
X, Y, Z = b.P.T; ax = np.abs(X); lab, n = b.pieces(); legs = np.isin(lab, [i for i in range(len(n)) if b.P[lab == i, 1].min() < .5]); b.drop(legs & (Y > .988)); b.drop(crumbs(b, 900))
TEAL, CRIM = v3(.030, .300, .290), v3(.560, .035, .045)
for l in sorted(loops(b.F), key=lambda l: -len(l)):
    c, w = b.P[l].mean(0), np.ptp(b.P[l], 0); say('open', len(l), c.round(3), 'wide', w.round(3))
    if len(l) < 4: continue
    if c[1] > 1.03: lid(b, l, 8, 120, TEAL*.35, -.022, 11)          # up inside her belt
    else: lid(b, l, 16 if len(l) > 90 else 4, 260, None, -.016 if len(l) > 90 else 0, 13 if len(l) > 90 else 0)          # her hips under the skirt
stop('hips', b)
# the old clasp was a smeared lump. The belt runs on underneath it, as flat as it is beside it
X, Y, Z = b.P.T; ax = np.abs(X); yb = np.arange(1.070, 1.1401, .004); zb = np.array([(lambda q: np.percentile(q, 60) if len(q) > 3 else np.nan)(Z[(np.abs(Y-y_) < .004) & (Z > .045) & (ax > .043) & (ax < .060)]) for y_ in yb]); ok = np.isfinite(zb); zb = gaussian_filter1d(np.interp(yb, yb[ok], zb[ok]), 1., mode='nearest'); m = step(ax, .058, .046)*step(Y, 1.074, 1.082)*step(Y, 1.136, 1.126)*(Z > .045); b.P[:, 2] = Z*(1-m)+np.minimum(Z, np.interp(Y, yb, zb)+.0035*(1-(ax/.055)**4))*m
t_ = np.radians(90+36*np.arange(10)); r_ = np.where(np.arange(10) % 2, .0315, .0690); clasp = gem('clasp', (0, 1.1395, .0775), (0, 1, 0), (0, 0, 1), np.c_[r_*np.cos(t_), r_*np.sin(t_)], .021, .012, 3.2, 1.6)
# the outline of the skirt at every height, as it was: half as wide, how far in front and behind of its middle line
SY = [.750, .790, .820, .900, .970, 1.010, 1.040, 1.070, 1.090]; SHAPE = smooth_(SY, np.c_[[.268, .258, .249, .218, .185, .158, .136, .106, .090], [.238, .228, .220, .197, .175, .159, .146, .128, .114], [.171, .164, .160, .146, .128, .114, .100, .083, .070]]); SZ = -.045
def rim(a, y): q = SHAPE(np.clip(y, .75, 1.09)); s, c = np.abs(np.sin(a)), np.cos(a); n = 2.2+.8*step(c, .2, -.2); return ((s/q[..., 0])**n+(np.abs(c)/np.where(c > 0, q[..., 1], q[..., 2]))**n)**(-1/n)
def onskirt(a, y, off=0.):
    """a place on the skirt: a runs round her from straight ahead to her left"""
    g = lambda a, y: (lambda r: np.stack([r*np.sin(a), y, SZ+r*np.cos(a)], -1))(rim(a, y)); n = np.cross(g(a+.01, y)-g(a-.01, y), g(a, y+.002)-g(a, y-.002)); return g(a, y)+unit(-n if n.reshape(-1, 3)[0]@(g(a, y).reshape(-1, 3)[0]-v3(0, 1, SZ)) < 0 else n)*np.asarray(off)[..., None]
GA, GY = np.linspace(-.05, np.pi+.05, 640), np.linspace(.75, 1.09, 170); g_ = onskirt(*np.meshgrid(GA, GY), np.zeros((170, 640)))
ARC = np.concatenate([np.zeros((170, 1)), np.cumsum(np.linalg.norm(np.diff(g_, axis=1), axis=2), 1)], 1); ARC -= np.array([np.interp(0, GA, r) for r in ARC])[:, None]; UPS = np.concatenate([np.zeros((1, 640)), np.cumsum(np.linalg.norm(np.diff(g_, axis=0), axis=2), 0)], 0); arc_, ups_ = (RegularGridInterpolator((GY, GA), q, bounds_error=False, fill_value=None) for q in (ARC, UPS))
down = lambda y: np.maximum(1.045-np.asarray(y, float), -.05); inner_ = lambda y: .066+.19*down(y); outer_ = lambda y: .058+.195*down(y)+.552*down(y)**2          # the edges of the white panels and of the red ones, from her middle
def angle(x, y, back):
    """where the skirt is x wide at the height y, in front or behind"""
    s = np.linspace(0, np.pi/2, 200); a = np.pi-s if back else s; w = rim(a[:, None], np.asarray(y)[None])*np.sin(a)[:, None]; return np.array([np.interp(x_, w[:w[:, j].argmax()+1, j], a[:w[:, j].argmax()+1]) for j, x_ in enumerate(np.asarray(x))])
PAN = {}; YT = 1.086; EDGE = .0140; SKY = np.linspace(.76, 1.09, 100); A_in = {s: angle(inner_(SKY), SKY, s) for s in (False, True)}; A_out = {s: angle(outer_(SKY), SKY, s) for s in (False, True)}
def sides(kind, y):
    """arc of the panel's two edges at a height, counted from straight ahead"""
    q = lambda a: arc_(np.c_[np.ravel(y), np.interp(np.ravel(y), SKY, a)]); return (q(A_out[False]), q(A_out[True])) if kind == 'side' else (q(A_in[kind == 'back']),)*2
def hemline(kind, t): return .7955+.0165*(1-t*t) if kind == 'side' else .7885+.0040*t*t
def panel(name, kind, sg, tris):
    """one panel of cloth with a raised golden border that is folded over. sg: which side of her"""
    ds = np.array([0, .0012, .0032, .0110, .0128, .0148]); nm = 44 if kind == 'side' else 26; k = len(ds); nv = 60; back = kind == 'back'; out = []; info = []
    for j in range(nv+k+1):
        fold = j == nv+k; j_ = min(j, nv+k-1); row = []
        for c in range(-1, 2*k+nm+1):
            c_ = min(max(c, 0), 2*k+nm-1); f = ds[c_] if c_ < k else -ds[2*k+nm-1-c_] if c_ >= k+nm else None; row.append((c in (-1, 2*k+nm), f, (c_-k+1)/(nm+1)))
        hd_ = None if j_ < nv else ds[::-1][j_-nv]; info.append((fold, hd_, j_/nv, row))
    P_, D_, O_ = [], [], []
    for fold, hd_, v, row in info:
        # across first: where each column stands along the arc, at the height it will have
        t = np.array([(-1. if f >= 0 and i < len(row)/2 else 1.) if f is not None else 2*m-1 for i, (_, f, m) in enumerate(row)]); yh = hemline(kind, t); y = yh+hd_*.92 if hd_ is not None else YT+(yh+ds[-1]*.92-YT)*v
        for _ in range(3):
            lo, hi = sides(kind, y); lo = lo if kind == 'side' else (-lo if not back else lo); hi = hi if kind == 'side' or not back else None
            if back: mid = arc_(np.c_[y, np.full(len(y), np.pi)]); lo, hi = lo, 2*mid-lo
            s = np.array([(lo[i]+f if i < len(row)/2 else hi[i]+f) if f is not None else (lo[i]+ds[-1])*(1-m)+(hi[i]-ds[-1])*m for i, (_, f, m) in enumerate(row)]); t = 2*(s-lo)/(hi-lo)-1; yh = hemline(kind, t); y = yh+hd_*.92 if hd_ is not None else YT+(yh+ds[-1]*.92-YT)*v
        mir = np.sign(s) if kind == 'front' else np.where(back & (s > (lo+hi)/2), -1, 1); s_ = np.abs(s) if kind == 'front' else np.where(mir < 0, lo+hi-s, s); a = np.array([np.interp(q, arc_(np.c_[np.full(300, y_), np.linspace(0, np.pi, 300)]), np.linspace(0, np.pi, 300)) for q, y_ in zip(s_, y)])
        d = np.minimum(np.minimum(s-lo, hi-s), 9 if hd_ is None else hd_); edge = np.array([r[0] for r in row]) | fold; o = np.where(edge, -.0058, -.0018*step(d, .0030, 0)+.0030*step(d, 0, .0030)*step(d, .0142, .0118)); top = step(y, 1.030, 1.052); lay = .0022-.0125*top if kind == 'side' else -.0085*step(y, .84, .93)-.0070*top; q = onskirt(a, y, o+lay); q[:, 0] *= mir if kind != 'side' else sg; P_.append(q); D_.append(d); O_.append(edge)
    n = len(P_[0]); V = np.concatenate(P_); g = lambda j, i: j*n+i; i, j = np.meshgrid(np.arange(n-1), np.arange(len(P_)-1)); i, j = i.ravel(), j.ravel(); T = np.concatenate([np.stack([g(j, i), g(j+1, i), g(j+1, i+1)], 1), np.stack([g(j, i), g(j+1, i+1), g(j, i+1)], 1)]); nn = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]); T = T if (nn*(V[T].mean(1)-v3(0, 1.0, SZ))).sum() > 0 else T[:, ::-1]
    d = np.concatenate(D_); p = part(name, V, T, tris, 1.30, .9); gold = (d[T] < EDGE).all(1); p.mr[:, :4] = [.5, .34, 1.]; p.mr[:, 4:] = [.5, .80, 0.]; p.C[:] = np.where(gold, .20, .80)[:, None, None]; p.met[:] = d < EDGE; p.col[:] = .5; p.tint = np.tile(np.float32([.5, .5, .5, 1]), (len(V), 1)); F.parts.append(p); PAN[name] = (kind, sg); return p
sk = [panel('skirt_f', 'front', 1, 230), panel('skirt_b', 'back', 1, 200), panel('skirt_l', 'side', 1, 330), panel('skirt_r', 'side', -1, 330)]
def cloth_(name, P):
    """where a place on a panel lies: across from the panel's middle, up from its hem, how far from its nearest edge, all in metres along the cloth"""
    kind, sg = PAN[name]; x, y = P[:, 0]*(sg if kind == 'side' else 1), np.clip(P[:, 1], .755, 1.088); a = np.arctan2(np.abs(x) if kind != 'side' else x, P[:, 2]-SZ); s = arc_(np.c_[y, a]); lo, hi = sides(kind, y)
    if kind == 'side': mid, half = (lo+hi)/2, (hi-lo)/2; u = s-mid
    elif kind == 'front': u, half = s*np.sign(x), lo
    else: mid = arc_(np.c_[y, np.full(len(y), np.pi)]); u, half = (mid-s)*-np.sign(x), mid-lo
    t = np.clip(u/half, -1, 1); yh = hemline(kind, t); h = ups_(np.c_[y, a])-ups_(np.c_[yh, a]); return u, h, np.minimum(half-np.abs(u), h), half
# ---- what is painted on it: rockets bursting on the red panels, rays over red clouds on the white ones
def ink(d, w=.00045): return np.clip(.5-d/(2*w), 0, 1)
def stroke(p, c, ang, r0, r1, w0, w1): a = np.radians(ang); q = p-np.array(c); u, v = q@[np.cos(a), np.sin(a)], q@[-np.sin(a), np.cos(a)]; k = np.clip((u-r0)/(r1-r0), 0, 1); return np.hypot(u-(r0+(r1-r0)*k), v)-(w0+(w1-w0)*k)
def burst(p, c, R, n, turn=0., long=(1., .74)): return np.min([stroke(p, c, turn+360*i/n, R*(.30 if i % 2 == 0 else .36), R*long[i % len(long)], .0007, .00235*(R/.046)**.7) for i in range(n)], 0)
ROSE, SNOW, SUN = v3(.640, .040, .050), v3(.880, .850, .815), v3(.930, .640, .200)
def paintcloth(name, P):
    """the colour of every place on a panel"""
    kind, sg = PAN[name]; u, h, d, half = cloth_(name, P); p = np.stack([u, h], 1); put = lambda c, m, k: c*(1-m[:, None])+k*m[:, None]
    if kind == 'side':
        c = np.tile(ROSE, (len(P), 1)); q = np.minimum.reduce([burst(p, (-.172, .078), .050, 14, 6), burst(p, (.168, .066), .046, 13, 0), burst(p, (.004, .128), .032, 11, 10), burst(p, (-.066, .052), .022, 9, 0), burst(p, (.078, .045), .019, 9, 15)]); c = put(c, ink(q), SUN)
    else:
        c = np.tile(SNOW, (len(P), 1)); o = (0, .018)
        for ang, r0, r1, w0, w1, col in ((121, .050, .104, .0014, .0060, SUN), (100, .049, .074, .0012, .0034, SUN), (80, .050, .126, .0014, .0060, SUN), (59, .049, .082, .0012, .0036, SUN), (41, .053, .102, .0014, .0052, SUN), (149, .053, .100, .0014, .0054, ROSE)): c = put(c, ink(stroke(p, o, ang, r0, r1, w0, w1)), col)
        ball = lambda x, y, r: np.hypot(u-x, h-y)-r
        for s in (-1, 1): c = put(c, ink(ball(s*.104, .012, .0285)), ROSE); c = put(c, ink(ball(s*.055, .008, .0395)), SNOW); c = put(c, ink(ball(s*.055, .008, .0365)), ROSE); c = put(c, ink(np.abs(ball(s*.055, .008, .0245))-.0013+.0016*step(h, .030, .016)), SNOW)
        c = put(c, ink(ball(0, .012, .0360)), SNOW); c = put(c, ink(ball(0, .012, .0330)), ROSE)
    c = c*(1-.34*np.exp(-((d-EDGE-.0011)/.0011)**2)*(d > EDGE-.001))[:, None]; b_ = ink(d-EDGE, .0006); g = SUN*(1.02+.10*np.exp(-((d-.0045)/.0025)**2)-.20*step(d, .0100, .0140)-.18*step(d, .0016, -.001))[:, None]; return c*(1-b_[:, None])+g*b_[:, None]
if os.environ.get('STOP') == 'skirt':          # a look at the paint on the fine mesh
    for p in sk: p.tint[:, :3] = np.clip(paintcloth(p.name, p.P), 0, 1)
stop('skirt')
# CUT 3
# ==== the staff: a festival rocket with a horn that carries a lantern. The shaft is longer than it was sculpted and the rocket smaller, and the lantern hangs outside
names_ = lambda: [*BONES, *[q[0] for q in F.bones]]; F.bone('scalp', 'Head', F.D['Head']); F.bone('nape', 'spine_03', F.D['neck_01']); gp = F.at(g, 'hand_r'); F.bone('weapon', 'hand_r', gp); W3 = 'weapons/w_tamaya.glb'; M0 = upright(W3)[0]; M = upright(W3, pole=lambda S: S[:, 1] < S[:, 1].min()+.42*np.ptp(S[:, 1]))[0]; st = F.add('staff', W3, 1900, texel=1.25, bone='weapon'); q0 = st.S@M0.T; q = st.S@M.T
m = (q[:, 2] < q[:, 2].min()+.40*np.ptp(q[:, 2])); q[:, :2] -= (q[m, :2].min(0)+q[m, :2].max(0))/2; lamp_ = (q0[:, 0] > .002) & (q0[:, 2] < .3225) & (q0[:, 2] > .146) & ~((q0[:, 2] > .285) & (q0[:, 0] < .035)); lo, hi = q[:, 2].min(), q[:, 2].max(); say('staff', q.min(0).round(3), q.max(0).round(3), 'lantern', int(lamp_.sum()), q[lamp_].min(0).round(3), q[lamp_].max(0).round(3))
ZS, ZG = lo+np.array([0, .045, .240, .268, .440, hi-lo]), np.array([-.66, -.606, -.215, -.181, .400, 1.03]); K = (ZG[-1]-ZG[-2])/(ZS[-1]-ZS[-2]); say('rocket', round(float(K), 2), 'times as large'); q[:, 2] = np.interp(q[:, 2], ZS, ZG); q[:, :2] *= -K; st.P = q+gp; st.thin = True
CO = v3(-.1465, .0728, .8375); used = st.drop((np.hypot(q[:, 0]-CO[0], q[:, 1]-CO[1]) < .022) & (q[:, 2] > .8088) & (q[:, 2] < .8515) & (st.hsv()[2] < .36)); lamp_ = lamp_[used]          # the sculpt's own cords are as thin as a hair and would not survive the reduction
for l in loops(st.F):
    if len(l) > 3: n_ = len(st.P); lid(st, l, 3, 30); lamp_ = np.r_[lamp_, st.P[n_:, 2]-gp[2] < .83]
q = st.P-gp
def cords():
    """three cords from the rim of the lantern up to a knot, and from there on into the horn"""
    V, T = [], []
    for i in range(6):
        a = np.radians(120*i+35); up = i > 2; A = CO+v3(0, 0, .0015 if up else -.0015); B = CO+v3(.0100*math.cos(a), .0100*math.sin(a), .0165) if up else v3(CO[0]+.0158*math.cos(a), CO[1]+.0158*math.sin(a), .8062); d = unit(B-A); u = unit(np.cross(d, v3(.3, .2, 1))); w = np.cross(d, u); o = len(V)
        for c in (A, B): V += [c+.0019*(math.cos(t)*u+math.sin(t)*w) for t in np.radians([0, 120, 240])]
        T += [t for k in range(3) for t in ((o+k, o+(k+1) % 3, o+3+(k+1) % 3), (o+k, o+3+(k+1) % 3, o+3+k))]
    o = len(V); V += [CO+v3(*q_)*.0036 for q_ in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1.1), (0, 0, -1.1))]; T += [t for k in range(4) for t in ((o+k, o+(k+1) % 4, o+4), (o+(k+1) % 4, o+k, o+5))]; return np.array(V), np.array(T)
V, T = cords(); cord = part('cord', V+gp, T, len(T)+9, 1.2, .3); cord.tint = np.tile(np.float32([.170, .055, .060, 1]), (len(V), 1)); cord.col[:] = cord.tint[:, :3]; F.parts.append(cord)
LC = (q[lamp_].min(0)+q[lamp_].max(0))/2; hook = CO+v3(0, 0, .0140); bottom = np.r_[LC[:2], q[lamp_, 2].min()]; h, sa, v = st.hsv(); paper = lamp_ & ~(v < .55) & ~((h > .80) & (h < .95) & (sa > .35)); e = (q-LC)/[.062*K, .062*K, .075*K]; fire = np.clip(1.15-np.linalg.norm(e*[1, 1, .8]+[0, 0, .22], axis=1), 0, 1); st.glow = (st.soften(paper, 2)*(.30+.62*fire)).astype(np.float32); st.tint = np.zeros((len(st.S), 4), np.float32); w = st.soften(paper, 1); st.tint[:, :3] = v3(.930, .170, .055)*(1-fire[:, None])+v3(1., .700, .200)*fire[:, None]; st.tint[:, 3] = w*.88; F.chain('lamp', [gp+hook, gp+bottom], 'weapon', stiff=.05, drag=.12, grav=20., rad=0., kind=1); say('grip', gp.round(3), 'hook', hook.round(3), 'lantern from', bottom.round(3))
# ==== who carries what
b.W = np.asarray(b.W, np.float32); X, Y, Z = b.P.T; AX = np.abs(X); torso = AX < .24; belt = .45*of('pelvis')+.55*of('spine_01'); follow(b, step(Y, 1.000, 1.040)*step(Y, 1.285, 1.205)*step(AX, .215, .185), belt); ownleg(b, (Y < .90) & (AX < .45), X)          # belt and clasp stay stiff
ease(b, np.clip(1.5*np.exp(-(X**2+(Y-.865)**2)/(2*.045**2)), 0, 1), QU(300)); w = step(AX, .345, .455)[:, None]; follow(b, step(AX, .325, .345)*step(AX, .478, .455)*(Y > 1.15), (1-w)*both(X, 'upperarm')+w*both(X, 'lowerarm'));          # the red cuffs sit right on the bend, so arm and cuff turn slowly and together
follow(b, step(Y, .335, .360)*step(Y, .505, .475)*(AX < .40), both(X, 'calf'))
arm = step(AX, .120, .240)[:, None]; col = .50*step(AX, .04, .14)[:, None]*(1-arm); follow(b, step(Y, 1.325, 1.385)*step(AX, .34, .28), arm*both(X, 'upperarm')+col*both(X, 'clavicle')+(1-arm-col)*of('spine_03')); pit = np.exp(-((AX-.165)**2+(Y-1.292)**2)/(2*.052**2)); ease(b, np.clip(pit*1.5, 0, 1), QU(420)); ease(b, step(Y, 1.32, 1.38)*step(AX, .33, .27), QU(120))
AX, Y = np.abs(lp.P[:, 0]), lp.P[:, 1]; az, r = np.degrees(np.arctan2(AX, lp.P[:, 2]+.060)), np.hypot(AX, lp.P[:, 2]+.060); hold = np.maximum(step(r-np.interp(az, CAZ, CR), .002, .042), step(az, 75, 40))[:, None]; arm = .14*step(AX, .110, .195)[:, None]*hold; col = .42*step(AX, .05, .15)[:, None]*(1-arm)*hold;          # along the fold it goes with the standing collar, further out with her shoulders
lp.W = (arm*both(lp.P[:, 0], 'upperarm')+col*both(lp.P[:, 0], 'clavicle')+(1-arm-col)*of('spine_03')).astype(np.float32); star.W = np.tile(of('spine_03'), (len(star.P), 1)).astype(np.float32); clasp.W = np.tile(belt, (len(clasp.P), 1)).astype(np.float32); ring.bone = 'scalp'
def scalp(p, q):
    """q: how much of each point goes with the head. The rest stays on the chest. All of it leaves the picture when she is seen through her own eyes"""
    w = np.zeros((len(p.P), len(names_())), np.float32); w[:, names_().index('scalp')] = q; w[:, names_().index('nape')] = 1-q; p.W = w
x, y, z = hd.P.T; r = np.hypot(x, z+.060); k = kinds(hd); drop_ = (np.abs(x) > .068) & (y > 1.472) & (np.hypot(np.abs(x)-.092, z+.045) < .018); stand = hd.soften((k['red'] | k['gold'] & ~drop_ & (r > .064) & (z < -.02) | (hd.tint is not None) & (hd.tint[:, 3] > .5) & (hd.tint[:, 0] > .5)) & ((y < 1.450) | (r > .118) & ((z < .0) | (np.abs(x) > .080)) | (z < -.035)) & (y < 1.545), 3); stand = np.clip(stand*1.5-.1, 0, 1); hd_q = step(y+.25*(z+.05), 1.405, 1.495)*(1-stand); hd_q = np.where((y > 1.548) | (k['purple'] & (y > 1.40)) | (k['gold'] & (y > 1.455) & drop_), 1, hd_q); scalp(hd, hd.soften(hd_q, 2)); say('collar stands still', int((stand > .5).sum()), 'of', len(x))
# her hair: six links from the top of the bend down
scalp(tl, np.ones(len(tl.P))); hair = F.chain('tail', [(0, 1.800, -.240), (0, 1.620, -.270), (0, 1.420, -.274), (0, 1.200, -.272), (0, .990, -.266), (0, .790, -.255), (0, .600, -.245)], 'Head', stiff=.35, drag=.22, grav=2.4, rad=.09, kind=2); swing(F, tl, step(s_, .135, .200)[:, None].astype(np.float32), [hair])
# her skirt: two runs over the thighs in front, two at each side, one behind
at_ = lambda a, ys, o=0.: [onskirt(np.radians([a]), np.array([y_]), np.array([o]))[0] for y_ in ys]; tabs = [F.chain('tab'+n, [(sg*.055, 1.050, .100), (sg*.058, .925, .140), (sg*.064, .790, .180)], 'pelvis', stiff=.42, drag=.12, grav=1., rad=.060, kind=4) for n, sg in (('l', 1), ('r', -1))]; flaps = {sg: [F.chain('flp'+('l' if sg > 0 else 'r')+n, [p*[sg, 1, 1] for p in at_(a, (1.050, .925, .800))], 'pelvis', stiff=.52, drag=.11, grav=.9, rad=.025) for n, a in (('a', 58), ('b', 118))] for sg in (1, -1)}; rear = F.chain('rear', at_(180, (1.050, .925, .790), -.006), 'pelvis', stiff=.50, drag=.11, grav=.9, rad=.030)
for p in sk:
    kind, sg = PAN[p.name]; x, y, z = p.P.T; k = step(y, 1.000, 1.045)[:, None]; W0 = k*belt+(1-k)*of('pelvis'); p.W = W0.astype(np.float32)
    if kind == 'front': w = step(x, -.075, .075); swing(F, p, np.stack([w, 1-w], 1).astype(np.float32), tabs)
    elif kind == 'back': swing(F, p, np.ones((len(x), 1), np.float32), [rear])
    else: a = np.degrees(np.arctan2(x*sg, z-SZ)); w = step(a, 118, 58); swing(F, p, np.stack([w, 1-w], 1).astype(np.float32), flaps[sg])
W_ = np.zeros((len(st.P), len(names_())), np.float32); W_[:, names_().index('weapon')] = ~lamp_; W_[:, names_().index('lamp0')] = lamp_; st.W = W_; cord.bone = 'lamp0'; say(len(names_()), 'bones')
stop('bound')
# her eyes straight from the drawing, and finer than the rest. What the lock of hair hides there is the other eye, mirrored
EYE = v3(.00725, 1.562, .045); m = (np.abs(hd.P[:, 0]-EYE[0]) < .0015) & (np.abs(hd.P[:, 1]-EYE[1]) < .03) & (hd.P[:, 2] > 0); hd.mirror = (float(np.median(hd.S[m, 0])), -1); hd.sharp = (EYE, v3(.062, .026, .060), 1.5); h, sa, v = hd.hsv(); lock_ = hd.soften((h > .80) & (h < .932) & (sa > .4) & (v > .40) & ((hd.P[:, 0] < .0) | (hd.P[:, 1] > 1.606)), 1); headtree, broad_ = cKDTree(hd.P), hd.normals(hd.P, 50)[:, 2]          # the lock of hair, not the red on her lids
def eyes(P, N):
    """how much of each place the drawing gives. Which way the face looks there goes by its broad shape, or the folds of the lids would be left out. Brow and wing reach almost to her hair"""
    d, y = np.abs(P[:, 0]-EYE[0]), P[:, 1]; tip = step(y, 1.544, 1.550)*step(y, 1.616, 1.610); w = step(d-.0055*tip, .0825, .0775)*step(y, 1.5350, 1.5400)*step(y, 1.6250, 1.6170)*(P[:, 2] > -.02)*(N[:, 2] > -.5); k = np.nonzero(w > 0)[0]; j = headtree.query(P[k], workers=-1)[1]; fold_ = step(d[k], .018, .024)*step(y[k], 1.552, 1.556)*step(y[k], 1.594, 1.588); w[k] *= (1-lock_[j])*step(broad_[j]+.14*tip[k]+.6*fold_, .22, .42); return w
hd.face = eyes
digits = (-b.S[:, 0] > .764) & (b.S[:, 1] > 1.322); cleft = (cKDTree(b.P), step(-b.S[:, 0], .770, .786)*digits, np.linalg.lstsq(np.c_[b.P[digits], np.ones(digits.sum())], b.S[digits, 2], rcond=None)[0]); say('the cleft lies in one plane to', np.abs(np.c_[b.P[digits], np.ones(digits.sum())]@cleft[2]-b.S[digits, 2]).max().round(5))
# where gold begins and ends on the shaft of her staff, and the colour, gloss and metal of the dark and the golden part a little away from there: the drawing's borders were torn
q = st.P-gp; h, s_, v = st.hsv(); au = (h > .06) & (h < .18) & (s_ > .45) & (v > .35); RING = [-.606, -.1695, -.1285, .434]; m = (np.hypot(q[:, 0], q[:, 1]) < .026) & (q[:, 2] < .460) & (np.abs(q[:, 2, None]-np.array(RING)).min(1) > .009); shaft_ = [(cKDTree(st.P[k]), np.c_[st.col, st.met, st.rou][k]) for k in (m & ~au, m & au)]; say('shaft: dark', int((m & ~au).sum()), 'gold', int((m & au).sum()))
# CUT 4
# ==== paint. What the drawing smeared over belt and sleeves is painted anew, sharply, place by place
WHITE_ = v3(.880, .860, .845); X, Y, Z = b.P.T; AX = np.abs(X); m = (AX > .20) & (AX < .27) & (Y > 1.2); AY, AZ = (Y[m].min()+Y[m].max())/2, (Z[m].min()+Z[m].max())/2; AR = (np.ptp(Y[m])+np.ptp(Z[m]))/4; say('sleeve round', round(float(AY), 3), round(float(AZ), 3), 'thick', round(float(AR), 3))
class Areas:
    """smeared borders made sharp again. sure: for every area the points that belong to it beyond doubt. The points between go to the area they hang together with most closely, and a place takes its colour from the nearest sure points of its own area"""
    def __init__(s, p, sure, col=None, rounds=5):
        A = p.links(); d = 1/np.maximum(np.asarray(A.sum(1)).ravel(), 1)[:, None]; sure = [p.soften(m, 2) > .85 for m in sure]; say('sure points', [int(m.sum()) for m in sure]); Q = np.stack(sure, 1).astype(float); hold = Q.sum(1) > 0; W = Q.copy()
        for _ in range(90): W = d*(A@W); W[hold] = Q[hold]
        for _ in range(rounds): W = .5*W+.5*d*(A@W)
        s.tree, s.W, s.own = cKDTree(p.P), W, [(cKDTree(p.P[m]), (p.col if col is None else col)[m]) for m in sure]
    def __call__(s, P):
        """-> the colour of every place, its share of each area (sharp, with a soft step of about a texel)"""
        e, j = s.tree.query(P, 4, workers=-1); w = 1/np.maximum(e, 3e-4)**2; w /= w.sum(1, keepdims=True); W = np.einsum('nk,nkc->nc', w, s.W[j])+1e-9; W = (W/W.max(1, keepdims=True))**16; W /= W.sum(1, keepdims=True); out = np.zeros((len(P), 3))
        for i, (t_, c_) in enumerate(s.own): m = np.nonzero(W[:, i] > .004)[0]; e, j = t_.query(P[m], 12, workers=-1); w = 1/np.maximum(e, .002)**2; w /= w.sum(1, keepdims=True); out[m] += W[m, i:i+1]*np.einsum('nk,nkc->nc', w, c_[j])
        return out, W
h, sa, v = b.hsv(); foot, palm = (Y < .50) & (AX < .40), AX > .655
boots = Areas(b, [foot & ((h < .035) | (h > .955)) & (sa > .55) & (v > .25), foot & (h > .07) & (h < .17) & (sa > .40) & (v > .45) & (Y < .10) & (Z > .02), foot & (v < .27) & (Y < .045), foot & (v < .27) & (Y > .30)], rounds=30); arms_ = (AX > .29) & (AX < .62); arms_ = Areas(b, [arms_ & (h > .02) & (h < .10) & (sa > .35) & (v > .42), arms_ & ((h < .035) | (h > .955)) & (sa > .6) & (v > .22) & (AX > .385) & (AX < .46), arms_ & (v < .22)], rounds=12); gloves = Areas(b, [palm & (v < .25), palm & (v > .42) & (h > .02) & (h < .10) & (sa > .35)], rounds=26); GLOVE = np.median(b.col[(AX > .50) & (AX < .59) & (Y > 1.2) & (v < .22)], 0)
trim = lambda az: np.interp(az, [30, 38, 44, 50, 62, 80, 92, 110, 140, 180], [.0040, .0097, .0127, .0135, .0150, .0165, .0192, .0215, .0225, .0215])
E = lp.col*(1-lp.tint[:, 3:])+lp.tint[:, :3]*lp.tint[:, 3:]; q = kinds(lp); lum_ = E.max(1); lh, ls, lv = lp.hsv(); front = np.abs(np.degrees(np.arctan2(lp.P[:, 0], lp.P[:, 2]+.060))) < 48; collar_ = Areas(lp, [q['red'] & (lp.tint[:, 3] < .3) & front, (lum_ < .20) & front, q['skin'] & (lp.tint[:, 3] < .3) & front & (lp.P[:, 1] > 1.35), (lh > .07) & (lh < .17) & (ls > .35) & (lv > .5) & front & (np.hypot(lp.P[:, 0], lp.P[:, 2]+.060) > .128)], E, 12); q = kinds(hd); low_ = hd.P[:, 1] < 1.452; throat = Areas(hd, [(stand > .9) & (hd.P[:, 1] < 1.53), q['skin'] & low_ & (np.hypot(hd.P[:, 0], hd.P[:, 2]+.060) < .085), (hd.hsv()[2] < .16) & low_, q['purple'] & ~(stand > .5)], None, 10); stand_ = cKDTree(hd.P)
BANDS = [(TEAL, 1.0), (CRIM, .92), (TEAL, .94), (CRIM, 1.0), (TEAL, 1.0)]; ix_ = {p.name: i for i, p in enumerate(F.parts)}
SKIN = np.median(hd.col[q['skin'] & low_ & (np.hypot(hd.P[:, 0], hd.P[:, 2]+.060) < .085)], 0); say('skin of her neck', SKIN.round(3))
def neckline(paint, k, p, w, all_=False):
    """the dark shirt under the jacket ends in a clean curve below her throat"""
    x, y, z = p.T; on = (z > -.06) & (np.abs(x) < .085) & (np.hypot(x, z+.060) < .135) & (y < 1.3680); w = w*on*step(y, 1.3680, 1.3640); d = y-(1.3510+1.6*x*x); a = np.ones((len(k), 1)) if all_ else ink(d)[:, None]; paint(k, v3(.155, .135, .160)*a+SKIN*(1-a)*(1-.30*np.exp(-(d/.0022)**2))[:, None], 0, .6, w)
q = hd.hsv(); DROP = [hd.P[(hd.P[:, 0]*sg > .074) & (hd.P[:, 0]*sg < .110) & (np.abs(hd.P[:, 1]-1.491) < .007) & (hd.P[:, 2] > -.066) & (hd.P[:, 2] < -.026) & ((q[1] < .45) | (q[0] > .09) & (q[0] < .17)) & (q[2] > .30)][:, [0, 2]].mean(0) for sg in (-1, 1)]; say('earrings at', np.round(DROP, 4).tolist())
def light(c, q):
    P, part, paint, raw = q['P'], q['part'], q['paint'], q['col']
    for p in sk: k = np.nonzero(part == ix_[p.name])[0]; paint(k, paintcloth(p.name, P[k]))
    X_, Y_, Z_ = P.T; body, u_ = part == ix_['body'], np.abs(X_)
    # jacket and belt: white with fine seams, five bands with a thin dark line where one meets the next, a golden edge down the front
    k = np.nonzero(body & (Y_ > .99) & (u_ < .30) & ((u_ < .262) | (np.hypot(Y_-1.349, Z_+.0885) > .0465) | (np.hypot(Y_-1.349, Z_+.0885) > .0395) & (u_ < .288) & (raw.max(1) > .45) & ((raw.max(1)-raw.min(1))/np.maximum(raw.max(1), 1e-6) < .42)))[0]; x, y, z = P[k].T; u = np.abs(x); t_ = np.arctan2(z-AZ, y-AY); a = np.tile(WHITE_, (len(k), 1)); arm = step(u, .150, .185)
    side = .060+.030*step(y, 1.215, 1.350)-.006*(z < 0); hole = .160+.012*np.cos(t_); seam = np.maximum(np.exp(-((u-side)/.0010)**2)*(1-arm)*(np.abs(z+.04) > .035), np.exp(-((u-hole)/.0010)**2)*(y > 1.27)); soft_ = np.maximum(np.exp(-((u-side)/.0045)**2)*(1-arm)*(np.abs(z+.04) > .035), np.exp(-((u-hole)/.0045)**2)*(y > 1.27)); a *= (1-.26*seam-.07*soft_)[:, None]
    s_ = lambda u0, ang, R, n, turn: burst(np.stack([u-u0, ((t_-np.radians(ang)+np.pi) % (2*np.pi)-np.pi)*AR], 1), (0, 0), R, n, turn, (1., .70)); d = np.full(len(k), 9.)
    for ang in (28, 148, -92): d = np.minimum(d, s_(.2170, ang, .0370, 12, 15))
    for ang in (88, -152, -32): d = np.minimum(d, s_(.2400, ang, .0165, 8, 10))
    for ang in (28, 148, -92): d = np.minimum(d, np.hypot(u-.2170, ((t_-np.radians(ang)+np.pi) % (2*np.pi)-np.pi)*AR)-.0052)
    g = np.maximum(ink(d), np.maximum(ink(.2700-u), ink(np.abs(u-.2645)-.0008)))*(u > .14)*(y > 1.27); g = np.maximum(g, ink(np.abs(x+.0015)-.0016, .0004)*(z > 0)*step(y, 1.2085, 1.2100)*(y < 1.32)); a = a*(1-g[:, None])+SUN*g[:, None]
    rear_ = .5-.5*np.cos(np.arctan2(x, z+.02)); E_ = [np.full(len(k), 1.2095), np.full(len(k), 1.1745), np.full(len(k), 1.1395), np.full(len(k), 1.1164), 1.1016-.0085*rear_]
    for e, (col_b, dim) in zip(E_, BANDS): w = ink(y-e, .0006)[:, None]; a = a*(1-w)+col_b*dim*w
    a *= (1-.45*np.max([np.exp(-((y-e+.0008)/.0015)**2) for e in E_], 0))[:, None]; paint(k, a, 0, .62, step(y, .996, 1.012))
    # bracelets, cuffs, boots, gloves
    ring_ = body & (u_ > .602) & (u_ < .6495); paint(ring_, GOLD, 1, .30); k = np.nonzero(body & (u_ > .596) & (u_ < .6495))[0]; paint(k, GLOVE, 0, .9, ink(np.hypot(Y_[k]-1.361, Z_[k]+.082)-.0375, .0011)); paint(body & (u_ > .386) & (u_ < .4590) & (np.hypot(Y_-1.358, Z_+.088) > np.where(u_ < .403, .0525, .0512)), (.560, .045, .060), 0, .5)
    for ar, on in ((boots, body & (Y_ < .50) & (u_ < .40)), (arms_, body & (u_ > .300) & (u_ < .600)), (gloves, body & (u_ > .655))):
        k = np.nonzero(on)[0]; a, W = ar(P[k]); w = step(np.linalg.norm(raw[k]-a, axis=1), .06, .15)
        if ar is boots: g = W[:, 1]; a = a*(1-g[:, None])+GOLD*g[:, None]; edge_ = 1-.45*np.clip(4*g*(1-g), 0, 1); paint(k, a*edge_[:, None], g, .55-.25*g, np.maximum(w, np.minimum(1, g*3)))
        else: paint(k, a, 0, .6, w)
    # the lapel: a golden border all round, red inside, dark below. Its front edges and the throat keep their colours, but sharp
    k = np.nonzero(part == ix_['collar'])[0]; x, y, z = P[k].T; az = np.degrees(np.arctan2(np.abs(x), z+.060)); r = np.hypot(x, z+.060); d = far_out(P[k]); ny = np.where(az > 80, wide_[collar_.tree.query(P[k], workers=-1)[1]], q['N'][k][:, 1]); above = step(ny, -.12, .02); w = trim(az); out_ = (y > 1.30) & (r > np.interp(az, CAZ, CR)-.002)
    a, W = collar_(P[k]); e, j = collar_.tree.query(P[k], 4, workers=-1); w_ = 1/np.maximum(e, 3e-4)**2; dry = 1-(w_*np.isin(j, np.r_[well_, neck_])).sum(1)/w_.sum(1); near__ = (az < 40)*dry; f_ = near__*step(np.linalg.norm(raw[k]-a, axis=1), .06, .15); paint(k, a, 0, .6, f_); neckline(paint, k, P[k], near__*np.maximum(step(W[:, 1]+W[:, 2], .4, .6), (z > -.03)*(np.abs(x) < .060)*(y > 1.335)*step(r, .118, .112))*(r < .128), True); g = np.maximum(ink(d-np.where(above > .5, w, .0170))*out_*step(az, 34.5, 35.5), W[:, 3]*(az < 40)*dry); inner = out_*step(az, 38, 40)*(1-g); line = np.exp(-((d-w-.0006)/.0009)**2)*(above > .5); paint(k, (np.array(RED)*above[:, None]+v3(.300, .035, .045)*(1-above[:, None]))*(1-.55*line)[:, None], 0, .55, inner); paint(k, GOLD, 1, .30, g)
    t_ = (step(np.interp(az, CAZ, CR)-r, -.002, .024)*np.maximum(step(az, 100, 88), 1-dry))[:, None]; ins = np.maximum((~out_)*step(az, 37, 39)*(y > 1.30)*(1-step(W[:, 1], .4, .6)*(az < 56)*(y < 1.3500+1.6*x*x)), 1-dry); paint(k, np.array(RED)*(1-t_)+v3(.340, .047, .058)*t_, 0, .85, ins)          # inside it grows darker, but never black, or looking down she sees a hole in herself
    k = k[np.isin(collar_.tree.query(P[k], workers=-1)[1], neck_)]; paint(k, v3(.300, .035, .045), 0, .85)
    # the standing collar in one red, down to a sharp line where the neck comes out of it
    k = np.nonzero((part == ix_['head']) & (Y_ < 1.550))[0]; e, j = stand_.query(P[k], 4, workers=-1); w = 1/np.maximum(e, 3e-4)**2; w = (w*stand[j]).sum(1)/w.sum(1); paint(k, RED, 0, .55, step(w, .40, .60))
    k = np.nonzero((part == ix_['head']) & (Y_ < 1.448) & (np.hypot(P[:, 0], P[:, 2]+.060) < .135))[0]; a, W = throat(P[k]); r = np.hypot(P[k, 0], P[k, 2]+.060); g = W[:, 0]*step(np.maximum(r-.078, (1.372-P[k, 1])*2), 0, .003); g = g*(1-(P[k, 2] > -.03)*(np.abs(P[k, 0]) < .070)*step(r, .118, .112)*step(P[k, 1], 1.3690, 1.3660)); paint(k, RED, 0, .55, g); neckline(paint, k, P[k], 1-g)
    # the black band round her neck lies in one plane: two clean edges, a soft shadow under them, and skin where the black had run
    x, y, z = P[k].T; t_ = np.abs(y-(1.3986-.252*z-.038*x)); v_ = raw[k].max(1); star_ = (np.hypot(x-.0074, (y-1.400)) < .0135)*(z > -.02)*step(v_, .22, .30); by = (r < np.interp(np.degrees(np.arctan2(np.abs(x), z+.060)), [40, 90, 120], [.088, .072, .060]))*(t_ < .020)*(1-step(W[:, 0], .3, .6))*(1-star_); band = ink(t_-.0096, .0006); c[k] *= 1-(.34*by*np.exp(-((t_-.0100)/.0018)**2)*(1-band))[:, None]; paint(k, SKIN*.86, 0, .6, by*(1-band)*step(v_, .34, .22)); paint(k, (.034, .030, .040), 0, .50, by*band)
    # the stockings, where the old skirt had left its gold on them; both earrings in the same gold
    k = np.nonzero(body & (Y_ > .462) & (Y_ < .90) & (u_ < .40))[0]; paint(k, (.100, .078, .072), 0, .45, step(np.linalg.norm(raw[k]-v3(.105, .078, .058), axis=1), .05, .12))
    k = np.nonzero((part == ix_['head']) & (u_ > .084) & (u_ < .113) & (Y_ > 1.478) & (Y_ < 1.524) & (Z_ > -.060) & (Z_ < -.005))[0]; mx, mn = raw[k].max(1), raw[k].min(1); s_ = (mx-mn)/np.maximum(mx, 1e-6); hue = (raw[k, 1]-raw[k, 2])/np.maximum(mx-mn, 1e-6)/6; paint(k, GOLD, 1, .30, np.maximum((s_ < .34)*step(mx, .25, .35), step(hue, .080, .092)*(s_ > .28)*step(mx, .25, .35))); paint((part == ix_['head']) & (u_ > .072) & (u_ < .113) & (Y_ > 1.476) & (Y_ < 1.5035) & (np.hypot(X_-np.where(X_ < 0, DROP[0][0], DROP[1][0]), Z_-np.where(X_ < 0, DROP[0][1], DROP[1][1])) < .0125), GOLD, 1, .30)          # the drops wholly
    # beyond the drawing her temple has the colours of the sculpt, which had the same light on it
    k = np.nonzero((part == ix_['head']) & (X_-EYE[0] > .060) & (Y_ > 1.500) & (Y_ < 1.665) & (Z_ > -.070) & (Z_ < .075))[0]; w = 1-eyes(P[k], q['N'][k]); c0 = q['col'][k]; own_, li, er = veil(c0); r_, g_, b_ = c0.T; pale = step(li, .05, .16)*(own_ > .12)*step(er, .11, .06); pink = (r_ > .20)*(g_ < .50*r_)*step(b_/np.maximum(r_, .01), .42, .60); paint(k, SK_*np.clip(own_+.8*li, .62, 1.)[:, None]*(1-pink)[:, None]+SK_*.86*pink[:, None], 0, .55, np.maximum(pale, pink)*w)
    # what the cut tail left on the back of her head, but not in the hollow of her ears
    k = np.nonzero((part == ix_['head']) & (Z_ < -.045) & (Y_ > 1.53) & (u_ < .088) & ~((u_ > .064) & (Y_ < 1.592) & (Z_ > -.094)))[0]; paint(k, INK, 0, .45, step(raw[k].max(1), .12, .20))
    # one skin from head to hand: the arms take the colour of her cheeks
    skin = lambda c: (lambda mx, mn: (c[:, 0] > c[:, 1]*1.18) & (c[:, 1] > c[:, 2]*1.05) & (mx > .22) & ((mx-mn)/np.maximum(mx, 1e-6) > .35) & ((mx-mn)/np.maximum(mx, 1e-6) < .78))(c.max(1), c.min(1)); face = (part == ix_['head']) & (P[:, 1] > 1.47) & (P[:, 1] < 1.535) & (P[:, 2] > -.01) & (np.abs(P[:, 0]) < .08); arms = (part == ix_['body']) & (np.abs(P[:, 0]) > .2775); fm, am = face & skin(c), arms & skin(c); kf, ka = np.median(c[fm], 0), np.median(c[am & (np.abs(P[:, 0]) < .385)], 0); say('skin: face', kf.round(3), 'arms', ka.round(3)); k = np.nonzero(am)[0]; c[k] = np.clip(c[k]*(kf/ka), 0, 1)
    k = np.nonzero(body & (X_ < -.70))[0]; e, j = cleft[0].query(P[k], 4, workers=-1); w = 1/np.maximum(e, 3e-4)**2; w = (w*cleft[1][j]).sum(1)/w.sum(1); dz = P[k]@cleft[2][:3]+cleft[2][3]-CLEFT; c[k] *= (1-(.62*np.exp(-(dz/.0012)**2)+.22*np.exp(-(dz/.0036)**2))*w)[:, None]
    # hair: dark strands with a violet shine, two locks in the colour of her fringe
    k = np.nonzero(part == ix_['tail'])[0]; p = P[k]; j = near_.query(p)[1]; s1 = cKDTree(way_(np.linspace(0, 1, 2400))).query(p, workers=-1)[1]/2399; dl = np.full((len(p), len(rods_)), 9.)
    for i, R_ in enumerate(rods_):
        for o in (-2, -1, 0, 1): jj = np.clip(j+o, 0, len(R_)-1); a_, b_, ra, rb = (np.array([e[n_] for e in R_])[jj] for n_ in range(4)); w_ = b_-a_; tt = np.clip(((p-a_)*w_).sum(1)/(w_*w_).sum(1), 0, 1); dl[:, i] = np.minimum(dl[:, i], np.linalg.norm(p-a_-tt[:, None]*w_, axis=1)-(ra+(rb-ra)*tt))
    who_ = dl.argmin(1); e_ = np.stack([p[:, 0]/np.maximum(broad(s1), .02)*.075, who_*.37, s1*.10], 1); n1, n2 = noise(e_, 210, 31), noise(e_*v3(1, 1, 1.6), 480, 32); shine = np.clip(.42+.55*n1+.30*n2, 0, 1)**1.7; bend_ = np.exp(-((s1-.105)/.045)**2)+.35*np.exp(-((s1-.36)/.10)**2); two = np.sort(dl, 1); seam_ = np.exp(-((two[:, 1]-two[:, 0])/.0022)**2); alb = v3(.040, .033, .055)*(1-shine[:, None])+v3(.200, .150, .310)*shine[:, None]*(.55+.60*bend_[:, None]); pink = np.isin(who_, (5, 8))[:, None]; alb = np.where(pink, v3(.640, .030, .370)*(.62+.62*shine[:, None]), alb)*(1-.55*seam_[:, None]); paint(k, alb, 0, .35)
    # her staff: straight borders between gold and black
    k = np.nonzero(part == ix_['staff'])[0]; z = P[k, 2]-gp[2]; e = np.abs(z[:, None]-np.array(RING)).min(1); on = (np.hypot(P[k, 0]-gp[0], P[k, 1]-gp[1]) < .026) & (z < .452) & (e < .018); k, z, e = k[on], z[on], e[on]; g = np.maximum(ink(z+.606), np.maximum(ink(-.1695-z)*ink(z+.1285), ink(.434-z)))
    for (t, a), w in zip(shaft_, (1-g, g)): a = a[t.query(P[k], 12, workers=-1)[1]].mean(1); paint(k, a[:, :3], a[:, 3], a[:, 4], w*step(e, .018, .013))
    # the rocket: a deeper red than the sculpt had
    k = np.nonzero(part == ix_['staff'])[0]; r_ = (c[k, 0] > .30) & (c[k, 1] < c[k, 0]*.40) & (c[k, 2] < c[k, 0]*.40) & (q['gl'][k, 0] < .03); c[k[r_]] *= v3(.80, .62, .66); return c
W = np.zeros((len(lp.P), len(names_())), np.float32); W[:, :lp.W.shape[1]] = lp.W; k = np.r_[neck_, fold_]; W[k] = 0; W[k, names_().index('nape')] = 1; lp.W = W          # band and strips move with her chest, but on the bone that is hidden from her own eyes: from above their ends would show
F.proof(pose='P'); cut_ = levels(F.finish(lods=(21000, 7600, 1900), light=light, meta=dict(weapon='staff', solid=1, eye=1.553, sink=(v3(0, 1.340, -.050)-F.D['neck_01']).round(4).tolist(), grip=gp.tolist(), tip=(gp+[0, 0, 1.03]).tolist(), slide=.42, lift=(8, 12))), ((('cord',), 44, 44), (('skirt_f', 'skirt_b', 'skirt_l', 'skirt_r'), 440, 150), (('tail', 'ring'), 640, 180), ((), 6500, 1570)))
well = cKDTree(np.r_[lp.P[well_], lp.P[top], sheet_]); inside(cut_, dict(skirt_f=.42, skirt_b=.42, skirt_l=.50, skirt_r=.50, collar=(1, lambda P: well.query(P)[0] < .004)))          # the dark skin in the collar and the band behind her neck have two sides, or one looks through her from behind
