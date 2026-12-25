"""The skeleton mage with the two great gauntlets: an old archmage in a long heavy coat.
Almost everything is worked out from the one approved picture (gen/bones/one_front_5.png): bones_body.py makes the coat, the bare breast in it, belt, shoulder plates, sleeves and the high collar, bones_legs.py the trousers and boots, bones_shapes.py the neck, bones_cloth.py the skirts, the panel and the end of the belt, which hang on six runs. The painting is asked for its colour place by place. Only his skull is a sculpt (skull.glb, from four pictures), and the gauntlets come from the other bench (glove_l.pkl, glove_r.pkl), each with ten finger bones, which js/actors.js moves by meta.fingers.
    ../wartable-tools/venv/Scripts/python.exe tools/art/figures/bones.py        QUICK=1 rough and fast, TO=folder puts the result elsewhere
After it, before he is packed, his gauntlets get their own picture back in full: py -3.12 tools/art/gauntlets/dress.py <bones.pkl> <new .pkl>"""
import os, sys, pickle; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import figure; from figure import *; import bones_cloth as BC, bones_shapes as BS, bones_body as BB, bones_legs as BL, bones_skull as BK
from far import cut, torn, relay, lost, shape, show, tri as tris_of
G = f'{GEN}/bones'; I = IDX; interp = np.interp; hyp = np.hypot; SG = dict(l=1, r=-1); figure._P.OUT = os.environ.get('TO', figure._P.OUT)
def made(name, V, T, col, rou=None, met=None, tris=None, texel=1., spec=1., glow=None, N=None):
    """a part that was worked out: its paint lies on its own points"""
    n = len(V); one = np.ones(n); rou = .7*one if rou is None else np.broadcast_to(rou, n); met = 0*one if met is None else np.broadcast_to(met, n); p = Part(name, tris=tris or len(T), texel=texel, spec=spec, data=dict(S=V.copy(), P=V.copy(), F=np.asarray(T), C=np.zeros((len(T), 3, 2)), col=np.asarray(col, float).copy(), rou=rou.copy(), met=met.copy(), base=np.full((8, 8, 3), .5, np.float32), mr=np.full((8, 8, 3), .5, np.float32)))
    p.binder = p.bone = None; p.donor = p; p.donorS = p.S; p.donorN = unit(N) if N is not None else p.normals(p.S, 1); p.donorC = np.c_[p.col, one, rou, met].astype(np.float32); p.glow = None if glow is None else np.asarray(glow, np.float32); F.parts.append(p); return p
ALL = lambda: BONES+[q[0] for q in F.bones]
def of(*names, n=1): W = np.zeros((n, len(ALL())), np.float32); W[:, [ALL().index(k) for k in names]] = 1/len(names); return W
def wide(W): return np.concatenate([W, np.zeros((len(W), len(ALL())-W.shape[1]), np.float32)], 1) if W.shape[1] < len(ALL()) else W
def give(p, m, W): p.W = wide(p.W); m = np.asarray(m, np.float32)[:, None]; p.W = (p.W*(1-m)+m*W).astype(np.float32)
def spread(p, m, rounds):
    """lets the weights of the masked points run into each other, so that nothing has to stretch over a few millimetres"""
    L = p.links(); dg = 1/np.maximum(np.asarray(L.sum(1)).ravel(), 1)[:, None]; i = np.nonzero(np.asarray(m) > .01)[0]; k = .6*np.asarray(m, float)[i, None]; L, dg = L[i], dg[i]; W = p.W.astype(float)
    for _ in range(rounds): W[i] += k*(dg*(L@W)-W[i])
    p.W = (W/W.sum(1, keepdims=True)).astype(np.float32)
hats = lambda v, at: np.stack([interp(v, at, np.eye(len(at))[i]) for i in range(len(at))], 1)
def swing(p, W, runs, T, along, hold=.35, start=-.10):
    """T: how much of each point every run carries. along: how many links below the start of its run a point lies. Above the start it stays with W"""
    W0 = wide(W); g_ = step(along, start, hold); W = W0*(1-(g_*T.sum(1))[:, None])
    for (ns, _), t in zip(runs, T.T):
        for j, nm in enumerate(ns): W[:, ALL().index(nm)] += t*g_*(step(along, j-.5, j+.5) if j else 1)*(1-step(along, j+.5, j+1.5) if j < len(ns)-1 else 1)
    p.W = W.astype(np.float32)
# ==== the levels: every group of parts is cut down by itself, so that nothing small goes missing far away, and cloth takes its own coarser grids
SPARE = [.76, .17], []          # a rectangle of the picture that nothing lies on (its size as a surface of texel 1): gauntlets/dress.py paints the lava on it as one sees it from afar
SOFT, LEVEL, CLOTH = {}, {}, []; warp0, reduce0, unwrap0, lods0, shade0 = figure.warp, figure.reduce, figure.unwrap, figure.chainlods, figure.shade; kept, back_ = [], []
def drape(c, texel, inner):
    """a cloth as two parts, its outside and its inside, with the same even triangles"""
    n = c.normals().reshape(-1, 3); X = c.P.reshape(-1, 3); T = c.faces(); place = np.stack([c.U.ravel(), -c.V.ravel(), 0*c.U.ravel()], 1); lay = getattr(c, 'flat', place); grey = np.full((len(X), 3), .3); out = []
    for k, (V, t, m, tx) in enumerate(((X, 1, n, texel), (X-n*c.thick, -1, -n, inner))):
        p = made(c.name+('_in' if k else ''), V, T[:, ::t], grey, .85, 0., texel=tx, spec=.6, N=m); p.S = place+v3(0, 0, .05*k); p.donorS = p.S; p.normals = (lambda m: lambda V, rounds=2: m)(m); p.low, p.mid, p.far = (q[:, ::t] for q in (T, c.faces(*c.mid), c.faces(*c.far))); p.flat_ = lay+v3(9*len(F.parts), 0, 0); p.cloth = c; p.inner = bool(k); out.append(p)
    SOFT[c.name] = out; return out
def warp1(s, p, tex=False): return p.flat_*p.texel if tex and hasattr(p, 'flat_') else warp0(s, p, tex)
def bits(p, piece, V, Z, T, tris, each, mid=False):
    """a gauntlet goes piece by piece, or the small glowing balls of its knuckles would be the first to go"""
    g = piece[T[:, 0]]; n = len(p.names); ball = np.array(['ball' in k for k in p.names]); v = V[T]; a = np.bincount(g, np.linalg.norm(np.cross(v[:, 1]-v[:, 0], v[:, 2]-v[:, 0]), axis=1), n)**.62*~ball; t = np.where(ball, each, np.maximum(tris-each*ball.sum(), 60)*a/a.sum()); k = np.unique(g); return np.concatenate(figure.node('figures/bones_bits.mjs', dict(targets=[int(t[i]) for i in k], mid=mid), V.astype(np.float32), Z.astype(np.float32), *[T[g == i].astype(np.uint32).ravel() for i in k])).reshape(-1, 3).astype(int)
def bare(V, T):
    """the coat without the dark underside of its lower edge, which would be a black line under the belt far away"""
    n = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]); return T[~((V[T][..., 1] < 1.215).all(1) & (n[:, 1] < -.35*np.linalg.norm(n, axis=1)))]
def whole(V, N, U, T, tris):
    """a far version without holes. The seams of the paint are welded, the closed skin is cut down, and then every corner takes that one of the points at its place whose bit of picture fits the other two best"""
    k = np.unique(T); _, first, inv = np.unique(np.round(V[k], 5), axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); of = np.zeros(len(V), int); of[k] = inv; P = V[k][first]; n = np.zeros((len(P), 3)); np.add.at(n, inv, N[k]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); t = of[T]; t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 2] != t[:, 0])]
    f = figure.node('figures/bones_bits.mjs', dict(targets=[int(tris)], whole=True), P.astype(np.float32), n.astype(np.float32), t.astype(np.uint32).ravel())[0].reshape(-1, 3).astype(int); at = [[] for _ in P]; [at[i].append(j) for i, j in zip(inv, k)]; out = np.zeros_like(f)
    for i, (a, b, c) in enumerate(f):
        g = [(max(np.linalg.norm(U[x]-U[y]), np.linalg.norm(U[y]-U[z]), np.linalg.norm(U[z]-U[x])), x, y, z) for x in at[a] for y in at[b] for z in at[c]]; out[i] = min(g)[1:]
    return out
