"""The sky over the battlefield, painted by calculation. A dry late afternoon over Sunreach (broken banks of cloud in warm cream and grey, quiet blue grey between them, a soft bright place at the sun),
a heavy evening over Duskmere (plum grey, torn open in a few places, the broken moon, few stars), one weather for both: the dusky deck comes to an end over the river, and its torn edge is the change.
All round at the rim real mountains: land lifted in three ranges and cut by water until it has ridges, gullies, cliffs and scree, with haze between the ranges.

How it is made, one step after the other:
    volumes, march     clouds are bodies made of noise. Every ray of the eye goes through them and asks how much light arrives there: from the sun of the game (keyDir in js/world.js), from the sky above,
                       from the bright rim of the sky far behind the sunny side. The composition (LOWS, SCUDS) says where there is more of them and where less
    land, strip        the ring of land, 5 to 46 km away, and what the eye sees of it
    moon               the ball the players know, cracked in two, in its old place
    paint              turns all that into colours: ramps in Lab, by hand. This is the place to change a colour
    brush              paints the finished picture once more, with broad strokes first and finer ones where there is something to see. So nothing looks like a photograph, and nothing like cotton wool
    encode             two files: sky.webp, 2048 x 2048, only light and dark (one byte for every point on the graphics card), and sky_c.webp, 512 x 512, the colours. The shader multiplies them (SKY in js/field.js)

The picture is the sky seen from below as a disc, the top in the middle, the horizon a circle of .4717 of the width (d.xz/(1+d.y), it keeps angles): no seam behind you, no pinched top, and the most points where
one looks: 16.9 for one degree at the horizon, 14.5 at 10 degrees, 11.3 at 30, 8.5 at the top. The old one had 5.7. On the graphics card: 5.6 MB and 1.05 MB.

    python tools/art/sky.py               paints and writes both files (some minutes, 2 GB; the slow steps are kept in WARTABLE_TMP/sky and done again only if their numbers change)
    python tools/art/sky.py -n [points]   a trial with so many points (default 768): writes nothing into the game, only WARTABLE_TMP/sky/trial.jpg
"""
import paths as _P
import os, sys, time, heapq, hashlib, inspect
T_ = _P.TMP+'/sky'; os.makedirs(T_, exist_ok=True); os.environ.setdefault('NUMBA_CACHE_DIR', T_+'/numba')
import numpy as np, cv2, numba as nb
from numba import njit, prange
F = np.float32; K = np.array([-.60, .62, .50]); K /= np.linalg.norm(K)          # keyDir in js/world.js
SC = .4717          # one radius of the horizon as a share of the picture's width
smooth = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
blur = lambda x, s: cv2.GaussianBlur(x.astype(F), (0, 0), s)
def toward(az, el): a, e = np.radians(az), np.radians(el); return np.array([np.sin(a)*np.cos(e), np.sin(e), np.cos(a)*np.cos(e)])          # degrees; 0 looks along +z, 90 along +x, the sunny home lies at 315, the dusky one at 135
def dome(S):
    """the direction of every point of the picture"""
    q = ((np.arange(S)+.5)/S-.5)/SC; X, Z = np.meshgrid(q, q); r2 = X*X+Z*Z; return np.stack([2*X/(1+r2), (1-r2)/(1+r2), 2*Z/(1+r2)], -1).astype(F)
def once(name, fn, *key):
    """does a slow step only once: the result is kept under the numbers it was made with"""
    f = f'{T_}/{name}_{hashlib.md5(repr(key).encode()).hexdigest()[:10]}.npy'
    if os.path.exists(f): return np.load(f)
    t = time.time(); o = fn(); np.save(f, o); print(name, round(time.time()-t, 1), 's', flush=True); return o
def source(*fs): return hashlib.md5(''.join(inspect.getsource(getattr(f, 'py_func', f)) for f in fs).encode()).hexdigest()

# ------------------------------------------------ noise in space that repeats every 1 in each direction
@njit(cache=True)
def u3(i, j, k, s):
    """a number between 0 and 1 for every place, always the same one"""
    h = (i*374761393+j*668265263+k*2147483647+s*1274126177) & 0xffffffff; h = ((h ^ (h >> 13))*1274126177) & 0xffffffff; return ((h ^ (h >> 16)) & 0xffffff)/16777216.
@njit(parallel=True, cache=True)
def cells(N, n, seed):
    """1 at the middle of a round cell, 0 between the cells: heads of cloud"""
    o = np.zeros((N, N, N), np.float32)
    for x in prange(N):
        for y in range(N):
            for z in range(N):
                px, py, pz = x*n/N, y*n/N, z*n/N; i, j, k = int(px), int(py), int(pz); best = 9.
                for a in range(-1, 2):
                    for b in range(-1, 2):
                        for c in range(-1, 2):
                            I, J, L = i+a, j+b, k+c; ii, jj, ll = I % n, J % n, L % n; dx, dy, dz = I+u3(ii, jj, ll, seed)-px, J+u3(ii, jj, ll, seed+1)-py, L+u3(ii, jj, ll, seed+2)-pz; d = dx*dx+dy*dy+dz*dz
                            if d < best: best = d
                o[x, y, z] = max(0., 1.-np.sqrt(best))
    return o
@njit(parallel=True, cache=True)
def waves(N, n, seed):
    """soft hills and hollows (Perlin's noise)"""
    o = np.zeros((N, N, N), np.float32)
    for x in prange(N):
        for y in range(N):
            for z in range(N):
                px, py, pz = x*n/N, y*n/N, z*n/N; i, j, k = int(px), int(py), int(pz); fx, fy, fz = px-i, py-j, pz-k; ux, uy, uz = fx*fx*fx*(fx*(fx*6-15)+10), fy*fy*fy*(fy*(fy*6-15)+10), fz*fz*fz*(fz*(fz*6-15)+10); r = 0.
                for a in range(2):
                    for b in range(2):
                        for c in range(2):
                            ii, jj, ll = (i+a) % n, (j+b) % n, (k+c) % n; gx, gy, gz = u3(ii, jj, ll, seed)*2-1, u3(ii, jj, ll, seed+1)*2-1, u3(ii, jj, ll, seed+2)*2-1; l = np.sqrt(gx*gx+gy*gy+gz*gz)+1e-6
                            r += (gx*(fx-a)+gy*(fy-b)+gz*(fz-c))/l*(ux if a else 1-ux)*(uy if b else 1-uy)*(uz if c else 1-uz)
                o[x, y, z] = r
    return o
def volumes():
    """-> the bodies of the clouds, what is torn off their edges, and plain noise; 128 x 128 x 128 each"""
    def make():
        N = 128; q = lambda v: ((v-np.percentile(v, .5))/(np.percentile(v, 99.5)-np.percentile(v, .5))).clip(0, 1).astype(F)
        p = np.clip(sum(waves(N, 4*2**k, 11+k)*.5**k for k in range(5))*.62+.5, 0, 1); w = [cells(N, n, 31+n) for n in (4, 8, 16, 32)]; lo = w[0]*.60+w[1]*.28+w[2]*.12; body = np.clip(lo*.9+p*(1-lo*.9), 0, 1); hi = w[1]*.6+w[2]*.28+w[3]*.12-1; body = np.clip((body-hi)/(1-hi), 0, 1)
        return np.stack([q(body), q(np.clip(cells(N, 6, 71)*.58+cells(N, 12, 72)*.28+cells(N, 24, 73)*.14, 0, 1)), q(np.clip(sum(waves(N, 3*2**k, 91+k)*.55**k for k in range(6))*.62+.5, 0, 1))])
    return once('volumes', make, 1)
