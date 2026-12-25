"""pictures of plain triangles without the graphics card. show(V, F, out, col=None (n,3), views=[(yaw, pitch), ...], size) : V up = +Y, first view from +Z"""
import numpy as np
from PIL import Image
from shapes import *
def view(R, V, F, N, col, C, rad, yaw, pitch, S, bg=(.62, .63, .65), light=(-.5, .8, .55), ao=True, flat=False, gloss=None, emit=None, near=None, roll=0.):
    f = -A(np.sin(yaw)*np.cos(pitch), np.sin(pitch), np.cos(yaw)*np.cos(pitch)); r = unit(np.cross(f, A(0, 1, .0001))); u = np.cross(r, f)
    if roll: r, u = r*np.cos(roll)+u*np.sin(roll), u*np.cos(roll)-r*np.sin(roll)
    g = (np.arange(S)+.5)/S*2-1; X, Y = np.meshgrid(g, -g); o = (C-f*rad*4+(X[..., None]*r+Y[..., None]*u)*rad).reshape(-1, 3); d = np.broadcast_to(f, o.shape); p, t, b1, b2 = R.cast(o, d); ok = p >= 0; q = F[p.clip(0)]; B = np.stack([1-b1-b2, b1, b2], -1); P = o+d*np.where(ok, t, 0)[:, None]; n = unit((N[q]*B[..., None]).sum(1)) if not flat else unit(np.cross(V[q[:, 1]]-V[q[:, 0]], V[q[:, 2]]-V[q[:, 0]])); L = unit(A(*light)); H = 2*rad; i = np.nonzero(ok)[0]; sh = np.ones(len(o)); sh[i] = R.cast(P[i]+n[i]*H*.002, np.broadcast_to(L, (len(i), 3)))[0] < 0; oc = np.ones(len(o))
    if ao: oc[i] = openness(P[i], n[i], R, 24, H*.3, H*.002)
    lam = np.clip(n@L, 0, 1)*sh; amb = (.30+.16*n[:, 1])*(.25+.75*oc); c = (col[q]*B[..., None]).sum(1) if col is not None else np.full((len(o), 3), .42); a = c**2.2*(lam*1.55+amb*1.25)[:, None]
    if gloss is not None: gl = (gloss[q]*B).sum(1); h = unit(L-f); a = a+(np.clip(n@h, 0, 1)**40*sh*gl*.5)[:, None]
    if emit is not None: a = a+(emit[q]*B[..., None]).sum(1)
    a = np.where(ok[:, None], np.clip(a, 0, 1)**(1/2.2), A(*bg)); return a.reshape(S, S, 3)
def show(V, F, out, col=None, views=((0, .05), (.7, .15), (1.57, .05), (3.14, .05), (-1.57, .05), (0, 1.3)), size=420, N=None, rows=1, **k):
    N = normals(V, F) if N is None else N; R = Rays(V, F); lo, hi = V.min(0), V.max(0); C = k.pop('C', (lo+hi)/2); rad = k.pop('rad', np.linalg.norm(hi-lo)*.5); I = [view(R, V, F, N, col, C, rad, *w, size, **k) for w in views]; n = -(-len(I)//rows); I += [np.zeros_like(I[0])]*(n*rows-len(I)); im = np.concatenate([np.concatenate(I[j*n:(j+1)*n], 1) for j in range(rows)], 0); Image.fromarray(np.uint8(im*255)).save(out, quality=90); return im
