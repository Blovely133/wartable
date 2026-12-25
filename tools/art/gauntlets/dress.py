"""the last hand of paint on a finished build (figures/bones.py), without building him again:
   python dress.py <bones.pkl> <out.pkl> [--side l or r] [--dir <folder with glove_l.pkl, glove_r.pkl>] [--webp <bones.webp>]
Both gauntlets are worked out at every point of the picture (skin.py; only the seals in the palms come from the sculpt). With them the leather sleeves between the blue cuff and the gauntlet (leave them as they are: --no-sleeves), and in the far version whole fingers, the new colours and a lava that still glows from thirty metres (leave it as it is: --near-only). At the end no triangle lies twice in the same place. Nothing else changes; it may be run on a build that has had it already."""
import os, sys, pickle; here = os.getcwd(); from place import BONES; os.chdir(here); import numpy as np, numba as nb, cv2; from scipy.spatial import cKDTree; import skin, turned
arg = lambda k, d=None: sys.argv[sys.argv.index(k)+1] if k in sys.argv else d
G = arg('--dir', BONES); TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); step = lambda x, a, b: np.clip((x-a)/(b-a), 0, 1)**2*(3-2*np.clip((x-a)/(b-a), 0, 1)); A3 = lambda *v: np.array(v, float); unit = lambda v: v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
@nb.njit(cache=True)
def raster(T, U, S):
    """which triangle covers each point of the picture, a little over the edge as the figure's own baker does it"""
    tri = np.full((S, S), -1, np.int32); bc = np.zeros((S, S, 3), np.float32); best = np.full((S, S), -1e9, np.float32)
    for i in range(len(T)):
        a, b, c = U[T[i, 0]]*S-.5, U[T[i, 1]]*S-.5, U[T[i, 2]]*S-.5; d = (b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(d) < 1e-9: continue
        x0, x1 = int(max(0, np.floor(min(a[0], b[0], c[0]))-1)), int(min(S-1, np.ceil(max(a[0], b[0], c[0]))+1)); y0, y1 = int(max(0, np.floor(min(a[1], b[1], c[1]))-1)), int(min(S-1, np.ceil(max(a[1], b[1], c[1]))+1)); e = -.75/max(1., np.sqrt(abs(d)))
        for y in range(y0, y1+1):
            for x in range(x0, x1+1):
                p = ((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(y-c[1]))/d; q = ((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(y-c[1]))/d; r = 1-p-q; m = min(p, q, r)
                if m >= e and m > best[y, x]: best[y, x] = min(m, 0.); tri[y, x] = i; bc[y, x, 0] = p; bc[y, x, 1] = q; bc[y, x, 2] = r
    return tri, bc
def main():
    rec = pickle.load(open(sys.argv[1], 'rb')); tex = rec['tex'].copy(); S = tex.shape[0]; assert tex.dtype == np.uint8; T = np.asarray(rec['lods'][0]).reshape(-1, 3).astype(np.int64); V, U, who = np.asarray(rec['V'], float), np.asarray(rec['U'], float), np.asarray(rec['who']); parts = list(rec['parts']); tri, bc = raster(T, U, S); flat = tex.reshape(-1, 4); new = flat.copy(); mine = np.zeros(S*S, bool)
    for sd in arg('--side', 'lr'): ix, new[ix] = painted(rec, sd, T, tri, bc); mine[ix] = True
    if 'coat_top' in parts and '--no-sleeves' not in sys.argv: sleeves(rec, T, V, who, parts, tri, bc, flat, new, mine)
    # the margin round each piece of the picture, or the old paint would show in the seams from afar
    hole = np.uint8(tri < 0); _, lab = cv2.distanceTransformWithLabels(hole, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); at = np.zeros(lab.max()+1, int); z = np.nonzero(tri.ravel() >= 0)[0]; at[lab.ravel()[z]] = z; src = at[lab.ravel()]; m = (tri.ravel() < 0) & mine[src]; new[m] = new[src[m]]
    rec['tex'] = new.reshape(S, S, 4); far_fingers(rec, parts); distant(rec, parts); embers(rec, parts); undouble(rec); pickle.dump(rec, open(sys.argv[2], 'wb')); print('changed', round(float((mine | m).mean()), 3), 'of the picture; written', sys.argv[2])
    if '--webp' in sys.argv: a = rec['tex'].copy(); a[..., 3] = np.round(cv2.GaussianBlur(a[..., 3], (0, 0), .8)/255.*31)*255/31; cv2.imwrite(arg('--webp'), cv2.cvtColor(a, cv2.COLOR_RGBA2BGRA), [cv2.IMWRITE_WEBP_QUALITY, 86])
def pieces(rec, part, T):
    """the name of the ring, plate or ball each triangle belongs to. Points that were added after the unwrapping take what the nearest old one has"""
    k, V = np.asarray(rec['piece']), np.asarray(rec['V'], float); k = np.concatenate([k, np.full(len(V)-len(k), -1, k.dtype)]); own = np.asarray(rec['who']) == rec['parts'].index(part); old, new = np.nonzero(own & (k >= 0))[0], np.nonzero(own & (k < 0))[0]
    if len(new): k[new] = k[old[cKDTree(V[old]).query(V[new])[1]]]
    return np.array(rec['pieces'][part])[k[T[:, 0]]]
def seal(sd):
    """the sign in the palm as it was carved: colour and light at any place near it"""
    g = pickle.load(open(f'{G}/glove_{sd}.pkl', 'rb')); D, F = np.asarray(g['V'], float)*A3(1 if sd == 'l' else -1, 1, 1), np.asarray(g['F']); c = D[F].mean(1); F_ = np.nonzero((np.asarray(g['piece'])[F[:, 0]] == list(g['names']).index('hand')) & (np.hypot(c[:, 0]-.128, c[:, 2]+.004) < .027) & (c[:, 1] < -.01) & ~np.asarray(g['made'])[F[:, 0]])[0]; F, C = F[F_], np.asarray(g['C'], float)[F_]
    rng = np.random.default_rng(5); a = D[F]; ar = np.linalg.norm(np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0]), axis=1); n = 60000; i = np.searchsorted(np.cumsum(ar)/ar.sum(), rng.random(n)).clip(0, len(F)-1); r1, r2 = np.sqrt(rng.random(n)), rng.random(n); B = np.stack([1-r1, r1*(1-r2), r1*r2], 1); tree = cKDTree(np.einsum('nki,nk->ni', D[F[i]], B)); uv = np.einsum('nki,nk->ni', C[i], B); H = g['gl'].shape[0]; iy, ix = ((1-uv[:, 1])*H).astype(int).clip(0, H-1), (uv[:, 0]*H).astype(int).clip(0, H-1); own = np.concatenate([np.asarray(g['base'], np.float32)[iy, ix][:, :3], np.asarray(g['mr'], np.float32)[iy, ix][:, [2, 1]], np.asarray(g['gl'], np.float32)[iy, ix][:, None]], 1)
    def ask(P):
        out = np.zeros((len(P), 4)); m = np.nonzero((np.hypot(P[:, 0]-.128, P[:, 2]+.004) < .027) & (P[:, 1] < 0))[0]
        if len(m): d, j = tree.query(P[m], k=24); w = np.exp(-(d/.00060)**2*.5)+1e-6; w /= w.sum(1, keepdims=True); v = np.exp(-(d/.0012)**2*.5)+1e-6; v /= v.sum(1, keepdims=True); o = (own[j]*w[..., None]).sum(1).astype(np.float32); out[m] = compose(sd, o, o[:, 5:6], (own[j][..., 5]*v).sum(1)[:, None].astype(np.float32))/255.
        return out
    return ask
def mean(C, A):
    """several looks at one point -> one. Light and shine share a channel, so a point glows clearly or not at all"""
    g = A > .5; on = g.sum(0)*2 >= len(A); w = np.where(g == on, 1., 0.); w /= w.sum(0); lin = np.where(C > .04045, ((C+.055)/1.055)**2.4, C/12.92); c = (lin*w[..., None]).sum(0); return np.where(c > .0031308, 1.055*np.maximum(c, 1e-9)**(1/2.4)-.055, c*12.92), (A*w).sum(0)
def painted(rec, sd, T, tri, bc, n=50000):
    """skin.py at every point of the picture that belongs to one gauntlet, four times each -> which points, their paint"""
    S = tri.shape[0]; V, N, U = (np.asarray(rec[k], float) for k in 'VNU'); part = 'glove_'+sd; who = np.asarray(rec['who']); own = np.nonzero(who[T[:, 0]] == rec['parts'].index(part))[0]; name = np.full(len(T), '', dtype='U8'); name[own] = pieces(rec, part, T[own]); ix = np.nonzero(np.isin(tri.ravel(), own))[0]; s = A3(1 if sd == 'l' else -1, 1, 1); h = np.asarray(rec['J'], float)[list(rec['names']).index('hand_'+sd)]; X, M = (V-h)*s, N*s; pic, ask = skin.maps(sd == 'l'), seal(sd); out = np.zeros((len(ix), 4), np.uint8)
    for i in range(0, len(ix), n):
        k = tri.ravel()[ix[i:i+n]]; f = T[k]; w = bc.reshape(-1, 3)[ix[i:i+n]].astype(float); (a, b, c) = (U[f[:, j]]*S for j in range(3)); d = ((b[:, 1]-c[:, 1])*(a[:, 0]-c[:, 0])+(c[:, 0]-b[:, 0])*(a[:, 1]-c[:, 1]))[:, None]; dx, dy = np.stack([b[:, 1]-c[:, 1], c[:, 1]-a[:, 1], a[:, 1]-b[:, 1]], 1)/d, np.stack([c[:, 0]-b[:, 0], a[:, 0]-c[:, 0], b[:, 0]-a[:, 0]], 1)/d; q = X[f]; face = unit(np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0]))*s[0]; C, A = [], []
        for x, y in ((-.25, -.25), (.25, -.25), (-.25, .25), (.25, .25)): W = np.clip(w+x*dx+y*dy, 0, 1); W /= W.sum(1, keepdims=True); P = np.einsum('nki,nk->ni', q, W); o = ask(P); c_, a_ = skin.skin(sd == 'l', P, unit(np.einsum('nki,nk->ni', M[f], W)), face, name[k], o[:, :3], o[:, 3], pic); C.append(c_); A.append(a_)
        c_, a_ = mean(np.stack(C), np.stack(A)); out[i:i+n] = np.uint8(np.clip(np.c_[c_, a_], 0, 1)*255+.5)
    print(sd, 'points of the picture', len(ix), 'light and dark 5/25/50/75/95', np.percentile(out[:, :3]@A3(.3, .59, .11)/255, [5, 25, 50, 75, 95]).round(3), 'glowing', round(float((out[:, 3] > 127).mean()), 3)); return ix, out
