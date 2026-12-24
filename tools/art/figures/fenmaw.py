"""Old Fenmaw, the boss in the river: a walking hill of black stone and bog oak with fire in its cracks, a bare beast skull with two tall horns, four great claws on each hand, and a mossy hump full of the swords and spears that others left in him.
Everything about him is measured on the sculpt in its own units: x to his left, y up from the soles, z forward. U() turns such a place into metres.
gen/fenmaw/how/cells.npz says which rock is which on that sculpt (cell), what each place is made of (kind: 1 stone, 2 bark, 3 moss) and what gets a better piece (off: 1 the first head, 2 and 3 two broken swords; 4 to 6 are the spear shafts, they stay)."""
import sys, os, pickle; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import figure
from figure import *
from far import cut as farcut
from scipy.ndimage import map_coordinates
from scipy.sparse.csgraph import dijkstra
from scipy.sparse.linalg import splu
E22 = np.eye(len(BONES), dtype=np.float32); I = IDX; interp = np.interp; hyp = np.hypot
F = Figure('fenmaw', 3.8, 'm'); F.handy = .4; b = F.body('body.glb', skull=.874, tris=12700); K, DZ = F.k, .06; b.S[:, 2] += DZ-F.dz; F.dz = DZ; b.P = b.S.copy(); b.views(F.lib, trust=(0, 0, .95, 0)); b.weigh()          # only the drawing of his back is laid onto him: its net of fire is better than the sculpt's
U = lambda x, y, z: v3(x*K, y*K, z*K+DZ)
def units(p): return (p-v3(0, 0, DZ))/K
M_ = np.load(F.lib+'/how/cells.npz'); near_, j_ = cKDTree(M_['S']).query(units(b.S)); assert near_.max() < 1e-3; b.id = j_
# ---------------------------------------------------------------- his joints. All limbs already lie the way the motions expect. The spine lies a little behind the middle: he leans back by 23 degrees with both arms up and bends down by 50, and the stones in front and behind should part about equally
F.fit(pelvis=U(0, .280, -.045), spine_01=U(0, .312, -.040), spine_02=U(0, .350, -.040), spine_03=U(0, .390, -.040), neck_01=U(0, .525, .040), Head=U(0, .555, .085), clavicle=U(.045, .525, -.030), upperarm=U(.145, .532, -.040), lowerarm=U(.246, .524, -.0421), hand=U(.366, .508, -.0386), knuckle=U(.440, .508, -.0386), thigh=U(.092, .306, -.025), calf=U(.092, .172, -.0195), foot=U(.092, .050, -.0316), ball=U(.092, .010, .005))
# ---------------------------------------------------------------- small tools
def drop(p, bad):
    """throws points away and keeps what this recipe knows about the others"""
    u = p.drop(bad); p.id = p.id[u]; p.vw = {k: w[u] for k, w in p.vw.items()}; return u
def loops(T):
    """the open edges of a mesh, as closed runs of points, longest first"""
    e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); _, inv, cn = np.unique(np.sort(e, 1), axis=0, return_inverse=True, return_counts=True); nx = {}; out = []
    for a, c in e[cn[inv.ravel()] == 1]: nx.setdefault(a, []).append(c)
    while nx:
        s = next(iter(nx)); l = [s]; cur = s
        while cur in nx:
            n = nx[cur].pop()
            if not nx[cur]: del nx[cur]
            if n == s: break
            l.append(n); cur = n
        out.append(np.array(l))
    return sorted(out, key=lambda l: -len(l))
def mend(p, l, rings, rounds, dent=0, mark=-1):
    """stretches a skin over the open edge l, pushed back by dent metres in the middle. New points get `mark` instead of a place on the sculpt"""
    o, k = len(p.S), len(l); q = np.stack([np.arange(k), np.roll(np.arange(k), -1)], 1); t = np.repeat(np.arange(1, rings)/rings, k)[:, None]; at = lambda j, c: l[c] if j == 0 else o+(j-1)*k+c; T = [np.stack([at(j, q[:, 1]), at(j, q[:, 0]), at(j+1, q[:, 0])], 1) for j in range(rings-1)]+[np.stack([at(j, q[:, 1]), at(j+1, q[:, 0]), at(j+1, q[:, 1])], 1) for j in range(rings-1)]+[np.stack([at(rings-1, q[:, 1]), at(rings-1, q[:, 0]), np.full(k, o+(rings-1)*k)], 1)]
    S = np.concatenate([np.tile(p.S[l], (rings-1, 1))*(1-t)+p.S[l].mean(0)*t, p.S[l].mean(0)[None]]); n = len(S); near = np.r_[np.tile(l, rings-1), l[0]]
    for a in ('col', 'rou', 'met'): setattr(p, a, np.concatenate([getattr(p, a), getattr(p, a)[near]]))
    p.S = np.concatenate([p.S, S]); p.id = np.r_[p.id, np.full(n, mark)]; p.vw = {a: np.r_[w, np.zeros(n, w.dtype)] for a, w in p.vw.items()}; p.F = np.concatenate([p.F]+T); m = sum(len(x) for x in T); p.C = np.concatenate([p.C, np.broadcast_to(p.C[np.nonzero((p.F[:-m] == l[0]).any(1))[0][0], 0], (m, 3, 2))]); p._A = None
    A = p.links()[o:]; d = np.asarray(A.sum(1)).ravel()[:, None]
    for _ in range(rounds): p.S[o:] = A@p.S/d
    for _ in range(3): L, _ = laws(p); p.S[o:] = splu(L[o:, o:].tocsc()).solve(-(L[o:, :o]@p.S[:o]))
    p.S[o:, 2] -= dent*step(cKDTree(p.S[l]).query(p.S[o:])[0], 0, .24); p.P = p.S.copy(); say('mended', k, 'edges at', units(p.S[l].mean(0)[None])[0].round(3))
def laws(p, hold=1.):
    """how strongly neighbouring points hold on to each other (hold: that much more, triangle by triangle), and how much skin each stands for"""
    a = p.S[p.F]; n = len(p.S); ar = np.linalg.norm(np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0]), axis=1); m = np.zeros(n); A = 0
    for i in range(3): j, k = (i+1) % 3, (i+2) % 3; c = np.clip(((a[:, j]-a[:, i])*(a[:, k]-a[:, i])).sum(1)/np.maximum(ar, 1e-9), .05, 20)/2; A = A+sparse.coo_matrix((c*hold, (p.F[:, j], p.F[:, k])), (n, n)); m += np.bincount(p.F[:, i], ar/6, n)
    A = (A+A.T).tocsr(); return sparse.diags(np.asarray(A.sum(1)).ravel())-A, m+1e-9
def settle(p, W, hard, reach, hold):
    """hard points keep their shares; all others stay close to their wish W but hand over evenly. reach: over how many metres a hard piece is felt; the hands are felt over .20 at most, or the elbow follows the wrist"""
    L, m_ = laws(p, hold); f, k = np.nonzero(~hard)[0], np.nonzero(hard)[0]; use = np.nonzero(W.any(0))[0]; hand = np.isin(use, (I['hand_l'], I['hand_r'])); W0 = W.astype(float); W = W0.copy()
    for c, r in ((use[~hand], reach), (use[hand], np.minimum(reach, .20))): m = m_/np.maximum(r, 1e-3)**2; A = (L+sparse.diags(m)).tocsr()[f]; W[f[:, None], c] = splu(A[:, f].tocsc()).solve(m[f, None]*W0[f][:, c]-A[:, k]@W0[k][:, c])
    W = np.clip(W, 0, 1); return (W/W.sum(1, keepdims=True)).astype(np.float32)
