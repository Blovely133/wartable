"""The last hand of paint on both gauntlets, worked out at every single point of the game's picture (dress.py calls it): stone with its broken edges and the lava between, dark polished steel with raised silver lines, rings, rivets, plates, leather.
The picture of the sculpt is coarser than that and thrown together from the nearest points, so rims and rings came out ragged and soft. Only the seal in the palm still comes from the sculpt; lava and wave follow the lines of the two approved drawings (gen/bones), rolled round hand and cuff.
Everything is a function of the place on the hand, so no seam of the picture can show. Hand space as in glove.py (the right one mirrored): u along the fingers, v out of the back, w towards the thumb. Colours as the eye sees them, 0 to 1; shine: up to .47, over .5 it glows"""
import os, pickle, numba as nb; from shapes import *; from fast import noise, cells, hewn, hash1, hs; from fingers import FING, UP, finger_up; from scipy.spatial import cKDTree; from scipy.interpolate import make_interp_spline; import turned
sm = lambda x, a, b: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1)); col = lambda *v: np.array(v, float)[None]; mix = lambda a, b, t: a+(b-a)*(t[:, None] if np.ndim(t) == 1 else t); line = lambda x, r: np.exp(-(x/r)**2); PX = .00068
KN = [unit(FING[i][1]-FING[i][0]) for i in range(5)]; SILVER, IRON, GOLD, LEATHER = col(.560, .565, .560), col(1., .985, .975), col(.300, .236, .138), col(.150, .108, .080)
class At:
    """places on the skin: P, the way they look (N, and G as the flat triangle does), and three grains of noise"""
    def __init__(s, P, N, G): s.P, s.N, s.G = P, unit(N), G; s.u, s.v, s.w = P.T; s.n1, s.n2, s.n3 = noise(P, 34, 3), noise(P, 150, 4), noise(P, 420, 5); s.L = unit(np.stack([np.full(len(P), .70), .60*np.tanh(3*s.N[:, 1]), np.full(len(P), .20)], 1))
    def of(s, m): o = At.__new__(At); [setattr(o, k, v[m]) for k, v in s.__dict__.items()]; return o
    def tilt(s, h, q=.0008):
        """how much more (or less) light a relief h(P) catches than the smooth skin, as if it came from the finger tips and from above"""
        t = unit(np.cross(s.N, np.where(np.abs(s.N[:, :1]) < .8, A(1, 0, 0), A(0, 1, 0)))); b = np.cross(s.N, t); g = lambda e: ((h(s.P+q*e)-h(s.P-q*e))/(2*q))[:, None]*e; return ((unit(s.N-g(t)-g(b))-s.N)*s.L).sum(1)
def seg(P, a, b, up, wa, wb, ta, tb, sq=2.5, dome=0.):
    """along a bone, round it (0 at the back, in radians and metres), how far across (-1 to 1)"""
    R = frame(a, b, up); L = np.linalg.norm(b-a); x, t, z = ((P-a)@R).T; T = np.clip(t/L, 0, 1); w, h = wa+(wb-wa)*T, ta+(tb-ta)*T; th = np.arctan2(x/w, z/h); return t, th, th*(w+h)/2, x/w, L, (w+h)/2
def knobs(q, c, a, C, r, tint, shine=.44, dark=.65):
    """half balls of metal: rivets and studs at the places C"""
    d, j = cKDTree(np.asarray(C)).query(q.P); x = q.P-np.asarray(C)[j]; x = x-(x*q.N).sum(1)[:, None]*q.N; n = unit(x/r+q.N*np.sqrt(np.clip(1-(d/r)**2, .02, 1))[:, None]); l = ((n-q.N)*q.L).sum(1); hi = np.exp(-((unit(q.N+.9*q.L)-n)**2).sum(1)/.10); k = sm(d, r*1.06, r*.90); c = c*(1-dark*line(d-r*1.22, r*.30))[:, None]; b = tint*np.clip(.92+1.05*l, .18, 1.9)[:, None]*(1+.16*q.n2)[:, None]+(.34*hi)[:, None]*(tint/tint.max()*.6+.4); return mix(c, b, k), a*(1-k)+shine*k
def dashes(s, d, long=.0085, r=.0010, gap=.62): """stitches: s along the seam, d away from it"""; f = np.abs((s/long) % 1-.5)*2; return sm(np.abs(d), r*1.25, r*.7)*sm(f, gap+.12, gap-.12)
def hide(q, base=.98, seed=91, grain=190.):
    """old dark leather"""
    e, _, _ = cells(q.P*A(1, 1, .8), grain, seed); d = q.tilt(lambda P: .0012*noise(P, 46, 12)+.0007*noise(P, 110, 13)); return mix(col(.070, .058, .050), col(.158, .126, .102), np.clip(.35+.5*q.n1+.25*q.n2, 0, 1))*(base*(.72+.28*np.clip(e/.0011, 0, 1))*(1+1.2*d))[:, None]
def scratches(q, f=13., seed=17, long=.013, r=.00042):
    """short straight scratches, one here and there -> light, dark beside it"""
    out = np.zeros(len(q.P)), np.zeros(len(q.P))
    for k in range(2): _, i, d = cells(q.P, f*(1+.6*k), seed+k); a = hash1(i, 1, seed)*2*np.pi; t = unit(np.cross(q.N, A(.31, .72, -.62))); b = np.cross(q.N, t); x, y = (d*t).sum(1), (d*b).sum(1); u, v = x*np.cos(a)+y*np.sin(a), y*np.cos(a)-x*np.sin(a); m = (hash1(i, 2, seed) < .55)*sm(np.abs(u), long*(.4+hash1(i, 3, seed)), .002); [np.maximum(o, line(v-w, r*(1+w*400))*m, out=o) for o, w in zip(out, (0, .0009))]
    return out
def iron(q, lum, tone, seed=0, dents=1., shine=.22, f=30., deep=.30, warm=.30, look=1.):
    """old plate, hammered: the dents mirror the sky, so the light lies on it in broken soft patches, cool in some places and brown in others; a few scratches and pits. -> colour, shine"""
    P = q.P+seed*.371; v = np.stack([noise(P, f, 201+k)+.55*noise(P, f*2.3, 211+k) for k in range(3)], 1); n = unit(q.N+deep*dents*v); x = (n*q.L).sum(1)+.17*noise(P, 9, 71)+.05; big = .5+.5*noise(P, 13, 71)
    sky = .50+.55*sm(x, .20, .72)+look*(.55+.75*big)*sm(x, .74, .93)-.24*sm(x, .30, -.25); lit, dark = scratches(q, seed=17+seed); pit = np.clip(noise(P, 330, 6)*1.7-.98, 0, 1); l = np.clip(lum*sky*(1+.10*q.n1+.09*q.n2)*(1-.55*pit)*(1-.45*dark)+.55*lum*lit, .012, .62); w = warm*sm(noise(P, 13, 81)+.3*q.n1, .05, .55)
    return l[:, None]*tone*mix(col(1., 1., 1.), col(1.30, .99, .66), w), np.clip(shine+.20*sm(x, .70, .95)+.18*lit-.12*pit, .06, .45)
