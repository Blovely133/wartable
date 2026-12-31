"""one clean closed skin round the generated body, without its leaves, fringes and double layers: filled in little cubes (T-pose), closed, opened, smoothed. Writes r/shell.npz: points in both poses, weights"""
from base import *; import time; from scipy import ndimage as ni; from skimage.measure import marching_cubes; t0 = time.time(); d = np.load('r/light.npz'); T, W, F, R, green, S = (d[k].astype(float) if d[k].dtype != np.int32 else d[k] for k in ('T', 'W', 'F', 'R', 'green', 'S')); CELL = .024
def occupancy(V, F, lo, n, cell):
    """how much of every cube is inside (counted along z, layers may lie in each other)"""
    a_ = V[F]; F = F[np.linalg.norm(np.cross(a_[:, 1]-a_[:, 0], a_[:, 2]-a_[:, 0]), axis=1) > 1e-12]; sc = rs.EmbreeScene(); TriangleMesh(sc, V[F].astype(np.float32)); nx, ny, nz = n; hi = lo+np.array(n)*cell; X, Y = np.meshgrid(lo[0]+(np.arange(nx)+.5)*cell, lo[1]+(np.arange(ny)+.5)*cell, indexing='ij'); fn = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]])[:, 2]
    def one(sg):
        at = np.zeros((nx*ny, nz+1), np.float32); ids = np.arange(nx*ny); w = np.zeros(nx*ny, int); o = np.stack([X.ravel(), Y.ravel(), np.full(nx*ny, lo[2]-.1 if sg > 0 else hi[2]+.1)], 1).astype(np.float32); dr = np.tile(np.array([[0, 0, sg]], np.float32), (len(o), 1))
        def mark(r, zz, s): q = np.clip((zz-lo[2])/cell, 0, nz-1e-3); k = q.astype(int); f = q-k; np.add.at(at, (r, k), s*(1-f)); np.add.at(at, (r, k+1), s*f)
        for it in range(900):
            q = sc.run(o[ids], dr[ids], output=1); p = np.array(q['primID']); hit = p >= 0; tt = np.array(q['tfar'])[hit]; ids = ids[hit]
            if not len(ids): break
            zz = o[ids, 2]+sg*tt; s = np.where(fn[p[hit]]*sg < 0, 1, -1); old = w[ids]; new = old+s; en = (old <= 0) & (new > 0); ex = (old > 0) & (new <= 0); mark(ids[en], zz[en], 1.*sg); mark(ids[ex], zz[ex], -1.*sg); w[ids] = new; o[ids, 2] = zz+sg*6e-6
        return np.cumsum(at, 1)[:, :nz], w != 0
    fa, oa = one(1); fb, ob = one(-1); fa[oa] = fb[oa]; bo = (oa & ob).reshape(nx, ny); f = np.clip(fa, 0, 1).reshape(nx, ny, nz)
    if bo.any(): _, ix = ni.distance_transform_edt(bo, return_indices=True); a, b = np.nonzero(bo); f[a, b] = f[ix[0][a, b], ix[1][a, b]]
    return f
def surface(g, lo, cell, level=.5):
    g = np.pad(g, 1).astype(np.float32); v, f, _, _ = marching_cubes(g, level, allow_degenerate=False); v = lo+(v-1+.5)*cell; f = f[:, ::-1] if np.einsum('ij,ij->i', v[f[:, 0]], np.cross(v[f[:, 1]], v[f[:, 2]])).sum() < 0 else f; return v, f.astype(np.int32)
def biggest(v, f):
    from scipy import sparse; from scipy.sparse.csgraph import connected_components; e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]]]); _, lab = connected_components(sparse.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(v),)*2), directed=False); keep = lab == np.bincount(lab).argmax(); m = np.full(len(v), -1); m[keep] = np.arange(keep.sum()); f = m[f]; return v[keep], f[(f >= 0).all(1)].astype(np.int32)