def crown(V, N, U, T, tris):
    """the middle skull. The seams of its paint have to stay, and the quick cut paid for that with the smooth pieces between them: a square head with a dip in its crown. Here crown and back of the head count four times"""
    y, z = V[:, 1], V[:, 2]; k = 1+3*np.maximum(step(y, 2.03, 2.165), step(z, .03, -.105)*step(y, 1.98, 2.07)); return figure.node('figures/bones_bits.mjs', dict(targets=[int(tris)], mid=True), np.asarray(V, np.float32), np.concatenate([N*k[:, None], U*2.], 1).astype(np.float32), np.asarray(T).astype(np.uint32).ravel())[0].reshape(-1, 3).astype(int)
def round_(V, N): """the skull spends its triangles where one sees them: on the round of crown and back of the head, not on splinters deep in the nose and under the cheekbones"""; x, y, z = np.abs(V[:, 0]), V[:, 1], V[:, 2]; deep = np.maximum(step(x, .024, .017)*step(y, 1.988, 1.996)*step(y, 2.052, 2.044)*step(z, .082, .072), step(y, 2.018, 2.006)*step(z, .046, .034)*step(z, -.052, -.040)*step(x, .094, .086)); return N*(1+1.5*np.maximum(step(y, 2.085, 2.150), step(z, .0, -.08)*step(y, 2.00, 2.07))+1.2*step(y, 1.992, 1.982)*step(z, .030, .040))[:, None]*(1-.70*deep)[:, None]
def reduce1(V, N, T, tris): p = F.parts[len(kept)]; J_ = p.low if hasattr(p, 'low') else p.near if hasattr(p, 'near') else bits(p, p.piece, V, N, T, tris, 40) if hasattr(p, 'piece') else reduce0(V, round_(p.P, N) if p.name == 'skull' and os.environ.get('SKULL') != 'made' else N, T, tris); kept.append((p, np.unique(J_), len(J_))); return J_
def unwrap1(Q, T, N, size): soft = np.concatenate([p.strip[u] if hasattr(p, 'strip') else np.full(len(u), hasattr(p, 'low')) for p, u, _ in kept]); k = len(Q); (w, h), _ = SPARE; vm, T1, uv = unwrap0(np.concatenate([Q, v3([999, 0, 0], [999+w, 0, 0], [999+w, h, 0], [999, h, 0])]), np.concatenate([T, [[k, k+1, k+2], [k, k+2, k+3]]]), np.concatenate([np.where(soft[:, None], v3(0, 0, 1), N), np.tile(v3(0, 0, 1), (4, 1))]), size); mine = vm < k; SPARE[1][:] = uv[~mine].tolist(); T1 = (np.cumsum(mine)-1)[T1[mine[T1].all(1)]]; vm, uv = vm[mine], uv[mine]; n = np.bincount(vm, minlength=len(Q)); assert (n[soft] == 1).all(), 'a cloth was cut up'; back_[:] = [np.argsort(vm, kind='stable')[np.append(0, np.cumsum(n))[:-1]], vm]; return vm, T1, uv
def lods1(V, N, U, T, tris):
    V = np.asarray(V, np.float32); A_ = np.concatenate([N*.5, U*2.], 1).astype(np.float32); at = np.append(0, np.cumsum([len(u) for _, u, _ in kept])); t0 = np.append(0, np.cumsum([k for _, _, k in kept])); mid, away, clm, clf = [], [], [], []
    for i, (p, u, k) in enumerate(kept):
        q = T[t0[i]:t0[i+1]]
        if hasattr(p, 'low'): clm.append(back_[0][at[i]+np.searchsorted(u, p.mid)]); clf.append(back_[0][at[i]+np.searchsorted(u, p.far)]); continue
        m_, f_ = LEVEL[p.name]; w = np.zeros(len(V), int); mine = np.zeros(len(q), bool)
        if hasattr(p, 'strip'):
            to = lambda t: back_[0][at[i]+np.searchsorted(u, t)]; mine = p.own[u[back_[1][q[:, 0]]-at[i]]]; t = p.fewer[0]; s = p.strip[t[:, 0]]; clm.append(to(t[s])); clf.append(to(p.fewer[1])); g = p.piece[u[back_[1][q[:, 0]]-at[i]]]; clm.append(q[mine & np.isin(g, p.piece[t[~s, 0]])])
        if p.name == 'skull': mid.append(crown(V, N, U, q, m_))
        elif hasattr(p, 'piece'): k = np.unique(q); w[k] = p.piece[u[back_[1][k]-at[i]]]; mid.append(bits(p, w, V, A_, q[~mine], m_, 14, True))
        else:
            g = lods0(V, N, U, q, (len(q), m_))[1].reshape(-1, 3); mid.append(g if len(g) > .7*m_ else cut(V, A_, q.astype(np.uint32).ravel(), m_).reshape(-1, 3))          # of many small closed pieces it leaves nothing
        away.append(bare(V, lods0(V, N, U, q, (len(q), f_))[1].reshape(-1, 3).astype(int)) if p.name == 'coat_top' else whole(V, N, U, q, f_) if p.name == 'legs' else cut(V, A_, q[~mine].astype(np.uint32).ravel(), f_).reshape(-1, 3));          # the quick cut opens the seams of the paint: there were holes at his hip, and his boots ran to a point
        say('level of', p.name, len(q), len(mid[-1]), len(away[-1]))
    CLOTH[:] = [np.concatenate(clf).astype(np.uint32).ravel()] if clf else [np.zeros(0, np.uint32)]; return [T.ravel().astype(np.uint32), np.concatenate(mid+clm).astype(np.uint32).ravel(), np.concatenate(away).astype(np.uint32).ravel()]
def shade1(parts):
    shade0(parts)
    for p in parts:
        if hasattr(p, 'low'): p.ao, p.occ, p.ridge = .50+.50*p.soften(p.ao, 3), .50+.50*p.soften(p.occ, 3), .4*p.soften(p.ridge, 2)          # the folds are painted: only a soft shade on top
        if hasattr(p, 'piece'): p.ao, p.occ, p.ridge = .62+.38*p.ao, .62+.38*p.occ, 0*p.ridge          # the gauntlets come worn and shaded already
        if p.name in ('coat_top', 'chest', 'skull'): p.ao, p.occ = .30+.70*p.ao, .30+.70*p.occ          # and most of the shade of coat and face is in the painting
        if p.name == 'coat_top': t = .80*step(np.abs(p.P[:, 0]), .28, .34)*(p.kind != 3); p.ao, p.occ = np.maximum(p.ao, t), np.maximum(p.occ, t)          # the plates cover the sleeves only as long as he holds his arms out
        if p.name in ('coat', 'coat_top'): t = .95*step(p.P[:, 1], 1.05, 1.13)*step(p.P[:, 1], 1.27, 1.20); p.ao, p.occ = np.maximum(p.ao, t), np.maximum(p.occ, t)          # no shade where the skirts come out from under the coat
