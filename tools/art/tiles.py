"""Seamless hand-painted ground tiles. Neutral in colour (average grey); the map's big colour painting tints them. Alpha = height."""
import paths as _P
import numpy as np, cv2, math
N = 1024; OUT = (_P.WORLD+'/')
R = np.random.default_rng(12)
def tnoise(f, seed=0, oct=4, gain=.5):
    """tiling value noise"""
    g = np.random.default_rng(seed); o = np.zeros((N, N), np.float32); a = 1; t = 0
    for k in range(oct):
        n = f*2**k
        if n > N//2: break
        m = g.random((n, n)).astype(np.float32); m = np.pad(m, 3, mode='wrap'); s = N/n; x = (np.arange(N)+.5)/s-.5+3; mx, my = np.meshgrid(x.astype(np.float32), x.astype(np.float32)); o += a*cv2.remap(m, mx, my, cv2.INTER_CUBIC); t += a; a *= gain
    return np.clip(o/t, 0, 1)
class Canvas:
    def __init__(s, col): s.c = np.full((N, N, 3), 0, np.float32); s.c[:] = col; s.h = np.zeros((N, N), np.float32)
    def poly(s, P, col, h):
        """fills a small shape, wrapping at the edges; col may be per-vertex-end pair for a gradient along x of P[0]->P[-1]"""
        P = np.asarray(P, np.float32); lo = P.min(0); hi = P.max(0)
        for ox in (-N, 0, N):
            if hi[0]+ox < 0 or lo[0]+ox > N: continue
            for oy in (-N, 0, N):
                if hi[1]+oy < 0 or lo[1]+oy > N: continue
                q = np.int32(np.round((P+[ox, oy])*16)); cv2.fillPoly(s.c, [q], col, cv2.LINE_AA, 4); cv2.fillPoly(s.h, [q], float(h), cv2.LINE_AA, 4)
def neutral(c, contrast=1., sat=1.):
    """keeps detail and small hue shifts, pushes the average to mid grey"""
    l = c@np.float32([.3, .59, .11]); m = l.mean(); d = (l-m)/max(l.std(), 1e-4); g = np.clip(.5+d*.13*contrast, .06, .98); hue = (c+.02)/(l[..., None]+.02); hue = 1+(hue/hue.reshape(-1, 3).mean(0)-1)*sat; return np.clip(g[..., None]*hue, 0, 1)
def save(name, c, h): h = np.clip((h-np.percentile(h, 1))/(np.percentile(h, 99)-np.percentile(h, 1)), 0, 1); np.save(OUT+name+'.npy', np.dstack([c, h]).astype(np.float16)); cv2.imwrite(OUT+name+'.png', np.uint8(np.clip(c, 0, 1)[..., ::-1]*255)); print(name, c.mean((0, 1)).round(3))
def blade(x, y, a, L, w, bend): p = []; q = []; n = 5; [(p.append((x+math.cos(a+bend*t)*L*t-math.sin(a+bend*t)*w*(1-t)**.8*.5, y+math.sin(a+bend*t)*L*t+math.cos(a+bend*t)*w*(1-t)**.8*.5)), q.append((x+math.cos(a+bend*t)*L*t+math.sin(a+bend*t)*w*(1-t)**.8*.5, y+math.sin(a+bend*t)*L*t-math.cos(a+bend*t)*w*(1-t)**.8*.5))) for t in np.linspace(0, 1, n)]; return p+q[::-1]
def grass():
    C = Canvas((.10, .13, .07)); fl = tnoise(4, 5, 2)*6.28*1.5; cl = tnoise(7, 9, 3); n = 13000
    for i in range(n):
        x, y = R.random(2)*N; d = i/n; k = cl[int(y), int(x)]; a = fl[int(y), int(x)]+R.normal(0, .75); L = R.uniform(34, 78)*(.7+.6*k); v = (.16+.52*d)*(.62+.75*k)*R.uniform(.82, 1.16); t = R.random(); col = np.array([.74+.40*t, 1.02, .46-.16*t])*v; C.poly(blade(x, y, a, L, R.uniform(5, 10.5), R.normal(0, .7)), tuple(map(float, col)), d*.7+k*.4)
    for i in range(150): x, y = R.random(2)*N; r = R.uniform(4, 8); [C.poly([(x+math.cos(a+k*1.57)*r*1.0+math.cos(q)*r*.75, y+math.sin(a+k*1.57)*r+math.sin(q)*r*.75) for q in np.linspace(0, 6.28, 9)[:-1]], tuple(np.array([.62, .92, .34])*R.uniform(.6, .9)), 1.05) for a in (R.random()*6.28,) for k in range(3)]
    save('grass', neutral(C.c, 1.05, .8), C.h)
