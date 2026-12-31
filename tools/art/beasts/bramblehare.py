# Bramblehare (64), the old boxer: what he is beyond his first line in live.py.
# Two things are his own. ONE: the two spare bones are the roots of his ears (his long feet stay in one piece and roll over the tips of the toes), so his ears speak: back in a fight, up when he notices somebody. Only their upper halves swing by themselves.
# TWO: claws, antlers and teeth are clean pieces of their own, put on after the body has been cut down (`grow`): inside the closed skin everything so thin ends as a stump. For that the steps `thin` and `ask` are followed by one of his own; other beasts never notice.
HARE = 'bramblehare'; c = T[HARE]
# ---------------------------------------------------------------- claws, read off the raw sculpt: root in the fur, middle, tip; metres
CLAWS = dict(
    hand_l=[((.880, .940, .130), (.902, .893, .156), (.922, .848, .150)), ((.955, .962, .100), (.998, .912, .121), (1.033, .874, .113)), ((.985, .940, .028), (1.022, .900, .022), (1.040, .871, .013)), ((1.010, .964, -.004), (1.050, .920, -.013), (1.079, .888, -.022)), ((.985, .947, -.052), (1.009, .912, -.059), (1.023, .884, -.065))],
    hand_r=[((-.885, .940, .162), (-.914, .895, .194), (-.938, .847, .196)), ((-.985, .957, .130), (-1.016, .914, .143), (-1.038, .874, .153)), ((-.985, .932, .060), (-1.021, .893, .058), (-1.042, .861, .051)), ((-1.023, .957, .027), (-1.058, .918, .029), (-1.079, .882, .022)), ((-.993, .947, -.018), (-1.021, .911, -.026), (-1.038, .875, -.031))],
    foot_l=[((.338, .078, .186), (.357, .055, .232), (.367, .010, .262)), ((.398, .096, .166), (.421, .064, .210), (.441, .010, .236)), ((.453, .093, .126), (.481, .061, .166), (.504, .012, .190)), ((.478, .083, .066), (.506, .056, .096), (.526, .012, .118))],
    foot_r=[((-.343, .082, .160), (-.361, .055, .202), (-.373, .012, .228)), ((-.408, .091, .150), (-.434, .057, .187), (-.445, .012, .211)), ((-.448, .096, .096), (-.476, .059, .132), (-.486, .010, .153)), ((-.468, .086, .026), (-.498, .049, .053), (-.517, .009, .072))])
def bow(k, t):
    """the curve through root, middle (at half) and tip of a claw; t over 1 goes on in the same bend"""
    a, m, z = (np.array(p, float) for p in k); q = 2*m-(a+z)/2; return a*(1-t)**2+q*2*t*(1-t)+z*t*t
# his antlers of thorn wood, a little stouter than in the sculpt: rings (x, y, z, how thick), the last one is the point. The right one is split at its end
ANTLERS = [
    [(.072, 1.412, .338, .027), (.112, 1.440, .350, .0235), (.160, 1.462, .352, .0205), (.215, 1.482, .336, .0190), (.263, 1.493, .300, .0180), (.291, 1.530, .270, .0150), (.324, 1.558, .292, .0115), (.368, 1.592, .346, 0)],
    [(.206, 1.476, .334, .0140), (.221, 1.521, .356, .0110), (.230, 1.574, .388, 0)], [(.260, 1.492, .298, .0140), (.288, 1.466, .290, .0120), (.323, 1.427, .280, 0)],
    [(-.072, 1.412, .338, .027), (-.112, 1.440, .350, .0235), (-.160, 1.465, .350, .0205), (-.215, 1.488, .334, .0190), (-.265, 1.494, .302, .0180), (-.297, 1.528, .270, .0150), (-.324, 1.555, .284, .0125), (-.340, 1.592, .322, 0)],
    [(-.218, 1.482, .332, .0140), (-.230, 1.520, .352, .0105), (-.236, 1.562, .380, 0)], [(-.268, 1.492, .300, .0140), (-.297, 1.462, .291, .0120), (-.331, 1.420, .280, 0)], [(-.318, 1.548, .280, .0100), (-.352, 1.562, .294, .0070), (-.374, 1.566, .318, 0)]]