figure.warp, figure.reduce, figure.unwrap, figure.chainlods, figure.shade = warp1, reduce1, unwrap1, lods1, shade1
def rims(rec):
    """the thickness of the cloth, seen from its edge: a narrow band from the outer side to the inner one, in the colour of the edge"""
    for name, (p, q) in SOFT.items():
        i = [r.name for r in F.parts].index(name); T = tris_of(rec['lods'][0]); T = T[rec['who'][T[:, 0]] == i]; e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); _, inv, cn = np.unique(np.sort(e, 1), axis=0, return_inverse=True, return_counts=True); e = e[cn[inv.ravel()] == 1]; V, N = rec['V'], rec['N']; a, d = e.T; t = p.cloth.thick; out = unit(np.cross(V[d]-V[a], N[a]+N[d])); n0 = len(V); k = len(e)
        ix = np.concatenate([a, d, a, d]); add = dict(V=np.concatenate([V[a], V[d], V[a]-N[a]*t, V[d]-N[d]*t]), N=np.tile(out, (4, 1)), U=rec['U'][ix], bi=rec['bi'][ix], bw=rec['bw'][ix], ao=rec['ao'][ix], who=rec['who'][ix]); rec.update({m: np.concatenate([rec[m], add[m].astype(rec[m].dtype)]) for m in add}); j = np.arange(k); A0, D0, A1, D1 = n0+j, n0+k+j, n0+2*k+j, n0+3*k+j; T2 = np.concatenate([np.stack([D0, A0, A1], 1), np.stack([D0, A1, D1], 1)]); v = rec['V'][T2]; w = (np.cross(v[:, 1]-v[:, 0], v[:, 2]-v[:, 0])*rec['N'][T2[:, 0]]).sum(1) < 0; T2[w] = T2[w][:, ::-1]; rec['lods'][0] = np.concatenate([rec['lods'][0], T2.astype(np.uint32).ravel()]); say(name, 'edge', len(T2), 'triangles')
def ease(rec, name, box, rounds, weld, k=.6):
    """on the finished points: inside the box the weights of a part run into each other over about 15 cm, so that nothing is drawn out into strands where two bones meet"""
    from scipy.sparse import coo_matrix
    i = [p.name for p in F.parts].index(name); T = tris_of(rec['lods'][0]).astype(int); T = T[rec['who'][T[:, 0]] == i]; V = rec['V']; pt = np.nonzero(rec['who'] == i)[0]; _, first, inv = np.unique(np.round(V, 4) if weld else np.arange(len(V))[:, None], axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); f = inv[T]; e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); m = len(first); L = coo_matrix((np.ones(len(e)), e.T), shape=(m, m)).tocsr(); L = ((L+L.T) > 0).astype(float); d = np.asarray(L.sum(1)).ravel(); W = np.zeros((m, len(ALL()))); n = np.bincount(inv[pt], minlength=m); np.add.at(W, (inv[pt][:, None], rec['bi'][pt].astype(int)), rec['bw'][pt].astype(float)); W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
    y, x = V[first][:, 1], np.abs(V[first][:, 0]); y0, y1, x1 = box; s = (k*step(y, y0, y0+.04)*step(y, y1, y1-.04)*step(x, x1+.02, x1-.02)*(d > 0)*(n > 0))[:, None]
    for _ in range(rounds): W += s*((L@W)/np.maximum(d, 1)[:, None]-W)
    q = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, q, 1); w /= np.maximum(w.sum(1, keepdims=True), 1e-9); one = rec['bw'][pt].astype(float).sum(1).mean(); rec['bi'][pt] = q[inv[pt]].astype(rec['bi'].dtype); rec['bw'][pt] = (w[inv[pt]]*one).astype(rec['bw'].dtype)
def firm(rec, name, box, rounds, share, low=(1, 1, 1, 1), lining=None):
    """cloth gives only so far: two neighbours may hang on the bones only as differently as their distance allows (`share` a metre, less towards the hem, where a bent knee swings them furthest apart). Whatever differs more moves together, everything else stays as it was"""
    V, who, T = np.asarray(rec['V'], float), np.asarray(rec['who']), tris_of(rec['lods'][0]).astype(int); parts, bones = [p.name for p in F.parts], list(rec['names']); T = T[who[T[:, 0]] == parts.index(name)]; pt = np.unique(T); bi, bw = np.array(rec['bi']), np.array(rec['bw']); one = bw[pt].astype(float).sum(1).mean(); left = np.array([(b[:-1] if b[-1].isdigit() else b).endswith('l')*1.-(b[:-1] if b[-1].isdigit() else b).endswith('r') for b in bones]); half = lambda i: np.sign((bw[i].astype(float)*left[bi[i].astype(int)]).sum(1).round(2))*(V[i, 1] < 1.1)
    _, first, inv = np.unique(np.c_[np.round(V[pt], 4), half(pt)], axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); to = np.zeros(len(V), int); to[pt] = inv; f = to[T]; e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); a, b = np.unique(np.sort(e[e[:, 0] != e[:, 1]], 1), axis=0).T; X = V[pt][first]; m = len(first); W = np.zeros((m, len(bones))); np.add.at(W, (inv[:, None], bi[pt].astype(int)), bw[pt].astype(float)); W /= W.sum(1, keepdims=True)
    y0, y1, x0, x1 = box; y, x = X[:, 1], np.abs(X[:, 0]); s = 1.6*(step(y, y0-.04, y0)*step(y, y1+.04, y1)*step(x, x1+.03, x1-.01)*step(x, x0-.03, x0+.01))[:, None]; may = share*np.maximum(np.linalg.norm(X[a]-X[b], axis=1), .008)*interp(.5*(y[a]+y[b]), [.23, .45, .66, .95], low); size = lambda d: .5*np.abs(d).sum(1); before = int((size(W[a]-W[b]) > may*1.05).sum())
    for _ in range(rounds): d = W[a]-W[b]; o = size(d); c = np.where(o > may, .5*(1-may/np.maximum(o, 1e-9)), 0); n = np.bincount(a, c > 0, m)+np.bincount(b, c > 0, m); g = np.zeros_like(W); np.add.at(g, a, -d*c[:, None]); np.add.at(g, b, d*c[:, None]); W += s*g/np.maximum(n, 1)[:, None]
    p = np.argsort(-W, 1)[:, :5]; w = np.maximum(np.take_along_axis(W, p, 1), 1e-12); w = w[:, :4]*(1-(w[:, 4:]/w[:, :4])**3); w *= one/w.sum(1, keepdims=True); p = p[:, :4]          # four bones a point: the fifth goes out softly
    for i, j in [(pt, inv)]+([(lambda i: (i, cKDTree(np.c_[X, half(pt)[first]]).query(np.c_[V[i], half(i)])[1]))(np.nonzero(who == parts.index(lining))[0])] if lining else []): bi[i], bw[i] = p[j].astype(bi.dtype), w[j].astype(bw.dtype)
    rec['bi'], rec['bw'] = bi, bw; say(name, 'gives less: neighbours that hung too differently', before, 'of', len(a), ', now', int((size(W[a]-W[b]) > may*1.05).sum()))
def repaint(rec, name, level):
    """the cut goes across the edges of the picture; where a part shows a wrong piece of it, it is laid anew"""
    i = [p.name for p in F.parts].index(name); near, T = tris_of(rec['lods'][0]), tris_of(rec['lods'][level]); a, b = rec['who'][near[:, 0]] == i, rec['who'][T[:, 0]] == i; keep = rec['lods'][0], T[~b]; rec['lods'][0], rec['lods'][level] = near[a].astype(np.uint32).ravel(), T[b].astype(np.uint32).ravel(); relay(rec, torn(rec, level)[0], say, 20000, level); rec['lods'][level] = np.concatenate([keep[1].astype(np.uint32).ravel(), rec['lods'][level]]); rec['lods'][0] = keep[0]
def calculated(rec, p, T):
    if not hasattr(p, 'own'): return np.zeros(len(T), bool)
    k = np.append(rec['piece'], np.full(len(rec['V'])-len(rec['piece']), -1)); return np.isin(k[T[:, 0]], np.unique(p.piece[p.own]))
