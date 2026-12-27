"""Does the field still keep the rules of its woods?   python woods_test.py [assets/map.json] [woods.json]
Reads the map the game plays on (squares, trees, camps, lanes, ways, heights) and woods.json (mouths, hidden ways). Every line prints what it measured and what it must be; ends with 1 if one fails."""
import json, math, os, sys, numpy as np
from scipy.ndimage import distance_transform_edt as edt, label
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[1:]; M = json.load(open(A[0] if A else os.path.join(HERE, 'map.json'))); W = json.load(open(A[1] if len(A) > 1 else os.path.join(HERE, 'woods.json')))
B = np.array([[int(c) for c in r] for r in M['blocked']]); N = len(B); H = N/2; K = B > 0; T = np.array([t[:2] for t in M['trees']], float); ax = np.arange(N)-H+.5; X, Z = np.meshgrid(ax, ax); fails = 0
def at(x, z): return K[np.clip((np.asarray(z)+H).astype(int), 0, N-1), np.clip((np.asarray(x)+H).astype(int), 0, N-1)]
def say(ok, what, got, must):
    global fails; fails += not ok; print(('ok    ' if ok else 'FAILS ')+what.ljust(74), str(got).ljust(24), 'must be', must)
def dense(l, st=.5):
    l = np.array([p[:2] for p in l], float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(l, axis=0).T))]; t = np.linspace(0, s[-1], max(2, int(s[-1]/st)+1)); return np.c_[np.interp(t, s, l[:, 0]), np.interp(t, s, l[:, 1])]
# 1 the same for both sides
say(set(np.unique(B)) <= {0, 1}, 'squares are 0 or 1 (2 belongs to buildings, the rules set it)', np.unique(B).tolist(), '0, 1'); say(bool((K == K[::-1, ::-1]).all()), 'every closed square has its image through the middle', int((K != K[::-1, ::-1]).sum()), 0); d = cKDTree(T).query(-T)[0]; say(d.max() < .02, 'every tree has its image through the middle', int((d >= .02).sum()), 0); l, n = label(~K, np.ones((3, 3))*[[0, 1, 0], [1, 1, 1], [0, 1, 0]]); say(n == 1, 'all free ground hangs together', n, 1)
# 2 the camps: what lies within 11.7 paces of the beasts, in 360 directions
r = np.arange(1., 14.01, .15); U, one, side_ = [], 0, []
C = [(c['x'], c['z']) for c in M['camps']]
for x, z in C:
    a = np.radians(np.arange(360)); hit = at(x+np.cos(a)[:, None]*r, z+np.sin(a)[:, None]*r); q = np.where(hit.any(1), r[hit.argmax(1)], 99.); o = q > 11.7; U.append(int((~o).sum())); s = np.flatnonzero(~o); runs = []
    if len(s): e = np.roll(o, -s[0]).astype(int); g = np.flatnonzero(np.diff(np.r_[0, e, 0])); runs = list(g[1::2]-g[::2])
    big = [v for v in runs if v >= 34]; one += len(big) == 1; side_.append(max([v for v in runs if v < 34] or [0]))
say(one == len(C), 'camps with one mouth and no second way broader than 34 degrees', f'{one} of {len(C)}', len(C)); say(min(U) >= 225 and max(U) <= 300, 'the wall round a camp, degrees (closed within 11.7 paces)', f'{min(U)} to {max(U)}', '225 to 300')
near = [min(math.dist(c, m['camp']) for m in W['mouths']) for c in C]; say(max(near) < .2, 'the camps of the map stand where the woods were built for them', round(max(near), 2), 'under .2 paces')
F = []; I = []
for m in W['mouths']: p = np.array(m['tips'], float); F.append(int((~at(*np.linspace(p[0], p[1], 121).T)).sum())/120*math.dist(*p)); v = np.subtract(m['way_at'], m['middle']); f = math.radians(m['face']); I.append(abs((math.degrees(math.atan2(v[1], v[0])-f)+180) % 360-180))
say(min(F) >= 8 and max(F) <= 11, 'free width of the mouths', f'{min(F):.1f} to {max(F):.1f}', '8 to 11'); say(max(I) <= 60, 'the mouth looks at the way that passes (angle)', f'{max(I):.0f}', 'at most 60')
# 3 lanes and ways
G = []; S = []; river = lambda x, z: abs(x-z)/math.sqrt(2) < 8
for L in M['lanes']:
    p = dense(L, 1.); g = np.gradient(p, axis=0); g /= np.hypot(*g.T)[:, None]
    for (x, z), (u, v) in zip(p, g):
        if min(math.dist((x, z), M['lanes'][0][0]), math.dist((x, z), M['lanes'][0][-1])) < 38 or river(x, z): continue
        e = [next((t for t in np.arange(1., 14, .25) if at(x-s*v*t, z+s*u*t)), 99) for s in (1, -1)]; S.append(min(e))
        if max(e) < 14: G.append(sum(e))
