# Hummock, the walking hill. anims.py takes his clips from here into the game, live.py pose draws them. What the words of a pose mean stands in the head of two_legs.py. Metres and degrees.
# The heaviest of the camps: old, blind, patient. Nothing about him begins quickly. The weight goes first, then the trunk, then the arms, and last of all the hive, which nods a little after the shoulders, like a stone on a slope.
# His arms are as long as he is broad: he need not step into a blow, both feet stay where they stand. Only the trunk carries the fist, and what is fast is the last tenth of a second.
# Made for the eyes of the hero 2.34 m in front of him: the striking hand is out at the side from the first moment, he shows the back of it, never the palm, and he dies sitting, away from whoever killed him.
import numpy as np, two_legs as TL; from two_legs import wv, ring, stride
NAME, A_ = 'hummock', 'hk_'
b = TL.Beast(NAME); HAND = (26, 4, -42)          # a hand that hangs: heavy, its back forward and outward, the fingers down
b.base = dict(hip=(0, -.050, 0), hr=(4, 3, 0), sp=(4, 9, 0), nk=(-7, 4, 0), ra=(36, -50, .93), la=(40, -49, .93), rb=HAND, lb=HAND, rc=(-4, 8), lc=(-4, 8), rp=(-.8, -.9, -.4), lp=(.8, -.9, -.4), rf=(-.48, 0, -.14), rfr=(-14, 0), lf=(.50, 0, .06), lfr=(13, 0), rk=(-.28, 0, 1), lk=(.28, 0, 1)); S = b.base
def by(d, **q):
    """a pose with something added to some of it"""
    return {**d, **{n: tuple(np.add(d.get(n, S.get(n, b.zero[n])), v)) for n, v in q.items()}}
def lowest(d, *who):
    """how high the lowest place of some bones lies in one pose, measured on his skin"""
    L, h = b.solve(b.full(d)); q, _ = b.skin(np.asarray(L), np.asarray(h)); return float(q[np.isin(b.first, who), 1].min())
# ---------------------------------------------------------------- standing: he sways like a hill in the wind of years. Slowly the weight goes over to one leg and rests there, the trunk comes after it, and when the shoulders have arrived the hive nods once and settles. Two breaths a round
def rest(p):
    go = lambda at: ring(p-at, (0, -1), (.10, -1), (.40, 1), (.60, 1), (.90, -1)); nod = lambda at: ring(p-at, (0, 1), (.075, -.42), (.15, .16), (.23, 0), (.40, -.1), (.50, 1), (.575, -.42), (.65, .16), (.73, 0), (.90, -.1)); w, w1, w2, w3 = go(0), go(.035), go(.075), go(.11); a, c = wv(2*p), wv(2*p, .10)
    return by(S, hip=(.075*w, .011*a, 0), hr=(1.2*w, 0, -1.8*w), sp=(2*w1, -1.7*a, -3.0*w1), nk=(2.5*w2, 1.0*c+4.2*nod(.035), -2.6*w2), rc=(2.6*a, -1.5*a), lc=(2.6*a, -1.5*a), ra=(3.5*w3, 2.0*c-2.5*w3, 0), la=(-3.5*w3, 2.0*c+2.5*w3, 0), rb=(3*w3, 0, 0), lb=(-3*w3, 0, 0))
b.put(A_+'idle', b.made(rest, 6.4), True)
# ---------------------------------------------------------------- going, as fast as the rules send him (3.64 m a second): he throws his weight from one leg on the other, the trunk rolls, the long arms swing like bell ropes, the hive comes after
T_, ST = .60, .385; D_ = 3.64*T_          # seconds a round, how long a foot stands, metres of ground
def tramp(p):
    s, c = np.sin(2*np.pi*(p-.12)), wv(p, .12); u = wv(2*p, .38); s2 = np.sin(2*np.pi*(p-.21)); o = {}
    for q, g, at in (('r', -1, 0.), ('l', 1, .5)): z, y, a = stride(p-at, ST, D_, .20, 28, 7); o[q+'f'] = (g*.33, y, z-.10); o[q+'fr'] = (g*6, a)
    return dict(hip=(-.095*s, -.085+.050*u, .03), hr=(11*c, 9, 6*s), sp=(-19*c, 12-3.2*u, -6.5*s), nk=(9*c, 1+3.6*wv(2*p, .52), -4.5*s2), rc=(-5+5*s, 6-8*c), lc=(-5-5*s, 6+8*c), ra=(38-32*c, -50-3*u, .92), la=(38+32*c, -50-3*u, .92), rb=(24, 4, -42), lb=(24, 4, -42), rk=(-.18, 0, 1), lk=(.18, 0, 1), **o)
