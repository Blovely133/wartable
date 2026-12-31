"""every place of the picture looks down onto the fine figure (arms and legs apart): which triangle it meets, and how high that lies over the coarse skin. Then what it has met: kind, place and way it faces in the stance, colour of the generated body, the pieces' own numbers. Writes r/texel.npz, r/attr.npz"""
from dense2 import *; import time, sys, math; t0 = time.time(); a = np.load('r/atlas.npz'); V, N, U, F, part = a['Q'], a['NQ'], a['U'], a['F'], a['part']; SIZE = 2048
def raster(F, uv, size):
    tri = np.full((size, size), -1, np.int32); bc = np.zeros((size, size, 2), np.float32); T = uv[F]*size-.5
    for i, t in enumerate(T):
        x0, y0 = np.floor(t.min(0)).astype(int)-1; x1, y1 = np.ceil(t.max(0)).astype(int)+1; x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, size-1), min(y1, size-1)
        if x1 < x0 or y1 < y0: continue
        d = (t[1, 1]-t[2, 1])*(t[0, 0]-t[2, 0])+(t[2, 0]-t[1, 0])*(t[0, 1]-t[2, 1])
        if abs(d) < 1e-9: continue
        yy, xx = np.mgrid[y0:y1+1, x0:x1+1]; p = ((t[1, 1]-t[2, 1])*(xx-t[2, 0])+(t[2, 0]-t[1, 0])*(yy-t[2, 1]))/d; q = ((t[2, 1]-t[0, 1])*(xx-t[2, 0])+(t[0, 0]-t[2, 0])*(yy-t[2, 1]))/d; m = np.minimum(np.minimum(p, q), 1-p-q); e = -.75/max(1., math.sqrt(abs(d))); ok = m >= e; ok &= (tri[y0:y1+1, x0:x1+1] < 0) | (m >= 0); w = np.clip(np.stack([p, q, 1-p-q], -1), 0, 1); w /= w.sum(-1, keepdims=True); tri[y0:y1+1, x0:x1+1][ok] = i; bc[y0:y1+1, x0:x1+1][ok] = w[ok][:, :2]
    return tri, bc
