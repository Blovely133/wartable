# moves/ramlet.py: Barkram's young one. Small, quick, stubborn, all forehead. He paws the ground, runs head down, butts with the disc and tosses upward, rakes with his claws, and he copies his father: two stamps, the rings fill, three steps and the forehead.
# How a clip is made here: the body goes through keys (time, pose), the feet have tracks of their own: a foot stands until a step takes it somewhere else, so nothing slides. Words of a pose: head of tools/art/two_legs.py
import numpy as np, two_legs as TL; from two_legs import wv, stride
NAME, A_ = 'ramlet', 'rl_'
FAR = 1.79                           # from where he strikes, metres from his middle to the hero's (t/rules.mjs)
b = TL.Beast(NAME); k = float(b.J[14][1])/.42; X, Z = float(b.J[16][0]), float(b.J[16][2]); m = lambda x, y, z: (x*k, y*k, z*k)
if 'rft' not in b.zero: b.zero.update(rft=(0,), lft=(0,))          # rft lft, a foot tipped sideways, are new words of two_legs.py. With an older one everything runs too, only the feet of the dead one are not tipped
hi = float(b.V[:, 1].max()); LOOK = float(np.degrees(np.arctan2(1.67-float((b.rec.get('meta') or {}).get('eye') or .8*hi), FAR)))          # the angle at which he looks up into a hero's eyes
ss = lambda x, a, z: (lambda t: t*t*(3-2*t))(np.clip((np.asarray(x, float)-a)/(z-a), 0, 1))

# ---------------------------------------------------------------- how he stands: hunched, broad, the head low between his shoulders, looking up from under the brow; claws hanging, elbows out
PAW = (30, 6, -42)                   # a hand that hangs: fingers down, its back forward
R0, L0 = (-X*1.08, Z-.115*k), (X*1.10, Z+.095*k)          # where his feet stand: the right one behind, ready to scrape
S = dict(hip=m(.012, -.045, -.01), hr=(7, 5, 0), sp=(8, 13, 1), nk=(-14, -17-LOOK*1.2, -1), ra=(34, -47, .90), la=(40, -45, .90), rb=PAW, lb=PAW, rc=(4, 8), lc=(4, 8), rp=(-.9, -.75, -.45), lp=(.9, -.75, -.45), rk=(-.34, 0, 1), lk=(.32, 0, 1), ear_l=(6, 0, -6), ear_r=(-6, 0, 6))
b.base = {**S, 'rf': (R0[0], 0, R0[1]), 'rfr': (-16, 0), 'lf': (L0[0], 0, L0[1]), 'lfr': (13, 0)}
def by(d=None, **q):
    """a pose with something added to it"""
    d = {**S, **(d or {})}; return {**d, **{n: tuple(np.add(d.get(n, b.zero[n]), v)) for n, v in q.items()}}
half = lambda p, q, t: {n: tuple(np.atleast_1d(np.multiply(p.get(n, S.get(n, b.zero[n])), 1-t)+np.multiply(q.get(n, S.get(n, b.zero[n])), t))) for n in {**p, **q}}
BACK, UPR, LIMP = dict(ear_l=(56, 0, -14), ear_r=(-56, 0, 14)), dict(ear_l=(-20, 0, 24), ear_r=(20, 0, -24)), dict(ear_l=(22, 0, -46), ear_r=(-22, 0, 46))          # ears laid back; pricked; hanging
step_ = lambda u: 1. if u < .8 else max(0., (1-u)/.2)          # flat again before it lands
class Foot:
    """where one foot is at every moment. steps: (from, to, (x, z), how high, how far it turns out, heel up on the way). Between them it stands"""
    def __init__(s, q, steps=(), at=None): s.q, s.at0, s.out, s.steps = q, at or (R0 if q == 'r' else L0), (-16 if q == 'r' else 13), list(steps)
    def __call__(s, t):
        (x, z), y, a, w = s.at0, 0., 0., s.out
        for t0, t1, to, up, *more in s.steps:
            w1 = more[0] if len(more) > 0 and more[0] is not None else w; heel = more[1] if len(more) > 1 else 24
            if t >= t1: (x, z), w = to, w1; continue
            if t > t0:
                u = (t-t0)/(t1-t0); g = float(ss(u, .22, .84)); x, z, w = x+(to[0]-x)*g, z+(to[1]-z)*g, w+(w1-w)*g; y = up*np.tanh(2.4*np.sin(np.pi*u))/.984; a = heel*np.sin(np.pi*min(1, u*1.35))*(1-u)-7*np.sin(np.pi*u)*u*step_(u)
            break
        return {s.q+'f': (x, y, z), s.q+'fr': (w, a)}
