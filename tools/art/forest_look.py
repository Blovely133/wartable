"""Pictures of the forest without the graphics card: rays, the paint of foliage.py and the light of js/world.js and js/field.js (keep the colours here and there alike).
scene: a list of (model, x, z, turn, scale, tint, side)"""
import math, numpy as np, cv2
from embreex import rtcore_scene as rtcs
from embreex.mesh_construction import TriangleMesh
KEY = np.array([-.60, .62, .50]); KEY /= np.linalg.norm(KEY); KEYC, SKYC, GNDC = np.array([1.62, 1.30, .92]), np.array([.52, .60, .84]), np.array([.32, .27, .27]); A = lambda *a: np.array(a, float)
SM = lambda a, b, v: (lambda t: t*t*(3-2*t))(np.clip((v-a)/(b-a), 0, 1))
PAL = np.array([[(.46, .72, .17), (.33, .62, .19), (.66, .74, .17), (.24, .52, .22)], [(.40, .060, .115), (.21, .085, .255), (.47, .125, .075), (.135, .105, .255)]]); FIR = np.array([(.135, .315, .130), (.125, .165, .320)]); HANG = np.array([(.30, .42, .16), (.20, .27, .25)])
class Paint:
    def __init__(s, L):
        lin = np.where(L[..., :3] > .04045, ((L[..., :3]+.055)/1.055)**2.4, L[..., :3]/12.92); s.lv = [np.concatenate([lin, L[..., 3:]], -1).astype(np.float32)]
        while s.lv[-1].shape[1] > 8:
            p = np.stack([cv2.resize(l, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA) for l in s.lv[-1]])
            for k in (3, 4, 5, 6):
                a0 = (s.lv[0][k, ..., 3] > .5).mean(); lo, hi = .5, 6.
                for _ in range(12): m = (lo+hi)/2; (lo, hi) = (lo, m) if (p[k, ..., 3]*m > .5).mean() > a0 else (m, hi)
                p[k, ..., 3] = np.clip(p[k, ..., 3]*m, 0, 1)
            s.lv.append(p)
    def at(s, L, uv, lod):
        o = np.zeros((len(L), 4), np.float32); lod = np.clip(np.round(lod), 0, len(s.lv)-1).astype(int)
        for q in np.unique(lod):
            i = np.nonzero(lod == q)[0]; T = s.lv[q]; n = T.shape[1]; x, y = uv[i, 0]*n-.5, uv[i, 1]*n-.5; a, b = np.floor(x).astype(int), np.floor(y).astype(int); f, g = (x-a)[:, None], (y-b)[:, None]; l = L[i]; g_ = lambda dx, dy: T[l, (b+dy) % n, (a+dx) % n]; o[i] = (g_(0, 0)*(1-f)+g_(1, 0)*f)*(1-g)+(g_(0, 1)*(1-f)+g_(1, 1)*f)*g
        return o
def leafy(v, p): v = v[:, None]; return p*(A(.06, .10, .17)*(1-SM(.0, .52, v))+.62*SM(.0, .52, v)+.62*SM(.46, .95, v))+A(.055, .045, 0)*SM(.55, .95, v)
def shade(T, L, N, ao, w, side, tint, V, sh=1., hang=None):
    c = T[:, :3].astype(float); blade = (L == 6) & (c[:, 1] > c[:, 2]*1.8) & (c[:, 1] > c[:, 0]) & (side == 1); c[blade] = c[blade][:, 1:2]*A(.30, .20, .62); v = np.sqrt(np.clip(c[:, 0], 0, 1)); d = side.astype(int); p = PAL[d, tint.astype(int) % 4]; p = p if hang is None else np.where(hang[:, None], HANG[d], p); leaf = np.isin(L, (3, 4, 8)); fir = np.isin(L, (5, 9)); c[leaf] = leafy(v[leaf], p[leaf]); f = FIR[d]*(.85+.15*(tint % 4))[:, None]; c[fir] = leafy(v[fir]*1.02, f[fir]); k = L == 7; c[k] *= np.where(d[k, None] == 0, A(1.12, 1.0, .80), A(.64, .56, .86)); solid = np.isin(L, (0, 1, 2, 7)); m = SM(.35, .75, w+(T[:, 3]-.5)*.55)*solid; moss = np.where(d[:, None] == 0, A(.100, .150, .032), A(.065, .080, .150))*(.25+1.7*v[:, None]); c = c+(moss-c)*(m*.9)[:, None]
    nl = N@KEY; soft = leaf | fir; dl = np.where(soft, SM(-.55, 1., nl), np.maximum(nl*.9+.1, 0)); o = c*((GNDC+(SKYC-GNDC)*(N[:, 1:2]*.5+.5))*(.30+.85*ao)[:, None]+KEYC*(dl*sh*(.22+.78*ao))[:, None]); s = np.maximum(-V@KEY, 0)**3*.5*ao*soft; o += c*KEYC*s[:, None]; g = (L == 6) & (T[:, 1] > T[:, 0]*1.5) & (d == 1); o[g] += c[g]*1.1; return o
