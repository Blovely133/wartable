# Bramblehare, the old boxer. What the words of a pose mean stands in the head of tools/art/two_legs.py.
# Light on his long feet and never quite still: left foot and left paw in front, the right one before his chin, the chin down, the eyes up to whoever is taller than he. He strikes in one short quick bound and is away again. His ears tell what he is about to do: down when he strikes, up when he notices somebody.
import numpy as np, two_legs as TL; from two_legs import wv, ring, stride, mirror
b = TL.Beast('bramblehare'); FAR = 1.79          # from where he strikes, metres from his middle to the hero's (t/rules.mjs)
def ears(back=0, out=0, turn=0, l=(0, 0, 0), r=(0, 0, 0)):
    """both ears: how far laid back, to the sides, turned outward (degrees); l, r: what one of them does besides"""
    return dict(ear0_l=(turn+l[0], -back+l[1], -out+l[2]), ear0_r=(-turn-r[0], -back+r[1], out-r[2]))
CHIN = np.array([0, 1.055, .43])-b.J[5]
def arms(d, L=None, R=None, l=None, r=None):
    """sets the wrists by places instead of angles. L, R: metres in the space of the animal; l, r: metres from his chin, as his head sees it"""
    d = {**d}; _, D, P = b._solve(b.full(d))
    for k, w, c, g, i in (('la', L, l, 1, 7), ('ra', R, r, -1, 11)):
        if w is None and c is None: continue
        t = np.array(w, float) if w is not None else P[5]+TL.qrot(D[5], CHIN+np.array(c, float)); v = TL.qrot(TL.qinv(D[3]), t-P[i]); n = np.linalg.norm(v); d[k] = (float(np.degrees(np.arctan2(v[2], v[0]*g))), float(np.degrees(np.arcsin(v[1]/n))), float(min(1., n/(np.linalg.norm(b.J[i+1]-b.J[i])+np.linalg.norm(b.J[i+2]-b.J[i+1])))))
    return d
PAW, PAW_R = (26, 8, -40), (34, 30, -40)
b.base = dict(hip=(0, -.028, -.01), hr=(-12, 5, 0), sp=(-2, 9, 0), nk=(13, -24, 0), la=(99, 27, .90), ra=(116, 25, .80), lp=(1, -.4, 0), rp=(-1, -.4, 0), lb=PAW, rb=PAW_R, lc=(2, 12), rc=(4, 8), lf=(.27, 0, .05), lfr=(12, 7), rf=(-.28, 0, -.22), rfr=(-24, 18), lk=(.25, 0, 1), rk=(-.45, 0, 1), **ears(16, 7)); GL, GR = (.205, -.085, .055), (-.29, -.12, -.09); b.base = arms(b.base, l=GL, r=GR); S = b.base          # where the wrists are in his guard, from the chin: the left one in front, the right one below his right cheek (t/claw_in.py: nearer and it goes into the cheek)
def spun(d, a, z0=-.46):
    """the whole lying animal turned by `a` degrees about a point z0 metres behind the middle"""
    d = {**d}; c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); g = lambda x, z: (x*c+(z-z0)*s, z0+(z-z0)*c-x*s); d['hr'] = (d['hr'][0]+a, *d['hr'][1:]); h = d['hip']; x, z = g(h[0], h[2]); d['hip'] = (x, h[1], z)
    for q in 'rl':
        f = d[q+'f']; x, z = g(f[0], f[2]); d[q+'f'] = (x, f[1], z); f = d[q+'fr']; d[q+'fr'] = (f[0]+a, f[1])
        if q+'k' in d: k = d[q+'k']; d[q+'k'] = (k[0]*c+k[2]*s, k[1], k[2]*c-k[0]*s)
    return d
def fallen(d, over=.012):
    """he lies: the trunk sinks until his fur touches the ground, head and arms fall (b.lay), and each ear goes back until its lowest point touches"""
    d = {**d}
    for _ in range(2): h = d['hip']; d['hip'] = (h[0], h[1]-float(np.quantile(b.spots(d, 0, 1, 2, 3)[0][:, 1], .03))+.012, h[2])
    d = b.lay(d)
    for n, i in (('ear0_l', 17), ('ear0_r', 21)):
        y, _, z = np.atleast_1d(np.array(b.full(d)[n], float))
        for p in np.arange(70, -91, -4):
            if b.spots({**d, n: (y, float(-p), z)}, i)[0][:, 1].min() > over: break
        d[n] = (y, float(-p), z)
    return d