def mend(rec, level, much=36, spot=.09, many=40000, only=None):
    """only the few triangles that show quite another piece of the picture than belongs there (a black one on his forehead) are laid anew, all the others keep their fine paint"""
    done = []; g = np.array([[(i+1/3)/9, (j+1/3)/9] for i in range(9) for j in range(9-i)]); g = np.concatenate([1-g.sum(1, keepdims=True), g], 1)
    for i, p in enumerate(F.parts):
        if hasattr(p, 'low') or p.name in ('weapon', 'eyes', 'vault') or only and p.name not in only: continue
        V, U, tex = np.asarray(rec['V'], np.float32), np.asarray(rec['U'], np.float32), rec['tex']; near, T = tris_of(rec['lods'][0]), tris_of(rec['lods'][level]); n_, t_ = near[rec['who'][near[:, 0]] == i], np.nonzero((rec['who'][T[:, 0]] == i) & ~calculated(rec, p, T))[0]; f = T[t_]; _, n, _, a = shape(V, U, n_); rng = np.random.default_rng(1); j = rng.choice(len(n_), many, p=a/a.sum()); b = rng.dirichlet((1, 1, 1), many)[..., None]; tree = cKDTree(np.concatenate([(V[n_[j]]*b).sum(1), n[j]*.04], 1)); C = show(tex, (U[n_[j]]*b).sum(1))
        q = np.einsum('gk,fkc->fgc', g, V[f]); c = C[tree.query(np.concatenate([q, np.repeat(shape(V, U, f)[1][:, None]*.04, len(g), 1)], 2), k=9)[1]]; got = show(tex, np.einsum('gk,fkc->fgc', g, U[f])); bad = np.linalg.norm(got.mean(1)-np.median(c, 2).mean(1), axis=1) > much; c, l = c.mean(-1), got.mean(-1); bad |= (np.maximum(c.min(2)-l, l-c.max(2)) > 45).mean(1) > spot
        if bad.any(): rec['lods'][0], rec['lods'][level] = n_.astype(np.uint32).ravel(), f[bad].astype(np.uint32).ravel(); relay(rec, None, lambda *a: 0, 20000, level); T[t_[bad]] = tris_of(rec['lods'][level]); rec['lods'][0], rec['lods'][level] = near.astype(np.uint32).ravel(), T.astype(np.uint32).ravel()
        done.append(f'{p.name} {int(bad.sum())}')
    say('laid anew:', ', '.join(done))
def plain(rec, level, limit=16, many=60000):
    """a triangle of one plain colour is a splinter in a fine painting. Where one of the pieces of picture around it can be drawn across it, it takes that, even if a line then lies some millimetres beside its place"""
    from scipy.sparse import coo_matrix; done = []; g = np.array([[(i+1/3)/9, (j+1/3)/9] for i in range(9) for j in range(9-i)]); g = np.concatenate([1-g.sum(1, keepdims=True), g], 1); size = lambda a, b: np.linalg.norm(np.cross(np.pad(a, ((0, 0), (0, 3-a.shape[1]))), np.pad(b, ((0, 0), (0, 3-b.shape[1])))), axis=1)
    for i, p in enumerate(F.parts):
        if hasattr(p, 'low') or p.name in ('weapon', 'eyes', 'vault'): continue
        V, U, N, tex = np.asarray(rec['V'], np.float32), np.asarray(rec['U'], np.float32).copy(), np.asarray(rec['N'], np.float32), rec['tex']; near, T = tris_of(rec['lods'][0]), tris_of(rec['lods'][level]); n_, f = near[rec['who'][near[:, 0]] == i], T[rec['who'][T[:, 0]] == i]; f = f[np.ptp(U[f], axis=1).max(1) < 1e-6]
        if not len(f): continue
        k = np.unique(n_); to = np.zeros(len(V), int); to[k] = np.arange(len(k)); e = to[np.concatenate([n_[:, [0, 1]], n_[:, [1, 2]]])]; chart = np.zeros(len(V), int); chart[k] = connected_components(coo_matrix((np.ones(len(e)), e.T), shape=(len(k),)*2), directed=False)[1]; _, n, _, a = shape(V, U, n_); fine = np.sqrt(size(U[n_[:, 1]]-U[n_[:, 0]], U[n_[:, 2]]-U[n_[:, 0]])/np.maximum(2*a, 1e-12)); fine = np.array([np.median(fine[chart[n_[:, 0]] == c]) for c in range(chart[k].max()+1)])
        rng = np.random.default_rng(1); j = rng.choice(len(n_), many, p=a/a.sum()); b = rng.dirichlet((1, 1, 1), many)[..., None]; tree = cKDTree(np.concatenate([(V[n_[j]]*b).sum(1), n[j]*.04], 1)); C = show(tex, (U[n_[j]]*b).sum(1)); vt = cKDTree(np.concatenate([V[k], N[k]*.03], 1)); fn = shape(V, U, f)[1]; new = 0
        for t, m in zip(f, fn):
            X = g@V[t]; mid = V[t].mean(0); c = C[tree.query(np.concatenate([X, np.tile(m*.04, (len(g), 1))], 1), k=9)[1]]; lo, hi, want = c.min(1), c.max(1), np.median(c, 1); ids = k[vt.query(np.concatenate([mid, m*.03]), k=min(60, len(k)))[1]]; ax = unit(V[t[1]]-V[t[0]]); ay = np.cross(m, ax); y = V[t]-mid; Y = np.stack([y@ax, y@ay, np.ones(3)], 1); r = max(np.linalg.norm(y, axis=1).max(), .01); big = size(V[t[1]][None]-V[t[0]], V[t[2]][None]-V[t[0]])[0]; best = None
            for h in np.unique(chart[ids[:40]]):
                s = ids[chart[ids] == h]
                if len(s) < 4: continue
                x = V[s]-mid; w = (np.exp(-(np.linalg.norm(x, axis=1)/r)**2)+1e-3)[:, None]; G = np.stack([x@ax, x@ay, np.ones(len(s))], 1)*w
                if np.linalg.cond(G) > 1e3: continue
                uv = Y@np.linalg.lstsq(G, U[s]*w, rcond=None)[0]; q = np.sqrt(size((uv[1]-uv[0])[None], (uv[2]-uv[0])[None])[0]/max(big, 1e-12))/fine[h]
                if uv.min() < 0 or uv.max() > 1 or not .5 < q < 2: continue
                got = show(tex, g@uv); off = np.linalg.norm(np.maximum(lo-got, 0)+np.maximum(got-hi, 0), axis=1).mean(); all_ = off+.12*np.linalg.norm(got-want, axis=1).mean()
                if off < limit and (best is None or all_ < best[0]): best = all_, uv
            if best: U[t] = best[1]; new += 1
        rec['U'] = U; done.append(f'{p.name} {new} of {len(f)}')
    say('plain ones that take a piece of the picture:', ', '.join(done))
