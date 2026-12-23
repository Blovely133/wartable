"""Shared humanoid rig. Every bone rotation is stored as a turn away from the T-pose in model space,
so one clip drives any body whatever its proportions. Model space: +Y up, +Z forward, +X = the character's left."""
import paths as _P
import sys, numpy as np
sys.path.insert(0, _P.CC0)
from glb import G
C = _P.CC0; UBC = C + '/ubc/Universal Base Characters[Standard]'; OUT = C + '/outfits/Modular Character Outfits - Fantasy[Standard]/Exports/glTF (Godot-Unreal)'
BONES = ['pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'Head'] + [f'{b}_{s}' for s in 'lr' for b in ('clavicle', 'upperarm', 'lowerarm', 'hand')] + [f'{b}_{s}' for s in 'lr' for b in ('thigh', 'calf', 'foot', 'ball')]
PAR = {'pelvis': None, 'spine_01': 'pelvis', 'spine_02': 'spine_01', 'spine_03': 'spine_02', 'neck_01': 'spine_03', 'Head': 'neck_01'}
for s in 'lr': PAR.update({f'clavicle_{s}': 'spine_03', f'upperarm_{s}': f'clavicle_{s}', f'lowerarm_{s}': f'upperarm_{s}', f'hand_{s}': f'lowerarm_{s}', f'thigh_{s}': 'pelvis', f'calf_{s}': f'thigh_{s}', f'foot_{s}': f'calf_{s}', f'ball_{s}': f'foot_{s}'})
IDX = {b: i for i, b in enumerate(BONES)}; PARI = np.array([-1 if PAR[b] is None else IDX[PAR[b]] for b in BONES]); NB = len(BONES)

def qmul(a, b):
    ax, ay, az, aw = np.moveaxis(a, -1, 0); bx, by, bz, bw = np.moveaxis(b, -1, 0)
    return np.stack([aw*bx+ax*bw+ay*bz-az*by, aw*by-ax*bz+ay*bw+az*bx, aw*bz+ax*by-ay*bx+az*bw, aw*bw-ax*bx-ay*by-az*bz], -1)
def qinv(a): return a * np.array([-1, -1, -1, 1.])
def qrot(q, v): t = 2*np.cross(q[..., :3], v); return v + q[..., 3:]*t + np.cross(q[..., :3], t)
def qnorm(q): return q/np.linalg.norm(q, axis=-1, keepdims=True)
def q2m(q):
    x, y, z, w = np.moveaxis(np.asarray(q, float), -1, 0)
    return np.stack([np.stack([1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], -1), np.stack([2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], -1), np.stack([2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)], -1)], -2)
def aa(axis, deg): a = np.asarray(axis, float); a = a/np.linalg.norm(a); h = np.radians(deg)/2; return np.append(a*np.sin(h), np.cos(h))
def between(a, b):
    a = np.asarray(a, float)/np.linalg.norm(a); b = np.asarray(b, float)/np.linalg.norm(b); c = np.cross(a, b); d = a@b
    if d < -.9999: return aa(np.cross(a, [0, 1, .01]), 180)
    return qnorm(np.append(c, 1+d))
def slerp(a, b, t):
    d = (a*b).sum(-1, keepdims=True); b = np.where(d < 0, -b, b); d = np.abs(d).clip(0, 1); o = np.arccos(d); s = np.sin(o); t = np.asarray(t, float)
    if t.ndim: t = t[..., None]
    lo = s < 1e-4; s = np.where(lo, 1, s); return qnorm(np.where(lo, a+(b-a)*t, np.sin((1-t)*o)/s*a+np.sin(t*o)/s*b))

