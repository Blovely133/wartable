"""The two gauntlets, second version: every plate, ring, rivet and strap is a shape of its own, worked out by calculation; the stones and lava of the right one, the wave and wind lines of the left one are read out of the drawings (maps.py) and stand as real relief.
python glove.py [--left] [--quick] [--draft]    Hand space: u along the fingers, v out of the back of the hand, w towards the thumb, wrist in the origin. left = (u, v, w), right = (-u, v, w)"""
import sys, os, time, pickle; from shapes import *; from fast import noise, cells, hewn, surface; from maps import Fire, Sea, at; from fingers import FING, rot, finger_up, UP; from pack_hands import links, soften, worn, node; import low; from scipy.spatial import cKDTree; from PIL import Image
LEFT = '--left' in sys.argv; QUICK = '--quick' in sys.argv; T0 = time.time(); CELL = .0030 if QUICK else .0020; S = 1536 if QUICK else 2048; MOST = 120000 if QUICK else 190000
say = lambda *a: print(f'{time.time()-T0:6.1f} s', *a, flush=True); sm = lambda x, a, b: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1)); PX = .00068
def kept(name, make_, *files):
    """what was worked out before, as long as nothing it depends on is newer"""
    if os.path.exists(name) and all(os.path.getmtime(name) > os.path.getmtime(f) for f in files): return pickle.load(open(name, 'rb'))
    r = make_(); pickle.dump(r, open(name, 'wb')); return r
from place import DRAWN as G_, HERE; PIC = kept(f'maps_{"sea" if LEFT else "fire"}.pkl', Sea if LEFT else Fire, HERE+'/maps.py', G_+('gsea.png' if LEFT else 'gfire.png'))
# what things are made of: colour, metal, rough
STEEL, FRAME, RIVET, RING, LEATHER, STONE, LAVA, PAD, DARK, BALL, WATER, FOAM, WIND, WIRE, HINGE, STRAP, BAND, BOSS, RIM, FANG, GLASS, CORD = range(22)
def rand(a, b, r): return np.hypot(np.maximum(a+r, 0), np.maximum(b+r, 0))+np.minimum(np.maximum(a, b)+r, 0)-r          # both a and b, with a round edge
def box(x, y, a, b, r): p, q = np.abs(x)-a+r, np.abs(y)-b+r; return np.hypot(np.maximum(p, 0), np.maximum(q, 0))+np.minimum(np.maximum(p, q), 0)-r
def pick(*parts):          # the nearest of several solids and what it is made of
    d, m = parts[0]; m = np.broadcast_to(m, d.shape).astype(np.int16)
    for e, k in parts[1:]: near = e < d; m = np.where(near, k, m); d = np.where(near, e, d)
    return d, m
class Seg:
    """places on a finger bone: t along it, th round it (0 at the back, pi at the palm), d away from its skin"""
    def __init__(s, a, b, up, wa, wb, ta, tb, sq=2.5, dome=0.): s.a, s.L, s.R, s.w, s.h, s.sq, s.dome = a, np.linalg.norm(b-a), frame(a, b, up), (wa, wb), (ta, tb), sq, dome
    def __call__(s, P):
        x, t, z = ((P-s.a)@s.R).T; T = np.clip(t/s.L, 0, 1); w, h = s.w[0]+(s.w[1]-s.w[0])*T, s.h[0]+(s.h[1]-s.h[0])*T; rho = ((np.abs(x)/w)**s.sq+(np.abs(z)/h)**s.sq)**(1/s.sq)
        if s.dome: rho = np.hypot(rho, np.maximum(t-(s.L-s.dome), 0)/s.dome)
        th = np.arctan2(x/w, z/h); return t, th, (rho-1)*np.minimum(w, h), x/w, th*(w+h)/2, rho
rough_ = lambda P, f, s: noise(P, f, s)*.6+noise(P, f*2.3, s+1)*.4
def stones(P, far, seed):
    """how high the ground lies: far = metres from the lava (negative in it). Steep walls, a sharp upper edge with chips broken off, ledges, every stone leaning its own way"""
    e, w, r = cells(P+.003*np.stack([noise(P, 45, seed+s) for s in (7, 8, 9)], 1), 30., seed+20); far = far+.0021*rough_(P, 70, seed)+.0009*noise(P, 210, seed+1); wall = np.clip((far+.0006)/.0038, 0, 1)
    tilt = np.clip(hewn(P, 15., seed+30)*.0021, -.0022, .0026); s = noise(P, 34, seed+2)*1.6+noise(P, 80, seed+3)*.7; led = (np.floor(s)+np.clip((s-np.floor(s))*7, 0, 1))*.0011; chip = np.clip(1-(far-.0030)/(.0065+.004*noise(P, 40, seed+4)), 0, 1)*np.clip(.55+hewn(P, 95., seed+31)*1.1, 0, 1.3)*.0030; hair = np.exp(-(e/.0010)**2)*np.clip((far-.003)/.004, 0, 1)*.0020
    return np.where(wall > 0, -.0042+wall*(.0088+tilt+led-chip-hair+.0005*noise(P, 170, seed+5)), -.0042)+(1-wall)*(-.0012*noise(P, 55, seed+9)+.0007), np.where(far > .0009, STONE, LAVA)
def scars(P, x, y, seed, n=3, size=.05):
    """old cuts across a plate"""
    g = np.random.default_rng(seed); o = 0
    for _ in range(n): c, a, l, b = g.uniform((-.7*size, -.7*size), (.7*size, .7*size)), g.uniform(0, np.pi), g.uniform(.007, .020), g.uniform(.0007, .0013); p, q = (x-c[0])*np.cos(a)+(y-c[1])*np.sin(a), -(x-c[0])*np.sin(a)+(y-c[1])*np.cos(a); o = o+.0013*np.clip(1-np.abs(q)/b, 0, 1)*np.clip((1-np.abs(p)/l)*3, 0, 1)
    return o
def lame(t, th, d, X, arc, P, t0, t1, half, lift, i, seed, lip=.003, crown=False):
    """a plate on the back of a finger from t0 to t1, `half` of the way round to each side: a raised border, four rivets, a lip where it covers the joint, dents and a chipped edge"""
    tc, lt = (t0+t1)/2, (t1-t0)/2; chip = .0016*np.maximum(rough_(P, 95, seed), .0)+.0007*noise(P, 260, seed+3); r = .006 if not crown else .012; e = box(t-tc, arc, lt, half, r)+chip
    edge = np.exp(-((e+.0040)/.0024)**4)*.0021; keel = .0022*np.clip(1-np.abs(X)/.62, 0, 1); dent = .0014*rough_(P, 42, seed+5)-.0022*np.maximum(noise(P, 66, seed+6)-.30, 0)-scars(P, t-tc, arc, seed, 3, lt); off = lift+edge+keel+dent+lip*np.exp(-np.maximum(t-t0, 0)/.0065)
    solid = np.maximum(rand(d-off, e, .0014), -(d-off)-.0075); m = np.where((edge > .0010) | (t < t0+.006), FRAME, STEEL); riv = None
    for sx in (-1, 1):
        for q in (t0+.0125, t1-.0125): g = np.hypot(t-q, arc-sx*(half*.62)); h = lift+keel+.0030*np.sqrt(np.clip(1-(g/.0046)**2, 0, 1)); k = np.maximum(d-h, g-.0046); riv = k if riv is None else np.minimum(riv, k)
    return pick((solid, m), (riv, RIVET))
def pad(t, th, d, arc_, P, t0, t1, half, lift, seed):
    """a small plate on the palm side"""
    tc, lt = (t0+t1)/2, (t1-t0)/2; e = box(t-tc, arc_, lt, half, .005)+.0008*rough_(P, 90, seed); off = lift+.0012*np.exp(-((e+.0030)/.0018)**4)+.0006*noise(P, 60, seed); a = np.maximum(rand(d-off, e, .0012), -(d-off)-.006); g = np.hypot(np.abs(t-tc)-lt*.55, arc_); return pick((a, PAD), (np.maximum(d-lift-.0022*np.sqrt(np.clip(1-(g/.0034)**2, 0, 1)), g-.0034), RIVET))