def by(d, **q): return {**d, **{n: tuple(np.add(d.get(n, S.get(n, b.zero[n])), v)) for n, v in q.items()}}
def mix(a, c, t): g = lambda d, n: np.array(d.get(n, S.get(n, b.zero[n])), float); return {n: tuple(g(a, n)*(1-t)+g(c, n)*t) for n in set(a) | set(c) if n != 'touch'}
def at(d, go, up, lead):
    """a pose carried forward by `go` metres and up by `up`, hips and feet: a bound. The foot `lead` goes a little further"""
    d = {**d}; h = d.get('hip', S['hip']); d['hip'] = (h[0], h[1]+up, h[2]+go)
    for q in 'rl': f = d.get(q+'f', S[q+'f']); d[q+'f'] = (f[0], f[1]+up*(1.1 if q == lead else .9), f[2]+go+(.05*min(1, go/.2) if q == lead else 0))
    return d
# ---------------------------------------------------------------- standing: he bounces on his toes, weaves with the head, pats the air once with the front paw, and now one ear, now the other turns to where there was a sound
def rest(p):
    n = 5; u = .5-.5*wv(n*p); w = np.sin(2*np.pi*p); v = np.sin(4*np.pi*p); el = ring(p, (0, 0), (.10, 0), (.16, 1), (.30, 1), (.36, 0), (.9, 0)); er = ring(p, (0, 0), (.50, 0), (.56, 1), (.72, .9), (.78, 0)); pat = ring(p, (0, 0), (.40, 0), (.44, 1), (.49, -.15), (.54, 0), (.9, 0)); look = ring(p, (0, 0), (.14, 0), (.20, 1), (.31, 1), (.37, 0), (.56, 0), (.62, -1), (.72, -1), (.78, 0))
    return arms(by(S, hip=(.018*w, -.018+.034*u, .022*v), hr=(2*w, -1.5*u, -1.5*w), sp=(3*v+2*w, 2-3*u, 2.5*w), nk=(-4*v+5*look, -1.5+3*u, -3.5*w+4*look), lb=(-4*u-8*pat, 0, 0), rb=(-5*u, 0, 0), lfr=(0, 9*u), rfr=(0, 8*u), **ears(3-7*u, 0, 0, (46*el, 10*el, -8*el), (52*er, 10*er, -8*er))), l=np.add(GL, (.006*w, .012-.030*u-.01*pat, .012*wv(p, .1)+.075*pat)), r=np.add(GR, (-.010*u, .006-.022*u, 0)))
b.put('bh_idle', b.made(rest, 3.0), True)
# ---------------------------------------------------------------- going, 3.64 m a second: short quick bounds, both long feet almost together, the guard stays up. A foot stands exactly as long as the leg reaches
T_ = 12/30; D_ = 3.64*T_; ST = .30
def run(p):
    q = p-ST/2; low = wv(q); o = {}          # low: 1 in the middle of the push, -1 in the middle of the bound
    for k, g, w in (('r', -1, -.03), ('l', 1, .05)): z, y, a = stride(p-w, ST, D_, .13, 54, 4); o[k+'f'] = (g*.165, y, z-.07); o[k+'fr'] = (g*5, a); o[k+'k'] = (g*.12, 0, 1)
    s = np.sin(2*np.pi*q); return by(S, hip=(0, .030-.052*low, .01), hr=(5, -1-5*s, 0), sp=(3, -1+4*s, 0), nk=(-8, 3+2*s, 0), la=(-4+3*s, -6-6*low, -.02), ra=(-2+3*s, -4-6*low, -.02), **{**o, **ears(46+11*np.sin(2*np.pi*(q-.10)), 2)})
b.put('bh_run', b.made(run, T_), True, speed=D_/T_)
# ---------------------------------------------------------------- the two blows. Wound up low (seen for more than a tenth of a second), one flat bound, it lands at .44, stands still, the paw comes home, he bounds back
def strike(name, wound, lands, on, lead, hand, end=1.24, near=.36):
    """how far he has to come forward works out itself: the paw (9 left, 13 right) shall end `near` metres from the hero's middle, low enough to stay .62 m off his eyes: what is nearer than .80 the game begins to dissolve"""
    P = b.spots(lands, hand)[0]; t = P[P[:, 2].argmax()]; go = float(np.clip(FAR-t[2]-np.sqrt(max(0, near**2-t[0]**2)), .06, .95)); hop = .10; A = lambda d, g, u: at(d, go*g, hop*u, lead); print(f'bh_{name}: comes forward {go:.2f} m, the paw lands at {t.round(2)}')
    low = lambda d, y, z=0.: by({**S, **d}, hip=(0, -y*.05, z*.05)); home = by({**S, **ears(38, 6)}, hip=(0, -.02, 0))
    K = [(0, S), (.12, low(mix(S, wound, .72), .5)), (.25, wound), (.30, A(wound, .03, .35)), (.345, A(mix(wound, lands, .30), .38, 1)), (.39, A(mix(wound, lands, .74), .85, .8)), (.42, A(mix(wound, lands, .94), .985, .3)), (.44, A(lands, 1, 0)), (.52, A(on, 1, 0)), (.62, A(mix(on, home, .75), 1, 0)), (.67, A(by(home, hip=(0, -.03, 0)), .98, .30)), (.73, A(home, .72, 1)), (.81, A(home, .20, .9)), (.86, A(home, .015, .3)), (.89, home), (.96, low({}, .9)), (end, ...)]
    b.put('bh_'+name, b.keyed(K, hit=.44), hit=.44)
