"""Shapes made by calculation for the skeleton mage: the neck of thick vertebrae that runs up into the open underside of his skull, and what all calculated bones need: soft unions of simple solids, their surface, old bone as paint.
Metres, in the T-pose. python bones_shapes.py picture.jpg shows the neck"""
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from skimage.measure import marching_cubes
from bones_cloth import A, unit, step, noise, hash_, smooth, mix
def melt(a, b, k): h = np.clip(.5+.5*(a-b)/k, 0, 1); return a*(1-h)+b*h-k*h*(1-h)
def carve(d, hole, k): return -melt(-d, hole, k)
def blob(P, c, r): q = (P-A(*c))/A(*r); return (np.linalg.norm(q, axis=1)-1)*min(r)
def rod(P, a, b, ra, rb): a, b = A(*a), A(*b); q = P-a; e = b-a; t = np.clip(q@e/(e@e), 0, 1); return np.linalg.norm(q-t[:, None]*e, axis=1)-(ra+(rb-ra)*t)
def line(P, pts, flat=(1, 1, 1)):
    """a rod through (x, y, z, radius); flat above 1 makes it thinner along that axis"""
    f = A(*flat); d = np.full(len(P), 9.); Q = P*f
    for a, b in zip(pts[:-1], pts[1:]): d = np.minimum(d, rod(Q, A(*a[:3])*f, A(*b[:3])*f, a[3], b[3]))
    return d
