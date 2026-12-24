"""Paint for the forest: ten layers of 1024 x 1024. Bark, rock and the masses of leaves repeat; sprays, boughs and small plants are cut-outs.
Leaves, needles and ferns are painted in brightness only: the game lays three colours over it, dark, middle and light, so one spray serves golden oaks and violet thorns alike.
Alpha is the outline where something is cut out, and the height of the relief on bark and rock.   python foliage.py [folder for a look at them]"""
import sys, math, numpy as np, cv2
from scipy.spatial import cKDTree
Q = 1024; NAMES = ['bark_oak', 'bark_twist', 'bark_fir', 'oak', 'twist', 'fir', 'plants', 'rock', 'mass', 'needles']
S = lambda v, a, b: (lambda t: t*t*(3-2*t))(np.clip((v-a)/(b-a), 0, 1))
def noise(fx, fy, seed, octaves=4, gain=.5, n=Q):
    """repeating noise from 0 to 1, fx waves across and fy waves up"""
    g = np.random.default_rng(seed); o = np.zeros((n, n), np.float32); a, t = 1., 0.
    for k in range(octaves):
        w, h = fx*2**k, fy*2**k
        if max(w, h) > n//2: break
        m = np.pad(g.random((h, w)).astype(np.float32), 3, mode='wrap'); x = ((np.arange(n)+.5)*w/n-.5+3).astype(np.float32); y = ((np.arange(n)+.5)*h/n-.5+3).astype(np.float32); X, Y = np.meshgrid(x, y); o += a*cv2.remap(m, X, Y, cv2.INTER_CUBIC); t += a; a *= gain
    o /= t; return np.clip((o-o.mean())/(o.std()*5.2)+.5, 0, 1)
def blur(a, s): p = int(s*4)+2; return cv2.GaussianBlur(np.pad(a, p, mode='wrap'), (0, 0), s)[p:-p, p:-p]
def slope(h, s=1.4): p = 8; q = cv2.GaussianBlur(np.pad(np.float32(h), p, mode='wrap'), (0, 0), s); return cv2.Sobel(q, cv2.CV_32F, 1, 0)[p:-p, p:-p], cv2.Sobel(q, cv2.CV_32F, 0, 1)[p:-p, p:-p]
def cells(nx, ny, long_, seed, warp=(.05, .05), jit=.42, x=None):
    """plates: how far to the border with the next one (0 at the crack), which plate, where on it. long_: how much taller than wide they count"""
    g = np.random.default_rng(seed); P = np.array([[(i+.5+g.uniform(-jit, jit)+.5*(j % 2))/nx % 1, (j+.5+g.uniform(-jit, jit))/ny % 1] for j in range(ny) for i in range(nx)]); K = np.array([1., 1./long_]); A = np.vstack([P+[a, b] for a in (-1, 0, 1) for b in (-1, 0, 1)])*K; ids = np.tile(np.arange(len(P)), 9)
    u = (np.arange(Q)+.5)/Q; X, Y = np.meshgrid(u, u); X = X if x is None else x % 1; X = X+(noise(3, 3, seed+1, 4)-.5)*warp[0]*2; Y = Y+(noise(3, 3, seed+2, 4)-.5)*warp[1]*2; p = np.stack([X, Y], -1).reshape(-1, 2)*K; d, i = cKDTree(A).query(p, k=3); e = 9.
    for j in (1, 2): a, b = A[i[:, 0]], A[i[:, j]]; e = np.minimum(e, np.abs(((p-(a+b)/2)*(b-a)).sum(1))/np.maximum(np.linalg.norm(b-a, axis=1), 1e-6))
    return (e*nx).reshape(Q, Q).astype(np.float32), ids[i[:, 0]].reshape(Q, Q), ((p-A[i[:, 0]])*nx/K).reshape(Q, Q, 2).astype(np.float32), len(P)