TEETH = [[(-.046, 1.082, .484, .0160), (-.048, 1.052, .494, .0125), (-.050, 1.028, .499, 0)], [(.057, 1.082, .474, .0145), (.057, 1.056, .485, .0110), (.055, 1.036, .489, 0)]]
BITE = [((-.440, 1.905), .050), ((-.385, 1.908), .040), ((-.432, 1.846), .027)]          # out of his right ear, the one no weapon of the player hides, and where the sculpt has a small ring in it
def tube(path, r, up, n=5, broad=.92):
    """a thorn: rings of n points about the way `path`, r thick, the point where r is 0. One edge runs along its back (up), like the ridge of a claw. Open at the root, which sits in the fur"""
    path = np.array(path, float); go = np.gradient(path, axis=0); P, at, B = [], [], []
    for p, k, t in zip(path, r, go):
        at.append(sum(map(len, P)))
        if k <= 0: P.append(p[None]); B.append([.3]); continue
        B.append(np.cos(np.arange(n)*2*np.pi/n)); t = t/np.linalg.norm(t); u = np.array(up, float); u = u-t*(u@t); u /= np.linalg.norm(u); a = np.arange(n)*2*np.pi/n; P.append(p+k*(np.cos(a)[:, None]*u*1.08+np.sin(a)[:, None]*np.cross(t, u)*broad))
    I = []
    for i in range(len(path)-1):
        for j in range(n): k = (j+1) % n; I += [(at[i]+j, at[i]+k, at[i+1])] if r[i+1] <= 0 else [(at[i]+j, at[i]+k, at[i+1]+k), (at[i]+j, at[i+1]+k, at[i+1]+j)]
    return np.concatenate(P).astype(F), np.array(I, np.int64), np.concatenate(B).astype(F)
def hare_pieces(body=None):
    """(kind: 1 claw 2 antler 3 tooth, bone, points, triangles, 1 along the back of it to -1 below) of every clean piece. body: (points, triangles) of the thin one; then every claw begins as deep in the paw as it can without coming out of it again"""
    o = []
    for b, K in CLAWS.items():
        for k in K:
            hand = b[0] == 'h'; g, n_ = (1., 5) if hand else (.86, 4); up = np.array(k[1], float)-(np.array(k[0], float)+np.array(k[2], float))/2
            for t0, r0 in ((-.36, .017), (-.26, .017), (-.16, .017), (-.08, .016), (0, .015), (.08, .014), (.14, .012)):
                q = tube([bow(k, t) for t in ((t0, .32, .74, 1.20) if hand else (t0, .42, .80, 1.10))], [r0*g, .0212*g, .0140*g, 0], up, n_)
                if body is None or (inside(body[0].astype(F), body[1], np.r_[q[0][:n_], q[0][:n_]*.7+q[0][n_:2*n_]*.3].astype(F)) > 0).all(): break
            o.append((1, b, *q))
    for K in ANTLERS: q = np.array(K); o.append((2, 'Head', *tube(q[:, :3], q[:, 3], (0, .3, 1), 5, 1.)))
    for K in TEETH: q = np.array(K); o.append((3, 'Head', *tube(q[:, :3], q[:, 3], (0, 0, 1), 4, 1.15)))
    return o
