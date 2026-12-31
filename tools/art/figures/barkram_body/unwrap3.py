"""the picture's map: the skin is cut into pieces, and each gets as much room as the player's eye gives it (see_share.py: r/share.npz), and they are packed close, by trying every place. Writes r/atlas.npz and r/far.npz.   unwrap3.py [try=1]: only the numbers"""
from base import *; from parts import *; import time, xatlas, sys; from low2 import weigh; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; t0 = time.time(); d = np.load('r/low.npz'); T, R, W, F, part = d['T'].astype(float), d['R'].astype(float), d['W'].astype(float), d['F'], d['part']; N = normals(R, F); SIZE = 2048; face, hand = weigh(T); s = np.load('r/share.npz')['s'].astype(float); PAD = 4
def cut(V, F, N):
    a = xatlas.Atlas(); a.add_mesh(V.astype(np.float32), F.astype(np.uint32), N.astype(np.float32)); c = xatlas.ChartOptions(); c.max_iterations = 4; c.normal_deviation_weight = 1.1; c.roundness_weight = .02; c.straightness_weight = 4.; c.max_cost = 5.; p = xatlas.PackOptions(); p.padding = 2; p.resolution = SIZE; p.bruteForce = False; a.generate(c, p); vm, I, uv = a[0]; I = I.astype(int); u = uv*[a.width, a.height]
    g = coo_matrix((np.ones(3*len(I)), (I.ravel(), np.roll(I, 1, 1).ravel())), (len(vm), len(vm))); k, l = connected_components(g, False); return vm.astype(int), I, u, l, k, a.chart_count
def one(V, I, u, l, k):
    """every piece in its true size: metres"""
    A3 = np.linalg.norm(np.cross(V[I[:, 1]]-V[I[:, 0]], V[I[:, 2]]-V[I[:, 0]]), axis=1); e, f = u[I[:, 1]]-u[I[:, 0]], u[I[:, 2]]-u[I[:, 0]]; A2 = np.abs(e[:, 0]*f[:, 1]-e[:, 1]*f[:, 0]); c = l[I[:, 0]]; g = np.sqrt(np.bincount(c, A3, k)/np.maximum(np.bincount(c, A2, k), 1e-12)); return u*g[l][:, None], A3/2, c
vm, I, u, l, k, cc = cut(R, F, N); u, A3, c = one(R[vm], I, u, l, k); f_ = np.load('r/farlow.npz'); FF = f_['F']; vf, If, uf, lf, kf, cf = cut(f_['R'].astype(float), FF, normals(f_['R'].astype(float), FF)); uf, Af, cff = one(f_['R'].astype(float)[vf], If, uf, lf, kf)
# the wish of every triangle, and the mean of it over each piece: the more the eye gets, the finer, but nothing is left without
fc = (face[F].mean(1)*(part[F[:, 0]] == 0)); hd = hand[F].mean(1)*(part[F[:, 0]] == 0); want = np.clip((s/420)**.55, .46, 1.35); want = np.maximum(want, .46+1.15*fc); want = np.maximum(want, .85*hd); y = R[F].mean(1)[:, 1]; low = (N[F].mean(1)[:, 1] < -.5) & (y < 1.5) & (fc < .1) & (hd < .1); want[low] = np.minimum(want[low], .46)
for n, lo, hi in (('disc', 1.55, 2.1), ('horn', .75, 1.25), ('break', 1., 1.3), ('hoof', .55, .75)): m = part[F[:, 0]] == PARTS.index(n); want[m] = np.clip(want[m], lo, hi)
w = np.bincount(c, want*A3, k)/np.bincount(c, A3, k); print('pieces', k, cc, 'far', kf, 'wish 5 25 50 75 95 %', np.percentile(w, [5, 25, 50, 75, 95]).round(2), round(time.time()-t0, 1), flush=True)
u = u*w[l][:, None]; uf = uf*.33
# all pieces flat side by side, and packed
def flat(u, l, k, x0):
    lo = np.stack([np.full(k, np.inf)]*2, 1); hi = -lo; [np.minimum.at(lo[:, i], l, u[:, i]) for i in (0, 1)]; [np.maximum.at(hi[:, i], l, u[:, i]) for i in (0, 1)]; q = u-lo[l]; x = x0+np.r_[0, np.cumsum(hi[:, 0]-lo[:, 0]+.05)]; return np.stack([q[:, 0]+x[l], q[:, 1], 0*q[:, 0]], 1), x[-1]
Va, x1 = flat(u, l, k, 0.); Vb, _ = flat(uf, lf, kf, x1); V = np.concatenate([Va, Vb]); J_ = np.concatenate([I, If+len(Va)])
g = np.cross(V[J_[:, 1]]-V[J_[:, 0]], V[J_[:, 2]]-V[J_[:, 0]])[:, 2]; print('turned over', (g < 0).mean().round(3)); lab = np.r_[l, lf+k]; neg = np.bincount(lab[J_[:, 0]], g, k+kf) < 0; V[:, 1] = np.where(neg[lab], -V[:, 1], V[:, 1]); n3 = np.zeros_like(V); n3[:, 2] = 1
import subprocess, os
np.savez('r/pieces.npz', U=V[:, :2], F=J_, lab=lab, k=k+kf); subprocess.run(['py', '-3.12', 'packit.py'], check=True); z = np.load('r/packed.npz'); uv = z['uv']/SIZE; nF = len(I)
def side(I_, off, src):
    """triangles in the old order, points numbered anew"""
    vs, inv = np.unique(I_, return_inverse=True); return vs, inv.reshape(-1, 3).astype(np.int32), src[vs-off]
vs, In, vo = side(J_[:nF], 0, vm); assert (vo[In] == F).all()
D = SC_ = 3.40/R[:, 1].max(); q = uv[vs]*SIZE; e, f = q[In[:, 1]]-q[In[:, 0]], q[In[:, 2]]-q[In[:, 0]]; dens = np.sqrt(np.abs(e[:, 0]*f[:, 1]-e[:, 1]*f[:, 0])/np.maximum(2*A3, 1e-12))/SC_; pt = part[F[:, 0]]
wq = lambda m, p: np.interp(np.array(p)/100, np.cumsum(A3[m][np.argsort(dens[m])])/A3[m].sum(), np.sort(dens[m])).round()
for n, m_ in dict(all=np.ones(len(F), bool), face=fc > .5, hands=hd > .5, disc=pt == PARTS.index('disc'), horn=pt == PARTS.index('horn'), front=s > 300, back=s < 50).items(): print(f'{n:6s} points on a metre of him (5 25 50 75 95 % of the area):', wq(m_, [5, 25, 50, 75, 95]))
if 'try=1' in sys.argv: sys.exit()
np.savez('r/atlas.npz', T=d['T'][vo], R=d['R'][vo], W=d['W'][vo], NT=d['NT'][vo], Q=d['Q'][vo], NQ=d['NQ'][vo], NR=d['NR'][vo], U=uv[vs].astype(np.float32), F=In, part=part[vo], vm=vo)
vs, Ig, vo = side(J_[nF:], len(Va), vf); np.savez('r/far.npz', U=uv[vs].astype(np.float32), F=Ig, vm=vo, **{q: f_[q][vo] for q in ('T', 'R', 'W', 'part', 'NR', 'Q', 'NQ')}); print('points', len(vs), 'triangles', len(Ig), round(time.time()-t0, 1))