def ramp(v, *C):
    """colours laid over brightness"""
    v = np.clip(v, 0, 1)[..., None]*(len(C)-1); o = np.zeros(v.shape[:2]+(3,), np.float32); C = np.float32(C)
    for i in range(len(C)-1): o = np.where((v >= i), C[i]+(C[i+1]-C[i])*np.clip(v-i, 0, 1), o)
    return o
def strokes(v, n, seed, long_, wide, amount, where=None):
    """brush strokes along the grain"""
    g = np.random.default_rng(seed); o = np.zeros((Q, Q), np.float32)
    for _ in range(n):
        x, y = g.random(2)*Q; L = g.uniform(*long_); w = g.uniform(*wide); b = g.normal(0, .012); a = g.choice([-1, 1])*g.uniform(.4, 1); pts = [(x+math.sin(b)*L*t*4, y+L*(t-.5)) for t in np.linspace(0, 1, 5)]; P = [(px-w*math.sin(math.pi*t)**.7, py) for (px, py), t in zip(pts, np.linspace(0, 1, 5))]+[(px+w*math.sin(math.pi*t)**.7, py) for (px, py), t in zip(pts[::-1], np.linspace(1, 0, 5))]
        for ox in (-Q, 0, Q):
            for oy in (-Q, 0, Q): cv2.fillPoly(o, [np.int32((np.float32(P)+[ox, oy])*16)], a, cv2.LINE_AA, 4)
    return v+blur(o, 1.2)*amount*(1 if where is None else where)
# ---------------------------------------------------------------- bark and rock
def bark_oak():
    """long thick plates with deep warm cracks, lit from above on the left"""
    e, i, q, n = cells(8, 4, 2.3, 3, (.034, .020), .45); g = np.random.default_rng(4); own = g.uniform(-1, 1, n)[i]; grain = noise(44, 5, 5, 3); mid = noise(10, 6, 6, 5); wide = noise(5, 3, 9, 2); k = S(e+(mid-.5)*.10, .004, .045+.085*wide); top = S(e, .06, .50); e2, i2, q2, n2 = cells(15, 9, 2.6, 13, (.02, .02)); fis = S(e2+(mid-.5)*.2, .0, .09); h = k*(.60+.20*top+.12*own+.10*fis)+.11*grain*k+.08*mid; gx, gy = slope(h, 1.3); v = .045+k*(.36+.17*top+.12*own+.09*fis)+.17*(grain-.5)*k+.15*(mid-.5)*k; v = strokes(v, 420, 7, (40, 170), (1.2, 3.6), .07, k); v += np.clip(-(gx*.62+gy*.46)*1.05, -.22, .34)
    c = ramp(v, (.090, .052, .046), (.235, .148, .110), (.415, .288, .200), (.610, .465, .325), (.840, .705, .525)); warm = (noise(3, 3, 8, 2)-.5)[..., None]*np.float32([.08, .01, -.08]); return np.dstack([np.clip(c*(1+warm*2+own[..., None]*np.float32([.05, 0, -.05])), 0, 1), np.clip(h, 0, 1)])