def embers(rec, parts, wide=.0040, edge=4):
    """thirty metres away the fine lines of the lava are thinner than a point of the screen and go out. The far version of cuff and back of the hand has a small picture of its own, on the free place that bones.py keeps, with lines that are 8 mm wider"""
    if len(rec['lods']) < 3 or 'glove_r' not in parts or '--near-only' in sys.argv or 'spare' not in rec: return
    T = np.asarray(rec['lods'][2]).reshape(-1, 3).astype(np.int64); own = np.nonzero(np.asarray(rec['who'])[T[:, 0]] == parts.index('glove_r'))[0]; name = pieces(rec, 'glove_r', T[own]); S = rec['tex'].shape[0]; h = np.asarray(rec['J'], float)[list(rec['names']).index('hand_r')]; X = (np.asarray(rec['V'], float)-h)*A3(-1, 1, 1); a = X[T[own]]; fn = unit(np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0]))*-1; pic = skin.maps(False)
    b = np.asarray(rec['spare'], float)*S; (x0, y0), (x1, y1) = np.ceil(b.min(0)).astype(int), np.floor(b.max(0)).astype(int); e = np.roll(b, -1, 0)-b; assert abs((x1-x0)*(y1-y0)/abs(e[0][0]*e[1][1]-e[0][1]*e[1][0])-1) < .12, 'the free place lies askew'; turned_ = y1-y0 > x1-x0; box = rec['tex'][y0:y1, x0:x1]; box = box.transpose(1, 0, 2) if turned_ else box; M, L = box.shape[:2]
    for what, p0, p1 in (('Cuff', 0, int(L*.78)), ('hand', int(L*.78), L)):
        row = own[(name == what) & ((fn[:, 1] > .25) if what == 'hand' else True)]; t = T[row]; W, H = p1-p0-2*edge, M-2*edge
        if not len(t): continue
        q = X[t]; y, x = np.mgrid[:H, :W]; x, y = x.ravel()/(W-1), y.ravel()/(H-1)
        if what == 'Cuff':          # rolled out: round the arm, along it
            an = np.arctan2(q[..., 2]/.1, q[..., 1]/.08); an = np.where(an-an[:, :1] > np.pi, an-2*np.pi, np.where(an-an[:, :1] < -np.pi, an+2*np.pi, an)); lo, hi = an.min(), an.max(); at = np.stack([(an-lo)/(hi-lo), (-.030-q[..., 0])/.236], -1); A_, u = lo+x*(hi-lo), -.030-y*.236; P = turned.cone(u, np.arctan2(np.sin(A_)*.1/(.080+.066*np.clip(-u/.262, 0, 1)**1.25), np.cos(A_)*.08/(.058+.056*np.clip(-u/.262, 0, 1)**1.25)), .003); N = unit(P*A3(0, 1, 1)+A3(-.02, 0, 0))
        else: lo, hi = q.min((0, 1)), q.max((0, 1)); at = np.stack([(q[..., 2]-lo[2])/(hi[2]-lo[2]), (hi[0]-q[..., 0])/(hi[0]-lo[0])], -1); P = np.stack([hi[0]-y*(hi[0]-lo[0]), np.full(W*H, .045), lo[2]+x*(hi[2]-lo[2])], 1); N = np.tile(A3(0, 1, 0), (len(P), 1))
        fire = skin.Fire(pic, wide); c, a_, _ = skin.rock(skin.At(P, N, N), lambda Z: fire(Z, 'cuff' if what == 'Cuff' else 'back'), chips=40.); a_ = np.where(a_ > .5, .94, a_); box[:, p0:p1] = np.pad(np.uint8(np.clip(np.c_[c, a_], 0, 1)*255+.5).reshape(H, W, 4), ((edge, edge), (edge, edge), (0, 0)), 'edge')
        at = np.clip(at, 0, 1)*[W-1, H-1]+[p0+edge+.5, edge+.5]; at = (at[..., ::-1] if turned_ else at)+[x0, y0]; k = t.ravel(); n0 = len(rec['V']); add = {m: rec[m][k] for m in ('V', 'N', 'bi', 'bw', 'ao', 'who')}; add['U'] = at.reshape(-1, 2)/S; rec.update({m: np.concatenate([rec[m], add[m].astype(rec[m].dtype)]) for m in add}); X = np.concatenate([X, X[k]]); T[row] = np.arange(n0, n0+len(k)).reshape(-1, 3); print('embers for the far', what, len(t), 'triangles, picture', W, 'x', H, 'glowing', round(float((a_ > .5).mean()), 3))
    rec['lods'][2] = T.astype(np.uint32).ravel()
