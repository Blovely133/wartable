# Gloamcap. anims.py takes his clips from here into the game, live.py pose draws them. What the words of a pose mean stands in the head of two_legs.py.
# An old fat mushroom on stump legs: nothing about him is quick but the end of a blow, and everything he does goes through his belly first, then the shoulders, then the arms, and last of all the cap, which comes after and swings past.
# His arms are short and the cap is a low roof over them. So no arm goes straight up: for the blow from above he leans over to the other side and the edge of the cap comes up with him; where he opens his arms, he leans back.
# Made for the eyes of the hero in front of him, 2.2 m away. Three rules came out of looking from there: the striking hand has to be seen from the first moment (out to the side, at the height of the shoulder, never behind his back), the blow has to arrive where the hero stands (he steps into it), and he never shows an open palm: it looks like a shrug.
import numpy as np, two_legs as TL; from two_legs import wv, ring, stride, mirror
b = TL.Beast('gloamcap'); HR = (30, 6, -40)          # a hand that hangs: heavy, its back forward and outward, the fingers down
b.base = dict(hip=(0, -.030, 0), hr=(0, 1, 0), sp=(0, 10, 0), nk=(0, -9, 0), ra=(28, -48, .92), la=(28, -48, .92), rb=HR, lb=HR, rc=(-6, 12), lc=(-6, 12), rp=(-.8, -.8, -.7), lp=(.8, -.8, -.7), rf=(-.50, 0, -.15), rfr=(-14, 0), lf=(.52, 0, .05), lfr=(16, 0), rk=(-.35, 0, 1), lk=(.35, 0, 1)); S = b.base
def by(d, **k):
    """a pose with something added to some of it"""
    return {**d, **{n: tuple(np.add(d.get(n, S.get(n, b.zero[n])), v)) for n, v in k.items()}}
# ---------------------------------------------------------------- standing: he breathes with the whole belly, twice in five seconds; his weight goes over to the other leg, and slowly he looks about
def rest(p):
    a, c = wv(2*p), wv(2*p, .13); w = ring(p, (0, -.35), (.22, -.35), (.42, 1), (.62, 1), (.84, -.35)); l = ring(p, (0, 0), (.16, 0), (.34, 1), (.50, .9), (.66, -.75), (.82, -.6), (.95, 0))
    return dict(hip=(.060*w, -.034+.010*a, 0), hr=(1.5*w, 1, -2.2*w), sp=(3*l, 10-1.9*a, 2.6*w), nk=(11*l, -9+1.7*c-1.5*abs(l), -1.2*w+2*l), rc=(-6+3.4*a, 12-2*a), lc=(-6+3.4*a, 12-2*a), ra=(28-3*a, -48+2.5*a-2*w, .92), la=(28-3*a, -48+2.5*a+2*w, .92))
b.put('gc_idle', b.lag(b.made(rest, 5.), 'cap', True), True)
# ---------------------------------------------------------------- going: he throws his weight from one stump onto the other, the arms hang and swing. As fast as the rules send him (5.2 paces a second), in short heavy steps: his legs are half a metre long
T_, ST = .60, .40; D_ = 3.64*T_          # seconds a round, how long a foot stands, metres of ground
def tramp(p):
    s, c = np.sin(2*np.pi*(p-.14)), wv(p, .14); u = wv(2*p, .40); o = {}
    for k, g, at in (('r', -1, 0.), ('l', 1, .5)): z, y, a = stride(p-at, ST, D_, .12, 28, 9); o[k+'f'] = (g*.45, y, z-.08); o[k+'fr'] = (g*7, a)
    return dict(hip=(-.080*s, -.075+.030*u, .02), hr=(10*c, 9, 5.5*s), sp=(-17*c, 9-2.5*u, -6*s), nk=(8*c, -13+2.0*u, -2*s), rc=(-4+4*s, 6-8*c), lc=(-4-4*s, 6+8*c), ra=(30-34*c, -44-4*u, .90), la=(30+34*c, -44-4*u, .90), rb=(22, 6, -40), lb=(22, 6, -40), rk=(-.25, 0, 1), lk=(.25, 0, 1), **o)
