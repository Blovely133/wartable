# Ramlet (62), Barkram's young one. How such a line is made: tools/beast/HOW.md; every word is explained at the head of tools/art/live.py.
# You may use every name of live.py here (step, lab, hexa, mix, around3, clouds, np, F, lifted, plain ...). Finished examples: gloamcap in tools/art/beasts/gloamcap.py on top of his line in live.py (stone skin, a stiff cap, cracks, splits, relief of his own), bramblehare in live.py (fur, ears that swing, toes).
NAME, NO, RAW, h = 'ramlet', 62, 'ramlet_gen2', 1.40          # name, number, folder below wartable-art/gen, metres from the soles to the HIGHEST point (ears, horns, cap)

# ---- 1 joints.
# x > 0 is HIS left (the right half of the picture from the front). Names without _l/_r count for the left and are mirrored.
J = dict(pelvis=(0, .36, -.08), spine_01=(0, .46, -.08), spine_02=(0, .58, -.08), spine_03=(0, .70, -.09), neck_01=(0, .86, -.04), Head=(0, .96, .06),
    clavicle=(.10, .84, -.08), upperarm=(.31, .85, -.05), lowerarm=(.45, .81, .00), hand=(.57, .76, .10),
    thigh=(.20, .34, -.06), calf=(.22, .20, -.03), foot=(.22, .07, -.07), ear_l=(.150, 1.158, .102), ear_r=(-.178, 1.155, .165))
ENDS = dict(hand=(.71, .72, .22), foot=(.24, .03, .13), ear_l=(.243, 1.159, .117), ear_r=(-.288, 1.149, .150))
LINES = dict(Head=[((0, .96, .06), (0, .97, .38)), ((0, .98, .08), (0, 1.264, .27)), ((0, 1.22, .20), (.22, 1.29, .17)), ((.22, 1.29, .17), (.36, 1.25, .01)), ((.36, 1.25, .01), (.44, 1.28, -.06)), ((0, 1.22, .20), (-.25, 1.29, .16)), ((-.25, 1.29, .16), (-.38, 1.25, 0)), ((-.38, 1.25, 0), (-.48, 1.30, -.10))])          # to the nose, to the disc, along both horns
# how thick the body is about each bone (half its breadth there), and over how many metres one bone hands over to the next
WIDE = {k: round(v*h, 3) for k, v in dict(pelvis=.17, spine_01=.17, spine_02=.17, spine_03=.15, neck_01=.12, Head=.13, clavicle=.08, upperarm=.065, lowerarm=.055, hand=.05, thigh=.08, calf=.06, foot=.06, ear=.022).items()}
SOFT = {k: round(v*h, 3) for k, v in dict(pelvis=.055, spine_01=.055, spine_02=.055, spine_03=.05, neck_01=.045, Head=.035, clavicle=.04, upperarm=.033, lowerarm=.026, hand=.016, thigh=.045, calf=.025, foot=.018, ear=.010).items()}
def own(q):
    """his ears hang on bones of their own; from the wool round them they take nothing"""
    l = q.l.copy()
    for b in ('ear_l', 'ear_r'):
        a, e = np.array(J[b]), np.array(ENDS[b]); d = (e-a)/np.linalg.norm(e-a); t = (q.p-a)@d; r = np.linalg.norm(q.p-a-t[:, None]*d, axis=1); m = (t > 0) & (r < .052) & (t < .14); l[(l == q.i[b]) & ~m] = q.i['Head']; l[(l == q.i['Head']) & m & (t > .012)] = q.i[b]
    return l

# ---- 1b the disc on his forehead. In the sculpt it hangs like the peak of a cap over his eyes, and from a hero's height nobody ever saw them. It becomes a fifth smaller, moves up and back and leans back 12 degrees more: from up to 40 degrees above one looks him in the eyes
nz_ = lambda v: np.array(v, float)/np.linalg.norm(v)
def frame_(at, n): n = nz_(n); u = nz_(np.cross([0, 1, 0], n)); return np.array(at, float), n, u, np.cross(n, u)
OLD = frame_((-.017, 1.255, .334), (-.021, .412, .911)); SMALL, TILT = .80, 36.          # where it sits in the sculpt (t/discfit.py), how much of its size stays, how far it leans back now
DISC = frame_((-.019, 1.264, .290), (0, np.sin(np.radians(TILT)), np.cos(np.radians(TILT)))); WOOD, BARK = .113, .131          # where it sits now; the sawn wood reaches so far from its middle, the bark round it so far
def on_disc(p, f=DISC):
    """places seen from the disc: to his left, up along it, how far in front of the sawn face; how far from its middle, at which angle"""
    d = p-f[0]; a, b, x = d@f[2], d@f[3], d@f[1]; return a, b, x, np.hypot(a, b), np.arctan2(b, a)
def mend_now(W):
    a, b, x, r, _ = on_disc(W, OLD); k = step(x, -.092, -.058)*step(r, .198, .172); to = DISC[0]+DISC[2]*(a*SMALL)[:, None]+DISC[3]*(b*SMALL)[:, None]+DISC[1]*x[:, None]; return W+(to-W)*k[:, None]
def mend(W, J, q): return mend_now(W), None