def stones(C, n, rmin, rmax, tone, seed, flat=.75, sides=9, light=(-.6, -.8)):
    g = np.random.default_rng(seed)
    for i in range(n):
        x, y = g.random(2)*N; r = rmin*(rmax/rmin)**(g.random()**2.2); a0 = g.random()*6.28; el = g.uniform(.65, 1.); A = np.linspace(0, 2*np.pi, sides+1)[:-1]+g.normal(0, .12, sides); rr = r*g.uniform(.84, 1.1, sides); P = np.stack([np.cos(A)*rr, np.sin(A)*rr*el], 1); c, s = math.cos(a0), math.sin(a0); P = P@np.array([[c, s], [-s, c]])+[x, y]; v = tone*g.uniform(.72, 1.25); t = g.uniform(-.06, .06); b = np.array([1+t, 1., 1-t])
        C.poly(P+[r*.18, r*.24], tuple(b*tone*.24), .2); C.poly(P, tuple(b*v*.72), .55+.3*r/rmax); C.poly((P-[x, y])*.80+[x+light[0]*r*.09, y+light[1]*r*.09], tuple(b*v), .65+.3*r/rmax); C.poly((P-[x, y])*.42+[x+light[0]*r*.26, y+light[1]*r*.26], tuple(b*v*1.10), .7+.3*r/rmax)
def dirt():
    C = Canvas((.42, .34, .26)); a, b, c = tnoise(5, 21, 4), tnoise(18, 22, 4), tnoise(70, 23, 3); C.c *= (.62+.62*a+.34*(b-.5)+.26*(c-.5))[..., None]; C.h = .35*a+.2*b
    for i in range(1500): x, y = R.random(2)*N; q = a[int(y), int(x)]; L = R.uniform(16, 64); C.poly(blade(x, y, R.normal(.4, .5), L, R.uniform(3, 9), R.normal(0, .3)), tuple(np.array([.46, .37, .28])*(.55+.8*q)*R.uniform(.80, 1.22)), .3+.3*q)
    stones(C, 170, 4, 19, .40, 25); stones(C, 520, 2.2, 5, .40, 26, sides=6); save('dirt', neutral(C.c, .95, .5), C.h)
def voronoi(cells, jit, seed, relax=2):
    g = np.random.default_rng(seed); n = cells; P = np.array([[(i+.5+g.uniform(-jit, jit)+.5*(j % 2))/n, (j+.5+g.uniform(-jit, jit))/n] for j in range(n) for i in range(n)])*N % N; Q = np.vstack([P+[ox, oy] for ox in (-N, 0, N) for oy in (-N, 0, N)]); ids = np.tile(np.arange(len(P)), 9)
    from scipy.spatial import cKDTree
    X, Y = np.meshgrid(np.arange(N)+.5, np.arange(N)+.5); wx = (tnoise(9, seed+3, 3)-.5)*26; wy = (tnoise(9, seed+4, 3)-.5)*26; d, i = cKDTree(Q).query(np.stack([X+wx, Y+wy], -1).reshape(-1, 2), k=3); A, B = Q[i[:, 0]], Q[i[:, 1]]; p = np.stack([X+wx, Y+wy], -1).reshape(-1, 2); e = np.abs(((p-(A+B)/2)*(B-A)).sum(1))/np.maximum(np.linalg.norm(B-A, axis=1), 1e-6); B2 = Q[i[:, 2]]; e2 = np.abs(((p-(A+B2)/2)*(B2-A)).sum(1))/np.maximum(np.linalg.norm(B2-A, axis=1), 1e-6); return np.minimum(e, e2).reshape(N, N).astype(np.float32), ids[i[:, 0]].reshape(N, N), ((p-A)/N*n).reshape(N, N, 2).astype(np.float32), len(P)
def slabs(name, cells, jit, seed, gap, bev, tone, moss):
    e, i, q, n = voronoi(cells, jit, seed); g = np.random.default_rng(seed+9); v = g.uniform(.78, 1.18, n)[i]; t = g.uniform(-.05, .05, n)[i]; tilt = g.normal(0, .16, (n, 2))[i]; a, b, c = tnoise(6, seed+1, 4), tnoise(24, seed+2, 4), tnoise(90, seed+5, 3); gn = tnoise(11, seed+21, 3); k = np.clip((e-gap*(.25+1.7*gn))/(bev*(.6+.9*tnoise(8, seed+22, 2))), 0, 1); k = k*k*(3-2*k); face = v*(.80+.34*(a-.5)+.36*(b-.5)+.22*(c-.5)+(tilt*q).sum(-1)*1.1); hgt = k*(.8+.2*v)+.12*b; gx = cv2.Sobel(cv2.GaussianBlur(np.pad(np.float32(hgt), 8, mode="wrap"), (0, 0), 1.6), cv2.CV_32F, 1, 0)[8:-8, 8:-8]; gy = cv2.Sobel(cv2.GaussianBlur(np.pad(np.float32(hgt), 8, mode="wrap"), (0, 0), 1.6), cv2.CV_32F, 0, 1)[8:-8, 8:-8]; li = np.clip(-(gx*.6+gy*.8)*1.0, -.55, .55); cr = np.abs(tnoise(5, seed+7, 5, .62)-.5); face *= 1-.42*np.clip(1-cr/.010, 0, 1)*np.clip((tnoise(4, seed+17, 2)-.56)*9, 0, 1); col = np.stack([1+t, np.ones_like(t), 1-t], -1)*(tone*face*(1+li*.5))[..., None]; m = np.float32([.34, .42, .20])*(.35+.6*b+.3*c)[..., None]; g_ = np.clip(1-k*1.35+(b-.5)*.8*moss, 0, 1)[..., None]; col = col*(1-g_)+m*g_; save(name, neutral(col, 1.12, .32), hgt)