def finish(c): c = np.maximum(c, 0); c = c*(1+c*.10)/(1+c*.42)*1.12; k = np.minimum(c, 1); c = c+(k*k*(3-2*k)+(c-k)-c)*.34; l = (c@A(.3, .59, .11))[:, None]; return np.maximum(l+(c-l)*1.10, 0)
def picture(scene, paint, eye, look, w, h, fov=60, ss=2, sky=((.10, .12, .20), (.33, .38, .45)), ground=((.20, .26, .10), (.17, .14, .20)), lod=0.):
    """fov: from top to bottom. The ground is flat and bare. Returns the picture and how many layers of leaves the eye met on average"""
    X = [[] for _ in range(9)]
    for m, x, z, r, s, tint, side in scene:
        c, q = math.cos(r), math.sin(r); I = m['I'].reshape(-1, 3); R = lambda v: np.stack([c*v[:, 0]+q*v[:, 2], v[:, 1], -q*v[:, 0]+c*v[:, 2]], 1); w_ = m['w']; no = np.zeros(len(I), bool)
        if (m['L'] >= 3).any(): z_ = np.isin(m['L'], (3, 4, 5, 6, 8, 9)); no = (z_ & (w_ > .4) & ((w_ < .75) == (side == 1)))[I[:, 0]]
        I = I[~no]; X[0].append((R(m['V'])*s+[x, 0, z])[I]); X[1].append(R(m['N'])[I]); X[2].append(m['U'][I]); X[3].append(m['L'][I[:, 0]].astype(int)); X[4].append(m['ao'][I]); X[5].append(np.where(np.isin(m['L'], (0, 1, 2, 7)), w_, np.where((w_ > .1) & (w_ < .4), -1., 0.))[I]); X[6].append(np.full(len(I), tint)); X[7].append(np.full(len(I), side)); X[8].append(np.arange(len(m['I'])//3)[~no] >= m['cut']//3)
    P, N, U, L, AO, MO, TI, SI, CUT = map(np.concatenate, X); sc = rtcs.EmbreeScene(); TriangleMesh(sc, P.astype(np.float32)); W, H = w*ss, h*ss; F = H/2/math.tan(math.radians(fov/2)); f = A(*look)-A(*eye); f /= np.linalg.norm(f); r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f); xx, yy = np.meshgrid(np.arange(W)+.5-W/2, H/2-np.arange(H)-.5); D = (f+xx[..., None]/F*r+yy[..., None]/F*u).reshape(-1, 3); Dn = D/np.linalg.norm(D, axis=1, keepdims=True); n = len(D); o = np.tile(A(*eye), (n, 1)); col = np.zeros((n, 3)); live = np.arange(n); met = 0; ua = np.linalg.norm(np.cross(np.pad(U[:, 1]-U[:, 0], ((0, 0), (0, 1))), np.pad(U[:, 2]-U[:, 0], ((0, 0), (0, 1)))), axis=1); wa = np.linalg.norm(np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]), axis=1); dens = np.sqrt(np.maximum(ua, 1e-9)/np.maximum(wa, 1e-9))*1024
    # the ground and the sky
    t = np.where(Dn[:, 1] < -1e-4, -eye[1]/np.minimum(Dn[:, 1], -1e-4), 1e9); s = np.clip(Dn[:, 1]*1.6, 0, 1)[:, None]; col[:] = A(*sky[1])+(A(*sky[0])-A(*sky[1]))*s; g = t < 1e8; q = o[g]+Dn[g]*t[g, None]; dk = int(np.median(SI)) if len(SI) else 0; sh = np.ones(g.sum()); so = q+[0, .02, 0]
    res = sc.run(so.astype(np.float32), np.tile(KEY, (len(q), 1)).astype(np.float32), query='OCCLUDED') if len(q) else np.zeros(0); near = t[g] < 60; sh = np.where(np.asarray(res) >= 0, .35, 1.) if len(q) else sh; col[g] = A(*ground[dk])*sh[:, None]*np.where(near, 1, .8)[:, None]*1.6
    for _ in range(24):
        if not len(live): break
        k = sc.run(o[live].astype(np.float32), Dn[live].astype(np.float32), query='INTERSECT', output=True); hit = np.asarray(k['primID']) >= 0; d = np.asarray(k['tfar']); hit &= (d < 1e6); hit &= (np.linalg.norm(o[live]-A(*eye), axis=1)+d < t[live]) | True; live = live[hit]
        if not len(live): break
        i = np.asarray(k['primID'])[hit]; uu, vv = np.asarray(k['u'])[hit][:, None], np.asarray(k['v'])[hit][:, None]; d = d[hit]; b = lambda X: X[i, 0]*(1-uu-vv)+X[i, 1]*uu+X[i, 2]*vv if X.ndim == 3 else (X[i, 0]*(1-uu[:, 0]-vv[:, 0])+X[i, 1]*uu[:, 0]+X[i, 2]*vv[:, 0]); pos = o[live]+Dn[live]*d[:, None]; under = pos[:, 1] < 0; dist = np.linalg.norm(pos-A(*eye), axis=1); fn = np.cross(P[i, 1]-P[i, 0], P[i, 2]-P[i, 0]); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9); face = np.abs((fn*Dn[live]).sum(1)); back = (fn*Dn[live]).sum(1) > 0; T = paint.at(L[i], b(U), np.log2(np.maximum(dens[i]*dist/F/np.sqrt(np.maximum(face, .12)), 1e-3))+lod); cut = CUT[i]; met += cut.sum(); ok = (~cut | (T[:, 3] > .5)) & ~under & (cut | ~back)
        n_ = b(N); n_ /= np.maximum(np.linalg.norm(n_, axis=1, keepdims=True), 1e-9); j = np.nonzero(ok)[0]
        if len(j): c = shade(T[j], L[i][j], n_[j], b(AO)[j]*np.where(back[j] & cut[j], .72, 1), np.maximum(b(MO)[j], 0), SI[i][j], TI[i][j], -Dn[live][j], 1., b(MO)[j] < -.5); col[live[j]] = c
        go = ~ok & ~under; o[live] = pos+Dn[live]*1e-4; live = live[go]
    c = finish(col); c = c.reshape(H, W, 3); c = cv2.resize(c.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA); c = np.where(c > .0031308, 1.055*np.maximum(c, 1e-9)**(1/2.4)-.055, c*12.92); return np.uint8(np.clip(c, 0, 1)*255+.5), met/n