b.put(A_+'run', b.made(tramp, T_), True, speed=D_/T_)
# ---------------------------------------------------------------- first blow, the wide one: he leans over to his right, the left arm goes out to the side at the height of the shoulder, where everybody sees it, and hangs there; then the whole hill turns and sweeps it in
A0 = dict(hip=(-.05, -.07, -.03), hr=(6, 2, 1.5), sp=(8, 5, 4), nk=(-12, 3, -2), la=(24, -26, .93), lb=(24, 2, -48), lc=(4, 2), ra=(34, -55, .93))
A1 = dict(hip=(-.10, -.085, -.07), hr=(10, 0, 3), sp=(17, -1, 9), nk=(-22, 2, -7), la=(28, 5, .93), lb=(32, 0, -52), lc=(11, 0), ra=(28, -58, .93), rc=(-8, 6))
A2 = dict(hip=(-.02, -.10, .02), hr=(0, 5, 1), sp=(2, 9, 3), nk=(-2, 0, -2), la=(40, 7, .93), lb=(30, 0, -52), lc=(6, 6))
A3 = dict(hip=(.06, -.13, .06), hr=(-11, 8, -1), sp=(-19, 15, -3), nk=(23, -5, 3), la=(80, 0, .84), lb=(18, 8, -50), lc=(0, 14), ra=(18, -48, .93), rc=(-4, -8))
A4 = dict(A3, hip=(.07, -.15, .05), hr=(-15, 9, -1), sp=(-28, 17, -4), nk=(29, -2, 5), la=(94, -8, .80), lb=(20, 12, -50), ra=(10, -46, .93))
A5 = dict(hip=(.03, -.09, .02), hr=(-7, 6, 0), sp=(-12, 12, -1), nk=(12, 5, 1), la=(66, -36, .90), lb=HAND, lc=(-2, 10), ra=(26, -49, .93), rc=(-4, 4))
b.put(A_+'atkA', b.keyed([(0, S), (.15, A0), (.28, A1), (.345, by({**S, **A1}, hip=(0, -.006, .01), la=(-2, 1, 0))), (.395, A2), (.44, A3), (.53, A4), (.74, by({**S, **A4}, hip=(0, .012, 0), sp=(2, -1, 0), nk=(-1, 4, 0))), (1.06, A5), (1.36, by(S, hip=(0, -.018, 0), sp=(0, 2.5, 0), nk=(0, 3, 0))), (1.60, ...)], hit=.44), hit=.44)
# ---------------------------------------------------------------- second blow, from above: he leans over to his left and back, that lifts the right shoulder, and the huge hand goes up beside the hive, its back to the front; then the hill falls forward and pushes it down on whoever stands there
B0 = dict(hip=(.04, -.07, -.03), hr=(0, 3, -2), sp=(-1, 6, -4), nk=(2, 5, 2), ra=(38, -18, .93), rb=(34, 2, -50), rc=(6, 4), la=(42, -53, .93))
B1 = dict(hip=(.11, -.075, -.09), hr=(-5, -4, -5), sp=(-8, -10, -14), nk=(9, 3, 8), ra=(40, 12, .92), rp=(-.7, -.7, -.4), rb=(50, 0, -56), rc=(17, 4), la=(38, -56, .93), lc=(-9, 8))
B2 = dict(hip=(.05, -.09, .02), hr=(0, 3, 0), sp=(2, 3, -5), nk=(-1, 0, 2), ra=(60, 20, .92), rb=(44, 0, -56), rc=(13, 12))
B3 = dict(hip=(-.01, -.14, .07), hr=(9, 9, 2), sp=(14, 19, 3), nk=(-16, -6, -2), ra=(84, 6, .90), rp=(-.6, -.9, 0), rb=(34, 4, -50), rc=(6, 20), la=(20, -46, .93), lc=(-6, -4))
B4 = dict(B3, hip=(-.02, -.20, .05), hr=(12, 12, 2), sp=(18, 25, 4), nk=(-21, -2, -3), ra=(88, -34, .92), rb=(26, 4, -50), rc=(-6, 20))
B5 = dict(hip=(0, -.10, .02), hr=(6, 7, 0), sp=(9, 15, 0), nk=(-11, 6, -1), ra=(62, -47, .93), rb=HAND, rc=(-6, 12), la=(34, -48, .93), lc=(-4, 4), rp=S['rp'])
b.put(A_+'atkB', b.keyed([(0, S), (.13, B0), (.28, B1), (.345, by({**S, **B1}, hip=(0, .004, -.01), sp=(0, -1, -1), ra=(0, 2, 0))), (.395, B2), (.44, B3), (.55, B4), (.80, by({**S, **B4}, hip=(0, .014, 0), sp=(0, -2, 0), nk=(0, 4, 0))), (1.10, B5), (1.38, by(S, hip=(0, -.018, 0), sp=(0, 2.5, 0), nk=(0, 3, 0))), (1.62, ...)], hit=.44), hit=.44)
# ---------------------------------------------------------------- his deed: he gathers himself, both fists go up before his face and stand over the hive for more than a second, trembling, while the light in its holes grows; then the whole hill comes down on them
D1 = dict(hip=(0, -.16, -.02), hr=(1, 6, 0), sp=(1, 18, 0), nk=(-2, 6, 0), ra=(74, -34, .80), la=(74, -34, .80), rb=(34, 10, -44), lb=(34, 10, -44), rc=(-6, 18), lc=(-6, 18), rp=(-1, -.4, -.2), lp=(1, -.4, -.2))
D2 = dict(hip=(0, -.065, -.03), hr=(0, -3, 0), sp=(0, -8, 0), nk=(0, 3, 0), ra=(84, 28, .86), la=(84, 28, .86), rb=(44, 20, -34), lb=(44, 20, -34), rp=(-1, 0, .10), lp=(1, 0, .10), rc=(12, 8), lc=(12, 8))
D3 = by({**S, **D2}, hip=(0, .012, -.02), hr=(0, -2, 0), sp=(0, -5, 0), nk=(0, -3, 0), ra=(4, 2, .02), la=(4, 2, .02), rc=(3, 0), lc=(3, 0))
def fists(d, high=.005):
    """the same pose, both arms as long as they have to be for the fists to stand on the ground"""
    d = {**S, **d}
    for k, who in (('ra', (12, 13)), ('la', (8, 9))):
        f, u, _ = d[k]
        for l in np.arange(1., .45, -.02):
            d[k] = (f, u, float(l))
            if lowest(d, *who) >= high: break
    return d