def clip(T, K, *feet, loop=False, shake=None):
    """the body through its keys (never over the mark, as pchip does it), the feet on their tracks"""
    from scipy.interpolate import PchipInterpolator
    names = [n for n in b.zero if n not in ('rf', 'lf', 'rfr', 'lfr')]; cur, V = {}, []
    for _, d in K: cur = dict(S) if d is ... else {**cur, **d} if cur else {**S, **d}; V.append(np.concatenate([np.atleast_1d(np.array(cur.get(n, b.zero[n]), float)) for n in names]))
    size = np.cumsum([np.atleast_1d(np.array(b.zero[n], float)).size for n in names])[:-1]; t_ = np.array([q[0] for q in K], float); V = np.array(V)
    if loop: t3, V3 = np.r_[t_[:-1]-T, t_, t_[1:]+T], np.r_[V[:-1], V, V[1:]]; go = PchipInterpolator(t3, V3)
    else: go = PchipInterpolator(np.r_[t_[0]-.1, t_, t_[-1]+.1], np.r_[V[:1], V, V[-1:]])
    out = []
    for t in np.linspace(0, T, int(round(T*30))+1):
        d = dict(zip(names, np.split(go(t), size)))
        if shake: d = shake(t, d)
        for f in feet: d.update(f(t))
        out.append(b.solve(b.full(d)))
    c = b.tidy([l for l, _ in out]), np.array([h for _, h in out])
    for e in ('ear_l', 'ear_r'): c = b.lag(c, e, loop, w=17., z=.30, push=.8, most=26.)          # his ears come a little later than his head
    return c
def fall(T, K):
    from scipy.interpolate import PchipInterpolator
    names = list(b.zero); V = np.array([np.concatenate([np.atleast_1d(np.array({**b.base, **d}.get(n, b.zero[n]), float)) for n in names]) for _, d in K]); size = np.cumsum([np.atleast_1d(np.array(b.zero[n], float)).size for n in names])[:-1]; t_ = np.array([q[0] for q in K], float); go = PchipInterpolator(np.r_[t_[0]-.1, t_, t_[-1]+.1], np.r_[V[:1], V, V[-1:]]); out = [b.solve(b.full(dict(zip(names, np.split(go(t), size))))) for t in np.linspace(0, T, int(round(T*30))+1)]; c = b.tidy([l for l, _ in out]), np.array([h for _, h in out])
    for e in ('ear_l', 'ear_r'): c = b.lag(c, e, False, w=14., z=.35, push=.8, most=24.)
    return c
def add(d, **q): return {**d, **{n: np.add(d[n], v) for n, v in q.items()}}
go_ = lambda f, z, x=0.: (f[0]+x, f[1]+z)          # a place so many metres further on
bump = lambda t, c, w: float(np.exp(-((t-c)/w)**2))

# ---------------------------------------------------------------- standing: he breathes, glares, paws the ground twice, tosses his head, an ear flicks
T0 = 4.8
def alive(t, d):
    a = np.sin(2*np.pi*t/2.4); flick = bump(t, .95, .05)-.6*bump(t, 1.07, .05); flick2 = bump(t, 4.20, .05)-.6*bump(t, 4.32, .05)
    return add(d, sp=(0, -1.6*a, 0), rc=(1.6*a, 0), lc=(1.6*a, 0), nk=(0, 1.0*a, 0), ra=(0, 1.5*np.sin(2*np.pi*t/2.4-.7), 0), la=(0, 1.5*np.sin(2*np.pi*t/2.4-1.), 0), ear_l=(-34*flick, 0, 20*flick), ear_r=(34*flick2, 0, -20*flick2))
