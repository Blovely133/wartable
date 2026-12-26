"""The dusk side's lane catapult: black iron wheels with spikes, an old horned skull lashed on in front, an arm of bone with an iron bowl. From the sculpt gen/siege_dusk/body.glb, which is one single skin: taken apart here along its shapes, straightened, given clean wheels and a clean bowl on the lathe, a ball joint in the neck and an arm that can break.
    python tools/art/figures/siege_dusk.py                everything (about two minutes the first time, seconds for new paint or new motions)
    QUICK=1 ...                                           a rough picture for a first look"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import *
import siege as W                                     # what both catapults share: skeleton, motions, stone

# the sculpt measures .98 from end to end; one of its measures is K metres here. The middle between its axles becomes 0, the ground lies under its tyres (the spikes dig in)
K, R0, Y0, Z0 = 2.31, .1457, -.2156, .0930
WR, WX, WZ = R0*K, .2480*K, .2380*K                   # radius of the wheels, their middle to the side, to the front and to the back
at = lambda x, y, z: np.array([x*K, (y-Y0)*K+WR, (z-Z0)*K])
NECK = np.array([0, -.0225, .120])                    # the middle of the lashing: here the arm turns, and the skull nods
D = unit(np.array([0, .552, -.834])); UP = np.array([0, -D[2], D[1]]); PIV = np.array([0, .066, -.1065])          # which way the hewn end of the arm points, what is above it, and where it comes out of its iron band: there it breaks
C = np.array([.0019, .3655, -.3412]); CN = unit(np.array([.0367, .9987, .0366]))          # the bowl: middle of its rim, and which way it opens. It leans a little to one side; here it is set level
HOLLOW, HULL = .0198, .15386                          # its outside is nearly a ball: middle above the rim, radius
WHEELS = dict(fl=(.2492, -.2158, .3308), bl=(.2473, -.2157, -.1451))
low_ = lambda z: np.interp(z, (-.06, .05, .14, .18, .24, .27, .33, .3625, .3645), (-.05, -.094, -.095, -.106, -.111, -.117, -.118, -.1225, -.3))          # between the bones and the iron under them there is air everywhere: here
def neck(z): return np.interp(z, (-.06, -.055, -.04, -.02, 0, .02, .04, .05, .06, .08, .10, .12, .14, .16), (.0350, .0313, .0232, .0123, .0015, -.0085, -.0165, -.0195, -.0225, -.0225, -.0225, -.0225, -.0225, -.0225)), np.interp(z, (-.055, -.04, -.02, 0, .02, .04, .06, .08, .10, .12, .14, .16), (.0345, .0360, .0385, .0405, .0430, .0450, .0470, .0492, .0520, .0538, .0567, .064))
def block(P): x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; return np.maximum(np.maximum(x-.0548, y-np.interp(z, (0, .04, .16, .36), (-.112, -.1092, -.1168, -.1292))), np.interp(z, (0, .088, .30), (-.2002, -.2142, -.1872))-y)          # how far outside the iron beam in the middle

def cut():
    m = dense('siege_dusk/body.glb')
    def wheels(P): x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; r = np.minimum(np.hypot(y+.2156, z-.3310), np.hypot(y+.2156, z+.1452)); return np.where(r > .1635, 1, .1935-x)          # above 0: not a wheel
    def bone(P): z = P[:, 2]; c, r = neck(z); return np.where((P[:, 1] < low_(z)) | ((np.abs(P[:, 0]) > .11) & (P[:, 1] < -.145)), -1, np.maximum(np.maximum(r*1.045-np.hypot(P[:, 0], P[:, 1]-c), -.052-z), z-.1455))
    def rope(P): x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; return np.where((y > low_(z)) & (z < .2), 1, np.where((z > .055) & (z < .14) & (x < .108), block(P)-.0012, -1))
    def bowl(P): q = P-C-HOLLOW*CN; h = q@CN; d = np.linalg.norm(q, axis=1); r = np.sqrt(np.maximum(d**2-h**2, 0)); return np.where(d > .165, -1, np.where(r < .078, HULL+.0012-d, 1))
    out = {}; w = m.cut(-wheels(m.P)); f = m.cut(wheels(m.P)); del m
    for n, (x, y, z) in WHEELS.items():
        near = (w.P[:, 0] > 0) & (np.hypot(w.P[:, 1]-y, w.P[:, 2]-z) < .165); q = w.take(near[w.F].all(1)).crumbs(); t = q.P-(x, y, z); r = np.hypot(t[:, 1], t[:, 2]); N = q.normals(); k = (r < .1490) & (r > .135) & (np.abs(t[:, 0]) < .042) & ((N[:, 1]*t[:, 1]+N[:, 2]*t[:, 2])/np.maximum(r, 1e-9) > .985); d, c, R = tyre(q.P[k], np.array([x, y, z])); T = between(d, (1, 0, 0)); out['w'+n] = q.move(T, -T@c).move(k=WR/R); say('wheel', n, 'middle', c.round(4), 'leans', round(math.degrees(math.acos(min(d[0], 1))), 2), 'degrees, radius', round(R, 4))
    del w; b = f.cut(bone(f.P)).crumbs(); say('rings of the bones'); rings(b); b.plug(3); f = f.cut(-bone(f.P)).crumbs(120); r = f.cut(rope(f.P)).crumbs(120); f = f.cut(-rope(f.P)).crumbs(120); r = r.cut(np.maximum(r.P[:, 1]-(.0635-.29*r.P[:, 2]-.0088), r.P[:, 2]-.070)).crumbs(120);          # (between the upper rope and the bone the sculpt has a thin web)
    s = b.cut(b.P[:, 2]-.124).crumbs(); a = b.cut(.120-b.P[:, 2]).crumbs(); del b; o = a.cut(bowl(a.P)).crumbs(); a = a.cut(-bowl(a.P)).crumbs()
    R = between(CN, (1, 0, 0)); out['bowl'] = o.move(R, -R@C, 1).move(k=K); out['arm'], out['arm2'] = split(a); s, out['frame'], out['ropes'] = mend(s, f, r); x = np.abs(s.P[:, 0])/K; out['horns'], out['skull'] = s.cut(x-.1478).crumbs(), s.cut(.1492-x).crumbs(); return out
def tyre(P, c):
    """the axle of a wheel from the points of its tyre that lie between the spikes"""
    from scipy.optimize import least_squares
    d = np.array([1., 0, 0])
    for _ in range(4): a, b = across(d); q = P-c; h = q@d; u, v = q@a, q@b; f = least_squares(lambda t: np.hypot(u-t[0]-t[3]*h, v-t[1]-t[4]*h)-t[2], [0, 0, R0, 0, 0], loss='soft_l1', f_scale=.0008).x; c = c+f[0]*a+f[1]*b; d = unit(d+f[3]*a+f[4]*b)
    return d, c, float(f[2])
def dome(m, lid, which, c, way, inner=4):
    """a ball joint: half a ball round c on an open ring that lies in a plane through c, bulging to `way`"""
    for r in m.rims():
        if not which(m.P[r]): continue
        p = m.P[r]; way = unit(np.asarray(way, float)); q = p-c; q = q-np.outer(q@way, way); R = np.linalg.norm(q, axis=1).mean(); n = len(r); P, F, prev, o = [m.P], [m.F], r, len(m.P)
        for k in range(1, inner+1): t = k/(inner+1)*math.pi/2; P.append(c+q*math.cos(t)+way*R*math.sin(t)); cur = o+np.arange(n); a, b, x, y = prev, np.roll(prev, -1), cur, np.roll(cur, -1); F += [np.stack([b, a, x], 1), np.stack([b, x, y], 1)]; prev = cur; o += n
        P.append((c+way*R)[None]); F.append(np.stack([np.roll(prev, -1), prev, np.full(n, o)], 1)); k = sum(map(len, F[1:])); m.P, m.F = np.concatenate(P), np.concatenate(F); m.C = np.concatenate([m.C, np.zeros((k, 3, 2), F32)]); m.lid = np.concatenate([m.lid, np.full(k, lid, np.int16)])
def split(a):
    """the arm: a ball joint in the lashing, its neck runs on into the bowl, and behind the iron band it is two pieces, stuck into each other with splinters"""
    q = lambda P: (P-PIV)@D; say('rings of the arm'); rings(a); few = lambda p: len(p) < 60; a.plug(3, few); dome(a, 5, lambda p: abs(p[:, 2].mean()-.120) < .001 and len(p) > 60, NECK, (0, 0, 1)); a.skirt(lambda p: unit(C-p)*.012, 6, lambda p: p[:, 2].mean() < -.25); lo, hi = a.cut(.006-q(a.P)), a.cut(q(a.P)-.006); mid = lambda p: p.mean(0)
    def splinters(way, long): return lambda p: way*(.005+long*noise((p-mid(p))/.0115, 3 if way@D > 0 else 8)**1.6)[:, None]-(p-mid(p))*(.22+.10*noise((p-mid(p))/.02, 5))[:, None]
    here = lambda p: np.ptp(q(p)) < .002 and abs(q(p).mean()-.006) < .003; lo.skirt(splinters(D, .050), 4, here); lo.close(4, lambda p: len(p) > 60 and q(p).mean() > .009, -.028, 2); hi.skirt(splinters(-D, .045), 4, here); hi.close(4, lambda p: len(p) > 60 and q(p).mean() < .003, -.026, 2); say('open rings left, arm'); rings(lo); say('open rings left, upper arm'); rings(hi); return to(lo), to(hi)
def mend(s, f, r):
    """lids where the ropes lay on bone and iron, and on the ends of the axles"""
    say('rings of the skull'); rings(s); s.plug(3, lambda p: len(p) < 60); say('rings of the frame'); rings(f); say('rings of the ropes'); rings(r); f.skirt(lambda p: np.array([np.sign(p[:, 0].mean())*.0185, -.0048, 0]), 1, lambda p: np.abs(p[:, 0]).mean() > .18); f.plug(1, lambda p: np.abs(p[:, 0]).mean() > .18); f.plug(3); say('open rings left, frame'); rings(f); return to(s), to(f), to(r)
def to(m): m = m.copy(); m.P = np.stack([m.P[:, 0]*K, (m.P[:, 1]-Y0)*K+WR, (m.P[:, 2]-Z0)*K], 1); return m
def rings(m, most=16):
    for r in m.rims()[:most]: p = m.P[r]; say('  ', len(r), 'from', p.min(0).round(3), 'to', p.max(0).round(3))
PROF = [(.0776, 0), (.0766, .0105, 8), (.0700, .0195, 8), (.0665, .0325, 10), (.0540, .0390, 10), (.0388, .0530, 10), (.0338, .0955), (.0515, .1035), (.0494, .1405), (.0450, R0), (-.0450, R0)]          # a wheel from the hub to the edge of the tyre that looks towards the cart
PROF = [(h/R0, r/R0, *q) for h, r, *q in PROF]
BOWL = [(-.1330, 0), (-.1295, .040, 10), (-.1200, .0643, 14), (-.0990, .0990), (-.0720, .1221), (-.0400, .1371), (-.0172, .1420), (-.0150, .1480), (.0000, .1480), (.0006, .1345), (-.0330, .1278), (-.0680, .1115), (-.0950, .0855), (-.1120, .0540, 14), (-.1188, .0200, 8), (-.1192, 0)]
BALL = .075
def spikes(seed, n=10):
    """three rows of short iron spikes on the tyre, the middle row between the others. They dig into the ground: the cart rolls on the tyre"""
    rng = np.random.default_rng(seed); V, F = [], []
    for row, x in enumerate((-.0345, .0005, .0350)):
        for k in range(n):
            t = (k+.5*(row == 1)+rng.uniform(-.07, .07))*2*math.pi/n; u = np.array([0, math.cos(t), math.sin(t)]); v = np.array([0, -math.sin(t), math.cos(t)]); a = rng.uniform(0, 2.1); o = len(V); c = u*(R0-.0016)+np.array([x+rng.uniform(-.0012, .0012), 0, 0]); V += [c+.0088*(math.cos(a+j*2.0944)*np.array([1., 0, 0])+math.sin(a+j*2.0944)*v) for j in range(3)]+[u*rng.uniform(.1580, .1618)+np.array([x+rng.uniform(-.002, .002), 0, 0])+v*rng.uniform(-.002, .002)]; F += [(o, o+1, o+3), (o+1, o+2, o+3), (o+2, o, o+3)]
    V, F = np.array(V), np.array(F); p = V[F]; q = (np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0])*(p.mean(1)*(0, 1, 1))).sum(1) < 0; F[q] = F[q][:, ::-1]; return V*K, F
def build():
    c = kept('siege_dusk_cut', cut, split, mend, to, tyre, dome, neck, block); rig = Rig('siege_dusk'); I = np.eye(3); L = between((1, 0, 0), unit(CN*(0, 1, 1))); c0, neck_ = at(0, C[1], C[2]), at(*NECK); knee = at(*(PIV-D*.006))
    W.skeleton(rig, G := dict(WX=WX, WR=WR, WZ=WZ, edge=.0500*K, arm=neck_, knee=knee, ball=c0+L@((BALL-.1205)*K, 0, 0), rim=c0+np.array([0, .004, -.1480*K]), more=[('skull', 'body', neck_)])); G['also'] = dict(idle=nod, run=jolt, atk0=blow, death=loll)
    side = lambda V, F, N, U, ao: W.inner_side(V, F, N, U, ao, -.02*K, .0530*K, .0365*K, .0325*K, WR*1.004); other = lambda d: turn((0, 1, 0), 180)[0]@turn((1, 0, 0), d)[0]          # each of the two sculpted wheels stands on both sides, turned to another place
    wheel_ = W.wheel_low(PROF, 20, WR); far = W.wheel_far(WR, -.045*K, .049*K, .102*K, .040*K, .036*K, .078*K)
    rig.part('front wheel', c['wfl'], tris=(400, 200, 60), low=wheel_, far=far, places=[('wfl', I, spot(rig, 'wfl')), ('wfr', other(131), spot(rig, 'wfr'))], twin=side, paint=paint_wheel, around=0)
    rig.part('rear wheel', c['wbl'], tris=(400, 200, 60), low=wheel_, far=far, places=[('wbl', I, spot(rig, 'wbl')), ('wbr', other(-74), spot(rig, 'wbr'))], twin=side, paint=paint_wheel, around=0)
    for n, m, a, b, d, seed in (('front', c['wfl'], 'wfl', 'wfr', 131, 1), ('rear', c['wbl'], 'wbl', 'wbr', -74, 2)): rig.part(n+' spikes', m, tris=(90, 90, 0), low=spikes(seed), places=[(a, I, spot(rig, a)), (b, other(d), spot(rig, b))], paint=paint_wheel, around=0)          # apart from the wheels, so that the middle version keeps them
    rig.part('frame', c['frame'], 'body', (1000, 470, 190), paint=paint_frame, dens=.78, around=.6, lids={3: lambda P: P})
    rig.part('ropes', c['ropes'], 'body', (640, 280, 64), paint=paint_ropes, around=.5, dens=.9, sharp=125, soft=('arm', lambda P: step(P[:, 1], .60, .93)))
    rig.part('skull', c['skull'], 'skull', (1700, 640, 240), paint=paint_skull, dens=1.2, sharp=82, around=.45, lids={3: lambda P: P}); rig.part('horns', c['horns'], 'skull', (520, 220, 76), paint=paint_skull, dens=.9, sharp=120, around=.45); rig.part('arm', c['arm'], 'arm', (420, 180, 44), paint=paint_arm, sharp=70, around=.4, lids={3: lambda P: P, 5: lambda P: P-(0, 0, .05*K)})
    rig.part('upper arm', c['arm2'], 'arm2', (640, 290, 76), paint=paint_arm, sharp=70, around=.35, lids={6: lambda P: P})
    rig.part('bowl', c['bowl'].move(L, c0), 'arm2', (480, 230, 90), low=(lambda V, F: (V*K@L.T+c0, F))(*lathe(BOWL, 18)), far=(lambda V, F: (V*K@L.T+c0, F))(*lathe([(-.133, 0), (-.099, .099), (0, .148), (.0006, .1345), (-.095, .0855), (-.119, 0)], 10)), paint=paint_bowl, frame=lambda P: (P-c0)@L, around=.3)
    V, F = W.stone(BALL*K); V = V+G['ball']; rig.part('ball', plain(V, F), 'shot', (180, 90, 26), low=(V, F), paint=W.burning(BALL*K, ('#14101a', '#241c2e', '#3b3148'), ('#1c4a4a', '#3fbfb2', '#b4f4e8')), frame=lambda P: P-G['ball'], around=.7)
    s = lathe([(.262*K, 0), (.262*K, .016*K), (.205*K, .018*K)], 8); V = s[0]+np.array([0, WR, WZ]); rig.part('stub', plain(V, s[1]), 'body', (24, 12, 0), low=(V, s[1]), dens=.7, paint=lambda Z: (Z.cover(1, '#2b272b'), Z.wear(1, 14, (.03, .012, .012))))
    G['ballr'] = BALL*K; W.rests(rig, G, ('frame', 'stub'), ('front wheel', 'front spikes'), ('upper arm', 'bowl'), 'ball'); W.motions(rig, G, up=38., run_=(2, 1.28)); return rig, G
def spot(rig, n): return rig.bones[rig.ix(n)][2]
# ---------------------------------------------------------------- what only this one has: the skull, lashed on by its neck
S = W.sway
def nod(q, t, p): q['skull'] = (S(p, (1, 1.1, .2), (2, .4, .6)), -.6+S(p, (1, 1.3, 0), (3, .25, .5)), S(p, (1, .9, .45), (2, .35, .1)))
def jolt(q, t, p): q['skull'] = (S(p, (1, 1.5, .1), (3, .5, .2)), -.3+S(p, (2, 1.9, .85), (3, .9, .2), (5, .5, .9)), S(p, (1, 2.0, .3), (3, .9, .7)))
def blow(q, t, p):
    a = -2.4*step(t, 0, .19) if t < .20 else -2.4+6.2*step(t, .20, .335) if t < .335 else 3.8*math.cos(2*math.pi*2.6*(t-.335))*math.exp(-(t-.335)/.20); q['skull'] = (.8*ring(t, .33, 1, 2.1, .25), a-.7*max(W.S1((t-.86)/(1.30/7)), 0)*(.86 < t < 2.16), 2.4*ring(t, .33, 1, 1.7, .28))
def loll(q, t, p):
    """the neck gives way: the skull sinks to the side where the wheel is gone, and knocks twice"""
    u = np.clip((t-.30)/.42, 0, 1)**1.9; k = abs(ring(t, .72, 1., 2.6, .16)); q['skull'] = (9*u, LOLL[1]*u-1.5*k+3*ring(t, .31, 1, 5, .1)*(t < .72), LOLL[0]*u+7*k)
LOLL = (-27., 3.)
# ---------------------------------------------------------------- paint: dark, middle and light of every material. Black iron and old bone, in large quiet areas as the sculpt has them; dirt lies in the hollows and below, wear on the edges. The only strong colours are the wine-red collars and the ball
IRON, DARK, BRASS = ('#141415', '#2d2c2d', '#605d59'), ('#121213', '#252425', '#53504d'), ('#2a2119', '#5d4e38', '#988564')
BONE, SHAFT, HORN = ('#2b2420', '#6e6658', '#a09889'), ('#2a221c', '#5f5648', '#8f8673'), ('#1b1613', '#433a33', '#7b7062')
WINE, CORD, SPLINT = ('#1e0e10', '#3a1c1e', '#66433c'), ('#1d1512', '#443429', '#776250'), ('#4a4032', '#8a7f66', '#aca28a')
metal = W.shines
def iron(Z, m, cols=IRON, seed=1, gain=.42, rust=.5, worn=17): return W.metal(Z, m, cols, '#4a3021', seed, gain, rust, worn)
def paint_wheel(Z):
    r = np.hypot(Z.S[:, 1], Z.S[:, 2])/K; h = Z.S[:, 0]/K; cap = (r < .0215)*(h > .05)*1.; spike = (r > .1476)*1.; disc = step(r, .1010, .0985)*(h > 0)*(1-cap); rest = (1-disc)*(1-cap)*(1-spike); Z.calm(.03, .3, cap); Z.body(cap, BRASS, .4, .1); Z.light(cap, 13, 14, 6, 3); a = iron(Z, disc, DARK, 4, worn=11)+iron(Z, rest, IRON, 6); Z.cover(spike, IRON[1]); Z.add(spike*step(r, .1480, .1590), 9); Z.add(step(r, .1050, .0970)*step(r, .0890, .0960)*(h > 0), -5); metal(Z, np.ones(len(r)), rust=a); Z.shine = Z.shine*(1-.6*(r > .1425))
def paint_frame(Z):
    x = np.abs(Z.P[:, 0])/K; bolt = Z.soft(Z.like((25, 95), (9, 80), (10, 80))*(x > .10), .010); a = iron(Z, np.ones(len(x)), DARK, 21, .5, .45, 21); Z.cover(bolt, '#5a4433', .7); metal(Z, np.ones(len(x)), rust=np.clip(a+bolt*.5, 0, 1)); Z.cover((Z.lid == 1)*1., '#1a1718', .85); Z.cover((Z.lid == 3)*1., '#1a1718', .7)
def paint_ropes(Z):
    ring_ = Z.soft(step(np.hypot(Z.a0, Z.b0), 3.0, 1.2), .012)*step(Z.P[:, 1], .885, .905)*step(np.abs(Z.P[:, 0]), .062, .05); Z.even(.05, .7); Z.calm(.02, .6); Z.body(np.ones(len(ring_)), CORD, .75, .1); Z.wear(1, 4, (.14, .08, .08), 14); Z.light(1-ring_, 17, 13, 6, 4); Z.cover(ring_, IRON[1]); Z.light(ring_, 13, 15, 5, 2); Z.shine[:] = .02; metal(Z, ring_)
def paint_skull(Z):
    P = Z.P; x = np.abs(P[:, 0])/K; y, z = (P[:, 1]-WR)/K+Y0, P[:, 2]/K+Z0; r = np.hypot(y-.002, z-.212); horn = step(x, .1485, .1505); collar = step(x, .0860, .0880)*(1-horn)*step(r, .080, .077)*step(r, .038, .042); red = collar*step(x, .0960, .0980)*step(x, .1370, .1350); hoop = collar*(1-red); bone = (1-horn)*(1-collar)
    Z.even(.20, .65, bone); Z.even(.12, .7, horn); Z.even(.06, .8, red); Z.calm(.034, .14, bone); Z.calm(.035, .24, horn); Z.calm(.02, .5, red); Z.body(bone, BONE, .46, .12); Z.body(horn, HORN, .42, .10); Z.body(red, WINE, .6, .08)
    deep = np.clip(1-Z.ao, 0, 1); Z.cover(bone*step(deep, .10, .70), '#3a2a1c', .68); Z.cover(bone*step(deep, .70, 1.), '#1a130d', .8); Z.cover(bone*step(z, .31, .45), '#4c3b28', .42); Z.cover(bone*step(y, -.045, -.12), '#43341f', .40); Z.cover(bone*step(z, .19, .13), '#54452f', .35); Z.add(bone*step(y, .02, .065)*step(z, .33, .25), 3)
    Z.add(horn*step(y, .015, .17), -11, 0, -4); Z.add(horn*step(x, .225, .152)*step(y, .07, -.01), 9, .5, 3); Z.wear(bone+horn, 3.5, (.22, .22, .22), 5); Z.add(red*np.clip(Z.edge-.25, 0, 1), 10)
    k = bone+horn+red; Z.light(bone, 15, 9, 11, 2); Z.add(bone*np.clip(-Z.edge-.24, 0, 1), -9, 1, 1); Z.light(horn, 14, 9, 9, 2); Z.light(red, 16, 13, 8, 2); a = iron(Z, hoop, IRON, 9); Z.shine = np.where(horn > .5, .17+.20*np.clip(Z.edge, 0, 1)*Z.ao, np.where(red > .5, .15, np.where(bone > .5, .05, Z.shine))); metal(Z, hoop, rust=a)
def paint_arm(Z):
    P = np.stack([Z.P[:, 0]/K, (Z.P[:, 1]-WR)/K+Y0, Z.P[:, 2]/K+Z0], 1); s = (P-PIV)@D; raw = (Z.lid == 4)*1.; upper = Z.name == 'upper arm'; grey = Z.soft(step(Z.c0, 9, 4), .012)
    band = (1-raw)*(step(s, -.0330, -.0305)*step(s, .0072, .0062)*step(np.hypot(P[:, 0], (P-PIV)@UP), .0305, .0335) if not upper else np.maximum(step(s, .1790, .1840)*step(np.maximum(grey, step(s, .262, .268)), .3, .6), Z.lid == 6)); shaft = (1-raw)*(1-band); Z.even(.14, .7, shaft); Z.calm(.030, .2, shaft); Z.body(shaft, SHAFT if upper else BONE, .42, .12); deep = np.clip(1-Z.ao, 0, 1); Z.cover(shaft*step(deep, .15, .8), '#3b2c1c', .6); Z.wear(shaft, 4, (.22, .22, .22), 23)
    if upper: Z.cover(shaft*step(s, .055, .010), '#4a3a26', .45); Z.cover(shaft*step(s, .150, .185), '#4a3a26', .40)
    else: Z.cover(shaft*step(P[:, 1], .0, -.075), '#43341f', .45); Z.cover(shaft*step(P[:, 2], .05, .115), '#4a3a26', .5); Z.cover((Z.lid == 5)*1., '#40331f', .7)
    Z.light(shaft, 15, 11, 10, 3); Z.cover(raw, SPLINT[1]); Z.add(raw*(noise(Z.P/(.012, .05, .05), 4)-.5), 22); a = iron(Z, band, IRON, 5); Z.shine = np.where(raw > .5, 0, .05); metal(Z, band, rust=a)
def paint_bowl(Z):
    h, r = Z.S[:, 0]/K, np.hypot(Z.S[:, 1], Z.S[:, 2])/K; inside = ((h > -.119) & (r < np.interp(h, (-.119, -.112, -.095, -.068, -.033, .001), (.021, .055, .0865, .1125, .1290, .1360))))*1.; a = iron(Z, 1-inside, IRON, 12, .38)+iron(Z, inside, DARK, 13, .3); soot = inside*step(h, -.030, -.110); Z.cover(soot, '#121014', .65); Z.add(step(h, -.018, -.015)*step(r, .1335, .1355), 5); metal(Z, np.ones(len(h)), rust=np.clip(a+soot, 0, 1))
if __name__ == '__main__': rig, G = build(); rig.finish(1024, W.meta(rig, G))