tri, bc = raster(F, U, SIZE); ix = np.nonzero(tri.ravel() >= 0)[0].astype(np.int32); t = tri.ravel()[ix]; b = bc.reshape(-1, 2)[ix]; del tri, bc; n = len(ix); print('places', n, round(n/SIZE**2, 3), round(time.time()-t0, 1), flush=True); B3 = np.stack([b[:, 0], b[:, 1], 1-b.sum(1)], 1); low_part = part[F[t][:, 0]]
np.savez('r/texel.npz', ix=ix, t=t, b=b)
kind = np.zeros(n, np.uint8); P = np.zeros((n, 3), np.float32); Nd = np.zeros((n, 3), np.float32); col = np.zeros((n, 3), np.float32); num = np.zeros((n, 5), np.float32); high = np.zeros(n, np.float32); miss = np.zeros(n, bool); Sp = np.full((n, 3), np.nan, np.float32)
for names in (SOFT, HARD):
    s, DV, DF, po, to = scene(names); which = np.nonzero((low_part == 0) == (names is SOFT))[0]; own = low_part[which]; prim = np.full(len(which), -1, np.int64); uvb = np.zeros((len(which), 2), np.float32); hh = np.zeros(len(which), np.float32); print(names, len(DV), len(DF), 'places', len(which), round(time.time()-t0, 1), flush=True)
    def look(ids, p, nn, start, reach, strict):
        q = s.run((p+nn*start).astype(np.float32), (-nn).astype(np.float32), output=1); f = np.array(q['primID']).astype(np.int64); h = f >= 0; dd = np.array(q['tfar']); gn = np.zeros_like(p); a_ = DV[DF[f[h]]]; g = np.cross(a_[:, 1]-a_[:, 0], a_[:, 2]-a_[:, 0]); gn[h] = g/np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-12); ok = h & (dd < start+reach) & ((gn*nn).sum(1) > (.0 if strict else -.2))
        if names is HARD: ok &= np.searchsorted(to, f, 'right')-1 == own[ids]-1          # a horn looks only for horn
        j = ids[ok]; prim[j] = f[ok]; uvb[j] = np.stack([np.array(q['u'])[ok], np.array(q['v'])[ok]], 1); hh[j] = start-dd[ok]
    for c in range(0, len(which), 300000):
        ids = np.arange(c, min(c+300000, len(which))); k = which[ids]; f = F[t[k]]; p = np.einsum('nkj,nk->nj', V[f], B3[k]); nn = np.einsum('nkj,nk->nj', N[f], B3[k]); nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
        for st_, re in (((.075, .10), (.04, .10), (.015, .12), (.11, .16)) if names is SOFT else ((.045, .08), (.10, .12), (.02, .12))): m = prim[ids] < 0; look(ids[m], p[m], nn[m], st_, re, st_ < .1)
    ms = prim < 0; print('found nothing', ms.sum(), round(time.time()-t0, 1), flush=True)
    if ms.any():
        k = which[ms]; p = np.einsum('nkj,nk->nj', V[F[t[k]]], B3[k]); vt = np.full(len(DV), -1, np.int64); vt[DF.ravel()] = np.repeat(np.arange(len(DF)), 3); used = np.nonzero(vt >= 0)[0]
        if names is SOFT: _, j = cKDTree(DV[used]).query(p)
        else:
            j = np.zeros(len(p), int); vk = np.searchsorted(po, used, 'right')-1; ow = own[ms]-1
            for q in np.unique(ow): g = np.nonzero(vk == q)[0]; m = ow == q; j[m] = g[cKDTree(DV[used[g]]).query(p[m])[1]]
        prim[ms] = vt[used[j]]; uvb[ms] = 1/3
    high[which] = hh; miss[which] = ms; pc = np.searchsorted(to, prim, 'right')-1; BB = np.stack([1-uvb.sum(1), uvb[:, 0], uvb[:, 1]], 1); del s, DV, DF
    for i, q in enumerate(names):
        m = pc == i
        if not m.any(): continue
        T_, R_, F_, ex = piece(q); f = F_[prim[m]-to[i]]; bb = BB[m]; w = which[m]; kind[w] = KIND[q]; P[w] = np.einsum('nkj,nk->nj', R_[f], bb); dn = normals(R_.astype(float), F_).astype(np.float32); Nd[w] = np.einsum('nkj,nk->nj', dn[f], bb)
        if q == 'gen':
            pic = np.load('tmp/raw_pic.npy', mmap_mode='r'); ph, pw = pic.shape[:2]; zr = np.load('tmp/raw.npz'); c = np.einsum('nkj,nk->nj', zr['C'][ex[prim[m]-to[i]]], bb); X, Y = np.clip(c[:, 0]*pw-.5, 0, pw-1.01), np.clip(c[:, 1]*ph-.5, 0, ph-1.01); xi, yi = X.astype(int), Y.astype(int); fx, fy = (X-xi)[:, None], (Y-yi)[:, None]; G = lambda u, v: pic[v, u].astype(np.float32)/255; col[w] = (G(xi, yi)*(1-fx)+G(xi+1, yi)*fx)*(1-fy)+(G(xi, yi+1)*(1-fx)+G(xi+1, yi+1)*fx)*fy; Sp[w] = np.einsum('nkj,nk->nj', zr['V'][f], bb)
        if q == 'lock': d = np.load('r/dress.npz'); mx = f[np.arange(len(f)), bb.argmax(1)]; num[w, 0] = np.einsum('nk,nk->n', d['LA'][f], bb); num[w, 1] = d['LR'][mx]; num[w, 2] = d['LS'][mx]; num[w, 3] = d['LC'][mx]; num[w, 4] = d['LK'][mx]
        if q == 'moss': d = np.load('r/moss.npz'); mx = f[np.arange(len(f)), bb.argmax(1)]; num[w, 0] = np.einsum('nk,nk->n', d['e'][f], bb); num[w, 1] = d['w'][mx]; num[w, 2] = np.einsum('nk,nk->n', d['c'][f], bb); num[w, 3] = np.einsum('nk,nk->n', d['H'][f], bb)
        if q == 'horn': num[w, 0] = np.where((ex[f] > 8).any(1), 9., np.einsum('nk,nk->n', np.minimum(ex[f], 8), bb)); num[w, 1] = (T_[f[:, 0], 0] > 0)
        if q == 'disc': num[w, 0] = np.einsum('nk,nk->n', ex[f], bb)
        if q in HARD: V0, _ = join(*[(x[1], x[2]) for x in dense_hard() if x[0] == {'splint': 'break'}.get(q, q)]); Sp[w] = np.einsum('nkj,nk->nj', V0[f], bb)          # the place in the T-pose, for the drawing on it
    print(names, round(time.time()-t0, 1), 'height', np.percentile(hh[~ms], [1, 25, 50, 75, 99]).round(3), flush=True)
Nd /= np.maximum(np.linalg.norm(Nd, axis=1, keepdims=True), 1e-9); np.savez('r/attr.npz', kind=kind, P=P, N=Nd.astype(np.float16), col=(col*255).astype(np.uint8), num=num, high=high, miss=miss, S=Sp); print({q: int((kind == i).sum()) for q, i in KIND.items()}, round(time.time()-t0, 1))
