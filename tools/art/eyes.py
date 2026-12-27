"""What a hero sees at a place of the field, drawn on the processor, without a browser and without a graphics card:
     python eyes.py out.jpg x,z,yaw[,pitch[,height[,fov]]] ...
x and z in paces, yaw in degrees as in the game: 0 looks to +z (down on the map), 90 to +x (right), pitch below 0 looks down, height of the eye in metres. Several places give one sheet, two in a row. 3 to 6 seconds a picture, half a gigabyte.
It takes the painting, the baked light and the shapes of ground, plants, hearts, pools and caves as they were packed last (packworld.py, places.py). It is not the game's own shader but has its colours, its light, its haze and its sky. Not in it: blades of grass, movement, the paint of the great pieces. Good for judging woods, ways, light and colours; what a thing really looks like shows only the game (tools/dev/look.mjs).
Needs embreex besides numpy and cv2."""
import paths as _P
import sys, os, math, pickle, numpy as np, cv2, time
sys.path.insert(0, _P.ART); import forest_look as FL, sizes as SZ
from embreex import rtcore_scene as rtcs; from embreex.mesh_construction import TriangleMesh
U = .7; W_ = _P.WORLD+'/'; FP = _P.SITE+'/assets/fp/'; A = np.array; KEY = FL.KEY; lin = lambda c: np.where(c > .04045, ((c+.055)/1.055)**2.4, c/12.92)
H = np.load(W_+'height.npy').astype(np.float32)*U; G = H.shape[0]; HALF = (G-1)/2; mac = cv2.imread(W_+'macro.png')[..., ::-1]; spl = cv2.cvtColor(cv2.imread(W_+'splat.png', -1), cv2.COLOR_BGRA2RGBA)
lf = W_+'light.npy'; LI = np.load(lf, mmap_mode='r')[::2, ::2].astype(np.float32) if os.path.exists(lf) and '-nolight' not in sys.argv else None
def sheets(n, step):
    im = cv2.imread(FP+n+'.webp', cv2.IMREAD_UNCHANGED); im = cv2.cvtColor(im, cv2.COLOR_BGRA2RGBA if im.shape[2] == 4 else cv2.COLOR_BGR2RGBA); k = im.shape[1]; return np.stack([cv2.resize(im[i*k:i*k+k], None, fx=1/step, fy=1/step, interpolation=cv2.INTER_AREA) if step > 1 else im[i*k:i*k+k] for i in range(im.shape[0]//k)])
NAT = FL.Paint(sheets('nature', 2).astype(np.float32)/255); TIL = sheets('tiles', 2).astype(np.float32)/255; TIL[..., :3] = lin(TIL[..., :3]); TM = [TIL]
while TM[-1].shape[1] > 4: TM.append(np.stack([cv2.resize(t, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA) for t in TM[-1]]))
def slim():
    """the woods without their paint: a twentieth of the memory"""
    f, q = W_+'forest.pkl', W_+'forest_slim.pkl'
    if not os.path.exists(q) or os.path.getmtime(q) < os.path.getmtime(f): d = pickle.load(open(f, 'rb')); d.pop('layers', None); pickle.dump(d, open(q, 'wb'))
    return pickle.load(open(q, 'rb'))
D = SZ.wood(slim(), 1076); T = D['place']; KN = D['kinds']
def rm(img, x, y): return cv2.remap(img, np.float32(x).reshape(-1, 1), np.float32(y).reshape(-1, 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).reshape(len(x), -1) if len(x) < 32000 else np.concatenate([rm(img, x[i:i+30000], y[i:i+30000]) for i in range(0, len(x), 30000)])
def hat(x, z): return rm(H, A(x)/U+HALF, A(z)/U+HALF)[:, 0]
S01 = FL.SM; FOG = .021; SKY = [cv2.imread(FP+'sky.webp')[..., ::-1], cv2.imread(FP+'sky_c.webp')[..., ::-1]]
GREAT = {}
def pieces():
    """hearts, pools, caves as places.py packed them; towers and barracks as today"""
    if GREAT: return GREAT['l']
    import json, gzip; J = json.load(open(FP+'places.json')); B = gzip.open(FP+'places.bin.gz').read(); L = []
    for n, at in (('heart_sun', J['at']['heart'][:1]), ('heart_moon', J['at']['heart'][1:]), ('pool_sun', J['at']['pool'][:1]), ('pool_moon', J['at']['pool'][1:]), ('cave', J['at']['cave'])):
        m = J['things'][n]['mesh']; a, k = m['lod'][0]; q = np.frombuffer(B, np.uint8, m['n']*8, m['p']).reshape(4, 2, -1).astype(np.int64); z = q[:, 0]|q[:, 1] << 8; d = (z >> 1)^-(z&1); V = (((np.cumsum(d, 1)+32768)&65535)-32768)[:3].T*m['q']/32767*m['s']+A(m['c']); w = sum(l[1] for l in m['lod']); q = np.frombuffer(B, np.uint8, w*2, m['i']).reshape(2, -1).astype(np.int64); c = q[0]|q[1] << 8; I = (np.r_[0, np.cumsum(c == 0)[:-1]]-c)[a:a+k].reshape(-1, 3)
        for p in at: L.append((V, I, p[0], p[1], p[2], (.33, .31, .27) if 'sun' in n else (.22, .22, .27) if 'moon' in n else (.29, .27, .25)))
    M = json.load(open(FP+'../map.json')); O = _P.OUT+'/'
    for k in ('tower', 'rax'):
        for t, s in ((0, 'sun'), (1, 'dusk')):
            o = pickle.load(open(f'{O}{k}_{s}.pkl', 'rb')); o = o if 'S' in o else SZ.build(f'{k}_{s}', o); V, I = o['V'].astype(float), np.asarray(o['lods'][1], int).reshape(-1, 3)
            for b in M['buildings']:
                if b['kind'].startswith(k) and b['team'] == t: L.append((V, I, b['x'], b['z'], math.atan2(-b['x'], -b['z']), (.36, .33, .27) if t == 0 else (.22, .21, .28)))
    GREAT['l'] = L; return L
def view(x, z, yaw, pitch=-4., up=1.75, fov=80., w=int(os.environ.get('W', 800)), h=int(os.environ.get('W', 800))*9//16, far=75.):
    """fov: from side to side"""
    t0 = time.time(); ey = A([x*U, float(hat([x*U], [z*U])[0])+up, z*U]); a, b = math.radians(yaw), math.radians(pitch); f = A([math.sin(a)*math.cos(b), math.sin(b), math.cos(a)*math.cos(b)]); half = math.radians(fov/2+8)
    seen = lambda dx, dz, r: np.hypot(dx, dz) < far+r if r > 1e8 else (np.hypot(dx, dz) < far+r)&((np.abs((np.degrees(np.arctan2(dx, dz)-a)+180) % 360-180) < math.degrees(half)+np.degrees(np.arctan2(r, np.maximum(np.hypot(dx, dz), .1))))|(np.hypot(dx, dz) < r+2))
    X = [[] for _ in range(8)]          # P N U L ao mo tint side ; per triangle
    CUT = []
    def add(P, N, Uv, L, ao, mo, ti, si, cut): [X[i].append(np.asarray(v, np.float32 if i in (0, 1, 2, 4, 5) else np.int32)) for i, v in enumerate((P, N, Uv, L, ao, mo, ti, si))]; CUT.append(cut)
    # ground
    n = G; gx, gz = np.meshgrid((np.arange(n)-HALF)*U, (np.arange(n)-HALF)*U); keep = seen(gx[:-1, :-1]+.35-ey[0], gz[:-1, :-1]+.35-ey[2], 1.5); j, i = np.nonzero(keep); v = j*n+i; Pg = np.stack([gx, H, gz], -1).reshape(-1, 3); ny = np.stack([-np.gradient(H, axis=1)/U, np.ones_like(H), -np.gradient(H, axis=0)/U], -1).reshape(-1, 3); ny /= np.linalg.norm(ny, axis=1, keepdims=True)
    I = np.concatenate([np.stack([v, v+n, v+1], 1), np.stack([v+1, v+n, v+n+1], 1)]); add(Pg[I], ny[I], Pg[I][..., [0, 2]], np.full(len(I), 90), np.ones((len(I), 3)), np.zeros((len(I), 3)), np.zeros(len(I)), np.zeros(len(I)), np.zeros(len(I), bool))
    # plants
    dx, dz = T[:, 0]*U-ey[0], T[:, 1]*U-ey[2]; q = np.nonzero(seen(dx, dz, 4.))[0]; reach = D.get('reach', {}); cnt = 0
    for t in T[q]:
        k = KN[int(t[4])]; d = math.hypot(t[0]*U-ey[0], t[1]*U-ey[2]); rock = k.startswith('rock')
        if int(t[4]) >= 12 and not rock and d > reach.get(k, 21): continue
        m = D['mesh'][k][int(d > (8*t[3] if int(t[4]) < 12 else 12 if rock else 9))]; c, s = math.cos(t[2]), math.sin(t[2]); y0 = float(hat([t[0]*U], [t[1]*U])[0])-.05; V = m['V']*t[3]
        if rock: r_ = np.arange(12)*math.pi/6; y0 -= min(y0-float(hat(t[0]*U+np.cos(r_)*np.abs(V[:, 0]).max()*.8, t[1]*U+np.sin(r_)*np.abs(V[:, 2]).max()*.8).min()), .72*float(V[:, 1].max()))
        R = lambda v: np.stack([c*v[:, 0]+s*v[:, 2], v[:, 1], -s*v[:, 0]+c*v[:, 2]], 1); I = m['I'].reshape(-1, 3); w_ = m['w']; L = m['L']; si = int(t[0] > t[1]); leafy = np.isin(L, (3, 4, 5, 6, 8, 9)); no = (leafy&(w_ > .4)&((w_ < .75) == (si == 1)))[I[:, 0]]; cut = np.arange(len(I)) >= m['cut']//3; I, cut = I[~no], cut[~no]; cnt += len(I)
        ti = int(t[5]); i_ = int(t[0]*7+t[1]*13); ti = 1 if (ti == (2 if si == 0 else 0) and i_ % 2) else ti
        add((R(V)+[t[0]*U, y0, t[1]*U])[I], R(m['N'])[I], m['U'][I], L[I[:, 0]].astype(int), m['ao'][I], np.where(np.isin(L, (0, 1, 2, 7)), w_, np.where((w_ > .1)&(w_ < .4), -1., 0.))[I], np.full(len(I), ti), np.full(len(I), si), cut)
    COL = []
    for V, I, px, pz, ry, col in pieces():
        if not seen(px*U-ey[0], pz*U-ey[2], 12.): continue
        c, s = math.cos(ry), math.sin(ry); P = np.stack([c*V[:, 0]+s*V[:, 2], V[:, 1], -s*V[:, 0]+c*V[:, 2]], 1)+[px*U, float(hat([px*U], [pz*U])[0]), pz*U]; P = P[I]; N = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); add(P, np.repeat(N[:, None], 3, 1), P[..., [0, 2]], np.full(len(I), 91+len(COL)), np.ones((len(I), 3)), np.zeros((len(I), 3)), np.zeros(len(I)), np.zeros(len(I)), np.zeros(len(I), bool)); COL.append(col)
    P, N, Uv, L, AO, MO, TI, SI = (np.concatenate(X.pop(0)) for _ in range(8)); CUT = np.concatenate(CUT); sc = rtcs.EmbreeScene(); TriangleMesh(sc, P)
    F = w/2/math.tan(math.radians(fov/2)); r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f); xx, yy = np.meshgrid(np.arange(w)+.5-w/2, h/2-np.arange(h)-.5); Dn = (f+xx[..., None]/F*r+yy[..., None]/F*u).reshape(-1, 3); Dn /= np.linalg.norm(Dn, axis=1, keepdims=True); n = len(Dn); o = np.tile(ey, (n, 1)); live = np.arange(n); side = np.float32(np.clip((o[:, 0]-o[:, 2])*.7+Dn[:, 0]*40-Dn[:, 2]*40, -20, 20)/40+.5)[:, None]
    def heaven(d):
        p = d[:, [0, 2]]/(1+np.maximum(d[:, 1:2], -.9)); p = .5+.4717*p/np.maximum(1, np.linalg.norm(p, axis=1, keepdims=True)/1.03); k_ = rm(SKY[0], p[:, 0]*SKY[0].shape[1]-.5, p[:, 1]*SKY[0].shape[0]-.5)[:, :1]/255*2+.15; c_ = lin(rm(SKY[1], p[:, 0]*SKY[1].shape[1]-.5, p[:, 1]*SKY[1].shape[0]-.5)/255.)*k_*k_; far_ = FL.finish(haze(d, 60.)); return c_+(far_-c_)*(.85*(1-S01(-.03, .09, d[:, 1])))[:, None]
    def haze(d, L_): e_ = (ey+d*(L_*.8 if np.ndim(L_) == 0 else L_[:, None]*.8)); s_ = S01(-7, 7, (e_[:, 0]-e_[:, 2])*.7071)[:, None]; return A((.3, .37, .325))*(1-s_)+A((.22, .19, .265))*s_+A((.47, .37, .25))*(np.maximum(d@KEY, 0)**6*.42)[:, None]
    def air(c_, d, L_, y_): f_ = 1-np.exp(-(L_*FOG)**1.35); f_ = np.clip(f_*(.55+.45*np.exp(-np.maximum(y_+.6, 0)*.22)), 0, .94)[:, None]; return c_+(haze(d, L_)-c_)*f_
    sky = lambda D_, sd: (lambda e: 0*D_)(0); col = np.zeros((n, 3)); up_ = np.ones(n, bool); dist_ = np.full(n, 1e3); ar = np.linalg.norm(np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]), axis=1); e1, e2 = Uv[:, 1]-Uv[:, 0], Uv[:, 2]-Uv[:, 0]; dens = np.sqrt(np.maximum(np.abs(e1[:, 0]*e2[:, 1]-e1[:, 1]*e2[:, 0]), 1e-9)/np.maximum(ar, 1e-9))*1024
    for _ in range(26):
        if not len(live): break
        k = sc.run(o[live].astype(np.float32), Dn[live].astype(np.float32), query='INTERSECT', output=True); hit = np.asarray(k['primID']) >= 0; live = live[hit]
        if not len(live): break
        i = np.asarray(k['primID'])[hit]; uu, vv = np.asarray(k['u'])[hit][:, None], np.asarray(k['v'])[hit][:, None]; d = np.asarray(k['tfar'])[hit]; pos = o[live]+Dn[live]*d[:, None]; dist = np.linalg.norm(pos-ey, axis=1); lay = L[i]; ok = np.zeros(len(i), bool); c = np.zeros((len(i), 3)); bl = lambda X, q: X[i[q], 0]*(1-uu[q]-vv[q])+X[i[q], 1]*uu[q]+X[i[q], 2]*vv[q] if X.ndim == 3 else (X[i[q], 0]*(1-uu[q, 0]-vv[q, 0])+X[i[q], 1]*uu[q, 0]+X[i[q], 2]*vv[q, 0]); fn = np.cross(P[i, 1]-P[i, 0], P[i, 2]-P[i, 0]); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9); back = (fn*Dn[live]).sum(1) > 0; face = np.abs((fn*Dn[live]).sum(1))
        li = (lambda m: rm(LI, m[:, 0], m[:, 1]))(np.stack([(pos[:, 0]/U/HALF*.5+.5)*LI.shape[1]-.5, (pos[:, 2]/U/HALF*.5+.5)*LI.shape[0]-.5], 1)) if LI is not None else np.ones((len(i), 2)); above = pos[:, 1]-hat(pos[:, 0], pos[:, 2]); free = np.clip(above/4., 0, 1); sun = li[:, 0]+(1-li[:, 0])*free; amb = li[:, 1]+(1-li[:, 1])*free
        g = np.nonzero(lay == 90)[0]
        if len(g):
            p = pos[g]; m = np.stack([(p[:, 0]/U/HALF*.5+.5), (p[:, 2]/U/HALF*.5+.5)], 1); mc = lin(rm(mac.astype(np.float32) if 0 else mac, m[:, 0]*mac.shape[1]-.5, m[:, 1]*mac.shape[0]-.5)/255.); s4 = rm(spl, m[:, 0]*spl.shape[1]-.5, m[:, 1]*spl.shape[0]-.5)/255.; s4 /= np.maximum(s4.sum(1, keepdims=True), .01); N_ = bl(N, g); du = p[:, 0] > p[:, 2]; px = dist[g]/F/np.maximum(face[g], .06)
            def tile(l, k): lod = np.clip(np.log2(np.maximum(px*k*TM[0].shape[1], 1)), 0, len(TM)-1).round().astype(int); o_ = np.zeros((len(g), 4), np.float32); [o_.__setitem__(q_, TM[e][l[q_], (p[q_, 2]*k*TM[e].shape[1]).astype(int) % TM[e].shape[1], (p[q_, 0]*k*TM[e].shape[1]).astype(int) % TM[e].shape[1]]) for e in np.unique(lod) for q_ in [np.nonzero(lod == e)[0]]]; return o_
            a4 = np.stack([tile(np.where(du, 5, 0), .44), tile(np.full(len(g), 1), .36), tile(np.where(du, 3, 2), .40), tile(np.full(len(g), 4), .42)], 1); hh = a4[..., 3]; k4 = s4*(hh*.85+.12); k4 = np.maximum(k4-k4.max(1, keepdims=True)*.55, 0); k4 /= k4.sum(1, keepdims=True)+1e-4; tl = (a4[..., :3]*k4[..., None]).sum(1); ht = (hh*k4).sum(1); cc = mc*(.36+.64*tl*4.67); st = S01(.84, .66, N_[:, 1])[:, None]; ro = tile(np.full(len(g), 6), .30); cc = cc*(1-st)+np.where(du[:, None], A((.106, .1, .122)), A((.178, .16, .124)))*ro[:, :3]*4.6*st; ht = ht*(1-st[:, 0])+ro[:, 3]*st[:, 0]
            cc = cc*(1-.38*S01(-.8*U+.22, -.8*U+.02, p[:, 1]))[:, None]; nl = np.maximum(N_@KEY, 0); c[g] = cc*((FL.GNDC+(FL.SKYC-FL.GNDC)*(N_[:, 1:2]*.5+.5))*(amb[g]*(.72+.45*ht)*1.30)[:, None]+FL.KEYC*(nl*sun[g])[:, None])
            dep = -.8*U-p[:, 1]; bt = (A((.094, .185, .158))+(A((.022, .063, .068))-A((.094, .185, .158)))*S01(.02, .55, dep)[:, None])*(.55+.75*sun[g])[:, None]*np.where(du[:, None], A((.8, .78, 1.05)), 1); al = np.clip(S01(-.03, .14, dep)*(.62+.3*S01(0, .5, dep)), 0, .97)[:, None]*(dep > 0)[:, None]; c[g] = c[g]*(1-al)+bt*al; ok[g] = True
        g = np.nonzero(lay > 90)[0]
        if len(g): N_ = fn[g]*np.where(back[g], -1, 1)[:, None]; cc = A(COL)[lay[g]-91]*(.8+.4*((np.sin(pos[g]*9.1).sum(1)*.17+np.sin(pos[g]@A([3.1, 5.3, 2.7])*2.1)*.25)))[:, None]; c[g] = cc*((FL.GNDC+(FL.SKYC-FL.GNDC)*(N_[:, 1:2]*.5+.5))*(.30+.85*amb[g])[:, None]+FL.KEYC*(np.maximum(N_@KEY, 0)*sun[g])[:, None]); ok[g] = True
        g = np.nonzero(lay < 90)[0]
        if len(g):
            Tx = NAT.at(lay[g], bl(Uv, g), np.log2(np.maximum(dens[i[g]]*dist[g]/F/np.sqrt(np.maximum(face[g], .12)), 1e-3))-1); cu = CUT[i[g]]; fine = (~cu|(Tx[:, 3] > .5))&(cu|~back[g]); j = np.nonzero(fine)[0]; N_ = bl(N, g); N_ /= np.maximum(np.linalg.norm(N_, axis=1, keepdims=True), 1e-9); mo = bl(MO, g)
            if len(j): c[g[j]] = FL.shade(Tx[j], lay[g[j]], N_[j], (bl(AO, g)*np.where(back[g]&cu, .72, 1)*(.45+.55*amb[g]))[j], np.maximum(mo[j], 0), SI[i[g[j]]], TI[i[g[j]]], -Dn[live[g[j]]], li[g[j], 0]+(1-li[g[j], 0])*free[g[j]]*.5, mo[j] < -.5, bl(Uv, g)[j])
            ok[g] = fine
        j = np.nonzero(ok)[0]; col[live[j]] = air(c[j], Dn[live[j]], dist[j], pos[j, 1]); up_[live[j]] = False; go = ~ok; o[live] = pos+Dn[live]*1e-3; live = live[go]
    c = FL.finish(col)
    if up_.any(): c[up_] = heaven(Dn[up_])
    c = c.reshape(h, w, 3); c = np.where(c > .0031308, 1.055*np.maximum(c, 1e-9)**(1/2.4)-.055, c*12.92); print('%.1f, %.1f to %d: %d triangles of plants, %d in all, %.1f s' % (x, z, yaw, cnt, len(P), time.time()-t0), flush=True); return np.uint8(np.clip(c, 0, 1)*255+.5)
if __name__ == '__main__':
    a = [q for q in sys.argv[1:] if not q.startswith('-n')]; pics = []
    for q in a[1:]: im = view(*map(float, q.split(','))); im = np.ascontiguousarray(im[..., ::-1]); cv2.putText(im, q, (8, 20), 0, .5, (255, 255, 255), 1, cv2.LINE_AA); pics.append(im)
    if len(pics) % 2 and len(pics) > 1: pics.append(np.zeros_like(pics[0]))
    k = 1 if len(pics) == 1 else 2; cv2.imwrite(a[0], np.vstack([np.hstack(pics[i:i+k]) for i in range(0, len(pics), k)]), [1, 88])
    try: import psutil; print('at most', psutil.Process().memory_info().peak_wset >> 20, 'MB')
    except Exception: pass