D4 = fists(dict(hip=(0, -.28, -.24), hr=(0, 17, 0), sp=(0, 40, 0), nk=(0, -20, 0), ra=(80, -10, 1), la=(80, -10, 1), rb=(14, 0, -50), lb=(14, 0, -50), rp=(-1, .1, -.2), lp=(1, .1, -.2), rc=(4, 16), lc=(4, 16)))
shake = lambda d, s: by(d, ra=(0, 1.6*s, 0), la=(0, -1.6*s, 0), sp=(0, 0, .7*s), nk=(0, .5*s, -.8*s))
b.put(A_+'slam', b.keyed([(0, S), (.24, D1), (.56, D2), (.80, shake(D2, 1)), (.92, shake(D2, -1)), (1.04, shake(D3, 1)), (1.15, shake(D3, -1)), (1.26, shake(D3, 1)), (1.36, by(D3, hip=(0, .004, -.02), sp=(0, -2, 0))), (1.50, D4), (1.60, by(D4, nk=(0, 9, 0))), (1.72, by(D4, nk=(0, 1, 0))), (1.92, by(D4, nk=(0, 4, 0))), (2.34, by(S, hip=(0, -.09, -.02), sp=(0, 8, 0), nk=(0, 5, 0), ra=(14, 0, 0), la=(14, 0, 0))), (2.75, ...)], hit=1.50), hit=1.50)
# ---------------------------------------------------------------- he has noticed you. He does not see you, he hears you: the hive comes up and turns its ear, then one foot stamps, and he leans towards you, arms low and wide, and shakes the hive twice, slowly
N0 = by(S, hip=(.02, .012, -.02), sp=(3, -7, -1), nk=(-13, -11, 5)); N1 = by(S, hip=(.07, .010, -.05), hr=(-2, -3, -3), sp=(-2, -10, -4), nk=(4, -7, 5), ra=(-10, 18, .04), la=(-12, 20, .04), rc=(8, -6), lc=(8, -6), rf=(0, .13, .05), rfr=(0, 10))
N2 = by(S, hip=(-.02, -.080, .07), hr=(1, 6, 1), sp=(2, 13, 1), nk=(-2, 5, 0), ra=(4, 13, .05), la=(0, 13, .05), rb=(6, 0, -8), lb=(6, 0, -8), rf=(0, 0, .08))
b.put(A_+'roar', b.keyed([(0, S), (.30, N0), (.44, N0), (.62, N1), (.76, N2), (.87, by(N2, nk=(0, 7, 0))), (1.02, by(N2, nk=(-10, 0, -4))), (1.24, by(N2, nk=(10, 0, 4))), (1.44, by(N2, nk=(-3, 0, -1), hip=(0, .01, -.01))), (1.62, by(S, hip=(.03, -.02, .02), sp=(0, 4, -1), rf=(0, .05, .04), rfr=(0, 5))), (1.76, by(S, hip=(0, -.014, 0), sp=(0, 2, 0), nk=(0, 3, 0))), (1.98, ...)], hit=.76), hit=.76)
# ---------------------------------------------------------------- a hit that he feels: the hill gives way a little, the hive rocks after it
b.put(A_+'hit', b.keyed([(0, S), (.10, by(S, hip=(-.03, -.030, -.06), hr=(-4, -4, 2), sp=(-7, -8, 4), nk=(-4, -2, 3), ra=(-8, 8, .02), la=(-10, 9, .02))), (.21, by(S, hip=(-.04, -.040, -.07), sp=(-6, -5, 4), nk=(-9, 9, 7), ra=(-5, 5, .02), la=(-7, 6, .02))), (.44, by(S, hip=(-.01, -.02, -.02), sp=(-1, 2, 0), nk=(-1, 1, -2))), (.80, ...)], hit=.10), hit=.10)
# ---------------------------------------------------------------- stunned: he stands, but his weight goes round and round, and the hive hangs and rolls after it
def dizzy(p): c, s = wv(p), np.sin(2*np.pi*p); c2, s2 = wv(p, .13), np.sin(2*np.pi*(p-.13)); return dict(hip=(.075*s, -.085-.012*c, .035*c), hr=(3*s, 6+2*c, -3*s), sp=(4*s, 15+4*c, -5*s), nk=(9*s2, 13+6*c2, -8*s2), rc=(-8, 10), lc=(-8, 10), ra=(38+5*c, -52+3*s, .94), la=(38+5*c, -52-3*s, .94), rb=(40, 4, -34), lb=(40, 4, -34))
b.put(A_+'stun', b.made(dizzy, 2.2), True)
# ---------------------------------------------------------------- he dies: the light goes out (1.6 s, the game does it), he sits down heavily, away from his killer; the hive sinks on his breast, the trunk goes after it, and what is left is a mossy hill with an old hive before it
def rests(d, trunk=-.030, hand=.012, how='up'):
    """the same pose, sunk until his trunk lies on the ground, and then both arms, until something of them does. how: what of the arm's direction is turned for it: `up` while he sits upright, `down` when his chest looks to the ground"""
    d = {**d, 'touch': 0}
    for _ in range(6): x, y, z = d['hip']; d['hip'] = (x, y+trunk-lowest(d, 0, 1, 2, 3), z)
    for k, who in (('ra', (11, 12, 13)), ('la', (7, 8, 9))):
        f, u, l = d[k]
        for t in (np.arange(70, -89, -3.) if how == 'up' else np.arange(-40, 130, 3.)):
            d[k] = (f, float(t), l) if how == 'up' else (float(t), u, l)
            if lowest(d, *who) <= hand: break
    return d