def hoop(t, d, at_, long, lift): q = np.hypot((t-at_)/(long/2), np.maximum(d+.002, 0)/lift); return np.maximum((q-1)*min(long/2, lift), -(d+.008))
def finger(i, half):
    """half 'a': knuckle to middle joint; 'b': middle joint to the tip"""
    k, m, tip, w, h, w2, h2 = FING[i]; up = finger_up(i); wm, hm = w+(w2-w)*.42, h+(h2-h)*.42; sd = 10*i+(5 if half == 'b' else 0)+(100 if LEFT else 0)
    if half == 'a':
        g = Seg(k, m, up, w*.97, wm*.98, h*.98, hm*.98); L = g.L
        def f(P):
            t, th, d, X, arc, rho = g(P); back = np.pi-np.abs(th); pa = back*(g.w[0]+g.h[0])/2*np.sign(th); half_ = (wm+hm)/2*1.62; wr = .0010*rough_(P, 60, sd+1)+.0014*np.abs(np.sin(t*np.pi/L*2.5))*sm(np.abs(th), 1.6, 2.2)
            core = rand(d+.0045-wr, np.abs(t-L/2)-L/2+.0075, .006); parts = [(core, LEATHER), lame(t, th, d, X, arc, P, .0065, L-.0145, half_, .0012, i, sd), pad(t, th, d, pa, P, L*.26, L*.80, (w+h)/2*.60, -.0008, sd+2)]
            parts.append((hoop(t, d, L-.0095, .0105 if LEFT else .0085, .0052 if LEFT else .0042), RING))
            x = (P-m)@g.R; side = np.abs(x[:, 0])-wm*1.055; parts.append((np.maximum(np.maximum(np.hypot(x[:, 1], x[:, 2])-.0125, side-.0018+.0016*sm(np.hypot(x[:, 1], x[:, 2]), .006, .0115)), -side-.012), HINGE))          # the pin of the middle joint, a disc on both sides
            return pick(*parts)
        lo, hi = np.minimum(k, m)-w*1.35, np.maximum(k, m)+w*1.35
    else:
        g = Seg(m, tip, up, wm*.95, w2*1.0, hm*.95, h2*1.0, 2.3, dome=w2*1.45); L = g.L; mid = L*.45
        def f(P):
            t, th, d, X, arc, rho = g(P); back = np.pi-np.abs(th); pa = back*(g.w[0]+g.h[0])/2*np.sign(th); half_ = (wm+hm)/2*1.55; wr = .0010*rough_(P, 60, sd+1)+.0014*np.abs(np.sin(t*np.pi/L*2.5))*sm(np.abs(th), 1.6, 2.2)
            core = rand(d+.0045-wr, .0085-t, .006); core = np.minimum(core, rand(d+.0012, L*.80-t, .004)); a = lame(t, th, d, X, arc, P, .0045, mid-.004, half_, .0010, i, sd); low = d+0; o = half_*1.02
            D_ = w2*1.45; z_ = np.clip((t-(L-D_))/D_, 0, 1); b = lame(t, th, d, X, arc*np.sqrt(np.clip(1-z_*z_, .03, 1))+0, P, mid+.0055, L+.02, o, .0014, i, sd+3, lip=.0016, crown=True)
            return pick((core, LEATHER), a, b, pad(t, th, d, pa, P, L*.12, L*.40, (w+h)/2*.52, -.0008, sd+2), pad(t, th, d, pa, P, L*.56, L*.88, (w2+h2)/2*.60, .0002, sd+4), (hoop(t, d, mid+.001, .0090, .0046), RING))
        lo, hi = np.minimum(m, tip)-w*1.25, np.maximum(m, tip)+w*1.25
    return f, lo, hi, g, 2+2*i+(half == 'b')
# ---------------------------------------------------------------- the hand
def body(P):
    d = tube_(P); d = melt(d, blob(P, (.070, -.016, .070), (.076, .040, .052), rot((0, 1, 0), -35)), .022); d = melt(d, blob(P, (.085, -.020, -.070), (.080, .034, .044), rot((0, 1, 0), 8)), .020)
    for i in range(1, 5): k, m, t, w, h, *_ = FING[i]; dd = unit(m-k); d = melt(d, seg_box(P, k-dd*.052, k-dd*.006, w*1.04, w*1.02, h*1.06, h*1.04), .012)
    return carve(d, blob(P, (.112, -.104, -.012), (.088, .074, .074)), .024)
def seg_box(P, a, b, wa, wb, ta, tb, r=.010, sq=2.6): g = Seg(a, b, UP, wa, wb, ta, tb, sq); t, th, d, *_ = g(P); return rand(d, np.abs(t-g.L/2)-g.L/2, r)
def tube_(P): return seg_box(P, A(-.032, 0, 0), A(.200, .004, -.010), .076, .126, .052, .046, .020, 3.0)
KN = [unit(FING[i][1]-FING[i][0]) for i in range(5)]
def shut_(P):
    u, _, w = P.T; s = np.zeros(len(P))
    for i in range(1, 5): k = FING[i][0]; q = (u-k[0])*KN[i][0]+(w-k[2])*KN[i][2]; l = np.abs((w-k[2])*KN[i][0]-(u-k[0])*KN[i][2]); s = s+np.clip((q+.0290)/.0070, 0, 1)*np.clip((FING[i][3]*1.3-l)/.008, 0, 1)*.020
    return s
def on_hand(P): return PIC.hand(np.clip(P[:, 0], .030, .222), np.clip(P[:, 2], -.142, .118))
def on_cuff(P): return PIC.cuff(np.clip(P[:, 2]/width(P)*(1 if LEFT else -1), -.955, .955), np.clip((-.040-P[:, 0])/(-.040-lip(P)-.013), 0, 1.02))
def lanes(P):
    """the streams between the knuckles, as in the drawing: from the net on the back of the hand to the gaps of the fingers"""
    u, _, w = P.T; best = np.full(len(P), 1.); wob = .0030*noise(P, 34, 21)+.0012*noise(P, 90, 22)
    for i in (1, 2, 3): p = (FING[i][0]+FING[i+1][0])/2; d = unit(KN[i]+KN[i+1]); q = (u-p[0])*d[0]+(w-p[2])*d[2]; l = np.abs((w-p[2])*d[0]-(u-p[0])*d[2]+wob); best = np.minimum(best, np.hypot(l, np.maximum(np.maximum(-.092-q, q+.004), 0))-np.interp(q, [-.092, -.060, -.020, -.004], [.0034, .0030, .0024, .0012]))
    return best
def far_(name, P): return np.minimum(at(PIC.far, *on_hand(P))*PX+shut_(P), lanes(P)) if name == 'hand' and not LEFT else at(PIC.far, *on_hand(P))*PX+shut_(P) if name == 'hand' else at(PIC.far2, *on_cuff(P))+np.clip((P[:, 0]+.052)/.008, 0, 1)*.02
def sign(u, w):
    """the seal in the palm: how far from its middle, how far from the lines of its sign (a whirl of three arms, or the ring and the ember of a furnace)"""
    r = np.hypot(u-.128, w+.004); a = np.arctan2(w+.004, u-.128); return r, np.minimum(np.abs(((a+r*105)/(2*np.pi)*3) % 1-.5)*2*np.pi*r/3/np.sqrt(1+(r*105)**2), np.maximum(r-.0030, 0)) if LEFT else np.minimum(np.maximum(r-.0046, 0), (lambda s: np.maximum(np.abs(r-(.0112+.0066*s))-.0021*np.clip(1-s, 0, 1)**.8*np.sqrt(np.clip(s/.14, 0, 1)), 0)+.0018*np.clip(s-.80, 0, 1)/.2+.0018*np.clip(.05-s, 0, 1)/.05)((a/(2*np.pi)*3+.2) % 1))