@njit(cache=True, fastmath=True)
def tri(V, x, y, z):
    n = V.shape[0]; x = (x-np.floor(x))*n; y = (y-np.floor(y))*n; z = (z-np.floor(z))*n; i, j, k = int(x) % n, int(y) % n, int(z) % n; fx, fy, fz = x-int(x), y-int(y), z-int(z); a, b, c = (i+1) % n, (j+1) % n, (k+1) % n
    return ((V[i, j, k]*(1-fz)+V[i, j, c]*fz)*(1-fy)+(V[i, b, k]*(1-fz)+V[i, b, c]*fz)*fy)*(1-fx)+((V[a, j, k]*(1-fz)+V[a, j, c]*fz)*(1-fy)+(V[a, b, k]*(1-fz)+V[a, b, c]*fz)*fy)*fx
@njit(cache=True, fastmath=True)
def sst(a, b, x): t = min(max((x-a)/(b-a), 0.), 1.); return t*t*(3-2*t)

# ------------------------------------------------ clouds. Kilometres, the eye in the middle, y up. The wind blows along the river
RE = 2600.          # the earth is rounder here than it is, so the clouds sink behind the mountains sooner
GLOW = toward(310, 5)          # the bright rim of the sky that lights the dusky clouds from below
# b, t: lower and upper side. c: how much of the sky it covers. cvar: how unequal that is. L: size of a cloud. Lf, ero: size and strength of what is torn off. gain: how firm. sig: how dark. 0 over Sunreach, 1 over Duskmere. wall: more of it at the end of the deck
NAMES = 'b0 b1 t0 t1 tall c0 c1 cvar L flatten Lf ero0 ero1 gain sig0 sig1 shear belly stretch seed warp wall'.split()
LOW = dict(b0=1.45, b1=1.05, t0=2.25, t1=2.3, tall=.9, c0=.40, c1=.88, cvar=.5, L=4.0, flatten=1.25, Lf=.95, ero0=.72, ero1=.66, gain=2.0, sig0=16., sig1=26., shear=.55, belly=.55, stretch=.72, seed=0., warp=.45, wall=.45)
HIGH = dict(b0=4.3, b1=4.0, t0=4.95, t1=4.8, tall=.3, c0=.42, c1=.55, cvar=.7, L=4.6, flatten=.9, Lf=1.1, ero0=.6, ero1=.5, gain=1.2, sig0=5., sig1=7., shear=.0, belly=.2, stretch=.5, seed=.31, warp=.5, wall=.0)
SCUD = dict(b0=1.0, b1=.72, t0=1.22, t1=1.02, tall=.15, c0=-.30, c1=.40, cvar=.5, L=2.3, flatten=.9, Lf=.7, ero0=.8, ero1=.8, gain=1.5, sig0=9., sig1=20., shear=.25, belly=.12, stretch=.55, seed=.63, warp=.5, wall=.05)
# the composition: spots of the sky (direction, height, half width, half height in degrees, turn) with more (+) or less (-) cloud
LOWS = [(309, 38, 17, 12, 0, -.40), (290, 18, 26, 6, -8, .16), (338, 15, 20, 5, 6, .10), (0, 46, 26, 16, 20, -.30), (262, 46, 24, 17, -20, -.26), (308, 72, 28, 18, 0, -.30), (242, 27, 11, 6, 0, -.30), (359, 14, 17, 9, 0, -1.4), (256, 29, 12, 5, 4, -.9), (239, 17, 11, 7, 0, -1.2), (333, 36, 11, 4, 0, -.8), (216, 37, 7, 6, 0, -.6),
        (129, 29, 13.5, 8.5, -16, -1.), (158, 50, 24, 9, 20, .45), (96, 38, 26, 4.2, -30, -.50), (152, 10.5, 34, 3.6, 3, -.62), (104, 10, 18, 3, -4, -.55), (196, 20, 13, 4, 18, -.45), (135, 58, 14, 9, 0, .30), (3, 55, 11, 8, 0, -.22), (173, 19, 15, 3.2, 10, -.9), (104, 30, 16, 4.6, -22, -.95), (319.5, 26, 5, 4.5, 0, -.9), (104.5, 17, 6, 3, 0, -.9)]
SCUDS = [(129, 30, 13, 8, -16, -.6), (100, 31, 16, 7, -26, -.9), (308, 38, 12, 12, 0, -.3)]
HIGHS = [(308, 38, 16, 13, 0, -.12), (129, 29, 12, 9, 0, -.6), (2, 12, 26, 7, 0, -.6)]
b0, b1, t0_, t1_, tall, c0_, c1_, cvar, L_, flatten, Lf, ero0, ero1, gain, sig0, sig1, shear, belly, stretch, seed_, warp, wall = range(len(NAMES))
@njit(cache=True, fastmath=True)
def front(x, z, flat, a=-1.7, b=1.5, q=1.):
    """how deep inside the dusky deck this place lies, 0 to 1. Its edge is torn into bays and tongues"""
    n = (x-z)*.70711; w = (tri(flat, x/17+.13, .37, z/17+.71)-.5)*6.5+(tri(flat, x/5.5+.4, .81, z/5.5+.2)-.5)*2.6; return sst(a, b, n+w*q)
@njit(cache=True, fastmath=True)
def dens(x, y, z, cvo, V, W, flat, fine, P):
    """how thick the cloud is here. cvo: what the composition adds in this direction"""
    D = front(x, z, flat); o = P[seed_]; big = tri(flat, x/19+.55+o, .22, z/19+.05)-.5
    hb = P[b0]+(P[b1]-P[b0])*D+(tri(flat, x/6.1+o, .61, z/6.1+.33)-.5)*P[belly]*(.4+.6*D); ht = P[t0_]+(P[t1_]-P[t0_])*D+big*P[tall]; h = (y-hb)/(ht-hb)
    if h <= 0 or h >= 1: return 0., D, h
    cov = P[c0_]+(P[c1_]-P[c0_])*D+big*P[cvar]*(1-D*.6)+cvo+P[wall]*max(0., 1-abs(D-.45)/.40); cov = min(max(cov, 0.), 1.)
    if cov <= .02: return 0., D, h
    pc = sst(0., .10, h)*(1-sst(.18+.5*cov, 1., h)); pd = sst(0., .12, h)*(1-sst(.66, 1., h)); p = pc+(pd-pc)*D; L = P[L_]
    # the wind draws everything out along the river and leans the heads over
    m, n = (x+z)*.70711, (x-z)*.70711; m = (m-P[shear]*h)*P[stretch]; X, Z = (m+n)*.70711/L+o, (m-n)*.70711/L; s = tri(V, X, y/L*P[flatten]+o*.37, Z); d = (s*p-(1-cov))/cov
    if d <= 0: return 0., D, h
    if fine:
        q = P[Lf]; w = P[warp]; a = tri(flat, x/2.3, y/2.3, z/2.3)-.5; b = tri(flat, x/2.3+.4, y/2.3+.7, z/2.3+.1)-.5; X, Y, Z = (x+a*w)/q, (y+b*w)/q, (z-a*w)/q; e = tri(W, X, Y, Z)*.68+.32*tri(W, X*2.7+.3, Y*2.7, Z*2.7+.6); k = sst(0., .3, h); e = (1-e)*(1-k)+e*k; r = (P[ero0]+(P[ero1]-P[ero0])*D)*(1-.75*d); d = (d-(1-e)*r)/(1-(1-e)*r)
        if d <= 0: return 0., D, h
    return min(d*P[gain], 1.), D, h
