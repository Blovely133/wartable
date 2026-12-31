"""from the closed skin to the triangles of the near version, cut down in the measure of the stance; with the calculated pieces. Writes r/low.npz: python low2.py [triangles] [look]"""
from base import *; from parts import *; import time, sys, json, subprocess, os; t0 = time.time(); TRIS = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 11700
def node(head, *arrays, name='r/mesh'):
    fn = os.path.abspath(name); m = dict(head, parts=[]); o = 0
    with open(fn+'.bin', 'wb') as f:
        for a in arrays: b = np.ascontiguousarray(a).tobytes(); m['parts'].append([str(a.dtype), o, a.size]); f.write(b); o += len(b)
    json.dump(m, open(fn+'.json', 'w')); r = subprocess.run(['node', os.environ['BK_ART']+'/simplify.mjs', fn], capture_output=True, text=True, env=dict(os.environ)); assert not r.returncode, r.stderr[-1500:]; return [np.frombuffer(open(f'{fn}.{i}.out', 'rb').read(), np.uint32).copy() for i in range(len(json.loads(r.stdout.strip().splitlines()[-1])))]
def weigh(P):
    """how much a place matters: 1 in the face, .45 at the hands, 0 elsewhere (T-pose)"""
    ax = np.abs(P[:, 0]); y, z = P[:, 1], P[:, 2]; face = step(np.sqrt((ax/.60)**2+((y-2.20)/.60)**2+((z-1.16)/.50)**2), 1.30, .80); hand = step(ax, 2.50, 2.70)*step(z, .02, .12); return face, hand
def hardposed(H, k):
    """the calculated pieces in the stance"""
    return [skin(x[k], np.eye(NB)[np.full(len(x[k]), 5 if x[0] != 'hoof' else (16 if x[k][:, 0].mean() > 0 else 20))], MR) for x in H]
if __name__ == '__main__':
    d = np.load('r/mid.npz'); T, F, W, R = d['T'].astype(float), d['F'], d['W'].astype(float), d['R'].astype(float)
    a = T-DISC; w = a@DN; r = np.linalg.norm(a-w[:, None]*DN, axis=1); hid = (r < .46) & (w > -.24) & (w < .25); F = F[~hid[F].all(1)]          # what lies behind the sawn disc
    N = normals(R, F); face, hand = weigh(T); hard = low_hard(); nh = sum(len(f) for _, _, f in hard); print('calculated pieces', [(n, len(f)) for n, _, f in hard], nh)
    C = np.array([0, 2.25, .9]); Q = T+(T-C)*(.62*face)[:, None]
    for sd in (1, -1): m = T[:, 0]*sd > 2.3; h = np.array([sd*2.35, 2.45, .1]); Q[m] = Q[m]+(T[m]-h)*(.30*hand[m])[:, None]
    Q = skin(Q, W, MR); x, y, z = R.T; ax = np.abs(x); under = step(-N[:, 1], .35, .75); belly = step(W[:, :4].sum(1)+W[:, 14:18].sum(1)*.6+W[:, 18:].sum(1)*.6, .5, .8)*step(1.35-y, 0, .3); inner = step(-np.sign(x)*N[:, 0], .3, .7)*step(W[:, 14:22].sum(1)+W[:, 6:14].sum(1), .4, .7)
    imp = 1+1.1*face+.5*hand-.55*under*(1-face)-.35*belly-.35*inner*(1-hand); Q = Q-0; big = 1-.22*np.clip(under*.8+belly*.6+inner*.5, 0, 1)*(1-face)*(1-hand); print('weights', imp.min().round(2), imp.max().round(2))
    I = node(dict(mode='near', targets=[TRIS-nh]), (Q).astype(np.float32), (N*np.maximum(imp, .25)[:, None]*1.15).astype(np.float32), F.astype(np.uint32).ravel())[0].reshape(-1, 3).astype(int); u, inv = np.unique(I, return_inverse=True); f0 = inv.reshape(-1, 3); print('soft skin', len(u), len(f0), round(time.time()-t0, 1)); NS = normals(R, d['F'])
    Ts, Rs, Ws, Fs, pt, ns = [T[u]], [R[u]], [W[u]], [f0], [np.zeros(len(u), int)], [NS[u]]; o = len(u)
    for (n, v, f), p in zip(hard, hardposed(hard, 1)): Ts.append(v); Rs.append(p); Ws.append(np.eye(NB)[np.full(len(v), 5 if n != 'hoof' else (16 if v[:, 0].mean() > 0 else 20))]); Fs.append(f+o); pt.append(np.full(len(v), PARTS.index(n))); ns.append(normals(p, f)); o += len(v)
    T, R, W, F, part, NS = (np.concatenate(q) for q in (Ts, Rs, Ws, Fs, pt, ns)); NL = normals(R, F); NL = unit(np.where((part == 0)[:, None], NL*.75+NS*.25, NL)); k = np.argsort(-W, 1)[:, :4]; w4 = np.take_along_axis(W, k, 1); w4[w4 < .015] = 0; w4 /= w4.sum(1, keepdims=True); W = np.zeros_like(W); np.put_along_axis(W, k, w4, 1); R2 = skin(T, W, MR); print('four bones move a point by', np.percentile(np.linalg.norm(R2-R, axis=1), [50, 99, 100]).round(4)); T, _ = back_to_T(R, W)
    Q_ = skin(T, W, MU); np.savez('r/low.npz', Q=Q_.astype(np.float32), NQ=normals(Q_, F).astype(np.float32), T=T.astype(np.float32), R=R.astype(np.float32), W=W.astype(np.float32), F=F.astype(np.int32), part=part, NR=NL.astype(np.float32), NT=normals(T, F).astype(np.float32)); print('all', len(T), len(F), round(time.time()-t0, 1))
    if 'look' in sys.argv: mm = Mesh(R, F, NL); turn(mm, 'look/low2.jpg', 'clay', 1.25); turn(mm, 'look/low2n.jpg', 'clay', 1.25, views=[('face', (.0, 4.2, 1.35, 34, .2, 0, .8)), ('face34', (.65, 4.4, 1.35, 34, .3, 0, .5)), ('rump', (2.6, 5.2, 1.4, 34, .6, 0, -1.0)), ('hand', (.35, 2.6, .5, 34, .7, 1.35, .7)), ('hooves', (1.9, 3.0, .4, 34, .3, .3, -1.5)), ('above', (.3, 6.0, 2.0, 36, 3.6, 0, -.3))]); print(round(time.time()-t0, 1))