def seal(col, glow, rou, met, P, m, n1):
    """it is painted finer than the sculpt is: light and shade of ring and lines are worked out here"""
    u, w = P[:, 0], P[:, 2]; r = np.hypot(u-.128, w+.004); b = np.nonzero((P[:, 1] < -.012) & (r < .0310) & ((r < .0250) | (m == RING)))[0]
    if not len(b): return
    u, w, r = u[b], w[b], r[b]; _, e = sign(u, w); e = np.maximum(e+(0 if LEFT else .0011)*noise(P[b], 230, 61)+(0 if LEFT else .0007)*noise(P[b], 520, 62), 0); up = lambda u, w: (lambda r, e: .0024*np.exp(-(e/.0026)**4)*(r < .0205)*-1+np.where(r > .0205, .0044*np.sqrt(np.clip(1-((r-.0255)/.0050)**2, 0, 1)), 0))(*sign(u, w)); q = .0005; d = np.clip(.75*(up(u-q, w)-up(u+q, w))/(2*q)+.25*(up(u, w-q)-up(u, w+q))/(2*q), -.95, .95)
    hoop_ = r > .0207; l = np.clip((1.02*np.exp(-(e/(.0019 if LEFT else .0015))**2)*(1 if LEFT else .84+.30*noise(P[b], 150, 63))+.10*n1[b])*~hoop_, 0, 1); f = lambda *k: np.stack([np.interp(l, [0, .2, .5, .8, 1], x) for x in k], 1)
    ramp = f([.012, .020, .060, .170, .420], [.016, .075, .330, .690, .930], [.018, .080, .330, .680, .910]) if LEFT else f([.014, .150, .800, .980, 1.], [.010, .022, .160, .350, .560], [.009, .008, .012, .034, .120])
    bed = c_(.105, .118, .130) if LEFT else c_(.082, .076, .076); top = c_(.300, .310, .320) if LEFT else c_(.260, .245, .235); c = bed*(1+.35*n1[b, None])+(top-bed)*np.clip(np.exp(-((e-.0040)/.0008)**2)*.55+.10*np.maximum(n1[b], 0), 0, 1)[:, None]; c = np.where(hoop_[:, None], col[b], c); c = c*(1+np.where(d > 0, .9, .78)*d)[:, None]; k = np.clip(l*3.2, 0, 1)[:, None]; col[b] = c*(1-k)+ramp*k; glow[b] = np.where(hoop_, 0, np.clip(l*1.15-.06, 0, 1)); rou[b] = np.where(l > .2, .62, rou[b]); met[b] = np.where(l > .2, 0, met[b])
def hand(P):
    u, v, w = P.T; B = body(P); back = sm(v, -.004, .016); parts = []; off = np.zeros(len(P)); m = np.full(len(P), LEATHER, np.int16)
    if not LEFT:
        h_, k_ = stones(P, far_('hand', P), 3); off = back*h_; m = np.where(back > .45, k_, LEATHER)
    else:
        dw = wind_back(P)+shut_(P); dent = .0012*rough_(P, 38, 3)-.0020*np.maximum(noise(P, 64, 6)-.35, 0)-scars(P, u-.10, w, 5, 9, .09); lips = .0026*np.exp(-((dw-.0036)/.0015)**2); groove = -.0024*np.exp(-(dw/.0017)**2); off = back*(.0012+dent+lips+groove); m = np.where(back > .45, np.where(dw < .0028, WIND, np.where(dw < .0056, WIRE, BAND)), LEATHER)
    palm = 1-sm(v, -.026, -.010); crease = lambda a, b, c, r: np.abs(np.hypot(u-a, w-b)-c)          # the lines of the palm are arcs
    lines = np.minimum(np.minimum(crease(.050, .118, .072, 0), crease(.255, .030, .098, 0)), crease(.300, -.012, .118, 0)); off = off+palm*(.0016*rough_(P, 46, 12)+.0008*noise(P, 120, 13)-.0030*np.exp(-(lines/.0034)**2))
    parts.append((B-off, m)); seam = np.hypot(np.maximum(np.abs(v+.010)-.0045, 0), np.maximum(np.abs(B-.0010)-.0024, 0))-.0016; parts.append((np.maximum(seam, u-.205), STRAP))          # the strap where back and palm meet
    def slab_(cu, cw, a, b, turn_, r, lift=.0030, seed=1, holes=2):
        c, s = np.cos(np.radians(turn_)), np.sin(np.radians(turn_)); p, q = (u-cu)*c+(w-cw)*s, -(u-cu)*s+(w-cw)*c; e = box(p, q, a, b, r)+.0010*rough_(P, 85, seed); o = lift+.0014*np.exp(-((e+.0036)/.0020)**4)+.0007*noise(P, 55, seed); d = np.maximum(np.maximum(rand(B-o, e, .0013), -(B-o)-.008), v+.012); g = np.hypot(np.abs(p)-a*.68, q if holes == 2 else np.abs(q)-b*.62); return pick((d, PAD), (np.maximum(np.maximum(B-o-.0024*np.sqrt(np.clip(1-(g/.0040)**2, 0, 1)), g-.0040), v+.012), RIVET))
    parts += [slab_(.082, .073, .036, .021, 38, .012, seed=31, holes=4), slab_(.082, -.068, .040, .017, -6, .010, seed=33, holes=4)]+[slab_(FING[i][0][0]-.030, FING[i][0][2]*.985, .0130, FING[i][3]*.70, -[0, 6, 1, -5, -12][i], .005, seed=34+i) for i in range(1, 5)]
    r = np.hypot(u-.128, w+.004); ring_ = np.hypot((r-.0255)/.0044, np.maximum(B+.001, 0)/.0042)-1; parts.append((np.maximum(np.maximum(ring_*.0042, v+.012), -(B+.010)), RING)); arm = sign(u, w)[1]          # the sign in the palm: a whirl of three arms, or the ring and the ember of a furnace
    eye = np.maximum(np.maximum(B-.0030+.0024*np.exp(-(arm/.0026)**4)*(r < .0205)-.0006*rough_(P, 90, 40), r-.0250), v+.012); parts.append((eye, np.where((arm < .0021) & (r < .0205), WIND if LEFT else LAVA, PAD)))          # the seat of the element in the palm
    for i in range(5):
        k, mm, t, wd, h, *_ = FING[i]
        if i:          # what lies over the knuckle: a block of basalt, on the first two with a steel stud; on the left a half ball in a ring
            turn_ = rot((0, 1, 0), np.degrees(np.arctan2(-KN[i][2], KN[i][0])))
            if LEFT: c = k-KN[i]*.043+UP*(h*.98+.003); dd = blob(P, c, (.0205, .0200, wd*.62), turn_); parts += [(dd-.0005*rough_(P, 50, 50+i), BOSS), (np.hypot(np.maximum(np.abs(dd-.0024)-.0010, 0), np.maximum(np.abs(B-.0025)-.0025, 0))-.0014, FRAME)]
            else:
                c = k-KN[i]*.0455+UP*(h*.98+.0045); dd = blob(P, c, (.0225, .0185, wd*.72), turn_)-(.0030*hewn(P, 48, 50+i)+.0010*rough_(P, 90, 55+i)); parts.append((np.maximum(dd, v-c[1]-.0150-.0012*rough_(P, 60, 58+i)), STONE))
                if i < 3: parts.append((np.linalg.norm((P-(c+UP*.0140))/A(1, .66, 1), axis=1)-.0100, HINGE))
    return pick(*parts)
def collar(i):
    """two rings round the ball of a knuckle, a shape of their own so that they stay round when the glove gets few triangles"""
    k, mm, t, wd, h, *_ = FING[i]; g = Seg(k-KN[i]*.030, k+KN[i]*.010, finger_up(i), wd*1.0, wd*1.0, h*1.0, h*1.0, 2.4)
    def f(P): q, th, d, *_ = g(P); return pick((hoop(q, d, .0275, .0150, .0072), RING if LEFT else FRAME), (hoop(q, d, .0165, .0110, .0088), HINGE if LEFT else STRAP))
    return f, k-wd*1.75, k+wd*1.75, g