def slab(P, c, h, r): e = np.abs(P-A(*c))-A(*h)+r; return np.linalg.norm(np.maximum(e, 0), axis=1)+np.minimum(e.max(1), 0)-r
def surface(f, lo, hi, cell, block=8, band=.004, crew=10):
    """the surface f = 0 as triangles. f gives distances (never too large ones); only blocks near the surface are worked out"""
    lo = np.array(lo, float); n = np.ceil((np.array(hi)-lo)/cell/block).astype(int); g = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), -1).reshape(-1, 3); w = block*cell; o = np.stack(np.meshgrid(*[np.arange(block)]*3, indexing='ij'), -1).reshape(-1, 3)
    with ThreadPoolExecutor(crew) as ex:
        d = np.concatenate(list(ex.map(lambda q: f(lo+(q+.5)*w), np.array_split(g, max(1, len(g)//6000))))); vol = np.repeat(np.repeat(np.repeat(np.sign(d).reshape(n), block, 0), block, 1), block, 2).astype(np.float32); near = g[np.abs(d) < w*.5*3**.5+band]
        def fill(q): i = (q[:, None]*block+o[None]).reshape(-1, 3); vol[i[:, 0], i[:, 1], i[:, 2]] = f(lo+i*cell)
        list(ex.map(fill, np.array_split(near, max(1, len(near)//60))))
    V, T, _, _ = marching_cubes(vol, 0., spacing=(cell,)*3); V = V.astype(float)+lo; T = T.astype(np.int64); return V, T if np.einsum('ij,ij->', V[T[:, 0]], np.cross(V[T[:, 1]], V[T[:, 2]])) > 0 else T[:, ::-1]
def normals(V, F): a = V[F]; n = np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0]); return unit(np.stack([sum(np.bincount(F[:, c], n[:, i], len(V)) for c in range(3)) for i in range(3)], 1))
# ---- old bone: dry ivory, brown in the hollows and towards the joints, grey dust on top
IVORY, STAIN, DEEP, PALE = A(.690, .615, .445), A(.430, .325, .190), A(.130, .095, .062), A(.840, .785, .630)
def bone(P, joint, seed=0, grain=(210, 40, 210)):
    """joint: 0 on a smooth face to 1 where old bone is brown and full of pores"""
    n1, n2, n3 = noise(P, 24, seed+1), noise(P, 75, seed+2), noise(P, grain, seed+3); c = IVORY+(PALE-IVORY)*(.55*np.clip(n1, 0, 1)+.22*np.clip(n3, 0, 1))[:, None]*(1-.6*joint)[:, None]; k = np.clip(.55*joint+.30*np.clip(-n1, 0, 1)+.20*np.clip(-n3, 0, 1)*(1-joint)+.12*n2, 0, 1); c = mix(c, STAIN, k); return np.clip(mix(c, DEEP, np.clip(noise(P, 330, seed+4)-.42, 0, 1)*1.2*joint), 0, 1)
# ==== the neck
class Neck:
    """seven vertebrae on a curve from low (between the shoulders) to high (inside the skull). low, high: places; bow: how far the middle stands forward"""
    def __init__(s, low, high, bow=.012, n=7, wide=(.0345, .0290), deep=.0245, gap=.0085):
        t = np.linspace(0, 1, n); a, b = A(*low), A(*high); s.C = a+(b-a)*t[:, None]+A(0, 0, bow)*np.sin(np.pi*t)[:, None]; s.up = unit(np.gradient(s.C, axis=0)); s.ahead = unit(np.cross(A(1., 0, 0), s.up)); s.n, s.t, s.wide, s.deep = n, t, wide, deep; s.h = np.linalg.norm(b-a)/(n-1)-gap; s.low, s.high = a, b
    def one(s, P, i):
        """distance to vertebra i, and to the dark disc above it"""
        q = P-s.C[i]; x, y, z = np.abs(q[:, 0]), q@s.up[i], q@s.ahead[i]; Q = np.stack([x, y, z], 1); k = s.t[i]; w = s.wide[0]+(s.wide[1]-s.wide[0])*k; h = s.h/2; u = np.clip(np.abs(y)/h, 0, 1); e = .80+.20*u**1.7+.035*step(u, .72, .92)          # its waist, and the worn lips above and below
        r = np.sqrt((x/(w*e))**2+(z/(s.deep*e))**2); keel = .0034*np.exp(-(x/.0065)**2)*(z > 0)-.0030*np.exp(-((x-w*.46)/.0085)**2-(y/(h*.62))**2)*(z > 0); d = np.maximum((r-1)*s.deep*e-keel, np.abs(y-.0025*z/s.deep)-h+.0010); d = melt(d, rod(Q, (w*.55, h*.45, -s.deep*.75), (w*1.02, h*.30, -s.deep*1.05), .0115, .0125), .006); d = melt(d, rod(Q, (w*.90, h*.62, -s.deep*1.12), (w*.90, -h*.75, -s.deep*1.30), .0118, .0112), .007)          # the pillars at its sides
        d = melt(d, line(Q, [(w*.70, .001, -s.deep*.30, .0088), (w*1.18, -.001, -s.deep*.20, .0076), (w*1.44, -.0055, -s.deep*.12, .0100)], (1, .95, 1)), .006); d = melt(d, rod(Q, (0, .002, -s.deep*1.3), (.0045, -.013, -s.deep*(2.75-.5*k)), .0108, .0082), .010)          # short wings, and the thorn behind with its split end
        disc = np.maximum((np.sqrt((x/(w*.82))**2+(z/(s.deep*.78))**2)-1)*s.deep*.78, np.abs(y-h-.004)-.0068); return d+.0012*noise(P, 90, 31+i)+.0006*noise(P, 260, 51+i), disc
    def field(s, P, which=None):
        d = np.full(len(P), 9.); g = d.copy()
        for i in which or range(s.n): a, b = s.one(P, i); d = np.minimum(d, a); g = np.minimum(g, b)
        return d, g
    def pieces(s, groups, cell=.0022):
        """cut between the groups: each of them a closed body for itself, so that they can bend against each other and fly apart. The last number says which group a point belongs to"""
        o, n, M = [], 0, [s.make(cell, g) for g in groups]
        for i, m in enumerate(M): o.append((m[0], m[1]+n, m[2], m[3], np.full(len(m[0]), i))); n += len(m[0])
        return [np.concatenate(q) for q in zip(*o)]
    def make(s, cell=.0022, which=None):
        q = s.C if which is None else s.C[list(which)]; lo = q.min(0)-A(.075, .045, .105); hi = q.max(0)+A(.075, .045, .060); V, F = surface(lambda P: np.minimum(*s.field(P, which)), lo, hi, cell); a, b = s.field(V, which); disc = step(a-b, -.0005, .0012); near = np.argmin(np.stack([np.linalg.norm(V-c, axis=1) for c in s.C], 1), 1); y = np.einsum('ij,ij->i', V-s.C[near], s.up[near])/(s.h/2); z = np.einsum('ij,ij->i', V-s.C[near], s.ahead[near]); u = np.abs(y); c = bone(V, np.clip(.62*(1-u**1.5)+.30*step(z, 0, -.03)+.30*noise(V, 70, 66), 0, 1), 60)*A(1.11, 1.135, 1.095); c = mix(c, PALE*A(1.00, 1.015, 1.00), step(u, .66, .90)*.55*np.clip(.6+.6*noise(V, 90, 67), 0, 1)); c = mix(c, DEEP*1.6, step(u, .985, 1.06)*.75); c = mix(c, A(.062, .046, .038), disc); k = np.einsum('ij,j->i', V-s.low, unit(s.high-s.low))/np.linalg.norm(s.high-s.low); c = c*np.interp(k, [.05, .35, .70, .95], [.94, .84, .70, .60])[:, None]; return V, F, np.clip(c, 0, 1), .58+.2*disc, disc          # in the shadow of skull and collar, or from afar neck and skull are one long shape
    def share(s, V):
        """0 at the lowest vertebra to 1 at the topmost: one number for each whole vertebra, for bones do not bend; only the discs lie between two"""
        d = np.stack([np.einsum('ij,j->i', V-c, u) for c, u in zip(s.C, s.up)], 1); i = np.argmin(np.stack([np.linalg.norm(V-c, axis=1) for c in s.C], 1), 1); y = d[np.arange(len(V)), i]; f = step(np.abs(y), s.h/2-.001, s.h/2+.006)*.5*np.sign(y); return np.clip((i+f)/(s.n-1), 0, 1)
if __name__ == '__main__':
    import sys, os, time; sys.path.insert(0, os.environ.get('SEE', '.')); from see2 import show; t = time.time(); V, F, c, r, _ = Neck((0, 1.752, -.050), (0, 1.975, -.040)).make(); print(len(V), len(F), round(time.time()-t, 1), 's'); show(V, F, sys.argv[1], col=c, views=((0, 0), (.7, .1), (1.57, 0), (3.14, 0)), size=520)