b.put('gc_run', b.lag(b.made(tramp, T_), 'cap', True, w=11., z=.40), True, speed=D_/T_)
# ---------------------------------------------------------------- first blow, the wide one: he leans over to his right, the left arm goes out to the side where everybody sees it, and waits; then he steps in with the left foot, and the whole belly throws it round at the height of a hero's chest
A0 = dict(hip=(-.05, -.030, -.04), hr=(6, 0, 2), sp=(9, 0, 5), nk=(-12, -4, -3), la=(34, -10, 1.), lb=(24, 0, -45), lc=(8, 2), ra=(24, -54, .92), rb=HR)
A1 = dict(hip=(-.08, -.045, -.06), hr=(9, -1, 3), sp=(14, -2, 10), nk=(-19, -4, -6), la=(42, 5, 1.), lb=(34, 0, -90), lc=(14, 2), lp=(.2, -1, -.3), ra=(20, -56, .92), rb=HR, rc=(-6, 0))
A2 = dict(hip=(-.03, -.080, .10), hr=(4, 4, 1), sp=(6, 9, 4), nk=(-8, -10, -2), la=(36, 13, 1.), lc=(6, 6), lf=(.50, .07, .26), lfr=(10, -14))
A3 = dict(hip=(.02, -.140, .33), hr=(-12, 8, -1), sp=(-20, 18, -2), nk=(22, -21, 2), la=(62, 20, 1.), lb=(24, 4, -95), lc=(2, 16), ra=(-14, -44, .95), rc=(-4, -14), lf=(.50, 0, .44), lfr=(6, 0), rfr=(-14, 30))
A4 = dict(A3, hip=(.00, -.160, .34), hr=(-18, 9, -1), sp=(-28, 20, -3), nk=(30, -24, 3), la=(84, -2, 1.), lb=(28, 10, -95), lc=(-4, 16), ra=(-20, -44, .95))
A5 = dict(hip=(-.02, -.070, .16), hr=(-9, 4, 0), sp=(-14, 11, 0), nk=(15, -11, 0), la=(56, -32, .95), lb=HR, ra=(10, -46, .93), rc=(0, 0), lc=(0, 0), lf=(.51, .075, .30), lfr=(12, 10), rfr=(-14, 8))
A6 = dict(hip=(-.01, -.050, .05), hr=(-4, 2, 0), sp=(-6, 11, 0), nk=(7, -10, 0), la=(40, -42, .93), ra=(20, -47, .92), rc=(-5, 8), lc=(-5, 8), lf=(.52, .035, .08), lfr=(15, 4), rfr=(-14, 0))
b.put('gc_atkA', b.lag(b.keyed([(0, S), (.13, A0), (.26, A1), (.33, by({**S, **A1}, hip=(0, -.005, -.01), la=(-2, 2, 0))), (.385, A2), (.44, A3), (.53, A4), (.70, by({**S, **A4}, hip=(0, .01, -.01), sp=(3, -1, 0), nk=(-4, 0, 0))), (.92, A5), (1.10, A6), (1.24, by(S, hip=(0, -.014, 0), sp=(0, 2, 0))), (1.45, ...)], hit=.44), 'cap'), hit=.44)
# ---------------------------------------------------------------- second blow, from above: he leans over to his left, the right edge of the roof goes up, and beside it, in front of it, the right fist, knuckles forward; then everything falls forward, and the fist lands where the hero stands
B1 = dict(hip=(.10, -.040, -.06), hr=(-6, -4, -7), sp=(-8, -8, -17), nk=(9, -4, -9), cap=(0, -4, -14), ra=(44, 26, 1.), rp=(-.6, -.6, -.6), rb=(60, 0, -60), rc=(20, 4), la=(34, -46, .92), lb=HR, lc=(-10, 10))
B2 = dict(hip=(.07, -.050, .06), hr=(-3, 3, -4), sp=(-4, 4, -10), nk=(6, -12, -6), cap=(0, -8, -10), ra=(56, 38, 1.), rb=(50, 0, -60), rc=(18, 8), rf=(-.50, .07, .04), rfr=(-10, -12))
B3 = dict(hip=(.06, -.150, .33), hr=(10, 8, 5), sp=(18, 19, 10), nk=(-20, -20, -4), cap=(0, 0, 0), ra=(76, 22, 1.), rp=(-.4, -1, .1), rb=(30, 4, -50), rc=(2, 24), la=(-10, -40, .95), lc=(-8, -8), rf=(-.48, 0, .28), rfr=(-6, 0), lfr=(16, 28))
B4 = dict(B3, hip=(.07, -.200, .25), hr=(13, 10, 6), sp=(22, 20, 12), nk=(-26, -23, -5), ra=(82, -30, 1.), rc=(-2, 24), rb=(34, 6, -50))
B5 = dict(hip=(0, -.090, .15), hr=(4, 7, 0), sp=(6, 14, 0), nk=(-8, -14, 0), ra=(54, -42, .95), rb=HR, rc=(-4, 8), la=(16, -45, .93), lc=(0, 0), rf=(-.49, .075, .12), rfr=(-9, 10), lfr=(16, 10))
B6 = dict(hip=(0, -.055, .04), hr=(2, 3, 0), sp=(3, 12, 0), nk=(-4, -10, 0), ra=(38, -46, .93), rc=(-5, 10), la=(24, -47, .92), lc=(-4, 8), rf=(-.50, .035, -.11), rfr=(-13, 4), lfr=(16, 0))
b.put('gc_atkB', b.lag(b.keyed([(0, S), (.12, by(S, hip=(-.03, -.03, 0), sp=(3, 4, 2))), (.28, B1), (.33, by({**S, **B1}, hip=(0, .005, -.01), sp=(0, -1, -1))), (.38, B2), (.44, B3), (.54, B4), (.74, by({**S, **B4}, hip=(0, .012, -.01), sp=(0, -3, 0))), (.95, B5), (1.12, B6), (1.26, by(S, hip=(0, -.014, 0), sp=(0, 2, 0))), (1.46, ...)], hit=.44), 'cap'), hit=.44)
# ---------------------------------------------------------------- his deed: a breath, then he draws himself up for .8 seconds, spreads his arms with the backs of the hands forward (he shows how large he is, he does not pray), leans back until one sees up into the gills; then he sinks forward, and the cap falls after him
R0 = by(S, hip=(0, -.085, .02), sp=(0, 12, 0), nk=(0, 3, 0), ra=(26, -8, -.02), la=(26, -8, -.02))
R1 = dict(hip=(0, .010, .02), hr=(0, -10, 0), sp=(0, -17, 0), nk=(0, -6, 0), cap=(0, -3, 0), ra=(22, 8, 1.), la=(22, 8, 1.), rp=(-.2, -1, -.2), lp=(.2, -1, -.2), rb=(30, 0, -60), lb=(30, 0, -60), rc=(8, -8), lc=(8, -8))
R2 = by({**S, **R1}, hip=(0, .008, -.01), sp=(0, -2.5, 0), nk=(0, -1, 0), ra=(-6, 4, 0), la=(-6, 4, 0))
R3 = dict(hip=(0, -.155, .12), hr=(0, 11, 0), sp=(0, 27, 0), nk=(0, 2, 0), cap=(0, 5, 0), ra=(58, -46, .97), la=(58, -46, .97), rb=(24, 6, -50), lb=(24, 6, -50), rc=(-10, 18), lc=(-10, 18))
b.put('gc_slam', b.lag(b.keyed([(0, S), (.17, R0), (.52, R1), (.80, R2), (1.04, R3), (1.30, by({**S, **R3}, hip=(0, .015, 0), sp=(0, -2, 0), nk=(0, -4, 0))), (1.95, ...)], hit=.80), 'cap', w=7.5, z=.36), hit=.80)
# ---------------------------------------------------------------- he has noticed you: he rears up, stamps, and lowers the roof over his glowing eyes (he has no jaw to open, this is his growl); arms low and wide, knuckles forward; the roof shakes twice, then he takes the foot back
N1 = by(S, hip=(.05, .012, -.05), hr=(4, -4, -2), sp=(4, -11, -2), nk=(5, -9, 3), ra=(-10, 24, .04), la=(-10, 24, .04), rc=(12, -8), lc=(12, -8), rf=(0, .15, .08))
N2 = by(S, hip=(-.02, -.095, .13), hr=(-2, 8, 1), sp=(-3, 17, 1), nk=(3, -10, -1), cap=(0, 11, 0), ra=(16, 14, .05), la=(16, 14, .05), rb=(-10, 0, -20), lb=(-10, 0, -20), rc=(6, 14), lc=(6, 14), rf=(0, 0, .14))
N3 = by(S, hip=(.02, -.060, .06), hr=(0, 4, -1), sp=(0, 8, -1), nk=(1, -5, 0), cap=(0, 5, 0), ra=(8, 7, .02), la=(8, 7, .02), rc=(2, 6), lc=(2, 6), rf=(0, .06, .07), rfr=(0, 6))
b.put('gc_roar', b.lag(b.keyed([(0, S), (.14, by(S, hip=(0, -.03, 0), sp=(0, 4, 0), nk=(0, 6, 0))), (.44, N1), (.60, N2), (.74, by(N2, nk=(-9, 0, -3), cap=(0, 0, 4))), (.90, by(N2, nk=(8, 0, 3), cap=(0, 0, -4))), (1.06, by(N2, nk=(-5, 0, -1), cap=(0, 1, 2))), (1.18, by(N2, hip=(0, .01, -.01), sp=(0, -1, 0))), (1.36, N3), (1.50, by(S, hip=(0, -.012, 0), sp=(0, 2, 0))), (1.66, ...)], hit=.60), 'cap', most=6.), hit=.60)
# ---------------------------------------------------------------- a hit that he feels: the belly gives way, the head goes aside, the cap swings
b.put('gc_hit', b.lag(b.keyed([(0, S), (.09, by(S, hip=(-.05, -.035, -.07), hr=(-7, -4, 3), sp=(-9, -9, 5), nk=(-9, 8, 7), ra=(14, 10, 0), la=(10, 14, 0))), (.20, by(S, hip=(-.06, -.045, -.08), sp=(-7, -5, 4), nk=(-12, 4, 8), ra=(8, 6, 0), la=(6, 8, 0))), (.40, by(S, hip=(-.02, -.02, -.02), sp=(-1, 3, 0), nk=(-3, -1, 1))), (.70, ...)], hit=.09), 'cap', w=9., z=.30), hit=.09)
# ---------------------------------------------------------------- stunned: he stands, but his weight goes round and round; the arms hang away from the belly
def dizzy(p): c, s = wv(p), np.sin(2*np.pi*p); return dict(hip=(.085*s, -.075-.015*c, .05*c), hr=(3*s, 5+2*c, -4*s), sp=(4*s, 14+5*c, -5*s), nk=(10*s, 5+6*c, -8*c), rc=(-6, 10), lc=(-6, 10), ra=(34+5*c, -35+4*s, .95), la=(34+5*c, -35-4*s, .95), rb=(44, 4, -30), lb=(44, 4, -30), rf=(-.50, 0, -.15), lf=(.52, 0, .05))
b.put('gc_stun', b.lag(b.made(dizzy, 1.8), 'cap', True, w=7., z=.35), True)
# ---------------------------------------------------------------- he falls: the knees give way, he sits down hard, and goes over backward against his own roof (forward he would fall through whoever killed him). It takes his weight like a cushion; the arms drop, the head sinks to one side, the light goes out
K1 = by(S, hip=(0, -.02, -.05), hr=(0, -4, 0), sp=(4, -7, 3), nk=(-5, -8, 4), ra=(-6, 24, .02), la=(-2, 28, .02), rc=(14, -6), lc=(14, -6))
K2 = dict(hip=(.01, -.42, -.13), hr=(1, 2, 2), sp=(2, 8, 2), nk=(-2, 2, 3), cap=(0, 0, 0), ra=(34, -22, .94), la=(30, -20, .94), rc=(-4, 8), lc=(-4, 8), rf=(-.58, 0, .02), lf=(.60, 0, .10), rfr=(-20, -8), lfr=(22, -8), rk=(-.7, .5, .8), lk=(.7, .5, .8), touch=1)
K3 = dict(hip=(.02, -.50, -.22), hr=(14, -50, 8), sp=(4, -16, 4), nk=(-6, -8, 3), cap=(0, -12, 0), ra=(-20, 6, .95), la=(-24, 4, .95), rc=(6, -6), lc=(6, -6), rb=(10, 0, -40), lb=(10, 0, -40), rf=(-.60, 0, .20), lf=(.62, 0, .28), rfr=(-24, -34), lfr=(26, -34), rk=(-.6, .8, .4), lk=(.6, .8, .4), touch=1)
K4 = dict(K3, ra=(-42, -13, .93), la=(-51, -17, .93), nk=(-10, 2, 12), cap=(0, -15, 0))
b.put('gc_death', b.keyed([(0, S), (.18, K1), (.52, K2), (.64, by({**S, **K2}, sp=(0, 5, 0), nk=(0, 4, 0))), (1.04, K3), (1.14, by({**S, **K3}, hr=(0, 5, 0), nk=(0, 3, 0), cap=(0, -2, 0))), (1.30, by({**S, **K3}, hr=(0, 2, 0), ra=(-20, -14, 0), la=(-17, -14, 0))), (1.42, by({**S, **K4}, nk=(0, -6, -3))), (1.75, K4), (2.4, dict(hold=True))]))
b.told()