def hot(q, l):
    """lava, l from 0 (its dark red skin) to 1 (yellow) -> colour, light"""
    return np.stack([np.interp(l, [0, .25, .5, .75, 1], k) for k in ([.120, .46, .88, .98, 1.], [.015, .055, .20, .36, .58], [.008, .008, .014, .038, .15])], 1), .5+.5*np.clip(.12+.80*l, .06, .98)
@nb.njit(parallel=True, fastmath=True, cache=True)
def _around(P, f, seed, K):
    n = len(P); D = np.full((n, K), 1e9); I = np.zeros((n, K, 3), np.int64)
    for i in nb.prange(n):
        x, y, z = P[i, 0]*f, P[i, 1]*f, P[i, 2]*f; a, b, c = int(np.floor(x)), int(np.floor(y)), int(np.floor(z))
        for da in range(-1, 2):
            for db in range(-1, 2):
                for dc in range(-1, 2):
                    j, k, l = a+da, b+db, c+dc; d = (x-(j+.1+.8*hs(j, k, l, seed+1)))**2+(y-(k+.1+.8*hs(j, k, l, seed+2)))**2+(z-(l+.1+.8*hs(j, k, l, seed+3)))**2
                    if d >= D[i, K-1]: continue
                    m = K-1
                    while m > 0 and D[i, m-1] > d: D[i, m] = D[i, m-1]; I[i, m, 0] = I[i, m-1, 0]; I[i, m, 1] = I[i, m-1, 1]; I[i, m, 2] = I[i, m-1, 2]; m -= 1
                    D[i, m] = d; I[i, m, 0] = j; I[i, m, 1] = k; I[i, m, 2] = l
    return I
@nb.njit(cache=True)
def _seat(I, f, seed):
    """the middles of the cells I, and six numbers of their own for each"""
    C = np.empty((len(I), 3)); R = np.empty((len(I), 6))
    for i in range(len(I)):
        j, k, l = I[i, 0], I[i, 1], I[i, 2]; C[i, 0] = (j+.1+.8*hs(j, k, l, seed+1))/f; C[i, 1] = (k+.1+.8*hs(j, k, l, seed+2))/f; C[i, 2] = (l+.1+.8*hs(j, k, l, seed+3))/f
        for q in range(6): R[i, q] = hs(j, k, l, seed+11+q)
    return C, R
def slope(f, P, dirs, e=.0012): return unit(sum(((f(P+e*d)-f(P-e*d))/(2*e))[:, None]*d for d in dirs))
def chipped(q, far, seed, f=88., K=7, low=-.0035, high=.0125):
    """a stone's edge broken off in flat faces, as flint breaks: near the lava every chip is a plane of its own, leaning as it likes, and the deepest one shows.
    -> metres from the lava with the straight edges of the chips, height on the chip (0: the top of the stone), how much light it catches, metres to the top edge, metres to the next chip, its own numbers"""
    P, N = q.P, q.N; n = np.arange(len(P)); f0 = far(P); t = unit(np.cross(N, np.where(np.abs(N[:, :1]) < .8, A(1, 0, 0), A(0, 1, 0)))); g0 = slope(far, P, (t, np.cross(N, t))); I = _around(np.ascontiguousarray(P), f, seed, K).reshape(-1, 3); key = ((I+5000)*np.array([1, 10007, 100140049])).sum(1); _, first, inv = np.unique(key, return_index=True, return_inverse=True); inv = inv.reshape(-1, K); C, R = _seat(I[first], f, seed)
    F = far(C); G = slope(far, C, np.eye(3)); G2 = unit(G+(R[:, :3]*2-1)*.62); s = .50+.85*R[:, 3]; o = .0030+.0072*R[:, 4]**1.4; d = P[:, None]-C[inv]; ln = F[inv]+(G2[inv]*d).sum(2); ok = (F[inv] > low) & (F[inv] < high) & ((G[inv]*g0[:, None]).sum(2) > .25) & (np.abs(ln-f0[:, None]) < .0060); any_ = ok.any(1); edge = np.where(ok, ln, 9.).min(1); h = np.where(ok, s[inv]*(ln-o[inv]), 9.); i1 = h.argmin(1); h1 = h[n, i1]; w1 = inv[n, i1]; h[n, i1] = 9.; i2 = h.argmin(1); h2 = h[n, i2]; w2 = inv[n, i2]
    tang = lambda w: G2[w]-(G2[w]*N).sum(1)[:, None]*N; a1, a2 = s[w1][:, None]*tang(w1), s[w2][:, None]*tang(w2); d = ((unit(N-1.15*a1)-N)*q.L).sum(1); ridge = np.where(h2 < 8, (h2-h1)/np.maximum(np.linalg.norm(a1-a2, axis=1), .12), 1.); f = np.where(any_, .30*f0+.70*np.clip(edge, f0-.003, f0+.003), f0); return f, np.where(any_, h1, 1.), d, np.where(any_, h1/s[w1], 1.), np.where(any_ & (h1 < 0), ridge, 1.), R[w1], f0
def rock(q, far, seed=3, deep=.0066, chips=88.):
    """black glassy stone, its edges chipped, and lava in the depth between. far(P): metres from the lava, negative in it"""
    P = q.P; f, h, d, top_, ridge, R, f0 = chipped(q, far, seed, chips); cut = h < 0; t = q.tilt(lambda S: .0016*hewn(S, 24., seed+8)+.0006*noise(S, 90, seed+5), .0010); big = .55*noise(P, 17, 71)+.45*noise(P, 41, 72)+.25*hewn(P, 24., seed+8)
    l = .058+.24*np.clip(t, -.10, .30)+.085*sm(big, .10, .60)+.016*q.n1+.010*q.n3+.020*sm(top_, .016, .002); dust = sm(noise(P, 330, 87), .74, .84)*sm(noise(P, 30, 88), .0, .5); l = l+.26*dust; hair = line(cells(P, 21., seed+20)[0], .0007)*np.clip(noise(P, 14, 17)*2, 0, 1); l = l*(1-.60*hair); face = np.clip(.044+1.10*np.clip(d, -.03, .50)*(.50+.80*R[:, 5])+.018*q.n2+.010*q.n1, .016, .50); l = np.where(cut, face, np.clip(l, .016, .40)); c = l[:, None]*np.where(cut[:, None], col(1., .985, .985), col(.985, .995, 1.035)); a = np.where(cut, .12+.30*np.clip(d, 0, .5), .15+.16*sm(big, .1, .6)+.2*dust)
    worn = np.clip(.62+.75*noise(P, 46, 91)+.35*q.n2, 0, 1); rim = line(top_, .00085)*worn; c = mix(c, col(.600, .585, .560), rim*.95); seam = line(ridge, .00060)*sm(f, .0010, .0040)*np.clip(.35+.8*noise(P, 60, 92)+.3*q.n2, 0, 1); c = mix(c, col(.50, .48, .455), seam*.75); a = np.where((rim > .4) | (seam > .5), .42, a)
    wall = sm(f, .0030, .0002); c = c*(1-.82*wall)[:, None]; c = c+(np.exp(-np.maximum(f, 0)/.0030)*(1-.8*rim)*(.6+.8*np.clip(-d*2+.3, 0, 1)))[:, None]*col(.250, .052, .007)
    Q = P+.0060*np.stack([noise(P, 42, 141+k) for k in range(3)], 1); depth = np.maximum(-f, -f0*.6)+.0012*noise(P, 70, 40); heat = np.clip(depth/deep, 0, 1); flow = .24*noise(Q, 78, 41)+.12*noise(Q, 190, 42); vein = line(noise(Q, 62, 45), .16)*sm(heat, .10, .5); crust = sm(noise(Q, 96, 61)*.6+noise(Q, 210, 62)*.4, .36, .52)*sm(heat, .85, .35); lh = np.clip((.20+.66*heat**.75+flow+.20*vein)*(1-.50*crust), 0, 1); g, ga = hot(q, lh); m = f < 0; c = np.where(m[:, None], g, c); return np.clip(c, .006, 1), np.where(m, ga, np.clip(a, .05, .43)), f