def undouble(rec, fine=2e-4):
    """two triangles in the same place flicker: of two that look the same way one goes, of two that look away from each other both"""
    for l, t in enumerate(rec['lods']):
        T = np.asarray(t).reshape(-1, 3).astype(np.int64); K = np.round(np.asarray(rec['V'], float)/fine).astype(np.int64); u, k = np.unique(K, axis=0, return_inverse=True); k = k.ravel()[T]; flat = (k[:, 0] == k[:, 1]) | (k[:, 1] == k[:, 2]) | (k[:, 0] == k[:, 2]); o = np.argsort(k, 1); p = np.take_along_axis(k, o, 1); turn = np.isin(o@[9, 3, 1], [0*9+1*3+2, 1*9+2*3+0, 2*9+0*3+1]); _, g = np.unique(p, axis=0, return_inverse=True); g = g.ravel(); n = g.max()+1; a, b = np.bincount(g[~flat], turn[~flat], n), np.bincount(g[~flat], ~turn[~flat], n); keep = np.zeros(len(T), bool)
        for side, more in ((True, a > b), (False, b > a)): i = np.nonzero(~flat & (turn == side) & more[g])[0]; keep[i[np.unique(g[i], return_index=True)[1]]] = True
        rec['lods'][l] = T[keep].astype(np.uint32).ravel(); print('level', l, 'triangles', len(T), 'lying twice or without any size', int((~keep).sum()))