# ---------------------------------------------------------------- the cuff and the strap round the wrist
def cone(P, grow=0.): t = np.clip(-P[:, 0]/.262, 0, 1); w = .080+.066*t**1.25+grow; h = .058+.056*t**1.25+grow; x, z = np.abs(P[:, 2])/w, np.abs(P[:, 1])/h; return ((x**2.3+z**2.3)**(1/2.3)-1)*np.minimum(w, h)*.93
def width(P): t = np.clip(-P[:, 0]/.262, 0, 1); return .080+.066*t**1.25
def lip(P): return -.262+.046*np.clip(1-(P[:, 1]+.02)/.12, 0, 1)+.016*(P[:, 2]/.14)**2
def cuff(P):
    u, v, w = P.T; C = cone(P); E = lip(P)-u; x, y = on_cuff(P)
    if not LEFT:
        off, m = stones(P, far_('cuff', P), 3)
    else:
        dv, df, dw = at(PIC.dwave, x, y)*PX, at(PIC.dfoam, x, y)*PX, at(PIC.dwind, x, y)*PX; st = at(PIC.soft, x, y); wl = wind_lines(P); dent = .0011*rough_(P, 38, 3)-.0012*np.maximum(noise(P, 64, 6)-.35, 0)
        wave = sm(-dv, -.0010, .0026)*.0058+np.clip(-dv/.05, 0, 1)*.0024+st*.0014; foam = sm(-df, -.0010, .0065)*(.0082+.0016*noise(P, 105, 77)); off = .0010+dent*(1-sm(-dv, 0, .003))+wave+foam+.0026*np.exp(-((wl-.0036)/.0015)**2)*(dv > .004)-.0024*np.exp(-(wl/.0017)**2)*(dv > .004); m = np.where(-df > -.0004, FOAM, np.where(-dv > .0004, np.where(st > .45, WIRE, WATER), np.where(wl < .0028, WIND, np.where(wl < .0056, WIRE, BAND))))
    out = np.maximum(np.maximum(C-off, E), u+.030); inner = np.maximum(cone(P, -.013), u+.196); shell = -melt(-out, inner, .004); m = np.where((C < -.007) | (inner > -.0045) & (C < -.009), DARK, m)
    rim = np.hypot(np.maximum(np.abs(C-.0015)-.0058, 0), np.maximum(np.abs(E+.0085)-.0065, 0))-.0044; rim = rim-.0008*rough_(P, 60, 60); a = np.arctan2(w/width(P), v/(width(P)*.75))/(2*np.pi)*26; g = np.hypot((a-np.round(a))*2*np.pi*.115/26, E+.0085); stud = np.maximum(C-.0117-.0032*np.sqrt(np.clip(1-(g/.0050)**2, 0, 1)), g-.0050); return pick((shell, m), (rim, RIM), (np.maximum(stud, -C), RIVET))
def spiral(cx, cy, r0, turns, start, hand_, n=40): s = np.linspace(0, 1, n); a = np.radians(start)+hand_*s*turns*2*np.pi; r = r0*(1-s)**.9+.0014; return np.stack([cx+r*np.cos(a), cy+r*np.sin(a)], 1)
def wind_back(P, cache={}):
    """the wind on the back of the hand: long lines from the wrist to the knuckles, each ends in a curl. (across, along) in metres"""
    if 'tree' not in cache:
        from scipy.interpolate import make_interp_spline; L = []
        for pts, curl in (([(-.090, .052), (-.056, .086), (-.014, .100), (.028, .092), (.052, .100)], (.0150, 1.30, 1)), ([(-.066, .043), (-.036, .066), (.000, .073), (.032, .062), (.056, .062)], (.0105, 1.20, 1)), ([(-.100, .084), (-.080, .112), (-.050, .126), (-.020, .124)], (.0120, 1.25, -1)), ([(.088, .100), (.078, .124), (.056, .141)], None), ([(.006, .044), (.032, .041), (.060, .038)], None)):
            p = np.array(pts, float); s = np.linspace(0, 1, len(p)); q = make_interp_spline(s, p, min(3, len(p)-1))(np.linspace(0, 1, 160)); L.append(q)
            if curl: r, turns, h = curl; d = q[-1]-q[-2]; d = d/np.hypot(*d); c = q[-1]+np.array([-d[1], d[0]])*h*r; L.append(spiral(*c, r, turns, np.degrees(np.arctan2(*(q[-1]-c)[::-1])), h))
        cache['tree'] = cKDTree(np.concatenate(L))
    return cache['tree'].query(P[:, [2, 0]], workers=2)[0]
def wind_lines(P, cache={}):
    """long lines of wind round the cuff, each ends in a curl. Worked out on the unrolled cuff: a = round it in metres, b = along it"""
    a = np.arctan2(P[:, 2]/width(P), P[:, 1]/(width(P)*.75))*.112; b = -P[:, 0]
    if 'tree' not in cache:
        from scipy.interpolate import make_interp_spline; L = []
        def flow(pts, curl=None):
            p = np.array(pts, float); s = np.linspace(0, 1, len(p)); q = make_interp_spline(s, p, 3)(np.linspace(0, 1, 160)); L.append(q)
            if curl: r, turns, h = curl; d = q[-1]-q[-2]; d = d/np.hypot(*d); nrm = np.array([-d[1], d[0]])*h; c = q[-1]+nrm*r; L.append(spiral(*c, r, turns, np.degrees(np.arctan2(*(q[-1]-c)[::-1])), h))
        for s in (0, 1):          # once for the back of the arm, once (turned) for the under side
            o = s*.352; f = lambda pts: [((x+o), y) for x, y in pts]
            flow(f([(-.150, .118), (-.105, .098), (-.050, .076), (.000, .070), (.040, .082)]), (.0165, 1.25, 1)); flow(f([(-.120, .128), (-.080, .112), (-.045, .098), (-.020, .096)]), (.0120, 1.2, 1)); flow(f([(.150, .105), (.118, .090), (.090, .068), (.060, .060)]), (.0110, 1.2, -1)); flow(f([(-.140, .072), (-.110, .062), (-.080, .056), (-.055, .054)]), (.0095, 1.15, -1)); flow(f([(.085, .118), (.105, .112), (.128, .116), (.150, .130)]))
        q = np.concatenate(L); q = np.concatenate([q, q-[.7037, 0], q+[.7037, 0]]); cache['tree'] = cKDTree(q)
    return cache['tree'].query(np.stack([a, b], 1), workers=2)[0]
def band(P):
    u, v, w = P.T; g = Seg(A(-.044, 0, 0), A(.018, 0, 0), UP, .0885, .0865, .0650, .0625, 2.35); t, th, d, X, arc, rho = g(P); L = g.L; seam = .0009*rough_(P, 60, 70)
    if LEFT:
        a = th/(2*np.pi)*22; gg = np.hypot((a-np.round(a))*2*np.pi*.0765/22, t-L*.52); return pick((rand(d-seam*.6, np.abs(t-L/2)-L/2, .004), BAND), (hoop(t, d, .0065, .0130, .0072), RING), (hoop(t, d, L-.0065, .0120, .0066), HINGE), (hoop(t, d, L*.52, .0245, .0030), BOSS), (np.maximum(d-.0030-.0030*np.sqrt(np.clip(1-(gg/.0044)**2, 0, 1)), gg-.0044), RIVET), *buckle(P, d, t, L))
    point = np.maximum(-u-.044-.040*np.clip(1-np.abs(w)/.070, 0, 1)*sm(v, .0, .02), u+.030); tongue = rand(np.abs(cone(P)-.0050)-.0050-seam, point, .003); trim = np.hypot(np.maximum(np.abs(cone(P)-.0070)-.0030, 0), point+.0030)-.0032
    a = th/(2*np.pi)*20; gg = np.hypot((a-np.round(a))*2*np.pi*.0765/20, t-L+.0085); parts = [(rand(d-seam-.0008*np.abs(np.sin(arc*160))*0, np.abs(t-L/2)-L/2, .004), STRAP), (hoop(t, d, .0050, .0115, .0070), STRAP), (hoop(t, d, L-.0085, .0190, .0062), FRAME), (np.maximum(d-.0058-.0030*np.sqrt(np.clip(1-(gg/.0044)**2, 0, 1)), gg-.0044), RIVET), (tongue, STRAP), (np.maximum(trim, -v), FRAME)]
    sur = lambda x: np.interp(x, [-.086, -.050, -.044, -.030, .020], [.0800, .0790, .0755, .0690, .0665]); hgt = v-sur(u); x_, z_ = u+.0135, np.abs(w); sh = np.maximum(np.abs(x_)-.0155, z_*.87+np.maximum(-x_, 0)*.5-.0135)          # a shield, point towards the arm
    parts += [(np.maximum(rand(sh, hgt-.0060-.0010*np.clip(1-np.abs(sh+.0016)/.0016, 0, 1), .0016), -hgt-.008), FANG), (np.maximum(np.maximum(sh+.0036, hgt-.0088-.0030*np.clip(-(sh+.0036)/.006, 0, 1)), -hgt-.004), GLASS)]
    for j in range(5): c = A(-.0335-.0088*j, 0, 0); r = (.0078-.0004*j, .0046, .0050-.0004*j); c[1] = sur(c[0])+.0022; parts.append((blob(P, c, r, rot((0, 1, 0), 34 if j % 2 else -34)), CORD))
    parts.append((blob(P, A(-.0790, sur(-.0790)+.0015, 0), (.0062, .0048, .0052)), CORD)); return pick(*parts, *buckle(P, d, t, L))
