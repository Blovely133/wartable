"""One character: parts, extra swinging bones, weapon, and helpers to recolour the painted outfits."""
from bake import *
HAIR = UBC+'/Hairstyles/Rigged to Head Bone/glTF (Godot -Unreal)/'; BASE = UBC+'/Base Characters/Godot - UE/'; TX = C+'/outfits/Modular Character Outfits - Fantasy[Standard]/Textures/'; TB = UBC+'/Base Characters/Textures/'
class Hero:
    def __init__(s, name, female, fist=(1., .35)): s.name = name; s.src = Source(female, fist); s.J = s.src.J; s.female = female; s.parts = []; s.bones = []; s.chains = []; s.size = 1.; s.cache = {}; MATS.clear(); TEX.clear()
    def get(s, path):
        if path not in s.cache: s.cache[path] = s.src.load(path)
        return s.cache[path]
    def body(s): return next(v for k, v in s.get(BASE+f"Superhero_{'Female' if s.female else 'Male'}_FullBody.gltf").items() if 'Superhero' in k[1]).copy()
    def eyes(s): return next(v for k, v in s.get(BASE+f"Superhero_{'Female' if s.female else 'Male'}_FullBody.gltf").items() if k[1] == 'MI_Eyes').copy()
    def brows(s): return next(v for k, v in s.get(BASE+f"Superhero_{'Female' if s.female else 'Male'}_FullBody.gltf").items() if 'Hair' in k[1]).copy()
    def hair(s, n): return next(iter(s.get(HAIR+n+'.gltf').values())).copy()
    def outfit(s, kind, piece):
        sex = 'Female' if s.female else 'Male'; f = {k: v for k, v in s.get(OUT+f'/Modular Parts/{sex}_{kind}_{piece}.gltf').items()}; return {k: v.copy() for k, v in f.items()}
    def add(s, *ps, dens=1.):
        for p in ps:
            for q in (p if isinstance(p, (list, tuple)) else [p]):
                for r in both(q): r.dens = getattr(q, 'dens', 1.)*dens; r.W = r.W if any(r.W) else [{'pelvis': 1.} for _ in r.V]; s.parts.append(r)
        return ps[0]
    def bone(s, name, parent, pos): s.bones.append((name, parent, np.array(pos, float))); return name
    def chain(s, name, parent, pts, n, stiff=.5, drag=.12, grav=1., rad=.03, kind=0):
        """n swinging bones along a path; returns a weighting function"""
        P = catmull(pts, 60) if len(pts) > 2 else np.linspace(pts[0], pts[-1], 60); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); at = lambda t: np.array([np.interp(t*d[-1], d, P[:, k]) for k in range(3)]); nm = [f'{name}{i}' for i in range(n)]
        for i in range(n): s.bone(nm[i], parent if i == 0 else nm[i-1], at(i/n))
        s.chains.append(dict(bones=nm, end=at(1.), stiff=stiff, drag=drag, grav=grav, rad=rad, kind=kind)); T = d/d[-1]
        def w(v, t=None):
            if t is None: t = T[np.argmin(((P-v)**2).sum(1))]
            x = t*n-.5; i = int(np.floor(x)); f = float(smooth(x-i, .0, 1.))
            if i < 0: k = smooth(t*n, 0, .5); return {parent: float(1-k), nm[0]: float(k)} if k < 1 else {nm[0]: 1.}
            return {nm[i]: 1-f, nm[min(n-1, i+1)]: f} if i < n-1 else {nm[-1]: 1.}
        return w
    def near(s, part, src, k=1.):
        """copy skin weights from the closest points of another part"""
        from scipy.spatial import cKDTree
        T = cKDTree(src.V); d, i = T.query(part.V, k=4); W = []
        for a, b in zip(d, i):
            q = 1/(a+.004)**2; q /= q.sum(); w = {}
            for x, j in zip(q, b):
                for n, y in src.W[j].items(): w[n] = w.get(n, 0)+x*y
            W.append(w)
        part.W = W; return part
    def palm(s, side='r'):
        b = s.body(); k = [i for i, w in enumerate(b.W) if w.get('hand_'+side, 0) > .9 and abs(b.V[i][0]) > abs(s.J['hand_'+side][0])+.065]; return b.V[k].mean(0)