def noise(P, f, seed=0):
    """soft random waves between about -1 and 1; f: how many of them on a metre, one number for each direction"""
    Q = np.asarray(P, float)*np.asarray(f, float)+seed*17.13; i = np.floor(Q).astype(np.int64); q = Q-i; q = q*q*(3-2*q); out = 0.
    for k in range(8):
        b = np.array([k & 1, k >> 1 & 1, k >> 2]); j = i+b; h = (j[:, 0]*374761393+j[:, 1]*668265263+j[:, 2]*2147483647+seed*974634777) & 0xffffffff; h = ((h ^ h >> 13)*1274126177) & 0xffffffff; h = (h ^ h >> 16)/4294967295.; out = out+h*np.prod(np.where(b, q, 1-q), 1)
    return out*2-1
def sleeves(rec, T, V, who, parts, tri, bc, flat, new, mine):
    """what shows between the blue cuff and the gauntlet: dry old leather, bound round with strips from the elbow down and held by a riveted strap. Shiny and red as it was in the drawing it read as raw flesh from his own eyes"""
    S = tri.shape[0]; ix = np.nonzero(np.where(tri >= 0, who[T[np.maximum(tri, 0), 0]], -1).ravel() == parts.index('coat_top'))[0]; w = np.clip(bc.reshape(-1, 3)[ix].astype(float), 0, 1); w /= w.sum(1, keepdims=True); P = np.einsum('nki,nk->ni', V[T[tri.ravel()[ix]]], w); s = np.abs(P[:, 0]); e = (s-.440)*.933-(P[:, 1]-1.653)*.36; on = (e > .009) & (s > .30); ix, P, s = ix[on], P[on], s[on]; mine[ix] = True
    lum = np.zeros((S, S), np.float32); ok = lum.copy(); lum.ravel()[ix] = flat[ix, :3]@np.float32([.3, .59, .11])/255; ok.ravel()[ix] = 1; blur = lambda k: (cv2.GaussianBlur(lum, (0, 0), k)/np.maximum(cv2.GaussianBlur(ok, (0, 0), k), 1e-3)).ravel()[ix]; fold = np.clip(blur(1.)/np.maximum(blur(14.), .02), .35, 2.2)          # the painted folds without their colour
    a = np.arctan2(P[:, 1]-1.667, P[:, 2]+.061); R = .092; col = lambda *v: np.array(v, float)[None]; mix = lambda p, q, t: p*(1-t[:, None])+q*t[:, None]; thin = lambda d, r: np.clip(1-np.abs(d)/r, 0, 1); n1, n2 = noise(P, (30, 30, 30), 1), noise(P, (95, 95, 95), 2)
    c = mix(col(.150, .127, .110), col(.262, .230, .198), np.clip(.42+.32*n1+.22*n2, 0, 1))*(fold**.75)[:, None]; sp = .020+.03*step(fold, 1.1, 1.7)
    # strips wound round the arm: a spiral, so it closes by itself; each lies with its worn edge on the one before
    at = .512+.010*np.sin(a+.6); u = (s-.512)/.0315+a/(2*np.pi)+.13*noise(P, (9, 9, 9), 3); i = np.floor(u); q = u-i; h = np.modf(np.abs(np.sin(i*127.1+np.sign(P[:, 0])*31.7)*43758.5))[0]; fib = .6*noise(P, (260, 26, 26), 4)+.4*noise(P, (120, 60, 60), 5)
    b = mix(col(.155, .134, .118), col(.255, .226, .196), np.clip(.40+.34*fib+.20*n1, 0, 1))*(.80+.42*h)[:, None]*(fold**.35)[:, None]*(1.10-.26*q)[:, None]; edge = step(q, .20, .04)*np.clip(.62+.5*noise(P, (70, 45, 45), 6), 0, 1); b = mix(b, col(.430, .388, .335), edge*.72); b = b*(1-.74*step(q, .74, .99))[:, None]; crack = step(np.abs(noise(P, (60, 170, 170), 7)), .10, .02)*step(noise(P, (18, 18, 18), 8), .0, .35); b = b*(1-.45*crack)[:, None]
    k = step(s-at, -.0025, .0025); c = mix(c, b, k); sp = np.where(k > .5, .016+.05*edge, sp)
    # the strap that holds them: thick dark leather, rubbed edges, twelve rivets, a buckle on the upper side
    d = np.abs(s-at); c = c*(1-.62*step(d, .0235, .0135))[:, None]; strap = step(d, .0163, .0120); st = mix(col(.098, .080, .068), col(.170, .140, .118), np.clip(.45+.5*n2, 0, 1)); st = mix(st, col(.390, .335, .275), step(d, .0095, .0125)*np.clip(.60+.6*n2, 0, 1)*.75); m = 12; f = np.hypot((a/(2*np.pi)*m % 1-.5)*2*np.pi*R/m, s-at); st = st*(1-.65*step(f, .0112, .0078))[:, None]; st = mix(st, col(.520, .450, .325)*np.clip(1.22-f/.0088, .35, 1.15)[:, None], step(f, .0082, .0040)); c = mix(c, st, strap); sp = np.where(strap > .5, np.where(f < .0050, .24, .030), sp)
    v = (np.angle(np.exp(1j*(a-1.80))))*R; box = lambda hw, hh: np.maximum(np.abs(v)-hw, np.abs(s-at)-hh); o, n = box(.0195, .0205), box(.0110, .0115); c = c*(1-.65*step(o, .0055, .0005))[:, None]; ring = step(o, .0016, -.0016)*step(n, -.0016, .0016); pin = step(np.abs(s-at), .0040, .0012)*step(np.abs(v), .0170, .0140); inn = step(n, .0010, -.0016); c = mix(c, col(.052, .044, .040), inn*.80); c = mix(c, col(.300, .298, .305)*(1+.40*n2)[:, None], np.maximum(ring, pin*.85)); c = mix(c, col(.560, .555, .550), ring*step(np.abs(o+.0040), .0030, .0006)*np.clip(.45+.7*n1, 0, 1)*.8); sp = np.where(np.maximum(ring, pin) > .5, .24, sp)          # black iron, only its ridge is rubbed bright
    # the hem of the blue sleeve and what else is of red leather on the arm: the same colour, but dry
    al = np.nonzero(np.where(tri >= 0, who[T[np.maximum(tri, 0), 0]], -1).ravel() == parts.index('coat_top'))[0]; far = np.abs(np.einsum('nki,nk->ni', V[T[tri.ravel()[al]]], np.clip(bc.reshape(-1, 3)[al], 0, 1))[:, 0]) > .30; al = np.setdiff1d(al[far], ix); q = flat[al, :3]/255.; g = q@np.array([.3, .59, .11]); red = step(q[:, 0]/np.maximum(q[:, 2], .02), 1.25, 1.75)*step(g, .42, .28); q = mix(q, g[:, None]*col(1.13, .97, .82), red*.62); new[al, :3] = np.uint8(np.clip(q, 0, 1)*255+.5); new[al, 3] = np.uint8(flat[al, 3]*(1-.72*red)+.5); mine[al] = True
    new[ix, :3] = np.uint8(np.clip(c, 0, 1)*255+.5); new[ix, 3] = np.uint8(np.clip(sp, 0, .47)*255+.5); print('sleeves: points of the picture', len(ix), 'colour before', np.median(flat[ix, :3], 0), 'now', np.median(new[ix, :3], 0), 'shine before', np.median(flat[ix, 3]), 'now', np.median(new[ix, 3]))