def clear(d, high=0.):
    """the same pose; an arm that would go into the ground is turned by the smallest angle that keeps it out"""
    d = {**S, **d, 'touch': 0}
    for k, who in (('ra', (12, 13)), ('la', (8, 9))):
        f, u, l = d[k]
        for i, j in sorted(((i, j) for i in range(-6, 7) for j in range(-6, 7)), key=lambda t: t[0]**2+t[1]**2):
            d[k] = (float(f+8*i), float(u+8*j), float(l))
            if lowest(d, *who) >= high: break
    return d
def flat(d, high=.006):
    """the same pose; the hive nods as far as it takes to lie on the ground, and each hand bends at the wrist until it lies as flat as it can"""
    d = {**S, **d, 'touch': 0}; part = lambda d, *who: np.percentile((lambda q: q[np.isin(b.first, who), 1])(b.skin(*map(np.asarray, b.solve(b.full(d))))[0]), 3)
    for n in np.arange(26., -20., -1.):
        d['nk'] = (d['nk'][0], float(n), d['nk'][2])
        if part(d, 5) >= high: break
    for k, who in (('rb', (12, 13)), ('lb', (8, 9))): f, i, r = d[k]; d[k] = min(((float(a), i, r) for a in range(-34, 27, 6)), key=lambda v: part({**d, k: v}, *who)+4*max(0, -.012-lowest({**d, k: v}, *who)))
    return d