# ---------------------------------------------------------------- where the lava runs
def lip(P): return turned.lip(P[:, 1], P[:, 2])
def width(P): return .080+.066*np.clip(-P[:, 0]/.262, 0, 1)**1.25
def height(P): return .058+.056*np.clip(-P[:, 0]/.262, 0, 1)**1.25
def shut(P):
    """nothing runs through the blocks (left: the half balls) over the knuckles"""
    u, _, w = P.T; s = np.zeros(len(P))
    for i in range(1, 5): k = FING[i][0]; q = (u-k[0])*KN[i][0]+(w-k[2])*KN[i][2]; l = np.abs((w-k[2])*KN[i][0]-(u-k[0])*KN[i][2]); s = s+np.clip((q+.0290)/.0070, 0, 1)*np.clip((FING[i][3]*1.3-l)/.008, 0, 1)*.020
    return s
def lanes(P, half=(.0062, .0048, .0026)):
    """the streams between the knuckles, from the net on the back of the hand to the gaps of the fingers"""
    u, _, w = P.T; best = np.full(len(P), 1.); wob = .0050*noise(P, 30, 21)+.0022*noise(P, 90, 22)
    for i in (1, 2, 3): p = (FING[i][0]+FING[i+1][0])/2; d = unit(KN[i]+KN[i+1]); q = (u-p[0])*d[0]+(w-p[2])*d[2]; l = np.abs((w-p[2])*d[0]-(u-p[0])*d[2]+wob); best = np.minimum(best, np.hypot(l, np.maximum(np.maximum(-.050-q, q+.002), 0))-np.interp(q, [-.050, -.020, -.002], half))
    return best
def net(P, seats, half):
    """cracks between stones that lie round the points `seats` (all of them on the skin, so every crack is as wide as it should be): some are wide, some run out"""
    T = cKDTree(seats); q = P+np.stack([noise(P, 24, 41+k) for k in range(3)], 1)*.0075; d, j = T.query(q, k=2); return (d[:, 1]**2-d[:, 0]**2)/2/np.linalg.norm(seats[j[:, 0]]-seats[j[:, 1]], axis=1)-half*np.clip(.74+1.25*noise(P, 11, 44), -.35, 1.75)
def _cuffseats(rows=4, n=9):
    r = np.random.default_rng(11); return np.array([turned.cone(np.array([-.052-.0615*i+r.uniform(-.026, .026)]), np.array([(j+.5*(i % 2)+r.uniform(-.38, .38))/n*2*np.pi]), .004)[0] for i in range(rows) for j in range(n)])
BALL = A(-.004, -.022, .046), A(.080, -.020, .106)          # the axis of the ball of the thumb
class Fire:
    """all the lava of the right one: as drawn on the back of hand and cuff, and as a net on the sides that he himself sees all the time. wide: how much wider than it should be, for the version that is seen from afar"""
    def __init__(s, pic, wide=0.):
        from maps import at; s.pic, s.wide, s.at, s.seats = pic, wide, at, _cuffseats(); a, b = BALL; y = unit(b-a); o = A(0, -.62, .78); o = unit(o-y*(o@y)); x = np.cross(y, o); s.thumb = np.array([(a+b)/2+y*t+x*k+o*.012 for t, k in ((-.040, -.012), (-.030, .022), (-.004, -.024), (.002, .010), (.028, .026), (.030, -.012), (.056, .008))])
    def back(s, P): p = s.pic; x, y = p.hand(np.clip(P[:, 0], .030, .222), np.clip(P[:, 2], -.142, .118)); return np.minimum(s.at(p.far, x, y)*PX+shut(P)-.0026, lanes(P))-s.wide
    def cuff(s, P):
        p = s.pic; e = lip(P); W = width(P); t = np.clip((-.040-P[:, 0])/(-.040-e-.013), 0, 1.02); x, y = p.cuff(np.clip(-P[:, 2]/W, -.955, .955), t); r = np.abs(np.arctan2(P[:, 2]/W, P[:, 1]/height(P))); drawn = s.at(p.far2, x, y)-.0010+.030*sm(r, 1.05, 1.60); side = net(P, s.seats, .0024)+.030*sm(r, 1.12, .70); return np.minimum(drawn, side)-s.wide+.02*sm(e-P[:, 0], -.0215, -.0190)
    def ball(s, P): return net(P, s.thumb, .0019)-s.wide
    def __call__(s, P, zone): return getattr(s, zone)(P)+.0011*noise(P, 64, 5)+.0006*noise(P, 150, 6)
# ---------------------------------------------------------------- the wind on the left one: long raised silver, no curls
def runs(P, lines):
    """distance to long free lines -> how far, which side (towards the fingers: positive), half width there, how much light lies under it"""
    L, R, H = [], [], []
    for pts, r, h in lines: p = np.array(pts, float); z = np.linspace(0, 1, 320); L.append(make_interp_spline(np.linspace(0, 1, len(p)), p, 3)(z)); R.append(r*np.sin(np.pi*np.clip(z, .012, .988))**.8); H.append(h*np.clip(np.sin(np.pi*z)*1.5-.35, 0, 1))
    Q = np.concatenate(L); d, j = cKDTree(Q).query(P[:, [2, 0]]); return d, P[:, 0]-Q[j][:, 1], np.concatenate(R)[j], np.concatenate(H)[j]