def laid(rec, near, bad, tris, part, owner):
    """lays triangles of the far version onto the picture of the fine one (tools/art/far.py), without ever running over into the picture of another part: that is how an orange spot came onto the hand of the sea"""
    import far; tex, lods, grid = rec['tex'], rec['lods'], far.GRID; pack = lambda t: np.asarray(t).astype(np.uint32).ravel(); g = tex.copy(); g[owner != part, :3] = 255, 0, 255; i = [(a, b) for a in range(9) for b in range(9-a)]; g9 = np.array([[(a+1/3)/9, (b+1/3)/9] for a, b in i]); far.GRID = np.concatenate([1-g9.sum(1, keepdims=True), g9], 1)
    rec['tex'], rec['lods'] = g, [pack(near), None, pack(tris)]; far.relay(rec, bad, lambda *a: 0, 20000, 2); t = far.tri(rec['lods'][2]); rec['tex'], rec['lods'], far.GRID = tex, lods, grid; return t
def owners(rec, parts):
    """to which part each point of the picture belongs, the margins with it"""
    T = np.asarray(rec['lods'][0]).reshape(-1, 3).astype(np.int64); tri, _ = raster(T, np.asarray(rec['U'], float), rec['tex'].shape[0]); _, lab = cv2.distanceTransformWithLabels(np.uint8(tri < 0), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); at = np.zeros(lab.max()+1, int); z = np.nonzero(tri.ravel() >= 0)[0]; at[lab.ravel()[z]] = z; return np.asarray(rec['who'])[T[tri.ravel()[at[lab.ravel()]], 0]].reshape(tri.shape)