LEAVES = (30, .060, .015)          # leaves of the collar: how many at most, how far apart, how far the sculpt has to stand out there (metres)
# tufts of fur set by hand: (place, which way, how long, how wide) for his left side, both sides get them. Only the brows: on arms, haunches and cheeks such tufts looked like thorns from close by, whatever their width
FUR = []          # (place), (direction), length, width of single tufts of fur, both sides; none is left: on arms, haunches and crown they looked like thorns, on the brows like shards
def tufts(n, P, N, I, X, names):
    """the outline of leaves and fur: where the raw sculpt stands out furthest from the smooth collar a stout three-sided leaf grows, leaning as the sculpt's own does; the tufts of FUR lie where they are told to. Each one is held like the skin below it. Threads are left out: they have no body.  Gives points, directions, triangles, hold, how far from root to tip"""
    from scipy.spatial import cKDTree
    r = got(n, 'raw'); W, J = r['W'].astype(np.float64), r['J']; g = np.random.default_rng(4); a = P[I[:, 0]].astype(np.float64); e1, e2 = P[I[:, 1]]-a, P[I[:, 2]]-a; f = np.cross(e1, e2); ar = np.linalg.norm(f, axis=1); f /= ar[:, None]+1e-12; t = g.choice(len(I), 160000, p=ar/ar.sum()); b = g.dirichlet((1, 1, 1), 160000); S = (P[I[t]]*b[..., None]).sum(1); T = cKDTree(S); w = lambda k: X[I[t[k]]].mean(1); out_ = [[], [], [], []]
    def one(q0, tip, nn, half, hold):
        """from q0, a little below the skin, to its tip; three sides, the ridge on top"""
        go = tip-q0; go = go/np.linalg.norm(go); s_ = np.cross(nn, go); s_ /= np.linalg.norm(s_)+1e-9; u_ = np.cross(go, s_); p = np.array([q0+s_*half, q0+u_*half*.34+nn*.006, q0-s_*half, tip]); q = np.array([[0, 1, 3], [1, 2, 3], [2, 0, 3]]); m = p.mean(0)
        for e in range(3):
            if np.cross(p[q[e, 1]]-p[q[e, 0]], p[q[e, 2]]-p[q[e, 0]])@(p[q[e]].mean(0)-m) < 0: q[e] = q[e][[1, 0, 2]]
        out_[2].append(q+4*len(out_[0])); out_[0].append(p); out_[1].append(nz(np.array([nn+s_*.35, nn+u_*.1, nn-s_*.35, nn+go*.25], F))); out_[3].append(np.repeat(fourth(hold[None]), 4, 0))
    for (x, y, zz), go, long, wide in FUR:
        for e in ((1, -1) if x else (1,)): d, k = T.query([x*e, y, zz]); nn = f[t[k]]; v = np.array([go[0]*e, go[1], go[2]], float); v = v/np.linalg.norm(v); v = v-nn*min(0, v@nn); v = v/np.linalg.norm(v)+nn*.15; v /= np.linalg.norm(v); one(S[k]-v*long*.30-nn*.010, S[k]+v*long*.70, nn, wide/2, w(np.array([k]))[0])
    c_ = len(out_[0]); d, k = T.query(W, distance_upper_bound=.09); ok = np.isfinite(d); k[~ok] = 0; out = np.where(ok, ((W-S[k])*f[t[k]]).sum(1), 0); fa = np.linalg.norm(np.cross(W[J[:, 1]]-W[J[:, 0]], W[J[:, 2]]-W[J[:, 0]]), axis=1)/6; area = np.zeros(len(W)); [np.add.at(area, J[:, q], fa) for q in range(3)]; of = w(k).argmax(1); x, y, zz = W.T; most_, apart, least = LEAVES
    c = np.nonzero((y > np.clip(1.07-.95*zz, .88, 1.07)) & (y < 1.36) & (abs(x) < .46) & (out > least) & (of != names.index('Head')) & ~np.isin(of, [names.index(f'{q}_{s_}') for q in ('upperarm', 'lowerarm', 'ear0', 'ear1') for s_ in 'lr']))[0]; c = c[np.argsort(-out[c])]; near_ = cKDTree(W); took = []
    for i in c:
        if len(took) >= most_: break
        if took and np.linalg.norm(W[took]-W[i], axis=1).min() < apart: continue
        v = np.array(near_.query_ball_point(W[i], .024))
        if area[v][out[v] > .35*out[i]].sum() < 3.2e-4: continue
        took.append(i); v = np.array(near_.query_ball_point(W[i], .050)); v = v[out[v] > .25*out[i]]; nn = f[t[k[i]]]; lean = W[i]-(W[v]*area[v][:, None]).sum(0)/area[v].sum(); lean -= nn*min(0, lean@nn); lean = lean/np.linalg.norm(lean) if np.linalg.norm(lean) > .004 else nn; long = float(np.clip(out[i]*2.4, .050, .072)); go = lean*.8+nn*.35; go /= np.linalg.norm(go); _, a_ = T.query(W[i]-go*long*.72); a_ = int(a_); q0 = S[a_]-f[t[a_]]*.011; tip = W[i]+go*long*.03; h_ = np.linalg.norm(tip-q0); one(q0, q0+(tip-q0)*np.clip(h_, .052, .084)/h_, f[t[a_]], .030, w(np.array([a_]))[0])
    say(f'{len(took)} leaves and {c_} tufts in the outline'); p, m, q, h = (np.concatenate(o) for o in out_); return p.astype(F), m.astype(F), q, h.astype(F), np.tile(np.array([0, .1, 0, 1], F), len(p)//4)
def grow(n):
    """after `thin`: tufts and leaves in the outline, and the clean pieces, each of these held by one bone alone. kind: 1 claw 2 antler 3 tooth 9 tuft, along: from root to tip, back: 1 on its ridge"""
    z = got(n, 'thin')
    if 'kind' in z: return
    names = Rig(n).names; a = len(z['P']); q, m, j, x, l = tufts(n, *(z[k] for k in 'PNIX'), names); P, N, I, X, K, A, B = [z['P'], q], [z['N'], m], [z['I'], j+a], [z['X'], x], [np.zeros(a, np.uint8), np.full(len(q), 9, np.uint8)], [np.zeros(a, F), l], [np.zeros(a+len(q), F)]; a += len(q)
    for kind, bone, p, i, up in hare_pieces((z['P'], z['I'])): d = np.linalg.norm(p-p[-1], axis=1); P.append(p); N.append(smooth_dirs(p, i.astype(np.int32)).astype(F)); I.append(i+a); x = np.zeros((len(p), z['X'].shape[1]), F); x[:, names.index(bone)] = 1; X.append(x); K.append(np.full(len(p), kind, np.uint8)); A.append((1-d/d.max()).astype(F)); B.append(up); a += len(p)
    keep(n, 'thin', P=np.concatenate(P), N=np.concatenate(N), I=np.concatenate(I), X=np.concatenate(X), kind=np.concatenate(K), along=np.concatenate(A), back=np.concatenate(B)); say(f'{sum(map(len, I[2:]))} triangles of claws, antlers and teeth and {len(j)} of tufts put on: {sum(map(len, I))} in all')
def whose(n):
    """for every point of the picture: which kind of piece it lies on (0 the body), how far from its root to its tip (0 to 1), how near its ridge, and the place on it"""
    c = T[n]; z = got(n, 'flat'); I = np.r_[z['I'], z['G']]; j = got(n, 'ask')['j']; px = c['px']; tri, bar = places(z['U'], I, px); have = tri >= 0
    if not have.all(): from scipy import ndimage as ni; ix = ni.distance_transform_edt(~have, return_distances=False, return_indices=True); tri, bar = tri[ix[0], ix[1]], bar[ix[0], ix[1]]
    t = tri.reshape(-1)[j]; b = bar.reshape(-1, 2)[j]; b = np.c_[b, 1-b.sum(1)].astype(F); key = lambda p: [q.tobytes() for q in np.round(p*1e5).astype(np.int32)]; o = got(n, 'thin'); of = {s: i for i, s in enumerate(key(o['P']))}; f = np.array([of[s] for s in key(z['P'])])[I[t]]; k = o['kind'][f]; return np.where((k > 0).all(1), k[:, 0], 0).astype(np.uint8), (o['along'][f]*b).sum(1), (o['back'][f]*b).sum(1), (o['P'][f]*b[..., None]).sum(1)
def bare(n):
    """after `ask`: the clean pieces are smooth. What the rays found there of the sculpt's own claw beside them is no relief of theirs"""
    z = got(n, 'ask'); k, e, w, p = whose(n); m = k > 0; z['nor'][m] = z['own'][m]; z['at'][m] = p[m]; z['rise'][m] = 0; z['fine'][m] = np.maximum(z['fine'][m], np.where(k[m] < 9, 39000, 56000).astype(z['fine'].dtype)); z['kind'] = k; z['along'] = e.astype(np.float16); z['back'] = w.astype(np.float16); keep(n, 'ask', **z); say(f'{m.sum()} points of the picture lie on claws, antlers and teeth')
for s_, more in (('thin', grow), ('ask', bare)):
    old = getattr(STEPS[s_], 'before_hare', STEPS[s_])
    def both_(n, old=old, more=more):
        old(n)
        if n == HARE: more(n)
    both_.before_hare = old; STEPS[s_] = both_
# ---------------------------------------------------------------- the body
def hare_own(q):
    """the antlers sit on the skull, not on the ears; what lies below the chin is collar and goes with the breast, not with the head"""
    l = bh_own(q); x, y, z = q.p.T; low = (l == q.i['Head']) & (y < 1.045+(.50-z)*.22); l[low] = np.where(y[low] > .99, q.i['neck_01'], q.i['spine_03']); return l
def hare_shape(s):
    """the sculpt's own claws and antlers go (clean ones come later), and the thread that hangs under his chin; the bite in his ear"""
    for K in CLAWS.values():
        for k in K:
            p = [bow(k, t) for t in (.30, .55, .80, 1.05)]
            for a, b in zip(p, p[1:]): s.rod(a, b, .0225, cut=True)
    for K in ANTLERS:
        for a, b in zip(K, K[1:]):
            if abs(a[0]) > .15: s.rod(a[:3], b[:3], .032, cut=True)
    w = ((.008, 1.026, .470), (.018, 1.002, .430), (.026, .986, .396), (.036, .973, .360))
    for a, b in zip(w, w[1:]): s.rod(a, b, .014, cut=True)
    for (x, y), r in BITE: s.rod((x, y, .15), (x, y, .60), r, cut=True)
def hare_room(p, n):
    """how much of the picture each place gets: the face most, then what he holds before the player's eyes"""
    x, y, z = abs(p[:, 0]), p[:, 1], p[:, 2]; eye = np.minimum(np.linalg.norm(p-np.array(EYES[0], F), axis=1), np.linalg.norm(p-np.array(EYES[1], F), axis=1)); face = bh_head(p); paw = step(x, .84, .94)*(y > .8); sole = (y < .03) & (n[:, 1] < -.6); behind = step(z, -.12, -.30)*(y < 1.1); return np.where(sole, .35, (1+1.25*face+.7*step(eye, .075, .035)+.35*paw-.22*behind)*np.where(y > 1.52, .85, 1))
EYES = ((.112, 1.3135, .447), (-.1105, 1.306, .445))
def hare_parts(q):
    """0 the fur of the body, 1 the collar of moss and leaves, 2 ears, 3 claws, 4 antlers, 5 teeth, 6 head, 7 arms, 8 shins and feet"""
    x, y, z = q.at.T; q.made = got(HARE, 'ask'); k = q.made['kind']; h = hue(q.R); g = ((h > 82) & (chroma(q.R) > .018)).astype(F); band = (y > .86) & (y < 1.37) & ~((z > .28) & (y > 1.05+.16*step(abs(x), .16, .24))) & (abs(x) < .46)
    moss = np.zeros(len(x), F); i = np.nonzero(band)[0]; moss[i] = around3(q.at[i], q.n[i], g[i], .045)[:, 0]; moss = (moss+.10*clouds(q.at, .03, 5) > .26) & band; ear = q.who('ear0_l', 'ear0_r', 'ear1_l', 'ear1_r') > .5; head = (q.who('Head') > .5) & ~moss; arm = (q.who('upperarm_l', 'upperarm_r', 'lowerarm_l', 'lowerarm_r', 'hand_l', 'hand_r') > .5) & ~moss; foot = (y < .15) & (abs(x) > .1)
    o = np.where(moss, 1, np.where(foot, 8, np.where(arm, 7, np.where(ear, 2, np.where(head, 6, 0))))); return np.where((k > 0) & (k < 9), k+2, o)
def hare_paint(q):
    x, y, z = q.at.T; g = q.part; n = len(x); own = np.zeros(n, F); open_ = q.soft(q.fine, 1.5); m = lambda h: np.repeat(lab(hexa(h))[None], n, 0)
    #                 fur                   moss                  ears                 claws                antlers              teeth                head                  arms                  feet
    A = q.turned([('#46392f', 1.0, .55), ('#393f2a', 1.0, .50), ('#473a32', 1.1, .55), ('#1d1815', 0, 0), ('#43332a', 0, 0), ('#8d7446', 0, 0), ('#594b40', 1.05, .62), ('#524436', 1.05, .55), ('#342b25', 1.0, .5)])
    belly = step(np.hypot(x/.31, (y-.66)/.34), 1.05, .55)*step(z, .06, .20)*(g == 0); A = A+(lab(hexa('#58493c'))-lab(hexa('#46392f')))[None]*belly[:, None]
    A[:, 0] *= (.70+.30*step(y, .02, .75))*np.where(g == 6, 1, 1+.06*step(y, 1.0, 1.3)); cup = (g == 2)*np.maximum(step(open_, .92, .55), .8*step(q.N[:, 2], .15, .60)*step(open_, .99, .85)); A[:, 0] *= 1-.42*cup; shine = np.array([.03, .02, .04, .19, .08, .14, .035, .03, .05], F)[g]*np.where((g > 2) & (g < 6), 1, .5+.5*step(open_, .5, .95))
    c_ = chroma(A); A[:, 1:] *= np.where((c_ > .027) & np.isin(g, (0, 2, 6, 7, 8)), (.027+(c_-.027)*.35)/np.maximum(c_, 1e-4), 1)[:, None].astype(F)          # no patch of him is orange
    k, along, back = q.made['kind'], q.made['along'].astype(F), q.made['back'].astype(F); rag = clouds(q.at, .022, 3)
    c_ = k == 1; ridge = step(back+.25*rag, .45, 1.05)*(1-.65*along); L = .205+.17*ridge+.05*step(along, .45, .05)*step(rag, -.4, .9); A[c_] = np.stack([L, .006+.012*ridge, .010+.026*ridge], 1)[c_]          # claws: black horn, worn paler along the back and near the root
    a_ = k == 2; ridge = step(back+.22*rag, .10, 1.10); B = mix(mix(m('#2b211a'), m('#594737'), ridge), m('#867254'), step(along+.10*rag, .78, 1.)*.7); A[a_] = B[a_]          # antlers of thorn wood
    t_ = k == 3; B = mix(m('#44331f'), m('#97815a'), step(along+.08*rag, .25, .70)); A[t_] = B[t_]
    for i, e in enumerate(EYES):          # the eyes: a black pupil in dark amber, over it a lid that falls towards the nose
        d = q.at-np.array(e, F); near_ = (np.linalg.norm(d, axis=1) < .07) & (k == 0); v0 = nz(q.n[(np.linalg.norm(d, axis=1) < .02) & (q.afar < .5)].mean(0)); u_ = nz(np.cross(np.array([0, 1, 0], F), v0))*(1 if e[0] > 0 else -1); up = np.cross(v0, u_)*(1 if e[0] > 0 else -1); s = 1+.7*q.afar; u, v = (d@u_)/s, (d@up)/s; r = np.hypot(u, v*1.04)
        if i == 0: say('the left eye looks to', v0.round(2), 'up', up.round(2), 'outward', u_.round(2))
        lid = .0095+.24*u; ball = near_*step(r, .0275, .0262)*step(v, lid+.0006, lid-.0006); iris = ball*step(r, .0232, .0220); hole = iris*step(r, .0112, .0100)*(1-.75*q.afar); rim = near_*step(r, .0375, .0335)*(1-ball); edge = rim*step(abs(v-lid), .0045, .0025)*step(r, .032, .029)
        A = mix(A, m('#2a1e16'), rim*.75); A = mix(A, m('#120d0a'), np.maximum(edge, rim*step(r, .0315, .029)*.85)); white = m('#6a5136'); white[:, 0] *= .62+.42*step(u, -.026, .026); A = mix(A, white, ball)
        amber = m('#7c4915'); amber[:, 0] *= (.66+.42*step(r, .0105, .0160)+.24*step(v, .010, -.016))*(1-.55*step(r, .0200, .0224))*(1+.10*np.sin(np.arctan2(v, u)*17+e[0]*40)*step(r, .012, .016)); A = mix(A, amber, iris); A = mix(A, m('#0e0b09'), hole); own = np.maximum(own, .82*(r < .0232)*(ball > .5)*(hole < .5)*near_); shine = np.where(hole > .5, .42, np.where(ball > .5, .24, np.where(rim > .5, .06, shine))).astype(F)
        spark = near_*step(np.hypot(u+.0055, v-.0045), .0030, .0018)*(1-q.afar); A = mix(A, m('#b9a98c'), spark*.8); own = own*(1-spark)
    t_ = np.nonzero(k == 9)[0]          # tufts and leaves wear what grows round them, dark at the root and paler at the tip
    if len(t_):
        from scipy.spatial import cKDTree
        A = A.copy(); brow = (y > 1.25) & (z > .36) & (abs(x) < .22)
        for on, from_, qu, li in ((brow[t_], (k == 0) & (own < .01) & (q.afar < .5) & (abs(abs(x)-.100) < .022) & (abs(y-1.352) < .022) & (abs(z-.462) < .03), .40, .86), (~brow[t_], (k == 0) & (q.afar < .5) & (g == 1), .55, .90)):
            j_, b_ = t_[on], np.nonzero(from_)[0]
            if not len(j_) or len(b_) < 60: continue
            b_ = np.random.default_rng(3).permutation(b_)[:200000]; d, i = cKDTree(q.at[b_]).query(q.at[j_], k=48); C_ = A[b_][i]; B = np.median(C_, 1); B[:, 0] = np.quantile(C_[:, :, 0], qu, axis=1)*li; l = along[j_]+.16*rag[j_]; B[:, 0] = B[:, 0]*(.90+.14*step(l, .15, .95))+.12*(A[j_, 0]-np.median(A[j_, 0])); A[j_] = B; shine[j_] = .03
    return A.astype(F), shine.astype(F), own.astype(F)
c.update(
    J={**c['J'], 'Head': (0, 1.21, .11)},
    extra=dict(ball_l=('ear0_l', 'Head'), ball_r=('ear0_r', 'Head')),
    chains=[dict(bones=['ear1_'+s], on='ear0_'+s, end=(x, 2.02, .40), stiff=.80, drag=.10, grav=.06, rad=.02, kind=3) for s, x in (('l', .38), ('r', -.38))],
    ends=dict(hand=(1.04, .90, .06), foot=(.42, .03, .22), ear0=(.24, 1.76, .33), ear1=(.38, 2.02, .40)),
    soft={**c['soft'], 'thigh': .105, 'calf': .088, 'foot': .045},
    lines=dict(Head=[((0, 1.21, .11), (0, 1.17, .54)), ((0, 1.21, .13), (0, 1.44, .30)), ((0, 1.21, .12), (.13, 1.16, .30)), ((0, 1.21, .12), (-.13, 1.16, .30)), ((0, 1.21, .11), (0, 1.36, .12)), ((0, 1.18, .20), (0, 1.07, .42))]),
    own=hare_own, shape=hare_shape, room=hare_room, parts=hare_parts, paint=hare_paint, tris=(8230, 3400, 1100),
    big=[((0, 1.22, .30), .30, 1.6), ((.112, 1.315, .44), .065, 1.5), ((.25, 1.51, .31), .17, 2.2), ((.96, .95, .03), .19, 1.75), ((.36, .05, .10), .19, 1.45), ((.63, .985, -.05), .13, 1.2)],
    quiet=[(.144, .35)], grain=.002, clean=.3, relief=.45, hollow=1.5, range=(.16, .80))