# ---- 1c what is carved. Middle of his face: x = -.020 (the sculpt looks a little past the middle)
MID = -.020; u_ = lambda s, q: (MID+s*q[0], q[1], q[2])          # places on his face are given from its middle outward: (how far to the side, height, depth)
# a forelock of felted wool hangs out from under the disc and falls towards the nose: his grim look, now that no disc throws its shadow there. Outer end, bend, tip; how thick at the first two
LOCKS = [((.122, 1.182, .205), (.116, 1.157, .268), (.090, 1.129, .309), .021, .018), ((.118, 1.180, .255), (.084, 1.155, .306), (.050, 1.119, .341), .022, .020), ((.068, 1.176, .290), (.040, 1.143, .335), (.020, 1.098, .358), .022, .018)]; MIDDLE = ((.002, 1.172, .305), (-.004, 1.134, .345), (.004, 1.079, .366), .022, .018)
CLAWS = [((.622, .728, .262), (.627, .716, .303), (.629, .690, .338), .019, .014), ((.714, .722, .237), (.728, .690, .248), (.739, .652, .258), .017, .012), ((.757, .727, .147), (.767, .703, .157), (.775, .664, .170), .018, .013), ((.731, .707, .069), (.744, .684, .075), (.757, .646, .079), .015, .011),
    ((-.760, .735, .136), (-.765, .703, .140), (-.770, .662, .151), .018, .013), ((-.697, .722, .201), (-.706, .690, .208), (-.712, .647, .217), .017, .012), ((-.628, .731, .214), (-.636, .704, .235), (-.645, .664, .256), .017, .012)]          # middle of the finger's end, bend, tip; how thick at the first and at the second
BROKEN, OFF = np.array((.390, 1.253, -.021)), nz_((.70, .255, -.667))          # his left horn is broken off here, as his father's is, and has splintered
SPLINT = [((.010, .016), .046, .011), ((-.017, .006), .030, .010), ((.004, -.018), .021, .010), ((.019, -.006), .034, .009), ((-.008, .020), .018, .009)]          # its splinters: where on the break, how long, how thick at the root
def splinters(): e = nz_(np.cross(OFF, (0, 1, 0))); f = np.cross(e, OFF); return [(BROKEN+e*a+f*b-OFF*.012, BROKEN+e*a*1.15+f*b*1.15+OFF*l, r) for (a, b), l, r in SPLINT]
def to_line(p, a, b): a, b = np.array(a, float), np.array(b, float); d = b-a; t = np.clip(((p-a)@d)/(d@d), 0, 1); return np.linalg.norm(p-a-t[:, None]*d, axis=1), t          # how far each place is from a line, and where along it
def to_claw(p):
    """how far each place is from the middle of the nearest claw, and how far along it (0 where the nail begins, 1 at its bend, 2 at the tip)"""
    o, u = np.full(len(p), 9.), np.zeros(len(p))
    for a, b, e, *_ in CLAWS:
        for k, (x, y) in enumerate(((a, b), (b, e))): d, t = to_line(p, x, y); u = np.where(d < o, k+t, u); o = np.minimum(o, d)
    return o, u
def face_skin(p):
    """1 on the bare skin of his nose and mouth"""
    u = abs(p[:, 0]-MID); return step(p[:, 2]-.30-.9*np.clip(u-.045, 0, 1)-.30*np.clip(1.06-p[:, 1], 0, .1), -.012, .012)*step(p[:, 1], .935, .955)*step(p[:, 1], 1.17, 1.15)
def hard(p):
    """1 where he is not wool: the disc and its bark, the horns, his nose, the bark of his forearms, hands, feet"""
    a, b, x, r, _ = on_disc(p); u = abs(p[:, 0]); k = step(r, .165, .150)*step(x, -.085, -.065); k = np.maximum(k, step(p[:, 1], 1.215, 1.235)*step(u, .15, .18)); k = np.maximum(k, face_skin(p)); k = np.maximum(k, step(u, .43, .47)*step(p[:, 1], 1.0, .97)); return np.maximum(k, step(p[:, 1], .13, .10)).astype(F)
def spare(p, n):
    """what may stay thin: claws, the tips of the horns, the splinters"""
    d, u = to_claw(p); return np.maximum((d < .024)*step(u, .3, .8), (abs(p[:, 0]) > .37)*(p[:, 1] > 1.21)).astype(F)
TEARS = [((.196, 1.150), (.26, .966), .0125, .042), ((.229, 1.146), (.80, -.60), .010, .020)]          # where a tear ends, which way it opens, half its width there, how far away that is
def rim_at(t):
    """how far out the bark round the disc reaches at each angle: uneven, and in three places it has been knocked off in his many quarrels"""
    r = BARK+.0035*np.sin(3*t+1.)+.0025*np.sin(8*t+2.2)+.0015*np.sin(19*t); d = lambda c: abs((t-c+np.pi) % (2*np.pi)-np.pi)
    for c, wide, deep in ((-1.05, .17, .018), (.55, .11, .013), (2.45, .24, .017)): r = r-deep*step(d(c), wide, wide*.55)
    return r