def far_fingers(rec, parts, sides=5):
    """from a dozen metres on his fingers were loose thorns: the cut leaves a small closed piece only a sliver. Here each finger becomes one closed tube of 33 triangles that bends in its joint, measured on the fine version"""
    if len(rec['lods']) < 3 or '--near-only' in sys.argv: return
    sys.path.insert(0, TOOLS); from far import tri as three; owner = owners(rec, parts); names = list(rec['names']); J = np.asarray(rec['J'], float); pack = lambda t: np.asarray(t).astype(np.uint32).ravel(); an = np.arange(sides)/sides*2*np.pi
    for sd in 'lr':
        part = parts.index('glove_'+sd); who = np.asarray(rec['who']); main = np.asarray(rec['bi'])[np.arange(len(who)), np.asarray(rec['bw']).argmax(1)]; near, T = three(rec['lods'][0]), three(rec['lods'][2]); ids = [(names.index(f'f_{sd}{j}a'), names.index(f'f_{sd}{j}b')) for j in range(5)]; gone = (who[T[:, 0]] == part) & np.isin(main[T[:, 0]], np.ravel(ids)); T = T[~gone]; count = 0
        for a, b in ids:
            n_ = near[(who[near[:, 0]] == part) & np.isin(main[near[:, 0]], (a, b))]; k = np.unique(n_); X = np.asarray(rec['V'], float)[k]; mb = main[k] == b; p0, p1 = J[a], J[b]; da = unit(p1-p0); db = unit(X[mb].mean(0)-p1); la, lb = (p1-p0)@da, ((X[mb]-p1)@db).max(); up = unit(np.cross(da, np.cross(A3(0, 1, 0), da))); P, N, W = [], [], []
            for o, d, at, win, share, lean in ((p0, da, -.004, .020, 0., 0.), (p1, unit(da+db), 0., .016, .5, 0.), (p1, db, lb*.60, .016, 1., 0.), (p1, db, lb*.965, .012, 1., .7)):
                u = unit(up-d*(up@d)); w = np.cross(d, u); c = o+d*at; q = X-c; h = q@d; q = q-h[:, None]*d; near_ = np.abs(h) < win
                if near_.sum() < 6: near_ = np.argsort(np.abs(h))[:12]
                q = q[near_]; r = np.linalg.norm(q, axis=1); t = np.arctan2(q@w, q@u)
                for f in an: m = np.abs(np.angle(np.exp(1j*(t-f)))) < .75; e = u*np.cos(f)+w*np.sin(f); P.append(c+e*(np.percentile(r[m], 85) if m.any() else np.median(r))*1.09); N.append(unit(e+d*lean)); W.append(share)
            n0 = len(rec['V']); P, N, W = np.array(P), np.array(N), np.array(W); R = np.arange(4*sides).reshape(4, sides); t = []
            for r0, r1 in zip(R, R[1:]):
                for i in range(sides): l = (i+1) % sides; t += [(r0[i], r1[i], r1[l]), (r0[i], r1[l], r0[l])]
            t += [(R[3][0], R[3][i], R[3][i+1]) for i in range(1, sides-1)]; t = np.array(t); v = P[t]; w = (np.cross(v[:, 1]-v[:, 0], v[:, 2]-v[:, 0])*N[t].sum(1)).sum(1) < 0; t[w] = t[w][:, ::-1]
            bi = np.zeros((len(P), 4), rec['bi'].dtype); bw = np.zeros((len(P), 4), rec['bw'].dtype); bi[:, 0], bi[:, 1] = a, b; bw[:, 0], bw[:, 1] = 1-W, W; full = W == 1; bi[full, 0], bi[full, 1], bw[full, 0], bw[full, 1] = b, 0, 1, 0; bi[W == 0, 1] = 0; close = k[cKDTree(X).query(P)[1]]; add = dict(V=P, N=N, U=rec['U'][close], bi=bi, bw=bw, ao=rec['ao'][close], who=np.full(len(P), part)); rec.update({m: np.concatenate([rec[m], add[m].astype(rec[m].dtype)]) for m in add})
            T = np.concatenate([T, laid(rec, n_, np.ones(len(t), bool), t+n0, part, owner)]); count += len(t)
        rec['lods'][2] = pack(T); print('far fingers', sd, int(gone.sum()), 'triangles before,', count, 'now')
