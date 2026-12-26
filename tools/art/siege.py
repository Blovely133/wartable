"""What both lane catapults have in common: the shape of the wheels, the ball in the bowl, the skeleton and all motions. The recipes are figures/siege_sun.py and figures/siege_dusk.py, the tools are in engine.py.

The skeleton turns only, nothing slides (js/actors.js): bone 0 may be moved, all others only turn about their joints. So a wheel that breaks off and rolls away hangs on a chain of turns:
    body  the frame. Its joint lies on the ground, in the middle between the four wheels, so that a tilt over two of them needs no shift
    wfr wbl wbr  three wheels
    arm   the drum of rope with the foot of the arm;  arm2  the arm above the lower band, plugged into it: it whips a little, and breaks off there
    tipout  a place on the rim of the bowl: over it the ball rolls out;  shot  the ball (the bone that leaves when it is thrown, TIPB in pack.py)
    a1  takes the tilt of the frame away again;  a2  the middle of the bend that the broken wheel runs;  fall  the edge over which it falls flat;  wfl  the wheel itself"""
from engine import *
BONES = ('body', 'wfr', 'wbl', 'wbr', 'arm', 'arm2', 'tipout', 'shot', 'a1', 'a2', 'fall', 'wfl')
BEND = .95                                            # metres: how wide the bend is that the lost wheel runs
# ---------------------------------------------------------------- shapes
def wheel_low(prof, seg, R): return lathe([(h*R, r*R, *q) for h, r, *q in prof], seg)
def wheel_far(R, h0, h1, rim, hub, disc, tip, seg=10):
    """a wheel as one sees it a dozen metres away: ten corners, a tyre, a rim and a hub. h0 and h1: from where to where the tyre reaches along the axle; hub: its radius; disc and tip: how far out the hub begins and ends"""
    return lathe([(h0, 0), (h0, R), (h1, R), (h1, rim), (disc, hub, 5), (tip, 0)], seg)
def inner_side(V, F, N, U, ao, h0, hub, disc, cap, rim=9.):
    """the side of a wheel towards the cart wears the picture of the outer side. V: the wheel, axle along x. Everything flatter than h0 is left out (the tyre); inside the hub's radius only the cap is taken, as wide as the hub and as deep as the disc; what reaches out beyond `rim` (spikes) stays where it is"""
    r = np.hypot(V[:, 1], V[:, 2]); x = V[F, 0].min(1) > h0; rm = r[F].max(1); f = F[x & (rm < rim) & ((rm > hub*1.02) | (rm < cap*1.02))]; u, inv = np.unique(f, return_inverse=True); W = V[u].copy(); n = N[u].copy(); q = r[u] < cap*1.02; W[q, 1:] *= hub/cap; W[r[u] < hub*1.02, 0] = disc; W[:, 0] *= -1; n[:, 0] *= -1; n[r[u] < hub*1.02] = (-1, 0, 0); return W, inv.reshape(-1, 3)[:, ::-1], n, U[u], ao[u]*.8
def stone(R, seed=3, rough=.07):
    P, F = ball(3); d = noise(P*1.7+9, seed)*.65+noise(P*3.6+3, seed+1)*.35; return P*(R*(1+rough*(d-.5)*2.6))[:, None], F
def burning(R, crust, ember, seed=7):
    """the ball in the bowl: a dark crust, and through its cracks it glows in the colour of its side"""
    def paint(Z):
        q = Z.S/(R*.62); c = np.minimum(np.abs(noise(q*1.55+3, seed)-.5), np.abs(noise(q*2.6+11, seed+2)-.5)*1.15)*2; hot = step(c, .115, .015); near = step(c, .38, .05); Z.cover(1, crust[1]); Z.add(1, (noise(q*3.1, 5)-.5)*13+(Z.S[:, 1]/R)*5); Z.cover(near*.55, ember[0]); Z.cover(hot, ember[1]); Z.cover(step(hot, .55, 1), ember[2], .85); Z.shine[:] = .12; Z.glow[:] = hot*.92+near*.10*(hot < .05)
    return paint