def shape(s):
    # the disc: one flat sawn face; the bark round it closed again (the sculpt's stands out in teeth, like a cog or the cap of a bottle)
    G, p = s.box(DISC[0]-.17, DISC[0]+.17); a, b, x, r, t = on_disc(p.reshape(-1, 3)); c = s.cell; fill = np.clip((x+.052)/c+.5, 0, 1); inside = lambda d: np.clip(d/c+.5, 0, 1)
    wood = np.minimum(inside(WOOD+.004-r), inside(-x)); bark = np.minimum(inside(rim_at(t)-r), inside(-.0035-.10*np.maximum(r-WOOD, 0)-x)); keep_ = np.where((x > -.054) & (r > .100) & (r < .175), np.maximum(inside(rim_at(t)-r), 0), 1.); keep_ = np.where((r < .175) & (x > -.03), np.minimum(keep_, inside(-x)), keep_)
    v = np.minimum(G.reshape(-1), keep_); v = np.maximum(v, np.minimum(np.maximum(wood, bark), fill)); G[:] = v.reshape(G.shape)
    for x, a, b, e, r0, r1 in [(q, *l) for l in LOCKS for q in (1, -1)]+[(1, *MIDDLE)]: s.rod(u_(x, a), u_(x, b), r0, r1); s.rod(u_(x, b), u_(x, e), r1, .006)
    s.rod((.213, 1.295, .195), (.105, 1.268, .235), .046, .042); s.rod((-.243, 1.287, .172), (-.145, 1.268, .235), .046, .042)          # the roots of the horns, torn where the disc was pushed back
    G, p = s.box(BROKEN-.14, BROKEN+.14); d = p-BROKEN; G *= np.where(np.linalg.norm(d, axis=-1) < .135, np.clip(-(d@OFF)/s.cell+.5, 0, 1), 1)
    for a, b, r in splinters(): s.rod(a, b, r, .0035)
    for a, b, e, r0, r1 in CLAWS: s.rod(a, b, r0, r1); s.rod(b, e, r1, .0045)
    G, p = s.box((.16, 1.09, .02), (.27, 1.24, .20))          # his left ear is torn: a deep notch from above, a small bite out of its tip
    for (cx, cy), (dx, dy), half, long in TEARS: a = (p[..., 0]-cx)*dy-(p[..., 1]-cy)*dx; t = ((p[..., 0]-cx)*dx+(p[..., 1]-cy)*dy)/long; G *= np.clip(np.where(t > 0, (abs(a)-half*np.clip(t, 0, 1.6))/s.cell+.5, 1), 0, 1)

def rods(): return [(u_(x, a), u_(x, b), u_(x, e), r0, r1) for a, b, e, r0, r1 in LOCKS for x in (1, -1)]+[(u_(1, MIDDLE[0]), u_(1, MIDDLE[1]), u_(1, MIDDLE[2]), *MIDDLE[3:])]
def to_lock(p):
    """the forelock: how far each place is from the middle of the nearest lock, measured in its thickness; how far along that lock (0 root, 2 tip); at which angle round it; which one it is"""
    o, u, w, m = np.full(len(p), 9., F), np.zeros(len(p), F), np.zeros(len(p), F), np.zeros(len(p), int)
    for i, (a, b, e, r0, r1) in enumerate(rods()):
        for k, (x, y, ra, rb) in enumerate(((a, b, r0, r1), (b, e, r1, .006))):
            d, t = to_line(p, x, y); d = d/(ra+(rb-ra)*t); g = d < o; ax = nz_(np.subtract(y, x)); s1 = nz_(np.cross(ax, (0, 0, 1))); s2 = np.cross(ax, s1); v = p-np.array(x, float); w = np.where(g, np.arctan2(v@s2, v@s1), w); u = np.where(g, k+t, u); m = np.where(g, i, m); o = np.minimum(o, d)
    return o, u, w, m
HORN = [((.100, 1.275, .235), (.214, 1.297, .175), (.257, 1.302, .127), (.297, 1.279, .087), (.333, 1.252, .044), (.382, 1.250, -.014), (.426, 1.273, -.051)), ((-.140, 1.275, .235), (-.249, 1.286, .156), (-.293, 1.297, .114), (-.331, 1.278, .070), (-.366, 1.249, .004), (-.412, 1.248, -.040), (-.453, 1.274, -.076), (-.484, 1.307, -.099))]          # the middle lines of both horns
def to_horn(p):
    """how far each place is from the middle of the nearer horn, how far along it from its root (metres), at which angle round it, which horn"""
    o, u, w, m = np.full(len(p), 9., F), np.zeros(len(p), F), np.zeros(len(p), F), np.zeros(len(p), int)
    for i, row in enumerate(HORN):
        s = 0.
        for x, y in zip(row, row[1:]): d, t = to_line(p, x, y); l = np.linalg.norm(np.subtract(y, x)); g = d < o; ax = nz_(np.subtract(y, x)); s1 = nz_(np.cross(ax, (0, 1, 0))); s2 = np.cross(ax, s1); v = p-np.array(x, float); w = np.where(g, np.arctan2(v@s2, v@s1), w); u = np.where(g, s+t*l, u); m = np.where(g, i, m); o = np.minimum(o, d); s += l
    return o, u, w, m
