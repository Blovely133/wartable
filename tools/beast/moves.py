# moves/<name>.py: a first round of motions for any beast on two legs. It already keeps the four rules (bash $K rules) (blows arrive, nobody dies through the player, feet stand, the dead lie on the ground). It is only to begin with: then make them HIS OWN: how old, how heavy, how angry he is, above all `slam`, his one special deed.
# What the words of a pose mean stands in the head of tools/art/two_legs.py. Metres grow with his legs (m), the feet stand about where they stand in the sculpt (X, Z), degrees stay as they are. A hand rolled below 0 shows its back: never show the player an open palm.
import numpy as np, two_legs as TL; from two_legs import wv, ring, stride, mirror
NAME, A_ = 'ramlet', 'rl_'          # his name; the first letters of his motions, the same as `wild` in line.py
HEAVY = .4                           # 0: quick like the hare, 1: slow like Gloamcap
FAR = 1.79                           # from where he strikes, metres from his middle to the hero's: 1.79 the small ones, 2.34 the great ones (`rules` says it)
b = TL.Beast(NAME); k = float(b.J[14][1])/.42; X, Z = float(b.J[16][0]), float(b.J[16][2]); m = lambda x, y, z: (x*k, y*k, z*k); foot = lambda side, x=0, y=0, z=0: (side*X*(1+x), y*k, Z+z*k)
hi = float(b.V[:, 1].max()); LOOK = float(np.degrees(np.arctan2(1.67-float((b.rec.get('meta') or {}).get('eye') or .8*hi), FAR)))*.7          # he looks into the hero's eyes: a small one up, a great one down
def looks(q): return {**q, 'nk': (q['nk'][0], q['nk'][1]-LOOK, q['nk'][2])} if 'nk' in q else q
HAND = (24, 4, -40)                  # a hand that hangs: heavy, its back forward and outward, the fingers down
b.base = looks(dict(hip=m(0, -.030, 0), hr=(6, 4, 0), sp=(6, 9, 0), nk=(-10, -10, 0), ra=(38, -46, .90), la=(42, -44, .90), rb=HAND, lb=HAND, rc=(-2, 8), lc=(-2, 8), rp=(-.8, -.9, -.4), lp=(.8, -.9, -.4), rf=foot(-1, 0, 0, -.09), rfr=(-14, 0), lf=foot(1, 0, 0, .11), lfr=(13, 0), rk=(-.28, 0, 1), lk=(.28, 0, 1))); S = b.base
def by(d, **q): return {**d, **{n: tuple(np.add(d.get(n, S.get(n, b.zero[n])), v)) for n, v in q.items()}}
def mix(a, b_, t): g = lambda d, n: np.array(d.get(n, S.get(n, b.zero[n])), float); return {n: tuple(g(a, n)*(1-t)+g(b_, n)*t) for n in set(a) | set(b_)}
def at(d, go, up, lead, spring):
    """a pose carried forward by `go` metres and up by `up`: hips and feet. lead 'l' or 'r': in a step this foot goes and the other one stays and comes up on its toes; in a spring both go, this one a little further"""
    d = {**d}; h = d.get('hip', S['hip']); d['hip'] = (h[0], h[1]+up*(1 if spring else .3), h[2]+go)
    for q in 'rl':
        f, on = d.get(q+'f', S[q+'f']), lead == q
        if spring: d[q+'f'] = (f[0], f[1]+up*(1.1 if on else .9), f[2]+go+(.09*k*min(1, go/.2) if on else 0))
        elif on: d[q+'f'] = (f[0], f[1]+up, f[2]+go+.20*k*min(1, go/.1))
        elif go > 0: d[q+'fr'] = (d.get(q+'fr', S[q+'fr'])[0], 26*min(1, go/.1))
    return d