@njit(parallel=True, cache=True, fastmath=True)
def march(S, rows, SC, comp, V, W, flat, K, G, P, FAR):
    """-> for every point: how opaque, sunlight, sky light, distance in km, share of the dusky deck, light from the bright rim, height inside the cloud"""
    o = np.zeros((S, S, 7), np.float32); nc = comp.shape[0]
    for r in prange(len(rows)):
        j = rows[r]
        for i in range(S):
            qx, qz = ((i+.5)/S-.5)/SC, ((j+.5)/S-.5)/SC; r2 = qx*qx+qz*qz
            if r2 > 1.13: continue
            dy = (1-r2)/(1+r2); dx, dz = 2*qx/(1+r2), 2*qz/(1+r2)
            if dy < .012: continue
            fj, fi = (j+.5)/S*nc-.5, (i+.5)/S*nc-.5; a, b = min(max(int(fj), 0), nc-2), min(max(int(fi), 0), nc-2); u, v = min(max(fj-a, 0.), 1.), min(max(fi-b, 0.), 1.); cvo = (comp[a, b]*(1-v)+comp[a, b+1]*v)*(1-u)+(comp[a+1, b]*(1-v)+comp[a+1, b+1]*v)*u
            g = (1-dy*dy)/(2*RE); lo, hi = min(P[b0], P[b1])-.5*P[belly], max(P[t0_], P[t1_])+.5*P[tall]; ta = (np.sqrt(dy*dy+4*g*lo)-dy)/(2*g) if g > 1e-9 else lo/dy; tb = (np.sqrt(dy*dy+4*g*hi)-dy)/(2*g) if g > 1e-9 else hi/dy; tb = min(tb, FAR)
            if ta >= tb: continue
            mu = dx*K[0]+dy*K[1]+dz*K[2]; ph = np.zeros(3)
            for q in range(3): ga, gb = .72*.55**q, -.20*.55**q; ph[q] = .72*(1-ga*ga)/(1+ga*ga-2*ga*mu)**1.5+.28*(1-gb*gb)/(1+gb*gb-2*gb*mu)**1.5
            T = 1.; t = ta*(1+u3(i, j, 7, 3)*.012); A = np.zeros(7); near = 1.
            while t < tb and T > .012:
                dt = min(max(.0115*t, .022), .30); x, z, y = dx*t, dz*t, dy*t+g*t*t; d, D, h = dens(x, y, z, cvo, V, W, flat, t < 26, P)
                if d <= 0: t += dt*(1.6 if near <= 0 else 1.); near -= .34; continue
                near = 1.; jj = .6+.8*u3(i, j, int(t*997.), 5); ext = P[sig0]+(P[sig1]-P[sig0])*D; tau = 0.; tg = 0.
                for q in range(6):          # towards the sun
                    s = (.035*(2.**q-1)+.0175*2.**q)*jj; e, _, _ = dens(x+K[0]*s, y+K[1]*s, z+K[2]*s, cvo, V, W, flat, q < 2 and t < 16, P); tau += e*.035*2.**q
                for q in range(4):          # towards the bright rim of the sky
                    s = (.06*(2.**q-1)+.03*2.**q)*jj; e, _, _ = dens(x+G[0]*s, y+G[1]*s, z+G[2]*s, cvo, V, W, flat, q < 1 and t < 16, P); tg += e*.06*2.**q
                tau *= ext; tg *= ext; sun = 0.; am, bm = 1., 1.
                for q in range(3): sun += bm*ph[q]*np.exp(-tau*am); am *= .32; bm *= .55          # light that has been thrown about inside comes further than light that has not
                up = max(min(h, 1.), 0.); amb = (.30+.70*up)*(1-.45*min(d, 1.)); dT = np.exp(-d*ext*dt); w = T*(1-dT); A[0] += w; A[1] += w*sun; A[2] += w*amb; A[3] += w*t; A[4] += w*D; A[5] += w*(.55*np.exp(-tg*.5)+.30*np.exp(-tg*.12)+.15*np.exp(-tg*.03)); A[6] += w*up; T *= dT; t += dt
            if A[0] > 1e-4:
                o[j, i, 0] = min(A[0], 1.)
                for q in range(1, 7): o[j, i, q] = A[q]/A[0]
    return o
@njit(parallel=True, cache=True)
def deck_(x, z, flat):
    o = np.zeros(x.shape, np.float32)
    for i in prange(x.shape[0]):
        for j in range(x.shape[1]): o[i, j] = front(x[i, j], z[i, j], flat, .3, 3.6, .4)
    return o
def deck(D):
    """what lies behind the clouds in every direction, 0 a day's sky, 1 an evening's. The change sits well inside the deck, so that its body covers it"""
    y = np.maximum(D[..., 1], .02); t = np.minimum(1.9/y, 30.); return deck_(np.float64(D[..., 0]*t), np.float64(D[..., 2]*t), volumes()[2])
def spot(D, az, el, w, h, turn, soft=.75):
    """1 inside an oval spot of the sky, w and h degrees wide and high (half of each), 0 outside"""
    c = toward(az, el); r = np.cross(c, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, c); f = np.maximum(D@c, 1e-3); a, b = np.degrees(np.arctan2(D@r, f)), np.degrees(np.arctan2(D@u, f)); t = np.radians(turn); a, b = a*np.cos(t)+b*np.sin(t), -a*np.sin(t)+b*np.cos(t); return smooth(1+soft, 1-soft, np.where(D@c < .05, 9, np.hypot(a/w, b/h)))
def stain(P, f, o):
    """a slice of the plain noise, laid over the picture: -.5 to .5"""
    v = volumes()[2][int(o*127) % 128]; return cv2.remap(v, ((P[..., 0]*f+o*3) % 1*127).astype(F), ((P[..., 2]*f+o*7) % 1*127).astype(F), cv2.INTER_LINEAR)-.5
def sides(D):
    """height above the horizon in degrees, and which side one looks to by the ground: 0 Sunreach, 1 Duskmere"""
    h = np.sqrt(1-np.clip(D[..., 1], -1, 1)**2); return np.degrees(np.arcsin(np.clip(D[..., 1], -1, 1))), smooth(-.66, .66, (D[..., 0]-D[..., 2])*.7071/np.maximum(h, .55))
def compose(spots, low, n=384):
    """the composition as a small picture. The spots are torn, not round: the direction in which one looks is shifted by noise, but not at their middle"""
    D = dome(n); P = D/np.maximum(D[..., 1:2]+.35, .1); g = lambda o, f: stain(P, f, o); N = np.stack([g(.11, .33)*.42+g(.37, .9)*.20, g(.53, .33)*.30+g(.61, .9)*.14, g(.71, .33)*.42+g(.87, .9)*.20], -1); o = 0; e, s = sides(D)
    for q in spots: d = toward(*q[:2]); k = SC/(1+d[1])*n; X = D+N-N[int(n/2+d[2]*k), int(n/2+d[0]*k)]; o = o+q[5]*spot(X/np.linalg.norm(X, axis=-1, keepdims=True), *q[:5])
    if low: o = o+(1-s)*(-.20*smooth(16, 6, e)+.30*(g(.23, .55)+g(.29, 1.4)*.6)*smooth(22, 9, e))          # clearer towards the sunny horizon, in banks
    return o.astype(F)
def scraps(o, most=13., n=384):
    """patches that stand alone high up look like torn paper: the smaller they are, the thinner a veil they become"""
    m = np.zeros((n, n), F); e = sides(dome(n))[0]; k, lab, st, _ = cv2.connectedComponentsWithStats(np.uint8(cv2.resize(o[..., 0], (n, n), interpolation=cv2.INTER_AREA) > .12), connectivity=8)
    for i in range(1, k):
        q = lab == i; h = e[q].mean(); w = 2*np.sqrt(st[i, 4]/np.pi)/(n*SC/(1+np.sin(np.radians(h)))*np.pi/180); m[q] = 0 if h < 28 or w > most else np.interp(w, [5, most], [.68, .40])
    w = cv2.resize(blur(cv2.dilate(m, np.ones((3, 3), np.uint8), iterations=3), 1.2), o.shape[1::-1], interpolation=cv2.INTER_LINEAR); o = np.array(o); o[..., 0] *= 1-np.clip(w, 0, .7); return o