def heels(rec, more=.8, round_=(.8, 2.2), knee=(.82, .48), hem=(.66, .16)):
    """below the knee the coat goes along with the calf at the sides and behind, not with the thigh: or the heel that swings up behind him while he runs comes right through the cloth. Its edges and its lining take what the cloth beside them has, on their own side of the slit"""
    names, bones = [p.name for p in F.parts], list(rec['names']); V, who = np.asarray(rec['V'], float), np.asarray(rec['who']); bi, bw = np.array(rec['bi']), np.array(rec['bw']); out = np.nonzero(np.isin(who, [names.index(n) for n in ('coat', 'coat_in')]))[0]; half = lambda i: (bw[i].astype(float)*np.array([(b[:-1] if b[-1].isdigit() else b).endswith('l')*1.-(b[:-1] if b[-1].isdigit() else b).endswith('r') for b in bones])[bi[i].astype(int)]).sum(1); i = out[who[out] == names.index('coat')]; i = i[np.unique(np.round(np.c_[V[i], np.sign(half(i))], 5), axis=0, return_index=True)[1]]; x, y, z = V[i].T; side = half(i); one = bw[i].astype(float).sum(1).mean(); r = np.arange(len(i)); W = np.zeros((len(i), len(bones))); np.add.at(W, (r[:, None], bi[i].astype(int)), bw[i].astype(float)); W /= W.sum(1, keepdims=True)
    a = np.arctan2(np.abs(x), z+.03); back = step(a, *round_); low = step(y, *knee)*back; thigh, calf = [np.where(side > 0, bones.index(b+'_l'), bones.index(b+'_r')) for b in ('thigh', 'calf')]; t = W[r, thigh]*low; W[r, thigh] -= t; W[r, calf] += t; t = more*step(y, *hem)*back; W *= (1-t)[:, None]; W[r, calf] += t; t = step(np.minimum(W[r, thigh], W[r, calf]), 0, .06)
    for c in ('coFl', 'coFr', 'coBl', 'coBr'):          # a point can hang on four bones only: where thigh and calf meet, the links of a chain go together
        for k in '02': q = W[:, bones.index(c+k)]*t; W[:, bones.index(c+k)] -= q; W[:, bones.index(c+'1')] += q
    p = np.argsort(-W, 1)[:, :5]; w = np.maximum(np.take_along_axis(W, p, 1), 1e-12); w = w[:, :4]*(1-(w[:, 4:]/w[:, :4])**3); w *= one/w.sum(1, keepdims=True); j = cKDTree(np.c_[V[i], np.sign(side)]).query(np.c_[V[out], np.sign(half(out))])[1]; bi[out] = p[j, :4].astype(bi.dtype); bw[out] = w[j].astype(bw.dtype); rec['bi'], rec['bw'] = bi, bw; say('his heels lift the coat:', int((t > .1).sum()), 'of', len(i), 'places')          # four bones a point: the fifth goes out softly, or the hem gets teeth
def tuck(rec, deep=(.024, .036), cone=.60):
    """the coarser plates are flatter than the fine ones, and blue corners of the shoulder came through the steel: there the cloth lies deeper wherever the plates cover it. New points, the near version keeps its own"""
    names = [p.name for p in F.parts]; ct, pl = names.index('coat_top'), names.index('plates'); P = tris_of(rec['lods'][0]); P = np.asarray(rec['V'], np.float32)[P[np.asarray(rec['who'])[P[:, 0]] == pl]]; a, e, f = P[:, 0], P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]; i = np.arange(24)+.5; c = 1-(1-cone)*i/24; w = i*np.pi*(3-5**.5); fan = np.stack([np.cos(w)*(1-c*c)**.5, np.sin(w)*(1-c*c)**.5, c], 1).astype(np.float32)
    for level, d in zip((1, 2), deep):
        T, V, N = tris_of(rec['lods'][level]).copy(), np.asarray(rec['V'], np.float32), np.asarray(rec['N'], np.float32); own = np.asarray(rec['who'])[T[:, 0]] == ct; u = np.unique(T[own]); u = u[(np.abs(V[u, 0]) > .12) & (V[u, 1] > 1.5)]; n = unit(N[u]); s = unit(np.cross(n, np.where(np.abs(n[:, 1:2]) < .8, v3(0, 1, 0)[None], v3(1, 0, 0)[None]))); D = np.einsum('rk,ukc->urc', fan, np.stack([s, np.cross(n, s), n], 1)).astype(np.float32); o = (V[u]-n*.02).astype(np.float32); hit = np.zeros((len(u), 24), bool)
        for k in range(24): h = np.cross(D[:, k][:, None], f[None]); det = (h*e[None]).sum(-1); det = np.where(np.abs(det) < 1e-12, 1e-12, det); q = o[:, None]-a[None]; x = (q*h).sum(-1)/det; r = np.cross(q, e[None]); y = (D[:, k][:, None]*r).sum(-1)/det; t = (f[None]*r).sum(-1)/det; hit[:, k] = ((x >= 0) & (y >= 0) & (x+y <= 1) & (t > 0) & (t < .14)).any(1)
        m = step(hit.mean(1), .60, .95); on = m > .02; u, m, n = u[on], m[on], n[on]; to = np.arange(len(V)); to[u] = len(V)+np.arange(len(u)); add = {k: rec[k][u] for k in ('V', 'N', 'U', 'bi', 'bw', 'ao', 'who')}; add['V'] = V[u]-n*(m*d)[:, None]; rec.update({k: np.concatenate([rec[k], add[k].astype(rec[k].dtype)]) for k in add}); T[own] = to[T[own]]; rec['lods'][level] = T.astype(np.uint32).ravel(); say('cloth deeper under the plates, level', level, ':', len(u), 'points')
def lap(rec, up=.062, zc=-.03):
    """far away the few triangles of the coat end ragged above the skirts, and one looked through him at the hip: there the skirts begin higher, close under the coat"""
    names = [p.name for p in F.parts]; V = rec['V']; own = lambda n: rec['who'] == names.index(n); at = lambda P: np.arctan2(P[:, 0], P[:, 2]-zc); T = tris_of(rec['lods'][2]); k = np.unique(T[own('coat')[T[:, 0]]]); k = k[V[k, 1] > TOPY-.012]; c = V[own('coat_top') & (np.abs(V[:, 1]-TOPY-up) < .016)]; r, a = hyp(c[:, 0], c[:, 2]-zc), at(c); b = at(V[k])
    R = np.array([r[np.abs((a-q+np.pi) % (2*np.pi)-np.pi) < .16].max(initial=0) for q in b]); r0 = hyp(V[k, 0], V[k, 2]-zc); R = np.where(R > 0, np.minimum(R-.003-.0085*(V[k, 2] < -.05), r0+.004), r0*.97);          # behind, the belt stays in front
    P = np.stack([np.sin(b)*R, V[k, 1]+up, np.cos(b)*R+zc], 1).astype(np.float32); n0 = len(V); add = {m: rec[m][k] for m in ('N', 'U', 'bi', 'bw', 'ao', 'who')}; add['V'] = P; rec.update({m: np.concatenate([rec[m], add[m].astype(rec[m].dtype)]) for m in add})
    to = np.arange(n0+len(k)); to[k] = n0+np.arange(len(k)); s = own('coat')[T[:, 0]] if len(T) else []; T[s] = to[T[s]]; rec['lods'][2] = T.astype(np.uint32).ravel(); say('far skirts begin higher:', len(k), 'points')
def calm(rec, up=.20):
    """where the skirts come out from under the coat both look the same way, or the light draws a line across his hip"""
    names = [p.name for p in F.parts]; V, N = rec['V'].astype(float), rec['N'].astype(float); y = V[:, 1]; low = (rec['who'] == names.index('coat_top')) & (y < 1.29) & (np.abs(V[:, 0]) < .32); i = np.nonzero(low)[0]; P = V[i]; d = lambda q: BB.torso(P+q)-BB.torso(P-q); n = unit(np.stack([d(v3(.004, 0, 0)), 0*P[:, 0], d(v3(0, 0, .004))], 1)); out = BB.torso(P) > -.016
    rim = out & (N[i, 1] < -.15) & (P[:, 1] < 1.195); m = np.where(rim[:, None], n, N[i]); m[:, 1] += up*step(P[:, 1], 1.29, 1.19)*(out & ((m*n).sum(1) > .3)); N[i] = unit(m); j = np.nonzero((rec['who'] == names.index('coat')) & (y > 1.12))[0]; m = N[j]; g = np.minimum(m[:, 1], up); s = hyp(m[:, 0], m[:, 2]); k = np.sqrt(1-g*g)/np.maximum(s, 1e-6); N[j] = np.stack([m[:, 0]*k, g, m[:, 2]*k], 1); rec['N'] = N.astype(rec['N'].dtype); say('one light at the hip:', int(rim.sum()), 'points of the edge,', len(i), 'above,', len(j), 'below')
