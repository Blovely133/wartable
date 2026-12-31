# Cairnling: four river stones held together by roots. Read by live.py (tools/art/beasts/<name>.py, or WARTABLE_LINE while somebody works on him); every name of live.py may be used here.
# He is made differently from all others: he is not ONE skin that bends, but ten closed stones that stand on each other. `skin` as everywhere (it holds the arms); `thin`, `flat` and `ask` are his own (part 5), for him alone:
# the raw body is cut into stones along the creases between them, every stone is closed where it was cut and hangs on one bone. So nothing tears when he falls apart, and nothing bends but the roots about his arms and shoulders.
NAME, NO, RAW, h = 'cairnling', 63, 'cairnling_gen2', 1.30

# ---- 1 joints, metres; x > 0 is HIS left. They lie in the seams between the stones; the head's joint lies at the BACK of the top stone: it opens and shuts over the eyes like a visor
J = dict(pelvis=(0, .36, .00), spine_01=(0, .46, .00), spine_02=(0, .575, .00), spine_03=(0, .64, .00), neck_01=(0, .84, .00), Head=(0, 1.05, -.13),
    clavicle=(.16, .86, -.02), upperarm=(.33, .87, -.02), lowerarm=(.45, .85, -.01), hand=(.645, .81, .01),
    thigh=(.22, .35, .00), calf=(.235, .27, .01), foot=(.24, .125, -.02), slab=(0, .455, .00), eyes=(.007, 1.025, .125))