def buckle(P, d, t, L):
    """on the under side of the wrist: a strap end with a buckle"""
    u, v, w = P.T; c = A(L*.50-.044, 0, .012); p, q = u-c[0], w-c[2]; low = v+.02; strap = np.maximum(rand(np.abs(d-.0050)-.0026, box(p, q+.010, .0135, .058, .008), .0016), low); fr = np.maximum(np.hypot(np.maximum(np.abs(box(p, q, .0195, .0165, .006))-.0010, 0), d-.0085)-.0028, low); pin_ = np.maximum(np.hypot(np.abs(p), d-.0105)-.0021, np.maximum(np.abs(q-.002)-.0175, low)); return (strap, STRAP), (fr, RIVET), (pin_, RIVET)
def ball(i, half): k, m, t, w, h, w2, h2 = FING[i]; c = k if half == 'a' else m; r = min(w, h)*(.92 if half == 'a' else .84); return lambda P: ((np.linalg.norm(P-c, axis=1)-r-.0010*rough_(P, 60, 80+i), np.full(len(P), BALL, np.int16))), c-r*1.25, c+r*1.25, Seg(c-A(r, 0, 0), c+A(r, 0, 0), UP, r, r, r, r, 2.), 1 if half == 'a' else 2+2*i
# ---------------------------------------------------------------- how each thing is painted
c_ = lambda *a: np.array(a, float); mix_ = lambda a, b, t: a+(b-a)*(t[:, None] if np.ndim(t) == 1 else t)
PAL = {STEEL: (c_(.140, .137, .143), .90, .34), FRAME: (c_(.225, .216, .214), .90, .34), RIVET: (c_(.245, .180, .130), .90, .38), RING: (c_(.190, .136, .098), .88, .40), LEATHER: (c_(.112, .073, .053), 0, .78), STONE: (c_(.078, .075, .078), .12, .52), LAVA: (c_(1., .42, .07), 0, .60), PAD: (c_(.172, .165, .164), .88, .38), DARK: (c_(.040, .034, .032), 0, .90), BALL: (c_(.110, .085, .075), 0, .70), WATER: (c_(.06, .30, .29), .2, .3), FOAM: (c_(.8, .77, .68), 0, .5), WIND: (c_(1., .42, .07), 0, .6), WIRE: (c_(.5, .5, .5), .9, .4), HINGE: (c_(.240, .230, .226), .92, .32), STRAP: (c_(.150, .096, .074), 0, .70), BAND: (c_(.2, .19, .19), .85, .5), BOSS: (c_(.3, .29, .29), .9, .4), RIM: (c_(.205, .185, .178), .85, .44), FANG: (c_(.400, .385, .370), .92, .32), GLASS: (c_(.210, .050, .015), 0, .16), CORD: (c_(.360, .265, .140), .90, .38)} if not LEFT else {
       STEEL: (c_(.160, .168, .186), .90, .32), FRAME: (c_(.285, .290, .302), .92, .30), RIVET: (c_(.310, .262, .178), .92, .36), RING: (c_(.240, .203, .140), .88, .40), LEATHER: (c_(.118, .078, .054), 0, .78), STONE: (c_(.3, .3, .3), .9, .4), LAVA: (c_(.35, .95, .92), 0, .5), PAD: (c_(.190, .196, .212), .90, .36), DARK: (c_(.034, .036, .038), 0, .90), BALL: (c_(.050, .150, .155), 0, .50), WATER: (c_(.026, .205, .208), .10, .26), FOAM: (c_(.800, .770, .690), 0, .46), WIND: (c_(.200, .770, .750), 0, .50), WIRE: (c_(.470, .475, .470), .92, .34), HINGE: (c_(.300, .305, .315), .92, .30), STRAP: (c_(.140, .090, .062), 0, .70), BAND: (c_(.135, .145, .165), .90, .34), BOSS: (c_(.255, .262, .280), .94, .24), RIM: (c_(.222, .190, .134), .86, .42), FANG: (c_(.6, .6, .6), .9, .34)}
def squeeze(c, top=.34): l = c.mean(-1, keepdims=True); return c*np.minimum(1, top*(1-np.exp(-l/top*1.25))/np.maximum(l, 1e-3))          # painted reflections taken back
def grey(c): w = np.clip((c[:, 0]-c[:, 2]-.035)/.06, 0, 1); return mix_(c, c.min(1, keepdims=True)*c_(1.04, 1., .99), w)          # stray strokes of light in the drawn stones are left out: the lava paints its own
# finger: knuckle, middle joint, far ring, tip in the drawing, half widths there
DRAWN = [((410, 585), (375, 555), None, (285, 480), 42), ((548, 452), (519, 332), (495, 226), (468, 111), 44), ((664, 425), (664, 296), (664, 168), (665, 41), 50), ((783, 452), (809, 332), (835, 222), (858, 110), 45), ((868, 500), (930, 437), (975, 378), (1018, 293), 41)] if not LEFT else [((925, 590), (952, 552), None, (1035, 465), 44), ((770, 462), (791, 348), (808, 252), (822, 113), 46), ((658, 450), (658, 327), (660, 212), (656, 61), 50), ((548, 470), (532, 365), (512, 262), (487, 122), 47), ((448, 520), (405, 445), (380, 382), (340, 292), 41)]
def patch(i, half, T, X):
    if i == 0 and half == 'a': i, X = 3, -X          # its own first plate is hidden behind the hand in the drawing
    k, m, r, t, hw = DRAWN[i]; k, m, t = map(lambda q: np.array(q, float), (k, m, t)); r = np.array(r, float) if r else (m+t)/2; X = np.clip(X, -1, 1)*.70
    if half == 'a': a, b, s = k, m, .17+.66*np.clip(T, 0, 1)
    else: up = T > .47; s = np.where(up, .14+.66*np.clip((T-.5)/.5, 0, 1), .16+.68*np.clip(T/.45, 0, 1)); a, b = np.where(up[:, None], r, m), np.where(up[:, None], t, r)
    d = unit(b-a) if half == 'a' else unit(b-a); p = a+(b-a)*s[:, None]; n = np.stack([d[..., 1], -d[..., 0]], -1)*(1 if not LEFT else -1); q = p+n*(hw*X)[:, None]; return at(PIC.I, q[:, 0], q[:, 1])