def path(p, src, stop=np.inf):
    """the way over the surface to the nearest of the points src, in metres"""
    e = np.concatenate([p.F[:, [0, 1]], p.F[:, [1, 2]], p.F[:, [2, 0]]]); G = sparse.coo_matrix((np.linalg.norm(p.S[e[:, 0]]-p.S[e[:, 1]], axis=1)+1e-7, (e[:, 0], e[:, 1])), (len(p.S),)*2).tocsr(); return dijkstra(G.maximum(G.T), directed=False, indices=src, min_only=True, limit=stop)
# ---------------------------------------------------------------- off with the first head and the two broken swords, and skin over the holes
drop(b, np.isin(M_['off'][b.id], (1, 2, 3))); lab, c = b.pieces(); drop(b, c[lab] < 300)
rim, *rest = [l for l in loops(b.F) if len(l) > 2]; m = cKDTree(M_['S'][M_['off'] == 3]).query(units(b.S[rim]))[0] < .004; rim = np.roll(rim, -np.argmax(np.convolve(np.r_[~m, ~m], np.ones(60), 'valid')[:len(rim)])-30); m = np.nonzero(cKDTree(M_['S'][M_['off'] == 3]).query(units(b.S[rim]))[0] < .004)[0]          # the hole of the sword on his left runs into the hole of the head: parted by one straight line
mend(b, np.r_[rim[m[-1]+1:], rim[:m[0]]], 16, 200, .16, -1); mend(b, rim[m[0]-1:m[-1]+2], 8, 120, 0, -2)
for l in rest: mend(b, l, 7, 120, 0, -2)
new = b.id < 0; cell = np.where(new, -1, M_['cell'][b.id]); kind = np.where(new, np.where(b.id == -2, 3, 2), M_['kind'][b.id]).astype(int); shaft = ~new & (M_['off'][b.id] > 3)
# ---------------------------------------------------------------- who follows which bone
def wish(p):
    """soft shares for places in sculpt units: right for bark and moss, and for stone the row that its middle asks for"""
    x, y, z = p.T; q = np.abs(x); W = np.zeros((len(p), len(BONES)), np.float32); lin = lambda a, d: np.clip((q-a)/(d-a), 0, 1); s = lin(.092, .185)*step(y, .425, .475); u = lin(.125, .240); f = step(q, .228, .268); h = lin(.338, .392)
    for sd, sg in (('l', 1), ('r', -1)): a = s*(x*sg > 0); W[:, I['clavicle_'+sd]] = a*(1-u); W[:, I['upperarm_'+sd]] = a*u*(1-f); W[:, I['lowerarm_'+sd]] = a*u*f*(1-h); W[:, I['hand_'+sd]] = a*u*f*h
    body = 1-s; bk = step(z, .02, -.05); leg = 1-step(y, .272-.012*bk, .322+.030*bk); leg *= 1-(1-step(q, .012, .034))*step(y, .22, .25); L = gate(x, .012); t = step(z, -.055, .020); c = 1-step(y, .130-.045*t, .222-.080*t); ft = 1-step(y, .036, .070); bl = step(z, -.006, .014)*(y < .075)
    for sd, side in (('l', L), ('r', 1-L)): w = body*leg*side; W[:, I['thigh_'+sd]] = w*(1-c); W[:, I['calf_'+sd]] = w*c*(1-ft); W[:, I['foot_'+sd]] = w*c*ft*(1-bl); W[:, I['ball_'+sd]] = w*c*ft*bl
    w = body*(1-leg)
    for a, d, at in (('pelvis', 'spine_01', .327), ('spine_01', 'spine_02', .358), ('spine_02', 'spine_03', .389)): g = gate(y-at, .046); W[:, I[a]] += w*(1-g); w = w*g
    W[:, I['spine_03']] += w; return W/np.maximum(W.sum(1, keepdims=True), 1e-6)
def of(*a): return sum(E22[I[n]]*w for n, w in zip(a[::2], a[1::2]))
q = units(b.S); x, y, z = q.T; ax = np.abs(x); W = wish(q); hs, sa, v = b.hsv(); side = np.where(x > 0, 'l', 'r'); LR = lambda n: np.stack([E22[I[n+'_l']], E22[I[n+'_r']]])[(x < 0).astype(int)]
CLAW = np.isin(cell, (0, 1, 4, 98, 99, 100, 101)); m = np.nonzero(cell == 2)[0]; CLAW[m] = cell[cKDTree(b.S).query(b.S[m]*[-1, 1, 1])[1]] == 99; toe = (y < .066) & (z > -.016) & ((kind == 0) | (sa < .45) & (v > .3)); hump = (y > .50) & (ax < np.where(kind == 3, .080, .110)) | shaft; ny = b.normals(b.S, 1)[:, 1]
hard = np.zeros(len(q), bool); R = W.copy()
def stiff(m, row): hard[m] = True; R[m] = row[m] if np.ndim(row) == 2 else row
slab = kind == 1
stiff(hump & ~new, E22[I['spine_03']]); stiff(np.isin(cell, (28, 67, 61, 37, 71, 27, 42, 60, 81, 23, 29, 76, 52, 33, 43)), E22[I['spine_03']]); stiff(np.isin(cell, (36, 74)), of('spine_02', .5, 'spine_03', .5)); stiff((cell == 34) & (y > .47), E22[I['spine_03']])
stiff((cell == 49) & (ny > -.72), of('spine_01', .2, 'spine_02', .5, 'spine_03', .3)); stiff(np.isin(cell, (40, 63)), of('spine_01', .35, 'spine_02', .35, 'spine_03', .3)); stiff((cell == 48) & (ny < .45) | (cell == 46) & (y < .340), of('pelvis', .65, 'spine_01', .35))          # the ledge between the two big plates in front stays soft: that is where he opens when he leans back
stiff(np.isin(cell, (21, 82)), .75*LR('clavicle')+.25*E22[I['spine_03']])
stiff(np.isin(cell, (12, 92, 90, 11)) & (ax > .25), LR('lowerarm')); stiff(np.isin(cell, (93, 6, 95, 5, 96, 7)) & (ax > .25), .88*LR('lowerarm')+.12*LR('hand')); stiff(np.isin(cell, (91, 10, 9)) & (ax > .25), .75*LR('lowerarm')+.25*LR('hand')); stiff(np.isin(cell, (88, 87, 13, 17, 8, 94)) & slab & (ax > .250), LR('lowerarm')); stiff((cell == 89) & slab & (ax > .25) & (ax < .335), .7*LR('lowerarm')+.3*LR('hand')); stiff(CLAW, LR('hand'))
stiff(np.isin(cell, (24, 66, 22, 84, 64)) & (slab | (y > .15)) & (ax > .052), .9*LR('thigh')+.1*E22[I['pelvis']]); stiff(np.isin(cell, (30, 79)), .72*LR('thigh')+.28*E22[I['pelvis']]); stiff(toe, LR('ball'))
# a stone is stiff but for a narrow rim: there the crack beside it takes up what the bones pull apart
row_ = np.where(hard, (R*np.arange(1, len(BONES)+1)**1.7).sum(1).round(4), 0); e = np.concatenate([b.F[:, [0, 1]], b.F[:, [1, 2]], b.F[:, [2, 0]]]); edge = np.zeros(len(q), bool); m = row_[e[:, 0]] != row_[e[:, 1]]; edge[e[m].ravel()] = True; core = hard & (path(b, np.nonzero(edge)[0], .2) > .030)
ok = ~new; hold = np.log(np.maximum(np.load(F.lib+'/how/hold.npz')['hold'].astype(float), .01)[np.maximum(b.id, 0)]); hold[new] = hold[ok][cKDTree(b.S[ok]).query(b.S[new])[1]]; hold = np.exp(hold[b.F].mean(1))          # found by carrying him through his motions (how/even.py): firm where the skin between two stones was pulled most, so that its neighbours give too
reach = .10+.30*step(ax, .06, .10)*step(ax, .27, .24)*step(y, .42, .45)+.10*step(y, .40, .36)*step(z, .0, -.04)+.08*step(ax, .32, .34)+.12*step(ax, .06, .09)*step(y, .43, .41)*step(y, .32, .34); W = np.where(core[:, None], R, W); W0 = W; b.W = settle(b, W, core, reach, hold); b.P = F.move(b.S, b.W); F.nb = len(BONES)
if os.environ.get('LOOK'): np.savez(os.environ['LOOK'], P=b.P, S=b.S, F=b.F, W=b.W, core=core, W0=W0, reach=reach, cell=cell, kind=kind, id=b.id, col=b.col, J=np.array([F.D[n] for n in BONES]), par=PARI); say('wrote', os.environ['LOOK']); sys.exit()
# ---------------------------------------------------------------- the finer head, on the marks of the first one: horns, crown, eyes and chin land where they were
hd = Part('head', 'fenmaw/tries/head_1_mended.glb', 5900, 1.9); m_ = np.load(F.lib+'/tries/head_1_mended_parts.npz'); bit = m_['part'][cKDTree(m_['S']).query(hd.S)[1]]; BIT = {str(n): i for i, n in enumerate(m_['names'])}; h = hd.S*.5+v3(0, .615, .085); rock = bit == BIT['rock'] if 'rock' in BIT else bit == 5
u, w = h[:, 1], h[:, 2]; h[:, 1] = np.where(rock & (u > .640), .640+(u-.640)*.22, u); h[:, 2] = np.where(rock & (w < .035), .035+(w-.035)*.45, w)          # the stone behind his skull: low enough to slide under the edge of the hump when he looks up
NAPE = v3(0, .535, .055), v3(.125, .115, .115); e = np.linalg.norm((h-NAPE[0])/NAPE[1], axis=1); k = rock & (e > .93); h[k] = NAPE[0]+(h[k]-NAPE[0])*(.93/e[k])[:, None]          # its flat back goes under the ball that follows further down
EYES = [h[bit == a].mean(0) for a in (6, 7)]; u = hd.drop(np.isin(bit, (6, 7))); bit, h = bit[u], h[u]; hd.P = h*K+v3(0, 0, DZ); hd.W = np.tile(E22[I['Head']], (len(h), 1)); F.parts.append(hd)
# ---------------------------------------------------------------- what others left in him, and roots that hang beside his jaw
KIT = dict(V=[], T=[], col=[], met=[], tag=[]); count = [0]
def put(V, T, col, met=0., tag=0):
    n = len(V); KIT['V'].append(V); KIT['T'].append(np.asarray(T)+count[0]); KIT['col'].append(np.broadcast_to(np.asarray(col, float), (n, 3))); KIT['met'].append(np.full(n, met)); KIT['tag'].append(np.full(n, tag)); count[0] += n