P1 = by(hip=m(.035, -.006, -.02), hr=(0, 3, 2), sp=(-3, 5, 2), nk=(0, 5, -3), ra=(-6, 3, 0), la=(5, 3, 0)); P2 = by(P1, hip=m(.004, -.010, .012), sp=(2, 2, 0), nk=(0, 1, 0), ra=(-10, 0, 0))
F1, F2 = go_(R0, .085*k), go_(R0, -.075*k)
b.put(A_+'idle', clip(T0, [(0, S), (.55, by(hip=m(-.012, 0, 0), hr=(0, 0, -1))), (1.15, by(hip=m(-.014, 0, 0), nk=(7, 0, 2))), (1.75, by(nk=(4, 1, 1))), (2.12, by(nk=(2, 1, 0), hip=m(.012, 0, 0))), (2.42, P1), (2.59, P2), (2.77, P1), (2.95, P2), (3.19, by(hip=m(.01, 0, 0))), (3.60, by(nk=(-7, 1, -2), hip=m(.006, 0, 0))), (3.83, by(nk=(-5, 4, -2))), (3.97, by(nk=(-2, -13, 3), sp=(0, -4, 0), hip=m(0, .010, 0))), (4.15, by(nk=(-1, 3, 0), sp=(0, 1, 0))), (T0, S)],
    Foot('r', [(2.22, 2.44, F1, .060*k), (2.44, 2.60, F2, .036*k, None, 3), (2.60, 2.78, F1, .060*k), (2.78, 2.95, F2, .036*k, None, 3), (2.99, 3.19, R0, .045*k)]), Foot('l'), loop=True, shake=alive), True)

# ---------------------------------------------------------------- running: forehead first, the paws low and close, many short steps. 3.64 m a second
T_ = 12/30; D_ = 3.64*T_; ST = min(.30, 1.02*float(b.J[14][1])/D_)
def run(p):
    s, c = np.sin(2*np.pi*(p-.11)), wv(p, .11); u = wv(2*p, .36); o = {}
    for q, g, w in (('r', -1, 0.), ('l', 1, .5)): z, y, a = stride(p-w, ST, D_, .135*k, 40, 6); o[q+'f'] = (g*X*.66, y, z+Z-.02*k); o[q+'fr'] = (g*6, a)
    return dict(hip=m(-.022*s, -.055+.034*u, .03), hr=(13*c, 15, 5*s), sp=(-22*c, 21-4*u, -5*s), nk=(9*c, -9+5*u, -1.5*s), ra=(20-30*c, -58+5*u, .78), la=(20+30*c, -58+5*u, .78), rb=(38, 6, -44), lb=(38, 6, -44), rc=(5, -2-5*c), lc=(5, -2+5*c), rk=(-.15, 0, 1), lk=(.15, 0, 1), **BACK, **o)
c_ = b.made(run, T_)
for e in ('ear_l', 'ear_r'): c_ = b.lag(c_, e, True, w=17., z=.35, push=.7, most=18.)
b.put(A_+'run', c_, True, speed=D_/T_)

