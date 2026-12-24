"""A treeling, one of the small trees Rowan wakes: a cross old stump that has pulled its roots out of the ground. Sculpted by calculation like the white stag (../stag.py) and the woods (../forest.py), so it needs no
generator and looks like one of their trees. What ties it to its shepherd: bark with green light in the cracks, moss round the wrists, leaves that turn from green to gold to red, and the amber seed it grew from.
Everything is in metres and already in the straight pose: +Y up, +Z forward, +X its left. STOP=shape stops before the baking and keeps the dense shape for a look."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import figure
from squad import *
from grown import *
from far import far
rng = np.random.default_rng(5)
# ---- the trunk: a barrel without a neck, its face in the upper half
TOP = 1.075; girth = smooth_([.262, .275, .30, .345, .40, .48, .57, .68, .80, .92, 1.02, 1.14], [.0, .085, .150, .206, .236, .250, .252, .242, .235, .232, .224, .222]); FLAT = .90
def round_(P): x, y, z = P.T; return np.hypot(x, z/FLAT), np.arctan2(x, z)/(2*np.pi) % 1
def barrel(P): r, _ = round_(P); return (r-girth(np.clip(P[:, 1], .2621, 1.139)))*.86-np.minimum(P[:, 1]-.262, 0)
face = lambda P: step(P[:, 2], .02, .12)*np.exp(-((np.abs(P[:, 0])/.185)**4+((P[:, 1]-.815)/.185)**4))          # calmer bark here, so that the face can be read
def bark(P): r, u = round_(P); y = P[:, 1]; w = u+.012*np.sin(y*17+u*25.1); return plates(w, y/.185+.35*np.sin(u*12.6+1), 15)
# ---- limbs: three or four roots twisted into one
ARM = v3(0, .712, -.012); arm_r = smooth_([.10, .20, .275, .35, .465, .555, .62, .675, .73], [.080, .090, .084, .068, .058, .079, .077, .060, .058]); LEG = v3(.128, 0, -.012); leg_r = smooth_([.02, .09, .135, .205, .28, .36, .44], [.080, .086, .084, .090, .104, .112, .100])
def limbs(P):
    x, y, z = P.T; ax = np.abs(x); sg = np.sign(x); a, ca = strands(y-ARM[1], z-ARM[2], arm_r(np.clip(ax, .10, .73)), sg*ax*8.2+np.where(x > 0, .4, 1.9), 3); a = np.maximum(a*.86, ax-.72); a = np.maximum(a, .12-ax)
    l, cl = strands(ax-LEG[0], z-LEG[2], leg_r(np.clip(y, .02, .44)), np.where(x > 0, .3, 1.1)+y*3.4*sg, 4); l = np.maximum(np.maximum(l*.86, y-.40), .05-y); return a, l, ca, cl
FINGERS = [s for i in (-1, 0, 1) for s in curve([(.735, .712, .046*i), (.835, .704, .068*i), (.905, .650, .076*i), (.915, .572, .070*i), (.885, .520, .062*i)], [.036, .036, .032, .024, .006], 7)]+curve([(.690, .700, .030), (.742, .686, .098), (.795, .642, .136), (.815, .588, .134), (.800, .548, .120)], [.036, .036, .030, .022, .006], 7); PALM = [((.660, .710, -.010), (.755, .706, -.004), .058, .062)]
toe = lambda deg, l, r: curve([(LEG[0]+s*math.sin(math.radians(deg))*l, y, LEG[2]+s*math.cos(math.radians(deg))*l) for s, y in ((.10, .150), (.36, .082), (.66, .044), (.88, .024), (1., .012))], [r*.95, r*1.05, r*.90, r*.60, r*.22], 6)
TOES = toe(-30, .225, .045)+toe(10, .262, .047)+toe(52, .235, .044)+toe(172, .165, .041)+toe(108, .150, .030)
# ---- what makes the face: cross brows, a broken twig for a nose, cheeks, and a mouth that is a crack with splinters
BROW = curve([(.212, .960, .112), (.142, .953, .196), (.070, .920, .244), (.002, .872, .240)], [.022, .038, .045, .032], 8); BROW_R = curve([(-.212, .938, .112), (-.142, .938, .196), (-.070, .912, .244), (-.002, .872, .240)], [.022, .038, .045, .032], 8)
CHEEK = [((.100, .778, .196), (.150, .792, .160), .036, .028), ((-.100, .778, .196), (-.150, .792, .160), .036, .028)]; NOSE = curve([(.0, .862, .205), (.006, .822, .262), (.016, .800, .318), (.030, .800, .362)], [.030, .029, .025, .022], 6); EYE = v3(.090, .862, .182); BALL = .047
def mouth(P):
    x, y, _ = P.T; mid = .706-1.5*x*x+.10*x; half = .028*np.sqrt(np.clip(1-(x/.162)**2, 0, 1)); saw = .0165*np.clip(1-(np.abs(x)/.165)**4, 0, 1); up, low = mid+half+saw*tri(x/.060+.10), mid-half+saw*tri(x/.052+.62); return np.maximum(np.maximum(y-up, low-y)*.70, np.abs(x)-.158)
TWIG = curve([(.150, 1.00, -.03), (.255, 1.085, -.05), (.335, 1.205, -.05), (.350, 1.335, -.03)], [.036, .029, .021, .010], 9)+curve([(.300, 1.145, -.05), (.375, 1.180, -.01), (.430, 1.255, .01)], [.018, .014, .007], 5); STUB = curve([(-.150, .985, -.02), (-.262, 1.050, -.035), (-.335, 1.130, -.03)], [.038, .033, .029], 6); STUB2 = curve([(-.560, .770, -.02), (-.578, .835, -.035), (-.612, .880, -.04)], [.024, .019, .016], 5); KNOTS = [((.470, .690, -.062), (.476, .688, -.070), .032, .024), ((-.455, .690, -.060), (-.462, .688, -.070), .030, .022)]
# ---- the amber seed it grew from, held by thin roots
SEED = v3(.0, .556, .232); ROOTS = [s for p in ([(.012, .600, .230), (.040, .632, .226), (.105, .640, .206), (.140, .668, .182)], [(-.012, .600, .230), (-.045, .626, .226), (-.090, .626, .212), (-.150, .600, .186)], [(.016, .510, .232), (.050, .484, .232), (.070, .440, .220)], [(-.014, .508, .232), (-.036, .476, .234), (-.034, .420, .228)], [(.030, .552, .228), (.085, .548, .220), (.140, .520, .196)], [(-.030, .556, .228), (-.082, .560, .220), (-.128, .536, .204), (-.165, .548, .172)]) for s in curve(p, np.linspace(.0175, .006, len(p)), 6)]
CAPS = [((-.232, .610, .085), (.062, .019, .058)), ((-.236, .566, .040), (.050, .016, .048)), ((-.216, .650, .118), (.040, .015, .038))]; DOME = ((0, 1.105, -.012), (.236, .185, .214))
def moss(P):
    """cushions on the shoulders, a belt, and rings round the wrists and ankles"""
    x, y, z = P.T; ax = np.abs(x); r, u = round_(P); lump = .011*noise(P, 34, 3)+.006*noise(P, 78, 4); d = blob(P*v3(1, 1, 1)*np.where(x > 0, 1, -1)[:, None]*v3(1, 0, 0)+P*v3(0, 1, 1), (.258, .776, -.016), (.112, .062, .104)); by = .424+.016*np.sin(u*12.566+1)+.010*np.sin(u*31.4); drop = .030*np.exp(-((u-.10)/.045)**2)+.026*np.exp(-((u-.62)/.06)**2)
    d = np.minimum(d, np.hypot(r-girth(.424)-.002, np.maximum(np.abs(y-by+drop)-drop, 0)*.92)-.0235); d = np.minimum(d, np.hypot(np.hypot(y-ARM[1], z-ARM[2])-.072, (ax-.622-.010*np.sin(np.arctan2(y-ARM[1], z-ARM[2])*2+x*9)))-.0185); d = np.minimum(d, np.hypot(np.hypot(ax-LEG[0], z-LEG[2])-.088, (y-.150-.012*np.sin(np.arctan2(ax-LEG[0], z)*2+sg_(x))))-.0165); return d-lump
sg_ = lambda x: np.where(x > 0, 1., -1.)
def wood(P, fine=True):
    x, y, z = P.T; M = P*np.c_[sg_(x), np.ones(len(x)), np.ones(len(x))]; a, l, ca, cl = limbs(P); d0 = barrel(P); f, _ = bark(P); calm = face(P); d = d0+(.0150*(1-step(f, .0, .34))-.004)*(1-.72*calm)
    if fine: r, u = round_(P); d = d+.0016*np.sin(u*2*np.pi*47+7*noise(P*v3(1, .25, 1), 14, 1))*(1-.5*calm); q = np.arctan2(y-ARM[1], z-ARM[2]); a = a+.0014*np.sin(q*13+x*60); l = l+.0014*np.sin(np.arctan2(np.abs(x)-LEG[0], z-LEG[2])*13+y*50)
    d = melt(d, a, .045); feet = rods(M, TOES, .012); d = melt(d, melt(l, feet, .022), .040); d = melt(d, rods(M, PALM, .02), .025); d = melt(d, rods(M, FINGERS, .012), .016); d = melt(d, rods(P, KNOTS, .01), .020)
    d = melt(d, np.minimum(rods(P, BROW, .012), rods(P, BROW_R, .012))+.0030*np.sin(x*150+y*95), .014); d = melt(d, rods(P, CHEEK, .01), .035); d = carve(d, blob(M, (.090, .864, .226), (.064, .060, .062)), .010); d = carve(d, np.maximum(mouth(P), -(d0+.062)), .006)
    d = melt(d, np.maximum(rods(P, NOSE, .01), (x*.30+z)-.366-.006*np.sin(y*300+x*260)), .012); d = np.maximum(d, y-(TOP+.040*tri(round_(P)[1]*13)+.018*np.sin(round_(P)[1]*40))); d = melt(d, rods(P, TWIG, .01), .018); d = melt(d, np.maximum(rods(P, STUB, .01), y-x*.55-1.302-.007*np.sin(z*260)), .018); d = melt(d, np.maximum(rods(P, STUB2, .008), y-.868-.006*np.sin(x*320)), .012); d = melt(d, rods(P, ROOTS, .006), .008); return np.maximum(d, -y)
eyes = lambda P: (np.linalg.norm((np.abs(P)*v3(1, 0, 0)+P*v3(0, 1, 1)-EYE)/v3(1, .93, 1), axis=1)-BALL)*.92
seed = lambda P: blob(P, SEED, (.037, .052, .029)); caps = lambda P: np.minimum.reduce([np.maximum(blob(P, c, r), c[1]-.004-P[:, 1]) for c, r in CAPS]); dome = lambda P: blob(P, *DOME)-.016*noise(P, 16, 8)
ALL = (wood, moss, eyes, seed, caps, dome)
def whole(P): return np.minimum.reduce([f(P) for f in ALL])
# ================================================================ the body
F = Figure('treeling', 1.10, 'm'); os.makedirs(F.lib, exist_ok=True); CELL = float(os.environ.get('CELL', .0075 if figure.QUICK else .0050))
V, T = sculpt(whole, (-.96, -.02, -.32), (.96, 1.40, .44), CELL); b = F.b = part('body', V, T, 6900); b.drop(crumbs(b, 400)); F.parts.insert(0, b); say('body', len(b.S), 'points', len(b.F), 'faces', b.S.min(0).round(3), b.S.max(0).round(3))
# ---- paint
P = b.S; x, y, z = P.T; ax = np.abs(x); N = b.normals(P, 2); D = np.stack([f(P) for f in ALL], 1); who = D.argmin(1); a, l, ca, cl = limbs(P); f, tone = bark(P); r_, u = round_(P); isarm = b.soften((a < barrel(P)-.004) & (ax > .20), 3); isleg = b.soften((y < .33) & (barrel(P) > .010) & (ax < .45), 3)
groove = mix_(mix_(step(f, .02, .30), step(ca, .10, .62), isarm), step(cl, .10, .60), isleg); streak = .5+.5*noise(P*v3(1, .22, 1), 60, 2); streak = mix_(streak, .5+.5*noise(P*v3(.22, 1, 1), 60, 2), isarm); big = .5+.5*noise(P, 6, 5)
c = mix_(col_(.200, .126, .080), col_(.375, .250, .155), np.clip(.30+.45*(mix_(tone, .5, np.maximum(isarm, isleg))-.5)+.42*streak+.30*(big-.5), 0, 1)[:, None]); c = c*(1+.16*np.clip(N[:, 1], 0, 1))[:, None]; c = mix_(col_(.070, .040, .026), c, (.10+.90*groove)[:, None]); c = mix_(c, c*col_(.80, .92, .74), (step(y, .30, .02)*.8)[:, None])          # darker and greener towards the ground
raw = col_(.80, .600, .350); cut = step(np.abs(x*.30+z-.366), .012, .004)*(z > .30)+step(np.abs(y-x*.55-1.302), .013, .004)*(x < -.25)*(y > 1.05)+step(np.abs(y-.868), .012, .004)*(x < -.55)*(y > .84)+step(y-(TOP+.040*tri(u*13)+.018*np.sin(u*40)), -.030, -.004)*(who == 0)*(ax < .30); c = mix_(c, raw*(.80+.35*streak)[:, None], np.clip(cut, 0, 1)[:, None]*.92)          # broken wood is light
hold = step(rods(P, ROOTS, .006), .006, .0)*(z > .1)*(who == 0); c = mix_(c, col_(.560, .400, .240)*(.80+.35*streak)[:, None], (hold*.75)[:, None]); m = mouth(P); front = (z > .10) & (ax < .175) & (np.abs(y-.70) < .10); deep = front*step(barrel(P), -.012, -.034); lip = front*step(m, .017, .003)*(1-deep); c = mix_(c, raw*.86*(.8+.3*streak)[:, None], (lip*.62)[:, None]); c = mix_(c, col_(.050, .022, .018), deep[:, None]); sock = np.exp(-(np.maximum(eyes(P), 0)/.012)**2)*(z > .10); c = mix_(c, col_(.045, .035, .020), (sock*.85)[:, None])
grown = np.clip(step(noise(P, 11, 6)*.55+noise(P, 27, 7)*.30+N[:, 1]*.62, .44, .66), 0, 1)*(1-face(P)*.7)*(1-np.clip(cut, 0, 1)); fuzz = (.5+.5*noise(P, 95, 9)); green = mix_(col_(.150, .235, .050), col_(.420, .520, .125), np.clip(.18+.62*fuzz+.35*np.clip(N[:, 1], 0, 1)+.25*(big-.5), 0, 1)[:, None]); c = mix_(c, green, (grown*.88)[:, None])          # moss creeps along everything that faces the sky
c[who == 1] = green[who == 1]; g = np.zeros(len(P))
e = who == 2; q = P-EYE*np.c_[sg_(x), np.ones(len(x)), np.ones(len(x))]; q = q/v3(1, .93, 1)/BALL; rim = np.clip(np.hypot(q[:, 0], q[:, 1]), 0, 1); c[e] = mix_(col_(.80, 1.0, .42), col_(.16, .74, .14), step(rim, .22, .86)[:, None])[e]; g[e] = (1-.35*step(rim, .55, .95))[e]
s_ = who == 3; q = (P-SEED)/v3(.037, .052, .029); c[s_] = mix_(col_(1., .74, .22), col_(.86, .30, .04), step(np.hypot(q[:, 0]-.20, q[:, 1]-.28), .10, 1.05)[:, None])[s_]; g[s_] = .95
k = who == 4; under = N[:, 1] < -.2; ring = np.min([np.hypot((x-c0[0])/r0[0], (z-c0[2])/r0[2]) for c0, r0 in CAPS], 0); c[k] = np.where(under[:, None], col_(.88, .78, .58), mix_(col_(.80, .36, .12), col_(.95, .80, .52), step(ring, .62, .92)[:, None]))[k]
k = who == 5; c[k] = mix_(col_(.040, .105, .030), col_(.085, .200, .050), (.5+.5*noise(P, 20, 4))[:, None])[k]
# ---- green light deep in some of the cracks: down from the eyes, round the seed, along the twisted arms, and up its back
where = np.clip(step(noise(P, 4.2, 12), .02, .30), 0, 1); crack = (1-step(f, .015, .10))*(1-np.maximum(isarm, isleg))*step(np.abs(barrel(P)), .035, .02)*step(y, .47, .54)*step(y, 1.03, .96)*(who == 0)*where*(1-front*.9); coil = (1-step(ca, .05, .26))*isarm*step(ax, .34, .42)*step(ax, .66, .60)*(who == 0); vein = np.clip(crack+coil*.9, 0, 1)*(1-grown); c = mix_(c, col_(.30, .95, .22), vein[:, None]); g = np.maximum(g, .62*vein)
b.tint = np.c_[np.clip(c, 0, 1), np.ones(len(c))].astype(np.float32); b.col = np.clip(c, 0, 1); b.glow = b.soften(g, 1)
# ================================================================ joints, and who follows which bone
J = dict(pelvis=(0, .400, -.010), spine_01=(0, .470, -.002), spine_02=(0, .560, .0), spine_03=(0, .650, -.004), neck_01=(0, .760, -.010), Head=(0, .840, .0)); side = dict(clavicle=(.070, .716, -.008), upperarm=(.272, .712, -.012), lowerarm=(.466, .712, -.014), hand=(.668, .712, -.010), knuckle=(.760, .708, -.006), thigh=(.124, .350, -.012), calf=(.127, .212, -.006), foot=(.130, .090, -.024), ball=(.134, .020, .082)); J = {k: v3(*q) for k, q in J.items()}
for k, q in side.items(): J[k+'_l'], J[k+'_r'] = v3(*q), v3(*q)*[-1, 1, 1]
F.Js = J; F.D = {k: q.copy() for k, q in J.items()}; F.M = {k: np.eye(3) for k in BONES}; F.nb = len(BONES)
def upright_(y):
    """the trunk is one piece from its hips to its crown, so it bends and turns like a branch: a little everywhere"""
    a = [step(y, .36, .50), step(y, .44, .60), step(y, .52, .72), step(y, .60, .90), step(y, .70, 1.03)]; w = np.zeros((len(y), len(BONES)), np.float32); names = BONES[:6]
    for i, n in enumerate(names): w[:, IDX[n]] = (a[i-1] if i else 1)-(a[i] if i < 5 else 0)
    return w
b.W = upright_(y); arm = b.soften(np.where((who == 0) | (who == 1), step(ax, .205, .330)*np.maximum(step(y, .54, .60)*step(y, .92, .84), (ax > .42) & (y < 1.02)), 0)*(ax > .18), 6); e_, h_ = gate(ax-.466, .085), gate(ax-.668, .055); follow(b, arm, ((1-e_)[:, None]*both(x, 'upperarm')+(e_*(1-h_))[:, None]*both(x, 'lowerarm')+(e_*h_)[:, None]*both(x, 'hand')))
leg = b.soften(step(y+.10*np.abs(ax-.125), .405, .285), 6); kn, an, ba = gate(.212-y, .080), gate(.100-y, .045), gate(z-.060, .060)*(y < .13); s2 = step(x, -.030, .030)[:, None]; W = (1-kn)[:, None]*(s2*of('thigh_l')+(1-s2)*of('thigh_r'))+(kn*(1-an))[:, None]*(s2*of('calf_l')+(1-s2)*of('calf_r'))+(kn*an*(1-ba))[:, None]*(s2*of('foot_l')+(1-s2)*of('foot_r'))+(kn*an*ba)[:, None]*(s2*of('ball_l')+(1-s2)*of('ball_r')); follow(b, leg*(ax < .45), W)
cush = b.soften((who == 1) & (ax > .15) & (ax < .40) & (y > .70) & (y < .90), 4); follow(b, cush, .42*both(x, 'upperarm')+.36*both(x, 'clavicle')+.22*of('spine_03')); ease(b, b.soften(((ax > .16) & (ax < .36) & (y > .52) & (y < .92))*1., 8), 160 if figure.QUICK else 360); ease(b, b.soften(((y > .27) & (y < .44) & (ax < .30))*1., 6), 120 if figure.QUICK else 260)
def lean(P, m=None, most=math.radians(16)):
    """everybody it fights is taller. The trunk is bent back a little, so that it glowers up at you from under its leaves"""
    P = np.atleast_2d(np.asarray(P, float)); t = np.linspace(0, 1.8, 721); a = most*step(t, .44, 1.00); up = np.r_[0, np.cumsum((np.cos(a[1:])+np.cos(a[:-1]))/2*np.diff(t))]; back = np.r_[0, np.cumsum((np.sin(a[1:])+np.sin(a[:-1]))/2*np.diff(t))]; y, z = P[:, 1], P[:, 2]; q = np.interp(y, t, a); out = np.stack([P[:, 0], np.interp(y, t, up)+z*np.sin(q), z*np.cos(q)-np.interp(y, t, back)], 1); return out if m is None else out*(1-m[:, None])+(P+SHIFT)*m[:, None]
SHIFT = v3(0, 0, 0); SHIFT = (lean(ARM)-ARM)[0]          # the arms go along, and stay straight
b.P = lean(b.P, b.W[:, [IDX[n+q] for n in ('upperarm', 'lowerarm', 'hand') for q in ('_l', '_r')]].sum(1)).astype(b.P.dtype)
for k in F.D: F.D[k] = lean(F.D[k])[0] if k in ('spine_02', 'spine_03', 'neck_01', 'Head') else F.D[k]+SHIFT if k.split('_')[0] in ('clavicle', 'upperarm', 'lowerarm', 'hand', 'knuckle') else F.D[k]
# ================================================================ leaves
lv = Leaves(rng); leaf = lv.leaf
way = lambda el, az: v3(math.sin(math.radians(el))*math.sin(math.radians(az)), math.cos(math.radians(el)), math.sin(math.radians(el))*math.cos(math.radians(az))); C0, R0 = v3(*DOME[0]), v3(*DOME[1])
for el, n, size, lift, bend, off in ((6, 5, .235, 74, 30, 20), (24, 7, .255, 46, 44, 0), (44, 10, .260, 38, 46, 14), (63, 13, .250, 34, 44, 4), (81, 15, .230, 30, 38, 0), (97, 15, .190, 26, 30, 12)):          # like thatch: each row lies on the next one, its tips lifted
    for i in range(n):
        az = (i+.5*(n % 2))*360/n+off+rng.uniform(-7, 7); a = (az+180) % 360-180; e2 = el+rng.uniform(-5, 5); s1 = size*rng.uniform(.86, 1.16); li = lift+rng.uniform(-9, 9); front_ = math.exp(-(a/50)**4)*step(el, 40, 80)
        if el > 90 and abs(a) < 44: continue
        s1 *= 1-.36*front_; li += 16*front_; leaf(C0+R0*way(e2, az)*.97, way(e2+90-li, az), way(e2-li, az), s1, bend*rng.uniform(.8, 1.2), rng.uniform(.95, 1.2), float(np.clip(rng.choice([.0, .15, .35, .55, 1.], p=[.25, .27, .25, .15, .08]), 0, 1)), az)
for at, d, s1, fl in (((.350, 1.325, -.03), (.25, 1, .1), .135, .5), ((.338, 1.255, -.045), (-.55, .75, -.5), .110, .1), ((.345, 1.270, -.03), (.75, .55, .35), .115, .2), ((.428, 1.250, .010), (.8, .45, .35), .105, 1.), ((.034, .796, .338), (.90, -.12, .30), .066, .1)): leaf(at, d, (-.2, .5, .8), s1, 25, 1.15, fl, 999 if at[1] > 1 else -999)
lf = lv.part(); lf.P = lean(lf.P); F.parts.append(lf)
CH = {}
for nm, az in (('front', 0), ('left', 90), ('back', 180), ('right', -90)): d = v3(math.sin(math.radians(az)), 0, math.cos(math.radians(az))); CH[az] = F.chain('leaf_'+nm, lean([C0+d*.10+v3(0, .03, 0), C0+d*.36+v3(0, .02, 0)]), 'Head', stiff=.52, drag=.07, grav=.12, rad=.01, kind=3)[0][0]
top_ = F.chain('leaf_top', lean([C0+v3(0, .10, 0), C0+v3(0, .36, 0)]), 'Head', stiff=.52, drag=.07, grav=.10, rad=.01, kind=3)[0][0]; names = BONES+[q[0] for q in F.bones]; W = []
for v, (t, az) in zip(lv.V, lv.tags):
    w = np.zeros((len(v), len(names)), np.float32); k = (.20+.62*step(t, .0, .9)) if abs(az) < 900 else 0*t
    if az == 999: w[:, IDX['Head']] = 1
    elif az == -999: w[:, :len(BONES)] = upright_(np.full(len(v), .805))
    else:
        tp = step(np.linalg.norm((v-C0)[:, [0, 2]], axis=1), .20, .06); w[:, names.index(top_)] = k*tp
        for a0, nm in CH.items(): w[:, names.index(nm)] = k*(1-tp)*max(0, math.cos(math.radians(az-a0)))**2
        w[:, IDX['Head']] = 1-w.sum(1)
    W.append(w)
lf.W = np.concatenate(W)
# ---- berries, in threes
import trimesh; ico = trimesh.creation.icosphere(subdivisions=1); BV, BF = [], []
for c0 in ((.165, 1.135, .268), (-.150, 1.190, .245), (.395, 1.180, .030), (-.262, 1.150, -.150)):
    for i in range(3): a = i*2.1+c0[0]*9; BV.append(ico.vertices*.0235*(1-.08*i)+v3(*c0)+v3(math.cos(a)*.024, math.sin(a)*.022, .012*i)); BF.append(ico.faces+42*len(BF))
V = np.concatenate(BV); T = np.concatenate(BF); be = part('berries', V, T, 12*36, 1.2, 1.); q = V-np.repeat(np.array([v.mean(0) for v in BV]), 42, 0); q = unit(q); c = mix_(col_(.42, .015, .020), col_(.90, .085, .050), step(q@unit(v3(-.3, .8, .5)), -.6, .8)[:, None]); be.tint = np.c_[c, np.ones(len(c))].astype(np.float32); be.col = c; be.glow = np.full(len(c), .10); be.P = lean(be.P); be.W = np.repeat(of('Head')[None], len(V), 0); F.parts.append(be)
# ================================================================ finish
if os.environ.get('STOP') == 'shape': pickle.dump([(p.P, p.F, p.tint[:, :3] if p.tint is not None else p.col, p.glow) for p in F.parts], open(f'{F.lib}/shape.pkl', 'wb')); say('wrote the dense shape'); sys.exit()
F.proof(f'{F.lib}/proof.jpg'); picture(b, .34, .16)
far(F.finish(size=1024, lods=(10000, 3800, 1250), tone=dict(feet=.14), meta=dict(weapon='wood', solid=1)))