def bark_twist():
    """old wood in long shreds that run side by side, split open and part round an eye"""
    u = (np.arange(Q)+.5)/Q; X, Y = np.meshgrid(u, u); g = np.random.default_rng(21); x = X+.0; knots = [(.27, .30, .070), (.74, .72, .055)]
    for cx, cy, r in knots: dx = (X-cx+.5) % 1-.5; dy = ((Y-cy+.5) % 1-.5)*.40; d = np.hypot(dx, dy); x = x-np.sign(dx)*r*.80*np.exp(-(d/(r*1.35))**2)*S(np.abs(dx), 0, r*.5)
    x = x+(noise(2, 1, 22, 3)-.5)*.13+(noise(5, 3, 23, 3)-.5)*.040; along = lambda f, y=Y: cv2.remap(np.pad(f, 2, mode='wrap'), ((x % 1)*Q+1.5).astype(np.float32), (y*Q+1.5).astype(np.float32), cv2.INTER_LINEAR)
    e, i, q, n = cells(8, 3, 5.5, 31, (.012, .05), .46, x); own = g.uniform(-1, 1, n)[i]; e2, i2, q2, n2 = cells(17, 5, 7., 33, (.010, .04), .46, x+.03); own2 = g.uniform(-1, 1, n2)[i2]; fine = along(noise(90, 5, 25, 3)); mid = noise(9, 5, 26, 5); wide = noise(4, 3, 27, 2); k = S(e+(fine-.5)*.10+(mid-.5)*.10, .0, .030+.10*wide); fis = S(e2+(fine-.5)*.16, .0, .10); edge = S(e, .28, .05)*k; h = k*(.50+.20*own+.11*own2+.14*fis)+.14*fine*k+.08*mid+.06*edge*(own > 0)
    ring = hole = 0
    for cx, cy, r in knots: d = np.hypot((X-cx+.5) % 1-.5, ((Y-cy+.5) % 1-.5)*.58)*(1+.25*(mid-.5)); ring = ring+np.exp(-((d-r*.62)/(r*.13))**2); hole = np.maximum(hole, S(d, r*.46, r*.30))
    h = h*(1-hole)+ring*.26; gx, gy = slope(h, 1.2); v = .070+k*(.27+.13*own+.08*own2+.10*fis)+.24*(fine-.5)*k+.20*(mid-.5)*k+.06*edge; v = strokes(v, 460, 37, (50, 200), (.9, 2.6), .08, k); v += np.clip(-(gx*.60+gy*.44)*1.0, -.20, .30); v = v*(1-.80*hole)
    c = ramp(v, (.050, .038, .062), (.158, .124, .160), (.312, .258, .296), (.500, .438, .455), (.740, .680, .665)); cool = (noise(3, 2, 28, 2)-.5)[..., None]*np.float32([-.05, .0, .09]); return np.dstack([np.clip(c*(1+cool*2+own[..., None]*np.float32([.07, .01, -.05])), 0, 1), np.clip(h, 0, 1)])
def bark_fir():
    """scales that overlap like shingles, reddish where they broke off"""
    e, i, q, n = cells(8, 9, 1.7, 41, (.04, .04), .45); g = np.random.default_rng(42); own = g.uniform(-1, 1, n)[i]; lift = np.clip(.5+q[..., 1]*.55, 0, 1); mid = noise(8, 6, 43, 5); fine = noise(56, 12, 44, 3); wide = noise(4, 4, 46, 2); e2, i2, q2, n2 = cells(17, 17, 1.4, 45, (.03, .03)); own2 = g.uniform(-1, 1, n2)[i2]; k = S(e+(mid-.5)*.18, .0, .05+.12*wide); flake = S(e2+(mid-.5)*.2, 0, .10)
    h = k*(.42+.24*lift+.14*own+.08*own2+.07*flake)+.12*fine+.08*mid; gx, gy = slope(h, 1.4); v = .115+k*(.25+.14*own+.08*own2+.08*flake+.08*lift)+.20*(fine-.5)*k+.20*(mid-.5)*k; v = strokes(v, 260, 47, (20, 70), (1., 3.), .06, k); v += np.clip(-(gx*.56+gy*.40)*1.05, -.20, .30)
    c = ramp(v, (.085, .050, .048), (.215, .132, .106), (.372, .246, .188), (.560, .410, .315), (.780, .640, .510)); red = (S(own2, .30, 1.)*k*.5)[..., None]*np.float32([.13, -.02, -.07]); return np.dstack([np.clip(c*(1+red), 0, 1), np.clip(h, 0, 1)])
