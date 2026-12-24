"""From a dense generated sculpt to a game character: fit the skeleton, straighten the pose, close the fist, bind, reduce, unwrap, bake, paint, save.
A recipe in tools/art/figures/<name>.py drives it, run with the tools' own Python (torch, trimesh, xatlas, scipy, cv2):
    ../wartable-tools/venv/Scripts/python.exe tools/art/figures/solenne.py
Metres, +Y up, +Z forward, +X the character's LEFT. Every point keeps two places: S as sculpted (where colours are looked up) and P in the straight T-pose the game wants."""
import os, sys, math, time, json, subprocess, pickle
import numpy as np, cv2, trimesh, torch
from scipy import sparse
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import connected_components
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths as _P
from rig import BONES, PAR, PARI, IDX
GEN = _P.DATA+'/gen'; TOOLS = os.environ.get('WARTABLE_TOOLS', os.path.abspath(_P.SITE+'/../wartable-tools')).replace('\\', '/'); DEV = 'cuda' if torch.cuda.is_available() else 'cpu'; T0 = time.time()
def room():
    """how much more memory this PC can promise right now, in GB"""
    try:
        import ctypes
        class M(ctypes.Structure): _fields_ = [('n', ctypes.c_ulong), ('load', ctypes.c_ulong)]+[(k, ctypes.c_ulonglong) for k in ('tp', 'ap', 'tpf', 'apf', 'tv', 'av', 'ae')]
        m = M(); m.n = ctypes.sizeof(M); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.apf/2**30
    except Exception: return 99
def queue(slots=int(os.environ.get('FIGURE_SLOTS', 1))):
    """one at a time, so the PC stays usable, and the rest wait their turn (each needs about 4 GB). FIGURE_SLOTS=2 when nobody is using it"""
    import atexit; d = TOOLS+'/locks'; os.makedirs(d, exist_ok=True); told = False
    while True:
        for i in range(slots):
            f = f'{d}/figure{i}'
            try:
                h = os.open(f, os.O_CREAT | os.O_EXCL | os.O_WRONLY); os.write(h, str(os.getpid()).encode()); os.close(h); atexit.register(lambda: os.path.exists(f) and os.remove(f)); t0 = time.time()
                while room() < 6.5 and time.time()-t0 < 600:
                    if not told: print('waiting for memory', flush=True); told = True
                    os.utime(f); time.sleep(4)
                return
            except FileExistsError:
                try:
                    if time.time()-os.path.getmtime(f) > 900: os.remove(f)
                except OSError: pass
        if not told: print('waiting for a free slot', flush=True); told = True
        time.sleep(3)
queue(); QUICK = os.environ.get('QUICK') == '1'
def say(*a): print(f'[{time.time()-T0:5.1f}s]', *a, flush=True)
v3 = lambda *a: np.array(a, float)
def unit(v): return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def facematch(body, head):
    """finds the close-up portrait inside the full-length picture: scale and shift from portrait pixels to body pixels"""
    g = lambda p: cv2.createCLAHE(2., (8, 8)).apply(cv2.cvtColor(np.uint8(np.clip(p['img'], 0, 1)*255), cv2.COLOR_RGB2GRAY)); B, H = g(body), g(head); m = body['mask'] > .5; ys, xs = np.nonzero(m); y0, y1 = ys.min(), ys.min()+int(np.ptp(ys)*.34); top = B[max(0, y0-20):y1]; up = 2.; top = cv2.resize(top, None, fx=up, fy=up, interpolation=cv2.INTER_CUBIC); hm = head['mask'] > .5; hy, hx = np.nonzero(hm); a, c = int(H.shape[1]*.24), int(H.shape[1]*.76); r0, r1 = int(hy.min()+.10*np.ptp(hy)), int(hy.min()+.90*np.ptp(hy)); T = H[r0:r1, a:c]; best = (-1,)
    for k in np.geomspace(.055, .42, 90):
        t = cv2.resize(T, None, fx=k*up, fy=k*up, interpolation=cv2.INTER_AREA)
        if t.shape[0] >= top.shape[0] or t.shape[1] >= top.shape[1] or min(t.shape) < 24: continue
        r = cv2.matchTemplate(top, t, cv2.TM_CCOEFF_NORMED); _, v, _, at = cv2.minMaxLoc(r)
        if v > best[0]: best = (v, k, at)
    v, k, at = best; lo, hi = k*.96, k*1.04
    for k in np.linspace(lo, hi, 25):
        t = cv2.resize(T, None, fx=k*up, fy=k*up, interpolation=cv2.INTER_AREA)
        if t.shape[0] >= top.shape[0] or t.shape[1] >= top.shape[1]: continue
        r = cv2.matchTemplate(top, t, cv2.TM_CCOEFF_NORMED); _, v, _, at = cv2.minMaxLoc(r)
        if v > best[0]: best = (v, k, at)
    v, k, at = best; return k, np.array([at[0]/up-a*k, at[1]/up+max(0, y0-20)-r0*k]), v
def step(v, a, b): t = np.clip((v-a)/(b-a), 0, 1); return t*t*(3-2*t)
def gate(s, w): return step(s, -w/2, w/2)                                   # 0 before the line, 1 after it, w wide
def turn(axis, ang):
    """rotation matrices about one axis, one angle (radians) per point"""
    a = unit(np.asarray(axis, float)); c = np.cos(ang); s = np.sin(ang); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); I = np.eye(3); return I[None]*np.reshape(c, (-1, 1, 1))+np.outer(a, a)[None]*np.reshape(1-c, (-1, 1, 1))+K[None]*np.reshape(s, (-1, 1, 1))
def arc(a, b):
    """the shortest turn from a to b as (axis, angle)"""
    a, b = unit(np.asarray(a, float)), unit(np.asarray(b, float)); k = np.cross(a, b); n = np.linalg.norm(k); return (k/n if n > 1e-8 else v3(0, 0, 1)), math.atan2(n, float(a@b))
def spin(V, at, axis, ang): return np.einsum('nij,nj->ni', turn(axis, np.broadcast_to(ang, len(V))), V-at)+at
# the joints every motion was made for: a woman of 1.73 m and a man of 1.80 m
REF = dict(f=dict(h=1.73, pelvis=(0, .932, -.046), spine_01=(0, 1.055, -.015), spine_02=(0, 1.164, -.002), spine_03=(0, 1.291, -.002), neck_01=(0, 1.485, -.041), Head=(0, 1.55, -.011), clavicle=(.029, 1.43, .016), upperarm=(.152, 1.418, -.054), lowerarm=(.392, 1.418, -.059), hand=(.641, 1.418, -.052), thigh=(.111, .944, -.052), calf=(.111, .535, -.032), foot=(.111, .071, -.077), ball=(.111, .015, .062)),
           m=dict(h=1.80, pelvis=(0, .949, -.046), spine_01=(0, 1.078, -.015), spine_02=(0, 1.192, -.002), spine_03=(0, 1.322, -.002), neck_01=(0, 1.52, -.041), Head=(0, 1.60, -.011), clavicle=(.034, 1.468, .016), upperarm=(.192, 1.456, -.054), lowerarm=(.443, 1.456, -.059), hand=(.683, 1.456, -.052), thigh=(.091, .971, -.052), calf=(.091, .542, -.032), foot=(.091, .087, -.077), ball=(.091, .015, .066)))
SIDED = ('clavicle', 'upperarm', 'lowerarm', 'hand', 'thigh', 'calf', 'foot', 'ball')

AX = dict(front=(v3(1, 0, 0), v3(0, 0, 1)), left=(v3(0, 0, -1), v3(1, 0, 0)), back=(v3(-1, 0, 0), v3(0, 0, -1)), right=(v3(0, 0, 1), v3(-1, 0, 0)))
def grab(im, x, y, k=30000): return np.concatenate([cv2.remap(im, x[i:i+k, None], y[i:i+k, None], cv2.INTER_CUBIC if im.ndim == 3 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT).reshape(-1, *im.shape[2:]) for i in range(0, len(x), k)]) if len(x) else np.zeros((0,)+im.shape[2:], np.float32)
def bleed(im, inside):
    """fills everything outside with the nearest colour from inside, so no background shows at an edge"""
    _, lab = cv2.distanceTransformWithLabels(np.uint8(~inside), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); y, x = np.nonzero(inside); f = np.zeros(lab.max()+1, int); f[lab[y, x]] = y*im.shape[1]+x; return im.reshape(-1, im.shape[2])[f[lab.ravel()]].reshape(im.shape)