# ---------------------------------------------------------------- first blow: the butt. He ducks behind his forehead, so that the hero sees nothing but the disc; a hop; it lands in the belly; then he tosses upward and hops back
C1 = by(S, hip=m(0, -.075, -.075), hr=(-7, 4, 0), sp=(-8, 6, -1), nk=(13, 30, 1), ra=(-40, 2, -.08), la=(-46, 0, -.08), rc=(3, -10), lc=(3, -10), **BACK); C1.update(BACK)
C2 = by(C1, hip=m(0, -.030, -.050), sp=(0, 4, 0), nk=(0, 5, 0), ra=(-8, 4, 0), la=(-8, 4, 0))
B1 = dict(hip=m(0, -.055, .06), hr=(0, 15, 0), sp=(0, 25, 0), nk=(0, 7, 0), ra=(-20, -42, .90), la=(-20, -42, .90), rb=(26, 0, -40), lb=(26, 0, -40), rc=(3, -10), lc=(3, -10), **BACK)
def far_on(d, *bones, high=(.35, 1.45)):
    """how far forward he reaches in a pose with these bones, between the hero's hips and his neck"""
    P = b.spots(d, *bones)[0]; P = P[(P[:, 1] > high[0]) & (P[:, 1] < high[1])]; return float(P[:, 2].max())
G1 = float(np.clip(FAR-.30-far_on({**S, **B1}, 5), .1, 1.)); on = lambda d, g, y=0.: {**d, 'hip': tuple(np.add(d['hip'], (0, y, G1*g)))}
UP1 = by(S, hip=m(0, .035, .02), hr=(-7, -8, 0), sp=(-8, -22, 0), nk=(13, -8, 0), ra=(6, 26, .04), la=(2, 26, .04), rc=(8, 6), lc=(8, 6)); UP1.update(UPR)
b.put(A_+'atkA', clip(1.23, [(0, S), (.13, C1), (.23, C2), (.28, C2), (.33, on(half(C2, B1, .40), .30, .05*k)), (.39, on(B1, .84, .045*k)), (.44, on(B1, 1.)), (.49, on(by(B1, sp=(0, 3, 0), nk=(0, 3, 0), hip=m(0, -.02, .02)), 1.)), (.575, on(UP1, .97)), (.66, on(by(UP1, nk=(0, 5, 0), sp=(0, 3, 0)), .95)), (.76, on(by(S, sp=(0, 4, 0), hip=m(0, .0, 0)), .52, .05*k)), (.86, by(S, hip=m(0, -.05, -.02), sp=(0, 7, 0), nk=(0, 3, 0))), (1.0, by(S, nk=(3, -1, 1))), (1.23, S)],
    Foot('r', [(.27, .43, go_(R0, G1+.02), .10*k, None, 34), (.68, .83, R0, .085*k, None, 12)]), Foot('l', [(.29, .44, go_(L0, G1-.02), .10*k, None, 34), (.70, .86, L0, .085*k, None, 12)])), hit=.44)

# ---------------------------------------------------------------- second blow: the claws. The right arm goes out to the side at the height of the shoulder, where everybody sees it, and waits; then it rakes across from outside above to inside below, one quick step
W1 = by(S, hip=m(-.030, -.020, -.045), hr=(-16, -3, 5), sp=(-24, -9, 9), nk=(27, -4, -5), ra=(26, 104, -.20), rb=(-46, -4, -6), rc=(18, 4), la=(12, 2, 0)); W1.update(rp=(-.4, -.8, -.4), ear_r=(-30, 0, 4), ear_l=(8, 0, 10))
W2 = by(W1, hip=m(-.012, -.012, -.02), hr=(-3, 0, 1), sp=(-5, -2, 2), nk=(6, 0, -1), ra=(-7, 6, -.03))
H1 = by(S, hip=m(.020, -.035, .05), hr=(9, 1, -2), sp=(20, -3, -7), nk=(-24, 4, 5), ra=(38, 66, .10), rb=(-14, 4, -4), rc=(8, 12), la=(-34, -4, 0), ear_l=(20, 0, 0), ear_r=(-20, 0, 0)); H1['rp'] = (-.6, -.5, -.5)
H2 = by(H1, hip=m(.012, -.025, .0), hr=(6, 1, -2), sp=(14, 3, -4), nk=(-17, 0, 3), ra=(40, -14, -.02), rb=(8, 14, 0))
G2 = float(np.clip(FAR-.27-far_on({**S, **H1}, 13), .1, 1.05)); on2 = lambda d, g, y=0.: {**d, 'hip': tuple(np.add(d['hip'], (0, y, G2*g)))}
b.put(A_+'atkB', clip(1.23, [(0, S), (.14, W1), (.24, W2), (.30, W2), (.35, on2(half(W2, H1, .30), .40, .05*k)), (.40, on2(half(W2, H1, .72), .88, .04*k)), (.44, on2(H1, 1.)), (.50, on2(H2, 1.)), (.62, on2(by(H2, sp=(3, 0, 0), ra=(5, -5, 0)), .99)), (.74, on2(half(H2, S, .55), .50, .045*k)), (.85, by(S, hip=m(0, -.045, -.015), sp=(3, 4, 0))), (1.0, by(S, nk=(-3, 0, -1))), (1.23, S)],
    Foot('l', [(.28, .43, go_(L0, G2-.05), .09*k, None, 30), (.66, .84, L0, .08*k, None, 12)]), Foot('r', [(.31, .45, go_(R0, G2+.06), .09*k, None, 30), (.64, .80, R0, .08*k, None, 12)])), hit=.44)