# ---------------------------------------------------------------- paint: what both have
def shines(Z, m, hi=.66, mid=.36, low=.08, rust=0.):
    """how metal shines: on worn edges most, in hollows and where it rusts hardly at all"""
    t = np.clip((Z.L-14)/34, 0, 1); q = (mid+(hi-mid)*np.maximum(t, np.clip(Z.edge, 0, 1)))*(1-.6*np.clip(-Z.edge, 0, 1))*(.6+.4*Z.ao); Z.shine = np.where(m > .4, q*(1-rust)+low*rust, Z.shine)
def metal(Z, m, cols, stain, seed=1, gain=.42, much=.5, worn=17., size=.045):
    """one metal for all of it, in large quiet areas: a little rust or verdigris where water stands, worn along rims, rivets and corners. No spots. Gives back how much it is stained"""
    m = np.asarray(m, float); Z.even(.10, .6, m); Z.calm(size, .14, m); Z.body(m, cols, gain, .04); Z.wear(m, 4, (.30, .30, .30), seed); w = np.clip(1.3*step(1-Z.ao, .15, .75)+.8*np.clip(-Z.edge, 0, 1), 0, 1)*(.25+.95*noise(Z.S/.26, seed+5)); w = np.clip(w, 0, 1)*m*much; Z.cover(w, stain, .75); Z.light(m, 13, worn, 7, 2, .25); return np.clip(w*1.4, 0, 1)
def soil(Z, m, col='#3b2c1c', much=.6, a=.12, b=.75):
    """dirt and brown lie in the hollows, without a border"""
    Z.cover(np.asarray(m, float)*step(np.clip(1-Z.ao, 0, 1), a, b), col, much)
# ---------------------------------------------------------------- bones and motions
def skeleton(rig, g):
    """g: the places in metres: WX WR WZ the wheels, arm, knee (where the arm breaks), rim (where the ball rolls over), ball, edge (half the width of a tyre)"""
    Z = np.zeros(3); w = dict(wfr=(-g['WX'], g['WR'], g['WZ']), wbl=(g['WX'], g['WR'], -g['WZ']), wbr=(-g['WX'], g['WR'], -g['WZ']), wfl=(g['WX'], g['WR'], g['WZ'])); rig.bone('body', None, Z); [rig.bone(n, 'body', w[n]) for n in ('wfr', 'wbl', 'wbr')]; rig.bone('arm', 'body', g['arm']).bone('arm2', 'arm', g['knee']).bone('tipout', 'arm2', g['rim']).bone('shot', 'tipout', g['ball']).bone('a1', 'body', Z).bone('a2', 'a1', (g['WX']+BEND, 0, g['WZ'])).bone('fall', 'a2', (g['WX']+g['edge'], 0, g['WZ'])).bone('wfl', 'fall', w['wfl'])
    for n, par, at in g.get('more', ()): rig.bone(n, par, at)
    return rig
def meta(rig, g):
    """what the game has to know: the ball flies from tip and is gone from the bowl for a while (throw); these bones are wheels of this radius (js/actors.js turns them by the ground they cover)"""
    return dict(tip=[round(float(x), 3) for x in g['ball']], beast=1, throw=1, wheels=[rig.ix(n) for n in ('wfr', 'wbl', 'wbr', 'wfl')], wr=round(g['WR'], 4))
S1 = lambda p, d=0.: math.sin(2*math.pi*(p+d))
def sway(p, *w):
    """a sum of waves that comes back to its start: (how many in the loop, how high, where it starts)"""
    return sum(h*S1(n*p, d) for n, h, d in w)
def stand(rig, pose):
    """where the bones are in a pose: turn and place of each, as js/actors.js reckons it"""
    G, p = [], []
    for i, (n, par, J) in enumerate(rig.bones):
        v = pose.get(n, (0, 0, 0)); R = v if np.ndim(v) == 2 else ypr(*v)
        if par is None: G.append(R); p.append(J)
        else: k = rig.ix(par); G.append(G[k]@R); p.append(p[k]+G[k]@(J-rig.bones[k][2]))
    return G, p
def lowest(rig, pose, parts, side=None):
    """how high above the ground the lowest point of these parts is in a pose"""
    G, p = stand(rig, pose); y = []
    for q in rig.parts:
        if q['name'] not in parts: continue
        for b, R, t in q['places']:
            if side and b != side: continue
            i = rig.ix(b); y.append(((q['low'][0]@R.T+t-rig.bones[i][2])@G[i].T+p[i])[:, 1].min())
    return min(y)