class Part:
    """one sculpt. S, P, N per welded point; F faces; col, met, rou per point; C = corner texture places for the baker"""
    def __init__(s, name, path=None, tris=4000, texel=1., spec=1., data=None):
        s.name, s.tris, s.texel, s.spec = name, tris, texel, spec; s.glow = None; s.tint = None; s.keep = None; s.believe = .92
        if data is not None: s.__dict__.update(data); return
        m = trimesh.load(path if os.path.isabs(path) else f'{GEN}/{path}', process=False); g = m if isinstance(m, trimesh.Trimesh) else m.to_geometry() if hasattr(m, 'to_geometry') else m.dump(concatenate=True); V = np.asarray(g.vertices, float); F = np.asarray(g.faces); uv = np.asarray(g.visual.uv, float); M = g.visual.material
        im = lambda x, n: np.asarray(x.convert('RGB'), np.float32)/255 if x is not None else np.full((8, 8, 3), n, np.float32)
        s.base = im(M.baseColorTexture, .5); s.mr = im(getattr(M, 'metallicRoughnessTexture', None), .5); _, first, inv = np.unique(np.round(V*2e5).astype(np.int64), axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); s.S = V[first]; f = inv[F]; ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); s.F = f[ok]; s.C = uv[F[ok]]
        n = len(s.S); c = s.look(s.C.reshape(-1, 2)); w = np.bincount(s.F.ravel(), minlength=n)[:, None]+1e-9; add = lambda x: np.stack([np.bincount(s.F.ravel(), x[:, i], n) for i in range(x.shape[1])], 1)/w; a = add(c); s.col, s.rou, s.met = a[:, :3], a[:, 4], a[:, 5]; s.P = s.S.copy(); say(name, len(s.S), 'points', len(s.F), 'faces')
    def views(s, folder, names=('front', 'left', 'back', 'right'), prefix='', trust=(1., .75, .95, .75), fov=20.):
        """the framed pictures this sculpt was made from, so the crisp art can be laid back onto it"""
        s.pics = []; info = json.load(open(f'{folder}/{prefix}frames.json')); t = math.tan(math.radians(fov/2)); s.half = .5 if len([n for n in names if n in info]) == 1 else .55; s.D = s.half/t; s.t = t          # one picture alone is framed tighter than a set of four
        for n, w in zip(names, trust):
            if n not in info: continue
            im = cv2.cvtColor(cv2.imread(f"{folder}/{info[n]['file']}"), cv2.COLOR_BGR2RGB).astype(np.float32)/255; m = cv2.imread(f"{folder}/{info[n]['mask']}", 0); m = cv2.erode(np.uint8(m > 127), np.ones((3, 3), np.uint8), iterations=max(2, round(im.shape[0]/450))); m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), im.shape[0]/700); im = bleed(im, m > 0); s.pics.append(dict(name=n, img=im, mask=m, M=np.array(info[n]['M'], float), w=w*(1 if s.trust is None else s.trust.get(n, 1))))
        return s
    trust = None; pics = None; place = None
    def sees(s, p, a, N, z, res):
        """where one picture shows these places, and how squarely it sees them"""
        r, c = AX[p['name']]; q = a@c; x = (a@r)/(s.D-q)/s.t; y = a[:, 1]/(s.D-q)/s.t; u = (x*.5+.5)*1024; v = (.5-y*.5)*1024; jx = np.clip((u*res/1024).astype(int), 0, res-1); jy = np.clip((v*res/1024).astype(int), 0, res-1); vis = (s.D-q) < z[jy, jx]+.0065; eye = unit(c*s.D-a); cs = (N*eye).sum(1); M = np.vstack([p['M'], [0, 0, 1]]); o = np.linalg.inv(M)@np.stack([u-.5, v-.5, np.ones(len(u))]); return o[0].astype(np.float32), o[1].astype(np.float32), vis, cs
    def weigh(s, res=1024):
        """decides, over the whole surface at once, which picture colours which place. Hand-overs are feathered, and the side pictures are tuned to the front one so no patches show"""
        fwd = s.place or (lambda q: q); a = fwd(s.S); N = s.normals(s.S, 1); f, b = scatter(s, 2500000, 5, s.S); cloud = fwd(mix(s.S, s, f, b)); L = s.links(); dg = 1/np.maximum(np.asarray(L.sum(1)).ravel(), 1); V = {}; s.zb = {}; ref = np.zeros((len(a), 3)); rw = np.zeros(len(a)); s.gain = {}
        for p in sorted(s.pics, key=lambda p: ('front', 'left', 'right', 'back').index(p['name'])):
            r, c = AX[p['name']]; q = cloud@c; x = (cloud@r)/(s.D-q)/s.t; y = cloud[:, 1]/(s.D-q)/s.t; ix = np.clip(((x*.5+.5)*res).astype(int), 0, res-1); iy = np.clip(((.5-y*.5)*res).astype(int), 0, res-1); z = np.full(res*res, 9., np.float32); np.minimum.at(z, iy*res+ix, (s.D-q).astype(np.float32)); z = cv2.erode(z.reshape(res, res), np.ones((3, 3), np.uint8)); s.zb[p['name']] = z; qx, qy, vis, cs = s.sees(p, a, N, z, res); w = vis*np.clip((cs-.20)/.80, 0, 1)**1.8*np.clip(grab(p['mask'], qx, qy)*1.6-.6, 0, 1)*p['w']; ok = (w > 0).astype(np.float32); inner = ok.copy()
            for _ in range(5): inner = np.minimum(inner, 1-np.minimum(1, L@(1-inner)))
            w = w*inner
            for _ in range(9): w = .5*w+.5*dg*(L@w)
            w = w*ok; col = np.clip(grab(p['img'], qx, qy), 0, 1); both = (w > .03) & (rw > .03); g = np.ones(3)
            if both.sum() > 400: A_, B_ = ref[both]/rw[both, None], col[both]; lit = (A_.max(1) > .08) & (B_.max(1) > .08); g = np.ones(3)*np.clip(np.median((A_[lit].mean(1)+.02)/(B_[lit].mean(1)+.02)), .78, 1.28) if lit.sum() > 200 else g
            s.gain[p['name']] = g; V[p['name']] = w.astype(np.float32); ref += col*g*w[:, None]; rw += w
        s.vw = V; hi = rw > .25; vox = s.col; s.vgain = np.ones(3)*np.clip(np.median(((ref[hi]/rw[hi, None]).mean(1)+.03)/(vox[hi].mean(1)+.03)), .8, 1.35) if hi.sum() > 400 else np.ones(3); say(s.name, 'picture gains', {k: round(float(v[0]), 2) for k, v in s.gain.items()}, 'sculpt colours', round(float(s.vgain[0]), 2))
    def project(s, P, N, j, res=1024):
        """colours the pictures give to these places, and how much each can be believed. j: the nearest sculpt point of each"""
        if getattr(s, 'vw', None) is None: s.weigh(res)
        a = (s.place or (lambda q: q))(P); C = np.zeros((len(P), 3), np.float32); W = np.zeros(len(P), np.float32)
        for p in s.pics: qx, qy, vis, cs = s.sees(p, a, N, s.zb[p['name']], res); w = s.vw[p['name']][j]*(vis | (s.vw[p['name']][j] > .2)); C += np.clip(grab(p['img'], qx, qy), 0, 1)*s.gain[p['name']].astype(np.float32)*w[:, None]; W += w
        return C/np.maximum(W, 1e-6)[:, None], W
    face = sharp = None
    def straight(s, S, mirror=None, off=.012):
        """The front picture laid straight on these places of the sculpt, place by place: eyes, brows and lips stay as sharp as they were drawn (`project` goes by whole points of the sculpt and leaves out what lies deep, such as eyes).
        Returns the colours and how much of each place the picture really shows: 0 behind a lock of hair. What stands closer than `off` in front does not count, or the lids would lose their line. mirror=(x, side): a lock of hair hangs over the half of the face on that side (-1 or 1) of x, so what is hidden there is taken from the other half. The other half is taken as it is drawn, folds and edges too: filled from the hidden one they would take on the colour of the hair"""
        from embreex import rtcore_scene as rtcs; from embreex.mesh_construction import TriangleMesh
        if getattr(s, 'zb', None) is None: s.weigh()
        fwd = s.place or (lambda q: q); p = next(p for p in s.pics if p['name'] == 'front'); c = np.asarray(AX['front'][1], float); a = fwd(np.asarray(S, float)); V = fwd(s.S); sc = rtcs.EmbreeScene(); TriangleMesh(sc, V[s.F].astype(np.float32)); see = np.zeros(len(a), np.float32); rng = np.random.default_rng(2); no = np.zeros((len(a), 3)); no[:, 2] = 1
        def seen(a): d = unit(c*s.D-a); return sc.run((a+d*off).astype(np.float32), d.astype(np.float32)) < 0
        def colour(a): qx, qy, _, _ = s.sees(p, a, no, s.zb['front'], s.zb['front'].shape[0]); return np.clip(grab(p['img'], qx, qy), 0, 1)*np.float32(s.gain['front']), np.clip(grab(p['mask'], qx, qy)*1.6-.6, 0, 1)
        for _ in range(8): see += seen(a+rng.normal(0, .0016, a.shape))/8          # a soft edge where the hair begins
        C, m = colour(a)
        if mirror is None: return C, m*see
        x0, side = mirror; half = (np.asarray(S)[:, 0]-x0)*side > 0; C2, m2 = colour(a*[-1, 1, 1]+[2*x0, 0, 0]); k = np.where(half, see, 1.).astype(np.float32)[:, None]; return C*k+C2*(1-k), np.where(half, m*see+m2*(1-see), m)
    def look(s, uv):
        """texture values at uv: rgb, then the packed roughness (green) and metal (blue) picture"""
        out = []
        for t in (s.base, s.mr):
            h, w = t.shape[:2]; x = (uv[:, 0]*w-.5).astype(np.float32); y = ((1-uv[:, 1])*h-.5).astype(np.float32); k = 32000; out.append(np.concatenate([cv2.remap(t, x[i:i+k*1000].reshape(-1, 1)[j:j+k], y[i:i+k*1000].reshape(-1, 1)[j:j+k], cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP).reshape(-1, 3) for i in (0,) for j in range(0, len(x), k)]) if len(x) else np.zeros((0, 3), np.float32))
        return np.concatenate(out, 1)
    # ---- choosing points
    def links(s):
        if getattr(s, '_A', None) is None or s._A.shape[0] != len(s.S): F = s.F; e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); n = len(s.S); A = sparse.coo_matrix((np.ones(len(e), np.float32), (e[:, 0], e[:, 1])), (n, n)).tocsr(); A = A+A.T; A.data[:] = 1; s._A = A
        return s._A
    def grow(s, seed, allow, rounds=4000):
        """everything reachable from `seed` without leaving `allow`"""
        ok = np.asarray(allow) | np.asarray(seed); ix = np.nonzero(ok)[0]; _, lab = connected_components(s.links()[ix][:, ix], directed=False); hit = np.unique(lab[np.asarray(seed)[ix]]); m = np.zeros(len(s.S), bool); m[ix[np.isin(lab, hit)]] = True; return m
    def soften(s, m, rounds=12): A = s.links(); d = 1/np.maximum(np.asarray(A.sum(1)).ravel(), 1); m = np.asarray(m, np.float32).copy(); [m := .5*m+.5*d*(A@m) for _ in range(rounds)]; return m
    def hsv(s): h = cv2.cvtColor(np.float32(np.clip(s.col, 0, 1))[None], cv2.COLOR_RGB2HSV)[0]; return h[:, 0]/360, h[:, 1], h[:, 2]
    def pieces(s, least=.0): n, lab = connected_components(s.links(), directed=False); c = np.bincount(lab); return lab, c
    def drop(s, bad):
        """throws points away, and the faces that used them"""
        good = ~np.asarray(bad); fk = good[s.F].all(1); used = np.zeros(len(s.S), bool); used[s.F[fk]] = True; mp = np.cumsum(used)-1; s.F = mp[s.F[fk]]; s.C = s.C[fk]
        for k in ('S', 'P', 'col', 'rou', 'met', 'W', 'curl', 'glow', 'tint', 'N', 'imp', 'seam', 'seamcol'):
            if getattr(s, k, None) is not None: setattr(s, k, getattr(s, k)[used])
        s._A = None; return used
    def normals(s, V, rounds=2):
        a = V[s.F]; n = np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0]); N = np.stack([sum(np.bincount(s.F[:, c], n[:, i], len(V)) for c in range(3)) for i in range(3)], 1); N = unit(N); A = s.links()
        for _ in range(rounds): N = unit(N+.35*(A@N))
        return N