def strike(name, wound, lands, on, lead, hand):
    """a blow that lands at .44: crouch, wound up (seen for a tenth), through the air or a step, lands, stands still, back. How far he has to come forward the pattern works out itself: the hand (9 left, 13 right) shall end .30 m from the hero's middle. More than .3 m is a spring (both feet leave the ground first and go forward then, or they slide), less a step"""
    wound, lands, on = looks(wound), looks(lands), looks(on); arm = 'la' if hand == 9 else 'ra'; full = lands[arm][2]
    for bent in np.arange(1., .59, -.05):          # who has long arms bends them, or he strikes through the hero and not at him
        lands[arm] = (*lands[arm][:2], full*bent); P = b.spots(lands, hand)[0]; t = P[P[:, 2].argmax()]; go = float(FAR-t[2]-np.sqrt(max(0, .30**2-t[0]**2)))
        if go > .06: break
    on = {**on, arm: (*on.get(arm, lands[arm])[:2], full*bent)}; go = float(np.clip(go, .06, .95)); A = lambda d, g, u: at(d, go*g, hop*u, lead, spring); spring = go > .30; hop = (.13 if spring else .07)*k; c = .06*k; print(f'{A_}{name}: comes forward {go:.2f} m,', 'a spring' if spring else 'a step', '' if bent == 1 else f'with an arm bent to {bent:.2f}')
    low = lambda d, y, z=0.: by({**S, **d}, hip=(0, -y*c, z*c)); end = 1.24+.25*HEAVY; K = [(0, S), (.13, low(wound, 1)), (.26, wound)]
    if spring: K += [(.305, A(wound, .02, .45)), (.345, A(mix(wound, lands, .30), .38, 1)), (.39, A(mix(wound, lands, .75), .86, .8)), (.42, A(mix(wound, lands, .95), .985, .3)), (.44, A(lands, 1, 0)), (.54, A(on, 1, 0)), (.66, A(on, 1, 0)), (.70, A(low(on, .6), .98, .45)), (.75, A(mix(on, S, .5), .75, 1)), (.83, A(S, .20, 1)), (.875, A(S, .015, .4)), (.90, S), (.97, low({}, 1)), (end, ...)]
    else: K += [(.31, low(wound, .2, -.1)), (.36, A(mix(wound, lands, .4), .5, 1)), (.415, A(mix(wound, lands, .9), .98, .3)), (.44, A(lands, 1, 0)), (.54, A(on, 1, 0)), (.68, A(on, 1, 0)), (.76, A(mix(on, S, .4), .85, .6)), (.88, A(mix(on, S, .8), .05, .5)), (.94, by(S, sp=(0, 3, 0))), (end, ...)]
    b.put(A_+name, b.keyed(K, hit=.44), hit=.44)
# ---------------------------------------------------------------- standing: he breathes, shifts his weight, once a round he looks aside
def rest(p):
    a, w = wv(2*p), wv(p); l = ring(p, (0, 0), (.28, 0), (.36, 1), (.60, 1), (.70, -.4), (.9, 0)); return by(S, hip=m(.020*w, .008*a, .006*wv(p, .2)), hr=(0, 0, -1.5*w), sp=(0, -2.*a, 1.5*w), nk=(14*l, 1.6*a, 4*l), ra=(1.5*a, 3*wv(p, .1), 0), la=(-1.5*a, 3*wv(p, .6), 0))
b.put(A_+'idle', b.made(rest, 2.8+2.0*HEAVY), True)
# ---------------------------------------------------------------- going, as fast as the rules send him: 3.64 m a second. The feet hold because D_ is exactly the ground of one round, and because a foot stands no longer than the leg reaches (ST: for which part of the round): who has short legs takes quicker steps and is in the air between them
LEG = float(b.J[14][1]); T_ = round((.38+.10*min(1, LEG/.9)+.12*HEAVY)*30)/30; D_ = 3.64*T_; ST = min(.34+.06*HEAVY, 1.05*LEG/D_)
def run(p):
    s, c = np.sin(2*np.pi*(p-.11)), wv(p, .11); u = wv(2*p, .36); o = {}
    for q, g, w in (('r', -1, 0.), ('l', 1, .5)): z, y, a = stride(p-w, ST, D_, (.15-.05*HEAVY)*k, 44-16*HEAVY, 7); o[q+'f'] = (g*X*.62, y, z+Z-.02*k); o[q+'fr'] = (g*5, a)
    return dict(hip=m(-(.02+.03*HEAVY)*s, -.040+.028*u, .02), hr=(12*c, 10, (3+4*HEAVY)*s), sp=(-20*c, 14-3*u, -(3+3*HEAVY)*s), nk=(8*c, -20+3*u, 0), ra=(42-30*c, -40, .88), la=(42+30*c, -40, .88), rb=HAND, lb=HAND, rk=(-.15, 0, 1), lk=(.15, 0, 1), **o)