def reshape(H):
    """stretch the finished figure bone by bone: H.prop = {bone: (thickness, length to children)}"""
    pr = getattr(H, 'prop', None)
    if not pr: return
    names = BONES+[b[0] for b in H.bones]; par = {**PAR, **{b[0]: b[1] for b in H.bones}}; J = {**{b: H.J[b].astype(float) for b in BONES}, **{b[0]: b[2] for b in H.bones}}; J2 = {}; g = lambda b: pr.get(b, pr.get(b[:-2], (1., 1.))) if b in BONES else (1., 1.); S = {}
    for b in names:
        p = par[b]; S[b] = np.full(3, g(b)[0]) if b in BONES else S[p]; J2[b] = J[b].copy() if p is None else J2[p]+(J[b]-J[p])*(g(p)[1] if b in BONES else S[p])
    kL = (J2['pelvis'][1]-min(J2['ball_l'][1], J2['ball_r'][1]))/(J['pelvis'][1]-J['ball_l'][1]); root = lambda b: b if b in BONES else root(par[b])
    for b, _, _ in H.bones:          # skirts and robes keep pace with longer or shorter legs
        if root(b) == 'pelvis': S[b] = V3(S['pelvis'][0], kL, S['pelvis'][2]); J2[b] = J2['pelvis']+S[b]*(J[b]-J['pelvis'])
    low = min(J2[f'ball_{s}'][1]-J[f'ball_{s}'][1]*S[f'foot_{s}'][0] for s in 'lr'); up = V3(0, -low, 0)
    for p in H.parts:
        V = np.zeros_like(p.V)
        for i, (v, w) in enumerate(zip(p.V, p.W)): t = sum(w.values()); V[i] = sum(x/t*(J2[b]+S[b]*(v-J[b])) for b, x in w.items())+up
        p.V = V
    for b in BONES: H.J[b] = J2[b]+up
    H.bones = [(n, p, J2[n]+up) for n, p, _ in H.bones]
    for c in H.chains: q = par[c['bones'][0]]; b = c['bones'][-1]; c['end'] = J2[b]+up+S[b]*(c['end']-J[b])
    if 'meta' in H.__dict__:
        for k in ('grip', 'tip', 'grip2', 'tip2'):
            if k in H.meta: b = 'hand_'+('l' if H.meta.get('side') == 'l' and k in ('grip', 'tip') or k.endswith('2') else 'r'); H.meta[k] = (J2[b]+up+S[b]*(np.array(H.meta[k])-J[b])).tolist()
def blend(a, b, t):
    out = {k: v*(1-t) for k, v in a.items()}
    for k, v in b.items(): out[k] = out.get(k, 0)+v*t
    return {k: v for k, v in out.items() if v > .003}

# ---- recolouring the painted outfits: keep the brush work, swap the dyes
def dye(regions, metal=('#5a4320', '#d8a848', '#fff1c0'), mspec=.9, spec=.12):
    """regions: list of (mask(h, s, v, pos) -> bool, (dark, mid, light)); first match wins"""
    def f(rgb, P, N, orm):
        H = rgb2hsv(rgb); h, s, v = H[:, 0], H[:, 1], H[:, 2]; l = lum(rgb); out = rgb.copy(); left = np.ones(len(rgb), bool); sp = np.full(len(rgb), spec, np.float32)*(1.25-orm[:, 1])
        for m, r in regions:
            k = left & m(h, s, v, P)
            if k.any(): q = l[k]; lo, hi = np.percentile(q, [4, 97]); q = np.clip((q-lo)/max(hi-lo, .05), 0, 1.1); out[k] = ramp(q, (0, r[0]), (.5, r[1]), (1.05, r[2])); left &= ~k
        k = orm[:, 2] > .5
        if k.any() and metal: q = l[k]; lo, hi = np.percentile(q, [4, 97]); out[k] = ramp(np.clip((q-lo)/max(hi-lo, .05), 0, 1.1), (0, metal[0]), (.55, metal[1]), (1.05, metal[2])); sp[k] = mspec
        return out, sp, np.zeros(len(rgb), np.float32)
    return f
def skin_dye(sat=1., val=1., hue=0., tint=(1, 1, 1), extra=None, spec=.16):
    def f(rgb, P, N, orm):
        H = rgb2hsv(rgb); H[:, 0] = (H[:, 0]+hue) % 360; H[:, 1] = np.clip(H[:, 1]*sat, 0, 1); H[:, 2] = np.clip(H[:, 2]*val, 0, 1); c = hsv2rgb(H)*np.float32(tint); g = np.zeros(len(rgb), np.float32); sp = np.full(len(rgb), spec, np.float32)
        if extra: c, sp, g = extra(c, P, N, rgb, sp, g)
        return np.clip(c, 0, 1), sp, g
    return f
def hair_dye(root, tip=None, y0=1.5, y1=1.6, spec=.3):
    a, b = hexlin(root).astype(np.float32), hexlin(tip or root).astype(np.float32)
    def f(rgb, P, N, orm):
        l = lum(rgb); lo, hi = np.percentile(l, [3, 98]); l = np.clip((l-lo)/max(hi-lo, .05), 0, 1.1); t = (1-smooth(P[:, 1], y0, y1))[:, None].astype(np.float32) if tip else 0; return np.clip((a*(1-t)+b*t)*(.42+.72*l)[:, None], 0, 1), (spec*l).astype(np.float32), np.zeros(len(rgb), np.float32)
    return f