def root(f, a, b):
    """the angle between a and b at which f crosses 0"""
    x = f(a)
    for _ in range(40):
        m = (a+b)/2; y = f(m)
        if (y > 0) == (x > 0): a = m
        else: b = m
    return (a+b)/2
def rests(rig, g, frame, wheel, bowl, ball, twist=(6, -9), sag=-3.5):
    """how far everything has to turn until it lies on the ground, at the end: the frame on its corner, the lost wheel on its hub, the bowl behind the cart, the ball beside it"""
    rig.lows(); ax = unit(np.array([1., 0, -1.])); g['drop'] = root(lambda a: lowest(rig, dict(body=turn(ax, a)[0]), frame), 2, 40); B = turn(ax, g['drop'])[0]; g['lie'] = root(lambda a: lowest(rig, dict(body=B, a1=B.T, fall=(0, 0, a)), wheel, 'wfl')+.004, -45, -88); arm = lambda a: dict(body=B, arm=(0, sag, 0), arm2=ypr(twist[0], a, twist[1])); g['down'] = root(lambda a: lowest(rig, arm(a), bowl), -20, -150); i, j = rig.ix('shot'), rig.ix('tipout')
    def ground(a): G, p = stand(rig, dict(arm(g['down']), tipout=(0, a, 0))); return p[i][1]-g['ballr']
    g['out'] = root(ground, -40, -200); say('at rest: frame falls', round(g['drop'], 1), 'wheel lies', round(g['lie'], 1), 'arm hangs', round(g['down'], 1), 'ball rolls out by', round(g['out'], 1)); return g