def paint(name, m, P, N, wear, free, i=None, half=None, seg=None):
    col = np.zeros((len(P), 3)); met = np.zeros(len(P)); rou = np.zeros(len(P)); glow = np.zeros(len(P)); n1 = noise(P, 24, 1)*.5+noise(P, 62, 2)*.3+noise(P, 150, 3)*.2; n2 = noise(P, 330, 4)*.55+noise(P, 720, 5)*.45; pit = np.clip(noise(P, 190, 6)*1.6-.55, 0, 1)
    for k in np.unique(m): a = m == k; c, me, ro = PAL[int(k)]; col[a] = c; met[a] = me; rou[a] = ro
    metal = np.isin(m, [STEEL, FRAME, RIVET, RING, PAD, HINGE, WIRE, BAND, BOSS, RIM, FANG, CORD]); hide = np.isin(m, [LEATHER, STRAP]); col *= (1+.26*n1+.16*n2)[:, None]
    a = m == STEEL
    if a.any() and i is not None: t, th, d, X, *_ = seg(P[a]); c = squeeze(patch(i, half, t/seg.L, X), .52); col[a] = mix_(col[a], c*.98+.010, .80)
    if name == 'hand':
        a = np.isin(m, [STONE, LAVA, BAND]) & (P[:, 1] > -.012)
        if a.any():
            x, y = on_hand(P[a]); c = at(PIC.I if LEFT else PIC.stone, x, y); k = m[a]
            if LEFT: col[a] = mix_(col[a], squeeze(at(PIC.calm, x/2, y/2), .46)+.012, .62)
            else: fire = at(PIC.I, x, y); heat = np.clip(-far_('hand', P[a])/.0062, 0, 1); lava(col, glow, rou, a, k == LAVA, fire, heat, P); s = np.nonzero(a)[0][k == STONE]; col[s] = mix_(col[s], squeeze(grey(c[k == STONE]), .24)*.92+.010, .55)
        a = m == BOSS
        if a.any():          # the half balls carry the painted ones of the drawing
            q = P[a]; j = np.argmin([np.hypot(q[:, 0]-(FING[i_][0]-KN[i_]*.043)[0], q[:, 2]-(FING[i_][0]-KN[i_]*.043)[2]) for i_ in range(1, 5)], 0); C_ = np.array([FING[i_][0]-KN[i_]*.043 for i_ in range(1, 5)])[j]; D_ = np.array([(765, 520), (664, 520), (765, 520), (664, 520)], float)[j]; r_ = np.array([FING[i_][3]*.62 for i_ in range(1, 5)])[j]
            c = at(PIC.I, D_[:, 0]+(q[:, 2]-C_[:, 2])/r_*34, D_[:, 1]-(q[:, 0]-C_[:, 0])/.0205*36); col[a] = mix_(col[a], squeeze(c, .55)*1.05+.02, .66)
    if name == 'cuff':
        a = np.isin(m, [STONE, LAVA, BAND, WATER, FOAM]); x, y = on_cuff(P[a]); k = m[a]; c = at(PIC.I if LEFT else PIC.I2, x, y)
        if LEFT:
            s = np.nonzero(a)[0]; b = k == BAND; col[s[b]] = mix_(col[s[b]], squeeze(at(PIC.calm, x[b]/2, y[b]/2), .46)+.012, .58); w = k == WATER; col[s[w]] = mix_(col[s[w]], c[w]*c_(.50, .60, .63), .84); f = k == FOAM; col[s[f]] = mix_(col[s[f]], squeeze(c[f], .95)*c_(.98, .95, .88), .55); st = m == WIRE; dv = np.zeros(len(P)); inwave = at(PIC.dwave, *on_cuff(P[st])) < 1; j = np.nonzero(st)[0][inwave]; col[j] = c_(.42, .62, .60); met[j] = .2; glow[j] = .20
        else:
            c0 = at(PIC.stone2, x, y); lava(col, glow, rou, a, k == LAVA, c, np.clip(-far_('cuff', P[a])/.0062, 0, 1), P); s = np.nonzero(a)[0][k == STONE]; col[s] = mix_(col[s], squeeze(grey(c0[k == STONE]), .24)*.92+.010, .55)
    a = m == LAVA
    if a.any() and name not in ('cuff', 'hand') or (a & (P[:, 1] < -.012)).any() and name == 'hand': b = a & (P[:, 1] < -.012) if name == 'hand' else a; col[b] = c_(.98, .37, .05)*(1+.3*n1[b, None]); glow[b] = .9
    a = m == WIND; glow[a] = .86; col[a] = PAL[WIND][0]*(1+.12*n1[a, None])
    a = m == BALL
    if a.any(): e, w_, _ = cells(P[a]+.003*np.stack([noise(P[a], 70, s) for s in (7, 8, 9)], 1), 85., 31+(i or 0)); v = np.clip(1-e/.0028, 0, 1); hot = c_(.98, .36, .045) if not LEFT else c_(.17, .74, .73); col[a] = mix_(col[a], hot, np.clip(v*1.3, 0, 1)); glow[a] = np.clip(v*1.2, .06, 1)*.95; rou[a] = .6
    # wear: bright metal on the edges, soot and salt in the hollows, scratches along the plates
    if not LEFT and i is not None: a = m == RIVET; col[a] = c_(.215, .208, .206)*(1+.2*n1[a, None])
    lit = glow > .25; ed = np.clip(wear*1.9-.44+.26*n1+.20*n2, 0, 1)*~lit; deep = np.clip(-wear*1.2-.12+.25*n1, 0, 1)*~lit; shut = np.clip((.62-free)*1.7, 0, 1)*~lit
    a = metal; bare = (c_(.560, .530, .500) if not LEFT else c_(.600, .602, .602)); warm = np.isin(m, [RIVET, RING, RIM] if LEFT else [RIVET, RING] if i is None else [RING]); bare = np.where(warm[:, None], c_(.400, .300, .210) if not LEFT else c_(.420, .365, .255), bare); col[a] = mix_(col, bare, ed*.75)[a]; rou[a] = (rou-.10*ed+.22*np.maximum(deep, shut)+.10*pit+.07*n2)[a]; soot = c_(.055, .046, .042) if not LEFT else c_(.075, .083, .088); col[a] = mix_(col, soot, np.clip(.72*np.maximum(deep, shut*.85)+.16*pit, 0, .9))[a]
    if LEFT: green = np.clip(np.maximum(deep*1.2, shut)*1.1+.55*n1-.18, 0, 1)*np.where(warm | (m == BAND) | (m == STEEL), 1., .5); col[a] = mix_(col, c_(.165, .345, .315), green*np.where(warm, .70, .30))[a]; met[a] = (met*(1-.45*green))[a]
    else: rust = np.clip(shut*1.0+.7*n1-.30, 0, 1); col[a] = mix_(col, c_(.260, .130, .070), rust*.42)[a]
    if hide.any(): e, w_, _ = cells(P[hide]*A(1, 1, .8), 210., 91); col[hide] *= (.62+.38*np.clip(e/.0011, 0, 1)+.10*(w_-.5))[:, None]
    a = hide; col[a] = mix_(mix_(col, c_(.245, .160, .105), ed*.55), c_(.050, .034, .028), np.clip(np.maximum(deep, shut)*.85, 0, .9))[a]; rou[a] = (rou+.06*n2)[a]
    a = m == STONE; col[a] = mix_(mix_(col, c_(.300, .286, .280), np.clip(ed*1.3-.25, 0, 1)*.70), c_(.036, .032, .032), np.clip(np.maximum(deep, shut)*.65, 0, .9))[a]; rou[a] = (rou+.08*n2-.10*ed)[a]
    if not LEFT and name in ('hand', 'cuff'): near_ = m == STONE; b = np.nonzero(near_)[0]; q = P[b]; far = far_(name, q); over = np.where(q[:, 1] > -.012, 1., 0 if name == 'hand' else 1.); line = np.exp(-((far-.0056)/.0016)**2)*np.clip(.55+1.0*n1[b]+.5*n2[b], 0, 1)*np.clip(1.3-shut[b]*1.5, 0, 1)*over; col[b] = mix_(col[b], c_(.430, .412, .395), .60*line); g = np.exp(-np.maximum(far, 0)/.0030)*(1-.4*ed[b])*over; col[b] = col[b]+g[:, None]*c_(.46, .130, .020)*.62; glow[b] = np.maximum(glow[b], .34*g)
    a = np.isin(m, [WATER, FOAM]); col[a] = mix_(col, c_(.060, .075, .070), np.clip(np.maximum(deep, shut)*.75+.30*pit*(m == FOAM), 0, .85))[a]; rou[a] = (rou+.10*n2+.2*shut)[a]
    if name == 'hand': seal(col, glow, rou, met, P, m, n1)
    return np.clip(col, .008, 1), np.clip(rou, .16, 1), np.clip(met, 0, 1), np.clip(glow, 0, 1)
def relief(col, glow, N, M, tight, m, wear):
    """the few triangles of the game cannot show the small forms, so their light and shade go into the picture, as if light came from the finger tips and from above"""
    L = unit(np.stack([np.full(len(M), .70), .60*np.tanh(M[:, 1]*3), np.full(len(M), .20)], 1)); rock = m == STONE; d = np.clip(((N-M)*L).sum(1)*np.where(rock, 1.9, np.where(np.isin(m, [LEATHER, STRAP]), 1.5, 1.)), -.95, .95); hot = np.clip(1.25-glow*2.5, 0, 1); k = (1+np.where(d > 0, .85, .80)*d*hot)*(1-np.where(rock, .80, .35)*sm(-wear, .20, .56)*hot)*(1+np.where(rock, .55, 0)*sm(wear, .42, .82)*hot); shut = np.clip((.86-tight)/.60, 0, 1)*hot; return np.clip(k, .22, 1.8)*(1-.72*shut), np.maximum(d, 0)*.020*hot