def beam(rings, col, met=0., tag=0, soft=False, caps=(1, 1)):
    """a closed solid through rings of equally many points. Hard edges run along it unless soft; col: one colour, or one for each side"""
    R = np.asarray(rings, float); n, m = R.shape[:2]; col = np.broadcast_to(np.asarray(col, float), (m, 3)); mid = R.mean((0, 1)); i = np.arange(n-1); V = np.concatenate([R[:, k] if soft else np.stack([R[:, k], R[:, (k+1) % m]], 1).reshape(-1, 3) for k in range(m)]); T = []
    for k in range(m):
        a, d = (k*n, (k+1) % m*n) if soft else (k*2*n, k*2*n+1); s_ = 1 if soft else 2; T += [np.stack([a+s_*i, d+s_*i, d+s_*i+s_], 1), np.stack([a+s_*i, d+s_*i+s_, a+s_*i+s_], 1)]
    T = np.concatenate(T); a = V[T]; out = (np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0])*(a.mean(1)-R.mean(1)[np.clip(cKDTree(R.mean(1)).query(a.mean(1))[1], 0, n-1)])).sum() > 0; put(V, T if out else T[:, ::-1], np.repeat(col, n if soft else 2*n, 0), met, tag)
    for e, on in ((0, caps[0]), (-1, caps[1])):
        if on: c = R[e]; V = np.concatenate([c, c.mean(0)[None]]); T = np.stack([np.arange(m), (np.arange(m)+1) % m, np.full(m, m)], 1); g = np.cross(V[T[0, 1]]-V[T[0, 0]], V[m]-V[T[0, 0]])@(c.mean(0)-R[1 if e == 0 else -2].mean(0)) > 0; put(V, T if g else T[:, ::-1], col[0], met, tag)
def frame(down, wide): d = unit(v3(*down)); w = v3(*wide); w = unit(w-d*(w@d)); return d, w, np.cross(d, w)
def sword(at, down, wide, blade, guard, hilt, pommel, steel, brass, grip, lift=1.):
    """at: middle of the guard in sculpt units. Everything below is in sculpt units too and becomes metres at the end"""
    d, w, t = frame(down, wide); o = v3(*at); P = lambda a, u, v: U(*(o+d*a+w*u+t*v)); L, bw, bt = blade; G, gh, gt = guard; hl, hr = hilt
    six = lambda a, k: [P(a, u*bw*k, v*bt*(.6+.4*k)) for u, v in ((-1, 0), (-.42, 1), (.42, 1), (1, 0), (.42, -1), (-.42, -1))]; beam([six(.002, 1), six(L*.55, .92), six(L*.86, .74), six(L, .06)], [steel[1], steel[0], steel[2], steel[1], steel[0], steel[2]], 1.)
    beam([[P(c_-h_, x*G, v) for v in (-gt*k, gt*k)]+[P(c_+h_, x*G, v) for v in (gt*k, -gt*k)] for x, c_, h_, k in ((-1, .0035*lift, gh*.75, .8), (-.8, .002*lift, gh*.62, .9), (-.28, 0, gh*.8, 1.05), (.28, 0, gh*.8, 1.05), (.8, .002*lift, gh*.62, .9), (1, .0035*lift, gh*.75, .8))], [brass[0], brass[1], brass[2], brass[1]], .8)
    ang = np.linspace(0, 2*np.pi, 7)[:-1]; beam([[P(-gh*.7-hl*f, np.cos(a)*hr*k, np.sin(a)*hr*k) for a in ang] for f, k in ((0, .95), (.16, 1.12), (.32, .92), (.48, 1.15), (.64, .92), (.80, 1.10), (1, .85))], grip, 0., 0, True); e = -gh*.7-hl
    if pommel > 0: beam([[P(e-pommel*(1-np.cos(f)), np.cos(a)*pommel*np.sin(f), np.sin(a)*pommel*np.sin(f)*.85) for a in ang] for f in (.45, 1.15, 1.9, 2.7)], brass[1], .6, 0, True)
    else:
        r = -pommel; c4 = [(0, 0), (-r*.72, r), (0, 2*r), (r*.72, r)]; q_ = [[P(e-(r+(y_-r)*k), x_*k, v*r*.30) for k, v in ((1.25, -1), (1.25, 1), (.62, 1), (.62, -1))] for x_, y_ in c4]
        for a in range(4): beam([q_[a], q_[(a+1) % 4]], [brass[1], brass[0], brass[2], brass[0]], .8, 0, False, (0, 0))