def lights(rec):
    """far away his two cold lights are two small discs right in the sockets: the balls would lie behind the few triangles of the skull there"""
    names = [p.name for p in F.parts]; e, s = names.index('eyes'), names.index('skull'); t = rec['tex']; h, w = t.shape[:2]; k = np.unique(tris_of(rec['lods'][0])); o = k[rec['who'][k] == e]; k = k[rec['who'][k] == s]; c = t[np.clip((rec['U'][o, 1]*h).astype(int), 0, h-1), np.clip((rec['U'][o, 0]*w).astype(int), 0, w-1)].astype(float); o = o[c[:, 3].argmax()]; j = k[np.linalg.norm(rec['V'][k]-v3(*LAMP[:3]), axis=1).argmin()]          # they take the colour of the lights themselves and the bone of the skull
    a = np.arange(6)*np.pi/3; V = np.concatenate([np.stack([g*LAMP[0]+np.r_[0, np.cos(a)]*.0085, LAMP[1]+np.r_[0, np.sin(a)]*.0085, np.full(7, .0680)], 1) for g in SG.values()]); n0 = len(rec['V']); ix = np.full(14, j); add = dict(V=V.astype(np.float32), N=np.tile(np.float32([0, 0, 1]), (14, 1)), U=rec['U'][np.full(14, o)], bi=rec['bi'][ix], bw=rec['bw'][ix], ao=np.ones(14, np.float32), who=np.full(14, e)); rec.update({m: np.concatenate([rec[m], add[m].astype(rec[m].dtype)]) for m in add})
    T = tris_of(rec['lods'][2]); T = T[rec['who'][T[:, 0]] != e]; d = np.concatenate([np.stack([np.zeros(6, int), 1+np.arange(6), 1+(np.arange(6)+1) % 6], 1)+n0+7*i for i in (0, 1)]); rec['lods'][2] = np.concatenate([T, d]).astype(np.uint32).ravel(); say('far lights: colour', t[int(rec['U'][o, 1]*h), int(rec['U'][o, 0]*w)])