# the straight one: the right shoulder goes back, the paw is cocked beside the cheek, elbow out, where everybody sees it; then hips and shoulders throw it straight ahead. The left one stays before his chin
A1 = arms(dict(hip=(-.03, -.070, -.07), hr=(-22, 2, 4), sp=(-20, -2, 5), nk=(41, -12, -5), rp=(-1, .05, -.5), rb=(30, 0, -50), rc=(10, -4), **ears(62, 4)), l=(.18, -.12, .11), R=(-.66, 1.14, -.11)); A2 = arms(dict(hip=(.03, -.050, .04), hr=(8, 9, -2), sp=(15, 12, -4), nk=(-23, -26, 3), rp=(-.7, -.8, 0), rb=(4, 0, -60), rc=(2, 26), **ears(74, 2)), l=(.24, -.15, -.17), R=(-.08, 1.11, .93)); A3 = arms(dict(A2, hip=(.03, -.062, .05), hr=(11, 10, -2), sp=(19, 14, -4), nk=(-30, -27, 3)), l=(.26, -.15, -.22), R=(-.04, 1.07, .93))
strike('atkA', A1, A2, A3, 'l', 13)
# the hook: he leans over to his left and opens the left arm wide at the height of the shoulder; then it comes round with a bent elbow, across the hero. The right one stays before his chin
B1 = arms(dict(hip=(.05, -.062, -.05), hr=(9, 2, -6), sp=(18, -1, -10), nk=(-28, -12, 11), lp=(.2, -.7, -.7), lb=(34, 0, -50), lc=(10, -6), rp=(-1, -.9, -.2), **ears(58, 4)), L=(.86, 1.06, .10), r=(-.22, -.12, .04)); B2 = arms(dict(hip=(-.02, -.055, .03), hr=(-12, 8, 2), sp=(-16, 13, 4), nk=(27, -26, -5), lp=(1, .1, -.2), lb=(16, 12, -10), lc=(4, 18), **ears(74, 2)), L=(.14, 1.09, .90), r=(-.34, -.12, -.17)); B3 = arms(dict(B2, hip=(-.04, -.062, .03), hr=(-16, 8, 3), sp=(-19, 11, 5), nk=(33, -22, -7)), L=(-.14, .98, .80), r=(-.30, -.12, -.24))
strike('atkB', B1, B2, B3, 'l', 9, near=.395)
# ---------------------------------------------------------------- his deed, only the motion of it: he ducks for .35 s, is in the air for .45 s and comes down on both long feet
D1 = dict(hip=(0, -.165, -.06), hr=(0, 16, 0), sp=(0, 27, 0), nk=(0, -36, 0), la=(66, -46, .80), ra=(66, -46, .80), lb=(40, 0, -40), rb=(40, 0, -40), lc=(-4, 8), rc=(-4, 8), rfr=(-24, 15), lk=(.5, 0, 1), rk=(-.55, 0, 1), **ears(82, 0)); D2 = by({**D1, **ears(70, 0)}, hip=(0, .185, .05), hr=(0, -6, 0), sp=(0, -20, 0), nk=(0, 12, 0), la=(6, 60, .10), ra=(6, 60, .10), lfr=(0, 20), rfr=(0, 20))
U_ = dict(hip=(0, .36, .04), hr=(0, 8, 0), sp=(0, -4, 0), nk=(0, -10, 0), la=(46, 58, .94), ra=(46, 58, .94), lp=(.8, -.5, -.6), rp=(-.8, -.5, -.6), lb=(34, 0, -50), rb=(34, 0, -50), lc=(16, 0), rc=(16, 0), lf=(.22, .41, -.10), rf=(-.22, .41, -.14), lfr=(8, 30), rfr=(-8, 30), lk=(.35, 0, 1), rk=(-.35, 0, 1), **ears(52, 4)); U2 = by({**U_, **ears(4, 10)}, hip=(0, -.12, .02), hr=(0, 5, 0), sp=(0, 8, 0), nk=(0, -8, 0), la=(16, -20, 0), ra=(16, -20, 0), lf=(.05, -.14, .17), rf=(-.05, -.14, .17), lfr=(0, -38), rfr=(0, -38))
D3 = dict(hip=(0, -.170, .04), hr=(0, 15, 0), sp=(0, 26, 0), nk=(0, -36, 0), la=(84, -30, .96), ra=(84, -30, .96), lp=(.8, -.6, -.2), rp=(-.8, -.6, -.2), lb=(20, 4, -50), rb=(20, 4, -50), lc=(0, 16), rc=(0, 16), lf=(.29, 0, .08), rf=(-.29, 0, .06), lfr=(14, 0), rfr=(-14, 0), lk=(.6, 0, 1), rk=(-.6, 0, 1), **ears(24, 16))
BACK = by({**S, 'lf': D3['lf'], 'rf': D3['rf'], 'lfr': D3['lfr'], 'rfr': D3['rfr'], **ears(10, 6)}, hip=(0, -.005, .03), hr=(9, 0, 0), sp=(6, 0, 0), nk=(-15, 0, 0))
b.put('bh_slam', b.keyed([(0, S), (.10, mix(S, D1, .32)), (.25, D1), (.30, by(D1, hip=(0, .004, 0), lfr=(0, 5), rfr=(0, 3))), (.35, D2), (.385, by(mix(D2, U_, .3), lf=(0, 0, .035), rf=(0, .01, -.02), lfr=(0, 14), rfr=(0, 14))), (.46, by(U_, hip=(0, -.05, 0), lf=(0, -.10, -.03), rf=(0, -.10, -.03))), (.575, U_), (.70, U2), (.77, by(D3, hip=(0, .10, 0), lf=(0, .055, 0), rf=(0, .055, 0), lfr=(0, -10), rfr=(0, -10), sp=(0, -8, 0))), (.80, by(D3, hip=(0, .05, 0))), (.88, D3), (.98, D3), (1.14, BACK), (1.17, by(BACK, hip=(0, .03, -.01), lf=(0, .03, 0), rf=(0, .035, 0))), (1.25, by({**S, **ears(22, 6)}, lf=(.01, .05, .01), rf=(0, .07, .12), hip=(0, .045, .01))), (1.32, by(S, lf=(0, .012, 0), rf=(0, .014, .005))), (1.35, by(S, hip=(0, -.012, 0))), (1.6, ...)], hit=.80), hit=.80)
# ---------------------------------------------------------------- he has noticed you: first the ears shoot up, then he, tall on his toes; one stamp of the long hind foot, and he is in his guard. After .8 s the game lets him run, so all of it is over by then
N0 = {**S, **ears(-8, -12)}; N1 = by(N0, hip=(0, .040, -.03), hr=(9, -5, 0), sp=(9, -15, 0), nk=(-17, 14, 0), la=(-14, -56, .02), ra=(-22, -52, .10), lfr=(0, 14), rfr=(0, 16)); N2 = by(N1, hip=(.035, .004, -.01), rf=(0, .115, .05), rfr=(0, -14), hr=(-4, 2, -4), sp=(0, 3, -2)); N3 = by({**S, **ears(4, -2)}, hip=(-.01, -.050, .03), sp=(0, 7, 0), nk=(0, -6, 0), la=(0, -14, 0), ra=(-6, -16, .06))
b.put('bh_roar', b.keyed([(0, S), (.09, N0), (.16, by(N0, hip=(0, .004, 0), nk=(0, 4, 0))), (.30, N1), (.42, by(N1, nk=(5, 0, 3), hip=(0, .004, 0))), (.51, N2), (.58, N3), (.65, N3), (.80, by(S, hip=(0, .012, 0))), (.98, ...)], hit=.58), hit=.58)
# ---------------------------------------------------------------- hit, stunned
X1, X2, X3 = arms(by({**S, **ears(56, 18)}, hip=(-.03, -.020, -.07), hr=(-6, -6, 4), sp=(-9, -10, 6), nk=(-8, 14, 8)), l=(.18, -.07, .04), r=(-.26, -.07, -.03)), arms(by({**S, **ears(40, 14)}, hip=(-.03, -.030, -.06), sp=(-6, -3, 3), nk=(-7, 5, 5)), l=(.18, -.07, .04), r=(-.26, -.07, -.03)), by({**S, **ears(24, 8)}, hip=(-.01, -.028, -.02))
b.put('bh_hit', b.keyed([(0, S), (.07, X1), (.18, X2), (.36, X3), (.60, ...)], hit=.07), hit=.07)
def dizzy(p): c, s = wv(p), np.sin(2*np.pi*p); return dict(hip=(.045*s, -.060-.010*c, .03*c), hr=(-6+4*s, 7+2*c, -4*s), sp=(-4+5*s, 14+5*c, -7*s), nk=(8+11*s, 6+8*c, -10*c), ra=(44+7*c, -44, .93), la=(44+7*wv(p, .15), -40, .93), rb=(44, 4, -30), lb=(44, 4, -30), rp=(-.5, -.6, -.8), lp=(.5, -.6, -.8), lfr=(12, 0), rfr=(-24, 0), **ears(-14, 44, 0, (0, 7*wv(p, .2), 10*np.sin(2*np.pi*(p-.12))), (0, 7*wv(p, .3), -10*np.sin(2*np.pi*(p-.12)))))
b.put('bh_stun', b.made(dizzy, 1.5), True)
# ---------------------------------------------------------------- he dies: the head flies back, he falls on his back, the long feet kick once and sink
K1 = by({**S, **ears(-20, 16)}, hip=(0, .012, -.07), hr=(4, -8, 0), sp=(8, -12, 4), nk=(-10, 16, 6), ra=(-60, 34, .10), la=(-52, 30, .02)); K2 = dict(hip=(0, -.20, -.30), hr=(0, -44, 2), sp=(4, -2, 4), nk=(-4, 14, 6), ra=(22, 24, .92), la=(26, 28, .92), lf=(.26, .06, .10), rf=(-.26, .10, .02), lfr=(14, -30), rfr=(-14, -34), touch=1, **ears(-30, 22))
K3 = fallen(dict(hip=(0, -.26, -.46), hr=(4, -99, 4), sp=(2, -14, 2), nk=(14, -4, 10), ra=(-10, 6, .96), la=(-14, -4, .96), lf=(.33, .0, -.12), rf=(-.32, .0, -.17), lfr=(30, -30), rfr=(-28, -24), lk=(.8, 1, .3), rk=(-.8, 1, .3), touch=1, **ears(0, 14))); print('dead:', {k: tuple(np.round(np.atleast_1d(K3[k]), 2)) for k in ('hip', 'nk', 'ra', 'la', 'ear0_l', 'ear0_r')}); down = {n: K3[n] for n in ('ear0_l', 'ear0_r')}
def legs(l, r, a, back=down): return {**K3, 'lf': l, 'rf': r, 'lfr': (12, -a), 'rfr': (-12, -a-4), 'lk': (.45, .7, .7), 'rk': (-.45, .7, .7), **back}
up, fold, kick, sink = legs((.25, .43, -.17), (-.25, .46, -.21), 76), legs((.24, .37, -.29), (-.24, .36, -.33), 62), legs((.29, .35, -.03), (-.29, .30, -.02), 74), legs((.29, .25, -.10), (-.28, .19, -.12), 64)
turn = 50; K1, K2 = {**spun({**S, **K1}, turn*.2, 0), **{n: S[n] for n in ('lf', 'rf', 'lfr', 'rfr', 'lk', 'rk')}}, spun({**S, **K2}, turn*.5, -.2); up, fold, kick, sink, K3 = (spun(q, turn) for q in (up, fold, kick, sink, K3))
b.put('bh_death', b.keyed([(0, S), (.13, K1), (.18, by(mix(K1, K2, .2), lf=(0, .025, 0), rf=(0, .03, 0))), (.25, by(mix(K1, K2, .5), lf=(0, .05, 0), rf=(0, .06, 0))), (.40, K2), (.58, by({**up, **ears(-34, 20)}, ra=(16, 24, 0), la=(18, 24, 0), nk=(0, 22, 0))), (.68, by({**up, **ears(-44, 20)}, hip=(0, .025, 0), hr=(0, 4, 0), nk=(0, 1, 0), lf=(0, .04, 0), rf=(0, .04, 0))), (.75, by(up, nk=(0, 7, 0))), (.82, up), (.98, fold), (1.07, kick), (1.18, sink), (1.42, by(K3, lf=(0, .09, .02), rf=(0, .04, .01))), (1.60, K3), (2.0, dict(hold=True))]))
b.told()
