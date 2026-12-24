"""The Thicket Boar of the small camps: a short furious boar on two legs. A living thorn bush with leaves and glowing berries grows out of his head and neck, and slabs of bark tied on with vines are his armour.
Everything about him is measured on the sculpt in its own units, from the middle of his feet: x to his left, y up from the soles, z forward. U() turns such a place into metres."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from figure import *
from far import far
I = IDX
F = Figure('boar', 1.35, 'm'); F.handy = .55; b = F.body('body.glb', skull=.709, tris=9000, clean=.007); K, DZ = F.k, .066          # clean: three scraps float loose above him
b.S[:, 2] += DZ-F.dz; F.dz = DZ; b.P = b.S.copy(); b.views(F.lib)
U = lambda x, y, z: v3(x*K, y*K, z*K+DZ)
def units(p): return (p-v3(0, 0, DZ))/K
# ---------------------------------------------------------------- his joints, all where they are: nothing has to be straightened. The knees sit at the upper rim of the shin guards
def joints(**j):
    J = {}
    for k, p in j.items():
        if k in SIDED: J[k+'_l'], J[k+'_r'] = U(*p), U(-p[0], *p[1:])
        else: J[k] = U(*p)
    return J
F.Js = joints(pelvis=(0, .262, -.035), spine_01=(0, .318, -.035), spine_02=(0, .352, -.037), spine_03=(0, .392, -.040), neck_01=(0, .485, -.034), Head=(0, .512, -.015), clavicle=(.045, .474, -.060), upperarm=(.160, .467, -.080), lowerarm=(.262, .465, -.086), hand=(.386, .462, -.080), thigh=(.098, .262, -.035), calf=(.098, .194, -.030), foot=(.098, .058, -.045), ball=(.098, .010, -.008))
F.D = {k: v.copy() for k, v in F.Js.items()}; F.M = {k: np.eye(3) for k in BONES}
# ---------------------------------------------------------------- which piece is which
q = units(b.S); x, y, z = q.T; ax = np.abs(x); h, sa, v = b.hsv(); green = (h > .165) & (h < .42) & (sa > .40)
moss = b.grow(green & (ax > .16) & (y > .555) & (y < .625) & (z < -.02), green & (ax > .100) & (ax < .258) & (y > .47) & (y < .66) & (z < .03))
rim = (ax > .115) & (ax < .258) & (y > .488) & (y < .575) & (z < .015) & (v > .30) & (sa < .62); pad = moss | rim
belt = (y > .262) & (y < .332); guard = (y > .052) & (y < .213) & (ax > .025+.045*step(y, .150, .175)) & (v > .36) & (h > .055)
eye = (np.linalg.norm(np.stack([ax-.064, y-.615, z-.098], 1), axis=1) < .036) & (h > .07) & (h < .17) & (sa > .62) & (v > .45); berry = (h > .07) & (h < .145) & (sa > .70) & (v > .62) & (y > .655)
say('moss', int(moss.sum()), 'rim', int(rim.sum()), 'guard', int(guard.sum()), 'eye', int(eye.sum()), 'berry', int(berry.sum()))
# ---------------------------------------------------------------- who follows which bone
def bind(q):
    x, y, z = q.T; ax = np.abs(x); W = np.zeros((len(q), len(BONES)), np.float32); body = np.ones(len(q)); soft = b.soften(pad, 8); low = (1-soft)*step(y, .60, .56)
    for sd, sg in (('l', 1), ('r', -1)):
        u = x*sg; a = step(u, .142, .200)*step(y, .392, .416)*step(z, .034, .004)*low; a = np.maximum(a, step(u, .178, .206)*step(y, .60, .56)*(y > .34)*np.where(u < .30, step(z, .034, .004), 1)*(1-soft*step(u, .255, .225))); a = np.maximum(a, soft*(.32+.56*step(u, .14, .245))*step(u, .09, .17)); f = step(u, .246, .276)*(1-soft); hd = step(u, .378, .394); W[:, I['upperarm_'+sd]] = a*(1-f); W[:, I['lowerarm_'+sd]] = a*f*(1-hd); W[:, I['hand_'+sd]] = a*f*hd; body -= a
    body = np.clip(body, 0, 1); leg = np.maximum.reduce([step(y, .280, .205)*step(ax, .012, .098), guard, step(y, .180, .160)]); L = step(x, -.012, .012)
    for sd, side in (('l', L), ('r', 1-L)): w = body*leg*side; c = np.maximum(step(y, .205, .165), guard); ft = step(y, .066, .050); W[:, I['thigh_'+sd]] = w*(1-c); W[:, I['calf_'+sd]] = w*c*(1-ft); W[:, I['foot_'+sd]] = w*c*ft
    w = body*(1-leg); r = step(z, .06, -.10); hd = step(y-(.405+.75*np.clip(.10-z, 0, .30)), -.055-.050*r, .025+.040*r)*(1-soft); W[:, I['Head']] = w*hd; w = w*(1-hd)
    for a_, at, wd in (('pelvis', .336, .010), ('spine_01', .360, .016), ('spine_02', .392, .020)): g = step(y, at-wd, at+wd); W[:, I[a_]] += w*(1-g); w = w*g
    W[:, I['spine_03']] += w; return W/np.maximum(W.sum(1, keepdims=True), 1e-6)
b.W = bind(q); F.nb = len(BONES); b.glow = np.where(eye, .8, np.where(berry, .45, 0)).astype(np.float32); F.proof(); F.proof(pose='P')
# ---------------------------------------------------------------- paint
b.weigh(); front = step(z, .015, .055)*step(y, .47, .50)*step(y, .70, .67)
for n in ('left', 'right'): b.vw[n] = (b.vw[n]*(1-front)).astype(np.float32)          # their eye sits lower than on the sculpt: his face takes its colours from the front picture alone
b.tint = np.zeros((len(q), 4), np.float32); edge = (ax < .078) & (y > .485) & (y < .602) & (z > .115) & ((sa < .42) | (v > .52)) & ~((ax > .064) & (y < .53)); b.tint[edge] = (.40, .21, .17, .9)          # a pale line round the top of the snout
groin = (ax < .075) & (y > .165) & (y < .225) & (v > .40); b.tint[groin] = (.20, .115, .075, .95); b.tint[:, 3] = np.maximum(b.tint[:, 3], 0)
RND = np.random.default_rng(7).random((48, 48, 48)).astype(np.float32)
def noise(p): from scipy.ndimage import map_coordinates; return map_coordinates(RND, (p % 48).T, order=1, mode='grid-wrap')
def hsv(c): h = cv2.cvtColor(np.float32(np.clip(c, 0, 1))[None], cv2.COLOR_RGB2HSV)[0]; return h[:, 0]/360, h[:, 1], h[:, 2]
TUSK = np.array([(.060, .492, .165, .036), (.115, .485, .165, .036), (.158, .512, .172, .032), (.183, .560, .180, .026), (.176, .618, .186, .014)])
def near(q, line):
    """how far each place is from a thick line, in units of its thickness"""
    m = np.full(len(q), 9.)
    for a, c in zip(line[:-1], line[1:]): d = c[:3]-a[:3]; t = np.clip((q-a[:3])@d/(d@d), 0, 1); m = np.minimum(m, np.linalg.norm(q-a[:3]-t[:, None]*d, axis=1)/(a[3]+(c[3]-a[3])*t))
    return m
def paint(c, t):
    """shaggy fur in strokes where he has fur, and leaves in a deeper green"""
    h, s, v = hsv(t['col']); m = t['P']; x, y, z = units(m).T; ax = np.abs(x); arm = step(ax, .165, .20)*(y > .36)*(y < .60); snout = (ax < .085) & (y > .465) & (y < .605) & (z > .12); leaf = step(h, .150, .185)*step(h, .44, .40)*step(s, .30, .45)
    p = np.stack([ax, y, z], 1); pale = step(s, .30, .21)*step(v, .30, .42)*(near(p, TUSK) > 1.05)*(np.linalg.norm(p-[.064, .615, .098], axis=1) > .040)*(y > .07); g = c.max(1); c = c*(1-pale[:, None])+pale[:, None]*np.float32([.21, .13, .092])*(.55+.5*np.clip(t['ao'], 0, 1))          # bits of the drawing's background that stuck to his edges
    fur = step(h, .095, .078)*step(s, .26, .40)*step(v, .66, .54)*step(v, .08, .15)*(~snout)*step(y, .062, .075)*np.where((y > .655), .35, 1.); along = np.where(arm > .5, m[:, 0]*np.sign(x), -m[:, 1]); side = np.where(arm > .5, m[:, 1], m[:, 0]); deep = m[:, 2]
    wob = noise(np.stack([side/.09, along/.12, deep/.09], 1))-.5; f = lambda w, l, o: noise(np.stack([side/w+wob*2.2+o, along/l+o*3, deep/w+wob*1.7+o*2], 1)); a, b_ = f(.0085, .060, 3.), f(.021, .105, 11.); k = (.6*a+.4*b_-.5)/.155; fur = fur*(1-.35*t['lit'][:, 0])
    c = c*(1+(.17*np.clip(k, -2, 2))*fur)[:, None]; c = c+(fur*step(k, 1.05, 1.9))[:, None]*np.float32([.085, .055, .034]); c = c*(1-.10*fur*step(y, .66, .60))[:, None]
    g = c.mean(1, keepdims=True); green = np.float32([.86, 1.0, .52]); c = c*(1-leaf[:, None])+leaf[:, None]*(g+(c-g)*.80)*green*.70; return c
far(F.finish(size=1024, lods=(9000, 3400, 1100), light=paint, tone=dict(gain=1.14, lift=.018, shade=.60), meta=dict(eye=round(.615*K, 3), weapon='hog', solid=1, tip=U(-.487, .430, -.060).round(3).tolist())))