def lava(col, glow, rou, a, k, fire, heat, P): s = np.nonzero(a)[0][k]; c = fire[k]; h = heat[k]; n = noise(P[s], 60, 41)*.5+noise(P[s], 140, 42)*.5; l = np.clip((np.maximum(c[:, 0]*.75, .25+.6*h)+.16*n)*(.42+.58*sm(h, 0, .42)), 0, 1); ramp = np.stack([np.interp(l, [0, .25, .5, .75, 1], q) for q in ([.10, .40, .84, .98, 1.], [.02, .055, .18, .335, .51], [.01, .01, .012, .034, .10])], 1); col[s] = mix_(ramp, c, .35); glow[s] = np.clip(l*1.15-.05, .1, 1); rou[s] = .62
# ---------------------------------------------------------------- all together
class Piece: pass
def pieces():
    out = []
    def put(name, f, lo, hi, seg, bone, cell=1., share=1., **k): p = Piece(); p.name, p.f, p.lo, p.hi, p.seg, p.bone, p.cell, p.share = name, f, lo, hi, seg, bone, CELL*cell, share; p.i, p.half = k.get('i'), k.get('half'); out.append(p)
    put('cuff', cuff, A(-.285, -.16, -.19), A(-.02, .16, .19), Seg(A(0, 0, 0), A(-.27, 0, 0), UP, .080, .146, .058, .114, 2.3), 0, 1.05); put('band', band, A(-.10, -.10, -.13), A(.04, .10, .13), Seg(A(-.044, 0, 0), A(.018, 0, 0), UP, .0885, .0865, .0650, .0625, 2.35), 0); put('hand', hand, A(-.05, -.11, -.19), A(.27, .09, .19), Seg(A(-.032, 0, 0), A(.200, .004, -.010), UP, .076, .126, .052, .046, 3.), 1)
    for i in range(5):
        f, lo, hi, g = collar(i); put(f'col{i}', f, lo, hi, g, 1, .92)
        for h in 'ab': f, lo, hi, g, b = finger(i, h); put(f'f{i}{h}', f, lo, hi, g, b, .92, i=i, half=h)
        for h in 'ab': f, lo, hi, g, b = ball(i, h); put(f'ball{i}{h}', f, lo, hi, g, b, 1.3, .55, i=i, half=h)
    return out
def chart(p, V, N, flat=0):
    """where a point lies in the picture of its piece: a round it (0 to 1), b along it in metres, and how far out it is"""
    t, th, d, X, arc, rho = p.seg(V); y = p.seg.R[:, 1]; cap = np.clip(.86-rho, 0, 1)*min(p.seg.w[1], p.seg.h[1])*(1-sm(flat, 0, .25)); return th/(2*np.pi)+.5, t+np.where(N@y > 0, 1, -1)*cap-(d*sm(t, .195, .225) if p.name == 'cuff' else 0), d
def plan(p):
    """into the picture the palm goes as seen from straight below: else the flanks of its plates and of the seal would lie upon the leather behind them"""
    from scipy.ndimage import gaussian_filter as gf, distance_transform_edt as edt, map_coordinates as mc, binary_closing, binary_erosion
    V, N = p.V, p.N; h = .0025; n = 116; lo = A(-.045, -.145); q = (V[:, 1] < -.006) & (N[:, 1] < -.5) & (p.f(V)[1] == LEATHER); i = np.clip(((V[q][:, [0, 2]]-lo)/h).astype(int), 0, n-1); s, c = np.zeros((n, n)), np.zeros((n, n)); np.add.at(s, (i[:, 0], i[:, 1]), V[q, 1]); np.add.at(c, (i[:, 0], i[:, 1]), 1)
    has = c > 0; y = s/np.maximum(c, 1); j = edt(~has, return_distances=False, return_indices=True); y = gf(y[j[0], j[1]], 2.2); g = np.hypot(*np.gradient(y, h)); w = gf(binary_erosion(np.pad(binary_closing(np.pad(has, 12), iterations=10), 0)[12:-12, 12:-12], iterations=2)*(1-sm(g, 1.4, 2.4)), 1.2); at_ = ((V[:, [0, 2]]-lo)/h-.5).T; y0, w = mc(y, at_, order=1, mode='nearest'), mc(w, at_, order=1, mode='constant')
    w = w*(1-sm(V[:, 1]-y0, .010, .016))*sm(-V[:, 1], .004, .010); Q = V.copy(); Q[:, 1] += w*(y0-V[:, 1]); say('palm laid flat for the picture:', int((w > .5).sum()), 'points, moved by at most', round(float(np.abs(Q-V).max()), 4)); return Q, w
def pack_(sizes, S, pad_=5):
    """charts on shelves, as big as they fit"""
    order = sorted(range(len(sizes)), key=lambda i: -sizes[i][1])
    def lay(k):
        x = y = pad_; hrow = 0; at_ = {}
        for i in order:
            w, h = int(sizes[i][0]*k)+1, int(sizes[i][1]*k)+1
            if w > S-2*pad_: return None
            if x+w+pad_ > S: x = pad_; y += hrow+pad_; hrow = 0
            if y+h+pad_ > S: return None
            at_[i] = (x, y, w, h); x += w+pad_; hrow = max(hrow, h)
        return at_
    lo, hi = 100., 20000.
    for _ in range(40): mid = (lo+hi)/2; (lo, hi) = (mid, hi) if lay(mid) else (lo, mid)
    return lo, lay(lo)
def calm_light(base, gl, boxes):
    """where a ledge hangs over the lava the picture flickers between both: single specks of light, or of dark in the light, take what lies around them"""
    from scipy.ndimage import median_filter as med
    base, gl = base.copy(), gl.copy()
    if LEFT: return base, gl
    for x, y, w, h in boxes:
        s = np.s_[y:y+h, x:x+w]; g = gl[s]; k = med(g, 9); odd = np.abs(g-k) > .30; b = base[s]; q = np.stack([med(b[..., c], 9) for c in range(3)], -1); b[odd] = q[odd]; g[odd] = k[odd]; base[s] = b; gl[s] = g; say('specks calmed', round(float(odd.mean()), 4))
    return base, gl