def distant(rec, parts, only=('glove_l', 'glove_r', 'coat_top'), much=50, many=60000):
    """the far version took its pieces of the picture before the new paint was on it: the few triangles that now show quite another colour than the fine version does in the same place (an orange fingertip on the hand of the sea) are laid anew. Not the middle one: its lines are fine, and new pieces only break them into splinters"""
    if len(rec['lods']) < 3 or '--near-only' in sys.argv: return
    sys.path.insert(0, TOOLS); from far import shape, show, tri as three; owner = owners(rec, parts); g = np.array([[(i+1/3)/9, (j+1/3)/9] for i in range(9) for j in range(9-i)]); g = np.concatenate([1-g.sum(1, keepdims=True), g], 1); pack = lambda t: np.asarray(t).astype(np.uint32).ravel()
    for level in (2,):
        for name in only:
            i = parts.index(name); V, U, tex, who = np.asarray(rec['V'], np.float32), np.asarray(rec['U'], np.float32), rec['tex'], np.asarray(rec['who']); near, T = three(rec['lods'][0]), three(rec['lods'][level]).copy(); arm = lambda t: np.abs(V[t].mean(1)[:, 0]) > .30; n_, t_ = near[(who[near[:, 0]] == i) & arm(near)], np.nonzero((who[T[:, 0]] == i) & arm(T))[0]; f = T[t_]
            _, n, _, a = shape(V, U, n_); rng = np.random.default_rng(1); j = rng.choice(len(n_), many, p=a/a.sum()); b = rng.dirichlet((1, 1, 1), many)[..., None]; tree = cKDTree(np.concatenate([(V[n_[j]]*b).sum(1), n[j]*.04], 1)); C = show(tex, (U[n_[j]]*b).sum(1)); _, fn, _, fa = shape(V, U, f); q = np.einsum('gk,fkc->fgc', g, V[f]); c = C[tree.query(np.concatenate([q, np.repeat(fn[:, None]*.04, len(g), 1)], 2), k=9)[1]]; want = np.median(c, 2)
            off = lambda uv: np.linalg.norm(show(tex, np.einsum('gk,fkc->fgc', g, uv)).mean(1)-want.mean(1), axis=1); m = off(U[f]); bad = m > much; w = fa/fa.sum()
            if bad.any(): T[t_[bad]] = laid(rec, n_, None, f[bad], i, owner); rec['lods'][level] = pack(T)
            m2 = off(np.asarray(rec['U'], np.float32)[T[t_]]); print('far version of', name, len(f), 'triangles, laid anew', int(bad.sum()), '; colour off by %.1f before, %.1f now' % ((m*w).sum(), (m2*w).sum()))