STEEL = np.float32([(.30, .33, .37), (.50, .53, .57), (.20, .22, .26)]); GOLD = np.float32([(.42, .29, .14), (.58, .43, .22), (.27, .18, .09)]); IRON = np.float32([(.30, .17, .10), (.42, .25, .15), (.19, .10, .06)])
sword((-.099, .7085, .012), (.50, -.85, .16), (.87, .49, .02), (.120, .0125, .0036), (.0310, .0056, .0060), (.040, .0056), .0096, STEEL, IRON, (.30, .13, .085))
sword((.103, .7200, .026), (-.27, -.94, .20), (.92, -.10, .38), (.125, .0125, .0036), (.0295, .0056, .0060), (.042, .0056), -.0125, STEEL, GOLD, (.33, .20, .11), -1.)
r_ = np.random.default_rng(4); a_ = np.linspace(0, 2*np.pi, 6)[:-1]; ro = [.0135, .0125, .0145, .012, .014]
beam([[U(*(v3(x0, y0, z0)+v3(np.cos(a)*k*g, dy, np.sin(a)*k*g))) for a, k, dy in zip(a_, ro, up)] for x0, y0, z0, g, up in ((.106, .680, -.040, 1.1, [0]*5), (.118, .735, -.042, 1., [0]*5), (.1235, .762, -.043, .95, (.004, -.006, .008, -.004, .010)))], np.float32([(.30, .19, .115), (.24, .145, .09), (.34, .22, .135), (.21, .13, .08), (.28, .17, .10)]))
def root(pts, rad, tag, m=6, n=9):
    """a tapering root through pts (sculpt units), knotted a little"""
    k = np.linspace(0, len(pts)-1, n); P = np.stack([interp(k, range(len(pts)), np.array(pts)[:, i]) for i in range(3)], 1)
    for _ in range(2): P[1:-1] = .5*P[1:-1]+.25*(P[:-2]+P[2:])
    R = []; u = v3(1, 0, .3)
    for i in range(n): d = unit(P[min(i+1, n-1)]-P[max(i-1, 0)]); u = unit(u-d*(u@d)); v = np.cross(d, u); g = rad*(1-.72*(i/(n-1))**1.3+.55*max(0, 1-i/2.5))*(1+.16*np.sin(i*2.3+tag)); a = np.linspace(0, 2*np.pi, m+1)[:-1]+.35*i; R.append([U(*(P[i]+u*np.cos(x_)*g+v*np.sin(x_)*g)) for x_ in a])
    beam(R, (.19, .09, .068), 0., tag, True); return [U(*p_) for p_ in pts]
ROOTS = {}
for t_, sg, o_ in ((1, 1, 0), (2, -1, .008)):
    ROOTS[t_] = root([(sg*.088, .582, .080), (sg*(.112+o_), .553, .120), (sg*(.128+o_), .512-o_, .130), (sg*(.119+o_), .466-o_, .126), (sg*(.124+o_), .428-o_, .119)], .0118, t_); ROOTS[t_+2] = root([(sg*.088, .574, .084), (sg*(.119-o_), .547, .116), (sg*(.143-o_), .522+o_, .125), (sg*(.160-o_), .503+o_, .121), (sg*(.173-o_), .497+o_, .112)], .0092, t_+2)
for c_ in EYES: beam([[U(*(c_+v3(np.cos(a)*np.sin(f), np.sin(a)*np.sin(f), np.cos(f)*.8)*.0072)) for a in np.linspace(0, 2*np.pi, 13)[:-1]] for f in (.35, .95, 1.6, 2.3)], (1, .7, .2), 0., 9, True)          # his eyes: round embers
EYES = [U(*c_) for c_ in EYES]
# the stone he turns his head on: a ball under the edge of the hump. It rolls out when he hangs his head, so no gap opens behind the skull and nothing has to stretch
c_, k_ = NAPE; r_ = np.random.default_rng(15).uniform(.955, 1.01, (9, 10)); a_ = np.radians(np.linspace(26, -96, 10)); beam([[U(x_, c_[1]+np.cos(a)*k_[1]*g*w_, c_[2]+np.sin(a)*k_[1]*g*w_) for a, g in zip(a_, gg)]+[U(x_, .548, .050)] for x_, gg in zip(np.linspace(-.108, .108, 9), r_) for w_ in [np.sqrt(1-(x_/k_[0])**2)]], (.05, .055, .075), 0., 8)
V = np.concatenate(KIT['V']); n = len(V); gear = Part('gear', tris=1400, texel=1.25, data=dict(S=V, P=V.copy(), F=np.concatenate(KIT['T']), C=np.zeros((sum(len(t) for t in KIT['T']), 3, 2)), col=np.concatenate(KIT['col']).astype(np.float32), rou=np.full(n, .5), met=np.concatenate(KIT['met']), base=np.full((8, 8, 3), .5, np.float32), mr=np.full((8, 8, 3), .5, np.float32), W=E22[np.where(np.concatenate(KIT['tag']) > 0, I['Head'], I['spine_03'])])); gear.tag = np.concatenate(KIT['tag']); gear.tint = np.c_[gear.col, np.ones(n)].astype(np.float32); F.parts.append(gear); say('gear', len(gear.F), 'triangles')
for t_, pts in ROOTS.items(): F.hang(gear, gear.tag == t_, [F.chain(f'root{t_}', pts[1:], 'Head', stiff=.74, drag=.14, grav=.8, rad=.05)], root=.6)          # they hang from under his horns and turn with the skull, or it would pass through them
# ---------------------------------------------------------------- what every place is made of: 0 stone, 1 bark, 2 moss, 3 claw, 4 wood
h, sa, v = b.hsv(); x, y, z = units(b.S).T; ax = np.abs(x); made = kind-1; made[CLAW | toe] = 3; made[shaft] = 4; pale = (sa < .34) & (v > .34) & ~(CLAW | toe | shaft); berry = pale & (y > .50) & (kind != 1); lost = pale & ~berry; made[lost] = 0; made[(made == 2) & (y < .48)] = 0; made[new & (b.id == -1)] = 0
e = np.concatenate([b.F[:, [0, 1]], b.F[:, [1, 2]], b.F[:, [2, 0]]]); G = sparse.coo_matrix((np.linalg.norm(b.S[e[:, 0]]-b.S[e[:, 1]], axis=1)+1e-7, (e[:, 0], e[:, 1])), (len(b.S),)*2).tocsr(); G = G.maximum(G.T)
def nearest(lab, ok): src = np.nonzero(ok)[0]; _, _, s = dijkstra(G, directed=False, indices=src, min_only=True, return_predecessors=True); m = np.full(len(lab)+1, lab[src[0]]); m[src] = lab[src]; return m[s]
def tidy_up(lab, least):
    """islands of fewer points than `least` go to what lies round them"""
    q = lab[e[:, 0]] == lab[e[:, 1]]; _, l = connected_components(sparse.coo_matrix((np.ones(q.sum()), (e[q, 0], e[q, 1])), (len(lab),)*2), directed=False); return nearest(lab, np.bincount(l)[l] >= least)