def bare(p, n):
    """1 where the raw sculpt has nothing to say about the relief, because this place was carved here: the forelock, the claws, the break of the horn, the mark in his right horn that looked like a small sleeping face"""
    k = step(to_lock(p)[0], 1.7, 1.25); d, u = to_claw(p); k = np.maximum(k, step(d, .026, .018)*step(u, .4, .9)); b = p-BROKEN; k = np.maximum(k, step(abs(b@OFF), .014, .008)*step(np.linalg.norm(b, axis=1), .060, .045)); k = np.maximum(k, step(b@OFF, .002, .006)*step(np.linalg.norm(b, axis=1), .080, .070)); h, s, _, i = to_horn(p); k = np.maximum(k, .8*step(h, .085, .070)*step(s, .03, .06)*(p[:, 1] > 1.2)); _, _, x, r, _ = on_disc(p); return np.maximum(k, .45*step(r, WOOD-.002, WOOD+.004)*step(r, .150, .140)*step(x, -.075, -.060)).astype(F)
def room(p, n):
    """how much of the picture each place gets"""
    f = np.linalg.norm((p-np.array([MID, 1.08, .31]))/np.array([.155, .135, .12]), axis=1); _, _, x, r, _ = on_disc(p); k = 1+.75*step(f, 1.25, .85); k = np.maximum(k, 1+.45*step(r, .150, .135)*step(x, -.03, -.015)); k = np.maximum(k, 1+.35*step(to_claw(p)[0], .06, .04)); k = k*(1-.45*step(-n[:, 1], .6, .85)*step(p[:, 1], .05, .03)); return (k*(1-.28*step(-n[:, 2], .1, .6)*step(p[:, 1], 1.25, 1.15))*(1-.25*step(p[:, 1], .45, .30)*step(p[:, 1], .10, .16))).astype(F)
def mantle(p):
    """1 on shoulders, nape and the back of his head, where the moss lies: what stands against the sky keeps its rags"""
    return (step(p[:, 1], .84, .93)*(1-step(np.linalg.norm((p-np.array([MID, 1.05, .30]))/np.array([.19, .17, .18]), axis=1), 1.15, .9))).astype(F)
def matter(p, n):
    """how much a turn of the surface counts while he is cut down: the face, the disc and the claws more, the wool of belly and back less"""
    f = np.linalg.norm((p-np.array([MID, 1.10, .30]))/np.array([.17, .16, .14]), axis=1); return (.72+.5*step(f, 1.2, .8)+.40*hard(p)+.36*mantle(p)*(1-hard(p))).astype(F)

# ---- 2 which part is what (numbers), and the colours. Leave both out for the first round: `lifted` shows the sculpt's own paint without its painted light, its middle lifted out of the dark.
# Then stay near the sculpt: its light and dark are what somebody liked. tools/beast/kit.sh py lost says what got lost: the face must stand out (6 L or more), no part may drift more than 8 L without a reason
EYES = [(MID+.090, 1.108, .294), (MID-.095, 1.108, .296)]
RINGS = ((.041, .0036), (.085, .0038))          # the two rings burnt into the wood, as on his father's brow: how far from the middle, half as wide, metres
CHECKS = ((.92, .020, .108, .0016), (2.75, .058, .118, .0012), (-2.05, .070, .118, .0013), (-.62, .094, .118, .0011))          # the wood has split while it dried: at which angle, from where to where, half as wide
SCARS = (((-.030, 1.072), (.026, 1.040), .0026), ((-.010, 1.032), (.034, 1.018), .0018))          # old scars across the bridge of his nose: from, to (from its middle to the side, height), half as wide
DENTS = ((-.052, .034, .013), (.030, -.060, .015), (.062, .030, .010), (-.030, -.078, .010))          # what his butting has left on it
def parts(q):
    """0 wool, 1 moss, 2 horn, 3 the sawn wood, 4 the bark round it, 5 the bark of his forearms, 6 nose and mouth, 7 the skin of hands and feet, 8 claws, 9 inside his ears"""
    p = q.at-q.rise[:, None]*q.N; x, y, z = p.T; ch, hu = chroma(q.R), hue(q.R); hu = np.where(hu > 300, hu-360, hu); hand, foot = q.who('hand_l', 'hand_r', 'lowerarm_l', 'lowerarm_r'), q.who('foot_l', 'foot_r', 'calf_l', 'calf_r')
    a, b, d, r, t = on_disc(p); lk, lu, lw, li = to_lock(p); cl, cu = to_claw(p); hd, hs, hw, hi = to_horn(p); thick = .072-.070*np.clip(hs/.46, 0, 1)**1.3
    m = dict(p=p, at_disc=(a, b, d, r, t), at_lock=(lk, lu, lw, li), at_claw=(cl, cu), at_horn=(hd, hs, hw, hi))
    m['wood'] = step(r, WOOD+.0025, WOOD-.0010)*step(d, -.016, -.010); locks = step(lk, 1.45, 1.20)*step(d, .010, .002); m['locks'] = locks*(1-m['wood'])
    m['rim'] = step(r, .150, .143)*step(d, -.070, -.060)*(1-m['wood'])*(1-m['locks']*step(lu, .25, .5)); m['locks'] = m['locks']*(1-m['rim'])
    m['horn'] = step(hd-thick, .014, .004)*step(hs, .018, .040)*step(y, 1.195, 1.215)*(1-m['wood'])*(1-m['rim'])*(1-m['locks']); m['nose'] = face_skin(p)*(1-m['rim'])*(1-m['locks'])*(1-m['wood'])
    solid = np.maximum.reduce([m['wood'], m['rim'], m['horn'], m['nose'], m['locks']]); m['moss'] = q.soft(step(hu, 68, 80)*step(ch, .016, .026)*(y > .55), 1.6)*(1-solid)*(1-hand)*(1-step(np.linalg.norm((p-np.array([MID, 1.06, .30]))/np.array([.20, .16, .16]), axis=1), 1.15, .9)); m['moss'] = step(m['moss'], .25, .75)
    m['claw'] = step(cl, .024, .017)*step(cu, .62, .72)*hand; up = q.n@np.array([0, .5, .86], F); m['arm'] = step(abs(x), .445, .475)*q.soft(step(up, -.10, .15), 2.)*hand*(1-m['claw'])*(1-m['moss']); m['hand'] = np.maximum(step(abs(x), .585, .615)*q.soft(step(ch, .043, .053)+step(cl, .035, .025)*step(cu, .0, .15), 1.5).clip(0, 1), step(abs(x), .66, .69))*hand*(1-m['claw']); m['arm'] = m['arm']*(1-m['hand'])
    m['foot'] = foot*step(y, .150, .115); m['nail'] = m['foot']*q.soft(step(z, .100, .122)*step(ch, .034, .024)*step(y, .010, .02)*step(q.n[:, 1], -.35, -.1), 1.5)
    m['ear'] = q.who('ear_r')*step(q.n@nz_((-.25, -.1, 1.)).astype(F), .25, .5)*step(q.fine, .75, .55)+q.who('ear_l')*0; q.m = m; g = np.zeros(len(x), int)
    for k, i in (('moss', 1), ('arm', 5), ('hand', 7), ('foot', 7), ('horn', 2), ('rim', 4), ('wood', 3), ('nose', 6), ('claw', 8), ('nail', 8), ('ear', 9)): g[m[k] > .5] = i
    return g