# ---------------------------------------------------------------- his deed, as he has seen it from the great one: he stamps right, he stamps left, ducks behind the disc while the rings fill (they are full at .62), and then three steps, forehead first
N0 = by(S, hip=m(.045, .012, -.02), hr=(0, -4, 3), sp=(0, -13, 2), nk=(0, -4, -2), ra=(-20, 30, .02), la=(-20, 26, .02), rc=(8, -4), lc=(8, -4)); N0.update(UPR)
N1 = by(S, hip=m(.0, -.075, .0), sp=(0, 9, 0), nk=(0, 6, 0), ra=(2, 8, 0), la=(2, 8, 0)); N2 = by(N0, hip=m(-.09, 0, 0), hr=(0, 0, -6), sp=(0, 3, -4), nk=(0, 6, 4))
D0 = by(C1, hip=m(0, -.030, -.045), nk=(0, 4, 0)); D1 = by(D0, hip=m(0, -.012, -.035), sp=(0, 3, 0), nk=(0, 2, 0), ra=(-6, 4, 0), la=(-6, 4, 0))
G3 = float(np.clip(FAR-.26-far_on({**S, **B1}, 5), .3, 1.1)); on3 = lambda d, g, y=0.: {**d, 'hip': tuple(np.add(d['hip'], (0, y, G3*g)))}
def strain(t, d): e = float(ss(t, .40, .55)*ss(t, .72, .60)); return add(d, nk=(1.8*e*np.sin(t*95), 0, 1.4*e*np.sin(t*71)), hip=(.004*e*np.sin(t*83), 0, 0))          # he shakes with it
z3 = [go_(R0, G3*.52, .02), go_(L0, G3*.90, -.02), go_(R0, G3+.10)]
b.put(A_+'slam', clip(1.8, [(0, S), (.11, N0), (.19, N1), (.29, N2), (.38, by(N1, hip=m(0, -.02, -.01), sp=(0, 4, 0), nk=(0, 6, 0))), (.50, D0), (.60, D1), (.70, on3(half(D1, B1, .5), .26, .03*k)), (.80, on3(half(D1, B1, .9), .64, .03*k)), (.90, on3(B1, 1.)), (.96, on3(by(B1, sp=(0, 4, 0), nk=(0, 3, 0), hip=m(0, -.03, .02)), 1.)), (1.06, on3(by(B1, sp=(0, -14, 0), nk=(0, -16, 0)), .97)), (1.18, on3(by(S, sp=(0, 2, 0)), .80, -.01)), (1.34, on3(by(S, sp=(0, 3, 0)), .40, -.005)), (1.50, on3(by(S, hip=m(0, -.03, -.01), nk=(-4, 0, 0)), .06)), (1.64, by(S, nk=(4, -2, 1))), (1.8, S)],
    Foot('r', [(.02, .18, R0, .14*k, None, 4), (.57, .71, z3[0], .080*k, None, 20), (.77, .90, z3[2], .075*k, None, 30), (1.04, 1.20, go_(R0, G3*.42), .068*k, None, 4), (1.32, 1.49, R0, .065*k, None, 4)]),
    Foot('l', [(.21, .37, L0, .14*k, None, 4), (.67, .81, z3[1], .080*k, None, 14), (1.18, 1.38, L0, .075*k, None, 8)]), shake=strain), hit=.90)

