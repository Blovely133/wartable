"""what is what on the generated body: horns, sawn disc with its bark, leaves, bare skin, claws, eyes, ears. By place, colour and neighbourhood"""
import numpy as np, time; from see import *; from form import step, near, even; from scipy.sparse.csgraph import connected_components; from scipy import sparse
t0 = time.time(); z = np.load('tmp/raw.npz'); S, F, C = z['V'].astype(float), z['F'], z['C']; pic = np.load('tmp/raw_pic.npy', mmap_mode='r'); h, w = pic.shape[:2]; q = C.reshape(-1, 2); c = pic[np.clip((q[:, 1]*h).astype(int), 0, h-1), np.clip((q[:, 0]*w).astype(int), 0, w-1)].astype(np.float32)/255; n = len(S); k = F.ravel(); cnt = np.bincount(k, minlength=n); col = np.stack([np.bincount(k, c[:, i], n)/cnt for i in range(3)], 1); A = near(F, n); N = normals(S, F)
r, g, b = col.T; mx, mn = col.max(1), col.min(1); L = col@[.3, .59, .11]; sat = (mx-mn)/np.maximum(mx, .02); ax = np.abs(S[:, 0]); x, y, zz = S.T
print('colour of the fur on the flank', col[(ax > .8) & (y < 1.4) & (y > .6)].mean(0).round(3))
green = ((g > r*1.02) & (y > 1.75) & (y > 0)).astype(np.float32)
def grow(seed, ok):
    ix = np.nonzero(ok | seed)[0]; m = np.full(n, -1); m[ix] = np.arange(len(ix)); f = m[F]; e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]]]); e = e[(e >= 0).all(1)]; _, lab = connected_components(sparse.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(ix),)*2), directed=False); hit = np.unique(lab[seed[ix]]); out = np.zeros(n, bool); out[ix[np.isin(lab, hit)]] = True; return out
tan = (r > .30) & (r > g*1.03) & (g > b*1.12); horn = grow((ax > 1.55) & (y > 2.55) & (zz > .1), (y > 2.05) & (ax > .30) & (even(tan.astype(np.float32)[:, None], A, 6)[:, 0] > .5)); print('horn', horn.sum(), S[horn].min(0).round(2), S[horn].max(0).round(2), S[horn & (x > 0)].max(0).round(2))
for sd in (1, -1):
    m = horn & (x*sd > 0)
    for a in np.arange(.3, 2.2, .2): k_ = m & (np.abs(ax-a) < .1); print(sd, round(a, 1), k_.sum(), S[k_].mean(0).round(2) if k_.any() else '', (np.ptp(S[k_], 0)/2).round(2) if k_.any() else '')
np.savez('tmp/masks.npz', col=col.astype(np.float32), N=N.astype(np.float32), horn=horn, green=green); vc = np.tile(lin(np.array([.5, .42, .36])), (n, 1)); vc[green > .5] = [.05, .5, .05]; vc[horn] = [.9, .7, .1]; vc[(mx > .5) & (sat < .25)] = [.1, .2, .9]
M = Mesh(S, F, N=N, vc=vc); Q = ['front', 'side', 'left', 'back', 'quarter', (.3, 7, 2.2, 36, 6, 0, 0)]; sheet([shot(M, v, 640, 480) for v in Q], [str(v) for v in Q], 3, 'look/masks.jpg'); print(round(time.time()-t0, 1))