def compose(sd, o, gl, soft):
    """o: colour, metal, roughness, light of its own picture -> colour and shine for the game"""
    c, me, ro = np.clip(o[:, :3], 0, 1), o[:, 3:4], o[:, 4:5]; g = (c@np.array([.3, .59, .11], np.float32))[:, None]
    # the sun of the game is warm: old steel has to be bluer and darker in the paint than it is meant to look; what is worn bright stays
    tint = np.float32([.86, .96, 1.12]) if sd == 'l' else np.float32([.95, .98, 1.04]); w = me*(1-step(gl, .05, .20)); warm = step(c[:, :1]-c[:, 2:3], .03, .10); w = w*(1-warm)          # brass and copper keep their own colour
    hi = step(g, .26, .60); tint = tint*(1-hi)+np.float32([.95, .985, 1.04])*hi; c = c*(1-w)+c*tint*(.74+.32*step(g, .10, .42))*w; c = np.clip(c*1.06+.006, 0, 1)
    if sd == 'l': k = step(soft/.86, .34, .90); line = (step(gl, .30, .50)*step(c[:, 1:2]-c[:, :1], .10, .30)).astype(np.float32); c = c*(1-line)+(np.float32([.02, .42, .45])*(1-k)+np.float32([.34, .93, .88])*k)*line          # light that lies in a groove: deep at its edges, bright along the middle
    # the flat old steel hardly shines, what is rubbed bright does: so the light runs along edges, rivets and fingertips when he turns his hand
    sp = np.clip(.05+me*(.07+.42*step(g, .10, .46))*(1.15-.6*ro), 0, .47)
    # light and shine share one channel, and everything over the middle counts as a full mirror: so a place either glows clearly or not at all. What is only warm is painted warm
    lit = gl > .46; c = np.clip(c*(1+.45*step(gl, .06, .46)*~lit), 0, 1); a = np.where(lit, .5+.5*np.clip(.70+.34*(gl-.46)/.40, 0, .98), sp*(1-.8*step(gl, .05, .30))); return np.uint8(np.clip(np.concatenate([c, a], 1)*255+.5, 0, 255))
if __name__ == '__main__': main()