def ring_rig(H, name, angs, y0, y1, r0, r1, n=2, zc=-.02, sq=.84, **k):
    """swinging bones round the hips; returns a weighting function for any skirt or robe"""
    p = lambda a, t: V3((r0+(r1-r0)*t)*math.sin(math.radians(a)), y0+(y1-y0)*t, (r0+(r1-r0)*t)*math.cos(math.radians(a))*sq+zc); o = dict(stiff=.55, drag=.10, grav=.8, rad=.05, kind=1); o.update(k); CH = {a: H.chain(f'{name}{i}_', 'pelvis', [p(a, t) for t in (0, .33, .66, 1)], n, **o) for i, a in enumerate(angs)}
    def w(v):
        a = math.degrees(math.atan2(v[0], (v[2]-zc)/sq)); t = np.clip((y0-v[1])/(y0-y1), 0, 1.05); d = sorted((abs((a-b+180) % 360-180), b) for b in angs)[:2]; s = d[0][0]+d[1][0]; return blend(CH[d[0][1]](v, t), CH[d[1][1]](v, t), d[0][0]/max(s, 1e-3))
    return w
def robe(y0, y1, r0, r1, mt, back, a0=-180, a1=180, folds=11, amp=.018, zc=-.02, sq=.84, nu=41, nv=8, thick=.007, power=1.15, slit=0., hem=0.):
    def f(u, v): a = math.radians(a0+(a1-a0)*u); r = r0+(r1-r0)*v**power+amp*v*math.sin(folds*a+.7)+.006*math.sin(folds*2.3*a)*v; return V3(r*math.sin(a), y0+(y1-y0)*v+hem*math.sin(folds*a)*v**3-slit*0, r*math.cos(a)*sq+zc)
    p = sheet(lambda u, v: f(1-u, v), nu, nv, mt, thick, back); return p          # outside = mt
def cape(H, name, y0, L, w0, w1, z0, mt, back, chains=3, n=3, folds=5, parent='spine_03', drop=.16, nu=17, nv=12, neck=None, **k):
    pos = lambda u, v: V3((u-.5)*(w0+(w1-w0)*v**.8), y0-L*v-.03*(1-(2*u-1)**2)*(1-v)*0, z0-drop*v**.8-.035*(1-(2*u-1)**2)*(1-.3*v)+.022*v*math.sin(folds*math.pi*(2*u-1)+.6)+(.05 if neck is None else neck)*(2*u-1)**2*(1-v)**2); o = dict(stiff=.32, drag=.10, grav=1., rad=.04, kind=1); o.update(k); us = [(i+.5)/chains for i in range(chains)]; C_ = [H.chain(f'{name}{i}_', parent, [pos(u, v) for v in np.linspace(0, 1, 5)], n, **o) for i, u in enumerate(us)]; p = sheet(lambda u, v: pos(u, v), nu, nv, mt, .008, back)
    for q in both(p):
        W = []
        for v in q.V:
            t = np.clip((y0-v[1])/L, 0, 1); x = np.clip(v[0]/max(w0+(w1-w0)*t**.8, .01)+.5, 0, 1)*chains-.5; i = int(np.clip(math.floor(x), 0, max(0, chains-2))); W.append(blend(C_[i](v, t), C_[min(i+1, chains-1)](v, t), float(np.clip(x-i, 0, 1))))
        q.W = W
    return p
def band(y0, y1, r0, r1, mt, zc=-.02, sq=.84, n=22, t=.012): return lathe([(r0, y0), (r0+t, y0+.006), (r1+t, y1-.006), (r1, y1)], n, mt).scale((1, 1, sq)).move(0, 0, zc)
def limb(H, a, b, t0, t1, r0, r1, mt, n=12, m=3, up=(0, 1, 0), t=0., **k):
    """a sleeve, bracer or greave between two joints"""
    A, B = H.J[a].astype(float), H.J[b].astype(float); return tube([A+(B-A)*(t0+(t1-t0)*q) for q in np.linspace(0, 1, m)], [r0, r1] if m == 2 else np.linspace(r0, r1, m), n, up, m, mt, **k).on(a)
def horn(P, r, mt, n=7, m=10, **k): return tube(P, [r, r*.82, r*.5, .002], n, (0, .3, 1), m, mt, **k)
SW = lambda p: [setattr(q, 'swing', 1) for q in both(p)] and p
def head_part(H, y=1.425, x=.105):
    b = H.body(); N = b.normals(); b.V = b.V-N*(.013*(1-smooth(b.V[:, 1], 1.462, 1.502)))[:, None]; return b.where(lambda c: c[1] > y and abs(c[0]) < x)        # tucked under collars