# ---------------------------------------------------------------- he has noticed you: head up, ears up; one stamp; then the forehead goes down, he shakes it at you and scrapes the ground
Q1 = by(S, hip=m(.040, .030, -.03), hr=(0, -5, 1), sp=(-3, -16, 0), nk=(3, 2, 0), ra=(-14, 24, .04), la=(-16, 20, .04), rc=(8, 0), lc=(8, 0)); Q1.update(UPR); Q2 = by(S, hip=m(.010, -.070, .045), hr=(0, 4, 0), sp=(0, 12, 0), nk=(0, 4, 0), ra=(8, 14, .06), la=(8, 14, .06)); Q2.update(BACK)
b.put(A_+'roar', clip(1.5, [(0, S), (.13, Q1), (.30, by(Q1, nk=(0, -4, 0), hip=m(.01, .01, 0))), (.40, Q2), (.54, by(Q2, sp=(0, 4, 0), nk=(0, 8, 0))), (.66, by(Q2, nk=(-9, 6, -5))), (.79, by(Q2, nk=(9, 6, 5))), (.92, by(Q2, nk=(-5, 4, -3), hip=m(.02, .01, 0))), (1.08, by(Q2, nk=(0, 2, 0), hip=m(.02, .02, .01))), (1.28, by(S, hip=m(.006, -.01, 0))), (1.5, S)],
    Foot('r', [(.14, .39, go_(R0, .035), .17*k, None, 10), (.82, .98, F1, .055*k), (.98, 1.14, F2, .034*k, None, 3), (1.16, 1.34, R0, .045*k)]), Foot('l')), hit=.54)

# ---------------------------------------------------------------- hit: hardly anything moves him, the head flies aside and he shakes it. Stunned: he reels, his ears hang, the forehead is too heavy
b.put(A_+'hit', clip(.6, [(0, S), (.07, by(S, hip=m(-.022, -.018, -.045), hr=(-5, -4, 3), sp=(-9, -8, 5), nk=(-12, 9, 9), ra=(-8, 10, .02), la=(-12, 10, .02), ear_l=(30, 0, -20), ear_r=(-30, 0, 20))), (.17, by(S, hip=m(-.018, -.030, -.03), sp=(-5, 2, 2), nk=(-6, 6, 4))), (.28, by(S, nk=(9, 3, -6), hip=m(0, -.012, -.01))), (.39, by(S, nk=(-6, 1, 4))), (.6, S)], Foot('r'), Foot('l')), hit=.07)
T5 = 1.6
def dizzy(t, d): p = t/T5; c, s = wv(p), np.sin(2*np.pi*p); return add(d, hip=m(.050*s, -.012*c, .030*c), hr=(4*s, 2*c, -4*s), sp=(5*s, 5*c, -7*s), nk=(12*s, 8*c, -11*c), ra=(6*c, 3*s, 0), la=(-6*c, -3*s, 0), ear_l=(8*s, 0, 8*c), ear_r=(8*s, 0, -8*c))
Y = by(S, hip=m(0, -.030, 0), hr=(-7, 1, 0), sp=(-8, 8, 0), nk=(13, 20, 0), ra=(4, -22, .06), la=(0, -24, .06)); Y.update(LIMP)
b.put(A_+'stun', clip(T5, [(0, Y), (T5*.5, Y), (T5, Y)], Foot('r'), Foot('l'), loop=True, shake=dizzy), True)