def rock():
    """broad chipped faces, thin beds of stone, a few long cracks"""
    e, i, q, n = cells(4, 4, 1.15, 61, (.045, .045), .46); g = np.random.default_rng(62); own = g.uniform(-1, 1, n)[i]; tilt = (g.normal(0, .5, (n, 2))[i]*q).sum(-1); e2, i2, q2, n2 = cells(10, 12, .8, 63, (.022, .022)); own2 = g.uniform(-1, 1, n2)[i2]; tilt2 = (g.normal(0, .5, (n2, 2))[i2]*q2).sum(-1); y = (np.arange(Q)[:, None]+.5)/Q; mid = noise(6, 6, 64, 5); fine = noise(80, 80, 65, 2); bed = (y*7+(noise(3, 2, 66, 3)-.5)*1.8) % 1; bed = S(np.abs(bed-.5), .015, .10); some = S(noise(3, 4, 67, 2), .45, .62); e3, *_ = cells(3, 3, 1.4, 71, (.06, .06), .46); long_ = (1-S(e3, .0, .022))*S(noise(4, 4, 69, 2), .46, .60)
    k = S(e+(mid-.5)*.08, .0, .045); k2 = S(e2, .0, .045); h = .34+.20*k+.16*tilt+.07*own+.07*tilt2+.04*k2+.08*bed*some+.10*(mid-.5)-.30*long_; gx, gy = slope(h, 1.2); v = .43+.10*own+.20*tilt+.12*tilt2+.06*own2+.26*(mid-.5)+.09*(fine-.5)-.18*(1-k)-.04*(1-k2)-.09*(1-bed)*some-.30*long_; v += np.clip(-(gx*.55+gy*.65)*1.3, -.24, .36)
    c = ramp(v, (.085, .082, .095), (.255, .245, .250), (.455, .440, .425), (.655, .640, .605), (.880, .865, .820)); warm = (noise(3, 3, 70, 3)-.5)[..., None]*np.float32([.12, .02, -.12]); return np.dstack([np.clip(c*(1+warm*1.4), 0, 1), np.clip(h, 0, 1)])
# ---------------------------------------------------------------- leaves
class Sheet:
    """a cut-out, painted twice as large as it is needed. v brightness, a outline"""
    def __init__(s, w, h, k=2): s.k = k; s.w, s.h = w, h; s.v = np.zeros((h*k, w*k), np.float32); s.a = np.zeros((h*k, w*k), np.float32)
    def fill(s, P, v, soft=0., only=False):
        """a shape in brightness v (a number, or f(X, Y) in pixels). soft: how far its edge fades. only: no new outline, just shade on what is there"""
        P = np.float32(P)*s.k; pad = int(soft*s.k*3)+2; x0, y0 = np.maximum(np.floor(P.min(0)).astype(int)-pad, 0); x1, y1 = np.minimum(np.ceil(P.max(0)).astype(int)+pad, [s.w*s.k, s.h*s.k])
        if x1-x0 < 2 or y1-y0 < 2: return
        m = np.zeros((y1-y0, x1-x0), np.float32); cv2.fillPoly(m, [np.int32(np.round((P-[x0, y0])*16))], 1., cv2.LINE_AA, 4)
        if soft: m = cv2.GaussianBlur(m, (0, 0), soft*s.k)
        if callable(v): X, Y = np.meshgrid(np.arange(x0, x1)/s.k, np.arange(y0, y1)/s.k); v = v(X, Y)
        a, b = s.a[y0:y1, x0:x1], s.v[y0:y1, x0:x1]
        if only: b[:] = b*(1-m*v); return
        b[:] = b*(1-m)+v*m; a[:] = np.maximum(a, m)
    def out(s): return cv2.resize(s.v, (s.w, s.h), interpolation=cv2.INTER_AREA), cv2.resize(s.a, (s.w, s.h), interpolation=cv2.INTER_AREA)