if __name__ == '__main__':
    lo = T.min(0)-.25; n = np.ceil((T.max(0)+.25-lo)/CELL).astype(int); f = occupancy(T, F, lo, n, CELL); print('cubes', n, 'filled', round(float(f.sum()*CELL**3), 2), 'm3', round(time.time()-t0, 1))
    b = f > .5; ball = lambda r: (lambda q: (q[0]**2+q[1]**2+q[2]**2) <= r*r+.3)(np.mgrid[-r:r+1, -r:r+1, -r:r+1]); b = ni.binary_closing(np.pad(b, 6), ball(4))[6:-6, 6:-6, 6:-6]; b = ni.binary_fill_holes(b); o = ni.binary_opening(b, ball(4)); lab, k = ni.label(o); o = lab == np.bincount(lab.ravel())[1:].argmax()+1; 
    P = np.pad(o, 14); c_ = ni.distance_transform_edt(P) if False else None; far = ni.distance_transform_edt(~P); big = far <= 10.5; big = ni.distance_transform_edt(big) > 10.5; big = (big | P)[14:-14, 14:-14, 14:-14]; cx, cy, cz = [lo[i]+(np.arange(n[i])+.5)*CELL for i in range(3)]; reg_ = (np.abs(cx)[:, None, None] < 1.25) & (cy[None, :, None] > 2.62+.55*np.clip(cz[None, None, :]-.25, 0, 1)) & (cz[None, None, :] < .72); o = o | (big & reg_)          # the pits in front of the hump, above the head, are filled
    g = ni.gaussian_filter(o.astype(np.float32), 1.7); V, FF = biggest(*surface(g, lo, CELL)); print('skin', len(V), len(FF), round(time.time()-t0, 1))
    N0 = normals(T, F); NV = normals(V, FF); t = cKDTree(np.concatenate([T, N0*.12], 1)); dd, j = t.query(np.concatenate([V, NV*.12], 1), k=12); w = 1/np.maximum(dd, .02)**2; w /= w.sum(1, keepdims=True); WW = np.einsum('nk,nkb->nb', w, W[j]); A = near(FF, len(V)); hold = np.einsum('nk,nk->n', w, d['hold'][j].astype(float)); gr = (w*green[j]).sum(1)
    # rump and legs: the rump belongs to the hips and not to the thighs (or it hangs down between staggered legs like a cloth)
    x, y, z = V.T; ax = np.abs(x); low = WW[:, :4].sum(1)+WW[:, 14:22].sum(1); bk = step(z, -.30, -.70); L = step(y, 1.12, .60)*(1-.92*bk*step(y, .42, .70))*step(ax, .0, .26); L = np.where(y < .40, step(ax, -.02, .10), L); k = step(y, .80, .40); ft = step(y, .34, .24); l = step(x, -.06, .06); tr = WW[:, :4].copy(); q = tr.sum(1, keepdims=True); tr = np.where(q > .05, tr/np.maximum(q, 1e-6), [[1., 0, 0, 0]])
    WW[:, :4] = tr*(low*(1-L))[:, None]
    for c, s_ in ((14, l), (18, 1-l)): WW[:, c] = low*L*s_*(1-k); WW[:, c+1] = low*L*s_*k*(1-ft); WW[:, c+2] = low*L*s_*k*ft; WW[:, c+3] = 0
    X = WW.astype(np.float32)
    for r in range(10): X = even(X, A, 3)*(1-hold[:, None]).astype(np.float32)+WW.astype(np.float32)*hold[:, None].astype(np.float32)
    WW = X.astype(float); WW /= WW.sum(1, keepdims=True); R2 = skin(V, WW, MR)
    # hindquarters as they should be: a round rump, thighs, short thick shins
    def ell(P, c, r): q = (P-c)/r; n_ = np.linalg.norm(q, axis=1); return (n_-1)*n_/np.maximum(np.linalg.norm(q/np.array(r), axis=1), 1e-6)
    def cap(P, a, b, r0, r1): a, b = np.array(a), np.array(b); t_ = np.clip(((P-a)@(b-a))/((b-a)@(b-a)), 0, 1); return np.linalg.norm(P-a-t_[:, None]*(b-a), axis=1)-(r0+(r1-r0)*t_)
    def smin(a, b, k): h = np.clip(.5+.5*(b-a)/k, 0, 1); return b*(1-h)+a*h-k*h*(1-h)
    def hind(P): d_ = smin(ell(P, [.46, 1.00, -1.52], [.40, .66, .58]), cap(P, [.52, .62, -1.38], [.57, .16, -1.44], .30, .27), .14); e_ = smin(ell(P, [-.46, 1.00, -1.62], [.40, .66, .58]), cap(P, [-.53, .62, -1.56], [-.60, .16, -1.74], .30, .27), .14); return smin(d_, e_, .10)
    legw = WW[:, 14:22].sum(1); both = step(legw, .45, .80); out = step(R2[:, 2], -.70, -1.0)*step(WW[:, 6:14].sum(1), .3, .1); s_ = np.clip(1-hold, 0, 1)[:, None].astype(np.float32); s_[legw > .3] = 1; Y = R2.astype(np.float32)
    for r in range(36):          # where a thigh is thicker than the skin it pushes the skin out; the shins are given their shape both ways
        P_ = Y.astype(float); h_ = hind(P_); gd = np.stack([hind(P_+e_)-h_ for e_ in np.eye(3)*.004], 1); gd = unit(gd); mv = -np.clip(h_, -.30, .0)*out-np.clip(h_, 0, .4)*both; Y = Y+(np.clip(mv, -.05, .05)[:, None]*gd).astype(np.float32); q_ = np.maximum(both, out*(h_ < .06))[:, None].astype(np.float32); Y = Y+q_*.5*(A@Y-Y)
    for r in range(45): Y = Y+s_*.52*(A@Y-Y); Y = Y-s_*.545*(A@Y-Y)
    Y = Y.astype(float); tw = step(WW[:, :4].sum(1)+.35*WW[:, 4], .25, .7); floor = lambda y_, b, k: b+k*np.logaddexp(0, (y_-b)/k); lift = tw*step(Y[:, 2], .25, -.05); Y[:, 1] += lift*(floor(Y[:, 1], .47, .07)-Y[:, 1]); lw = step(WW[:, 14:22].sum(1), .4, .8); Y[:, 1] += lw*(np.maximum(floor(Y[:, 1], .20, .02), .20)-Y[:, 1]); Y = Y.astype(np.float32)          # the belly stays .45 m above the ground, the shins end inside the hooves
    for r in range(12): Y = Y+(tw*(Y[:, 1] < .9))[:, None].astype(np.float32)*.5*(A@Y-Y)
    print('box', Y.min(0).round(2), Y.max(0).round(2)); T2, det = back_to_T(Y.astype(float), WW); print('shrink there', np.percentile(det, [0, 1, 50, 99]).round(2)); np.savez('r/shell.npz', V0=V.astype(np.float32), R=Y, T=T2.astype(np.float32), F=FF, W=WW.astype(np.float32), hold=hold.astype(np.float32), green=gr.astype(np.float32), j=j[:, 0].astype(np.int32)); m = Mesh(Y, FF); turn(m, 'look/shell.jpg', 'clay', 1.2); print(round(time.time()-t0, 1))