class Figure:
    def __init__(s, name, height, ref='f', size=1.):
        """height: soles to the top of the skull, in metres. size: how much bigger the game draws the finished model"""
        s.name, s.H, s.size = name, height, size; r = REF[ref]; s.R = {k: v3(*v)*height/r['h'] for k, v in r.items() if k != 'h'}; s.parts = []; s.bones = []; s.chains = []; s.meta = {}; s.lib = f'{GEN}/{name}'
    # ---------------------------------------------------------------- the body, its size and its joints
    def body(s, path, skull=1., tris=12000, texel=1., clean=.002):
        """skull: the top of the skull as a fraction of the sculpt's full height, so horns and crowns do not count"""
        b = s.b = Part('body', f'{s.name}/{path}' if '/' not in path else path, tris, texel); lab, c = b.pieces(); small = c[lab] < c.max()*clean
        if small.any(): b.drop(small)
        lo, hi = b.S.min(0), b.S.max(0); k = s.H/(skull*(hi[1]-lo[1])); arms = b.S[(b.S[:, 1] > lo[1]+.6*(hi[1]-lo[1]))]; cx = (arms[:, 0].min()+arms[:, 0].max())/2; b.S = (b.S-v3(cx, lo[1], 0))*k; s.k, s.off = k, v3(cx, lo[1], 0); hips = b.S[(np.abs(b.S[:, 1]-s.R['pelvis'][1]) < .02) & (np.abs(b.S[:, 0]) < .2)]; s.dz = s.R['pelvis'][2]-np.median(hips[:, 2]); b.S[:, 2] += s.dz; b.P = b.S.copy(); b.place = lambda q: (q-v3(0, 0, s.dz))/s.k+s.off; s.parts.insert(0, b); say('scaled by', round(k, 3), 'reach', b.S[:, 0].min().round(3), b.S[:, 0].max().round(3)); return b
    def tube(s, ax, at, w=.012, lo=None, hi=None, side=0):
        """middle of a limb where a thin slab cuts it"""
        P = s.b.S; m = np.abs(P[:, ax]-at) < w
        if lo is not None: m &= (P > np.array(lo)).all(1)
        if hi is not None: m &= (P < np.array(hi)).all(1)
        if side: m &= P[:, 0]*side > .01
        q = P[m]
        if len(q) < 8: return None
        return (np.percentile(q, 3, 0)+np.percentile(q, 97, 0))/2
    def fit(s, **fix):
        """finds the joints in the sculpt. Anything named in fix wins: hand=(x, y, z) for both sides (given for the left), or hand_r=... for one"""
        b, R, P = s.b, s.R, s.b.S; J = {k: v.copy() for k, v in R.items() if k not in SIDED}; reach = (P[:, 0].max()-P[:, 0].min())/2; rr = .826*s.H/1.73 if R['upperarm'][0] < .18*s.H/1.73 else .872*s.H/1.80; q = reach/rr
        for sd, sg in (('l', 1), ('r', -1)):
            y0 = None
            for k in ('hand', 'lowerarm', 'upperarm', 'clavicle'):
                x = R[k][0]*(q if k != 'clavicle' else 1)
                if k == 'clavicle': J['clavicle_'+sd] = v3(sg*x, y0+.012, R[k][2]); continue
                xx = sg*(x+(.05 if k == 'upperarm' else 0)); c = s.tube(0, xx, lo=(-9, R['upperarm'][1]-.16, -9), hi=(9, R['upperarm'][1]+.16, 9)); y0 = c[1] if k != 'upperarm' or y0 is None else .5*c[1]+.5*y0; J[f'{k}_{sd}'] = v3(sg*x, y0, c[2])
            tip = P[:, 0].max() if sg > 0 else P[:, 0].min(); h = J['hand_'+sd]; c = s.tube(0, h[0]+(tip-h[0])*.38, lo=(-9, h[1]-.12, -9), hi=(9, h[1]+.12, 9)); J['knuckle_'+sd] = v3(h[0]+(tip-h[0])*.38, c[1], c[2])
            for k in ('thigh', 'calf', 'foot'):
                c = s.tube(1, R[k][1] if k != 'thigh' else R[k][1]-.13, side=sg); x = c[0] if c is not None else sg*R[k][0]; J[f'{k}_{sd}'] = v3(x, R[k][1], R[k][2] if k == 'thigh' else c[2])
            J['thigh_'+sd][0] = J['thigh_'+sd][0]*.92; f = J['foot_'+sd]; toe = P[(P[:, 1] < .05*s.H/1.73) & (P[:, 0]*sg > .01)]; tz = np.percentile(toe[:, 2], 99.5); J['ball_'+sd] = v3(np.median(toe[toe[:, 2] > tz-.08][:, 0]), R['ball'][1], f[2]+(tz-f[2])*.62)
        for k, v in fix.items():
            v = v3(*v)
            if k in SIDED+('knuckle',): J[k+'_l'] = v; J[k+'_r'] = v*[-1, 1, 1]
            else: J[k] = v
        s.Js = J
        # where they belong: same bone lengths, laid along the directions the motions expect
        D = {k: v.copy() for k, v in J.items() if k in BONES[:6]}
        for sd, sg in (('l', 1), ('r', -1)):
            m = v3(sg, 1, 1); D['clavicle_'+sd] = J['clavicle_'+sd].copy(); D['upperarm_'+sd] = J['upperarm_'+sd].copy(); Y = (J['upperarm_l'][1]+J['upperarm_r'][1])/2; D['upperarm_'+sd][1] = Y; D['thigh_'+sd] = J['thigh_'+sd].copy()
            for a, c in (('upperarm', 'lowerarm'), ('lowerarm', 'hand'), ('thigh', 'calf'), ('calf', 'foot')): L = np.linalg.norm(J[f'{c}_{sd}']-J[f'{a}_{sd}']); d = unit((R[c]-R[a])*m); D[f'{c}_{sd}'] = D[f'{a}_{sd}']+d*L
            b_ = J['ball_'+sd]-J['foot_'+sd]; h = math.hypot(b_[0], b_[2]); D['ball_'+sd] = D['foot_'+sd]+v3(0, b_[1], h)
        s.D = D; return s
    # ---------------------------------------------------------------- who follows which bone
    def bind(s, P, J=None, wide=1.):
        """smooth hand-over at every joint, multiplied down the skeleton, so the shares always add up to one"""
        J = J or s.Js; k = s.H/1.73*wide; W = np.zeros((len(P), len(BONES)), np.float32); x, y, z = P.T; ax = np.abs(x); I = IDX; L = gate(x, .05*k); body = np.ones(len(P)); arms = np.zeros(len(P))
        for sd, sg in (('l', 1), ('r', -1)):
            u, e, h = (J[f'{b}_{sd}'] for b in ('upperarm', 'lowerarm', 'hand')); q = x*sg; mid = np.interp(q, [abs(u[0]), abs(e[0]), abs(h[0])], [u[1], e[1], h[1]]); drop = np.interp(q, [abs(u[0])-.02, abs(u[0])+.10], [.105*k, .20*k]); a = gate((q-abs(u[0])-.012*k)*.90+(y-mid)*.36, .085*k)*step(y, mid-drop-.03*k, mid-drop+.02*k)*step(y, mid+np.interp(q, [abs(u[0]), abs(u[0])+.12], [.17, .26])*k, mid+np.interp(q, [abs(u[0]), abs(u[0])+.12], [.10, .20])*k); f = gate(q-abs(e[0]), .062*k); hd = gate(q-abs(h[0]), .036*k); W[:, I['upperarm_'+sd]] = a*(1-f); W[:, I['lowerarm_'+sd]] = a*f*(1-hd); W[:, I['hand_'+sd]] = a*f*hd; body -= a; arms += a
        body = np.clip(body, 0, 1); ty = (J['thigh_l'][1]+J['thigh_r'][1])/2; tx = (J['thigh_l'][0]-J['thigh_r'][0])/2; leg = gate(ty-.028*k+.34*(ax-tx)-y, .10*k)
        for sd, side in (('l', L), ('r', 1-L)):
            t, c, f, b = (J[f'{n}_{sd}'] for n in ('thigh', 'calf', 'foot', 'ball')); w = body*leg*side; g = gate(c[1]-y, .075*k); ft = gate(f[1]+.012*k-y, .045*k); bl = gate(z-b[2]+.012*k, .035*k)*(y < f[1]+.05*k); W[:, I['thigh_'+sd]] = w*(1-g); W[:, I['calf_'+sd]] = w*g*(1-ft); W[:, I['foot_'+sd]] = w*g*ft*(1-bl); W[:, I['ball_'+sd]] = w*g*ft*bl
        w = body*(1-leg)
        for a, b_, wd in (('pelvis', 'spine_01', .11), ('spine_01', 'spine_02', .11), ('spine_02', 'spine_03', .12), ('spine_03', 'neck_01', .055), ('neck_01', 'Head', .045)): g = gate(y-J[b_][1]-(.0 if b_ != 'neck_01' else .012*k), wd*k); W[:, I[a]] = w*(1-g); w = w*g
        W[:, I['Head']] = w; c = W[:, I['spine_03']]
        for sd, sg in (('l', 1), ('r', -1)): u = J['upperarm_'+sd]; g = gate(x*sg-abs(u[0])*.52, .09*k)*step(y, u[1]-.13*k, u[1]-.05*k)*.75; W[:, I['clavicle_'+sd]] = c*g*(x*sg > 0);
        W[:, I['spine_03']] = c-W[:, I['clavicle_l']]-W[:, I['clavicle_r']]; return W/np.maximum(W.sum(1, keepdims=True), 1e-6)
    # ---------------------------------------------------------------- fingers
    def fist(s, side, curl=(72, 92, 58), thumb=(-.50, -.62, .30), bend=38, need=4, spread=.0, show=False, span=None):
        """bends the sculpted fingers. curl: degrees at the knuckle, middle and end joint. thumb: the way it ends up pointing (for the right hand). Returns the middle of the grip"""
        b = s.b; sg = 1 if side == 'l' else -1; C = getattr(b, 'curl', None); C = b.S.copy() if C is None else C; u = b.S[:, 0]*sg; h = s.Js['hand_'+side]; w0 = abs(h[0]); tip = u.max(); L = tip-w0; hand = np.nonzero(u > w0+.02*L)[0]; A = b.links()[hand][:, hand]; uh = u[hand]; found = None; th = None; least = max(12, len(hand)*.004)
        def comps(u0): q = np.nonzero(uh > u0)[0]; n, lab = connected_components(A[q][:, q], directed=False); c = np.bincount(lab); return [hand[q[lab == i]] for i in range(n) if c[i] > least]
        for u0 in np.linspace(w0+.10*L, tip-.10*L, 90):
            cs = comps(u0)
            if th is None and len(cs) >= 2:
                cs2 = sorted(cs, key=lambda c: u[c].max()); q = cs2[0]
                if b.S[q][:, 2].mean() > b.S[hand][:, 2].mean() and u[q].max()-u0 > .10*L: th = (u0, q)
            fs = [c for c in cs if th is None or not np.isin(c, th[1]).any()]
            if len(fs) >= need and (found is None or len(fs) > len(found[1])): found = (u0, fs)
            if found and len(found[1]) >= 4: break
        if not th and found: # a thumb that sticks out to the front does not split off along the fingers: look along slanted lines as well
            fin = np.concatenate(found[1]); zz = b.S[:, 2]-h[2]; bestT = 0
            for deg in (25, 45, 65, 85):
                w_ = (u-w0)*math.cos(math.radians(deg))+zz*math.sin(math.radians(deg)); wh = w_[hand]
                for s0 in np.linspace(np.percentile(wh, 60), wh.max()-.04*L, 26):
                    q = np.nonzero(wh > s0)[0]; n, lab = connected_components(A[q][:, q], directed=False); cc = np.bincount(lab)
                    for i in np.nonzero(cc > least*.5)[0]:
                        c = hand[q[lab == i]]; ln = np.ptp(w_[c]); ln_ = np.linalg.norm(np.ptp(b.S[c], 0))
                        if np.isin(c, fin).mean() < .02 and .10*L < ln_ < .62*L and len(c) < .22*len(hand) and b.S[c][:, 2].mean() > b.S[hand][:, 2].mean() and ln > bestT: bestT = ln; th = (None, c, w_)
        if not found: say(side, 'hand: fingers not found, best', max((len(comps(u0)) for u0 in np.linspace(w0+.3*L, tip-.1*L, 30)), default=0)); return None
        u0, fs = found; fs = sorted(fs, key=lambda c: -b.S[c][:, 2].mean()); say(side, 'hand:', len(fs), 'fingers from', round((u0-w0)/L, 2), 'thumb' if th else 'no thumb'); grips = []; pal = b.S[hand]
        for i, c in enumerate(fs):
            V = b.S[c]; base = V[u[c] < u0+.012].mean(0); far = np.linalg.norm(V-base, axis=1); t = V[far > np.percentile(far, 98.5)].mean(0); d = unit(t-base); vis = np.linalg.norm(t-base); m = base-d*vis*.24; full = vis*1.24; pip, dip = m+d*full*.46, m+d*full*.75; down = unit(v3(0, -1, 0)-d*(-d[1])); k = np.cross(d, down); near = np.zeros(len(b.S), bool); near[c] = True; r = np.percentile(np.linalg.norm(np.cross(V-base, d), axis=1), 80); q = (b.S-m)@d/full; off = np.linalg.norm(np.cross(b.S-m, d), axis=1); near |= (u > w0+.25*L) & (u <= u0+.001) & (q > -.12) & (q < .45) & (off < r*1.5); ix = np.nonzero(near)[0]; q = q[ix]; a = np.radians(curl); lat = np.where(np.isin(ix, c), 1, step(off[ix], r*1.5, r*.8)); k2 = k; V = C[ix]
            V = spin(V, dip, k2, a[2]*step(q, .70, .80)); V = spin(V, pip, k2, a[1]*step(q, .40, .53)); V = spin(V, m, k2, a[0]*step(q, -.08, .14)*lat); C[ix] = V; far_ = lambda p: spin(spin(spin(p[None], dip, k2, a[2]*(p is t)), pip, k2, a[1]*(p is not pip)), m, k2, a[0])[0]; grips.append((m+far_(pip)+far_(dip)+far_(t))/4)
        if th:
            u1, c = th[:2]; V = b.S[c]; base = V[u[c] < u1+.010].mean(0) if u1 is not None else V[th[2][c] < th[2][c].min()+.009].mean(0); u1 = u1 if u1 is not None else float(np.max(u[c])); far = np.linalg.norm(V-base, axis=1); t = V[far > np.percentile(far, 98)].mean(0); d = unit(t-base); vis = np.linalg.norm(t-base); m = base-d*vis*.55; full = vis*1.55; mid = m+d*full*.62; goal = unit(v3(*thumb)*[-sg, 1, 1]) if sg > 0 else unit(v3(*thumb)); k, a = arc(d, goal); q = (b.S-m)@d/full; off = np.linalg.norm(np.cross(b.S-m, d), axis=1); r = np.percentile(np.linalg.norm(np.cross(V-base, d), axis=1), 80); near = np.zeros(len(b.S), bool); near[c] = True; near |= (u > w0) & (u <= u1+.02) & (q > -.15) & (q < .5) & (off < r*1.7) & (b.S[:, 2] > pal[:, 2].mean()); ix = np.nonzero(near)[0]; q = q[ix]; lat = np.where(np.isin(ix, c), 1, step(off[ix], r*1.7, r*.9)); V = C[ix]; V = spin(V, mid, np.cross(goal, v3(0, 0, 1)) if False else np.cross(d, unit(v3(-sg*.4, -1, -.2))), np.radians(bend)*step(q, .55, .72)); V = spin(V, m, k, a*step(q, -.10, .30)*lat); C[ix] = V
        b.curl = C; g = np.mean(grips[:3] if len(grips) > 2 else grips, 0); return g
    # ---------------------------------------------------------------- straight T-pose
    def move(s, P, W, J=None, D=None):
        """carries points from the sculpted pose into the straight one"""
        J, D = J or s.Js, D or s.D; out = np.zeros_like(P); M = {}
        for b in BONES:
            sd = b[-1] if b[-2:] in ('_l', '_r') else ''; root = b[:-2] if sd else b; nx = {'upperarm': 'lowerarm', 'lowerarm': 'hand', 'thigh': 'calf', 'calf': 'foot'}.get(root)
            if nx: k, a = arc(J[f'{nx}_{sd}']-J[b], D[f'{nx}_{sd}']-D[b])
            elif root == 'hand': k, a = arc(J['knuckle_'+sd]-J[b], v3(1 if sd == 'l' else -1, 0, 0)); a = min(a, .35)
            elif root in ('foot', 'ball'): d = J['ball_'+sd]-J['foot_'+sd]; k, a = v3(0, 1, 0), -math.atan2(d[0], d[2])
            else: k, a = v3(0, 0, 1), 0.
            M[b] = turn(k, [a])[0]
            if root == 'ball': base = D['foot_'+sd]+M['foot_'+sd]@(J[b]-J['foot_'+sd]); s.D[b] = base
            w = W[:, IDX[b]:IDX[b]+1]; out += w*((P-J[b])@M[b].T+D[b])
        s.M = M; return out
    def pose(s, cuts=None):
        """binds and straightens the body"""
        b = s.b; b.W = s.bind(b.S); C = getattr(b, 'curl', None); b.P = s.move(b.S if C is None else C, b.W); s.nb = len(BONES); return s
    def at(s, p, bone):
        """a place given on the sculpt, carried along by one bone into the straight pose"""
        return s.M[bone]@(np.asarray(p, float)-s.Js[bone])+s.D[bone]
    # ---------------------------------------------------------------- other pieces
    def add(s, name, path, tris, texel=1., bone=None, scale=1., turn_=None, at=(0, 0, 0), centre=None, bind=None, spec=1.):
        """another sculpt, placed in the straight pose. centre: the point of the sculpt (0..1 of its box) that lands on `at`"""
        p = Part(name, f'{s.name}/{path}' if '/' not in path else path, tris, texel, spec); lab, c = p.pieces(); bad = c[lab] < c.max()*.002
        if bad.any(): p.drop(bad)
        lo, hi = p.S.min(0), p.S.max(0); c = lo+(hi-lo)*(np.array(centre if centre is not None else (.5, .5, .5))); V = (p.S-c)*scale; M = np.eye(3) if turn_ is None else np.asarray(turn_, float); p.P = V@M.T+np.asarray(at, float); p.box = (lo, hi); s.parts.append(p); p.bone = bone; p.binder = bind; return p
    def bone(s, name, parent, pos): s.bones.append((name, parent, v3(*pos))); return name
    def chain(s, name, pts, parent, stiff=.4, drag=.08, grav=.9, rad=.04, kind=1):
        """a hanging run of bones through pts; the last point is only where it ends. kind 1 cloth, 2 hair, 3 light ribbons, 4 a wide panel in front that lies across the knees"""
        pts = [v3(*p) for p in pts]; ns = []
        for i, p in enumerate(pts[:-1]): ns.append(s.bone(f'{name}{i}', ns[-1] if ns else parent, p))
        s.chains.append(dict(bones=ns, end=pts[-1].tolist(), stiff=stiff, drag=drag, grav=grav, rad=rad, kind=kind)); return ns, pts
    def hang(s, part, mask, runs, power=2., root=.35, blend=None):
        """gives the masked points to hanging runs [(names, pts), ...], shared between neighbouring runs by distance. root: how far below its start a run takes over completely, in links"""
        names = BONES+[b[0] for b in s.bones]; W = part.W
        if W.shape[1] < len(names): W = np.concatenate([W, np.zeros((len(W), len(names)-W.shape[1]), np.float32)], 1)
        m = np.asarray(mask, np.float32); ix = np.nonzero(m > .001)[0]; V = part.P[ix]; T = []; Dd = []
        for ns, pts in runs:
            best = np.full(len(V), 1e9); t = np.zeros(len(V))
            for i in range(len(pts)-1): a, b_ = pts[i], pts[i+1]; q = np.clip((V-a)@(b_-a)/max(1e-9, (b_-a)@(b_-a)), -1. if i == 0 else 0, 1.5 if i == len(pts)-2 else 1); d = np.linalg.norm(V-a-np.clip(q, 0, 1)[:, None]*(b_-a), axis=1); up = d < best; best[up] = d[up]; t[up] = (i+q)[up]
            T.append(t); Dd.append(best)
        Dd = np.array(Dd); near = 1/np.maximum(Dd-Dd.min(0)*.55, 2e-3)**power; near /= near.sum(0); old = W[ix].copy(); new = np.zeros_like(old); top = np.zeros(len(V))
        for (ns, pts), t, w in zip(runs, T, near):
            n = len(ns); c = t-.5; g = step(t, -.10, root); top += w*(1-g)
            for i, nm in enumerate(ns): lo = 1. if i == 0 else step(c, i-.75, i-.25); hi = 0. if i == n-1 else step(c, i+.25, i+.75); new[:, names.index(nm)] += w*g*(lo*(1-hi))
        W[ix] = old*(1-m[ix])[:, None]+m[ix][:, None]*(new+top[:, None]*old); part.W = W
    def sheet(s, part, mask, thick=.007, cell=.012, tris=900, axis='z', smooth=2.2, name='cloth', texel=1., grow=0, edge=.35, up=0., centre=(0, 0)):
        """Thin cloth comes out of the generator full of pinholes. This takes the masked points away and lays a clean, closed panel through where they were.
        The panel is a height field: axis 'z' for things that hang flat in front or behind, 'x' at the sides, 'back' or 'front' for things that wrap round the body (measured outwards from `centre`).
        up: how much further it reaches under whatever holds it. Returns the new part, still in the sculpted pose's places"""
        b = part; m = np.asarray(mask, bool); f, w = scatter(b, 1500000, 11, b.S); inside = m[b.F[f]].all(1); q = mix(b.S, b, f[inside], w[inside]); n = mix(b.normals(b.S, 1), b, f[inside], w[inside]); wrap = axis in ('back', 'front'); sg = -1 if axis == 'back' else 1; rad = np.hypot(q[:, 0]-centre[0], q[:, 2]-centre[1]); R0 = np.median(rad); u, h = (np.arctan2(q[:, 0]-centre[0], sg*(q[:, 2]-centre[1]))*R0, rad) if wrap else (q[:, 0], q[:, 2]) if axis == 'z' else (q[:, 2], q[:, 0]); y = q[:, 1]; lo = np.array([u.min(), y.min()])-4*cell; k = 4; g = cell/k; nx, ny = (np.array([u.max(), y.max()])+4*cell-lo)/g; nx, ny = int(nx)+1, int(ny+up/g)+1; ix = ((u-lo[0])/g).astype(int); iy = ((y-lo[1])/g).astype(int); cnt = np.zeros((ny, nx)); mid = np.zeros((ny, nx)); np.add.at(cnt, (iy, ix), 1); np.add.at(mid, (iy, ix), h); solid = np.uint8(cnt > 0); solid = cv2.morphologyEx(solid, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); cs, _ = cv2.findContours(solid, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); solid[:] = 0; big = max(cv2.contourArea(c) for c in cs); [cv2.drawContours(solid, [c], -1, 1, -1) for c in cs if cv2.contourArea(c) > big*.05]
        if up:
            for j in np.nonzero(solid.any(0))[0]: t_ = np.nonzero(solid[:, j])[0].max(); solid[t_:t_+int(up/g), j] = 1
        if grow: solid = cv2.dilate(solid, np.ones((3, 3), np.uint8), iterations=grow)
        G = lambda a, r: cv2.GaussianBlur(a, (0, 0), r); r = k*smooth; H = G(mid, r)/np.maximum(G(cnt, r), 1e-9); far = G(cnt, r) < 1e-6
        if far.any(): _, lab = cv2.distanceTransformWithLabels(np.uint8(far), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); yy, xx = np.nonzero(~far); fl = np.zeros(lab.max()+1, int); fl[lab[yy, xx]] = yy*nx+xx; H = H.ravel()[fl[lab.ravel()]].reshape(ny, nx)
        soft = G(solid.astype(np.float32), k*.45);
        X, Y = np.meshgrid(np.arange(0, nx, k), np.arange(0, ny, k)); val = soft[Y, X]; gid = np.full(X.shape, -1); P2 = []; T = []
        def pt(x, y): P2.append((x, y)); return len(P2)-1
        cache = {}
        def corner(i, j): key = (i, j); cache[key] = cache[key] if key in cache else pt(j*k, i*k); return cache[key]
        def cross(i0, j0, i1, j1):
            key = ((i0, j0), (i1, j1)) if (i0, j0) < (i1, j1) else ((i1, j1), (i0, j0))
            if key not in cache:
                (a, c), (d, e) = key; va, vb = val[a, c], val[d, e]; t = np.clip((.5-va)/(vb-va+1e-12), .02, .98); cache[key] = pt((c+(e-c)*t)*k, (a+(d-a)*t)*k)
            return cache[key]
        for i in range(X.shape[0]-1):
            for j in range(X.shape[1]-1):
                c = [(i, j), (i, j+1), (i+1, j+1), (i+1, j)]; on = [val[a] > .5 for a in c]
                if not any(on): continue
                poly = []
                for q_ in range(4):
                    a, d = c[q_], c[(q_+1) % 4]
                    if on[q_]: poly.append(corner(*a))
                    if on[q_] != on[(q_+1) % 4]: poly.append(cross(*a, *d))
                T += [(poly[0], poly[z], poly[z+1]) for z in range(1, len(poly)-1)]
        P2 = np.array(P2, float); T = np.array(T); hh = cv2.remap(H.astype(np.float32), P2[:, 0:1].astype(np.float32), P2[:, 1:2].astype(np.float32), cv2.INTER_LINEAR).ravel(); uu = lo[0]+(P2[:, 0]+.5)*g; yy = lo[1]+(P2[:, 1]+.5)*g; e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); key = np.sort(e, 1); _, inv, cn = np.unique(key, axis=0, return_inverse=True, return_counts=True); rim = e[cn[inv.ravel()] == 1]; onrim = np.zeros(len(P2), bool); onrim[rim.ravel()] = True; th = np.where(onrim, thick*edge, thick)/2; np2 = len(P2); mk = lambda s_: np.stack([centre[0]+(hh+s_*th)*np.sin(uu/R0), yy, centre[1]+sg*(hh+s_*th)*np.cos(uu/R0)], 1) if wrap else np.stack([uu, yy, hh+s_*th], 1) if axis == 'z' else np.stack([hh+s_*th, yy, uu], 1); V = np.concatenate([mk(1), mk(-1)]); a0 = V[T]; out_ = (np.cross(a0[:, 1]-a0[:, 0], a0[:, 2]-a0[:, 0])*(mk(1)-mk(-1))[T[:, 0]]).sum(); keepdir = out_ > 0; front = T if keepdir else T[:, ::-1]; F = np.concatenate([front, front[:, ::-1]+np2]); r0, r1 = (rim[:, 0], rim[:, 1]) if keepdir else (rim[:, 1], rim[:, 0]); F = np.concatenate([F, np.stack([r1, r0, r0+np2], 1), np.stack([r1, r0+np2, r1+np2], 1)])
        p = Part(name, tris=tris, texel=texel, data=dict(S=V, P=V.copy(), F=F, C=np.zeros((len(F), 3, 2)), col=np.zeros((len(V), 3)), rou=np.full(len(V), .8), met=np.zeros(len(V)), base=np.full((8, 8, 3), .5, np.float32), mr=np.full((8, 8, 3), .5, np.float32))); p.donor = b; p.donorS = q; p.donorN = unit(n); p.donorC = b.look(np.einsum('nki,nk->ni', b.C[f[inside]], w[inside])); t = cKDTree(q); _, i = t.query(V); p.col = p.donorC[i][:, :3]; p.pics = b.pics; p.place = b.place; p.D = getattr(b, 'D', 0); p.t = getattr(b, 't', 0); p.half = getattr(b, 'half', .55); p.believe = b.believe; p.spec = .6; s.parts.append(p); say(name, 'panel', len(F), 'triangles'); return p
    def flat(s, name, pic, mask, root, scale, shape, tris=900, texel=1., thick=.006, ribs=None, rib=.016, cell=.018, mirror=False, parent='spine_03'):
        """A wing or banner cut straight out of one picture: the outline becomes the mesh, dark ribs are raised. root: the pixel it hangs from, in 0..1 of the picture; scale: metres for the full picture width;
        shape(u, v) -> how far back each place lies, with u outwards and v upwards from the root in metres"""
        im = cv2.cvtColor(cv2.imread(pic), cv2.COLOR_BGR2RGB); m = cv2.imread(mask, 0); im = bleed(im, cv2.erode(np.uint8(m > 127), np.ones((3, 3), np.uint8), iterations=4) > 0); m = cv2.GaussianBlur(m.astype(np.float32)/255, (0, 0), 1.5); h, w = m.shape; k = max(2, int(cell/scale*w)); X, Y = np.meshgrid(np.arange(0, w, k), np.arange(0, h, k)); val = m[Y, X]; P2, T, cache = [], [], {}
        def node_(key, x, y):
            if key not in cache: P2.append((x, y)); cache[key] = len(P2)-1
            return cache[key]
        for i in range(X.shape[0]-1):
            for j in range(X.shape[1]-1):
                c = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]; on = [val[a] > .5 for a in c]; poly = []
                if not any(on): continue
                for q in range(4):
                    a, d = c[q], c[(q+1) % 4]
                    if on[q]: poly.append(node_(a, a[1]*k, a[0]*k))
                    if on[q] != on[(q+1) % 4]: e = (a, d) if a < d else (d, a); va, vb = val[e[0]], val[e[1]]; t = np.clip((.5-va)/(vb-va+1e-9), .02, .98); poly.append(node_(e, (e[0][1]+(e[1][1]-e[0][1])*t)*k, (e[0][0]+(e[1][0]-e[0][0])*t)*k))
                T += [(poly[0], poly[z], poly[z+1]) for z in range(1, len(poly)-1)]
        P2, T = np.array(P2, float), np.array(T); bone_ = cv2.GaussianBlur((ribs(im.astype(np.float32)/255) if ribs else np.zeros((h, w))).astype(np.float32), (0, 0), w/220.); smp = lambda a: cv2.remap(a.astype(np.float32), P2[:, 0:1].astype(np.float32), P2[:, 1:2].astype(np.float32), cv2.INTER_LINEAR).ravel(); r = np.clip(smp(bone_), 0, 1); u = (P2[:, 0]/w-root[0])*scale; v = (root[1]-P2[:, 1]/h)*scale*h/w; e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); _, inv, cn = np.unique(np.sort(e, 1), axis=0, return_inverse=True, return_counts=True); rim = e[cn[inv.ravel()] == 1]; onrim = np.zeros(len(P2), bool); onrim[rim.ravel()] = True; th = (thick+rib*r)*np.where(onrim, .3, 1)/2; z = -shape(u, v); n = len(P2); V = np.concatenate([np.stack([u, v, z+th], 1), np.stack([u, v, z-th], 1)]); F_ = T; a0 = V[F_]; F_ = F_ if np.cross(a0[:, 1]-a0[:, 0], a0[:, 2]-a0[:, 0])[:, 2].sum() > 0 else F_[:, ::-1]; e = np.concatenate([F_[:, [0, 1]], F_[:, [1, 2]], F_[:, [2, 0]]]); rim = e[cn[np.unique(np.sort(e, 1), axis=0, return_inverse=True)[1].ravel()] == 1]; F_ = np.concatenate([F_, F_[:, ::-1]+n, np.stack([rim[:, 1], rim[:, 0], rim[:, 0]+n], 1), np.stack([rim[:, 1], rim[:, 0]+n, rim[:, 1]+n], 1)]); uv = np.stack([(P2[:, 0]+.5)/w, 1-(P2[:, 1]+.5)/h], 1); uv = np.concatenate([uv, uv])
        if mirror: V = V*[-1, 1, 1]; F_ = F_[:, ::-1]
        p = Part(name, tris=tris, texel=texel, data=dict(S=V, P=V.copy(), F=F_, C=uv[F_], col=np.zeros((len(V), 3)), rou=np.full(len(V), .6), met=np.zeros(len(V)), base=im.astype(np.float32)/255, mr=np.full((8, 8, 3), .5, np.float32))); p.col = p.look(uv)[:, :3]; p.met = np.zeros(len(V)); p.uvw = np.stack([np.concatenate([u, u]), np.concatenate([v, v])], 1); p.spec = .7; s.parts.append(p); return p
    def rigid(s, part, mask, bone):
        """hard pieces keep their shape: the masked points follow one bone only"""
        names = BONES+[b[0] for b in s.bones]; m = np.asarray(mask, np.float32)[:, None]; W = part.W
        if W.shape[1] < len(names): W = np.concatenate([W, np.zeros((len(W), len(names)-W.shape[1]), np.float32)], 1)
        o = np.zeros(W.shape[1], np.float32); o[names.index(bone)] = 1; part.W = W*(1-m)+m*o
    # ---------------------------------------------------------------- a better head on the same shoulders
    def head(s, path, cut=None, tris=5600, texel=2.1, snap=.013, below=.014, drop=None, keep=None, nudge=(0, 0, 0), grow=1., fix=1., tilt=.035, pics='h_'):
        """Swaps in a separately sculpted head. Its size and place come from finding the same face in both front pictures, its depth from the old surface, then it is cut through the neck just under the chin,
        and its rim is pulled onto the old neck so nothing gapes. cut: height of the join in the straight pose, when the automatic one is wrong. keep(part)/drop(part): masks for what else stays or goes"""
        from scipy.optimize import minimize
        b = s.b; p = Part('head', f'{s.name}/{path}' if '/' not in path else path, tris, texel); lab, c = p.pieces(); bad = c[lab] < c.max()*.004
        if bad.any(): p.drop(bad)
        hw = b.W[:, IDX['Head']]; old = b.P[hw > .9]; rng = np.random.default_rng(1); o = old[rng.choice(len(old), min(2600, len(old)))]; n = p.S[rng.choice(len(p.S), 40000)]; tn = cKDTree(n)
        def rot(V, a): c_, s_ = math.cos(a), math.sin(a); return np.stack([V[:, 0], V[:, 1]*c_-V[:, 2]*s_, V[:, 1]*s_+V[:, 2]*c_], 1)
        def cost(v, o=o, part=.82): k, tx, ty, tz, a = v; d, _ = tn.query(rot((o-[tx, ty, tz])/k, -a)); d = np.sort(d*k); return d[:int(len(d)*part)].mean()+.02*max(0, abs(a)-tilt)+(.0 if part > .85 else .0)
        # the same face is in both pictures, and each sculpt lies exactly on its own picture: so matching the pictures gives size and place
        p.views(s.lib, names=('front',), trust=(1.,), prefix=pics); kb, tb, score = facematch(b.pics[0], p.pics[0]); sx = lambda u: (u/512-1)*b.half; sh = lambda u: (u/512-1)*p.half; mb, mh = b.pics[0]['M'], p.pics[0]['M']; q = lambda M, xy: M[:, :2]@np.asarray(xy, float)+M[:, 2]; h0, h1 = np.array([300., 300.]), np.array([1000., 1000.]); B0, B1 = q(mb, h0*kb+tb), q(mb, h1*kb+tb); H0, H1 = q(mh, h0), q(mh, h1); fb = b.place(b.S[hw > .9]); near = lambda q_, lo_, hi_: float(np.median(q_[(q_[:, 2] > np.percentile(q_[:, 2], lo_)) & (q_[:, 2] < np.percentile(q_[:, 2], hi_))][:, 2])); ch = q(mh, np.array([p.pics[0]['img'].shape[1]/2]*2)); face_h = p.S[(np.abs(p.S[:, 0]) < .10) & (np.abs(p.S[:, 1]+sh(ch[1])) < .20)]; zb, zh = near(fb, 88, 98), near(face_h, 80, 97); eb, eh = (b.D-zb)/b.D, (p.D-zh)/p.D          # nearer things look bigger: undo that for both
        k = (sx(B1[0])-sx(B0[0]))*eb/((sh(H1[0])-sh(H0[0]))*eh)*s.k; tx = (sx(B0[0])*eb-s.off[0])*s.k-sh(H0[0])*eh*k; ty = (-sx(B0[1])*eb-s.off[1])*s.k+sh(H0[1])*eh*k; bone_ = s.D['Head']-s.Js['Head']; tx += bone_[0]; ty += bone_[1]; k *= fix; ty += (1-fix)*0
        hz = np.median(old[:, 2]); fc = old[(old[:, 2] > hz+.012) & (old[:, 1] > s.D['Head'][1]-.03) & (old[:, 1] < s.D['Head'][1]+.15*s.H/1.8) & (np.abs(old[:, 0]) < .075*s.H/1.8)]; fc = fc[rng.choice(len(fc), min(3000, len(fc)))]; tz0 = min((cost([k, tx, ty, z_, 0.], fc, .9), z_) for z_ in np.arange(-.30, .31, .01))[1]; r = minimize(lambda v: cost([k, tx, ty, v[0], v[1]], fc, .9), [tz0, 0.], method='Nelder-Mead', options=dict(maxiter=80, initial_simplex=[[tz0, 0], [tz0+.01, 0], [tz0, .03]])); tz, a = r.x; V = rot(p.S, a)*k+[tx, ty, tz]; say('head matched by its picture:', round(float(score), 2), 'scale', round(float(k), 3), 'tilt', round(math.degrees(a), 1), 'gap mm', round(r.fun*1000, 1)); p.place = None
        if grow != 1.: q = v3(0, s.D['Head'][1], s.D['Head'][2]); V = (V-q)*grow+q
        V = V+v3(*nudge); mid = np.abs(V[:, 0]) < .010; ys = np.arange(s.D['neck_01'][1]-.06, s.D['Head'][1]+.16, .003); fr = np.array([V[mid & (np.abs(V[:, 1]-y) < .003)][:, 2].max(initial=-9) for y in ys]); face = np.nanmax(fr); up = np.nonzero(fr > face-.052*s.H/1.8)[0]
        if cut is None:
            i = up[0]
            while i in up: i += 1
            n0 = int(np.argmax(fr)); e = n0; lim = .030*s.H/1.8; w = max(1, round(.018/.003))
            for q in range(n0-w, w, -1):
                if fr[q]-fr[q-w] > lim*.62 and fr[q]-fr[max(0, q-2*w)] > lim: e = q; break
            s.profile = (ys, fr); cut = ys[e]-below-.006; say('chin at', round(float(ys[e]), 3), 'joined at', round(float(cut), 3))
        p.P = V; line = lambda V: V[:, 1]-cut; low = line(p.P) < -.004
        if keep is not None: low |= ~keep(p)
        p.drop(low); lab, c = p.pieces(); small = c[lab] < c.max()*.02
        if small.any(): p.drop(small)
        oldtop = (line(b.P) > .004) & (b.W[:, IDX['Head']]+b.W[:, IDX['neck_01']] > .5)
        if drop is not None: oldtop |= drop(b)
        rim = step(line(p.P), snap, .0)[:, None]; tr = cKDTree(b.P); d, i = tr.query(p.P); near = step(d, .045, .015)[:, None]; p.P = p.P+(b.P[i]-p.P)*rim*near*.96; p.seam = (rim*near)[:, 0]; p.seamcol = b.col[i]; b.drop(oldtop); p.W = np.zeros((len(p.P), len(BONES)), np.float32); g = gate(p.P[:, 1]-s.D['Head'][1]+.004, .05); p.W[:, IDX['Head']] = g; p.W[:, IDX['neck_01']] = 1-g; s.cut = cut; s.parts.append(p); return p
    # ---------------------------------------------------------------- pictures of the fit, to check by eye
    def proof(s, fn=None, pose='S'):
        out = []; V = getattr(s.b, pose); N = s.b.normals(V); J = s.Js if pose == 'S' else s.D
        for ax, sg in ((0, 1), (2, 1)):
            W_, H_ = 900, 900; k = 430/max(1., s.H/2+.1)*1.; u = V[:, 0] if ax == 0 else -V[:, 2]; dep = V[:, 2] if ax == 0 else V[:, 0]; o = np.argsort(dep); im = np.full((H_, W_, 3), 60, np.uint8); X = (W_/2+u*k).astype(int); Y = (H_-40-V[:, 1]*k*.92).astype(int); sh = np.clip(.35+.6*np.abs(N[:, 2 if ax == 0 else 0]), 0, 1); c = np.uint8(np.clip(s.b.col*255*1.2+30, 0, 255)*sh[:, None])[:, ::-1]; ok = (X >= 0) & (X < W_-1) & (Y >= 0) & (Y < H_-1); o = o[ok[o]]
            for a in (0, 1):
                for b_ in (0, 1): im[Y[o]+a, X[o]+b_] = c[o]
            pt = lambda p: (int(W_/2+(p[0] if ax == 0 else -p[2])*k), int(H_-40-p[1]*k*.92))
            for n in BONES:
                if PAR[n]: cv2.line(im, pt(J[PAR[n]]), pt(J[n]), (0, 255, 255), 1)
            for n in J: cv2.circle(im, pt(J[n]), 4, (0, 255, 0) if n.endswith('_l') else (0, 120, 255) if n.endswith('_r') else (255, 200, 0), -1)
            out.append(im)
        fn = fn or f'{s.lib}/proof_{pose}.jpg'; cv2.imwrite(fn, np.hstack(out)); say('wrote', fn)
    # ---------------------------------------------------------------- finish: reduce, unwrap, bake, paint, save
    def finish(s, size=2048, lods=(21000, 7600, 1900), light=None, meta=None, glow=None, spec=None, tone=None, out=None):
        """QUICK=1 in the environment makes a rough one in half the time, for checking shape and motion"""
        if QUICK: size //= 2
        s.meta.update(meta or {}); names = BONES+[b[0] for b in s.bones]; par = [int(p) for p in PARI]+[names.index(b[1]) for b in s.bones]; J = np.array([s.D[b] for b in BONES]+[b[2] for b in s.bones], np.float32); nb = len(names); assert nb <= 58, nb
        for p in s.parts:
            if getattr(p, 'W', None) is None: p.W = p.binder(p) if p.binder else np.eye(nb, dtype=np.float32)[[names.index(p.bone)]*len(p.P)]
            if p.W.shape[1] < nb: p.W = np.concatenate([p.W, np.zeros((len(p.W), nb-p.W.shape[1]), np.float32)], 1)
            p.N = p.normals(p.P); p.H = p.P[:, 1]
        shade(s.parts); G = [];
        for p in s.parts:
            I = reduce(warp(s, p), p.N, p.F, p.tris); u = np.unique(I); mp = np.full(len(p.P), -1); mp[u] = np.arange(len(u)); g = dict(part=p, V=p.P[u], S=p.S[u], N=p.N[u], W=p.W[u], ao=p.ao[u], F=mp[I], Q=warp(s, p, True)[u]); G.append(g); say(p.name, 'reduced to', len(I), 'triangles')
        # one atlas for everything; important pieces take more of it
        o = 0; Q, F, N, who = [], [], [], []
        for i, g in enumerate(G): Q.append(g['Q']); N.append(g['N']); F.append(g['F']+o); who.append(np.full(len(g['V']), i)); o += len(g['V'])
        Q, F, N, who = np.concatenate(Q), np.concatenate(F), np.concatenate(N), np.concatenate(who); vm, F2, uv = unwrap(Q, F, N, size); cat = lambda k: np.concatenate([g[k] for g in G])[vm]; V, S, Nn, W, ao = cat('V'), cat('S'), cat('N'), cat('W'), cat('ao'); who = who[vm]; say('unwrapped:', len(V), 'vertices'); tex = bake(s, G, V, S, Nn, who, F2, uv, size, glow, spec, light, tone)
        o_ = np.argsort(-W, 1)[:, :4]; bw = np.take_along_axis(W, o_, 1); bw[bw < .012] = 0; bw /= bw.sum(1, keepdims=True); L = chainlods(V, Nn, uv, F2, lods); rec = dict(name=os.path.splitext(os.path.basename(out))[0] if out else s.name, V=V.astype(np.float32), N=Nn.astype(np.float32), U=uv.astype(np.float32), bi=o_.astype(np.uint8), bw=bw.astype(np.float32), ao=ao.astype(np.float32), I=F2.astype(np.uint32), names=names, par=par, J=J, chains=s.chains, size=s.size, tex=tex, lods=L, meta=s.meta, clips=None, who=who.astype(np.uint8), parts=[p.name for p in s.parts])
        fn = out or f'{_P.OUT}/{s.name}.pkl'; pickle.dump(rec, open(fn, 'wb')); cv2.imwrite(f'{s.lib}/atlas.jpg', cv2.cvtColor(tex[..., :3], cv2.COLOR_RGB2BGR)); say('saved', fn, 'lods', [len(l)//3 for l in L], 'bones', nb, 'tex mean', (tex[..., :3][tex[..., :3].sum(2) > 5].mean(0)/255).round(3)); return rec
# ---------------------------------------------------------------- helpers
def warp(s, p, tex=False):
    """the same shape with the parts that matter blown up, so reducing and unwrapping spend more on them"""
    V = p.P.copy(); f = p.texel if tex else 1.
    if p.name == 'body':
        for sd in 'lr': h = s.D['hand_'+sd]; V += p.W[:, IDX['hand_'+sd]:IDX['hand_'+sd]+1]*(V-h)*((1.0 if tex else 1.2)*getattr(s, 'handy', 1.))
        if len(s.parts) and not any(q.name == 'head' for q in s.parts): n = s.D['neck_01']; w = (p.W[:, IDX['Head']]+p.W[:, IDX['neck_01']])[:, None]; V += w*(V-n)*(1.3 if tex else 1.5)
    if tex and p.sharp is not None: c, r, k = p.sharp; V += (V-c)*(k-1)*np.exp(-.5*(((p.P-c)/r)**2).sum(1))[:, None]          # (middle, how far it reaches each way, how many times as fine): more texels for the eyes
    return V*f
def node(script, head, *arrays):
    fn = f'{_P.TMP}/mesh_{os.getpid()}'; m = dict(head, parts=[]); o = 0
    with open(fn+'.bin', 'wb') as f:
        for a in arrays: b = np.ascontiguousarray(a).tobytes(); m['parts'].append([str(a.dtype), o, a.size]); f.write(b); o += len(b)
    json.dump(m, open(fn+'.json', 'w')); r = subprocess.run(['node', _P.ART+'/'+script, fn], capture_output=True, text=True, env={**os.environ, 'WARTABLE_TOOLS': TOOLS})
    if r.returncode: raise RuntimeError(r.stderr[-1500:])
    out = [np.frombuffer(open(f'{fn}.{i}.out', 'rb').read(), np.uint32).copy() for i in range(len(json.loads(r.stdout.strip().splitlines()[-1])))]
    for e in ['.bin', '.json']+[f'.{i}.out' for i in range(len(out))]: os.remove(fn+e)
    return out
def reduce(V, N, F, tris):
    if len(F) <= tris: return F
    return node('simplify.mjs', dict(mode='near', targets=[int(tris)]), V.astype(np.float32), (N*1.).astype(np.float32), F.astype(np.uint32).ravel())[0].reshape(-1, 3).astype(int)
def chainlods(V, N, U, F, tris): return node('simplify.mjs', dict(mode='lods', targets=[int(t) for t in tris]), V.astype(np.float32), np.concatenate([N*.5, U*2.], 1).astype(np.float32), F.astype(np.uint32).ravel())
def unwrap(V, F, N, size):
    import xatlas; a = xatlas.Atlas(); a.add_mesh(V.astype(np.float32), F.astype(np.uint32), N.astype(np.float32)); c = xatlas.ChartOptions(); c.max_iterations = 3; c.normal_deviation_weight = 1.6; c.roundness_weight = .02; c.straightness_weight = 4.; c.max_cost = 3.; k = xatlas.PackOptions(); k.padding = 5; k.resolution = size; k.bilinear = True; k.blockAlign = False; k.bruteForce = False; a.generate(c, k); vm, I, uv = a[0]; say('atlas: charts', a.chart_count, 'pages', a.atlas_count, 'filled', round(float(a.utilization), 2)); assert a.atlas_count == 1, 'more than one page'; return vm.astype(int), I.astype(int), uv
def sphere(n): i = np.arange(n)+.5; y = 1-2*i/n; r = np.sqrt(1-y*y); a = i*2.399963; return np.stack([np.cos(a)*r, y, np.sin(a)*r], 1)
def scatter(p, n, seed=0, V=None):
    """n random places on a part's surface: (face, corner shares)"""
    V = p.P if V is None else V; a = V[p.F]; ar = np.linalg.norm(np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0]), axis=1); r = np.random.default_rng(seed); c = np.cumsum(ar); f = np.searchsorted(c, r.random(n)*c[-1]).clip(0, len(ar)-1); x, y = r.random(n), r.random(n); q = np.sqrt(x); return f, np.stack([1-q, q*(1-y), q*y], 1)