# ---------------------------------------------------------------- he dies as he lived, stiff-necked: a last jerk, he stands, sways, and tips over to his left side like a felled post; a small bounce, then he lies
E1 = by(S, hip=m(-.02, -.01, -.05), sp=(-6, -14, 3), nk=(-4, -10, 6), ra=(-12, 14, .03), la=(-12, 16, .03)); E2 = by(S, hip=m(.05, -.035, -.02), hr=(0, -2, -7), sp=(0, 2, -7), nk=(6, 22, -10), ra=(0, -14, .04), la=(-4, -14, .04)); E2.update(LIMP)
LEG = float(b.J[14][1]-b.J[16][1])          # from hip to ankle
def down(roll, far, y, up=0., stiff=.97, **q):
    """tipped over by so many degrees, his hips so far beside where they stood; the legs go with him, the upper one hangs a little (up: how far it is let down, 0 not at all)"""
    r = np.radians(roll); c, s_ = np.cos(r), np.sin(r); d = {**S, 'hip': (far, y, -.02), 'hr': (0, 0, -roll), 'sp': (0, 6, -2), 'nk': (0, 10, 14), 'touch': 1, **LIMP, **q}
    p = b.full(d); L, h = b.solve(p); D, P = b.world(np.asarray(L)[None], np.asarray(h)[None]); o = {}
    for n, i in (('r', 18), ('l', 14)):
        hip = P[0, i]; x = hip[0]-s_*LEG*stiff; yy = hip[1]-c*LEG*stiff; low = .132 if n == 'l' else .22-.10*up; yy = max(yy-(.10*up if n == 'r' else 0), low); o[n+'f'] = (x, yy-float(b.J[20 if n == 'r' else 16][1]), Z+(.05 if n == 'r' else -.04)); o[n+'fr'] = (-6 if n == 'r' else 8, 14); o[n+'ft'] = -roll*.96
    return {**d, **o}
def head_down(d, to=-.006):
    """his head sinks over to the side until horn or cheek lies on the ground"""
    n = b.full(d)['nk']; best = None
    for t in np.linspace(34, -24, 30):
        q = {**d, 'nk': (n[0], n[1], t)}; y = b.spots(q, 4, 5)[0][:, 1].min()
        if best is None or abs(y-to) < best[0]: best = (abs(y-to), q)
        if y <= to: break
    return best[1]
def arm_down(d):
    """the upper arm falls over in front of him until the hand lies on the ground"""
    best = None
    for f in np.arange(108, 138, 4):
        for u in (-20, -12, -4): q = {**d, 'ra': (f, u, .97)}; P = b.spots(q, 12, 13)[0]; low = P[:, 1].min(); c = max(low, .0)+2.*max(0, -.02-low)+.0012*abs(f-120); best = (c, q) if best is None or c < best[0] else best
    return best[1]
arm_l = dict(la=(142, -60, .93), lb=(4, 0, -10), lp=(.6, -1, -.3))          # he lies on it
E4 = down(80, .34, -.10, ra=(78, -30, .88), **arm_l); E5 = down(73, .345, -.07, up=.3, ra=(86, -20, .90), **arm_l); E6 = arm_down(head_down(down(84, .355, -.10, up=1., sp=(38, 9, 0), ra=(112, -8, .96), rb=(8, 0, -20), **arm_l))); E4 = {**E4, 'nk': tuple(np.add(b.full(E6)['nk'], (0, 0, 16)))}; E5 = {**E5, 'nk': tuple(np.add(b.full(E6)['nk'], (0, 0, 9)))}
STAND = {n: b.base[n] for n in ('rf', 'lf', 'rfr', 'lfr')}; tip = half({**E2, **STAND}, E4, .42); tip.update(lf=(L0[0], 0, L0[1]), lft=-26, rf=(R0[0]+.05, .11, R0[1]+.02), rft=-34, touch=0, hip=(.15, -.03, -.02))
b.put(A_+'death', fall(1.9, [(0, {**S, **STAND}), (.13, {**E1, **STAND}), (.34, {**E2, **STAND}), (.40, {**by(E2, hr=(0, 0, -4), hip=(.03, 0, 0)), **STAND}), (.55, tip), (.74, E4), (.85, E5), (.98, E6), (1.9, E6)]))
b.told()