def leaf(sh, x, y, a, L, wide, bend, v, g, form='oak', shade=.45):
    """one leaf from its stalk at x, y in direction a (0 is up): two halves, one in the light, a rib, a bright rim, and its shadow on what lies below"""
    n = 13; t = np.linspace(0, 1, n); ang = a+bend*(t-.15); step = np.stack([np.sin(ang), -np.cos(ang)], 1); mid = np.vstack([[0, 0], np.cumsum((step[1:]+step[:-1])/2*(1/(n-1)), 0)])*L+[x, y]; nrm = np.stack([np.cos(ang), np.sin(ang)], 1)
    w = {'oak': np.sin(np.pi*np.clip(t, 0, 1)**.80)**.72*(1-.28*t), 'lance': np.sin(np.pi*np.clip(t, 0, 1)**.66)**.85*(1-.42*t), 'round': np.sin(np.pi*np.clip(t, 0, 1)**.9)**.55}[form]*L*wide; l, r = mid-nrm*w[:, None], mid+nrm*w[:, None]; O = np.vstack([l, r[::-1]])
    if shade: sh.fill(O+[L*.05, L*.075], shade, L*.030, True)
    lit = 1 if math.cos(a+.9) > 0 else -1          # the light comes from above on the left
    along = lambda X, Y: np.clip(((X-x)*math.sin(a+bend*.35)-(Y-y)*math.cos(a+bend*.35))/L, 0, 1)
    sh.fill(O, lambda X, Y: v*(.60+.50*along(X, Y)))
    A, B = (l, r) if lit > 0 else (r, l); sh.fill(np.vstack([A, mid[::-1]]), lambda X, Y: v*(.74+.56*along(X, Y))); inner = mid+(B-mid)*.62; sh.fill(np.vstack([mid, inner[::-1]]), lambda X, Y: v*(.52+.44*along(X, Y)))
    for q in np.linspace(.22, .74, 4):          # veins
        i = int(q*(n-1)); f = min(i+2, n-1)
        for side in (l, r): p, e = mid[i], mid[f]+(side[f]-mid[f])*.84; d = (e-p)/max(np.linalg.norm(e-p), 1e-6); o = np.array([-d[1], d[0]])*L*.0085; sh.fill([p-o, p+o, e], v*(.60+.45*q))
    o = nrm*(L*.017*(1-t*.8))[:, None]; sh.fill(np.vstack([mid-o, (mid+o)[::-1]]), v*1.34)
    k = slice(3, n); rim = A+(mid-A)*.13; sh.fill(np.vstack([A[k], rim[k][::-1]]), lambda X, Y: v*(1.02+.46*along(X, Y)))
def twig(sh, P, w0, w1, v):
    P = np.float32(P); d = np.gradient(P, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6); o = np.stack([-d[:, 1], d[:, 0]], 1)*np.linspace(w0, w1, len(P))[:, None]; sh.fill(np.vstack([P-o, (P+o)[::-1]]), v)
def fan(seed, form='oak', size=.30, wide=.27, rings=((15, 1.), (13, .82), (10, .62), (7, .42), (3, .22)), ragged=.05, droop=0., w=512):
    """a bunch of leaves seen from outside. They spread from a hidden twig low in the picture: those that reach far lie below, the short ones on top, and it fills its square"""
    g = np.random.default_rng(seed); sh = Sheet(w, w); c = np.array([w*.5, w*.69])
    for q, (n, r) in enumerate(rings):
        off = g.random()
        for i in g.permutation(n):
            a = ((i+off)/n*2-1)*math.pi+g.normal(0, .07); d = np.array([math.sin(a), -math.cos(a)]); far = 1/((abs(d[0])/(w*.485))**2.6+(abs(d[1])/(w*(.675 if d[1] < 0 else .295)))**2.6)**(1/2.6); L = w*size*g.uniform(.86, 1.12)*(.80+.20*r); R = min(far*r*(1+g.normal(0, ragged)), far*.99); p = c+d*max(R-L, -L*.42); a += g.normal(0, .13)+droop*math.copysign(1, a); over = p+np.array([math.sin(a), -math.cos(a)])*L; m = w*.012; k = max(0, m-over[0], over[0]-(w-m), m-over[1], over[1]-(w-m)); up = (c[1]-(p[1]+over[1])/2)/(w*.69)
            leaf(sh, *p, a, max(L-k, L*.6), wide*g.uniform(.90, 1.12), math.copysign(1, a)*g.uniform(-.12, .36)+droop*.8*math.copysign(1, a), (.41+.27*up+.17*q/(len(rings)-1))*g.uniform(.84, 1.16), g, form, .42)
    return sh.out()