def clouds(S):
    V, W, flat = volumes(); rows = np.random.default_rng(1).permutation(S); src = source(front, dens, march, compose, spot); one = lambda n, P, spots: once(n, lambda: march(S, rows, SC, compose(spots, n == 'low'), V, W, flat, K, GLOW, np.array([float(P[k]) for k in NAMES]), 60.), S, sorted(P.items()), spots, src)
    return scraps(one('high', HIGH, HIGHS)), scraps(one('low', LOW, LOWS)), one('scud', SCUD, SCUDS)

# ------------------------------------------------ the land: a ring 5 to 46 km away. The net is as fine far away as near, seen from the eye: every step is a share of the distance
R0, R1 = 5., 46.
@njit(cache=True)
def fill(h, eps):
    """no water stays standing: every hollow is filled up to its lowest way out"""
    n, m = h.shape; done = np.zeros((n, m), np.uint8); H = [(0., 0, 0)]; H.pop()
    for j in range(m):
        for i in (0, n-1): heapq.heappush(H, (np.float64(h[i, j]), i, j)); done[i, j] = 1
    while H:
        v, i, j = heapq.heappop(H)
        for a in range(-1, 2):
            for b in range(-1, 2):
                I, J = i+a, (j+b) % m
                if I < 0 or I >= n or done[I, J]: continue
                done[I, J] = 1
                if h[I, J] < v+eps: h[I, J] = v+eps
                heapq.heappush(H, (np.float64(h[I, J]), I, J))
@njit(cache=True)
def hard(h, T):
    """the rock lies in beds: 1 in a hard bed (it stands as a cliff), 0 in a soft one (a ledge full of scree). T: how the beds lie, km"""
    x = (h+T)/.42; v = .5+.5*np.sin(6.2832*x+1.7*np.sin(6.2832*x*.37+1)+.8*np.sin(6.2832*x*2.3)); t = min(max((v-.42)/.28, 0.), 1.); return t*t*(3-2*t)