made = tidy_up(nearest(made, made >= 0), 40); MAT = np.eye(5, dtype=np.float32)[made]; rock_ = tidy_up(np.where(made == 0, np.where(cell < 0, 200, cell), 300+made), 60)
# ---------------------------------------------------------------- fire: lines along the borders of the stones, as wide as a noise wants them
GRID = np.random.default_rng(11).random((4, 32, 32, 32)).astype(np.float32)
def noise(p, size, k=0): return map_coordinates(GRID[k % 4], ((np.asarray(p)/size+7.3*k+100).T) % 32, order=1, mode='grid-wrap')
def lines(p, lab, X):
    """the borders between labels as short straight pieces, ironed out: ends in the places X, and the two labels of each"""
    T = p.F; n = len(p.S); L = lab[T]; ed = np.stack([np.sort(T[:, [i, (i+1) % 3]], 1) for i in range(3)], 1); key = ed[..., 0]*n+ed[..., 1]; cr = np.stack([L[:, i] != L[:, (i+1) % 3] for i in range(3)], 1); u, inv = np.unique(key[cr], return_inverse=True); nid = np.full(key.shape, -1); nid[cr] = inv; at = .5*(X[u//n]+X[u % n]); two, three = np.nonzero(cr.sum(1) == 2)[0], np.nonzero(cr.sum(1) == 3)[0]
    s2 = nid[two][cr[two]].reshape(-1, 2); lt = np.sort(L[two], 1); lab2 = np.stack([lt[:, 0], lt[:, 2]], 1); at = np.concatenate([at, X[T[three]].mean(1)]); s3 = np.stack([nid[three].ravel(), np.repeat(len(u)+np.arange(len(three)), 3)], 1); lab3 = np.sort(np.stack([np.stack([L[three][:, i], L[three][:, (i+1) % 3]], 1) for i in range(3)], 1).reshape(-1, 2), 1); s = np.concatenate([s2, s3]); A = sparse.coo_matrix((np.ones(len(s)), (s[:, 0], s[:, 1])), (len(at),)*2).tocsr(); A = A+A.T; d = np.maximum(np.asarray(A.sum(1)).ravel(), 1)[:, None]
    for _ in range(9): at = .5*at+.5*(A@at)/d
    return at[s], np.concatenate([lab2, lab3])
mid = lines(b, rock_, b.S)[0].mean(1); ends, two = lines(b, rock_, b.P); mx, my, mz = units(mid).T; am = np.abs(mx); st = two < 200; both = st.all(1); edge_ = st[:, 0] & (two[:, 1] == 301); ok = (both | edge_) & (my > .10)
front = (mz > .005) & (am < .165) & (my > .255) & (my < .50); arm = am > .165; leg = (my < .36) & ~front & (am > .05); f = np.where(front, np.where(both, 1., .55), np.where(arm, np.where(edge_, 1., .9), np.where(leg, np.where(edge_, .75, .8), 0.))); f = np.where((my > .47) & ~arm, np.where(both & (mz > -.04) & (my > .60) & (am < .12), .9, 0), f)
f = f*step(noise(mid, .21, 1)+.35*noise(mid, .07, 2), np.where(arm, .28, .42), np.where(arm, .66, .86)); ok &= f > .06; t_ = np.linspace(0, 1, 6)[None, :, None]; FIRE = (ends[ok][:, :1]*(1-t_)+ends[ok][:, 1:]*t_).reshape(-1, 3); FW = np.repeat((.006+.019*f*(.35+.65*noise(mid, .13, 3)))[ok], 6); FS = np.repeat(np.clip(f*1.25, 0, 1)[ok], 6); say('fire lines', len(FIRE))
# ---------------------------------------------------------------- paint
def hsv(c): h = cv2.cvtColor(np.float32(np.clip(c, 0, 1))[None], cv2.COLOR_RGB2HSV)[0]; return h[:, 0]/360, h[:, 1], h[:, 2]
def ramp(R, t): R = np.float32(R); k = np.linspace(0, 1, len(R)); return np.stack([interp(t, k, R[:, i]) for i in range(3)], 1).astype(np.float32)
HOT = [(.22, .045, .012), (.60, .15, .02), (.95, .38, .035), (1., .57, .08), (1., .725, .19)]
STONE = [(.070, .078, .090), (.118, .130, .150), (.178, .195, .222), (.285, .31, .345)]; BARK = [(.115, .058, .046), (.240, .130, .096), (.365, .212, .155), (.49, .31, .225)]; MOSS = [(.085, .110, .030), (.215, .275, .062), (.375, .480, .115), (.530, .640, .185)]; IVORY = [(.30, .21, .13), (.52, .425, .285), (.68, .60, .43), (.81, .75, .58)]; WOOD = [(.085, .050, .034), (.23, .14, .09), (.38, .25, .155), (.62, .46, .29)]
def cracks(p, size, wob, seed):
    """cuts space into random cells of about `size`: the number of each place's cell and how far it is from the nearest border"""
    r = np.random.default_rng(seed); p = p+wob*np.sin(p[:, [1, 2, 0]]*(4.1/size)); s = np.stack(np.meshgrid(*[np.arange(l-size, h+size, size) for l, h in zip(p.min(0), p.max(0))], indexing='ij'), -1).reshape(-1, 3); s = s+r.uniform(-.45, .45, s.shape)*size; d, i = cKDTree(s).query(p, k=2, workers=-1); return i[:, 0], (d[:, 1]**2-d[:, 0]**2)/(2*np.linalg.norm(s[i[:, 1]]-s[i[:, 0]], axis=1))
def leaves(p, nf, moss):
    """the moss is made of drawn leaves: each has a root, a way to hang and a size, and the higher ones lie over the lower ones. For each place (nf: how its own flat piece of the figure faces; moss: whether it is moss): is a leaf there, and how light is it"""
    r = np.random.default_rng(21); i = np.nonzero(moss)[0]; i = i[np.unique(np.floor(p[i]/.048+r.random(3)).astype(int), axis=0, return_index=True)[1]]; o, m = p[i], len(i); g = v3(0, -1, 0)+.55*unit((o-U(0, 0, -.05))*[1, 0, 1]); a = r.normal(0, .36, m)[:, None]; g = unit(g-nf[i]*(g*nf[i]).sum(1, keepdims=True)); D = g*np.cos(a)+np.cross(nf[i], g)*np.sin(a); L_ = r.uniform(.13, .21, m); H_ = r.uniform(.026, .040, m); T = r.uniform(-1, 1, m); o = o-D*.05; out, tone = np.zeros(len(p), bool), np.zeros(len(p)); tree = cKDTree(o+D*L_[:, None]*.5); say('leaves', m)
    for c in range(0, len(p), 200000):
        P, f = p[c:c+200000], nf[c:c+200000][:, None]; dd, j = tree.query(P, k=16, workers=-1); e = P[:, None]-o[j]; h = (e*f).sum(2); e = e-f*h[..., None]; d = D[j]; d = d-f*(d*f).sum(2, keepdims=True); d /= np.maximum(np.linalg.norm(d, axis=2, keepdims=True), .2); a = (e*d).sum(2)/L_[j]; q = (e*np.cross(np.broadcast_to(f, d.shape), d)).sum(2); wide = H_[j]*np.clip((1.04-a)*1.75, 0, 1)**.85*np.clip((a+.12)*4, 0, 1); up = a*L_[j]+T[j]*.012; sd = np.maximum(np.abs(q)-wide, np.maximum(a-1, -a)*L_[j]); sd[(np.abs(h) > .09) | ((nf[i][j]*f).sum(2) < .1) | (dd > .14)] = 9
        there = sd < 0; t = np.where(there, up, -9).argmax(1); n = np.arange(len(P)); on = there.any(1); over = np.where(up > np.where(on, up[n, t], -9)[:, None], np.maximum(sd, 0), 9).min(1); a, q, h = a[n, t], q[n, t], np.abs(q[n, t])/np.maximum(wide[n, t], 1e-4); out[c:c+len(P)] = on; tone[c:c+len(P)] = np.where(on, .47+.28*(a-.45)+.14*T[j[n, t]]+np.where(q > 0, .055, -.055)+.10*step(np.abs(q), .0045, .0015)*step(a, .95, .6)-.12*step(h, .72, .98), .12)-.32*np.exp(-over/.010)*on
    return out, tone
r = np.random.default_rng(5); i = np.nonzero((made == 2) & (units(b.P)[:, 1] > .53))[0]; i = r.permutation(i)[:420]; keep = []
for j in i:
    if all(np.linalg.norm(b.P[j]-b.P[k]) > .17 for k in keep): keep.append(j)
BERRY = b.P[keep]; say('berries', len(BERRY))
# ---- his claws have cut faces, as in the drawing: six along each, broken twice on the way to the tip
q = (made == 3)[e]; qa = q.all(1) & ((cell[e[:, 0]] == cell[e[:, 1]]) | (b.P[e[:, 0], 1] < 1)); _, l = connected_components(sparse.coo_matrix((np.ones(qa.sum()), (e[qa, 0], e[qa, 1])), (len(made),)*2), directed=False); l = np.where(made == 3, l, -1); NAIL = np.full(len(made), -1); NS = np.zeros(len(made)); NC = []; rim_ = np.zeros(len(made), bool); rim_[e[q.any(1) & ~q.all(1)].ravel()] = True
for c_ in [c_ for c_ in np.unique(l[l >= 0]) if (l == c_).sum() > 60]:
    m = np.nonzero(l == c_)[0]; g = G[m][:, m]; o = np.nonzero(rim_[m])[0]; d = dijkstra(g, directed=False, indices=o, min_only=True); d = np.where(np.isfinite(d), d, 0); L_ = d.max(); k = np.linspace(0, 1, 9); at = np.stack([b.P[m][np.abs(d/L_-x_) < .09].mean(0) for x_ in k]); at[-1] = b.P[m][d.argmax()]; at[1:-1] = .5*at[1:-1]+.25*(at[2:]+at[:-2]); NAIL[m] = len(NC); NS[m] = d/L_; NC.append((at, L_))
say('claws', len(NC), 'long', np.round([x_[1] for x_ in NC], 2), 'points', np.bincount(NAIL[NAIL >= 0]), 'without', ((made == 3) & (NAIL < 0)).sum())
def cut(p, j):
    """for places on claws (j: the nearest three points of the body): which face, how near its edge, how far along, and how long the claw is"""
    c_ = NAIL[j[:, 0]]; same = NAIL[j] == c_[:, None]; t = (NS[j]*same).sum(1)/np.maximum(same.sum(1), 1); face, edge, long_ = np.zeros(len(p), int), np.full(len(p), 9.), np.ones(len(p)); r = np.random.default_rng(6)
    for c in range(len(NC)):
        ph, br = r.random(), r.uniform(-.09, .09, (7, 2))+[.40, .72]; m = np.nonzero(c_ == c)[0]; at, L_ = NC[c]; k = np.linspace(0, 1, 9); x = t[m]; o = np.stack([interp(x, k, at[:, a]) for a in range(3)], 1); d = np.gradient(at, axis=0); d = unit(np.stack([interp(x, k, d[:, a]) for a in range(3)], 1)); u = v3(1, 0, 0)-d*d[:, :1]; u = unit(u); v = np.cross(d, u); e = p[m]-o; th = np.arctan2((e*v).sum(1), (e*u).sum(1))/(2*np.pi)*6+ph; k6 = np.floor(th).astype(int) % 6; rad = np.linalg.norm(e-d*(e*d).sum(1, keepdims=True), axis=1); f_ = th-np.floor(th); n = (x > br[k6, 0]).astype(int)+(x > br[k6, 1]); face[m] = c*18+k6*3+n; edge[m] = np.minimum(np.minimum(f_, 1-f_)*rad*np.pi/3, np.abs(x[:, None]-br[k6]).min(1)*L_); long_[m] = L_
    return face, edge, t, long_
DONE = {}
def paint(c, q):
    P, part, raw, N = q['P'], q['part'], q['col'], q['N']; n = len(P); sh = np.clip(.42*q['ao'][:, 0]+.58*q['occ'][:, 0], 0, 1)**.85; rd = q['ridge'][:, 0]; e, cr = np.clip(rd, 0, 1), np.clip(-rd, 0, 1); kk = .5+.5*(N@np.float32(unit(v3(.30, .78, .55)))); lum = raw@np.float32([.3, .59, .11]); h, s, v = hsv(raw); heat = np.zeros(n, np.float32); halo = np.zeros(n, np.float32); sp = np.full(n, .06, np.float32); out = np.array(c, np.float32); cool = np.float32([.60, .58, .78]); dim = lambda a: (cool*(1-a[:, None])+a[:, None])
    i = np.nonzero(part == 0)[0]; p = P[i]; x, y, z = units(p).T; ax = np.abs(x); d, j = cKDTree(b.P).query(p, k=4, workers=-1); w = 1/np.maximum(d, 1e-4)**2; w /= w.sum(1, keepdims=True); m = np.einsum('nkm,nk->nm', MAT[j], w); own = rock_[j[:, 0]]; lit = q['lit'][i, 0]; h_, s_, v_, l_, k_, a_, e_, c_ = h[i], s[i], v[i], lum[i], kk[i], sh[i], e[i], cr[i]
    green = step(h_, .13, .19)*step(h_, .46, .40)*step(s_, .30, .45)*step(v_, .06, .14); brown = np.maximum(step(h_, .115, .085), step(h_, .90, .94))*step(s_, .28, .42)*(1-green); cc = np.stack([np.clip(1-green-brown, 0, 1), brown, green, 0*green, 0*green], 1); hard_ = m[:, 3]+m[:, 4]; k = np.maximum(np.clip(lit*1.1, 0, 1), step(m[:, :3].max(1), .99, .75))*(1-step(hard_, .02, .3)); m = m*(1-k[:, None])+cc*k[:, None]; m = np.maximum(m, 0)**2.6; m /= np.maximum(m.sum(1, keepdims=True), 1e-6)
    on, leaf = np.zeros(len(p), bool), np.zeros(len(p)); a = m[:, 2] > .5; o = np.nonzero((y > .47) & (m[:, 3]+m[:, 4] < .5) & (cKDTree(p[a][::7]).query(p, distance_upper_bound=.17, workers=-1)[0] < .17))[0]; on[o], leaf[o] = leaves(p[o], DONE['flat'][i][o], a[o]); a = np.where(on, 1., np.where(m[:, 2] > .5, 1., 0.)); m = m*(1-a[:, None]); m[:, 2] += a          # their tips hang over the stone below
    big, mid_, fine = noise(p, .30, 1), noise(p, .085, 2), noise(p, .030, 3); r = np.random.default_rng(8).uniform(-1, 1, 400)[np.clip(own, 0, 399)]
    f1, d1 = cracks(p, .235, .02, 3); r1 = np.random.default_rng(9).uniform(-1, 1, f1.max()+1)[f1]; hair = step(d1, .0052, .0016)*step(noise(p, .16, 2), .47, .60)*(1-lit); t = .11+.50*k_**1.25+.050*r+.075*r1*(1-lit)+.12*(big-.5)+.07*(fine-.5)+lit*np.clip(l_-.14, -.06, .5)*1.2+(1-lit)*np.clip(l_/.11-1, -.6, 1.4)*.05; stone = ramp(STONE, t)*(1-.45*c_[:, None])+(hair*(.55+.6*mid_)+.8*step(e_, .55, .95)*step(mid_, .45, .7))[:, None]*np.float32([.165, .175, .195])
    along = (ax > .165) & (y > .43); g = np.where(along[:, None], p[:, [1, 0, 2]], p); g = g+.018*np.sin(p[:, [1, 2, 0]]*9.); grain = noise(g, np.float32([.036, .62, .036]), 1); thin = noise(g, np.float32([.015, .30, .015]), 2); line = np.maximum(step(np.abs(grain-.5), .055, .012), .55*step(np.abs(thin-.46), .060, .015)); t = .30+.44*(k_-.45)+.34*(grain-.5)+.18*(thin-.5)+.14*(big-.5)+.06*np.clip(l_/.17-1, -.8, 1.); bark = ramp(BARK, t)*(1-.52*line*(1-.4*e_))[:, None]*(1-.40*c_[:, None])+(step(e_, .35, .9)*.045)[:, None]*np.float32([1.3, .85, .6])
    t = leaf*(.62+.55*k_)+.12*(k_-.5)+.13*(big-.5)+.05*(fine-.5); t = np.where(on, t, .10+.30*k_*noise(p, np.float32([.022, .075, .022]), 1)); moss = ramp(MOSS, t); d, _ = cKDTree(BERRY).query(p, distance_upper_bound=.05, workers=-1); moss = moss*(1-.75*(step(d, .0215, .0185)-step(d, .0155, .0135)))[:, None]; o = step(d, .0155, .0135)[:, None]; moss = moss*(1-o)+o*np.float32([.70, .74, .66])*(.60+.40*k_[:, None])
    claw = ramp(IVORY, .25+.6*k_); o = np.nonzero((m[:, 3] > .02) & (NAIL[j[:, 0]] >= 0))[0]; f, d, t, L_ = cut(p[o], j[o, :3]); a = np.bincount(f, k_[o])/np.maximum(np.bincount(f), 1); r1 = np.random.default_rng(12).uniform(-.10, .10, len(a)); claw[o] = ramp(IVORY, -.02+.88*a[f]+r1[f]+.10*(k_[o]-a[f])+.10*step(d, .0070, .0025)*step(t, .05, .15)+.05*(noise(p[o], np.float32([.02, .20, .02]), 2)-.5)-.55*step(t*L_, .055, .0)); wood = ramp(WOOD, np.clip(l_*1.75+.12*(k_-.5)+.55*step(DONE['flat'][i][:, 1], .55, .8)*step(y, .70, .72), 0, 1)); o = sum(m[:, a:a+1]*w_ for a, w_ in enumerate((stone, bark, moss, claw, wood))); o = o*dim(np.clip(.46+.54*a_+.10*m[:, 2], 0, 1))*(1-.16*step(y, .10, 0))[:, None]
    keep = 1-step(m[:, 2]+m[:, 3]+m[:, 4], .2, .6); t = np.where(lit > .3, step(h_, .012, .03)*step(h_, .175, .15)*step(s_, .60, .80)*step(v_, .42, .95), step(h_, .088, .118)*step(h_, .19, .165)*step(s_, .62, .80)*step(v_, .40, .78))*keep; d, j = cKDTree(FIRE).query(p, distance_upper_bound=.12, workers=-1); on = np.isfinite(d); fw, fs = np.append(FW, 0)[j], np.append(FS, 0)[j]; d = np.where(on, d, 9); t2 = np.clip(1.25*(1-d/np.maximum(fw, 1e-4)), 0, 1)*fs*keep; heat[i] = np.maximum(t, t2); halo[i] = np.maximum(np.exp(-np.maximum(d-fw, 0)/.030)*fs*.75*keep, t*.4); out[i] = o; sp[i] = m@np.float32([.14, .07, .04, .17, .08])+.10*e_*m[:, 0]
    i = np.nonzero(part == 1)[0]; p = P[i]; j = cKDTree(hd.P).query(p, workers=-1)[1]; g = bit[j]; k_, a_, e_, c_ = kk[i], sh[i], e[i], cr[i]; cr_ = raw[i]; is_ = lambda *a: np.isin(g, a); bone = is_(0, 3, 4, 8, 10); o = cr_*np.float32([.90, .88, .82])*(.66+.42*k_)[:, None]; o = o*(1-.55*c_[:, None])*(1+.10*e_[:, None]); hn = is_(1, 2); o[hn] = (cr_[hn]*np.float32([1.12, 1.0, .92])+.008)*(.70+.50*k_[hn])[:, None]*(1-.5*c_[hn])[:, None]*(1+.35*e_[hn])[:, None]; rk = is_(5); o[rk] = ramp(STONE, .10+.5*k_[rk])*(1-.4*c_[rk])[:, None]; o[is_(9)] = cr_[is_(9)]*.9
    o = o*dim(.40+.60*a_); eye = np.minimum(np.linalg.norm(p-EYES[0], axis=1), np.linalg.norm(p-EYES[1], axis=1)); pit = is_(8)*1.; heat[i] = pit*(.60*np.exp(-(np.maximum(eye-.040, 0)/.050)**1.3)); halo[i] = np.where(is_(8) | bone, .8*np.exp(-np.maximum(eye-.060, 0)/.030), 0); out[i] = o; sp[i] = np.where(hn, .18, np.where(is_(9), .16, .12))
    i = np.nonzero(part == 2)[0]; p = P[i]; j = cKDTree(gear.P).query(p, workers=-1)[1]; rt = (gear.tag[j] > 0) & (gear.tag[j] < 8); o = raw[i]*(.60+.62*kk[i])[:, None]*(.90+.20*noise(p, .05, 1))[:, None]; t = .20+.45*kk[i]+.40*(noise(p, np.float32([.030, .22, .030]), 1)-.5)+.25*(noise(p, np.float32([.012, .12, .012]), 2)-.5); o[rt] = ramp(BARK, t)[rt]; nk = np.nonzero(gear.tag[j] == 8)[0]; u = p[nk]; f1, d1 = cracks(u, .235, .02, 3); r1 = np.random.default_rng(9).uniform(-1, 1, f1.max()+1)[f1]; o[nk] = ramp(STONE, .13+.50*kk[i][nk]**1.25+.08*r1+.10*(noise(u, .085, 1)-.5))+(step(d1, .0052, .0016)*step(noise(u, .16, 2), .40, .55))[:, None]*np.float32([.11, .12, .135]); s = sh[i].copy(); s[nk] = .85; out[i] = o*dim(.45+.55*s); mt = gear.met[j]; sp[i] = np.where(rt, .07, .10+.28*mt); heat[i] = np.where(gear.tag[j] == 9, .50+.34*step(N[i]@np.float32(unit(v3(0, .05, 1))), .45, .97), 0); d1 = cracks(u, .42, .05, 6)[1]; f = step(noise(u, .21, 1), .30, .60); heat[i[nk]] = np.clip(1.25*(1-d1/.014), 0, 1)*f; halo[i[nk]] = np.exp(-np.maximum(d1-.014, 0)/.030)*.6*f
    out = out*(1-.45*halo[:, None])+halo[:, None]*np.float32([.165, .045, .008]); k = np.clip(heat*1.6, 0, 1)[:, None]; out = out*(1-k)+ramp(HOT, heat)*k; DONE.update(heat=heat, sp=sp); return np.clip(out, 0, 1)
def facing(P, F):
    """a judge for a sculpt: tells how much triangles laid onto it look the same way as the sculpt below them, from 1 to -1"""
    a = P[F]; g = np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0]); u = np.unique(F); vn = unit(np.stack([np.bincount(F.ravel(), np.repeat(g[:, i], 3), len(P)) for i in range(3)], 1))[u]; tree = cKDTree(P[u]); w = np.random.default_rng(0).dirichlet((1, 1, 1), 24)
    def judge(a): g = np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0]); l = np.linalg.norm(g, axis=1, keepdims=True); return np.where(l[:, 0] < 2e-6, 1., (vn[tree.query(np.einsum('mk,nkd->nmd', w, a), workers=-1)[1]].mean(1)*g/np.maximum(l, 1e-12)).sum(1))
    return judge