def mix(x, p, f, w): return np.einsum('nk...,nk->n...', x[p.F[f]], w)
def shade(parts, dirs=60 if QUICK else 170, res=900):
    """how much sky and how much of anything each point sees, and whether it is a ridge or a crease"""
    pts = [mix(p.P, p, *scatter(p, 1500000 if len(p.F) > 60000 else 500000, 3)) for p in parts]; A = torch.tensor(np.concatenate(pts), dtype=torch.float32, device=DEV); c = A.mean(0); R = float((A-c).norm(dim=1).max())*1.02; Q = torch.tensor(np.concatenate([p.P+p.N*.004 for p in parts]), dtype=torch.float32, device=DEV); N = torch.tensor(np.concatenate([p.N for p in parts]), dtype=torch.float32, device=DEV); sky = torch.zeros(len(Q), device=DEV); al = sky.clone(); ws = sky.clone(); wa = sky.clone(); px = 2*R/res
    for d in sphere(dirs):
        t = unit(np.cross(d, [0, 1, .01] if abs(d[1]) < .95 else [1, 0, 0])); b = np.cross(d, t); M = torch.tensor(np.stack([t, b, d]), dtype=torch.float32, device=DEV); a = (A-c)@M.T; ix = ((a[:, 0]+R)/px).long().clamp(0, res-1)*res+((a[:, 1]+R)/px).long().clamp(0, res-1); z = torch.full((res*res,), -9., device=DEV); z.scatter_reduce_(0, ix, a[:, 2], 'amax'); q = (Q-c)@M.T; iq = ((q[:, 0]+R)/px).long().clamp(0, res-1)*res+((q[:, 1]+R)/px).long().clamp(0, res-1); vis = (q[:, 2] > z[iq]-.006).float(); nd = (N@M[2]).clamp(min=0); up = .5+.5*float(d[1]); sky += vis*nd*up; ws += nd*up; al += vis*nd; wa += nd
    sky = (sky/ws.clamp(min=1e-4)).cpu().numpy(); al = (al/wa.clamp(min=1e-4)).cpu().numpy(); o = 0
    for p in parts:
        n = len(p.P); L = p.links(); dg = 1/np.maximum(np.asarray(L.sum(1)).ravel(), 1)[:, None]; p.ao = np.clip(p.soften(sky[o:o+n], 3)*1.12, 0, 1); p.occ = p.soften(al[o:o+n], 2); o += n; edge = np.median(np.linalg.norm(p.P[p.F[:4000, 0]]-p.P[p.F[:4000, 1]], axis=1)); out = []
        for mm in (2.2, 7.):
            it = int(np.clip((mm*1e-3/edge)**2*1.6, 3, 60)); V = p.P.copy()
            for _ in range(it): V = .4*V+.6*dg*(L@V)
            h = ((p.P-V)*p.N).sum(1); out.append(np.clip(h/(mm*1e-3*.32), -1, 1))
        p.ridge = .6*out[0]+.4*out[1]