BACK = (([(-.112, .066), (-.066, .103), (-.012, .118), (.040, .102), (.092, .113)], .0031, 1.), ([(-.102, .043), (-.054, .077), (-.004, .091), (.044, .074), (.084, .078)], .0027, .75), ([(-.074, .031), (-.034, .053), (.010, .064), (.056, .049)], .0021, 0.))
def round_(P):
    """two lines right round the cuff"""
    T = np.arctan2(P[:, 2]/width(P), P[:, 1]/height(P)); b = -P[:, 0]; b1 = .073+.0085*np.sin(2*T+.6)+.004*np.sin(3*T+2.); b2 = b1+.0190+.005*np.sin(2*T+1.5); q = np.stack([b-b1, b-b2], 1); k = np.abs(q).argmin(1); q = q[np.arange(len(q)), k]; fade = np.clip(.62+.7*np.sin(T*np.where(k == 0, 1, 2)+1.1), 0, 1); return np.abs(q), -q, np.where(k == 0, .0025, .0017)*(.18+.82*fade), np.where(k == 0, .9, 0.)*np.clip(fade*1.4-.4, 0, 1)
def silver(q, c, a, d, side, r, h):
    """a thin raised line of worn silver with its shadow, and under it a hair of cold light"""
    s = np.where(side >= 0, d, -d); wear = np.clip(.80+.55*noise(q.P, 52, 33)+.30*q.n2, .25, 1.12); c = c*(1-.72*line(s+r+.0010, .0013)-.30*line(s-r-.0007, .0008))[:, None]; k = sm(d, r+.0005, r-.0005); c = mix(c, SILVER*np.clip((.70+.34*np.clip(s/np.maximum(r, 1e-4), -1, 1))*wear, .16, 1.10)[:, None], k); a = np.where(k > .5, .24+.20*wear, a); g = line(s+r+.0016+.0004*noise(q.P, 90, 32), .0009)*h*np.clip(.62+.75*noise(q.P, 46, 31)+.25*q.n2, 0, 1); on = g > .24; i = np.clip(g*1.1, 0, 1); c = np.where(on[:, None], mix(col(.06, .27, .28), col(.36, .70, .67), i), c); return c, np.where(on, .5+.5*np.clip(.06+.36*i, 0, .42), a)
# ---------------------------------------------------------------- the pieces
BLUE, COLD = col(.935, 1.050, 1.190)*1.18, col(.985, .985, 1.010)          # the left one is steel: lighter than the black iron and basalt of the right one
def box(x, y, a, b, r): p, q = np.abs(x)-a+r, np.abs(y)-b+r; return np.hypot(np.maximum(p, 0), np.maximum(q, 0))+np.minimum(np.maximum(p, q), 0)-r
def plate(q, c, a, e, left, lum, face=None, edge=None, inner=.0042):
    """an iron plate laid over what is there: e metres inside its outline (negative outside). A dark gap round it, a worn rim, a groove inside the rim"""
    p, pa = iron(q, lum, BLUE if left else COLD, 3) if face is None else face; rub = np.clip(.62+.55*q.n2+.45*q.n1, .06, 1.1); lead = np.clip(.60+.55*(0. if edge is None else edge), .15, 1.15); p = p*(1-.55*line(e-inner, .0009))[:, None]; p = mix(p, (col(.52, .53, .54) if left else col(.50, .48, .455)), line(e-.0014, .0011)*rub*lead); k = sm(e, -.0004, .0004); c = c*(1-.80*line(np.minimum(e, 0), .0018))[:, None]; return mix(c, p, k), np.where(k > .5, np.clip(pa+.20*line(e-.0014, .0011), .05, .46), a)
def ray(u, w, a, b): d = A(*b)-A(*a); t = np.clip(((u-a[0])*d[0]+(w-a[1])*d[1])/(d@d), 0, 1); return np.hypot(u-a[0]-t*d[0], w-a[1]-t*d[1]), t
def palm(q, left):
    """leather that has closed ten thousand times, plates of iron on it, and light that runs from the seal into every finger"""
    u, w = q.u, q.w; c = hide(q); a = np.full(len(u), .06); crease = lambda x, y, r: np.abs(np.hypot(u-x, w-y)-r); ln = np.minimum(np.minimum(crease(.050, .118, .072), crease(.255, .030, .098)), crease(.300, -.012, .118)); c = c*(1-.62*line(ln, .0016))[:, None]; c = mix(c, col(.300, .250, .205), line(ln-.0036, .0015)*np.clip(.45+.6*q.n2, 0, 1)*.7)
    best, tt = np.full(len(u), 1.), np.zeros(len(u)); wob = .0042*noise(q.P, 26, 21)+.0018*noise(q.P, 80, 22)
    for end in [(FING[i][0][0]-.046, FING[i][0][2]*.97) for i in range(1, 5)]+[(.082, .066), (.036, .030), (.032, -.040)]: o = A(.128, -.004); e = A(*end); d, t = ray(u, w+wob, o+unit(e-o)*.0290, e); d = d-(.0030*(1-t)+.0010*t)*(.85 if left else 1.); m = d < best; best = np.where(m, d, best); tt = np.where(m, t, tt)
    c = c*(1-.80*sm(best, .0030, .0002))[:, None]; c = mix(c, col(.330, .285, .240) if left else col(.350, .305, .270), line(best-.0040, .0011)*np.clip(.4+.8*q.n2, 0, 1)*.7); l = np.clip(.15+.85*np.clip(-best/.0026, 0, 1)*(1-.50*tt)+.12*q.n2, 0, 1); f = lambda *k: np.stack([np.interp(l, [0, .3, .7, 1], x) for x in k], 1); g = f([.02, .06, .26, .62], [.10, .34, .74, .92], [.11, .35, .72, .88]) if left else f([.16, .62, .98, 1.], [.018, .09, .33, .58], [.008, .012, .035, .14]); m = best < 0; c = np.where(m[:, None], g, c); a = np.where(m, .5+.5*np.clip(.15+.75*l, .06, .95), a)
    for k, (cu, cw, x_, y_, turn, r, four) in enumerate([(.082, .073, .036, .021, 38, .012, 1), (.082, -.068, .040, .017, -6, .010, 1)]+[(FING[i][0][0]-.030, FING[i][0][2]*.985, .0130, FING[i][3]*.70, -[0, 6, 1, -5, -12][i], .005, 0) for i in range(1, 5)]):
        s, z = np.sin(np.radians(turn)), np.cos(np.radians(turn)); x, y = (u-cu)*z+(w-cw)*s, -(u-cu)*s+(w-cw)*z; e = -box(x, y, x_, y_, r)-.0006*noise(q.P, 90, 3); c, a = plate(q, c, a, e, left, .108 if left else .092, edge=1.1*x/x_, inner=.0046); hx, hy = x_*.72, y_*.60 if four else 0.; C = np.array([(cu+i*hx*z-j*hy*s, 0, cw+i*hx*s+j*hy*z) for i in (-1, 1) for j in ((-1, 1) if four else (0,))]); p = q.of(slice(None)); C = np.c_[C[:, 0], 0*C[:, 0], C[:, 2]]; p.P = q.P*A(1, 0, 1); near = np.abs(e) < .05; m = e > 0; c2, a2 = knobs(p, c, a, C, .0030, col(.30, .245, .150) if left else col(.27, .235, .200)); c = np.where(m[:, None], c2, c); a = np.where(m, a2, a)
    return c, a