def motions(rig, g, up=33., hit=.31, run_=(2, 1.)):
    """g['also']: {clip: fn(pose, seconds, share of the clip)} for the bones that only one of the two has"""
    R = g['WR']; more = lambda clip, q, t, p: (g.get('also', {}).get(clip) or (lambda *a: 0))(q, t, p); deg = lambda s: math.degrees(s/R); X = (1, 0, 0); wheels = ('wfr', 'wbl', 'wbr', 'wfl')
    # still: the wood creaks, the arm trembles under the pull of the rope
    def idle(p, t):
        q = .5+.5*S1(p*2, .1); a = sway(p, (28, .16, 0), (31, .13, .3), (3, .25, .2)); o = dict(body=(0, sway(p, (1, .12, 0), (3, .07, .4)), sway(p, (1, .16, .3), (2, .06, .1))), arm=(0, a*(.5+.6*q)-.2, 0), arm2=(0, sway(p, (28, .2, .22), (3, .22, .4))*(.5+.6*q), sway(p, (2, .12, 0))), shot=(0, sway(p, (1, 1.2, 0)), 0)); more('idle', o, t, p); return o, (0, 0, 0)
    rig.motion('idle', 4., idle, True)
    # driving: whole turns of the wheels in one loop, and exactly as much ground as they cover
    turns, T = run_
    def run(p, t):
        pit, rol = sway(p, (2, .8, 0), (3, .62, .3), (5, .28, .1)), sway(p, (1, 1.05, .15), (3, .55, .6)); q = dict(body=(sway(p, (1, .25, .4)), pit, rol), arm=(0, sway(p, (2, .7, .82), (5, .5, .6), (9, .25, 0))-.3, 0), arm2=(0, sway(p, (2, .5, .7), (5, .6, .45), (9, .3, .8)), sway(p, (1, .6, .0), (3, .4, .4))), shot=(0, sway(p, (2, 5, .7)), sway(p, (1, 4, 0)))); [q.__setitem__(w, (0, 360*turns*p, 0)) for w in wheels]; more('run', q, t, p); return q, (0, .55*math.radians(abs(pit)*.75+abs(rol)*.75), 0)
    rig.motion('run', T, run, True, speed=2*math.pi*R*turns/T)
    # the throw. The ball leaves at `hit`: the arm has just gone through the upright and strikes the roll; the cart jumps back, comes down, rolls to its place while the arm is wound down again tooth by tooth
    TT = 2.366; stop = hit+.018
    def atk(p, t):
        if t < .20: a = -2.6*step(t, 0, .19)
        elif t < stop: q = (t-.20)/(stop-.20); a = -2.6+(up+2.6)*q**1.9
        else:
            a = up-ring_abs(t, stop, 5.2, 7.5, .11)
            w0, w1, n = .86, 2.16, 7; f = np.clip((t-w0)/(w1-w0), 0, 1)*n; k = min(math.floor(f), n-1); f2 = k+step(f-k, .0, .62)-.10*math.sin(math.pi*np.clip((f-k-.55)/.45, 0, 1)); a = a*(1-np.clip(f2/n, 0, 1)) if t > w0 else a
        whip = -1.2*step(t, 0, .19) if t < .20 else -1.2-6.3*math.sin(math.pi*min((t-.20)/(stop-.20), 1)*.62) if t < stop else (-7.0*math.exp(-(t-stop)/.03)+ring(t, stop, 11., 6.2, .13))*(1-step(t, .9, 1.3)); wd = 0 if t < .86 or t > 2.16 else S1((t-.86)/(1.30/7))*.5
        back = .115*step(t, stop-.03, stop+.10)*(1-step(t, .95, 2.12))+.012*ring(t, stop+.10, 1, 3.2, .16); kick = -4.2*math.sin(math.pi*np.clip((t-stop+.01)/.27, 0, 1))**1.0*(t < stop+.26)+ring(t, stop+.25, 1.25, 5., .11); draw = .7*step(t, 0, .19)*(1-step(t, .22, .31)); pit = draw-kick; lift = .55*math.sin(math.radians(abs(pit)))
        q = dict(body=(0, pit, .5*ring(t, stop, 1, 4.1, .2)), arm=(0, a+wd*.6, 0), arm2=(0, whip+wd*.5, 0), shot=(0, 0, 0)); [q.__setitem__(w, (0, -deg(back), 0)) for w in wheels]; more('atk0', q, t, p); return q, (0, lift, -back)
    rig.motion('atk0', TT, atk, hit=hit)
    # the end: the front left wheel breaks off and runs away in a bend until it falls flat, the frame drops on that corner, the arm breaks above its lower band and the bowl swings down behind, the ball rolls out
    drop, down, out_ = g['drop'], g['down'], g['out']; ax = unit(np.array([1., 0, -1.]))
    def end(p, t):
        fall = 0 if t < .10 else drop*min(((t-.10)/.21)**2, 1) if t < .31 else drop-abs(ring(t, .31, 3.0, 2.9, .13)); shake = ring(t, .31, .9, 6., .1); B = turn(ax, fall)[0]@ypr(0, shake, 0); d = 1.62*(1-math.exp(-max(t-.02, 0)/.42)); th = math.degrees(d/BEND); u = t-.62; lean = -4*step(t, .1, .5)*1.; k = 0 if u < 0 else min((u/.52)**2.3, 1); flat_ = lean+(g['lie']-lean)*k if t < 1.14 else g['lie']+abs(ring(t, 1.14, 9., 3.1, .15)); wob = 3.*math.sin(t*17)*step(t, .05, .3)*(1-step(t, .6, .9))
        v = t-.24; b2 = 0 if v < 0 else down*min((v/.40)**1.9, 1) if v < .40 else down+abs(ring(t, .64, 9., 3.4, .14)); q = dict(body=B, arm=(0, -3.5*step(t, .2, .3)+ring(t, .3, 2.2, 5, .15)+5.*math.sin(math.pi*np.clip((t-.06)/.2, 0, 1)), 0), arm2=ypr(6*step(t, .25, .7), b2, -9*step(t, .3, .7)), tipout=(0, out_*step(t, .50, .98)**1.4, 0), shot=(0, -140*step(t, .5, 1.3), 0), a1=B.T, a2=(th, 0, 0), fall=(0, 0, flat_+wob*(1-k)), wfl=(0, deg(d)+0, 0)); [q.__setitem__(w, (0, deg(.05*step(t, .1, .5)), 0)) for w in ('wbl',)]
        more('death', q, t, p); return q, (0, 0, 0)
    rig.motion('death', 1.9, end); return rig
def ring_abs(t, t0, high, freq, fade): return abs(ring(t, t0, high, freq/2, fade))