ENDS = dict(Head=(0, 1.16, .06), hand=(.84, .74, .03), foot=(.25, .05, .20))
def own(q):
    """for the arms and the collar only (every other stone gets its one bone from `stone`): chest below, collar above their crease"""
    x, y, z = q.p.T; b = q.i; l = q.l.copy(); trunk = np.isin(l, [b[k] for k in ('pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'Head')])
    l = np.where(trunk, np.where(y > COLLAR(x, z), b['neck_01'], b['spine_03']), l); l = np.where((y < .60) & (abs(x) < .42), b['spine_03'], l)
    for s, g in (('l', 1), ('r', -1)): m = np.isin(l, [b[k+s] for k in ('upperarm_', 'lowerarm_', 'hand_')]) & (x*g > .33); u = x*g; l = np.where(m, np.where((u > .655) | (u > .625) & (y < .745), b['hand_'+s], np.where(u > .452, b['lowerarm_'+s], b['upperarm_'+s])), l)          # an arm is three stones: shoulder, forearm, fist with its thumb
    return l
# how thick the body is about each bone (half its breadth there), and over how many metres one bone hands over to the next
WIDE = {k: round(v*h, 3) for k, v in dict(pelvis=.17, spine_01=.17, spine_02=.17, spine_03=.17, neck_01=.15, Head=.13, clavicle=.07, upperarm=.075, lowerarm=.065, hand=.05, thigh=.08, calf=.06, foot=.06, slab=.01, eyes=.01).items()}
SOFT = dict(pelvis=.010, spine_01=.010, spine_02=.010, spine_03=.016, neck_01=.016, Head=.010, clavicle=.016, upperarm=.014, lowerarm=.010, hand=.010, thigh=.010, calf=.010, foot=.010, ball=.010, slab=.010, eyes=.010)          # stone does not bend: hardly any handing over
def fists(W, J_, q):
    """his hands are open in the sculpt; who strikes with stone fists has his fingers bent: the three finger stones are turned down about their roots, the thumb stays"""
    W = W.copy(); g = np.sign(W[:, 0]); x = abs(W[:, 0]); a = np.radians(CURL)*step(x, .752, .800); dx, dy = x-.770, W[:, 1]-.785; m = x > .752
    W[m, 0] = (g*(.770+dx*np.cos(a)+dy*np.sin(a)))[m]; W[m, 1] = (.785-dx*np.sin(a)+dy*np.cos(a))[m]; return W, None
CURL = 58

# ---- 3 where one stone ends and the next begins. Everything between the two marks needs numpy only; the small tools read it from here
# ==== stones
RING = np.arange(-180, 180, 5.)
def rim(tab, at=(0, 0), rho=.22, K=16):
    """a seam: heights on a ring round `at` (angle: 0 in front, + to his left), running out smooth to its middle. Gives y(x, z, dome): dome metres higher in the middle"""
    a = sorted(tab.items()); y = np.interp(RING, [k-360 for k, _ in a]+[k for k, _ in a]+[k+360 for k, _ in a], [v for _, v in a]*3); c = np.fft.rfft(np.roll(y, -36))/len(y)
    q = rho if isinstance(rho, dict) else {0: rho}; b = sorted(q.items()); ro = lambda t: np.interp(np.degrees(t), [k-360 for k, _ in b]+[k for k, _ in b]+[k+360 for k, _ in b], [v for _, v in b]*3)
    def f(x, z, dome=0.):
        x, z = np.asarray(x, float)-at[0], np.asarray(z, float)-at[1]; t = np.arctan2(x, z); s = np.minimum(np.hypot(x, z)/ro(t), 1); o = c[0].real+dome*(1-s*s)
        for k in range(1, K): o = o+2*s**k*(c[k].real*np.cos(k*t)-c[k].imag*np.sin(k*t))
        return o
    return f
CORE = rim({-180: 1.085, -170: 1.093, -160: 1.093, -150: 1.085, -140: 1.078, -130: 1.047, -120: 1.037, -110: 1.026, -100: 1.026, -90: 1.024, -80: 1.021, -70: 1.014, -60: 1.036, -50: 1.076, -40: 1.084, -20: 1.084, -10: 1.086, 0: 1.084, 10: 1.078, 20: 1.074, 30: 1.064, 40: 1.046, 50: 1.034, 60: 1.016, 70: 1.007, 80: 1.003, 90: .998, 100: .994, 110: .993, 120: 1.003, 130: 1.007, 140: 1.034, 150: 1.074, 160: 1.085, 170: 1.083}, (0, -.02), .18)          # the dark core with the eyes below, the top stone above
CHEST = rim({-180: .603, -170: .606, -160: .610, -150: .613, -140: .618, -130: .620, -120: .620, -110: .616, -100: .616, -90: .621, -80: .623, -70: .628, -60: .628, -50: .625, -40: .623, -30: .621, -20: .621, -10: .616, 0: .612, 10: .600, 20: .588, 30: .580, 40: .567, 50: .560, 60: .552, 70: .533, 80: .545, 90: .565, 100: .572, 110: .578, 120: .589, 130: .589, 140: .592, 150: .595, 160: .599, 170: .601}, (0, 0), {-180: .22, -140: .25, -90: .27, -40: .22, 0: .20, 30: .23, 60: .27, 90: .33, 120: .30, 150: .22})          # the thin green stone below, the chest above
BELLY = rim({-180: .546, -160: .545, -150: .538, -140: .533, -130: .530, -100: .531, -90: .536, -80: .540, -70: .545, -60: .554, -50: .563, -40: .568, -30: .572, -20: .575, 0: .579, 10: .580, 20: .578, 30: .574, 40: .565, 50: .560, 60: .552, 70: .533, 80: .545, 90: .565, 100: .572, 110: .578, 120: .589, 130: .589, 140: .590, 150: .576, 160: .558, 170: .550}, (0, 0), {-180: .20, -140: .20, -90: .27, -40: .23, 0: .20, 30: .23, 60: .27, 90: .33, 120: .30, 150: .20})          # the belly stone below, the thin green one above
COLLAR = rim({-180: .810, -160: .810, -140: .815, -120: .830, -90: .840, -60: .845, -40: .835, -20: .820, 0: .800, 20: .785, 40: .778, 60: .785, 90: .790, 130: .783, 150: .800, 165: .808}, (0, 0), .24)          # the chest below, the collar stone above
LEG = dict(l=rim({-180: .320, -20: .314, 0: .318, 10: .325, 20: .329, 40: .334, 60: .325, 90: .336, 120: .333, 150: .322}, (.24, 0), .11), r=rim({-180: .330, -140: .326, -110: .315, -90: .315, -50: .305, -30: .301, 0: .307, 20: .322, 40: .312, 60: .300, 120: .300, 150: .309}, (-.24, 0), .10))          # leg stone below, belly stone above
FOOT = dict(l=rim({-180: .137, -150: .132, -120: .124, -90: .129, -50: .125, -30: .115, 10: .115, 30: .128, 60: .131, 90: .134, 150: .132}, (.24, .02), .085), r=rim({-180: .121, -130: .106, -90: .118, -60: .126, -30: .114, 60: .114, 120: .119, 150: .131, 170: .124}, (-.24, .02), .085))          # foot stone below, leg stone above
polar = lambda K: np.array([(r*np.sin(np.radians(t)), y, r*np.cos(np.radians(t))) for y, t, r in K])
ROOTS = [polar([(.80, 150, .268), (.75, 148, .268), (.70, 145, .278), (.65, 143.5, .272), (.62, 143.5, .285), (.59, 144, .312), (.57, 145, .335), (.55, 147, .350), (.53, 149, .358), (.51, 149, .363), (.49, 148.5, .363), (.47, 147.5, .366), (.45, 146, .360), (.43, 145, .350)]),
    polar([(.80, 180, .268), (.75, 180, .278), (.70, 177, .288), (.65, 170, .288), (.62, 167.5, .285), (.59, 167, .300), (.57, 167.2, .315), (.55, 168.5, .328), (.53, 171.5, .328), (.51, 174.5, .326), (.49, 177.5, .318), (.47, 180.5, .306), (.45, 183, .300), (.43, 184.5, .292), (.41, 187.5, .282), (.39, 190.5, .268), (.37, 195.5, .248), (.352, 203, .230)]),
    polar([(.67, 323, .285), (.64, 320, .268), (.62, 318.5, .260), (.60, 316, .260), (.58, 314.5, .264), (.56, 313, .273), (.54, 310.5, .300), (.52, 308.5, .318)])]          # three root ends that hang from the chest over the belly stone: they belong to the chest
THICK = (.034, .037, .032)
def by_root(p, more=0.):
    """how deep a place lies inside one of these root ends, metres (below 0: outside)"""
    p = np.asarray(p, float); o = np.full(p.shape[:-1], -9.)
    for K, r in zip(ROOTS, THICK):
        for a, b in zip(K[:-1], K[1:]): d = b-a; t = np.clip(((p-a)@d)/(d@d), 0, 1); o = np.maximum(o, r+more-np.linalg.norm(p-a-t[..., None]*d, axis=-1))
    return o
def above(x, z):
    """outside the dark core the border runs lower, through the open gap below the brow"""
    c = CORE(x, z); r = np.hypot(x, np.asarray(z)+.02); return np.where((r > .222) & (abs(np.degrees(np.arctan2(x, np.asarray(z)+.02))) < 140), np.minimum(c, 1.0), c)
at_leg = lambda x, z: np.hypot((x-.248)/.155, z/.175) < 1          # x counted outward
SHOULDER = (.33, .87, -.02)          # about this point an arm turns (x counted outward), and round it lies a ball of stone that belongs to the arm: no gap when he lifts it
def side(x, y, z):
    """above 0: arm, below 0: chest and collar. The border stands upright where the forearm stone begins, and runs outward below it, round the bulge of the chest"""
    return abs(np.asarray(x, float))-(.385+.20*np.asarray(z, float))-np.maximum(0, .725-np.asarray(y, float))
STONES = ('top', 'body', 'shim', 'belly', 'leg_l', 'leg_r', 'foot_l', 'foot_r', 'eyes', 'slab', 'arm_l', 'arm_r')
def stone(p):
    """for every place of the raw skin the number of its stone"""
    x, y, z = np.asarray(p, float).T; o = np.where(y > above(x, z), 0, np.where(y > CHEST(x, z), 1, np.where(y > BELLY(x, z), 2, 3)))
    o = np.where((o > 1) & (y > .34) & (by_root(np.stack([x, y, z], 1)) > 0), 1, o)
    for s, g, k in (('l', 1, 4), ('r', -1, 5)): m = (o == 3) & (at_leg(x*g, z) & (y < LEG[s](x, z)) | (x*g > .03) & (y < .285)); o = np.where(m, k, o); o = np.where((o == k) & (y < FOOT[s](x, z)), k+2, o)
    o = np.where((o > 1) & (abs(x) > .44), 1, o); return np.where((o == 1) & (side(x, y, z) > 0), np.where(x > 0, 10, 11), o)          # arms
# ==== end of stones

# ---- 4 which part is what, and the colours
EYES = [(.112, 1.026), (-.102, 1.026)]
def eye(x, y, z, more=0.):
    """his eyes are two narrow slits that fall towards the middle: how far inside one of them a place lies (below 0: outside), about in metres"""
    o = -9.
    for ex, ey in EYES: a, b = slit(x, y, ex, ey); k = np.sqrt((a/(.047+more))**2+(b/(.0125+more))**2+((z-.146)/(.020+more))**2); o = np.maximum(o, (1-k)*.0125)
    return o
def slit(x, y, ex, ey): s = np.sign(ex); u, v = (x-ex)*s, y-ey; t = np.radians(16); a, b = u*np.cos(t)+v*np.sin(t), -u*np.sin(t)+v*np.cos(t); return a, b+.18*a*a/.05
def old_eye(p):
    """the bulging eyes of the sculpt: above 0 inside them"""
    x, y, z = np.asarray(p, float).T; o = -9.
    for ex, ey in ((.120, 1.026), (-.108, 1.026)): s = np.sign(ex); o = np.maximum(o, 1-np.sqrt((((x-ex)*s+(y-ey)*.4)/.066)**2+(((y-ey)-(x-ex)*s*.33)/.028)**2+((z-.150)/.040)**2))
    return o
def of_stone(q):
    """which of the ten stones every point of the picture lies on, and how much of it lies where he was cut (0 to 1)"""
    z = got(NAME, 'ask'); return z['W'].astype(int), z['hid'].astype(F)/255
def parts(q):
    """0 top stone, 1 collar, 2 chest, 3 the thin green one, 4 belly, 5 legs, 6 feet, 7 roots, 8 dark core, 9 arms, 10 eyes, 11 the stone he throws"""
    W, hid = of_stone(q); x, y, z = q.at.T; r = np.hypot(x, z+.02); body = np.isin(W, (1, 10, 11)); wood = q.soft(((hue(q.R) > 45) & (hue(q.R) < 95) & (chroma(q.R) > .018)).astype(F), 1.5) > 2
    g = np.select([W == 0, W == 2, W == 3, (W == 4) | (W == 5), (W == 6) | (W == 7), W == 8, W == 9], [0, 3, 4, 5, 6, 10, 11], 2); core = (W == 1) & (y > .955) & (r < .225) & (q.R[:, 0] < .40); g = np.where(body, np.where(core, 8, np.where(W >= 10, 9, np.where(y > COLLAR(x, z), 1, 2))), g); return np.where(wood & body, 7, g)
GREY = lambda s: (np.asarray(s, F)+16)/116          # brightness 0 to 100 as OKLab has it
def cloud(p, size, seed, n=9):
    """unrest without a seam, about -1 to 1: waves of about `size` metres through the stone"""
    g = np.random.default_rng(seed); k = g.normal(size=(n, 3)); k /= np.linalg.norm(k, axis=1, keepdims=True); f = 2*np.pi/size*g.uniform(.7, 1.5, n); return np.sin(p@(k*f[:, None]).T.astype(F)+g.uniform(0, 6.3, n).astype(F)).sum(1)/np.sqrt(n)
# four river stones, four greys. For every part: how bright its middle is, how much of its light and dark stays, how much of its colour, and a push away from the pink of the sculpt (towards green, towards yellow)
STONE = {0: (48, .74, .55, -.003, .005), 1: (38, .90, .85, 0, 0), 2: (33, .85, .36, -.004, .004), 3: (30, .9, .8, 0, 0), 4: (27, .95, .75, 0, 0), 5: (28, .85, .80, 0, 0), 6: (26, .85, .55, -.004, 0), 7: (24, .90, .80, 0, 0), 8: (8, .35, .4, 0, 0), 9: (33.5, .95, .34, -.004, .004), 11: (44, .8, .5, 0, 0)}
def dye(q):
    A, shine, own_ = lifted(q, .335, 0.); A = A.copy(); W, hid = of_stone(q); g = q.part; x, y, z = q.at.T; hid = np.where(W >= 10, np.maximum(hid, step(side(x, y, z), .012, -.004)), hid); hid = np.where(g == 8, step(y, 1.055, 1.08)*step(np.hypot(x, z+.02), .175, .135), hid)          # the stone in his shoulder was never seen in the sculpt; and what of the dark core lies below the top stone is stone too: one sees it when he has fallen apart
    h_ = hue(q.R); c_ = chroma(q.R); moss = q.soft(((h_ > 98) & (h_ < 150) & (c_ > .035)).astype(F), 1.2)*(g != 10)*(g != 8)*(hid < .5)
    for i, (L, k, c, ga, gb) in STONE.items():
        m = g == i; f = m & (moss < .3) & (hid < .2)
        if f.sum() > 50: l0 = float(np.median(A[f, 0])); A[m, 0] = GREY(L)+(A[m, 0]-l0)*k; A[m, 1:] = A[m, 1:]*c+np.array([ga, gb], F)
    for i in (1, 2, 9): m = g == i; A[m, 0] = np.where(A[m, 0] > GREY(STONE[i][0]+13), GREY(STONE[i][0]+13)+(A[m, 0]-GREY(STONE[i][0]+13))*.3, A[m, 0])          # no single face of an arm or of the collar shines out of the shade (light that was painted into the sculpt)
    m = np.isin(g, (0, 1, 2, 3, 4, 5, 9)); A[m, 1] = np.where(A[m, 1] > .009, .009+(A[m, 1]-.009)*.25, A[m, 1])          # stone is not red
    m = np.where(g == 1, step(abs(x), .27, .33), 0)[:, None]; A[:, 1:] = A[:, 1:]*(1-.75*m)+np.array([-.006, .010], F)*.75*m          # the clay red cheek of the collar behind the left arm
    # the roots that bind him are wood and no stone: old bog oak, dark, grooved along their own folds; so one sees where one stone ends and the next begins
    S_ = q.soft(q.R, 2.2); hs, cs = hue(S_), chroma(S_); root = step(q.soft(step(hs, 57.5, 62.5)*step(hs, 94, 86)*step(cs, .011, .016)*step(S_[:, 0], .56, .50)*np.isin(W, (1, 10, 11))*np.isin(g, (1, 2, 9))*(hid < .5)*(1-moss), 1.5), .38, .60); fl = q.A[:, 0]-q.soft(q.A[:, 0], .030/q.dot); gr = clouds(q.at, .016, 301)*.6+clouds(q.at, .007, 302)*.5; say(f'roots: {root.mean()*100:.1f} % of the picture')
    A = mix(A, np.c_[np.clip(GREY(20)+1.75*fl+.026*gr, GREY(7), GREY(38)), .0055+0*fl, .0180+0*fl].astype(F), root)
    q.lift = np.zeros(len(g), F)
    # the stones between them have grain: speckles, here and there a chip
    st = np.isin(g, (0, 1, 2, 3, 4, 5, 6, 9, 11))*(1-root)*(1-moss); sp = clouds(q.at, .0125, 303)*.55+clouds(q.at, .0060, 304)*.55; chip = step(clouds(q.at, .034, 305)+.35*sp, 1.35, 1.75)*st; A[:, 0] += st*(.0165*sp-.050*chip); q.lift += st*(.00055*sp-.0016*chip)+root*.0011*gr
    # moss keeps its green, but is a plant of the shade and no lawn; where it hangs in a seam it is almost black
    M = np.repeat(lab(hexa('#4d5a33'))[None], len(A), 0); B = lifted(q, .335, 0.)[0]; M[:, 0] = np.clip(GREY(30)+(B[:, 0]-(np.median(B[moss > .5, 0]) if (moss > .5).any() else .335))*.85, GREY(11), GREY(50)); M[:, 1:] = M[:, 1:]*.55+B[:, 1:]*.42; A = mix(A, M, moss)
    # where he was cut: the same stone, broken: rough, its own grey, never washed by the river, a little earth in the hollows of it
    n1, n2 = cloud(q.at, .22, 3), cloud(q.at, .055, 5); base = np.array([STONE.get(i, (24,))[0] if i != 8 else 23 for i in range(12)], F)[g]; C = A.copy(); C[:, 0] = GREY(np.clip(base*.84+5.*n1+2.*n2, 11, 38)); C[:, 1] = -.002; C[:, 2] = .008+.008*step(n1+.5*n2, .1, -.9); A = mix(A, C, np.where(g == 10, 0, np.clip(hid, 0, 1)))
    s_ = g == 11; A[s_, 0] = GREY(STONE[11][0]+5*n1[s_]+4*n2[s_]); A[s_, 1] = -.002; A[s_, 2] = .014+.006*n1[s_]; hid = np.where(s_, 0, hid)          # the stone he throws has no picture in the sculpt: a grey one from the river, light enough to be seen coming
    # dark in the cracks and between the stones; no pale lines there
    line = np.clip(-q.soft(q.crease(), .7)/75, 0, 1)*(1-hid); deep = step(q.soft(q.fine, 1.), .50, .16)*(1-hid); A[:, 0] *= (1-.60*line)*(1-.62*deep)*(1-.42*np.clip(q.soft(root, .012/q.dot)*1.6, 0, 1)*(1-root)*(1-hid)*np.isin(g, (1, 2, 9))); A[:, 0] = np.where((hid < .5) & (g != 10), np.minimum(A[:, 0], GREY(12+75*np.clip(q.soft(q.fine, 1.5), 0, 1))), A[:, 0])
    # where the dark core stands on the collar and meets the top stone lies its shadow, without a line between them
    r_ = np.hypot(x, z+.02); foot_ = (W == 1)*(g != 8)*step(r_, .252, .200)*step(y, .90, .945); A[:, 0] = np.where(foot_ > 0, A[:, 0]*(1-.42*foot_), A[:, 0]); A[:, 1:] *= (1-.4*foot_)[:, None]; dark = q.soft((g == 8).astype(F), 1.6)*(g != 10)*(1-hid*(g == 8)); A[:, 0] = np.where((g == 1) | (g == 8), A[:, 0]*(1-dark)+np.minimum(A[:, 0], GREY(9))*dark, A[:, 0])
    # darker towards the ground, worn pale edges
    A[:, 0] *= .86+.14*step(y, .02, .42); A[:, 0] += .030*np.clip(q.soft(q.crease(), 1.)/60, 0, 1)*(1-hid)*(1-step(foot_, 0, .3))*np.isin(g, (0, 1, 2, 4, 5, 6, 9, 11))
    shine = np.where(hid > .5, .02, np.where(g == 8, .02, np.where(g == 7, .05, .045))).astype(F)*(1-.5*moss)
    e = g == 10; k = np.min([(lambda a, b: (a/.047)**2+(b/.0125)**2)(*slit(x, y, *v)) for v in EYES], 0); lit = 1-step(k, .15, 1.0); A[e] = mix(np.repeat(lab(hexa('#4a3f30'))[None], e.sum(), 0), np.repeat(lab(hexa('#d2ccbc'))[None], e.sum(), 0), lit[e]); own_ = np.where(e, .86*np.maximum(1-step(k, .80, 1.05), q.afar), 0).astype(F); shine = np.where(e, .1, shine); q.rough = np.where(hid > .5, .13, np.where(moss > .5, .10, .055)).astype(F)
    A[:, 0] = np.where(e, A[:, 0], np.clip(A[:, 0], GREY(6), GREY(66))); return A.astype(F), shine.astype(F), own_

# ---- 5 the stones, each a closed body
KEEPS = dict(top='Head', shim='spine_02', belly='pelvis', leg_l='calf_l', leg_r='calf_r', foot_l='foot_l', foot_r='foot_r', eyes='eyes', slab='slab')          # which bone holds it. `body` (chest, collar, dark core, roots, arms) is held as `skin` says
SHARE = dict(arm_l=1200, arm_r=1200, top=1450, body=2300, shim=260, belly=1050, leg_l=290, leg_r=290, foot_l=340, foot_r=340, eyes=150, slab=130)          # triangles of the near version
FAR = dict(arm_l=125, arm_r=125, top=190, body=310, shim=36, belly=130, leg_l=34, leg_r=34, foot_l=34, foot_r=34, eyes=20, slab=16)
def filled(G, m, n=60):
    """the cubes of m filled anew from what lies round them, smooth: what lay on a stone is gone and the stone goes on below it"""
    from scipy import ndimage as ni
    O = G.copy(); k = ni.gaussian_filter(np.where(m, 0, G), 3.)/np.maximum(ni.gaussian_filter((~m).astype(F), 3.), 1e-3); O[m] = k[m]
    for _ in range(n): O[m] = ni.uniform_filter(O, 3)[m]
    return O
def bodies(n):
    """the raw body cut into its stones: [(name, how full every cube is, where the first one begins, size of a cube)]"""
    from scipy import ndimage as ni
    z = got(n, 'raw'); cell = h/290; G, lo = heap(z['W'], z['J'], cell); B = G > .5; k = ni.generate_binary_structure(3, 1); D = ni.binary_erosion(ni.binary_dilation(B, k, 2), k, 2); G[D & ~B] = 1; np.savez_compressed(f'{home(n)}/heap.npz', G=np.uint8(np.clip(G*255+.5, 0, 255)), lo=lo, cell=cell)
    X, Y, Z = (lo[a]+(np.arange(G.shape[a])+.5)*cell for a in range(3)); x, z_ = np.meshgrid(X, Z, indexing='ij'); up = lambda S: np.clip((Y[None, :, None]-S[:, None, :])/cell+.5, 0, 1).astype(F); dn = lambda S: 1-up(S)
    R = np.zeros_like(G); a, b = (np.clip(((np.array(v)-lo)/cell).astype(int), 0, G.shape) for v in ((-.34, .31, -.42), (.30, .72, .36))); s_ = tuple(slice(i, j) for i, j in zip(a, b)); p = np.stack(np.meshgrid(X[s_[0]], Y[s_[1]], Z[s_[2]], indexing='ij'), -1); near_ = np.zeros(p.shape[:3], F)
    for i in range(p.shape[0]): near_[i] = np.clip(by_root(p[i])/cell+.5, 0, 1)
    R[s_] = near_; del p, near_; say('root ends')
    A, C, S, Q_ = above(x, z_), CHEST(x, z_), CHEST(x, z_, .012), BELLY(x, z_, -.012); core = CORE(x, z_, .075); r = np.hypot(x, z_+.02); T0 = np.where(r < .18, np.maximum(A, core), A); out = []
    e = np.zeros_like(G); a, b = (np.clip(((np.array(v)-lo)/cell).astype(int), 0, G.shape) for v in ((-.20, .97, .06), (.20, 1.085, .22))); s_ = tuple(slice(i, j) for i, j in zip(a, b)); g = np.meshgrid(X[s_[0]], Y[s_[1]], Z[s_[2]], indexing='ij'); front = .140-.35*np.maximum(abs(g[0]-.005)-.10, 0)-1.2*np.maximum(abs(g[0]-.005)-.10, 0)**2*4; cut = np.clip((front-g[2])/cell+.5, 0, 1); K = G.copy(); K[s_] = np.minimum(K[s_], np.where(old_eye(np.stack(g, -1).reshape(-1, 3)).reshape(g[0].shape) > 0, np.maximum(cut, 0), 1))          # the bulging eyes of the sculpt go, the dark behind them stays
    N0 = filled(G, (R > .02) & (Y[None, :, None] < C[:, None, :]+.02)); say('stones below the roots')
    leg = {s: LEG[s](x, z_) for s in 'lr'}; foot = {s: FOOT[s](x, z_) for s in 'lr'}; by = {s: at_leg(x*g_, z_) for s, g_ in (('l', 1), ('r', -1))}
    out.append(('top', np.minimum(G, up(np.where(r < .222, CORE(x, z_, -.010), A)))))
    whole = np.minimum(np.minimum(K, dn(T0)), np.maximum(up(np.where(abs(x) > .42, 0, CHEST(x, z_, -.018))), R)); far_ = np.zeros_like(G)
    for j in range(len(Y)): far_[:, j, :] = side(x, Y[j], z_)
    out.append(('body', np.minimum(whole, np.clip(.5-(far_-.004)/cell, 0, 1))))
    many = np.random.default_rng(7).normal(size=(17, 3)); many /= np.linalg.norm(many, axis=1)[:, None]          # no smooth ball in the shoulder but a small stone with edges
    for s, g_ in (('l', 1), ('r', -1)):
        a_, b_, c_ = (x*g_-SHOULDER[0])[:, None, :], (Y[None, :, None]-SHOULDER[1]), (z_-SHOULDER[2])[:, None, :]; ball = np.sqrt(a_**2+b_**2+c_**2).astype(F)*.90
        for i_, n_ in enumerate(many): ball = np.maximum(ball, (a_*n_[0]+b_*n_[1]+c_*n_[2]).astype(F)*(1.04+.12*(i_ % 3)/2))
        out.append((f'arm_{s}', np.minimum(whole, np.maximum(np.clip(.5+far_/cell, 0, 1), np.clip(.5+(.098-ball)/cell, 0, 1)))*(x*g_ > .1)[:, None, :])); del ball
    del whole, far_; say('arms')
    out.append(('shim', np.minimum(np.minimum(N0, dn(S)), np.minimum(up(Q_), (abs(x) < .42)[:, None, :]))))
    out.append(('belly', np.minimum(np.minimum(N0, dn(BELLY(x, z_, .030))), np.minimum(np.where(by['l'], leg['l'], np.where(by['r'], leg['r'], -9.))[:, None, :].astype(F)*0+up(np.where(by['l'], leg['l'], np.where(by['r'], leg['r'], .285))), (abs(x) < .44)[:, None, :]))))
    for s, g_ in (('l', 1), ('r', -1)):
        hi = np.where(by[s], LEG[s](x, z_, .034), .285); out.append((f'leg_{s}', np.minimum(np.minimum(N0, dn(hi)), up(FOOT[s](x, z_, -.012))*(x*g_ > .03)[:, None, :]))); out.append((f'foot_{s}', np.minimum(G, dn(FOOT[s](x, z_, .030)))*(x*g_ > .03)[:, None, :]))
    c2 = .0024; g = [np.arange(a, b, c2) for a, b in ((-.18, .19), (.98, 1.075), (.10, .19))]; m = np.meshgrid(*g, indexing='ij'); out = [(k, *box(v, lo, cell)) for k, v in out]; out.append(('eyes', np.clip(eye(*m)/c2+.5, 0, 1).astype(F), np.array([v[0]-c2/2 for v in g]), c2)); out.append(('slab', *flatstone()))
    o = {k: v for k, *v in out}; return [(k, *o[k]) for k in STONES]
def box(G, lo, cell):
    """only the part of the heap in which something lies"""
    i = [np.nonzero((G > .02).any(tuple(b for b in range(3) if b != a)))[0] for a in range(3)]; a, b = np.array([k[0]-3 for k in i]).clip(0), np.array([k[-1]+4 for k in i]); return G[tuple(slice(u, v) for u, v in zip(a, b))].astype(F), lo+a*cell, cell
def flatstone(c=.0034):
    """the stone he throws: as long as a hand, thin, chipped. At rest it lies hidden inside his belly stone"""
    r = np.random.default_rng(11); at = np.array(J['slab']); g = np.stack(np.meshgrid(*[np.arange(-v, v, c) for v in (.19, .05, .15)], indexing='ij'), -1); d = np.full(g.shape[:3], 9.)
    for k in range(11): a = k/11*2*np.pi+r.uniform(-.2, .2); n = np.array([np.cos(a), r.uniform(-.35, .35), np.sin(a)]); n /= np.linalg.norm(n); q = np.hypot(n[0]*.165, n[2]*.122)*r.uniform(.88, 1.); d = np.minimum(d, q-g@n)
    for k in range(5): a = r.uniform(0, 7); n = np.array([np.cos(a)*r.uniform(.05, .26), 1, np.sin(a)*r.uniform(.05, .26)]); n /= np.linalg.norm(n); d = np.minimum(d, np.minimum(r.uniform(.023, .030)-g@n, r.uniform(.023, .030)+g@(n*[1, 1, -1])))
    return np.clip(d/c+.5, 0, 1).astype(F), at-[.19, .05, .15], c
def stones_thin(n):
    """instead of `thin`: every stone gets a skin of its own, is cut down for itself, and knows its number (W) and which of its points lie where it was cut from its neighbour (hid)"""
    import fast_simplification as fs; from scipy import ndimage as ni; from scipy.ndimage import map_coordinates
    c = T[n]; R = Rig(n); H = Hold(n); parts_ = bodies(n); hp = np.load(f'{home(n)}/heap.npz'); G0, lo0, c0 = hp['G'].astype(F)/255, hp['lo'], float(hp['cell']); out = []
    for k, (name, G, lo, cell) in enumerate(parts_):
        if name != 'eyes': G = ni.gaussian_filter(G, .75)
        l, m = ni.label(G > .5)
        if m > 1 and name != 'eyes': q = np.bincount(l.ravel()); q[0] = 0; G[(l > 0) & (l != q.argmax())] = 0
        P, I = shell(G, lo, cell); full = len(I); tidy = lambda P, I: (lambda I: (lambda u, b: (P[u].astype(F), b.reshape(-1, 3)))(*np.unique(I, return_inverse=True)))(I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])].astype(np.int64))
        if full > 4000: P, I = tidy(*fs.simplify(P, I.astype(np.int32), target_count=int(full*.6), agg=4.))
        M = ring(I, len(P))
        if name not in ('eyes', 'slab'):
            t, many = c.get('thorns', (.15, 80)); s = slim((G, lo, cell), P, t, .010*h)[:, None]
            for _ in range(many): P = P+(M@P-P)*s*.75
        if full > 4000: P, I = tidy(*fs.simplify(P.astype(F), I.astype(np.int32), target_count=int(max(full*.25, 3000)), agg=3.)); M = ring(I, len(P))
        N = smooth_dirs(P, I); X = np.zeros((len(P), R.n), F)
        if name in ('body', 'arm_l', 'arm_r'): X = H.ask(P, N); X = arms(P, X, R, name)
        else: X[:, R.names.index(KEEPS[name])] = 1
        hid = map_coordinates(G0, ((P+N*.012-lo0)/c0-.5).T, order=1) > .5 if name not in ('eyes', 'slab') else np.zeros(len(P), bool)
        a = np.where(hid, .30, 1.)*(np.asarray(c['matter'](P, N), F) if 'matter' in c else 1.); I = single(node(n, [(SHARE[name], [.004, .012, .05, .2, 1.], [])], grown(P, both(c.get('big', []))), np.c_[N*a[:, None], X], I, [.40]*3+[c.get('bend', .12)]*X.shape[1])[0])
        u, b = np.unique(I, return_inverse=True); I = b.reshape(-1, 3); S = N.copy()
        for _ in range(6 if full > 4000 else 1): S = M@S
        p = P[u]; q = nz(smooth_dirs(p, I)*.35+nz(S[u])*.65); out.append((p, q.astype(F), I, X[u], np.full(len(u), k), hid[u])); A = np.linalg.norm(np.cross(p[I[:, 1]]-p[I[:, 0]], p[I[:, 2]]-p[I[:, 0]]), axis=1)/2; say(f'{name}: {full} -> {len(I)} triangles, {len(u)} points, {A.sum()*1e4:.0f} square cm, {A[hid[u][I].all(1)].sum()/A.sum()*100:.0f} % of them hidden')
    o = np.cumsum([0]+[len(v[0]) for v in out]); P, N, X, W, hid = (np.concatenate([v[i] for v in out]) for i in (0, 1, 3, 4, 5)); I = np.concatenate([v[2]+a for v, a in zip(out, o)]); keep(n, 'thin', P=P, N=N, I=I, X=X, W=W.astype(np.uint8), hid=hid); say(f'{len(P)} points, {len(I)} triangles'); apart(n)