def unfold(P, T, F, low=.10, quiet=False):
    """the reducer sometimes turns a thin triangle over, and that is a slit one can look through. Where a triangle faces against the sculpt below it, the edge it shares with a neighbour is swapped for the other way across the two"""
    J = facing(P, F); T = np.array(T, int); d = J(P[T]); E = {}; done = 0; first = (d < low).sum()
    for j, t in enumerate(T.tolist()):
        for i in range(3): E.setdefault((t[i], t[(i+1) % 3]), []).append(j)
    for _ in range(6):
        n0 = done
        for j in np.nonzero(d < low)[0][np.argsort(d[d < low])]:
            best = None
            for i in range(3):
                x, y, c = T[j][[i, (i+1) % 3, (i+2) % 3]].tolist(); k = E.get((y, x), [])
                if len(k) != 1 or len(E.get((x, y), [])) != 1: continue
                k = k[0]; o = [v for v in T[k].tolist() if v not in (x, y)]
                if len(o) != 1 or (c, o[0]) in E or (o[0], c) in E or o[0] == c: continue
                new = np.array([(x, o[0], c), (o[0], y, c)]); f = J(P[new]); gain = f.min()-min(d[j], d[k])
                if gain > .15 and (best is None or gain > best[0]): best = gain, k, new, f
            if best is None: continue
            _, k, new, f = best
            for q in (j, k):
                t = T[q].tolist()
                for i in range(3): e_ = (t[i], t[(i+1) % 3]); E[e_].remove(q); E[e_] or E.pop(e_)
            for q, t, v in zip((j, k), new.tolist(), f):
                T[q] = t; d[q] = v
                for i in range(3): E.setdefault((t[i], t[(i+1) % 3]), []).append(q)
            done += 1
        if done == n0: break
    if not quiet: say('turned triangles', int(first), 'swapped', done, 'left', int((d < low).sum()))
    return T