def knuckles(q, c, a, left):
    """over the knuckles: half balls of polished steel in a clean ring (left), blocks of stone with a stud of black iron on the first two (right)"""
    u, v, w = q.u, q.v, q.w
    for i in range(1, 5):
        k = FING[i][0]; r = FING[i][3]; x = ((w-k[2])*KN[i][0]-(u-k[0])*KN[i][2]); y = (u-k[0])*KN[i][0]+(w-k[2])*KN[i][2]+(.043 if left else .0455); near = v > 0
        if left:
            X, Y = x/(r*.62), y/.0205; R = np.hypot(X, Y); m = near & (R < 1.9); t = np.clip(R, 0, 1); z = np.sqrt(1-np.minimum(t, .999)**2); up = Y*.80+z*.45; up = up+.09*q.n1; l = np.interp(up, [-.80, -.35, -.02, .10, .22, .50, .80, 1.], [.120, .215, .110, .065, .170, .330, .290, .200])*(1+.10*q.n2+.14*q.n1); c0 = l[:, None]*col(.98, 1., 1.04); warm = np.exp(-((X-.28)**2+(Y+.46)**2)/.085); c0 = c0+warm[:, None]*col(.260, .160, .055); spot = np.exp(-(((X+.24)/1.5)**2+(Y-.40)**2)/.022); c0 = mix(c0, col(.78, .80, .80), spot*.92); c0 = c0*(1-.55*line(R-.985, .06))[:, None]
            c1 = c*(1-.72*line(R-1.06, .07)-.45*line(R-1.46, .15))[:, None]; g = line(R-1.21, .095); lit = np.clip(.72+.55*np.clip(Y/np.maximum(R, .1), -1, 1)*np.sign(1.21-R+.0)*-1+.25*q.n2, .30, 1.15); c1 = mix(c1, col(.440, .440, .440)*lit[:, None], g*.85); s = R < 1; c = np.where((m & s)[:, None], c0, np.where(m[:, None], c1, c)); a = np.where(m & s, .46, np.where(m & (g > .5), .40, a))
        elif i < 3: R = np.hypot(x, y+.0)/.0092; m = near & (R < 1.6); z = np.sqrt(1-np.minimum(R, .999)**2); X, Y = x/.0092, y/.0092; l = .050+.115*np.clip(Y*.7+z*.35, 0, 1); c0 = l[:, None]*col(1.03, 1., .97); c0 = mix(c0, col(.56, .54, .51), np.exp(-((X+.20)**2+(Y-.36)**2)/.05)*.92); c0 = c0*(1-.6*line(R-.98, .07))[:, None]; c1 = c*(1-.80*line(R-1.10, .13))[:, None]; s = R < 1; c = np.where((m & s)[:, None], c0, np.where(m[:, None], c1, c)); a = np.where(m & s, .44, a)
    return c, a
def thumbball(q, wide=.0285, long=.047):
    """how far inside the plate that covers the ball of the thumb, along it and across it"""
    a, b = BALL; y = unit(b-a); o = A(0, -.62, .78); o = unit(o-y*(o@y)); x = np.cross(y, o); d = q.P-(a+b)/2; t, s = d@y, d@x*-1; return np.where((d@o > -.012) & (q.N@o > .10), -box(t, s, long, wide, .016), -1.), t, s
def by_rings(q, c):
    """the shade that the rings of the fingers and the wrist band throw on the hand"""
    u, w = q.u, q.w; s = np.zeros(len(u))
    for i in range(5): k = FING[i][0]; d = q.P-k; y = d@KN[i]+.0190; l = np.linalg.norm(d-(d@KN[i])[:, None]*KN[i], axis=1); s = np.maximum(s, np.exp(-(np.minimum(y+.0005, 0)/.0052)**2)*sm(l, FING[i][3]*1.55, FING[i][3]*1.15))
    s = np.maximum(s, np.exp(-(np.maximum(u-.0180, 0)/.0060)**2)); return c*(1-.72*s)[:, None]
def hand(q, c, a, left, fire):
    u, v, w = q.u, q.v, q.w; r = np.hypot(u-.128, w+.004); under = q.N[:, 1] < 0; C0, A0 = c, a; c, a = palm(q, left); keep = (r < .0222) & (v < 0) & under
    e, x, y = thumbball(q); e = np.where(keep, -1., e)
    if left: b, ba = iron(q, .165, BLUE, 5); z = y-.0060*np.sin(x*55+.4)-.002; b, ba = silver(q, b, ba, np.abs(z), -z, .0021*np.clip(np.cos(x/.044*1.45), .05, 1)**.8, .55+0*u); p = mix(b, GOLD*np.clip(.95+.35*q.n2+.25*q.n1, .4, 1.3)[:, None], sm(e, .0046, .0036)); p = p*(1-.65*line(e-.0048, .0008))[:, None]
    else: p, ba, _ = rock(q, lambda P: fire(P, 'ball'), chips=105.); x, xa = iron(q, .13, COLD, 6); m = e < .0036; p, ba = np.where(m[:, None], x*np.clip(1.25-.9*np.abs(e/.0036-.5)**2*2, .3, 1.3)[:, None], p), np.where(m, xa, ba); p = np.where((ba <= .5)[:, None], p*(1-.75*line(e-.0044, .0011))[:, None], p)
    k = sm(e, -.0003, .0003); m = e > -.006; c = np.where(m[:, None], mix(c*(1-.80*line(np.minimum(e, 0), .0020))[:, None], p, k), c); a = np.where(k > .5, ba, a)
    x, xa = hoop(q, (r-.0252)/.0037, GOLD*.92 if left else col(.150, .140, .135), .32); z = np.arctan2(w+.004, u-.128)*12/np.pi; x = x*(1-.55*line(np.abs(z % 2-1)-1, .10))[:, None]; m = (v < 0) & under & (np.abs(r-.0252) < .0037); c = c*(1-.70*line(np.abs(r-.0252)-.0037, .0012)*((v < 0) & under & (r > .0252)))[:, None]; c, a = np.where(m[:, None], x, c), np.where(m, xa, a)
    # the back of the hand
    if left: b, ba = iron(q, .150, BLUE, f=26.); d, s, rr, h = runs(q.P, BACK); d = d+shut(q.P); b, ba = silver(q, b, ba, d, s, rr, h)
    else: b, ba, _ = rock(q, lambda P: fire(P, 'back'))
    b, ba = knuckles(q, b, ba, left); t = v+.0045 if left else v+.0050; k = sm(t, -.0004, .0004); c, a = mix(c, b, k), np.where(k > .5, ba, a)
    # the strap where back and palm meet
    y = v+.0100; s = np.abs(y) < .0058; b = LEATHER*np.clip(.62+.55*np.sqrt(np.clip(1-(y/.0056)**2, 0, 1))+.10*y/.0056+.22*q.n2+.16*q.n1, .25, 1.3)[:, None]; b = mix(b, col(.36, .29, .17) if left else col(.33, .25, .16), dashes(u*1.0+w*.35, y, .0090, .0011)*.75); b = b*(1-.70*line(np.abs(y)-.0056, .0011))[:, None]; s = s & (np.abs(q.N[:, 1]) < .93) & ~keep & (e < 0) & (u > .016); c, a = np.where(s[:, None], b, c), np.where(s, .10, a); c = np.where((a <= .5)[:, None], by_rings(q, c), c)
    return np.where(keep[:, None], C0, c), np.where(keep, A0, a)