def raster(F, uv, size):
    """which triangle covers each texel, and the corner shares there"""
    tri = np.full((size, size), -1, np.int32); bc = np.zeros((size, size, 3), np.float32); T = uv[F]*size-.5
    for i, t in enumerate(T):
        x0, y0 = np.floor(t.min(0)).astype(int); x1, y1 = np.ceil(t.max(0)).astype(int); x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, size-1), min(y1, size-1)
        if x1 < x0 or y1 < y0: continue
        d = (t[1, 1]-t[2, 1])*(t[0, 0]-t[2, 0])+(t[2, 0]-t[1, 0])*(t[0, 1]-t[2, 1])
        if abs(d) < 1e-9: continue
        yy, xx = np.mgrid[y0:y1+1, x0:x1+1]; a = ((t[1, 1]-t[2, 1])*(xx-t[2, 0])+(t[2, 0]-t[1, 0])*(yy-t[2, 1]))/d; b = ((t[2, 1]-t[0, 1])*(xx-t[2, 0])+(t[0, 0]-t[2, 0])*(yy-t[2, 1]))/d; c = 1-a-b; m = np.minimum(np.minimum(a, b), c); e = -.75/max(1., math.sqrt(abs(d))); ok = m >= e; ok &= (tri[y0:y1+1, x0:x1+1] < 0) | (m >= 0); w = np.clip(np.stack([a, b, c], -1), 0, 1); w /= w.sum(-1, keepdims=True); tri[y0:y1+1, x0:x1+1][ok] = i; bc[y0:y1+1, x0:x1+1][ok] = w[ok]
    return tri, bc