def stones_flat(n):
    """`flat`, but every stone is cut down for itself in the two smaller versions too: none may vanish, or one would see through him"""
    from unfold import unfold
    c = T[n]; z = got(n, 'thin'); P, N, I, X, W, hid = (z[k] for k in ('P', 'N', 'I', 'X', 'W', 'hid')); big = both(c.get('big', [])); w = np.clip(.40+.75*np.sqrt(seen(P, I)), .40, 1); w = w*np.asarray(c['room'](P[I].mean(1), nz(N[I].mean(1))), F) if 'room' in c else w; own_ = W[I[:, 0]]; w = np.where(hid[I].all(1), .34, w).astype(F); w = np.where(np.isin(own_, [STONES.index('eyes')]), 1.6, np.where(own_ == STONES.index('slab'), .9, w)).astype(F)
    e = min(c['px'], 1024); a = np.linalg.norm(np.cross(P[I[:, 1]]-P[I[:, 0]], P[I[:, 2]]-P[I[:, 0]]), axis=1)/2; f = c.get('field', .042); s = np.sqrt((a*w*w).sum()*f/(.66-f)); n0 = len(P); sq = np.array([[50, 0, 0], [50+s, 0, 0], [50+s, s, 0], [50, s, 0]], F)
    m, J_, U = unfold(np.r_[P, sq], np.r_[I, [[n0, n0+1, n0+2], [n0, n0+2, n0+3]]], e, 8*e//c['px'], np.r_[w, 1, 1].astype(F), say=say); at = [np.nonzero(m == n0+k)[0][0] for k in range(4)]; O, dx, dy = U[at[0]], U[at[1]]-U[at[0]], U[at[3]]-U[at[0]]; J_ = J_.astype(np.int64)[:len(I)]; assert (m[J_] < n0).all()
    keep_ = np.unique(J_); of = np.full(len(m), -1); of[keep_] = np.arange(len(keep_)); J_ = of[J_]; m, U = m[keep_], U[keep_]; P0, N0, X0, W0, H0 = P, N, X, W, hid; P, N, X, W, hid = P0[m], N0[m], X0[m], W0[m], H0[m]; mid = c['tris'][1]/c['tris'][0]
    def each(P, N, A, I, W, many, errors, k, name):
        out = []
        for i, st in enumerate(STONES): g = I[W[I[:, 0]] == i]; out.append(single(node(n, [(many(st), errors, [])], grown(P, [(a, r, 1+(b-1)*k) for a, r, b in big]), A, g, WEIGH[name]+[c.get('bend', .12)*.8]*X.shape[1], name)[0]))
        return np.concatenate(out)
    WEIGH = dict(mid=[.34]*3+[.45]*2, far=[.22]*3); M = each(P, N, np.c_[N*np.where(hid, .3, 1.)[:, None], U*2.2, X], J_, W, lambda st: int(SHARE[st]*mid*(1.3 if st in ('eyes', 'slab') else 1.)), [.01, .03, .08, .2, .5], .7, 'mid'); say(f'middle: {len(M)} triangles')
    G = each(P0, N0, np.c_[N0*np.where(H0, .3, 1.)[:, None], X0], I, W0, lambda st: FAR[st], [.02, .05, .12, .3, 1.], .5, 'far'); u, b = np.unique(G, return_inverse=True); G = b.reshape(-1, 3); side = int(np.linalg.norm(dx)*c['px']); fm, FI, FU = unfold(P0[u], G, side, 4, None, say=say); fm = u[fm]; say(f'far: {len(FI)} triangles in a field of {side} points'); say('triangles of each stone near, middle, far:', {st: [int((w_[i_[:, 0]] == k).sum()) for w_, i_ in ((W, J_), (W, M), (W0[fm], FI))] for k, st in enumerate(STONES)})
    keep(n, 'flat', P=np.r_[P, P0[fm]], N=np.r_[N, N0[fm]], X=np.r_[X, X0[fm]], U=np.r_[U, O+FU[:, :1]*dx+FU[:, 1:]*dy].astype(F), I=J_, M=M, G=FI.astype(np.int64)+len(P), near=len(P), W=np.r_[W, W0[fm]], hid=np.r_[hid, H0[fm]])
def stones_ask(n, small=2):
    """`ask`, but every stone asks only its own part of the raw skin: below a root that hung over it, or where it was cut from its neighbour, no strange paint comes through. What nobody can answer is marked (hid) and gets a paint of its own"""
    from scipy.spatial import cKDTree
    c = T[n]; z = got(n, 'flat'); P, N, U, I = (z[k] for k in 'PNUI'); I = np.r_[I, z['G']]; Wo = z['W'][I[:, 0]]; r = got(n, 'raw'); W, J_, uv, im = r['W'], r['J'], r['uv'], picture(r); RN = smooth_dirs(W, J_); px = c['px']; R = px*small; tri, bar = places(U, I, R); ys, xs = np.nonzero(tri >= 0); t = tri[ys, xs]; b = bar[ys, xs]; del tri, bar; cell = (ys//small)*px+xs//small; say(f'{len(t)/1e6:.1f} million places to ask for')
    mid = W[J_].mean(1); mine = stone(mid); mine = np.where(old_eye(mid) > -.12, 99, mine); lut = lin(np.arange(256)/255); hh, ww_ = im.shape[:2]; col, nor, at, pos, own_ = (np.zeros((px*px, 3), F) for _ in range(5)); cnt = np.zeros(px*px, F); lost = np.zeros(px*px, F); reach = c.get('reach', h*.035); fN = np.cross(W[J_[:, 1]]-W[J_[:, 0]], W[J_[:, 2]]-W[J_[:, 0]]).astype(F)
    for w_ in range(len(STONES)):
        todo = np.nonzero(Wo[t] == w_)[0]; sub = np.nonzero(mine == w_)[0]
        if not len(todo): continue
        sc = scene(W, J_[sub]) if len(sub) else None; tree = cKDTree(np.concatenate([mid[sub], nz(fN[sub])*.05], 1)) if len(sub) else None
        for e in (todo[a:a+400000] for a in range(0, len(todo), 400000)):
            f = I[t[e]]; k = np.stack([b[e, 0], b[e, 1], 1-b[e].sum(1)], 1).astype(F)[..., None]; p = (P[f]*k).sum(1); d = nz((N[f]*k).sum(1)).astype(F); g = np.zeros(len(e), int); q = np.zeros((len(e), 2), F); no = np.ones(len(e), bool); s = cell[e]
            if sc is not None:
                hit = []
                for way in (d, -d): i, far, u, v = cast(sc[0], p+d*2e-4, way, reach); hit.append((np.where((i >= 0) & ((fN[sub[np.maximum(i, 0)]]*d).sum(1) > 0), far, 9.), i, u, v))
                a = hit[0][0] < hit[1][0]; far, i, u, v = (np.where(a, x, y) for x, y in zip(*hit)); no = far > 8; i = np.maximum(i, 0)
                if no.any(): i[no] = tree.query(np.concatenate([p[no], d[no]*.05], 1))[1]; u[no] = v[no] = .33
                g = sub[i]; w3 = np.stack([1-u-v, u, v], 1).astype(F)[..., None]; q = (uv[g].astype(F)/65535*w3).sum(1); A = ((col, lut[im[np.clip((q[:, 1]*hh).astype(np.int32), 0, hh-1), np.clip((q[:, 0]*ww_).astype(np.int32), 0, ww_-1)]]), (nor, np.where(no[:, None], d, nz((RN[J_[g]]*w3).sum(1)))), (at, np.where(no[:, None], p, (W[J_[g]]*w3).sum(1))))
            else: A = ((col, np.full((len(e), 3), .10, F)), (nor, d), (at, p))
            one = np.bincount(s, minlength=px*px); L = np.nonzero(one)[0]; cnt += one; lost[L] += np.bincount(s, no.astype(F), px*px)[L]
            for S, V in (*A, (pos, p), (own_, d)):
                for a in range(3): S[L, a] += np.bincount(s, V[:, a], px*px)[L]
    j = np.nonzero(cnt)[0]; col, nor, at, pos, own_ = col[j]/cnt[j, None], nz(nor[j]), at[j]/cnt[j, None], pos[j]/cnt[j, None], nz(own_[j]); hid = lost[j]/cnt[j]; say(f'paint and relief carried over, {hid.mean()*100:.1f} % lie where he was cut'); sc = scene(W, J_)
    r_ = np.hypot(at[:, 0], at[:, 2]+.02); b_ = (step(at[:, 1], .925, .945)*step(at[:, 1], 1.004, .990)*step(r_, .112, .130)*step(r_, .26, .235))[:, None]; nor = nz(nor*(1-b_)+own_*b_)          # the seam round the dark core is ragged in the sculpt: a pale wavy thread in the darkest place. It gets no relief
    fine = around(at, nor, sc[0], h*.055, 28, np.random.default_rng(3), .004); say('hollows'); wide = around(at, nor, sc[0], h*.28, 20, np.random.default_rng(4), .010); say('shade'); no = hid > .5; fine[no] = np.maximum(fine[no], .80); wide[no] = np.maximum(wide[no], .45)
    tri, _ = places(U, I, px); ty = tri.reshape(-1)[j]; near_ = np.zeros(len(j), np.uint8); near_[:] = 255; near_[ty >= 0] = Wo[ty[ty >= 0]]
    if (near_ == 255).any(): g = near_ == 255; near_[g] = near_[~g][cKDTree(np.c_[j[~g] % px, j[~g]//px]).query(np.c_[j[g] % px, j[g]//px])[1]]
    keep(n, 'ask', j=j.astype(np.int32), col=np.round(np.sqrt(np.clip(col, 0, 1))*65535).astype(np.uint16), nor=np.round(nor*32767).astype(np.int16), own=np.round(own_*32767).astype(np.int16), at=at.astype(F), rise=((at-pos)*own_).sum(1).astype(np.float16), fine=np.round(np.clip(fine, 0, 1)*65535).astype(np.uint16), wide=np.round(np.clip(wide, 0, 1)*65535).astype(np.uint16), W=near_, hid=np.round(hid*255).astype(np.uint8)); say('kept')
def stones_fig(n):
    """`fig`, and then: where a stone was cut from its neighbour it is dark while he stands, and must not be black when he falls apart"""
    THEIRS['fig'](n); z = got(n, 'flat'); p = f'{P_.OUT}/{n}.pkl'; r = pickle.load(open(p, 'rb')); ao = r['ao'].copy(); g = np.isin(z['W'], [STONES.index('slab')]); ao = np.where(g, .8, np.where(z['hid'], np.maximum(ao, .40), np.maximum(ao, .10))).astype(F); r['ao'] = ao; r['stones'] = z['W'].astype(np.uint8); pickle.dump(r, open(p+'.new', 'wb')); os.replace(p+'.new', p)
def arms(P, X, R, name='body'):
    """what the way through the body gave to stones below or above goes to chest and collar"""
    i = R.names.index; X = X.copy(); up_ = P[:, 1] > COLLAR(P[:, 0], P[:, 2])
    for b in ('pelvis', 'spine_01', 'spine_02', 'Head', 'thigh_l', 'thigh_r', 'calf_l', 'calf_r', 'foot_l', 'foot_r', 'eyes', 'slab'): k = i(b); w = X[:, k].copy(); X[:, k] = 0; X[up_, i('neck_01')] += w[up_]; X[~up_, i('spine_03')] += w[~up_]
    low = (P[:, 1] < CHEST(P[:, 0], P[:, 2])+.01) & (abs(P[:, 0]) < .40); X[low] = 0; X[low, i('spine_03')] = 1; core = (P[:, 1] > .985) & (np.hypot(P[:, 0], P[:, 2]+.02) < .23); X[core] = 0; X[core, i('neck_01')] = 1
    mine = [i(k+name[-1]) for k in ('upperarm_', 'lowerarm_', 'hand_')] if name != 'body' else [i('spine_03'), i('neck_01')]; k = X[:, mine]; lost = 1-k.sum(1); X = np.zeros_like(X); X[:, mine] = k          # an arm hangs on the bones of the arm alone, the chest on those of the trunk: no skin runs from one to the other
    if name != 'body': X[:, mine[0]] += lost
    else: X[up_, mine[1]] += lost[up_]; X[~up_, mine[0]] += lost[~up_]
    return X/X.sum(1, keepdims=True)
def apart(n):
    """look: the stones pulled apart, from three sides, in clay: are they closed, are the cut faces round?"""
    z = got(n, 'thin'); P, N, I, W = (z[k] for k in ('P', 'N', 'I', 'W')); up = dict(top=.50, body=.28, shim=.14, belly=0, leg_l=-.12, leg_r=-.12, foot_l=-.24, foot_r=-.24, eyes=.28, slab=0, arm_l=.28, arm_r=.28); go = np.array([(dict(arm_l=.22, arm_r=-.22).get(k, 0), up[k], .34 if k == 'eyes' else 0) for k in STONES], F); go[STONES.index('slab')] = (.75, -.1, 0); b = Body(P+go[W], I, N); V = [(y, p, None, (0, .72, 0), 2.1) for y, p in ((0, 0), (90, 0), (180, 0), (25, 40), (205, 40), (25, -40))]; sheet([shot(b, v, 760, 760, 'clay', fine=1, sky=6) for v in V], [f'{v[0]} {v[1]}' for v in V], 3, f'{home(n)}/look/apart.jpg')

between = lambda b, k=.45: tuple(round(u+(v-u)*k, 3) for u, v in zip(J[b], ENDS[b]))          # a place between a joint and the end of its bone
T[NAME] = dict(no=NO, raw=RAW, high=h, mend=fists, tris=(sum(SHARE.values()), 3400, sum(FAR.values())), px=1024, J=J, ends=ENDS, wide=WIDE, soft=SOFT, own=own, extra=dict(ball_l=('slab', 'pelvis'), ball_r=('eyes', 'neck_01')),
    parts=parts, paint=dye,
    face=(0, 1.03, .10, .30),                            # what `face` shows: x, y, z, half the width
    big=[((0, 1.03, .14), .20, 1.35), (between('hand'), .12*h, 1.8)],
    meta=dict(eye=1.03, weapon='stones', wild='cl_', solid=1))
THEIRS = dict(STEPS); THEIRS = {k: getattr(v, 'theirs', v) for k, v in THEIRS.items()}
def only_his(own_, theirs):
    def step_(n): return (own_ if n == NAME else theirs)(n)
    step_.theirs = theirs; return step_          # this file may be read twice (from tools/art/beasts and as WARTABLE_LINE): then the later one counts
for k_, f_ in dict(thin=stones_thin, flat=stones_flat, ask=stones_ask, fig=stones_fig, apart=apart).items(): STEPS[k_] = only_his(f_, THEIRS.get(k_, lambda n: say('only for', NAME)))