def dye(q):
    """a tough little animal out of the same wood as his father: felted wool, brown and matted, dark between its mats; moss on his shoulders; grey, dry wood on his brow, and under it two small eyes that mean it"""
    tone = lambda v: (np.asarray(v, F)+16)/116; col = lambda h: lab(hexa(h)); n = len(q.at); m = q.m; p = m['p']; x, y, z = p.T; own = np.zeros(n, F); q.lift = np.zeros(n, F)
    a, b, d, r, t = m['at_disc']; lk, lu, lw, li = m['at_lock']; cl, cu = m['at_claw']; hd, hs, hw, hi = m['at_horn']
    bend = q.crease(); line = np.clip(-q.soft(bend, .7)/75, 0, 1); edge = np.clip(q.soft(bend, 1.2)/70, 0, 1)*(1-line); deep = np.clip(1-q.soft(q.fine, 1.), 0, 1); L0 = q.A[:, 0]; tuft = L0-q.soft(L0, .022/q.dot); mass = q.soft(L0, .006/q.dot)-q.soft(L0, .045/q.dot); fine_ = L0-q.soft(L0, .009/q.dot); un = lambda s, k, fine=None, many=14: clouds(p, s, k) if fine is None else clouds(p*s, fine, k, many)
    flat = lambda h: np.repeat(col(h)[None], n, 0).astype(F)
    def lay(h, dark, light, D, k=1.):          # a colour, its shadow and its light: D from -1 (dark) to 1 (light)
        A = flat(h); D = D[:, None]*k; return np.where(D < 0, A+(col(dark)-A)*np.minimum(-D, 1), A+(col(light)-A)*np.minimum(D, 1)).astype(F)
    # wool: the mats keep the light and dark the sculptor gave them, and between them it is dark. His face is darkest, so the eyes stand in it; the belly is the lightest wool, towards the ground he is dirty
    near_eye = np.max([step(np.linalg.norm((p-np.array(e, F))/np.array([.034, .024, .05], F), axis=1), 1.5, 1.) for e in EYES], 0); tuft = tuft*(1-near_eye); mass = mass*(1-near_eye); long_ = un(np.array([1, .13, 1], F), 41, .0052, 44)+.6*un(np.array([1, .10, 1], F), 42, .011, 30)          # its strands hang down
    rag = np.clip(np.clip(deep, 0, .6)+.7*line+.35*edge, 0, 1); rag = step(q.soft(rag, .030/q.dot), .10, .24); if_ = lambda v, k: np.sign(v)*np.maximum(abs(v)-k, 0)          # where the wool lies in mats (1) and where it only hangs in strands (0: arms, legs): there the blotches of the sculpt's paint go
    up1 = q.soft(q.rise, .0025/q.dot); high_ = up1-q.soft(q.rise, .022/q.dot); high_ = np.clip(high_/.0030, -1.2, 1)*(1-near_eye)
    mats = np.clip(if_(mass, .012)/.085, -1.1, 1)*(.14+.30*rag)+np.clip((tuft-mass)/.085, -1, 1)*(.22-.02*rag)+.46*high_+.26*edge-1.10*line-.90*np.clip(deep-.10, 0, .6)+(.17-.05*rag)*long_; A = lay('#45352a', '#110b08', '#836e58', np.clip(mats+.10*un(.13, 4)+.06*un(.045, 5), -1, 1))
    q.lift += .0008*long_*(1-m['wood'])*(1-m['rim'])*(1-m['horn'])*(1-m['nose'])*(1-m['locks'])*(1-m['arm'])*(1-m['hand'])*(1-m['foot'])*(1-.7*m['moss']); mask = step(np.linalg.norm((p-np.array([MID, 1.12, .24], F))/np.array([.19, .11, .16], F), axis=1), 1.2, .75); A[:, 0] *= 1-.36*mask; A[:, 1:] *= (1-.30*mask)[:, None]; A[:, 0] *= 1-.10*step(z, .02, -.12)*step(y, .95, .8); A[:, 0] *= .66+.34*step(y, .06, .42); A[:, 0] += .022*step(np.linalg.norm((p-np.array([0, .60, .30], F))/np.array([.24, .24, .2], F), axis=1), 1.2, .5)
    # moss on shoulders, nape and back: old, more olive than green, brown where it is thin
    M = lay('#41462e', '#11130b', '#6d7351', np.clip(np.clip(tuft/.095, -1.2, 1)*.55+.38*high_+.36*edge-1.05*line-.95*np.clip(deep-.12, 0, .6)+.18*un(.11, 6)+.12*long_, -1, 1)); brown = step(z, .02, -.16)*.45+.25*step(un(.16, 8), .2, 1.2); M = mix(M, lay('#40382a', '#130f0a', '#73684f', np.clip(np.clip(tuft/.085, -1.2, 1)*.6+.38*high_+.36*edge-1.05*line+.12*long_, -1, 1)), np.clip(brown, 0, .8)); A = mix(A, M, m['moss'])
    # the forelock: felted strands, dark where they come out from under the wood, worn lighter at their tips
    s = np.sin(lw*4+li*1.9+lu*1.4+.8*un(.03, 11)); s2 = np.sin(lw*13+li*4.1-lu*2.+1.6*un(.02, 12)); st = .42*s+.42*s2; st = st-1.1*step(abs(np.sin(lw*6.5+li*2.05-lu*1.+.8*un(.02, 12))), .22, .05); K = lay('#3f3024', '#0f0a07', '#8a735b', np.clip(st*.85-.45*step(lu, .7, .1)+.40*step(lu, .9, 1.8)+.10, -1, 1)); A = mix(A, K, m['locks']); q.lift += m['locks']*(.0009*s+.0008*s2)
    # horn: dark at the root, paler to the tip, ridge behind ridge. The marks of the sculpt go: one of them looked like a small sleeping face
    ph = hs/.025+.38*np.sin(hs*31+hi*2)+.14*np.sin(hw*2+hi)+.16*un(.05, 13); f = ph-np.floor(ph); groove = np.maximum(step(f, .11, .03), step(f, .94, .99))*(.72+.28*step(un(.030, 17)+.5*np.sin(np.floor(ph)*2.4), -.5, .5)); along_ = step(abs(np.sin(hw*2.5+.5*un(.06, 18)+hi)), .09, .03)*step(un(.04, 19), .0, .5); far_ = step(hs, .03, .44); H = lay('#625040', '#170f09', '#ad9775', np.clip(-.42+.92*far_+.20*np.sin(np.pi*f)**.7-.80*groove*(1-.35*far_)-.55*along_+.13*un(.045, 14)+.04*un(.012, 15)+.4*np.clip(fine_, -.05, .02), -1, 1)); A = mix(A, H, m['horn']); q.lift += m['horn']*((1-.6*far_)*(.0020*np.sin(np.pi*f)**.6-.0010)-.0012*along_)
    e = p-BROKEN; torn = m['horn']*step(abs(e@OFF.astype(F)), .012, .006)*step(np.linalg.norm(e, axis=1), .050, .040)+m['horn']*step(e@OFF.astype(F), .003, .008)*step(np.linalg.norm(e, axis=1), .085, .075); fib = np.sin(np.arctan2(e@f_(0), e@f_(1))*7+9*np.linalg.norm(e, axis=1)/.03); A = mix(A, lay('#8a7961', '#33271c', '#b7a68a', np.clip(.1+.45*fib+.2*un(.01, 16), -1, 1)), np.clip(torn, 0, 1))
    # the sawn face of the disc, by rule: grey, dry wood, darker outward; many fine rings, two that were burnt in, the splits of drying, the dents of his butting
    wob = r*(1+.030*np.sin(2*t+.6)+.022*np.sin(3*t+2.1)+.010*np.sin(7*t))+.0012*un(.03, 21); g = wob/.0088+.35*np.sin(wob*260); g = abs(g-np.round(g)); hair = step(g, .17, .06); D = -.26*step(r, .045, .112)-.60*hair*(.62+.38*un(.05, 22).clip(-1, 1))+.15*un(.045, 23)+.07*np.sin(t*37+6*un(.02, 24))+.9*np.clip(fine_, -.08, .03); S = lay('#746955', '#211a12', '#9a8f78', np.clip(D, -1, 1)); lift = -.0005*hair
    for c0, r0, r1, half in CHECKS: q_ = t-c0-.10*np.sin(r*70+c0*5); q_ = abs((q_+np.pi) % (2*np.pi)-np.pi)*r; w = half*np.clip((r-r0)/(r1-r0), 0, 1)**.5*step(r, r0, r0+.01)+1e-6; k = step(q_, w*1.5, w*.6)*(r > r0)*(r < r1+.006); S = mix(S, flat('#15100c'), k*.92); lift = lift-.0022*q.soft(k, .6)
    for u0, v0, w in DENTS: k = step(np.hypot(a-u0, b-v0), w, w*.35); S[:, 0] *= 1-.13*k; lift = lift-.0020*k
    K_ = np.full((q.px, q.px, 3), np.nan, F); K_[q.have] = p; K_ = np.linalg.norm(K_[:, 1:]-K_[:, :-1], axis=2)[q.have[:, 1:] & q.have[:, :-1]]; o_ = np.zeros((q.px, q.px), bool); o_[q.have] = (q.afar > .5) & (m['wood'] > .5); o_ = (o_[:, 1:] & o_[:, :-1])[q.have[:, 1:] & q.have[:, :-1]]; coarse = float(np.nanmedian(K_[o_])) if o_.sum() > 9 else .004; say(f'the far version of the disc: a point of its field is {coarse*1000:.1f} mm wide')
    rings = np.zeros(n, F); near_ = (q.afar < .5) & (m['wood'] > .5); S = mix(S, np.repeat(S[near_].mean(0)[None], n, 0), .85*q.afar)          # the far version's field is too coarse for the hairlines: it wears the mean of the near one, and over it only the rings that were burnt in
    for c0, half in RINGS:
        wide = np.where(q.afar > .5, np.maximum(half, coarse*.9), half); k = step(abs(wob-c0), wide*1.35, wide*.75)*np.where(q.afar > .5, np.clip(1.9*half/wide, 0, 1), 1); burnt = step(abs(wob-c0), wide*2.6, wide*1.1)*(1-k)*np.where(q.afar > .5, .5, 1); S = mix(S, flat('#3b2a1e'), burnt*.60); S = mix(S, flat('#26130a'), k); rings = np.maximum(rings, k); lift = lift-.0016*k
    # what his deed lights (the reach of his lamp is negative: js/actors.js): the whole face of the disc, the middle first (own light .58), its edge last (.24). What is painted dark there, rings and splits, becomes the light, the wood between them only glows; at rest one sees nothing but the paint and a trace of ember in the rings
    own = np.maximum(own, (m['wood'] > .5)*(.58-.34*np.clip(r/(WOOD-.006), 0, 1))).astype(F)
    A = mix(A, S, m['wood']); q.lift += m['wood']*lift
    # the bark round it: grooved, chipped, a little moss on top
    gr = np.sin(t*23+2.2*np.sin(t*5+1)+.7*un(.02, 25)); gr2 = np.sin(t*51+1.1*un(.012, 26)); B = lay('#453a31', '#130e0a', '#84796c', np.clip(.52*gr+.24*gr2-.12+.35*step(r, WOOD-.004, WOOD+.003)*step(d, -.012, -.002)-.5*step(d, -.022, -.05), -1, 1)); green = step(un(.045, 27)+.9*step(b, .02, .09), .55, 1.2)*.75; B = mix(B, lay('#414631', '#15190f', '#747b58', np.clip(.5*gr2+.3*gr, -1, 1)), green); A = mix(A, B, m['rim']); q.lift += m['rim']*(.0018*gr+.0009*gr2)
    # nose and mouth: bare, leathery, the bridge palest; nostrils and lips stay dark as they are
    N_ = col('#574738')+(q.A-np.median(q.A[m['nose'] > .5], 0))*np.array([1.0, .5, .5], F)*(1-near_eye)[:, None]; u = abs(x-MID); N_[:, 0] += .045*step(u, .038, .010)*step(y, 1.0, 1.04)-.085*step(u, .042, .075)*step(y, 1.0, 1.03)+.018*un(.022, 31)+.014*un(.007, 32); N_[:, 0] *= 1-.45*line; A = mix(A, N_.astype(F), m['nose'])
    for (x0, y0), (x1, y1), half in SCARS: g_, ut = to_line(np.c_[x-MID, y, 0*x], (x0, y0, 0), (x1, y1, 0)); w = half*(np.sin(np.pi*np.clip(ut, .02, .98))**.5); k = step(g_+.0012*un(.012, 35), w*1.2, w*.5)*m['nose']*step(z, .33, .345); A = mix(A, flat('#7d6656'), k*.8); A[:, 0] *= 1-.20*step(g_, w*2.8, w*1.3)*(1-k)*m['nose']; q.lift += .0012*k-.0006*step(g_, w*2.8, w*1.3)*m['nose']
    # forearms of bark, hands and feet of leather, claws of horn: dark where they grow out of the finger, worn pale at the tip
    C = lay('#54463a', '#19120d', '#8c7a67', np.clip(np.clip(tuft/.12, -1.2, 1)*.70+.40*edge-1.0*line-.6*np.clip(deep-.12, 0, .6)+.16*un(np.array([1, .3, 1], F), 45, .012, 24), -1, 1)); A = mix(A, C, m['arm']); T_ = lay('#4a3b2e', '#120c08', '#87735e', np.clip(np.clip(tuft/.16, -1, 1)*.55+.35*edge-.8*line-.5*np.clip(deep-.15, 0, .6)+.10*un(.03, 33), -1, 1)); A = mix(A, T_, np.maximum(m['hand'], m['foot'])); dirt = m['foot']*step(y, .07, .0); A[:, 0] *= 1-.30*dirt
    V = lay('#6b6457', '#15110d', '#b5ad9b', np.clip(-1.+1.35*step(cu, .64, .98)+.55*step(cu, 1., 1.9)+.12*un(np.array([1, .2, 1], F), 34, .005, 30), -1, 1)); A = mix(A, V, m['claw']); W_ = lay('#655e51', '#15110d', '#a69e8c', np.clip(-.5+1.2*step(z, .10, .165)+np.clip(tuft/.15, -1, 1)*.3-.8*line, -1, 1)); A = mix(A, W_, m['nail']); E_ = lay('#48331f', '#140c07', '#6e543f', np.clip(.4-2.2*np.clip(deep-.15, 0, .6), -1, 1)); A = mix(A, E_, m['ear'].clip(0, 1))
    q.rough = ((.065+.025*m['nose'])*(1-m['claw'])*(1-m['nail'])*(1-.35*m['wood'])*(1-.45*m['horn'])*(1-line)).astype(F)
    # the nose is damp, the horns worn smooth, everything else dry
    tip = m['nose']*step(np.linalg.norm((p-np.array([MID, 1.0, .40], F))/np.array([.07, .045, .05], F), axis=1), 1.25, .7); shine = (.030+.10*m['horn']*(1-groove)+.17*m['claw']+.12*m['nail']+.13*tip+.03*m['nose']+.03*m['hand']).astype(F)
    for i, e in enumerate(EYES):          # narrow, under a lid that falls towards the nose, with the lying slit of every ram; far off there is only the light of them
        o_, up_, w = ((p-np.array(e, F))*[1 if i == 0 else -1, 1, 1]).T; big = 1+.22*q.afar; u, v, w = (o_*.848+up_*.530)/.0230/big, (up_*.848-o_*.530)/.0142/big, w/.050; lid = .42+.10*u-v; ds = np.sqrt(u*u+v*v+w*w); k = step(ds, 1.10, .92)*step(lid, .0, .20)*(1-m['rim'])*(1-m['wood']); slit = step(np.hypot((u+.06)/.40, (v+.20)/.17), 1.15, .75)*(1-q.afar); own = np.maximum(own, k*(.80+.06*(1-q.afar))*(1-slit)); f = flat('#a6b2c4'); f[:, 0] *= np.maximum((.34+.66*step(v, .50, -.40))*(.70+.30*step(ds, 1.0, .55)), .9*q.afar);          # the lid throws its shadow into the eye: above it is only ember, below it burns
        A = mix(A, mix(f, flat('#0d0906'), slit), k)
        s = step(ds, 2.6, 1.05)*(1-k)*(1-m['locks']*.6); A[:, 0] *= 1-.55*s; rim_ = step(ds, 1.45, 1.20)*(1-k)*(1-m['locks']); A = mix(A, flat('#120b07'), rim_*.8); shine = np.where((rim_ > .3) & (own < .02), .03, shine).astype(F); q.rough = q.rough*(1-rim_)*(1-k)
    return A.astype(F), shine, own.astype(F)
