"""dense giant hands -> assets/fx/hands.bin.gz (the form js/looks/hands.js reads).   python pack_hands.py <dense.pkl> [out] [near 1300] [far 350]
dense.pkl: dict(open=(V, F), fist=(V, F)), 1 = wrist to the tip of the middle finger. Normals per corner come from the dense sculpt, so that broad planes stay flat and edges stay crisp."""
import sys, os, json, gzip, pickle, subprocess; from shapes import *; from scipy import sparse; from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); from place import ART, WORK, HANDS
def node(mode, targets, *arrays):
    fn = f'{WORK}/tmp_{os.getpid()}'; m = dict(mode=mode, targets=targets, parts=[]); o = 0
    with open(fn+'.bin', 'wb') as f:
        for a in arrays: b = np.ascontiguousarray(a).tobytes(); m['parts'].append([str(a.dtype), o, a.size]); f.write(b); o += len(b)
    json.dump(m, open(fn+'.json', 'w')); r = subprocess.run(['node', ART+'/simplify.mjs', fn], capture_output=True, text=True)
    if r.returncode: raise RuntimeError(r.stderr[-1500:])
    out = [np.frombuffer(open(f'{fn}.{i}.out', 'rb').read(), np.uint32).copy().reshape(-1, 3).astype(int) for i in range(len(json.loads(r.stdout.strip().splitlines()[-1])))]
    for e in ['.bin', '.json']+[f'.{i}.out' for i in range(len(out))]: os.remove(fn+e)
    return out
def links(F, n): e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); L = sparse.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)).tocsr(); L = L+L.T; L.data[:] = 1; return L
def soften(L, x, k, w=.6): d = 1/np.maximum(np.asarray(L.sum(1)).ravel(), 1); d = d if x.ndim == 1 else d[:, None]; [x := (1-w)*x+w*d*(L@x) for _ in range(k)]; return x
def worn(V, F, N, L, scales=(.012, .030)):
    """-1 deep crack ... 1 worn edge"""
    e = np.median(np.linalg.norm(V[F[:4000, 0]]-V[F[:4000, 1]], axis=1)); out = 0
    for s, w in zip(scales, (.45, .55)): k = int(np.clip((s/e)**2*1.6, 3, 160)); h = ((V-soften(L, V, k))*N).sum(1); out = out+w*np.clip(h/(s*.34), -1, 1)
    return out
def level(V, F, N, op, ed, tris, R, crease=38):
    if len(F) > tris: I = node('near', [int(tris)], V.astype(np.float32), (N*1.).astype(np.float32), F.astype(np.uint32).ravel())[0]
    else: I = F
    # the normal at every corner: what the dense sculpt shows on this triangle near this corner
    a = V[I]; fn = unit(np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0])); NF = unit(np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]])); C = np.zeros((len(I), 3, 3)); rng = np.random.default_rng(1); reach = np.linalg.norm(a[:, 1]-a[:, 0], axis=1).mean()*.5
    for s in range(28):
        w = rng.dirichlet((1, 1, 1), len(I)); p = np.einsum('nk,nkj->nj', w, a); up, tu, _, _ = R.cast(p-fn*1e-4, fn); dn, td, _, _ = R.cast(p+fn*1e-4, -fn); tu = np.where(up >= 0, tu, 9); td = np.where(dn >= 0, td, 9); hit = np.where(tu < td, up, dn); ok = np.minimum(tu, td) < reach; n = np.where(ok[:, None], NF[hit.clip(0)], fn); n = np.where((n*fn).sum(1)[:, None] > .1, n, fn); C += w[:, :, None]**2*n[:, None]
    C = unit(C); out = [], [], [], [], np.zeros_like(I); at = [[] for _ in range(len(V))]
    for t, tri in enumerate(I):
        for k, v in enumerate(tri): at[v].append((t, k))
    lim = np.cos(np.radians(crease))
    for v in np.unique(I):
        groups = []
        for t, k in at[v]:
            n = C[t, k]
            for g in groups:
                if unit(g[0])@n > lim: g[0] = g[0]+n; g[1].append((t, k)); break
            else: groups.append([n.copy(), [(t, k)]])
        for n, who in groups:
            i = len(out[0]); out[0].append(V[v]); out[1].append(unit(n)); out[2].append(op[v]); out[3].append(ed[v])
            for t, k in who: out[4][t, k] = i
    return [np.array(x) for x in out]
def prepare(V, F):
    N = normals(V, F); L = links(F, len(V)); Ns = unit(soften(L, N, 2)); R = Rays(V, F); op = openness(V, Ns, R, 64, .9, .003); return Ns, np.clip(soften(L, op, 4), 0, 1), np.clip(soften(L, worn(V, F, Ns, L), 2), -1, 1), R
def pack(H, out, near=1300, far=350, crease=38):
    data = b''; head = {}; keep = {}
    def put(a): nonlocal data; o = len(data); b = a.tobytes(); data += b+b'\0'*(-len(b) % 4); return o
    for name in ('fist', 'open'):
        head[name] = []; keep[name] = []
        for tris, (V, F) in ((near, H[name]), (far, H.get(name+'_far', H[name]))):          # the small one may be cut from a plainer hand
            N, op, ed, R = prepare(V, F)
            P, Nn, o, e, I = level(V, F, N, op, ed, tris, R, crease); s = float(np.abs(P).max()*1.0001); q = np.c_[P/s, o]; head[name].append(dict(v=len(P), t=len(I), s=round(s, 5), p=put(np.round(q*32767).astype('<i2')), n=put(np.round(np.c_[Nn, e]*127).astype('i1')), i=put(I.astype('<u2')))); keep[name].append((P, Nn, o, e, I)); print(name, len(I), 'triangles', len(P), 'points')
    j = json.dumps(head, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4); os.makedirs(os.path.dirname(out), exist_ok=True); open(out, 'wb').write(gzip.compress(np.array([len(j)], '<u4').tobytes()+j+data, 9, mtime=0)); print(out, round(os.path.getsize(out)/1024, 1), 'KB'); return keep
if __name__ == '__main__':
    H = pickle.load(open(sys.argv[1], 'rb')); out = sys.argv[2] if len(sys.argv) > 2 else HANDS; K = pack(H, out, *map(int, sys.argv[3:5])); pickle.dump(K, open('packed.pkl', 'wb'))
    from see_clay import show; from PIL import Image
    ims = []
    for name, vw in (('open', ((0, .05), (.7, .15), (3.14, .1), (-1.0, .1))), ('fist', ((0, .05), (.7, .3), (3.14, .5), (-.9, -.3)))):
        for k in (0, 1):
            P, Nn, o, e, I = K[name][k]; col = np.clip(.42*(.55+.45*o)+.10*e, .05, .9)[:, None]*np.ones(3); show(P, I, f'tmp_{name}{k}.jpg', col=col, N=Nn, views=vw, size=430, ao=False); ims.append(Image.open(f'tmp_{name}{k}.jpg'))
    w, h = ims[0].size; o = Image.new('RGB', (w, h*4)); [o.paste(im, (0, i*h)) for i, im in enumerate(ims)]; o.save('packed.jpg', quality=88)