def mud():
    C = Canvas((.24, .24, .20)); a, b = tnoise(6, 41, 4), tnoise(30, 42, 4); C.c *= (.62+.6*a+.4*(b-.5))[..., None]; C.h = .3*a; stones(C, 520, 6, 40, .50, 43, sides=11); stones(C, 900, 3, 9, .46, 44, sides=7); save('mud', neutral(C.c, .9, .5), C.h)
def litter():
    C = Canvas((.16, .13, .14)); a, b, c = tnoise(5, 51, 4), tnoise(26, 52, 4), tnoise(90, 53, 3); C.c *= (.55+.75*a+.45*(b-.5)+.3*(c-.5))[..., None]; C.h = .3*a
    for i in range(2300):
        x, y = R.random(2)*N; r = R.uniform(9, 24); an = R.random()*6.28; k = R.random(); base = np.array([.46, .26, .24]) if k < .45 else np.array([.34, .26, .34]) if k < .8 else np.array([.52, .40, .26]); v = R.uniform(.45, 1.1)*(.4+.7*i/2300); ax, ay = math.cos(an), math.sin(an); P = [(x+ax*r*t*1.5-ay*s*r*.52*math.sin(math.pi*min(1, t*.96+.03))**.8, y+ay*r*t*1.5+ax*s*r*.52*math.sin(math.pi*min(1, t*.96+.03))**.8) for s, ts in ((1, np.linspace(0, 1, 7)), (-1, np.linspace(1, 0, 7))) for t in ts]; C.poly(np.array(P)+[2, 3], tuple(base*.12), .3); C.poly(P, tuple(base*v), .4+.5*i/2300); C.poly([(x, y), (x+ax*r*1.45-ay*.9, y+ay*r*1.45+ax*.9), (x+ax*r*1.45+ay*.9, y+ay*r*1.45-ax*.9)], tuple(base*v*.6), .5+.5*i/2300)
    for i in range(90): x, y = R.random(2)*N; C.poly(blade(x, y, R.random()*6.28, R.uniform(60, 170), R.uniform(4, 8), R.normal(0, .5)), tuple(np.array([.30, .24, .22])*R.uniform(.7, 1.2)), 1.)
    stones(C, 90, 4, 18, .36, 55); save('litter', neutral(C.c, .85, .42), C.h)
def cliff():
    a, b, c, d = tnoise(4, 61, 4), tnoise(14, 62, 5), tnoise(60, 63, 3), tnoise(3, 64, 3); y = np.arange(N)[:, None]/N; w = (y*7+d*1.6+a*.5) % 1.; st = np.abs(w-.5)*2; band = np.clip((st-.06)/.25, 0, 1); cr = np.clip(1-np.abs(tnoise(7, 66, 5, .6)-.5)/.012, 0, 1)*np.clip((tnoise(4, 69, 2)-.55)*9, 0, 1); lay = np.floor(y*7+d*1.6+a*.5); tone = .78+.22*np.sin(lay*12.9898)*1.; e, i, q, n = voronoi(7, .42, 67); k = np.clip((e-1.)/9, 0, 1); face = tone*(.62+.42*b+.24*(c-.5))*(.55+.45*band)*(.62+.38*k)*(1-.4*cr); hgt = band*.6+.4*k+.2*b; gy_ = cv2.Sobel(cv2.GaussianBlur(np.pad(np.float32(hgt), 8, mode="wrap"), (0, 0), 2), cv2.CV_32F, 0, 1)[8:-8, 8:-8]; face *= 1-np.clip(gy_*.9, -.5, .5); col = face[..., None]*np.float32([.60, .58, .56]); save('cliff', neutral(col, 1.15, .6), hgt)
for f in (grass, dirt, mud, litter, cliff): f()
slabs('paving', 6, .34, 71, 3.4, 12, .62, .8); slabs('basalt', 7, .42, 81, 2.8, 9, .50, .45)
L = [cv2.resize(cv2.imread(OUT+n+'.png'), (512, 512), interpolation=cv2.INTER_AREA) for n in ('grass', 'dirt', 'paving', 'basalt', 'mud', 'litter', 'cliff')]; cv2.imwrite((_P.TMP+'/tiles.jpg'), np.vstack([np.hstack(L[:4]), np.hstack(L[4:]+[np.zeros_like(L[0])])]))