f_ = lambda i: (lambda e: (e, np.cross(e, OFF))[i].astype(F))(nz_(np.cross(OFF, (0, 1, 0))))          # two directions in the plane of the break

between = lambda b, k=.45: tuple(round(u+(v-u)*k, 3) for u, v in zip(J[b], ENDS[b]))          # a place between a joint and the end of its bone
T[NAME] = dict(no=NO, raw=RAW, high=h, mend=mend, mend_now=mend_now, shape=shape, spare=spare, extra=dict(ball_l=('ear_l', 'Head'), ball_r=('ear_r', 'Head')), own=own, calm=[(lambda p, n: (1-hard(p))*(1-mantle(p)), 3), (lambda p, n: (1-hard(p))*mantle(p), 1)], bare=bare, room=room, matter=matter, tris=(9000, 3400, 1100), px=1024, J=J, ends=ENDS, lines=LINES, wide=WIDE, soft=SOFT,
    parts=parts, paint=dye, relief=.42, hollow=1.5, grain=.0013, clean=.15, even=.8, quiet=[(.11, .35)], range=(.165, .75),
    face=(MID, 1.12, .20, .25),                            # what `face` shows: x, y, z, half the width
    big=[((MID, 1.09, .30), .17, 1.7), ((MID, 1.26, .27), .19, 1.25), ((.71, .71, .18), .16, 2.0), ((.23, .05, .10), .15, 1.6)],          # (middle, radius, how much larger he is held there while he is cut down): triangles for the face, the hands (or they become mittens) and the feet; the left one counts for both
    meta=dict(eye=1.107, weapon='ram', wild='rl_', solid=1, lamp=[MID, 1.33, .42, -.85, 5]))          # weapon: a word nobody else has; wild: the first letters of his motions