say(len(G) > 20 and min(G) >= 12 and 15 <= np.median(G) <= 18, 'lanes from edge to edge: least, middle', f'{min(G):.1f}, {np.median(G):.1f}' if G else '-', '12 and more, 15 to 18'); say(min(S) >= 5, 'from the middle of a lane to the first tree', f'{min(S):.1f}', '5 and more')
bad = 0; tot = 0
for n_, w in W['ways'].items():
    p = np.array(w, float); q = dense(w); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))]; hw = np.interp(np.linspace(0, s[-1], len(q)), s, p[:, 2]) if p.shape[1] > 2 else np.full(len(q), 3.); d = cKDTree(q); k = d.query(T); bad += int((k[0] < hw[k[1]]-.1).sum()); tot += len(q)
say(bad == 0, 'trees standing in an open way', bad, 0); dd = edt(~K)-.5; big = {n_: min(2*dd[max(0, int(z+H)-1):int(z+H)+2, max(0, int(x+H)-1):int(x+H)+2].max() for x, z in dense(w)[4:-4]) for n_, w in W['ways'].items() if min(p[2] for p in w) >= 3.5}; k_ = min(big, key=big.get); say(big[k_] >= 6, 'narrowest place on the '+str(len(big))+' broad ways', f'{big[k_]:.1f} ({k_[6:]})', '6 and more'); wd = [h.get('width') or 0 for h in W['hidden']]; mid = [min(2*dd[max(0, int(z+H)-1):int(z+H)+2, max(0, int(x+H)-1):int(x+H)+2].max() for x, z in dense(h['line'])[3:-3] if len(dense(h['line'])) > 8) for h in W['hidden']]; say(min(mid) >= 2.2, 'narrowest place on a hidden way', f'{min(mid):.1f}', '2.2 and more')
# 4 the trees themselves
P = cKDTree(T); d1 = P.query(T, 2)[0][:, 1]; way = np.concatenate([dense(w) for w in list(W['ways'].values())+M['lanes']]); dw = cKDTree(way).query(T)[0]; pr = P.query_pairs(2.6, output_type='ndarray'); par = np.arange(len(T))
def root(i):
    while par[i] != i: par[i] = par[par[i]]; i = par[i]
    return i
for a, b in pr: par[root(a)] = root(b)
g = np.array([root(i) for i in range(len(T))]); size = np.bincount(g, minlength=len(T))[g]; hw = 4.; say(int(((size < 3) & (dw < hw+3)).sum()) == 0, 'lone trees (fewer than three together) within 3 paces of a way', int(((size < 3) & (dw < hw+3)).sum()), 0); say(1.8 <= np.median(d1) <= 2.2, 'from a trunk to the next', f'{np.median(d1):.2f}', '1.8 to 2.2')
jam = 0
for a, b in P.query_pairs(4.05):
    v = math.dist(T[a], T[b])
    if v > 2.3: m = (T[a]+T[b])/2; jam += not at(*m) and not at(*(T[a]*.6+T[b]*.4)) and not at(*(T[a]*.4+T[b]*.6))
say(jam == 0, 'gaps between two trunks that let nobody through but look open (2.3 to 4.05)', jam, 0); t2 = np.hypot(X[..., None]-0, 0) if 0 else P.query(np.c_[X.ravel(), Z.ravel()])[0].reshape(N, N); open_ = int((~K & (t2 < 1.24)).sum()); say(open_ == 0, 'squares within 1.25 of a trunk that are not closed', open_, 0)
see = cKDTree(np.array([q[:2] for q in W['trees']+W['fill']+W['rim']+W['bushes']+W['plugs']], float)).query(np.c_[X.ravel(), Z.ravel()])[0].reshape(N, N); C1 = np.array([[c == '1' for c in s] for s in W['closed']]) if len(W['closed']) == N else K; from_free = edt(K); blind = int((K & C1 & (from_free < 1.5) & (see > 1.5)).sum()); say(blind == 0, 'closed squares at free ground without a tree or bush within 1.5', blind, 0)
# 5 the ground
h = np.array(M['height'], float).reshape(N+1, N+1); c = np.stack([h[:-1, :-1], h[1:, :-1], h[:-1, 1:], h[1:, 1:]]); st = (c.max(0)-c.min(0))*(~K); say(st.max() <= 1., 'steepest free square (metres from corner to corner)', f'{st.max():.2f}', 'at most 1.0'); print('\n'+('all kept' if not fails else f'{fails} rules broken')); sys.exit(fails > 0)