def cuff(q, left, fire, sea):
    u = q.u; e = lip(q.P)-u
    if left:
        b, ba = iron(q, .158, BLUE, 2, f=24.); d, s, r, h = round_(q.P); dv, df, I, st = sea(q.P); near = np.minimum(dv, df); d = np.where(dv > .003, d, 1.); b, ba = silver(q, b, ba, d, s, r, h); b = b*(1-.46*line(np.maximum(near, 0), .0055))[:, None]; g = I@A(.30, .59, .11)
        # water: deep at the foot, lighter where it curls, and the fine streaks in it glow
        t = np.clip((g-.10)/.42, 0, 1); w = mix(mix(col(.016, .070, .082), col(.045, .220, .222), np.clip(t*2, 0, 1)), col(.29, .52, .49), np.clip(t*2-1, 0, 1)); w = w*(1+.10*q.n1)[:, None]*(1-.40*line(dv, .0022))[:, None]; wa = .20+.20*t; on = (st > .52) & (dv < -.0012) & (df > .0022); i = np.clip((st-.52)/.42, 0, 1); w = np.where(on[:, None], mix(col(.050, .300, .300), col(.38, .74, .70), i), w); wa = np.where(on, .5+.5*np.clip(.10+.40*i, 0, .55), wa)
        # foam: old ivory, shaded under its crests
        f = np.clip(g/.92, 0, 1); f = .10+.56*f**1.5; w2 = f[:, None]*mix(col(.94, 1.0, .96), col(1.04, .99, .885), np.clip(t, 0, 1))*(1+.07*q.n2+.05*q.n1)[:, None]; w2 = w2*(1-.30*line(df, .0016))[:, None]; k = sm(df, .0004, -.0004); w, wa = mix(w, w2, k), np.where(k > .5, .10+.10*f, wa); k = sm(near, .0005, -.0003); c, a = mix(b, w, k), np.where(k > .5, wa, ba)
    else: c, a, _ = rock(q, lambda P: fire(P, 'cuff'))
    s = np.maximum(line(np.maximum(-.0455-u, 0), .0060), line(np.maximum(-e-.0195, 0), .0045)); return np.where((a <= .5)[:, None], c*(1-.70*s)[:, None], c*(1-.35*s)[:, None]), a
def rim(q, left):
    e = lip(q.P)-q.u; t = np.clip((e+.0194)/.0220, 0, 1); inn = sm((q.N*unit(q.P*A(0, 1, 1))).sum(1), .05, -.35); T = col(.250, .194, .112) if left else col(.140, .132, .127); b, a = iron(q, .15, T/.15, 7, .8); b = b*(.55+.72*np.sin(np.pi*np.clip(t, .05, .95)))[:, None]; ed = line(t-.88, .07)*np.clip(.6+.6*q.n2+.3*q.n1, 0, 1); b = mix(b, col(.60, .505, .33) if left else col(.50, .48, .46), ed*.80); b = mix(b, col(.46, .38, .24) if left else col(.36, .345, .33), line(t-.20, .05)*np.clip(.2+.8*q.n1+.5*q.n2, 0, 1)*.7); b = b*(1-.85*line(t-.02, .06))[:, None]
    if left: b = mix(b, col(.150, .300, .270), sm(noise(q.P, 30, 77), .15, .7)*.42)
    else: b = mix(b, col(.250, .120, .060), sm(noise(q.P, 30, 77), .15, .7)*.40)
    n = 26; C = turned.edge((np.arange(n)+.5)/n*2*np.pi, -.0088, .0108); b, a = knobs(q, b, a+.22*ed, C, .0042, col(.50, .405, .245) if left else col(.34, .315, .29)); return mix(b, col(.045, .036, .030), inn), np.clip(a*(1-inn), .02, .46)
def hoop(q, s, tint, shine=.30, lit=.62):
    """a round ring: s from -1 to 1 across it (1 towards the fingers)"""
    n = np.clip(s, -1, 1); c = tint*np.clip(.86+lit*n-.50*np.abs(n)**4+.12*q.n1+.14*q.n2, .10, 1.7)[:, None]; hi = line(n-.38, .22)*np.clip(.55+.6*q.n2+.4*q.n1, 0, 1); c = mix(c, tint/tint.max()*col(.66, .66, .66), hi*.62); return c*(1-.85*sm(np.abs(n), .86, 1.02))[:, None], np.clip(shine+.16*hi, 0, .46)
def band(q, left):
    L = turned.L; t = q.u+.044; W, H = .0885-.0020*t/L, .0650-.0025*t/L; sg = lambda x: np.sign(x)*np.abs(x)**1.175; th = np.arctan2(sg(q.w/W), sg(q.v/H)); arc = th*.0775; end = sm(q.N[:, 0], .55, .85)*sm(t, L-.010, L-.004)
    if left:
        c, a = iron(q, .150, BLUE, 4); s = (t-L/2)/(.0183); c = c*np.clip(1.10-.55*np.abs(s)**6-.10*s, .3, 1.2)[:, None]; x, xa = hoop(q, (t-.0064)/.0070, GOLD*.86, .30); m = t < .0133; c, a = np.where(m[:, None], x, c), np.where(m, xa, a); x, xa = hoop(q, (t-L+.0062)/.0070, col(.262, .268, .280), .36); m = t > L-.0131; c, a = np.where(m[:, None], x, c), np.where(m, xa, a); n = 22; C = turned.strap(np.full(n, L*.5), (np.arange(n)+.5)/n*2*np.pi, .0012)
    else:
        c = hide(q, 1.02); em = np.abs(np.sin(arc*150+2.2*np.sin(t*210)))-.5; c = c*(1+.20*sm(em, .1, .4)-.20*sm(em, -.1, -.4))[:, None]*(1-.55*line(t-.0125, .0030)-.60*line(t-L+.0205, .0030))[:, None]; a = np.full(len(t), .10); x, xa = hoop(q, (t-.0056)/.0062, LEATHER*1.02, .12, .50); m = t < .0114; c, a = np.where(m[:, None], x, c), np.where(m, xa, a); y = (t-L+.0092)/.0098; x, xa = iron(q, .115, COLD, 6); x = x*np.clip(1.05+.25*y-.75*np.abs(y)**7, .1, 1.4)[:, None]; x = mix(x, col(.50, .48, .455), (line(y-.86, .07)+.6*line(y+.84, .06))*np.clip(.55+.6*q.n2+.4*q.n1, 0, 1)*.85); m = t > L-.0190; c, a = np.where(m[:, None], x, c), np.where(m, xa, a); n = 20; C = turned.strap(np.full(n, L-.0092), (np.arange(n)+.5)/n*2*np.pi, .0036)
    # a strap over the belt on the under side; the frame of its buckle stands out as a shape
    y, z = t-L*.5, q.w-.002; e = -box(y, z, .0140, .056, .007); m = (q.v < -.02) & (e > -.004); x = hide(q, 1.12)*np.clip(1.0+.35*y/.014, .5, 1.5)[:, None]; x = mix(x, LEATHER*1.75, line(e-.0012, .0011)*np.clip(.5+.7*q.n2, 0, 1)*.7); x = mix(x, col(.34, .28, .18), dashes(q.w, np.abs(y)-.0098, .0075, .0009)*.7*(e > .003))
    c, a = knobs(q, c, a, C if left else C, .0042 if left else .0036, col(.330, .268, .165) if left else col(.29, .265, .240))
    for h in (-.036, -.026, -.016): x = x*(1-.85*sm(np.hypot(y, q.w-h), .0026, .0016))[:, None]
    k = sm(e, -.0003, .0003); x = np.where((e < 0)[:, None], c*(1-.7*line(np.minimum(e, 0), .0018))[:, None], x); c, a = np.where(m[:, None], x, c), np.where(m & (k > .5), .10, a); return mix(c, col(.040, .033, .029), end), a*(1-end)