def moss(seed, w=512):
    """a beard of moss: gathered above, thin and uneven below"""
    g = np.random.default_rng(seed); sh = Sheet(w, w)
    for k in range(210):
        q = k/209; z = np.clip(g.normal(0, .40), -1, 1); L = w*(.95-.60*abs(z)**1.3)*g.uniform(.40, 1.)*(1-.12*q); y0 = w*(.02+.15*abs(z)**1.6+g.uniform(0, .035)); f, a, s0 = g.uniform(4, 9), g.uniform(.003, .010), g.uniform(0, 6.28); P = [(w*(.5+z*(.20+.13*min(1, t*2.2)))+math.sin(t*f+s0)*w*a*(.3+t*1.8), y0+(L-y0)*t) for t in np.linspace(0, 1, 11)]
        if L > y0+20: twig(sh, P, w*g.uniform(.0035, .0085), w*.0012, (.16+.42*q)*g.uniform(.78, 1.22))
    v, a = sh.out(); return v, np.clip(a*1.2, 0, 1)
def frond(seed, w=512):
    """a fern leaf: a rib and pairs of leaflets, long below and short towards the tip"""
    g = np.random.default_rng(seed); sh = Sheet(w, w); T = [np.array([w*.5+math.sin(t*2.2)*w*.018, w*.99-w*.955*t]) for t in np.linspace(0, 1, 24)]
    for t in np.linspace(.975, .10, 17):
        i = min(int(t*23), 22); p = T[i]+(T[i+1]-T[i])*(t*23-i); L = w*.485*(1-t)**.72*min(1, .62+t*2.4)
        for s in (-1, 1): leaf(sh, *p, s*(1.22-.50*t), max(L, w*.05), .150, -s*.34, (.42+.36*t)*g.uniform(.88, 1.12)*(1.10 if s < 0 else .92), g, 'lance', .34)
    twig(sh, T, w*.011, w*.003, .74); return sh.out()
def bough(seed, w=512, h=1024):
    """a bough of a fir: a stem with side shoots, all in needles that point outwards. Below them lies their own shadow, so it is dense"""
    g = np.random.default_rng(seed); sh = Sheet(w, h); at = lambda t: np.array([w*.5+math.sin(t*2.6+seed)*w*.030*t, h*.99-h*.925*t]); shoots = []
    for i, t in enumerate(np.linspace(.035, .94, 25)): s = 1 if i % 2 else -1; shoots.append((at(t), s*(1.16-.42*t+g.normal(0, .05)), w*(.555*math.sin(math.pi*min(1, (1-t)*.76+.19))**.70)*g.uniform(.92, 1.05), s, t))
    def comb(p, a, L, bend, v, n, nl, wide):
        """one shoot: needles from its root to its tip, the lower ones dark, the upper ones light"""
        for layer in range(4):
            for k in range(n):
                t = (k+g.random())/n; q = a+bend*t; b = p+np.array([math.sin(a+bend*t*.5), -math.cos(a+bend*t*.5)])*L*t; s = 1 if g.random() < .5 else -1; o = q+s*g.uniform(.22, .92)*(1-.35*t); l = nl*g.uniform(.74, 1.15)*(1-.24*t); e = b+np.array([math.sin(o), -math.cos(o)])*l; d = np.array([math.cos(o), math.sin(o)])*wide; x = np.clip(e[0], w*.012, w*.988); e = np.array([x, max(e[1], h*.006)]); sh.fill([b-d, b+d, e+d*.3, e-d*.3], v*(.26+.17*layer+.18*t)*g.uniform(.78, 1.22))
    body = lambda s: [at(t)+np.array([math.sin(a), -math.cos(a)])*L*.62 for (_, a, L, q, t) in shoots if q == s]
    sh.fill([at(0), *body(-1), at(.96), *body(1)[::-1]], .13)
    for p, a, L, s, t in shoots: sh.fill([p+np.array([math.cos(a), math.sin(a)])*-L*.13, p+np.array([math.cos(a), math.sin(a)])*L*.13, p+np.array([math.sin(a), -math.cos(a)])*L], .34, 9, True); comb(p, a, L*.90, -s*.30, .60+.22*t, max(12, int(L/w*66)), w*.105, w*.0080)
    comb(at(0), 0, h*.90, 0, .88, 80, w*.105, w*.0080); v, a = sh.out(); return v, np.clip(a*1.25, 0, 1)