class Rig:
    """Joint positions of one skeleton file, and its nodes for reading clips."""
    def __init__(s, path):
        g = s.g = G(path); N = g.j['nodes']; s.par = {c: i for i, n in enumerate(N) for c in n.get('children', [])}; s.name = [n.get('name') for n in N]; s.N = N
        sk = g.j['skins'][0]; s.joints = [s.name[j] for j in sk['joints']]; ib = g.acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); s.bind = {n: np.linalg.inv(ib[k]) for k, n in enumerate(s.joints)}; s.J = {n: s.bind[n][:3, 3] for n in s.joints}
        s.id = {n: i for i, n in enumerate(s.name)}
    def rest_world(s):
        W = {}
        def w(i):
            if i in W: return W[i]
            n = s.N[i]; q = np.array(n.get('rotation', [0, 0, 0, 1.])); W[i] = qmul(w(s.par[i]), q) if i in s.par else q; return W[i]
        return {n: w(i) for i, n in enumerate(s.name)}
    def clips(s, fps=30):
        """name -> (local turns [frames, bones, 4], hip offset [frames, 3])"""
        R0 = s.rest_world(); out = {}; g = s.g; order = [s.name[j] for j in g.j['skins'][0]['joints']]
        for a in g.j['animations']:
            tr = {}; T = 0
            for c in a['channels']:
                sm = a['samplers'][c['sampler']]; t = g.acc(sm['input'])[:, 0]; v = g.acc(sm['output']); step = sm.get('interpolation', 'LINEAR')
                if step == 'CUBICSPLINE': v = v.reshape(len(t), 3, -1)[:, 1]
                tr[(s.name[c['target']['node']], c['target']['path'])] = (t, v); T = max(T, t[-1])
            n = max(2, int(round(T*fps))+1); ts = np.linspace(0, T, n); WQ = {}; WP = {}
            def samp(b, p, d):
                if (b, p) not in tr: return np.repeat(np.asarray(d, float)[None], n, 0)
                t, v = tr[(b, p)]; i = np.clip(np.searchsorted(t, ts, 'right')-1, 0, max(0, len(t)-2)); j = np.minimum(i+1, len(t)-1); f = np.clip((ts-t[i])/np.maximum(t[j]-t[i], 1e-6), 0, 1)
                return slerp(v[i].astype(float), v[j].astype(float), f) if p == 'rotation' else v[i]+(v[j]-v[i])*f[:, None]
            def world(i):
                b = s.name[i]
                if b in WQ: return WQ[b], WP[b]
                nd = s.N[i]; q = samp(b, 'rotation', nd.get('rotation', [0, 0, 0, 1])); p = samp(b, 'translation', nd.get('translation', [0, 0, 0]))
                if i in s.par: pq, pp = world(s.par[i]); q = qmul(pq, q); p = pp+qrot(pq, p)
                WQ[b], WP[b] = q, p; return q, p
            D = np.zeros((n, NB, 4))
            for b in BONES: q, _ = world(s.id[b]); D[:, IDX[b]] = qnorm(qmul(q, qinv(R0[b])))
            L = D.copy()
            for i in range(NB):
                if PARI[i] >= 0: L[:, i] = qmul(qinv(D[:, PARI[i]]), D[:, i])
            for i in range(NB):
                for k in range(1, n):
                    if (L[k, i]*L[k-1, i]).sum() < 0: L[k, i] *= -1
            hip = WP['pelvis']-s.J['pelvis']; root = WP['root'] if 'root' in WP else world(s.id['root'])[1]
            out[a['name']] = (qnorm(L), hip-np.array([1, 0, 1])*(root-root[:1]))
        return out
def fk(L, hip, J):
    """local turns [.., NB, 4] -> model-space turns and joint positions for joints J [NB,3]"""
    D = np.zeros_like(L); P = np.zeros(L.shape[:-1]+(3,))
    for i in range(NB):
        p = PARI[i]
        if p < 0: D[..., i, :] = L[..., i, :]; P[..., i, :] = J[i]+hip
        else: D[..., i, :] = qmul(D[..., p, :], L[..., i, :]); P[..., i, :] = P[..., p, :]+qrot(D[..., p, :], np.broadcast_to(J[i]-J[p], P[..., p, :].shape))
    return D, P
def joints(rig): return np.array([rig.J[b] for b in BONES])