def bellows(q):
    f = np.sin((q.u-.012)/.0085*np.pi+.5*q.n1); c = hide(q, .62)*(1+.50*f)[:, None]; return c*(1-.75*np.exp(-(np.maximum(q.u-.0165, 0)/.0045)**2))[:, None], np.full(len(q.u), .05)
def tongue(q):
    """the brown leather over the back of the cuff: a stitched edge bound in iron, scrolls pressed into it long ago"""
    u, w = q.u, q.w; pt = -.046-.040*np.clip(1-np.abs(w)/.0745, 0, 1)**.92; e = (u-pt)*.88; c = hide(q, 1.18); em = np.abs(np.sin(w*140+1.6*np.sin(u*190)))-.5; c = c*(1+.16*sm(em, .1, .4)-.16*sm(em, -.1, -.4))[:, None]; c = mix(c, col(.44, .33, .17), dashes(w, e-.0098, .0080, .0011)*.85); c = c*(1-.55*line(e-.0068, .0012))[:, None]; m = e < .0062; x, xa = hoop(q, (e-.0030)/.0036, col(.170, .160, .155), .30, -.45); c = np.where(m[:, None], x, c); c = c*(1-.70*line(np.maximum(u+.050, -.02)-0, .0050)*(u > -.056))[:, None]; return c, np.where(m, xa, .12)
def cut(q, tint, lum=.5):
    """steel ground in flat faces, each with its own light"""
    l = np.clip((q.G*unit(A(.60, .62, .50))).sum(1), 0, 1); r = np.clip((q.G*unit(A(.35, .75, -.55))).sum(1), 0, 1); c = tint*(.16+lum*l**2.2+.30*r**5)[:, None]*(1+.14*q.n1+.12*q.n2)[:, None]; return c, np.full(len(q.u), .44)
def cord(q): s = np.sin((q.u+q.w*1.4)*900); return col(.40, .295, .150)*np.clip(.80+.50*s+.12*q.n2, .15, 1.4)[:, None]*(.6+.6*np.clip(q.N[:, 1], 0, 1))[:, None], .34+.08*s
def finger(q, i, half, left):
    k, m, tip, w, h, w2, h2 = FING[i]; up = finger_up(i); wm, hm = w+(w2-w)*.42, h+(h2-h)*.42; tone = BLUE if left else col(1., .985, .975); base = .160 if left else .112; ring = GOLD if left else col(.165, .150, .140)
    if half == 'a': t, th, arc, X, L, r = seg(q.P, k, m, up, w*.97, wm*.98, h*.98, hm*.98); H = (wm+hm)/2*1.62; plates = [(.0065, L-.0145)]; rings = [(L-.0095, .0052 if left else .0044)]; pads = [(L*.26, L*.80, .60*(w+h)/2)]; ar = arc
    else: t, th, arc, X, L, r = seg(q.P, m, tip, up, wm*.95, w2, hm*.95, h2, 2.3); H = (wm+hm)/2*1.55; mid = L*.45; D = w2*1.45; z = np.clip((t-(L-D))/D, 0, 1); ar = arc*np.sqrt(np.clip(1-z*z, .03, 1)); plates = [(.0045, mid-.0040), (mid+.0055, L+.05)]; rings = [(mid+.0010, .0046)]; pads = [(L*.12, L*.40, .52*(w+h)/2), (L*.56, L*.88, .60*(w2+h2)/2)]
    c = hide(q, .80)*(1-.30*sm(np.abs(np.sin(t*np.pi/L*2.5)), .7, 1.))[:, None]; a = np.full(len(t), .06); pa = (np.pi-np.abs(th))*r*np.sign(th)
    # polished plates over the back: every dent of the hammer mirrors the sky for itself, a long reflection runs along them
    v1, v2 = [noise(q.P, 105, 50+j+i)+.6*noise(q.P, 230, 60+j+i) for j in (0, 1)]; th_ = th+.13*v1; st = np.exp(-((th_-.46)/.22)**2)+.55*np.exp(-((th_+.80)/.16)**2); st = st*np.clip(.80+.30*v2, .10, 1.5); f, fa = iron(q, base, tone, 10+i, .5, f=62., deep=.26, warm=.34 if left else .22, look=.6); f = f*(1.04-.46*np.clip(np.abs(th)/1.6, 0, 1)**2)[:, None]+(base*(1.70 if left else 1.45)*st)[:, None]*tone*mix(col(1, 1, 1), col(1.25, .98, .62), .5*sm(noise(q.P, 30, 82), .1, .5)); fa = np.clip(fa*.8+.16*st, .06, .44)
    if not left: f = mix(f, col(.200, .105, .055), .26*sm(noise(q.P, 40, 55), .1, .7))
    for n, (t0, t1) in enumerate(plates):
        crown = half == 'b' and n == 1; e = np.minimum(np.minimum(t-t0, t1-t), H*(1.02 if crown else 1.)-np.abs(ar)); on = np.abs(th) < 2.3 if not crown else np.abs(th) < 2.6; lead = np.clip(.9*(t-(t0+min(t1, L))/2)/(min(t1, L)-t0)*2, -1, 1); c1, a1 = plate(q, c, a, e, left, 0., (f, fa), edge=lead, inner=.0040); c, a = np.where(on[:, None], c1, c), np.where(on, a1, a); at = lambda T, y: [(T, s*y) for s in (-1, 1)]; ho = [p for T in ((t0+.0080, t1-.0075) if not crown else (t0+.0085,)) for p in at(T, H-.0088)]; d = np.min([np.hypot(t-T, arc-y) for T, y in ho], 0); d0 = np.stack([np.stack([t-T, arc-y], 1) for T, y in ho]); j = np.argmin([np.hypot(t-T, arc-y) for T, y in ho], 0); y = d0[j, np.arange(len(t)), 0]; R = .0023; kn = sm(d, R*1.1, R*.85)*on; c = c*(1-.55*line(d-R*1.35, R*.35)*on)[:, None]; c = mix(c, (col(.44, .37, .235) if left else col(.36, .335, .31))*np.clip(.85+.55*y/R, .3, 1.5)[:, None], kn); a = np.where(kn > .5, .44, a)
    for t0, t1, hw in pads: e = -box(t-(t0+t1)/2, pa, (t1-t0)/2, hw, .0055); m_ = np.abs(th) > 1.45; c1, a1 = plate(q, c, a, e, left, .102 if left else .080, edge=np.clip((t-(t0+t1)/2)/(t1-t0)*2, -1, 1), inner=.0036); c, a = np.where(m_[:, None], c1, c), np.where(m_, a1, a)
    for t0, r0 in rings: x, xa = hoop(q, (t-t0)/r0, ring, .32); m_ = np.abs(t-t0) < r0; c = c*(1-.65*line(np.maximum(np.abs(t-t0)-r0, 0), .0016))[:, None]; c, a = np.where(m_[:, None], x, c), np.where(m_, xa, a)
    if half == 'a':          # the pin of the middle joint
        x = (q.P-m)@frame(k, m, up); d = np.hypot(x[:, 1], x[:, 2]); s = (np.abs(X) > .80) & (d < .0150); b = (col(.25, .255, .265) if left else col(.150, .142, .137))*np.clip(1.+.35*x[:, 1]/.0125+.15*q.n2, .3, 1.5)[:, None]; b = b*(1-.7*line(d-.0050, .0010)-.75*line(d-.0125, .0012))[:, None]; b = mix(b, col(.50, .49, .47), line(d-.0106, .0010)*np.clip(.5+.7*q.n2, 0, 1)*.8); k_ = s & (d < .0125); c, a = np.where(s[:, None], np.where(k_[:, None], b, c*(1-.6*line(d-.0125, .0018))[:, None]), c), np.where(k_, .36, a); c = c*(1-.80*sm(t, L-.0045, L-.0005))[:, None]; a = a*(1-.8*sm(t, L-.0045, L-.0005))
    else: c = c*(1-.80*sm(t, .0045, .0005))[:, None]; a = a*(1-.8*sm(t, .0045, .0005))
    return c, a