b.put(A_+'run', b.made(run, T_), True, speed=D_/T_)
# ---------------------------------------------------------------- first blow, the wide one: the left arm goes out to the SIDE at the height of the shoulder, where everybody sees it, and waits; then the trunk throws it round
A1 = dict(hip=m(-.05, -.03, -.05), hr=(9, -1, 3), sp=(16, -2, 9), nk=(-20, -4, -5), la=(34, 6, 1.), lb=(34, 0, -60), lc=(12, 2), ra=(26, -52, .92)); A2 = dict(hip=m(.02, -.08, .02), hr=(-12, 8, -1), sp=(-20, 16, -2), nk=(24, -20, 2), la=(66, 8, 1.), lb=(14, 4, -50), lc=(2, 16), ra=(0, -44, .94)); A3 = dict(A2, hip=m(0, -.09, .02), hr=(-18, 9, -1), sp=(-28, 18, -3), nk=(30, -23, 3), la=(86, -8, 1.), lb=(16, 10, -50))
strike('atkA', A1, A2, A3, 'l', 9)
# ---------------------------------------------------------------- second blow, from above: he leans over to his left, the right fist goes up beside his head, knuckles forward; then everything falls forward
B1 = dict(hip=m(.06, -.02, -.05), hr=(-6, -4, -6), sp=(-8, -9, -13), nk=(9, -3, 8), ra=(42, 34, 1.), rp=(-.6, -.6, -.6), rb=(56, 0, -60), rc=(18, 4), la=(36, -46, .92)); B2 = dict(hip=m(0, -.09, .02), hr=(10, 4, 1), sp=(16, 13, 2), nk=(-18, -12, -1), ra=(80, 4, 1.), rp=(-.4, -1, .1), rb=(26, 4, -50), rc=(2, 22), la=(-6, -40, .94)); B3 = dict(B2, hip=m(0, -.13, .02), hr=(12, 6, 1), sp=(19, 17, 2), nk=(-22, -18, -1), ra=(82, -34, 1.), rc=(-2, 22))
strike('atkB', B1, B2, B3, 'r', 13)
# ---------------------------------------------------------------- his deed: here he only draws himself up, arms out with the backs of the hands forward, and strikes the ground with both fists .9 s after the warning. CHANGE THIS to what only he can do
D1 = by(S, hip=m(0, -.08, .02), sp=(0, 8, 0), nk=(0, 4, 0), ra=(4, 8, .02), la=(4, 8, .02)); D2 = dict(hip=m(0, .020, -.03), hr=(0, -8, 0), sp=(0, -15, 0), nk=(0, -2, 0), ra=(26, 16, 1.), la=(26, 16, 1.), rb=(34, 0, -60), lb=(34, 0, -60), rc=(10, -6), lc=(10, -6)); D3 = dict(hip=m(0, -.16, .13), hr=(0, 17, 0), sp=(0, 33, 0), nk=(0, -30, 0), ra=(80, -44, 1.), la=(80, -44, 1.), rb=(20, 6, -50), lb=(20, 6, -50), rc=(-6, 22), lc=(-6, 22))
D2, D3 = looks(D2), looks(D3)
b.put(A_+'slam', b.keyed([(0, S), (.20, D1), (.60, D2), (.79, by({**S, **D2}, sp=(0, -2, 0))), (.90, D3), (1.04, by({**S, **D3}, hip=m(0, -.01, 0), sp=(0, 2, 0))), (1.80, ...)], hit=.90), hit=.90)
# ---------------------------------------------------------------- he has noticed you: up, one stamp, and he leans towards you, arms low and wide
N1 = by(S, hip=m(.03, .015, -.04), hr=(-3, -4, -1), sp=(-4, -12, -1), nk=(5, -4, 2), ra=(-12, 22, .05), la=(-16, 20, .05), lf=m(0, .10, .03), lfr=(0, 12)); N2 = by(S, hip=m(-.01, -.060, .08), hr=(1, 6, 0), sp=(2, 14, 0), nk=(-2, -10, 0), ra=(4, 12, .05), la=(0, 10, .05), lf=m(0, 0, .06))
b.put(A_+'roar', b.keyed([(0, S), (.28, N1), (.40, N1), (.54, N2), (.68, by(N2, nk=(-7, 0, -3))), (.82, by(N2, nk=(7, 0, 3))), (.98, N2), (1.20, by(S, lf=m(0, .05, .03), hip=m(0, -.02, .03))), (1.5, ...)], hit=.54), hit=.54)
# ---------------------------------------------------------------- hit, stunned
b.put(A_+'hit', b.keyed([(0, S), (.07, by(S, hip=m(-.03, -.012, -.06), hr=(-6, -5, 3), sp=(-10, -10, 5), nk=(-8, 10, 7), ra=(-10, 8, .04), la=(-14, 8, .04))), (.18, by(S, hip=m(-.03, -.02, -.05), sp=(-6, -4, 3), nk=(-8, 2, 5))), (.60, ...)], hit=.07), hit=.07)
def dizzy(p): c, s = wv(p), np.sin(2*np.pi*p); return dict(hip=m(.045*s, -.045-.008*c, .03*c), hr=(4*s, 6+2*c, -4*s), sp=(5*s, 14+5*c, -6*s), nk=(10*s, 4+7*c, -8*c), ra=(34+5*c, -36, .95), la=(34+5*c, -36, .95), rb=(42, 4, -30), lb=(42, 4, -30))
b.put(A_+'stun', b.made(dizzy, 1.5+.3*HEAVY), True)
# ---------------------------------------------------------------- he falls BACKWARD: forward he would fall through whoever killed him. The knees give way, he goes over, b.lay lets head and arms fall to the ground, hold=True keeps the last pose
Q_ = .9+.3*HEAVY; K1 = by(S, hip=m(0, -.01, -.06), hr=(0, -6, 0), sp=(4, -9, 3), nk=(-5, -8, 5), ra=(-14, 10, .03), la=(-12, 13, .03)); K2 = dict(hip=m(0, -.24, -.26), hr=(0, -30, 2), sp=(4, 2, 4), nk=(-4, 18, 6), ra=(4, -30, .92), la=(6, -26, .92), touch=1)
K3 = b.lay(dict(hip=m(0, -.24, -.42), hr=(4, -86, 4), sp=(2, -4, 2), nk=(12, 2, 8), ra=(-10, -14, .96), la=(-14, -20, .96), rf=foot(-1, .15, .02, .20), lf=foot(1, .20, .02, .26), rfr=(-30, -24), lfr=(30, -30), rk=(-.8, 1, .3), lk=(.8, 1, .3), touch=1)); air = {**K3, 'ra': (10, -24, .95), 'la': (12, -28, .95), 'nk': (0, -6, 5)}
b.put(A_+'death', b.keyed([(0, S), (.16, K1), (.46*Q_, K2), (.74*Q_, air), (.84*Q_, by(air, hip=m(0, .025, 0), hr=(0, 4, 0), ra=(-24, 0, 0), la=(-20, 0, 0))), (.98*Q_, K3), (1.9, dict(hold=True))]))
b.told()