old, reduce0, unwrap0, SIZE, FAR = figure.bake, figure.reduce, figure.unwrap, [], {}
def reduce(V, N, F_, tris):
    if len(SIZE) == 2: gear.ao[gear.tag == 8] = .7          # at rest the ball is hidden and would come out black
    I_ = reduce0(V, N, F_, tris); I_ = unfold(V, I_, F_) if len(I_) < len(F_) else I_; SIZE.append(len(np.unique(I_))); return I_
def unwrap(V, F_, N, size):
    """he is so big that his far level still fills a good part of the view. So it is cut here, part by part and every piece of the gear for itself (or swords and eyes fall to scraps), and gets a small place of its own on the same picture"""
    o = np.cumsum([0]+SIZE); n = len(V); A = np.c_[N*.5, np.zeros((n, 2))].astype(np.float32); A[o[2]:] = 0; own = np.searchsorted(o, F_[:, 0], 'right')-1; q = np.arange(n); _, a, k = np.unique(np.round(V[o[2]:]*2e4).astype(int), axis=0, return_index=True, return_inverse=True); q[o[2]:] = o[2]+a[k.ravel()]; F2 = q[F_]          # the gear has hard edges, they are closed for this cut
    _, l = connected_components(sparse.coo_matrix((np.ones(len(F2)*2), (np.r_[F2[:, 0], F2[:, 1]], np.r_[F2[:, 1], F2[:, 2]])), (n, n)), directed=False); l = l[F2[:, 0]]; T = []
    for m, most in [(own == 0, 1030), (own == 1, 620)]+[((own == 2) & (l == c), 0) for c in np.unique(l[own == 2])]:
        f = F2[m]; most = most or (len(f) if len(f) < 34 else round(6+len(f)*.08)); t = farcut(V.astype(np.float32), A, f.astype(np.uint32).ravel(), most).reshape(-1, 3).astype(int) if len(f) > most else f; T.append(unfold(V, t, f, quiet=True) if most > 99 else t)
    say('far level', [len(t) for t in T], 'together', sum(map(len, T))); T = np.concatenate(T); u = np.unique(T); mp = np.full(len(V), -1); mp[u] = np.arange(len(u))
    vm, I_, uv = unwrap0(np.concatenate([V, V[u]*.35+20]), np.concatenate([F_, mp[T]+n]), np.concatenate([N, N[u]]), size); q = vm >= n; g = q[I_[:, 0]]; first = np.full(n, -1); first[vm[~q]] = np.arange((~q).sum()); FAR.update(at=first[u[vm[q]-n]], F=(np.cumsum(q)-1)[I_[g]], uv=uv[q], gear=u[vm[q]-n] >= o[2]); return vm[~q], (np.cumsum(~q)-1)[I_[~g]], uv[~q]