def collar(q, i, left):
    k, m, t, w, h, *_ = FING[i]; y = (q.P-(k-KN[i]*.030))@KN[i]; x, xa = hoop(q, (y-.0275)/.0078, GOLD if left else col(.150, .143, .140), .34); z, za = hoop(q, (y-.0162)/.0058, col(.262, .268, .280) if left else LEATHER*1.15, .38 if left else .12); s = y > .0216; return np.where(s[:, None], x, z), np.where(s, xa, za)
def ball(q, i, half, left):
    """a dark ball in the joint, round it one ring of light, 3 to 4 mm wide"""
    k, m, *_ = FING[i]; o = k if half == 'a' else m; d = np.abs((q.P-o)@KN[i]); c = (.040+.020*q.n1+.012*q.n2)[:, None]*(col(.80, 1.02, 1.10) if left else col(1.10, .96, .88)); c = mix(c, col(.30, .31, .32) if left else col(.27, .235, .205), line(d-.0048, .0011)*np.clip(.6+.6*q.n2, 0, 1)*.8); l = np.clip(.25+.75*np.clip(1-d/.0019, 0, 1)+.12*q.n2, 0, 1); g = np.stack([np.interp(l, [0, .3, .7, 1], x) for x in (([.02, .06, .26, .62], [.10, .34, .74, .92], [.11, .35, .72, .88]) if left else ([.16, .62, .98, 1.], [.018, .09, .33, .58], [.008, .012, .035, .14]))], 1); s = d < .0019; return np.where(s[:, None], g, c*(1-.6*line(d-.0027, .0008))[:, None]), np.where(s, .5+.5*np.clip(.15+.75*l, .06, .95), .14)
def seas(pic):
    """the left cuff: how far it is to the wave and to its foam in metres, the drawing itself, and the fine streaks in the water"""
    from maps import at
    def ask(P): x, y = pic.cuff(np.clip(P[:, 2]/width(P), -.955, .955), np.clip((-.040-P[:, 0])/(-.040-lip(P)-.013), 0, 1.02)); return at(pic.dwave, x, y)*PX, at(pic.dfoam, x, y)*PX, at(pic.I, x, y), at(pic.soft, x, y)
    return ask
def maps(left):
    """what the drawing says (maps.py), kept from one run to the next"""
    from place import WORK, HERE, DRAWN; import maps as M; f = f'{WORK}/maps_{"sea" if left else "fire"}.pkl'
    if os.path.exists(f) and all(os.path.getmtime(f) > os.path.getmtime(g) for g in (HERE+'/maps.py', DRAWN+('gsea.png' if left else 'gfire.png'))): return pickle.load(open(f, 'rb'))
    r = (M.Sea if left else M.Fire)(); pickle.dump(r, open(f, 'wb')); return r
def skin(left, P, N, G, who, c0, a0, pic):
    """who: the name of the piece each place belongs to; c0, a0: colour and shine as they came from the sculpt. -> colour, shine"""
    c, a = np.array(c0, float), np.array(a0, float); q = At(np.asarray(P, float), np.asarray(N, float), np.asarray(G, float)); fire = None if left else Fire(pic); sea = seas(pic) if left else None
    for n in np.unique(who):
        m = np.nonzero(who == n)[0]; p = q.of(m); o = {'hand': lambda: hand(p, c0[m], a0[m], left, fire), 'Cuff': lambda: cuff(p, left, fire, sea), 'Rim': lambda: rim(p, left), 'Inside': lambda: (np.tile(col(.030, .026, .024), (len(m), 1))*(1+.3*p.n1)[:, None], np.full(len(m), .03)), 'Band': lambda: band(p, left), 'Bellows': lambda: bellows(p), 'Tongue': lambda: tongue(p), 'Fang': lambda: cut(p, col(.80, .82, .86), .50), 'Buckle': lambda: cut(At(p.P, p.N, p.G*A(1, -1, 1)), col(.62, .53, .37) if left else col(.60, .585, .57), .44), 'Cord': lambda: cord(p)}
        if n in o: c[m], a[m] = o[n]()
        elif n.startswith('col'): c[m], a[m] = collar(p, int(n[3]), left)
        elif n.startswith('ball'): c[m], a[m] = ball(p, int(n[4]), n[5], left)
        elif n[0] == 'f': c[m], a[m] = finger(p, int(n[1]), n[2], left)
    return np.clip(c, .004, 1), np.clip(a, 0, 1)