def bake(s, G, V, S, N, who, F, uv, size, glow, spec, light, tone):
    """looks every texel up on the dense sculpt, then paints light, shade and edges into it by hand rules"""
    tri, bc = raster(F, uv, size); ys, xs = np.nonzero(tri >= 0); t = tri[ys, xs]; w = bc[ys, xs]; n = len(t); at = lambda x: np.einsum('nk...,nk->n...', x[F[t]], w); Ps, Pt, Nt = at(S), at(V), unit(at(N)); part = who[F[t][:, 0]]; res = {k: np.zeros((n, d), np.float32) for k, d in (('col', 3), ('rou', 1), ('met', 1), ('N', 3), ('ao', 1), ('occ', 1), ('ridge', 1), ('glow', 1), ('sp', 1), ('lit', 1))}
    for i, g in enumerate(G):
        p = g['part']; ix = np.nonzero(part == i)[0]
        if not len(ix): continue
        k = min(1500000 if QUICK else 5000000, max(400000, len(ix)*3)); f, b = scatter(p, k, 7, warp(s, p, True)); src = mix(p.S, p, f, b); tx = p.look(np.einsum('nki,nk->ni', p.C[f], b)); sn = unit(mix(p.normals(p.S, 1), p, f, b))
        if getattr(p, 'donor', None) is not None: td = cKDTree(np.concatenate([p.donorS, p.donorN*.004], 1)); dd, jd = td.query(np.concatenate([src, sn*.004], 1), k=6, workers=-1); wd = 1/np.maximum(dd, 1e-4)**2; wd /= wd.sum(1, keepdims=True); tx = np.einsum('nk...,nk->n...', p.donorC[jd], wd).astype(np.float32)
        lam = .012*np.ptp(p.S, 0).max()/max(1e-6, np.ptp(p.P, 0).max()); tree = cKDTree(np.concatenate([src, sn*lam], 1).astype(np.float32))
        # the way the surface faced on the sculpt, not in the new pose
        own = p.normals(p.S, 1); tm = cKDTree(p.S); _, j = tm.query(Ps[ix], workers=-1)
        if getattr(p, 'thin', False): c3 = S[F[t[ix]]]; gn = unit(np.cross(c3[:, 1]-c3[:, 0], c3[:, 2]-c3[:, 0])); _, jk = tm.query(Ps[ix], k=48, workers=-1); same = np.einsum('nkj,nj->nk', own[jk], gn) > .25; j = np.where(same.any(1), jk[np.arange(len(jk)), same.argmax(1)], j)          # two layers close together (a skirt, a hollow plate): only places that face the same way count, or the inner side shows through as speckles
        nq = own[j]
        if getattr(p, 'cut', False): c3 = S[F[t[ix]]]; nq = unit(np.cross(c3[:, 1]-c3[:, 0], c3[:, 2]-c3[:, 0]))          # cut like a stone: every facet looks for its own colour only
        d, q = tree.query(np.concatenate([Ps[ix], nq*lam], 1).astype(np.float32), k=5, workers=-1); ww = 1/np.maximum(d, 1e-5)**2; ww /= ww.sum(1, keepdims=True); val = lambda x: np.einsum('nk...,nk->n...', x[q], ww); c = val(tx); res['col'][ix] = c[:, :3]; res['rou'][ix, 0] = c[:, 4]; res['met'][ix, 0] = c[:, 5]
        if p.pics: pc, pw = p.project(Ps[ix], nq, j); res['col'][ix] = np.clip(res['col'][ix]*p.vgain, 0, 1); pk = (pw/(pw+.06))[:, None]*p.believe; res['col'][ix] = res['col'][ix]*(1-pk)+np.clip(pc, 0, 1)*pk; res['lit'][ix] = pk
        if p.face is not None:          # which places of the head take the picture as it is: a function of where they are and which way they look, 0 to 1
            fw = np.asarray(p.face(Pt[ix], Nt[ix]), np.float32); k = np.nonzero(fw > .004)[0]; fc, fs = p.straight(Ps[ix[k]], getattr(p, 'mirror', None)); fw = (fw[k]*fs)[:, None]; res['col'][ix[k]] = res['col'][ix[k]]*(1-fw)+fc*fw; res['lit'][ix[k]] = res['lit'][ix[k]]*(1-fw)+.92*fw; say(p.name, 'drawing laid straight on', len(k), 'texels')
        for nm in ('ao', 'occ', 'ridge'): res[nm][ix, 0] = val(mix(getattr(p, nm), p, f, b))
        res['N'][ix] = unit(val(mix(p.N, p, f, b)))
        if p.glow is not None: res['glow'][ix, 0] = val(mix(p.glow, p, f, b))
        if p.tint is not None: tt = val(mix(p.tint, p, f, b)); res['col'][ix] = res['col'][ix]*(1-tt[:, 3:])+tt[:, :3]*tt[:, 3:]
        if getattr(p, 'seam', None) is not None: sm = val(mix(p.seam, p, f, b))[:, None]*.85; res['col'][ix] = res['col'][ix]*(1-sm)+val(mix(p.seamcol, p, f, b))*sm
        res['sp'][ix, 0] = p.spec
    h = np.clip(Pt[:, 1:2]/s.H, 0, 1.2); tn = dict(gain=1.10, sat=1.08, lift=.018, shade=.74, edge=.13, feet=.20, top=.22, gamma=.95); tn.update(tone or {}); warm, cool = np.float32([1.05, 1., .93]), np.float32([.56, .52, .74])
    def dress(k, c, m, ro, lit):
        """colour and shine of the texels k out of a plain colour, metal and roughness: the light, the shade and the worn edges of their place are painted in"""
        ao, oc, rd, up = res['ao'][k], res['occ'][k], res['ridge'][k], .5+.5*res['N'][k][:, 1:2]; c = np.clip(c, 0, 1)**tn['gamma']*tn['gain']+tn['lift']; sh = np.clip(.42*ao+.58*oc, 0, 1)**.85; d = 1-tn['shade']*(1-.45*lit)*(1-sh); c = c*(cool*(1-d)+d)          # shade turns violet, never grey
        c = c*(1-tn['top']*.55+tn['top']*up)*(1+(warm-1)*up*.8); c = c*(1-tn['feet']*step(h[k], .55, 0.)); e = np.clip(rd, 0, 1); cr = np.clip(-rd, 0, 1); c = c*(1-cr*.42)*(1+e*(1-m)*tn['edge'])+e*(1-m)*.010; c = c+e*m*tn['edge']*2.2*(np.maximum(c, c.max(1, keepdims=True)*np.float32([1., .80, .42]))*1.12+.03-c)
        g = (c@np.array([.3, .59, .11], np.float32))[:, None]; c = np.clip(g+(c-g)*tn['sat'], 0, 1); c = c*(1-.14*m); return c*(1-.30*step(c.max(1, keepdims=True), .50, 1.)), np.clip(.05+.31*m+.18*(1-ro)*(1-m), 0, .485)*res['sp'][k]*(.55+.45*sh)
    c, sp = dress(slice(None), res['col'], res['met'], res['rou'], res['lit']); gl = np.clip(res['glow'], 0, 1)
    if light:
        def paint(k, a, met=0., rou=.6, w=1.):
            """own paint on the texels k (one plain colour for all or one for each), w: how much of it covers what was there. It goes into the array the hook was given: keep that one, change it only in place"""
            k = np.asarray(k); k = np.nonzero(k)[0] if k.dtype == bool else k; col = lambda x: np.broadcast_to(np.asarray(x, np.float32).reshape(-1, 1), (len(k), 1)); w = col(w); a, g = dress(k, np.broadcast_to(np.asarray(a, np.float32), (len(k), 3)), col(met), col(rou), 0.); c[k] = c[k]*(1-w)+a*w; sp[k] = sp[k]*(1-w)+g*w
        c = light(c, dict(res, P=Pt, S=Ps, part=part, h=h, gl=gl, shine=sp, paint=paint))          # gl (light of its own) and shine may be changed in place
    a = np.where(gl > .04, .5+.5*gl, np.clip(sp, 0, .495)); img = np.zeros((size, size, 4), np.float32); img[ys, xs, :3] = np.clip(c, 0, 1); img[ys, xs, 3] = a[:, 0]; hole = np.uint8(tri < 0); _, lab = cv2.distanceTransformWithLabels(hole, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); flat = np.zeros(lab.max()+1, int); zy, zx = np.nonzero(tri >= 0); flat[lab[zy, zx]] = zy*size+zx; img = img.reshape(-1, 4)[flat[lab.ravel()]].reshape(size, size, 4); soft = cv2.bilateralFilter(img[..., :3].astype(np.float32), 5, .05, 1.6); img[..., :3] = soft; say('baked', n, 'texels'); return np.uint8(np.clip(img*255+.5, 0, 255))