def finish(light, meta, size=2048):
    rec = F.finish(size=size, light=light, meta=meta); near = rec['lods'][0]; rec['piece'] = np.full(len(rec['V']), -1, np.int16); rec['pieces'] = {p.name: p.names for p in F.parts if hasattr(p, 'piece')}; rec['spare'] = np.array(SPARE[1]); at = np.append(0, np.cumsum([len(u) for _, u, _ in kept]))
    for i, (p, u, _) in enumerate(kept):
        if hasattr(p, 'piece'): k = np.nonzero((back_[1] >= at[i]) & (back_[1] < at[i+1]))[0]; rec['piece'][k] = p.piece[u[back_[1][k]-at[i]]]          # which ring, plate or ball a point belongs to: gauntlets/dress.py paints by it
    ease(rec, 'coat_top', (1.22, 1.88, .60), 14, True); firm(rec, 'coat_top', (1.30, 1.92, .16, .42), 80, 3.5); ease(rec, 'legs', (.80, 1.12, .30), 8, True); [ease(rec, n, (.10, 1.12, .90), 20, False) for n in ('coat', 'coat_in')]; say('weights eased'); who = rec['who'][tris_of(near)[:, 0]]; soft = np.isin(who, [i for i, p in enumerate(F.parts) if hasattr(p, 'low')]); rec['lods'][0] = tris_of(near)[~soft].astype(np.uint32).ravel(); relay(rec, torn(rec)[0], say); rec['lods'][0] = near; rec['lods'][2] = np.concatenate([rec['lods'][2], CLOTH[0]]).astype(np.uint32); repaint(rec, 'neck', 1); mend(rec, 1, only=('coat_top', 'chest', 'plates', 'legs', 'neck', 'skull')); mend(rec, 2, only=('legs', 'chest', 'plates', 'coat_top', 'neck')); [mend(rec, l, 60, .3, only=('glove_l', 'glove_r')) for l in (1, 2)]; plain(rec, 1); tuck(rec); heels(rec); firm(rec, 'coat', (.10, 1.12, 0, .90), 300, 3.5, (.7, .8, 1, 1), 'coat_in'); calm(rec); lap(rec); lights(rec)
    rims(rec); pickle.dump(rec, open(f'{figure._P.OUT}/bones.pkl', 'wb')); say('levels', [len(l)//3 for l in rec['lods']], 'points', len(rec['V']), 'bones', len(rec['names'])); return rec
# ==== 1 his joints, and what is solid: coat, breast, shoulder plates, legs. All of it stands in metres already, 2.2 to the top of the skull; only the arms, painted a little lower than his shoulders, are straightened
TOPY, HEM, SLIT, SKULL, EYE, LAMP, OWN = 1.206, .232, .955, .250, 2.06, (.0400, 2.0605, .0447, .0030), .775          # LAMP: the two lights: x, height, depth, radius. OWN: how big his gauntlets are in his own eyes
F = Figure('bones', 2.2, 'm'); J = {k: v.copy() for k, v in F.R.items() if k in BONES[:6]}; J['neck_01'], J['Head'] = v3(0, 1.80, -.050), v3(0, 1.965, -.036); D = {k: v.copy() for k, v in J.items()}
for s, g in SG.items():
    for n, v in dict(clavicle=(.042, 1.722, .020), upperarm=(.2347, 1.705, -.058), lowerarm=(.5414, 1.668, -.061), hand=(.8348, 1.667, -.061), knuckle=(.930, 1.667, -.061), thigh=(BL.HIPX, 1.187, -.064), calf=(BL.HIPX, .662, -.039), foot=(BL.HIPX, .106, -.094), ball=(BL.HIPX, .018, .075)).items(): J[f'{n}_{s}'] = v3(*v)*[g, 1, 1]; D[f'{n}_{s}'] = J[f'{n}_{s}'].copy()
    for a, c in (('upperarm', 'lowerarm'), ('lowerarm', 'hand')): D[f'{c}_{s}'] = D[f'{a}_{s}']+unit((F.R[c]-F.R[a])*v3(g, 1, 1))*np.linalg.norm(J[f'{c}_{s}']-J[f'{a}_{s}'])
F.Js, F.D = J, D; F.bone('nape', 'spine_03', D['neck_01']); pics = BB.Pictures(); base_ = .65*of('pelvis')+.35*of('spine_01')          # nape: the collar stands still behind the skull and leaves with it in his own eyes
def solid(name, V, T, kind, brush, tris, texel, level, spec=1.): N = BS.normals(V, T); c, ro, me = brush(V, N, kind, pics); p = made(name, V, T, c, ro, me, tris=tris, texel=texel, N=N, spec=spec); p.kind, p.brush = kind, brush; LEVEL[name] = level; return p
trunk = lambda y: (lambda h: h[:, :1]*base_+h[:, 1:2]*of('spine_02')+h[:, 2:]*of('spine_03'))(hats(y, [1.385, 1.445, 1.530]))
SH = BB.build(quick=figure.QUICK); co = solid('coat_top', *SH['coat'], BB.paint_coat, 2450, 1., (1060, 360)); ch = solid('chest', *SH['chest'], BB.paint_chest, 1700, 1.5, (520, 190)); pl = solid('plates', *SH['plates'], BB.paint_plates, 1560, 1.5, (610, 170))
for p in (co, ch, pl): p.W = F.bind(p.S); p.P = F.move(p.S, p.W); p.W = wide(p.W)
arm_ = [ALL().index(f'{k}_{s}') for k in ('clavicle', 'upperarm', 'lowerarm', 'hand') for s in 'lr']; W = np.zeros_like(co.W); W[:, arm_] = co.W[:, arm_]; co.W = (W+(1-W.sum(1, keepdims=True))*trunk(co.S[:, 1])).astype(np.float32); ch.W = trunk(ch.S[:, 1]).astype(np.float32)
for p, m in ((pl, np.ones(len(pl.S))), (co, step(np.abs(co.S[:, 0]), .150, .190)*step(np.abs(co.S[:, 0]), .440, .370)*step(BB.inside(np.abs(co.S[:, 0]), co.S[:, 1], BB.UNDER), .012, -.012))):          # the plates ride on the collarbone and only lean with the arm, and the cloth right under them goes along
    x = p.S[:, 0]; lean = .50*step(np.abs(x), .235, .40)*(1 if p is co else p.kind < 3)
    for s, g in SG.items(): give(p, m*(x*g > 0), (1-lean)[:, None]*of('clavicle_'+s)+lean[:, None]*of('upperarm_'+s))
spread(co, step(co.S[:, 1], 1.50, 1.60), 3 if figure.QUICK else 6)
lg = solid('legs', *BL.build(.0048 if figure.QUICK else .0032), BL.paint, 1050, .9, (420, 150)); h_ = BL.share(lg.S); lg.W = h_[:, :1]*of('pelvis')+sum((lg.S[:, 0]*g > 0)[:, None]*(h_[:, 1:2]*of('thigh_'+s)+h_[:, 2:3]*of('calf_'+s)+h_[:, 3:4]*of('foot_'+s)+h_[:, 4:]*of('ball_'+s)) for s, g in SG.items())
# ==== 2 cloth: the collar and the small dark one inside it, the skirts, the panel and the end of the belt in front of them
for c in (BB.collar(pics), BB.stand()):
    for p in drape(c, 1.5, 1.4): p.W = np.tile(of('nape'), (len(p.S), 1))
C_ = BC.Coat(*BB.skirts(), -.03, *([(y, g*x) for y, x in ((1.21, .120), (1.0, .137), (.80, .146), (.50, .158), (.22, .168))] for g in (1, -1)), TOPY, HEM, SLIT, slim=1., flatter=1., deeper=1.); C_.look = BB.look_skirt(pics); C_.cloth.P = BB.meet(C_.cloth.P); say('skirts: columns on folds', C_.crests)
def ornament(x, y):
    """the panel as it was approved. Where the strap lies on it in the picture, the other half is mirrored"""
    m = step(x, -.030, -.040)*step(y, .600, .612); return pics.front(np.where(m > .5, -x, x), y), np.full(len(x), .96)
z0 = ((1.24, .118), (1.10, .140), (.80, .160), (.40, .176)); hang_ = lambda x, y: interp(-np.asarray(y, float), [-q[0] for q in z0], [q[1] for q in z0])
ct, ci = drape(C_.cloth, 1., .5); pn, pi_ = drape(BC.panel(z=z0, look=ornament), 1.5, .4); st, si = drape(BC.strap(top=1.275, tip=.619, x=-.064, wide=.0200, lay=hang_, look=lambda u, y: (pics.front(interp(-y, [-1.27, -1.10, -.95, -.80, -.66, -.60], [-.0635, -.0655, -.069, -.0748, -.077, -.075])+u*1.1, y), step(y, .600, .612)*.95)), 1.4, .4)
# ==== 3 what swings
nr, nc = C_.cloth.P.shape[:2]; W_ = np.r_[C_.H[0], C_.H[1][::-1]]; side = np.r_[np.ones(C_.mid_), -np.ones(nc-C_.mid_)]; yy = C_.top-C_.cloth.V
def spot(sg, w, h): j = np.nonzero(side == sg)[0]; j = j[np.abs(W_[j]-w).argmin()]; return np.array([interp(-h, -yy[:, j], C_.cloth.P[:, j, i]) for i in range(3)])
Yk = (1.17, .86, .55, .25); runs = [F.chain('coF'+s, [spot(g, .12, h) for h in Yk], 'pelvis', stiff=.42, drag=.12, grav=1., rad=.060, kind=4) for s, g in SG.items()]+[F.chain('coS'+s, [spot(g, .42, h) for h in (1.15, .25)], 'pelvis', stiff=.40, drag=.16, grav=1.3, rad=.05) for s, g in SG.items()]+[F.chain('coB'+s, [spot(g, .80, h) for h in Yk], 'pelvis', stiff=.34, drag=.18, grav=1.6, rad=.115) for s, g in SG.items()]
y_, w_, sd_ = yy.ravel(), np.tile(W_, nr), np.tile(side, nr); h_ = hats(w_, [.12, .42, .80]); cross = .5*step(w_, .80, 1.)*step(y_, C_.slit-.28, C_.slit); L_ = sd_ > 0; T_ = np.stack([h_[:, 0]*L_, h_[:, 0]*~L_, h_[:, 1]*L_, h_[:, 1]*~L_, np.where(L_, h_[:, 2]*(1-cross), h_[:, 2]*cross), np.where(L_, h_[:, 2]*cross, h_[:, 2]*(1-cross))], 1); down = lambda h: interp(-h, [-1.20, -1.17, -.86, -.55], [-.3, 0, 1, 2])
swing(ct, np.tile(base_, (len(y_), 1)), runs, T_, down(y_))
go = (interp(w_, [0, .12, .30, .55, .80, 1.], [.60, .65, .80, .80, .50, 0])*step(y_, 1.16, .92)*(1-.25*step(y_, .75, .25)))[:, None]; ct.W = ct.W*(1-go)+go*np.where(L_[:, None], of('thigh_l'), of('thigh_r')); ci.W = ct.W          # the coat goes along with his thighs and only the rest of the way swings, or a quick step would put a leg right through it
for p, q in ((pn, pi_), (st, si)): k = .5+.10*np.clip(p.P[:, 0]/.10, -1, 1); swing(p, np.tile(base_, (len(k), 1)), runs[:2], np.stack([k, 1-k], 1), down(p.P[:, 1])); g = (.50*step(p.P[:, 1], 1.16, .92))[:, None]; p.W = p.W*(1-g)+g*(k[:, None]*of('thigh_l')+(1-k)[:, None]*of('thigh_r')); q.W = p.W
# ==== 4 the neck of bare vertebrae, the skull without a jaw, the two cold lights
V, T, c, r, g = BS.Neck((0, 1.745, -.052), (0, 1.990, -.045)).pieces(((0, 1), (2, 3, 4), (5, 6))); p = made('neck', V, T, c*v3(.965, .995, 1.045), r, 0., tris=1050, texel=1.7); p.W = wide(np.concatenate([of('spine_03'), of('neck_01'), of('Head')])[g]); LEVEL['neck'] = (430, 120)          # every vertebra on one bone: they bend against each other, and his skull can leave him without a strand of neck behind it
if os.environ.get('SKULL') != 'made':
    sk = F.add('skull', 'skull.glb', 3500, texel=2.4, bone='Head'); lo, hi = sk.box; place_ = lambda S: (S-[(lo[0]+hi[0])/2, hi[1], (lo[2]+hi[2])/2])*(SKULL/(hi[1]-lo[1]))+v3(-.001, 2.2, -.016); sk.P = place_(sk.S); q = np.abs(sk.P-v3(0, 1.9705, -.0170)); sk.drop((np.abs(q[:, 0]-.0575) < .0105) & (q[:, 1] < .0150) & (q[:, 2] < .0130)); V, stay, vt = BK.hollow(place_(sk.S), sk.F); stay = BK.whole_(V, sk.F, stay); sk.S = (V-place_(np.zeros(3)))/(SKULL/(hi[1]-lo[1])); sk.F, sk.C = sk.F[stay], sk.C[stay]; sk._A = None; sk.drop(np.bincount(sk.F.ravel(), minlength=len(sk.S)) == 0); sk.P = place_(sk.S)          # without the two shreds that hang behind the cheeks, and with a calm vault under it
    solid('vault', *vt, np.zeros(len(vt[0]), int), BK.vault, 110, 1.2, (40, 14)).bone = 'Head'
    sk.views(F.lib, prefix='skull_'); BK.even(sk.pics); sk.thin = True; LEVEL['skull'] = (1680, 300)
else: solid('skull', *BK.build(.0024 if figure.QUICK else .0014), BK.paint, 3200, 2.3, (1150, 340)).bone = 'Head'
ball_ = figure.sphere(26); from scipy.spatial import ConvexHull; hull = ConvexHull(ball_).simplices; hull = np.where((np.einsum('ij,ij->i', ball_[hull[:, 0]], np.cross(ball_[hull[:, 1]]-ball_[hull[:, 0]], ball_[hull[:, 2]]-ball_[hull[:, 0]])) > 0)[:, None], hull, hull[:, ::-1])
seat_ = lambda x: v3(0, 0, .0030)*(np.asarray(x) < 0)[..., None]          # his right socket is 3 mm less deep, and half of its light sat in the bone
V = np.concatenate([ball_*LAMP[3]+v3(g*LAMP[0], LAMP[1], LAMP[2])+seat_(g) for g in (1, -1)]); p = made('eyes', V, np.concatenate([hull, hull+len(ball_)]), np.tile([.62, .84, 1.], (len(V), 1)), .5, 0., tris=2*len(hull), texel=1.2, glow=np.full(len(V), .85)); p.bone = 'Head'; LEVEL['eyes'] = (40, 16)
# ==== 5 the gauntlets, from the other bench
FING = []
def gauntlet(sd):
    g = pickle.load(open(f"{os.environ.get('GLOVES', G)}/glove_{sd}.pkl", 'rb')); h = F.D['hand_'+sd]; V = np.asarray(g['V'], float)+h; names = [f'f_{sd}{i}{k}' for i in range(5) for k in 'ab']; J = np.asarray(g['joints'], float)+h
    for i in range(5): F.bone(names[2*i], 'hand_'+sd, J[2*i]); F.bone(names[2*i+1], names[2*i], J[2*i+1])
    p = made('glove_'+sd, V, np.asarray(g['F']), np.asarray(g['col'])[:, :3], g['rou'], g['met'], int(g.get('tris', 2500)), texel=2.55, glow=g.get('glow'), N=g.get('N')); W = np.zeros((len(V), len(ALL())), np.float32)
    for i, k in enumerate(['lowerarm_'+sd, 'hand_'+sd]+names): W[:, ALL().index(k)] = np.asarray(g['W'])[:, i]
    p.W = W/np.maximum(W.sum(1, keepdims=True), 1e-6); FING.append((sd, names, np.asarray(g['bend'], float))); LEVEL[p.name] = (700, 170)
    p.piece, p.names = np.asarray(g['piece'], int), list(g['names'])
    if 'near' in g: p.near = np.asarray(g['near'], int); p.normals = (lambda m: lambda V, rounds=2: m)(unit(np.asarray(g['N'], float)))          # its few triangles were laid out in rings by whoever made it, and its N is the direction of the big form: rivets and edges are painted
    if 'soft' in g: p.strip, p.own, p.fewer = np.asarray(g['soft'], bool), np.asarray(g['made'], bool), (np.asarray(g['mid'], int), np.asarray(g['far'], int)); p.flat_ = np.where(p.strip[:, None], np.asarray(g['flat'], float)+v3(9*len(F.parts), 0, 0), V)          # what goes round the arm lies in the picture as flat strips and brings its own simpler levels (gauntlets/turned.py)
    if 'base' in g: p.base, p.mr, p.C, p.gl = np.asarray(g['base'], np.float32), np.asarray(g['mr'], np.float32), np.asarray(g['C'], float), np.asarray(g['gl'], np.float32); p.donor = p.glow = None
for s in 'lr': gauntlet(s)
gp = F.D['hand_r']+v3(-.10, -.03, 0); F.bone('weapon', 'hand_r', gp); q = np.array([[0, 0, 0], [.004, 0, 0], [0, .004, 0], [0, 0, .004]]); q = np.concatenate([q, -q])+gp; t_ = np.array([[0, 2, 1], [0, 1, 3], [0, 3, 2], [1, 2, 3]]); wp = made('weapon', q, np.concatenate([t_, t_[:, ::-1]+4]), np.full((8, 3), .1), tris=8, texel=.3); wp.bone = 'weapon'; LEVEL['weapon'] = (8, 8)          # nothing to see: the game wants something that he throws with
# ==== 6 paint and finish
def light(c, q):
    for i, p in enumerate(F.parts):
        k = np.nonzero(q['part'] == i)[0]
        if p.name == 'skull' and not hasattr(p, 'brush'): c[k] = BK.shaded(np.clip(c[k]*BK.TINT, 0, 1), q['P'][k], q['N'][k]); q['shine'][k, 0] *= 1-BK.dark(q['P'][k], q['N'][k])          # what is dark is without any shine, or it still mirrors the sun
        if hasattr(p, 'cloth'): S = q['S'][k]; col, ro, me = p.cloth.paint(S[:, 0], -S[:, 1], p.inner); q['paint'](k, col, me, ro, 1.)
        elif hasattr(p, 'brush'):
            S = q['S'][k]; a = .05*(p.name in ('coat_top', 'plates')); kd = p.kind[cKDTree(np.c_[p.S, p.donorN*a].astype(np.float32)).query(np.c_[S, q['N'][k]*a].astype(np.float32), workers=6)[1]]; kd = BB.sharp(S, kd) if p.name == 'coat_top' else kd; col, ro, me = p.brush(S, q['N'][k], kd, pics)          # thin cloth: the outside must not take what the inside is made of
            q['paint'](k, col, me, ro, 1.)
            if p.name in ('chest', 'vault'): q['shine'][k, 0] *= 1-BB.dark(S, kd) if p.name == 'chest' else .25
            if p.name == 'plates': c[k], q['shine'][k, 0] = BB.old_iron(S, q['N'][k], kd, c[k], q['shine'][k, 0], q['ao'][k].ravel())
        elif hasattr(p, 'gl'):          # the light in the cracks of the gauntlets, from their own picture
            f, a = figure.scatter(p, 1500000, 11); uv = np.einsum('nki,nk->ni', p.C[f], a); h_, w_ = p.gl.shape; v = p.gl[((1-uv[:, 1])*h_).astype(int).clip(0, h_-1), (uv[:, 0]*w_).astype(int).clip(0, w_-1)]; d, j = cKDTree(figure.mix(p.S, p, f, a)).query(q['S'][k], k=4, workers=6); d = 1/np.maximum(d, 1e-5)**2; g = (v[j]*d).sum(1)/d.sum(1); q['gl'][k, 0] = np.where(g > .14, g, 0)
        if p.name in ('coat', 'coat_top'): w = k[~np.isin(kd, (1, 4, 5, 6))] if p.name == 'coat_top' else k; c[w] = BB.calm_wool(c[w])          # wool only: the leather on it stays leather
        if p.name == 'skull': g = BK.glow(q['P'][k]-seat_(q['P'][k][:, 0]), LAMP); c[k] = c[k]*(1-g[:, None])+g[:, None]*v3(.10, .23, .34)          # his two lights lie on the bone close round them, as cold paint: a faint glow would count as a mirror in the game
    return c
names = ALL(); fingers = {sd: [[names.index(n[2*i]), names.index(n[2*i+1]), [round(float(a), 4) for a in B[i][:3]], float(B[i][3]), float(B[i][4])] for i in range(5)] for sd, n, B in FING}
if __name__ == '__main__': finish(light, dict(eye=EYE, weapon='bolt', throw=1, grip=gp.tolist(), tip=(gp+[-.15, 0, 0]).tolist(), fingers=fingers, solid=1, own=dict(s={**{i: [OWN]*3 for i in [I['hand_l'], I['hand_r']]+[names.index(n) for _, ns, _ in FING for n in ns]}, I['lowerarm_l']: [1, OWN, OWN], I['lowerarm_r']: [1, OWN, OWN]})))