def way(a, c, t):
    """a pose on the way from one to the other"""
    a, c = b.full(a), b.full(c); return {k: tuple(a[k]+(c[k]-a[k])*t) for k in a}
LEG = dict(rf=(-.66, 0, -.06), lf=(.68, 0, .04), rfr=(-28, -8), lfr=(28, -8), rk=(-.9, .6, .6), lk=(.9, .6, .6))
K1 = by(S, hip=(0, 0, -.05), hr=(0, -4, 0), sp=(1, -8, 1), nk=(0, -7, 2), ra=(-6, 14, .03), la=(-8, 16, .03), rc=(6, -4), lc=(6, -4))
SIT = dict(LEG, hr=(2, -8, 1), sp=(1, 12, 1), nk=(-3, 10, 1), rb=(8, 4, -42), lb=(8, 4, -42), rc=(2, 4), lc=(2, 4))
K2 = rests(dict(SIT, hip=(.01, -.40, -.50), ra=(26, -40, .95), la=(30, -38, .95)))          # he sits
K3 = rests(dict(SIT, hip=(.01, -.42, -.56), hr=(4, 12, 2), sp=(4, 34, 4), nk=(10, 24, 8), ra=(46, -46, .90), la=(40, -50, .90), rc=(-8, 8), lc=(-8, 8)))          # his trunk follows the hive
K4 = rests(dict(LEG, hip=(.01, -.50, -.60), hr=(6, 38, 4), sp=(8, 52, 8), nk=(22, 10, 10), rb=(10, 0, -10), lb=(10, 0, -10), rc=(-14, 0), lc=(-14, 0), ra=(40, 30, .80), la=(40, -30, .80), rp=(-1, -.3, .5), lp=(1, -.3, .5)), how='down')          # a mossy hill, a hive lies before it
K4 = flat(clear({**K4, 'la': (66, 20, .70), 'lp': (.3, -1, .1), 'lb': (0, 0, -58)}, -.01)); K5 = flat({**K4, 'nk': (28, 10, 17)})          # it rolls a little to the side, last of all
fall = {**K2, 'ra': (24, K2['ra'][1]+24, .95), 'la': (28, K2['la'][1]+26, .95), 'hip': (0, K2['hip'][1]+.02, -.46)}
b.put(A_+'death', b.keyed([(0, S), (.26, K1), (.40, by(K1, hip=(0, -.05, -.04))), (.76, fall), (.88, clear(by({**S, **K2}, sp=(0, 7, 0), nk=(0, 8, 0)), -.02)), (1.06, by({**S, **K2}, sp=(0, 2, 0), nk=(0, 5, 0))), (1.30, by({**S, **K2}, sp=(0, 5, 0), nk=(2, 13, 2))), (1.70, K3), (1.90, clear(way(K3, K4, .5))), (2.10, K4), (2.22, by({**S, **K4}, sp=(0, -3, 0), nk=(2, -3, 3))), (2.36, by({**S, **K4}, nk=(3, 1, 4))), (2.62, K5), (3.0, dict(hold=True))]))
b.own = []          # his bone `hive` (place 17) only carries the lamp and no skin: the report has nothing to measure on it
b.told()