@njit(cache=True)
def carve(h, U, S, r, dth, K, mexp, dt, steps, refill, T):
    """the land rises, rivers cut down (their force grows with the land that drains into them), slopes steeper than S slide. Solved from the mouth upwards, so the steps may be long (Braun and Willett 2013)"""
    n, m = h.shape; N = n*m; rec = np.zeros(N, np.int32); L = np.zeros(N, np.float32); cnt = np.zeros(N+1, np.int32); don = np.zeros(N, np.int32); st = np.zeros(N, np.int32); A = np.zeros(N, np.float32); stack = np.zeros(N, np.int32)
    for s in range(steps):
        for i in range(1, n-1):
            for j in range(m): h[i, j] += U[i, j]*dt
        if s % refill == 0: fill(h, 4e-6)
        for i in range(n):
            for j in range(m):
                k = i*m+j; rec[k] = k; L[k] = 1.
                if i == 0 or i == n-1: continue
                best = 0.
                for a in range(-1, 2):
                    for b in range(-1, 2):
                        if a == 0 and b == 0: continue
                        d = r[i]*dth*(1.41421 if a and b else 1.); q = (h[i, j]-h[i+a, (j+b) % m])/d
                        if q > best: best = q; rec[k] = (i+a)*m+(j+b) % m; L[k] = d
        cnt[:] = 0
        for k in range(N):
            if rec[k] != k: cnt[rec[k]+1] += 1
        for k in range(N): cnt[k+1] += cnt[k]
        at = cnt[:-1].copy()
        for k in range(N):
            if rec[k] != k: don[at[rec[k]]] = k; at[rec[k]] += 1
        c = 0
        for k in range(N):
            if rec[k] == k:
                stack[0] = k; t = 1
                while t:
                    t -= 1; q = stack[t]; st[c] = q; c += 1
                    for w in range(cnt[q], cnt[q+1]): stack[t] = don[w]; t += 1
        for k in range(N): A[k] = (r[k//m]*dth)**2
        for q in range(c-1, -1, -1):
            k = st[q]
            if rec[k] != k: A[rec[k]] += A[k]
        for q in range(c):
            k = st[q]; R = rec[k]
            if R == k: continue
            i, j = k//m, k % m; b = hard(h[i, j], T[i, j]); f = K[i, j]*(1.45-1.0*b)*dt*A[k]**mexp/L[k]; hr = h[R//m, R % m]; v = (h[i, j]+f*hr)/(1+f); h[i, j] = min(v, hr+S[i, j]*(.72+1.75*b)*L[k])
def ringnoise(m, f, seed, oct=5, g=.5):
    """noise round the horizon"""
    r = np.random.default_rng(seed); x = np.arange(m)/m; o = np.zeros(m); a = 1.; t = 0
    for k in range(oct): n = max(3, int(round(f*2**k))); v = r.random(n); p = x*n; i = p.astype(int); d = p-i; d = d*d*(3-2*d); o += a*(v[i % n]*(1-d)+v[(i+1) % n]*d); t += a; a *= g
    return o/t
def areanoise(n, m, f, seed, oct=5, g=.5):
    """noise over the whole ring, spots as wide as high. f: how many spots round the horizon"""
    r = np.random.default_rng(seed); o = np.zeros((n, m), F); a = 1.; t = 0
    for k in range(oct): M = max(4, int(round(f*2**k))); N = max(2, int(round(M*n/m)))+1; v = np.pad(r.random((N+3, M)).astype(F), ((0, 0), (2, 2)), mode='wrap'); X = ((np.arange(m)+.5)/m*M-.5+2).astype(F); Y = ((np.arange(n)+.5)/n*N+.5).astype(F); o += a*cv2.remap(v, np.tile(X, (n, 1)), np.tile(Y[:, None], (1, m)), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); t += a; a *= g
    return o/t
# three ranges: how far away (km), how thick, how high, how many massifs, how unequal
RANGES = ((8.4, .14, .26, 5, .6), (15.0, .22, .95, 4, .9), (29., .26, 1.12, 5, .75))
def land(m, steps=(70, 25, 8), seed=3):
    """-> height in km (rings x directions)"""
    h = None
    for lev, st in enumerate(steps):          # coarse first, so that the great valleys are there before the gullies
        M = m >> (len(steps)-1-lev); dth = 2*np.pi/M; n = int(np.log(R1/R0)/dth)+1; r = R0*np.exp(np.arange(n)*dth); lr = np.log(r)[:, None]; dusk = .5+.5*np.cos((np.arange(M)+.5)/M*2*np.pi-np.radians(135)); wob = lambda s, f, k: (ringnoise(M, f, seed+s, 4)-.5)*k; U = np.zeros((n, M))
        for q, (d, w, H, f, sp) in enumerate(RANGES): c = np.log(d)+wob(10+q, f, .46)+wob(20+q, f*4, .14); U += H*((1-sp)+sp*2.1*smooth(.25, .80, ringnoise(M, f+2, seed+30+q, 3)))*np.exp(-((lr-c)/w)**2)
        U *= (.12+2.0*smooth(.30, .78, areanoise(n, M, 15, seed+50, 4, .6)))*.74; S = (1.0+.30*dusk)*(.62+.76*areanoise(n, M, 40, seed+60, 5, .6)); Kf = 1.5*(.35+1.3*areanoise(n, M, 60, seed+90, 6, .65))*np.exp(3.2*(areanoise(n, M, 26, seed+91, 3, .5)-.5)); T = 1.1*(areanoise(n, M, 7, seed+95, 3, .5)-.5)+.16*(areanoise(n, M, 60, seed+96, 4, .6)-.5)
        if h is None: h = (.02*areanoise(n, M, 90, seed+70, 5)+.15*U).astype(F)
        else: h = cv2.resize(np.pad(h, ((0, 0), (4, 4)), mode='wrap'), (M+16, n), interpolation=cv2.INTER_CUBIC)[:, 8:-8].astype(F); h = (h+(.16 if lev == 1 else .13)*(areanoise(n, M, M/22, seed+80+lev, 4, .6)-.5)*np.clip(h/(.05*r[:, None]), 0, 1)*r[:, None]/15).astype(F)
        carve(h, U.astype(F), S.astype(F), r, dth, Kf.astype(F), .42, .02, st, 6 if lev == 0 else 4, T.astype(F))
    return h
LO, HI, PER = -1.5, 15.5, 24          # the strip of what is seen: from, to, in degrees above the horizon; rows for one degree
@njit(parallel=True, cache=True)
def see(ang, att, rows, lo, per):
    """from near to far: only what rises above everything in front of it is seen"""
    n, m = ang.shape; q = att.shape[2]; o = np.full((rows, m, q), np.nan, np.float32)
    for j in prange(m):
        top = 0.; last = ang[0, j]
        for i in range(1, n):
            y = (ang[i, j]-lo)*per
            if y > top:
                y0 = (last-lo)*per
                for k in range(int(np.ceil(top)), min(int(np.ceil(y)), rows)):
                    t = min(max((k-y0)/max(y-y0, 1e-4), 0.), 1.)
                    for c in range(q): o[k, j, c] = att[i-1, j, c]*(1-t)+att[i, j, c]*t
                top = max(top, y)
            last = ang[i, j]
    return o
def strip(m, eye=.02):
    """-> rows x directions x 6: how the ground is turned (outward, up, round), height km, distance km, hollow or bulge; nan where the sky is"""
    def make():
        h = once('land', lambda: land(m), m, RANGES, source(fill, hard, carve, land, ringnoise, areanoise)); n, m_ = h.shape; dth = 2*np.pi/m_; R = (R0*np.exp(np.arange(n)*dth))[:, None].astype(F); hr = np.gradient(h, axis=0)/(R*dth); ha = (np.roll(h, -1, 1)-np.roll(h, 1, 1))/(2*R*dth); L = np.sqrt(1+hr*hr+ha*ha)
        big = lambda s: blur(np.pad(h, ((0, 0), (64, 64)), mode='wrap'), s)[:, 64:-64]; cav = np.clip((h-big(3))/(R*dth*3), -1, 1)*.5+np.clip((h-big(10))/(R*dth*10), -1, 1)*.5
        o = see(np.degrees(np.arctan2(h-eye-R*R/(2*6371), R)).astype(F), np.stack([-hr/L, 1/L, -ha/L, h, np.broadcast_to(R, h.shape), cav], -1).astype(F), int((HI-LO)*PER), LO, PER); o[-1] = np.nan; return o
    return once('strip', make, m, RANGES, LO, HI, PER, eye, source(fill, hard, carve, land, ringnoise, areanoise, see, strip))

# ------------------------------------------------ colours. Everything in Lab: brightness 0 to 100, a (green to rose), b (blue to yellow)
def torgb(lab): return np.clip(cv2.cvtColor(lab.astype(F), cv2.COLOR_LAB2RGB), 0, 1)
def ramp(v, st): x = [p[0] for p in st]; return np.stack([np.interp(v, x, [p[k] for p in st]) for k in (1, 2, 3)], -1).astype(F)
def over(im, col, a): return im*(1-a[..., None])+col*a[..., None]
def ground(q, az, s, n0, n1):
    """the colours of the land. az: direction in degrees, n0: stains, n1: strokes that hang down, both 0 to 1"""
    a = np.radians(az); out = np.stack([np.sin(a), 0*a, np.cos(a)], -1); rnd = np.stack([np.cos(a), 0*a, -np.sin(a)], -1); N = out*q[..., 0:1]+np.array([0, 1, 0])*q[..., 1:2]+rnd*q[..., 2:3]; s1 = s[..., None]
    # the light of a painter: from the sun, but always a little from the side, so that a range against the light has planes too
    side = np.where((rnd*K).sum(-1) >= 0, 1, -1)[..., None]*rnd; L = K*[1, .72, 1]+.62*side-.30*out; L /= np.linalg.norm(L, axis=-1, keepdims=True); lit = np.clip((N*L).sum(-1), 0, 1); up, H, R, cav = q[..., 1], q[..., 3], q[..., 4], q[..., 5]
    cliff = smooth(.74, .54, up+.10*(n0-.5)); v = np.clip(.10+.86*lit**1.15+.26*cav+.16*(n1-.5)*(1+cliff), 0, 1); mix = lambda x, y, k: x*(1-k[..., None])+y*k[..., None]
    rock = ramp(v, [(0, 27, 1, -4), (.30, 38, 1, 0), (.62, 54, 2, 7), (1, 70, 2, 12)])+np.array([4, 2, 5])*((n0-.5)*2)[..., None]; scree = ramp(v, [(0, 36, 1, 0), (.35, 49, 2, 6), (.7, 61, 3, 11), (1, 70, 2, 12)]); grass = ramp(v, [(0, 25, -4, 5), (.5, 37, -5, 12), (1, 50, -4, 17)])
    c = mix(mix(scree, rock, cliff), grass, smooth(1.05, .45, H+.5*(n0-.5))*(1-cliff*.85)); rockd = ramp(v, [(0, 11, 2, -5), (.30, 17, 3, -5), (.62, 27, 3, -4), (1, 42, 4, 0)]); screed = ramp(v, [(0, 15, 3, -4), (.35, 23, 3, -4), (.7, 33, 4, -2), (1, 43, 4, 1)]); c = c*(1-s1)+mix(screed, rockd, cliff)*s1
    return mix(c, ramp(s, [(0, 73, 2, 9), (.5, 60, 4, 3), (1, 44, 8, 0)]), 1-np.exp(-R/19-np.exp(-np.maximum(H, 0)/.42)*np.maximum(R-5, 0)/13))          # haze: thin with the distance, thick in the valleys between the ranges
def rim(D, e, s):
    """-> colours and cover of the land"""
    st = strip(4096 if len(D) > 1200 else 2048); h, w = st.shape[:2]; az = np.degrees(np.arctan2(D[..., 0], D[..., 2])) % 360; x, y = (az/360*w+1.5).astype(F), ((e-LO)*PER-.5).astype(F); take = lambda p: cv2.remap(np.pad(p, ((0, 0), (2, 2)), mode='wrap'), x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    ok = np.isfinite(st[..., 4]).astype(F); st = np.nan_to_num(st); A = take(ok); q = np.stack([take(st[..., k]*ok)/np.maximum(A, .02) for k in range(6)], -1); z = lambda v: np.clip((v-v.mean())/(v.std()*4)+.5, 0, 1).astype(F); return ground(q, az, s, take(z(areanoise(h, w, 170, 5, 4, .6))), take(z(cv2.resize(areanoise(h//3, w, 700, 9, 3, .6), (w, h), interpolation=cv2.INTER_CUBIC)))), A

# ------------------------------------------------ the broken moon
MOON = np.array([.72, .50, -.60]); MOON /= np.linalg.norm(MOON); MR = .085          # its place and its size, as they always were
def fbm(X, Y, f, seed, oct=5, g=.55):
    r = np.random.default_rng(seed); o = 0; a = 1.; t = 0
    for k in range(oct): v = r.random((256, 256)).astype(F); o = o+a*cv2.remap(v, ((X*f*2**k+31.7*k+60) % 255).astype(F), ((Y*f*2**k+17.3*k+60) % 255).astype(F), cv2.INTER_CUBIC); t += a; a *= g
    return o/t-.5
def ball(n=700):
    """a stone ball with stains, a few craters and the crack, its halves moved apart, splinters in the gap. -> colours, cover, from -1.6 to 1.6 of its radius"""
    g = np.linspace(-1.6, 1.6, n); X, Y = np.meshgrid(g, g); k = g[1]-g[0]; r = np.random.default_rng(12); line = X*.8+Y*.6+.10*np.sin(Y*9)+.06*np.sin(X*17)-.12+.075*fbm(X, Y, 7., 3, 4, .6); gap = np.abs(line); sh = np.where(line > 0, .16, 0.); x, y = X-sh*.8, Y-sh*.6; d = np.hypot(x, y); z = np.sqrt(np.clip(1-d*d, 0, 1)); H, st = np.zeros_like(X), np.zeros_like(X)
    for i in range(19):
        q = .028+.17*r.random()**3.6; a, b = r.uniform(0, 6.283), np.sqrt(r.random())*.92; cx, cy = b*np.cos(a), b*np.sin(a); sq = np.sqrt(max(1-b*b, .12)); u, v = (x-cx)*np.cos(a)+(y-cy)*np.sin(a), -(x-cx)*np.sin(a)+(y-cy)*np.cos(a); t = np.hypot(u/sq, v)/q*(1+.25*fbm(x, y, 9., 40+i, 2)); H += q*np.where(t < 1, .36*(t*t-1)+.18*t**8, .18*np.exp(-np.maximum(t-1, 0)*3)); st += np.where(t < .8, .22, 0)*(q/.18)
    h = blur(H+.05*fbm(x, y, 5., 7, 6, .62), 1.2); gy, gx = np.gradient(h, k); N = np.stack([x-.55*gx, y-.55*gy, z], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)+1e-6; L = np.array([-.66, .50, .56]); lit = np.clip(N@(L/np.linalg.norm(L)), 0, 1)**.85; tone = [(0, 24, 4, -8), (.2, 33, 4, -9), (.5, 54, 3, -7), (.8, 73, 2, -3), (1, 83, 1, 1)]
    v = .09+.92*lit-.30*smooth(-.03, .11, fbm(x, y, 1.5, 23, 4, .5))*(.4+.6*lit)-.21*st+.10*fbm(x, y, 14., 5, 4)+np.exp(-gap/.030)*np.where(line > 0, .20, -.30)*(d < 1); c = ramp(np.clip(v, 0, 1), tone); a = smooth(1.0, .978, d)*smooth(.050, .064, gap); r = np.random.default_rng(8)
    for i in range(22):
        t = r.uniform(-1.15, .95); off = r.normal(0, .03)+(.0 if t > -.70 else r.normal(.12, .13)); q = r.uniform(.014, .036)*(1.7 if i % 5 == 0 else 1); cx, cy = .156+t*.6+off*.8, .122-t*.8+off*.6; m = r.integers(4, 7); an = np.sort(r.uniform(0, 6.283, m)); p = np.stack([cx+q*np.cos(an)*r.uniform(.7, 1.4, m), cy+q*np.sin(an)*r.uniform(.7, 1.4, m)], -1); mask = np.zeros((n, n), F); cv2.fillPoly(mask, [np.int32((p+1.6)/3.2*n*16)], 1., cv2.LINE_AA, 4); c = over(c, ramp(np.clip(.45+((X-cx)*-.66+(Y-cy)*.5)/q*.45, 0, 1), tone), mask); a = np.maximum(a, mask)
    return c, a
def heaven(D, s):
    """-> colour and cover of the moon, its glow (0 to 1), and the stars (0 to 1)"""
    S = D.shape[0]; k = S*SC*np.pi/180; R = np.cross(MOON, [0, 1, 0]); R /= np.linalg.norm(R); U = np.cross(R, MOON); f = np.maximum(D@MOON, .1); X, Y = (D@R)/f/MR, (D@U)/f/MR; ok = (D@MOON) > .9; c, a = ball(); n = len(a); w = max(.45*n/3.2/(k*np.degrees(MR)*.68), .3); c, a = blur(c*a[..., None], w), blur(a, w); mx, my = (np.where(ok, X, 9)+1.6)/3.2*n-.5, (np.where(ok, Y, 9)+1.6)/3.2*n-.5; take = lambda p: cv2.remap(p, mx.astype(F), my.astype(F), cv2.INTER_LINEAR, borderValue=0); A = take(a); C = take(c)/np.maximum(A, .02)[..., None]
    glow = np.exp(-np.maximum(np.hypot(X, Y)-1, 0)*1.3)*smooth(.86, .93, f)*s
    r = np.random.default_rng(4); n = 330; star = np.zeros((S, S), F); a, h = np.radians(135+r.normal(0, 62, n)), np.radians(np.clip(12+70*r.random(n)**1.1, 8, 85)); d = np.stack([np.sin(a)*np.cos(h), np.sin(h), np.cos(a)*np.cos(h)], -1); q = SC/(1+d[:, 1]); x, y = (.5+d[:, 0]*q)*S-.5, (.5+d[:, 2]*q)*S-.5; b = r.random(n)**4
    for i in range(n): cv2.circle(star, (int(x[i]*16), int(y[i]*16)), int(max(.7, (.030+.045*b[i])*k)*16), float(.22+.78*b[i]), -1, cv2.LINE_AA, 4)
    return C, A, glow, np.clip(blur(star, max(.45, .022*k)), 0, 1)*(1-A)*smooth(.6, .95, s)

# ------------------------------------------------ the picture
def relief(o, D, light):
    """how the visible skin of a cloud is turned towards a light: found from the distance at which it is seen"""
    k = D.shape[0]*SC*np.pi/180; a = o[..., 0]; d = blur(o[..., 3]*a, .5*k)/(blur(a, .5*k)+1e-3); P = D*d[..., None]; P[..., 1] += (1-D[..., 1]**2)/(2*RE)*d*d; n = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)); n /= np.linalg.norm(n, axis=-1, keepdims=True)+1e-9; n *= np.sign(-(n*D).sum(-1, keepdims=True)); return (n@light).astype(F)
def calm(im, r, most=2.5):
    """takes out light and dark spots smaller than r (in points) that lie alone in something else: one sees faces in them. What hangs together with something larger stays as it is (Meyer's levelling)"""
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*r+1, 2*r+1)); q = np.ones((3, 3), np.uint8); L = im[..., 0].astype(F).copy(); o = L
    for up in (True, False):
        g = o if up else -o; m = cv2.erode(g, k)
        for i in range(2000):
            n = np.minimum(cv2.dilate(m, q, iterations=4), g) if i % 4 else np.minimum(cv2.dilate(m, q), g); done = i % 20 == 19 and float(np.abs(n-m).max()) < .05; m = n
            if done: break
        o = g-np.maximum(g-m-most, 0); o = o if up else -o
    w = smooth(1., 5., np.abs(o-L)); s = r*1.2; c = [blur(im[..., i]*(1-w), s)/(blur(1-w, s)+1e-3) for i in (1, 2)]; return np.stack([o]+[im[..., i]*(1-w)+c[i-1]*w for i in (1, 2)], -1).astype(F)
def paint(S):
    """-> the picture in Lab; the same with nothing in front of moon and stars left out; how much of the reference the brush has to leave alone"""
    D = dome(S); e, sa = sides(D); ang = np.degrees(np.arccos(np.clip(D@K, -1, 1))); s = blur(deck(D), S/60); s1 = s[..., None]; P = D/np.maximum(D[..., 1:2]+.25, .1); near = np.exp(-(np.degrees(np.arccos(np.clip(D@MOON, -1, 1)))/10.)**2)
    #           height: brightness, a, b
    day = ramp(e, [(0, 81, 3, 16), (4, 81, 2, 14), (10, 78, 0, 7), (20, 72, -3, -4), (40, 64, -4, -11), (90, 55, -3, -14)]); night = ramp(e, [(0, 57, 9, 9), (6, 57, 9, 7), (12, 54, 9, 1), (20, 46, 7, -6), (30, 38, 6, -10), (45, 27, 5, -13), (90, 21, 4, -13)]); sky = day*(1-s1)+night*s1
    g = np.exp(-(ang/7.)**2)*.42+np.exp(-ang/15.)*.58; g *= 1+.35*stain(P, .9, .2)*smooth(2, 10, ang); im = over(sky, over(np.array([88.5, 5, 28.]), np.array([95, 2, 18.]), np.exp(-(ang/6.5)**2)), np.clip(g*1.06, 0, 1)*(1-s))          # the place at the sun: its glow is torn a little, not a ring
    C, A, glow, star = heaven(D, s); im = over(im, np.array([50, 5, -13]), glow*.42); im = over(im, C, A); free = np.ones((S, S), F)
    def cloud(o, haze, low=False):
        a, sun, amb, dist, dk, gl, h = [o[..., q] for q in range(7)]; r = relief(o, D, toward(310, 22)); q = 1-np.exp(-1.9*sun); v = np.clip(.56*q+.42*amb+.10*gl+.17*r, 0, 1); w = np.clip(.40*q+.17*amb+.60*gl**1.2*(1-.35*s)+.13*r-(.10 if low else 0), 0, 1)
        c1 = ramp(v, [(0, 64, 3, 0), (.20, 71, 3, 3), (.38, 80, 2, 9), (.58, 88.5, 1, 15), (1, 95, 0, 14)])+np.exp(-ang/20.)[..., None]*np.array([-1, 3, 9.]); c2 = over(ramp(w, [(0, 15, 4, -7), (.18, 23, 6, -8), (.38, 33, 7, -7), (.62, 46, 8, -1), (1, 66, 7, 9)]), ramp(w, [(0, 31, 5, -6), (.18, 39, 6, -7), (.38, 47, 7, -5), (.62, 56, 8, 1), (1, 70, 7, 10)]), smooth(52, 24, e)); q = np.clip(dk*.85+.15*s, 0, 1); c = over(c1, c2, q); c = over(c, np.array([62, 3, -9]), near*s*(.10+.75*(4*a*(1-a))**1.5)*.55)          # low down the deck is lighter, so that the woods stay darker than what is behind them; the moon shines through where the cloud is thin
        return over(c, sky, 1-np.exp(-dist/haze)), a
    hi, lo, sc = clouds(S)
    for o, haze, k, low in ((hi, 45., .72, False), (lo, 24., smooth(1.2, 3, e), False), (sc, 16., smooth(1.5, 4, e)*(.55+.4*s), True)): c, a = cloud(o, haze, low); a = a*k; im = over(im, c, a); free *= 1-a
    im = over(calm(im, max(2, round(.90*S*SC*np.pi/180))), im, np.clip(A*free*1.5, 0, 1)); c, a = rim(D, e, sa); im = over(im, c, a); free *= 1-a; return im.astype(F), C, A*free, star*free, a
# ------------------------------------------------ the brush
def flow(L, wind=(.7071, 0, .7071), sig=.5):
    """along what lies in the picture; where nothing does, along the wind as it is seen from below. -> angle, how sure"""
    S = L.shape[0]; k = S*SC*np.pi/180; g = blur(L, max(.8, .22*k)); gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3); xx, yy, xy = blur(gx*gx, sig*k), blur(gy*gy, sig*k), blur(gx*gy, sig*k)
    d = dome(S); w = np.array(wind); t = w-(d@w)[..., None]*d; q = 1/(1+d[..., 1]); wx, wy = t[..., 0]*q-d[..., 0]*t[..., 1]*q*q, t[..., 2]*q-d[..., 2]*t[..., 1]*q*q; n = np.hypot(wx, wy)+1e-9; wx, wy = wx/n, wy/n; t = 2.4*stain(d/np.maximum(d[..., 1:2]+.3, .1), .8, .5); wx, wy = wx*np.cos(t)-wy*np.sin(t), wx*np.sin(t)+wy*np.cos(t)          # nobody paints in straight lines
    tr = xx+yy; co = np.sqrt((xx-yy)**2+4*xy*xy); k0 = np.percentile(tr, 60)*.35+1e-6; m = tr/(tr+k0)*(co/(tr+1e-9)); return (np.arctan2(-2*xy/(co+1e-9)*m+2*wx*wy*(1-m)*.6, -(xx-yy)/(co+1e-9)*m+(wx*wx-wy*wy)*(1-m)*.6)/2).astype(F), m.astype(F)          # as doubled angles, so that to and fro are the same
@njit(cache=True, fastmath=True)
def strokes(C, R, th, co, P, seed, wid, lng, dens, thr, alpha, bris, jit, wander, keep):
    """C: the canvas (Lab), changed. R: what is to be painted, as soft as this brush is wide. P: points for one degree. wid, lng: half width and length of a stroke in degrees; dens: how close; thr: only where the canvas is wrong by more; keep: how far the colour may change below a stroke before it ends"""
    S = C.shape[0]; np.random.seed(seed); n = 0; pm = P[S//2, S//2]; step = max(wid*pm*1.25*dens, 1.); G = int(S/step); order = np.random.permutation(G*G); px = np.zeros(64); py = np.zeros(64); br = np.zeros(40)
    for o in order:
        x = (o % G+np.random.random())*step; y = (o//G+np.random.random())*step
        if x < 1 or y < 1 or x >= S-1 or y >= S-1 or np.hypot(x/S-.5, y/S-.5) > .506: continue
        i, j = int(y), int(x); p = P[i, j]; c0, c1, c2 = R[i, j, 0], R[i, j, 1], R[i, j, 2]
        if thr > 0 and abs(C[i, j, 0]-c0)+.8*abs(C[i, j, 1]-c1)+.8*abs(C[i, j, 2]-c2) < thr*(.6+.8*np.random.random()): continue
        w = wid*p*(.75+.5*np.random.random()); L = lng*p*(.6+.8*np.random.random()); h = max(w*.5, 1.); m = min(int(L/h)+1, 60); a = th[i, j]+(np.random.random()-.5)*2*wander*(1-.8*co[i, j])+(np.pi if np.random.random() < .5 else 0.); dx, dy = np.cos(a), np.sin(a); px[0], py[0] = x, y; k = 1
        while k < m:
            nx, ny = px[k-1]+dx*h, py[k-1]+dy*h
            if nx < 1 or ny < 1 or nx >= S-1 or ny >= S-1: break
            q = R[int(ny), int(nx)]
            if k > 2 and abs(q[0]-c0)+.8*abs(q[1]-c1)+.8*abs(q[2]-c2) > keep: break
            px[k], py[k] = nx, ny; k += 1; t = th[int(ny), int(nx)]; ux, uy = np.cos(t), np.sin(t)
            if ux*dx+uy*dy < 0: ux, uy = -ux, -uy
            dx, dy = dx*.6+ux*.4, dy*.6+uy*.4; l = np.hypot(dx, dy)+1e-9; dx /= l; dy /= l
        if k < 2: continue
        n += 1; tot = (k-1)*h; f = np.random.random()*1.2+.8
        for q in range(40): br[q] = np.random.random()
        c0 += (np.random.random()-.5)*2*jit; c1 += (np.random.random()-.5)*jit*.7; c2 += (np.random.random()-.5)*jit*.8; x0, x1, y0, y1 = S, 0, S, 0
        for q in range(k): x0 = min(x0, int(px[q]-w-1)); x1 = max(x1, int(px[q]+w+2)); y0 = min(y0, int(py[q]-w-1)); y1 = max(y1, int(py[q]+w+2))
        for Y in range(max(y0, 0), min(y1, S)):
            for X in range(max(x0, 0), min(x1, S)):
                best = 1e9; bs = 0.; bt = 0.
                for q in range(k-1):
                    ex, ey = px[q+1]-px[q], py[q+1]-py[q]; u = ((X-px[q])*ex+(Y-py[q])*ey)/(ex*ex+ey*ey); u = min(max(u, 0.), 1.); vx, vy = X-px[q]-u*ex, Y-py[q]-u*ey; d = vx*vx+vy*vy
                    if d < best: best = d; bs = (q+u)*h; bt = 1. if ex*vy-ey*vx > 0 else -1.
                t = np.sqrt(best)/w
                if t >= 1: continue
                s = bs/tot; e = min((1-t)/.38, 1.); e = e*e*(3-2*e); en = min(min(s, 1-s)*tot/(w*.9)+.25, 1.); z = (bt*t*.5+.5)*14*f*.5+3; q = int(z); v = z-q; b = br[q % 40]*(1-v)+br[(q+1) % 40]*v; al = alpha*e*en*min(max(.62+.85*(b-.35)+.35*(1-s), .15), 1.); g = (b-.5)*bris          # every hair of the brush carries a little more or less
                C[Y, X, 0] += (c0+g-C[Y, X, 0])*al; C[Y, X, 1] += (c1-C[Y, X, 1])*al; C[Y, X, 2] += (c2-C[Y, X, 2])*al
    return n
#          half width, length, how close, only where wrong by, cover, hairs, uneven colour, wandering, may change below it
BRUSHES = ((2.1, 13., .62, 0., .80, 2.6, 1.0, .55, 16.), (1.15, 7.5, .62, 2.2, .78, 2.6, .9, .45, 11.), (.58, 4.2, .62, 2.6, .78, 2.4, .8, .35, 9.), (.29, 2.1, .66, 3.2, .80, 1.8, .6, .25, 8.), (.15, 1.1, .75, 4.5, .85, 1.0, .4, .15, 8.), (.085, .6, .85, 6., .85, .5, .3, .1, 8.))
def brush(im, sets=BRUSHES, seed=5):
    S = im.shape[0]; k = S*SC*np.pi/180; q = ((np.arange(S)+.5)/S-.5)/SC; X, Z = np.meshgrid(q, q); P = (k*(1+X*X+Z*Z)/2).astype(F); im = np.ascontiguousarray(im.astype(F)); th, co = flow(im[..., 0]); C = blur(im, 1.5*k); n = []; t = time.time()
    for q, b in enumerate(sets):
        if b[0]*k < 1.1: break
        n.append(strokes(C, blur(im, max(b[0]*k*.42, .5)), th, co, P, seed+q, *b))
    print('strokes', n, round(time.time()-t, 1), 's', flush=True); return C
def picture(S):
    """the finished sky, Lab"""
    im, C, A, star, land = paint(S); p = brush(im); p = over(p, im, .35*land); p = over(p, C, .6*A); return over(p, np.array([84, 1, 1]), star)          # small things would drown in the strokes: the land keeps a third of its own drawing, the moon more, the stars all

# ------------------------------------------------ into the game
FINE, COARSE, K0, K1 = 2048, 512, .15, 2.          # SKY in js/field.js knows K0 and K1: colour = sky_c * k * k with k = sky * K1 + K0
LUM = np.array([.2126, .7152, .0722], F)
lin = lambda v: np.where(v <= .04045, v/12.92, ((v+.055)/1.055)**2.4).astype(F)
def write(name, im, q):
    f = f'{_P.SITE}/assets/fp/{name}.webp'; cv2.imwrite(f, np.uint8(np.clip(im*255+.5, 0, 255))[..., ::-1] if im.ndim == 3 else np.uint8(np.clip(im*255+.5, 0, 255)), [cv2.IMWRITE_WEBP_QUALITY, q]); print(name, os.path.getsize(f)//1024, 'KB', flush=True); return cv2.imread(f)[..., ::-1].astype(F)/255
def unpack(fine, coarse):
    """what the shader makes of the two files, linear"""
    S = fine.shape[0]; k = fine*K1+K0; return cv2.resize(lin(coarse), (S, S), interpolation=cv2.INTER_LINEAR)*(k*k)[..., None]
def encode(lab, q=(90, 98)):
    S = lab.shape[0]; assert S == FINE; g = ((np.arange(S)+.5)/S-.5)/SC; X, Z = np.meshgrid(g, g); r = np.hypot(X, Z); f = np.minimum(1, 1.03/r); rgb = cv2.remap(lin(torgb(lab)), ((X*f*SC+.5)*S-.5).astype(F), ((Z*f*SC+.5)*S-.5).astype(F), cv2.INTER_LINEAR)          # outside the horizon its last colour goes on
    n = S//COARSE; small = cv2.resize(rgb, (COARSE, COARSE), interpolation=cv2.INTER_AREA); Y = rgb@LUM; top = cv2.dilate(Y.reshape(COARSE, n, COARSE, n).max((1, 3)), np.ones((3, 3), np.uint8)); small *= np.maximum(1, top/(.86*(K0+K1)**2)/np.maximum(small@LUM, 1e-4))[..., None]          # a star needs more than the finest step up allows, so the ground below it is raised
    enc = np.where(small <= .0031308, small*12.92, 1.055*np.maximum(small, 1e-9)**(1/2.4)-.055); c = write('sky_c', np.clip(enc, 0, 1), q[1]); base = cv2.resize(lin(c), (S, S), interpolation=cv2.INTER_LINEAR)@LUM; k = (np.sqrt(np.maximum(Y, 1e-5)/np.maximum(base, 1e-5))-K0)/K1; d = write('sky', np.clip(k, 0, 1), q[0])[..., 0]          # the fine one is reckoned from the coarse one as it came out of its file, so its faults cancel out
    back = unpack(d, c); m = r < 1; e = cv2.cvtColor(np.clip(np.where(back <= .0031308, back*12.92, 1.055*np.maximum(back, 1e-9)**(1/2.4)-.055), 0, 1).astype(F), cv2.COLOR_RGB2LAB)-lab; print('read back: brightness wrong by', round(float(np.abs(e[m][:, 0]).mean()), 2), ', colour by', round(float(np.hypot(e[m][:, 1], e[m][:, 2]).mean()), 2), ', out of range', round(float(((k < 0) | (k > 1))[m].mean()*100), 3), '%')
def view(img, az, el, fov=66, w=640, h=480):
    """what an eye sees that looks there. fov: from the lower to the upper edge"""
    f = toward(az, el); a = np.radians(az); r = np.array([-np.cos(a), 0, np.sin(a)]); u = np.cross(r, f); t = np.tan(np.radians(fov/2)); X, Y = np.meshgrid((np.arange(w)+.5)/w*2-1, 1-(np.arange(h)+.5)/h*2); d = f+X[..., None]*r*t*w/h+Y[..., None]*u*t; d /= np.linalg.norm(d, axis=-1, keepdims=True); k = SC/(1+np.maximum(d[..., 1], -.9)); q = np.minimum(1, .497/np.maximum(np.hypot(d[..., 0], d[..., 2])*k, 1e-6)); S = img.shape[0]; return cv2.remap(img.astype(F), ((.5+d[..., 0]*k*q)*S-.5).astype(F), ((.5+d[..., 2]*k*q)*S-.5).astype(F), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def sheet(rgb, out, views, cols=4, fov=66, w=480, h=360):
    V = []
    for a, e in views: v = np.ascontiguousarray(np.uint8(np.clip(view(rgb, a, e, fov, w, h)*255+.5, 0, 255))); cv2.putText(v, f'{a} / {e}', (6, 18), 0, .5, (255, 255, 255), 1, cv2.LINE_AA); V.append(v)
    V += [V[0]*0]*(-len(V) % cols); cv2.imwrite(out, np.vstack([np.hstack(V[i:i+cols]) for i in range(0, len(V), cols)])[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 90]); print(out)
if __name__ == '__main__':
    nb.set_num_threads(min(int(os.environ.get('THREADS', 4)), nb.config.NUMBA_NUM_THREADS)); a = sys.argv[1:]; trial = '-n' in a; n = [int(x) for x in a if x.isdigit()]; S = (n[0] if n else 768) if trial else FINE; lab = picture(S); np.save(f'{T_}/picture_{S}.npy', lab)
    sheet(torgb(lab), T_+'/trial.jpg', [(z, 20) for z in (315, 270, 225, 180, 135, 90, 45, 0)]+[(z, 55) for z in (315, 225, 135, 45)])
    if not trial: encode(lab)