def mass(seed=5):
    """leaves over leaves, no gap: what one sees behind the sprays"""
    g = np.random.default_rng(seed); sh = Sheet(Q, Q, 1); sh.v[:] = .10; sh.a[:] = 1; N = 330; fl = noise(3, 3, 6, 3); cl = noise(4, 4, 7, 3)
    for i in range(N):
        x, y = g.random(2)*Q; a = (fl[int(y), int(x)]-.5)*7+math.pi+g.normal(0, .55); L = g.uniform(130, 185); v = (.16+.40*i/N)*(.55+.9*cl[int(y), int(x)])*g.uniform(.84, 1.16); st = g.bit_generator.state
        for ox in (-Q, 0, Q):
            for oy in (-Q, 0, Q):
                if -200 < x+ox < Q+200 and -200 < y+oy < Q+200: leaf(sh, x+ox, y+oy, a, L, .27, .2, v, g, 'oak', .5)
    return np.dstack([sh.v]*3+[np.ones((Q, Q), np.float32)])
def needles(seed=9):
    g = np.random.default_rng(seed); sh = Sheet(Q, Q, 1); sh.v[:] = .08; cl = noise(4, 5, 10, 3); fl = noise(4, 3, 11, 2)
    for i in range(5200):
        x, y = g.random(2)*Q; a = math.pi+(fl[int(y), int(x)]-.5)*3.4+g.normal(0, .42); L = g.uniform(44, 92); v = (.12+.40*i/5200)*(.5+1.*cl[int(y), int(x)])*g.uniform(.75, 1.25); e = np.array([math.sin(a), -math.cos(a)])*L; d = np.array([math.cos(a), math.sin(a)])*g.uniform(1.8, 3.4)
        for ox in (-Q, 0, Q):
            for oy in (-Q, 0, Q):
                if -100 < x+ox < Q+100 and -100 < y+oy < Q+100: b = np.array([x+ox, y+oy]); sh.fill([b-d, b+d, b+e+d*.2, b+e-d*.2], v)
    return np.dstack([sh.v]*3+[np.ones((Q, Q), np.float32)])
def plants():
    """in their own colours: petals, the cap of a mushroom from above, berries, a broad blade"""
    o = np.zeros((Q, Q, 4), np.float32); H = Q//2; g = np.random.default_rng(31); u = (np.arange(H)+.5)/H*2-1; X, Y = np.meshgrid(u, u); r, a = np.hypot(X, Y), np.arctan2(Y, X)
    # a blossom: six petals with a warm heart
    k = np.abs(np.sin(a*3)); rim = .52+.40*k**.55; p = S(rim-r, 0, .025); vein = .5+.5*np.cos(a*36); edge = S(r/rim, .55, 1.); c = ramp(.30+.62*S(r, .16, .80)-.07*vein*(1-edge)-.24*(1-k)**2, (.55, .26, .10), (.90, .62, .28), (.97, .88, .74), (1., .98, .94)); heart = S(.215-r, 0, .03); dots = S(noise(24, 24, 32, 1, n=H), .52, .60); c = c*(1-heart[..., None])+ramp(.45+.45*dots-.3*S(r, .10, .21), (.34, .13, .02), (.82, .46, .05), (1., .86, .30))*heart[..., None]; o[:H, :H] = np.dstack([c, p])
    # a cap from above, pale spots, a lit rim. It fills its square, the shape comes from the model
    q = np.clip(r, 0, 1); v = .86-.46*q**1.4+.22*(noise(5, 5, 33, 3, n=H)-.5)+.10*np.cos(a*22)*S(q, .55, .95); c = ramp(v, (.03, .13, .15), (.06, .36, .36), (.20, .72, .62), (.72, 1., .84))
    for _ in range(17):
        t, d, s = g.random()*6.28, math.sqrt(g.random())*.80, g.uniform(.045, .105); m = S(s-np.hypot(X-math.cos(t)*d, Y-math.sin(t)*d), -.008, .016)[..., None]; c = c*(1-m)+np.float32([.86, 1., .90])*m
    o[:H, H:] = np.dstack([np.clip(c, 0, 1), np.ones((H, H))])
    # its stem and gills: left half stem, right half gills
    x = (np.arange(H)+.5)/H; XX, YY = np.meshgrid(x, x); st = ramp(.40+.32*YY+.26*(noise(20, 3, 34, 3, n=H)-.5)-.45*(np.abs(XX*4-1)**3), (.10, .15, .17), (.36, .46, .46), (.74, .84, .76)); gl = ramp(.30+.42*(.5+.5*np.cos(XX*H*.196))+.2*YY, (.02, .16, .17), (.10, .50, .48), (.55, .98, .80)); o[H:, :H] = np.dstack([np.where((XX < .5)[..., None], st, gl), np.ones((H, H))])
    # a broad blade with a pale rib
    sh = Sheet(H, H); leaf(sh, H*.5, H*.985, 0, H*.95, .20, .06, .66, g, 'lance', 0); v, al = sh.out(); o[H:, H:] = np.dstack([ramp(v, (.05, .16, .07), (.20, .42, .12), (.58, .76, .26), (.90, .96, .56)), al]); return o