def make(names=None):
    ps = [p for p in pieces() if names is None or p.name in names]; store = f'mesh_{"l" if LEFT else "r"}{"_q" if QUICK else ""}.pkl'; again = '--paint' in sys.argv and names is None and os.path.exists(store)          # --paint: the shapes as they were, only the colours anew
    if again: old, free, wear = pickle.load(open(store, 'rb'))
    for p in ps:
        if again: p.V, p.F, p.N = old[p.name]; continue
        V, F = surface(lambda P: p.f(P)[0], p.lo, p.hi, p.cell); V, F = largest(V, F, .02); p.V, p.F = V, F; p.N = normals(V, F); say(p.name, len(F))
    total = sum(len(p.F) for p in ps)
    for p in ps:
        if total > MOST and not again: I = node('near', [int(len(p.F)*MOST/total*.985)], p.V.astype(np.float32), p.N.astype(np.float32), p.F.astype(np.uint32).ravel())[0]; u = np.unique(I); mp = np.zeros(len(p.V), int); mp[u] = np.arange(len(u)); p.V, p.N, p.F = p.V[u], p.N[u], mp[I]
    V = np.concatenate([p.V for p in ps]); o = np.cumsum([0]+[len(p.V) for p in ps]); F = np.concatenate([p.F+o[i] for i, p in enumerate(ps)]); N = np.concatenate([p.N for p in ps]); say('all', len(V), 'points', len(F), 'triangles')
    if not again:
     L = links(F, len(V)); R = Rays(V, F); free = np.clip(soften(L, openness(V, unit(soften(L, N, 2)), R, 48, .10, .0015), 2), 0, 1); wear = soften(L, worn(V, F, N, L, (.0030, .0075)), 1); say('hollows and edges measured'); names is None and pickle.dump(({p.name: (p.V, p.F, p.N) for p in ps}, free, wear), open(store, 'wb'))
    L = links(F, len(V)); K_ = np.concatenate([np.full(len(p.V), n) for n, p in enumerate(ps)]); near, num = low.low_hand(V, F, N, K_, [p.name for p in ps], np.concatenate([(p.f(p.V)[1] != LEATHER)*1. if p.name == 'hand' else np.zeros(len(p.V)) for p in ps])); M = unit(soften(L, low.big_form(V, F, N, K_, near), 2)); i_ = next((n for n, p in enumerate(ps) if p.name == 'hand'), None)
    if i_ is not None: k_ = K_ == i_; ps[i_].plan = plan(ps[i_]); w_ = .8*ps[i_].plan[1][:, None]; M[k_] = unit(M[k_]*(1-w_)+A(0, -1, 0)*w_)          # in the palm all look straight out: whoever lays the picture on the few triangles must not look at the plates aslant
    tight = soften(L, openness(V, unit(soften(L, N, 1)), Rays(V, F), 32, .016, .0009), 1); say('few triangles', len(near), num, 'narrow hollows %.2f' % (tight < .5).mean())
    sizes = []; W3 = []
    for n, p in enumerate(ps):
        a, b, d = chart(p, p.V, p.N); (a, b) = (lambda Q, w: chart(p, Q, p.N, w)[:2])(*p.plan) if p.name == 'hand' else (a, b);          # the hollow of the palm is no end of the piece
        c = np.stack([a[p.F], b[p.F]], -1); wide = np.ptp(c[..., 0], axis=1) > .5; c[..., 0] += (wide[:, None] & (c[..., 0] < .5)); r = (p.seg.w[0]+p.seg.w[1]+p.seg.h[0]+p.seg.h[1])/4*2*np.pi*(1.03 if p.name != 'hand' else 1.12); m = p.f(p.V)[1]; p.inner = (m[p.F] == DARK).all(1); p.c = c; p.d = d; p.round = r; ou = ~p.inner; lo, hi = c[ou, :, 1].min(), c[ou, :, 1].max(); p.lo_b = lo; p.a1 = c[ou, :, 0].max(); sizes.append((r*p.a1*p.share, (hi-lo)*p.share))
        if p.inner.any(): p.in_ = len(ps); lo2, hi2 = c[p.inner, :, 1].min(), c[p.inner, :, 1].max(); p.lo_in = lo2; p.a1in = c[p.inner, :, 0].max(); p.size_in = (r*p.a1in*.3, (hi2-lo2)*.3)
    extra = [p for p in ps if p.inner.any()]; k, at_ = pack_(sizes+[p.size_in for p in extra], S); say('texture', S, ':', round(1000/k, 2), 'mm for each of its points')
    base = np.zeros((S, S, 3), np.float32); lum = np.ones((S, S, 2), np.float32); lum[..., 1] = 0; mr = np.zeros((S, S, 3), np.float32); gl = np.zeros((S, S), np.float32); fuzz = np.zeros((S, S), bool); have = np.zeros((S, S), bool); C = []; o_ = np.cumsum([0]+[len(p.V) for p in ps])
    for n, p in enumerate(ps):
        UV = np.zeros((len(p.F), 3, 2)); jobs = [(~p.inner, at_[n], p.lo_b, p.share)]
        if p.inner.any(): jobs.append((p.inner, at_[len(ps)+extra.index(p)], p.lo_in, .3))
        for sel, (x0, y0, w, h), lo, share in jobs:
            c = p.c[sel]; q = np.stack([c[..., 0]*p.round*share*k+x0, (c[..., 1]-lo)*share*k+y0], -1); UV[sel] = q; T = np.concatenate([q, p.d[p.F[sel]][..., None]*50], -1).reshape(-1, 3); r2 = Rays(T, np.arange(len(T)).reshape(-1, 3)); gx, gy = np.meshgrid(np.arange(x0-3, min(x0+w+4, S)), np.arange(y0-3, min(y0+h+4, S))); gx, gy = gx.ravel(), gy.ravel(); hit, _, b1, b2 = r2.cast(np.stack([gx+.5, gy+.5, np.full(len(gx), 60.)], 1), np.broadcast_to(A(0, 0, -1), (len(gx), 3))); ok = hit >= 0; tri = np.nonzero(sel)[0][hit[ok]]; B = np.stack([1-b1-b2, b1, b2], 1)[ok]; f = p.F[tri]; g = o_[n]; P_ = np.einsum('nk,nkj->nj', B, p.V[f]); N_ = unit(np.einsum('nk,nkj->nj', B, p.N[f])); we = (B*wear[g+f]).sum(1); fr = (B*free[g+f]).sum(1); M_ = unit(np.einsum('nk,nkj->nj', B, M[g+f])); ti = (B*tight[g+f]).sum(1); gx, gy = gx[ok], gy[ok]
            if p.name == 'hand': r_ = np.hypot(P_[:, 0]-.128, P_[:, 2]+.004); s_ = (P_[:, 1] < -.012) & (r_ < .0305); N_[s_] = M_[s_]; ti[s_] = 1; we = np.where(s_ & (r_ < .0215), 0, we)          # the seal brings its own light and shade
            for ix in np.array_split(np.arange(len(gx)), len(gx)//250000+1): m = p.f(P_[ix])[1]; col, rou, met, glo = paint(p.name, m, P_[ix], N_[ix], we[ix], fr[ix], p.i, p.half, p.seg); lum[gy[ix], gx[ix]] = np.stack(relief(col, glo, N_[ix], M_[ix], ti[ix], m, we[ix]), 1); fuzz[gy[ix], gx[ix]] = np.isin(m, [WIND, WIRE, FOAM, WATER]) if LEFT else (m == STONE); base[gy[ix], gx[ix]] = col; mr[gy[ix], gx[ix], 1] = rou; mr[gy[ix], gx[ix], 2] = met; gl[gy[ix], gx[ix]] = glo
            have[gy, gx] = True
        C.append(UV); say('painted', p.name)
    from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as soft_, median_filter as med, binary_dilation as wide
    w = have.astype(np.float32); calm = lambda q, s: soft_(q*w, s)/np.maximum(soft_(w, s), 1e-4); fz = wide(fuzz, iterations=3) & have; k = S/2048
    if LEFT: q = np.stack([med(base[..., c], 3) for c in range(3)], -1); base = np.where(fz[..., None], q, base); g = calm(gl, .7*k); gl = np.where(fz, g, gl)          # the silver along the wind lines: one clean edge instead of a comb
    lum = np.stack([np.where(fz, calm(lum[..., c], 1.25*k), calm(lum[..., c], .55*k)) for c in range(2)], -1); base = np.clip(base*lum[..., :1]+lum[..., 1:], .006, 1).astype(np.float32); say('light and shade laid on')
    j = edt(~have, return_distances=False, return_indices=True); base, mr, gl = base[j[0], j[1]], mr[j[0], j[1]], gl[j[0], j[1]]; base, gl = calm_light(base, gl, [at_[n] for n, p in enumerate(ps) if p.name in ('hand', 'cuff')]); C = np.concatenate(C); uv = np.stack([C[..., 0]/S, 1-C[..., 1]/S], -1); first = np.zeros(len(V), int); first[F.ravel()] = np.arange(F.size); pt = C.reshape(-1, 2)[first]; ix = np.clip(pt.astype(int), 0, S-1); col, rou, met, glow = base[ix[:, 1], ix[:, 0]], mr[ix[:, 1], ix[:, 0], 1], mr[ix[:, 1], ix[:, 0], 2], gl[ix[:, 1], ix[:, 0]]
    K = np.concatenate([np.full(len(p.V), n) for n, p in enumerate(ps)]); W = np.zeros((len(V), 12), np.float32); W[np.arange(len(V)), np.array([p.bone for p in ps])[K]] = 1; flip = A(1, 1, 1) if LEFT else A(-1, 1, 1); V = V*flip; N = N*flip; M = M*flip; near = near if LEFT else near[:, ::-1]; F, uv = (F, uv) if LEFT else (F[:, ::-1], uv[:, ::-1]); J = np.array([q*flip for f in FING for q in f[:2]]); bend = []
    for i in range(5):
        kn, mj, t = (q*flip for q in FING[i][:3]); d = unit(t-kn); ax = unit(np.cross(d, A(0, -1, 0))) if i else unit(A(.830, .121, -.545)*(A(1, 1, 1) if LEFT else A(1, -1, -1))); bend.append((*ax, 75., 85.) if i else (*ax, 39., 45.))          # the thumb's axis is worked out in the notes below: closed, it lies on the forefinger without cutting into it
    return dict(V=V, F=F, N=N, M=M, near=near, C=uv, base=base, mr=mr, gl=gl, col=col, rou=rou, met=met, glow=glow, W=W, joints=J, bend=np.array(bend), tris=3300, piece=K, names=[p.name for p in ps], open=free, worn=wear)
if __name__ == '__main__':
    r = make(); side = 'l' if LEFT else 'r'; out = f'glove_{side}{"_q" if QUICK else ""}.pkl'; pickle.dump(r, open(out, 'wb')); say('saved', out, len(r['F']), 'triangles', r['V'].min(0).round(3), r['V'].max(0).round(3)); Image.fromarray(np.uint8(np.clip(r['base'], 0, 1)*255)).resize((1024, 1024), Image.LANCZOS).save(f'atlas_{side}.jpg', quality=88)