figure.reduce, figure.unwrap = reduce, unwrap
def bake(s, G, V, S, N, who, F_, uv, size, *a):
    """the shared painter knows glow only point by point of the sculpt. These cracks are finer than that, so shine and fire are written texel by texel afterwards. The shine never goes below .04: it is kept as opacity, in steps of a thirty-first, and the picture format throws the colours away where that is nothing"""
    tri, bc = raster(F_, uv, size); ys, xs = np.nonzero(tri >= 0); t = tri[ys, xs]; flat = lambda a: unit(np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0])); fn = flat(V[F_])[t]; DONE['flat'] = fn; im = old(s, G, V, S, N, who, F_, uv, size, *a); fire = lambda t, sp: np.where(t > .10, .5+.5*np.clip(t*1.1, 0, 1), np.clip(sp, .04, .485)); a4 = np.zeros((size, size), np.float32); a4[ys, xs] = fire(DONE['heat'], DONE['sp'])
    # the far level is painted from the near one: every texel takes the mean of the nearest places that look the same way
    f2 = FAR['at'][FAR['F']]; t2, b2 = raster(FAR['F'], FAR['uv'], size); y2, x2 = np.nonzero(t2 >= 0); k = t2[y2, x2]; key = lambda f_, t_, w_, n_: np.c_[np.einsum('nki,nk->ni', V[f_[t_]], w_), n_*.10, who[f_[t_, 0]]*9.].astype(np.float32); d, j = cKDTree(key(F_, t, bc[ys, xs], fn)).query(key(f2, k, b2[y2, x2], flat(V[f2])[k]), k=9, workers=-1); w = 1/(d+.004)**2; w /= w.sum(1, keepdims=True); mean = lambda x: np.einsum('nk...,nk->n...', x[j], w); im[y2, x2, :3] = np.uint8(mean(im[ys, xs, :3].astype(np.float32))+.5); a4[y2, x2] = fire(mean(DONE['heat'])*1.3, .05); say('far level painted,', len(k), 'texels, mean step', round(float(d.mean()), 3), 'm')
    im[..., 3] = np.uint8(a4*255+.5); hole = np.uint8((tri < 0) & (t2 < 0)); _, lab = cv2.distanceTransformWithLabels(hole, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); ys, xs = np.nonzero(hole == 0); at = np.zeros(lab.max()+1, int); at[lab[ys, xs]] = ys*size+xs; return im.reshape(-1, 4)[at[lab.ravel()]].reshape(size, size, 4)
figure.bake = bake
tip = F.at(U(-.4447, .3765, .098), 'hand_r')
def straight(rec):
    """puts the far level in its place, there his eyes are half as big again, or nobody would see them. Triangles at folds and rims and the far gear get straight normals of their own, or they shine from the wrong side"""
    at, n = FAR['at'], len(rec['V']); rec.update({k: np.concatenate([rec[k], rec[k][at]]) for k in ('V', 'N', 'bi', 'bw', 'ao')}); rec['U'] = np.concatenate([rec['U'], FAR['uv']]).astype(np.float32); rec['lods'][2] = (FAR['F']+n).astype(np.uint32).ravel(); v = rec['V'][n:]; e = FAR['gear'] & (rec['bi'][n:, 0] == I['Head'])
    for c in EYES: m = e & (np.linalg.norm(v-c, axis=1) < .1); v[m] = c+(v[m]-c)*1.5+v3(0, 0, .015)
    hard = np.r_[np.zeros(n, bool), FAR['gear'] & ~e]
    for l in range(3):
        f = np.asarray(rec['lods'][l]).reshape(-1, 3).astype(int); a = np.asarray(rec['V'])[f]; g = unit(np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0])); bad = np.nonzero((np.einsum('nd,nkd->nk', g, np.asarray(rec['N'])[f]).min(1) < 0) | ((l == 2) & np.r_[hard, np.zeros(len(rec['V'])-len(hard), bool)][f[:, 0]]))[0]; old_ = f[bad].ravel(); n = len(rec['V']); f[bad] = n+np.arange(len(old_)).reshape(-1, 3); rec.update({k: np.concatenate([rec[k], rec[k][old_]]) for k in ('V', 'U', 'bi', 'bw', 'ao')}); rec['N'] = np.concatenate([rec['N'], np.repeat(g[bad], 3, 0)]).astype(rec['N'].dtype); rec['lods'][l] = f.astype(np.uint32).ravel(); say('level', l, len(f), 'triangles,', len(bad), 'of them with normals of their own;', len(rec['V']), 'points')
    pickle.dump(rec, open(f'{figure._P.OUT}/{rec["name"]}.pkl', 'wb')); return rec
straight(F.finish(lods=(20000, 7600, 1900), light=paint, meta=dict(eye=round((EYES[0][1]+EYES[1][1])/2, 3), weapon='boss', solid=1, tip=tip.round(3).tolist())))