def grey(v, a): return np.dstack([v, v, v, a])
def four(*C): return np.vstack([np.hstack([grey(*C[0]), grey(*C[1])]), np.hstack([grey(*C[2]), grey(*C[3])])])
def bleed(L):
    """the colour of a cut-out goes on beyond its outline, so no dark seam shows from afar"""
    a = L[..., 3]; m = (a > .35).astype(np.float32); c = L[..., :3]*m[..., None]; w = m.copy(); out, got = c.copy(), m > 0
    for s in (2, 5, 12, 30, 80): b, bw = cv2.GaussianBlur(c, (0, 0), s), cv2.GaussianBlur(w, (0, 0), s); new = ~got & (bw > .004); out[new] = (b/np.maximum(bw, 1e-6)[..., None])[new]; got |= new
    out[~got] = c.sum((0, 1))/max(w.sum(), 1); L = L.copy(); L[..., :3] = np.clip(out, 0, 1); return L
def layers():
    long_ = ((15, 1.), (13, .82), (10, .64), (6, .46)); leafs = [four(fan(1), fan(2, size=.33), fan(3, size=.27, rings=((17, 1.), (15, .84), (13, .67), (9, .48), (4, .28))), frond(4)), four(fan(11, 'lance', .44, .165, long_, .10, .05), fan(12, 'lance', .47, .16, long_, .12, .09), fan(13, 'lance', .40, .175, long_, .08), moss(14)), np.hstack([grey(*bough(21)), grey(*bough(22))])]; o = [bark_oak(), bark_twist(), bark_fir(), *map(bleed, leafs), bleed(plants()), rock(), mass(), needles()]; return np.stack(o).astype(np.float32)
if __name__ == '__main__':
    import os, time; t = time.time(); L = layers(); d = sys.argv[1] if len(sys.argv) > 1 else '.'; print(L.shape, round(time.time()-t, 1), 's'); np.save(d+'/layers.npy', L.astype(np.float16))
    chk = (np.indices((Q, Q)).sum(0)//32 % 2)[..., None]*.06+.30; row = [l[..., :3] if i in (0, 1, 2, 7, 8, 9) else l[..., :3]*l[..., 3:]+chk*(1-l[..., 3:]) for i, l in enumerate(L)]; img = np.vstack([np.hstack(row[:5]), np.hstack(row[5:])]); cv2.imwrite(d+'/layers.jpg', cv2.resize(np.uint8(np.clip(img, 0, 1)[..., ::-1]*255), None, fx=.42, fy=.42, interpolation=cv2.INTER_AREA), [1, 92])
