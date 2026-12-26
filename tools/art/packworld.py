"""Shadows painted into the ground, then everything static packed for the browser."""
import paths as _P
import sys, os, pickle, json, numpy as np, cv2, math, numba as nb, subprocess, struct
sys.path.insert(0, _P.ART); from pack import Bin, WEB, ASTC, OUT; import sizes as SZ
W_ = (_P.WORLD+'/'); U = .7; HALF = 75.; KEY = np.array([-.60, .62, .50]); KEY /= np.linalg.norm(KEY); N = 2048; MPT = 150*U/N
BN = ['tower_sun', 'tower_dusk', 'rax_sun', 'rax_dusk', 'core_sun', 'core_dusk', 'fountain_sun', 'fountain_dusk', 'lamp_sun', 'lamp_dusk', 'rubble_sun', 'rubble_dusk']
def rmap(img, x, y, *a, **k):
    """cv2.remap for any number of points (it refuses more than 32,767 rows)"""
    x = np.asarray(x, np.float32); y = np.asarray(y, np.float32); n = x.shape[0]
    if n < 32000: return cv2.remap(img, x, y, *a, **k)
    return np.concatenate([cv2.remap(img, x[i:i+32000], y[i:i+32000], *a, **k) for i in range(0, n, 32000)])
def lamps():
    """light posts along the lanes, off the walking line"""
    sys.path.insert(0, _P.ART); import mapdata as md; out = []
    for li, L in enumerate(md.LANES):
        P = np.array(L, float); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        for k, s in enumerate(np.arange(14, d[-1]-13, 10.5)):
            i = min(np.searchsorted(d, s)-1, len(P)-2); t = (s-d[i])/(d[i+1]-d[i]); p = P[i]+(P[i+1]-P[i])*t; v = (P[i+1]-P[i])/np.linalg.norm(P[i+1]-P[i]); q = p+np.array([-v[1], v[0]])*(4.35 if (k+li) % 2 else -4.35)
            if abs(float(md.river_s(*q))) < 8 or min(np.hypot(q[0]-b['x'], q[1]-b['z']) for b in md.BUILD) < 3.6 or float(md.path_d(np.float32(q[0]), np.float32(q[1]))) < 1.8: continue
            out.append([float(q[0]), float(q[1]), float(math.atan2(p[0]-q[0], p[1]-q[1])), int(q[0] > q[1])])
    return out
@nb.njit(cache=True, fastmath=True)
def splat(M, P, R, O):
    n = M.shape[0]
    for i in range(len(P)):
        x, y, r, o = P[i, 0], P[i, 1], R[i], O[i]; a, b = int(math.floor(x-r*2)), int(math.floor(y-r*2)); c, d = int(x+r*2)+1, int(y+r*2)+1
        if c < 0 or d < 0 or a >= n or b >= n: continue
        k = 1/(r*r)
        for v in range(max(0, b), min(n-1, d)+1):
            for u in range(max(0, a), min(n-1, c)+1):
                q = ((u+.5-x)**2+(v+.5-y)**2)*k
                if q < 4: M[v, u] += o*math.exp(-q*1.1)
LEAF = .048          # one speck of shadow for so many square metres of leaves
TABLE = SZ.TABLE          # how much smaller things stand on the war table: `table` in js/sizes.js, times U
def the_woods(table=False):
    """the raw woods, brought to the sizes of js/sizes.js. table: as they stand on the war table"""
    return SZ.wood(pickle.load(open(W_+'forest.pkl', 'rb')), inside(), table)
def the_house(n): return SZ.build(n, pickle.load(open(f'{OUT}/{n}.pkl', 'rb')))
def inside(): return len(json.load(open(_P.SITE+'/assets/map.json'))['trees'])          # the trees the rules know come first, all others stand beyond the walls
def light(table=False):
    """what lies in the shade, and how open to the sky every place is. table: the same for the war table, where trees and houses are small and the sun stands a little higher"""
    import time; t0 = time.time(); KEY = np.array([-.52, .76, .39]) if table else globals()['KEY']; KEY = KEY/np.linalg.norm(KEY); small_ = lambda n: 1. if not table else TABLE['rock' if n.startswith('rock') else 'low' if n in ('bush', 'fern', 'plant') else 'lamp' if n.startswith('lamp') else 'heart' if n.startswith('core') else 'house' if n in BN else 'tree']
    D = the_woods(table); T = D['place']; H = np.load(W_+'height.npy'); S = np.zeros((N, N), np.float32); A4 = np.zeros((N//4, N//4), np.float32); hat = lambda x, z: rmap(H, np.float32(x/U+HALF).reshape(-1, 1), np.float32(z/U+HALF).reshape(-1, 1), cv2.INTER_LINEAR)[:, 0]*U; g = np.random.default_rng(1)
    def cast(P, r, op, soft=.02, ao=0., aor=.9):
        """P: world points in metres"""
        t = np.maximum(P[:, 1]-hat(P[:, 0], P[:, 2]), 0)/KEY[1]
        for _ in range(3): x, z = P[:, 0]-KEY[0]*t, P[:, 2]-KEY[2]*t; t = np.maximum(P[:, 1]-hat(x, z), 0)/KEY[1]
        x, z = P[:, 0]-KEY[0]*t, P[:, 2]-KEY[2]*t; Q = np.stack([x/MPT+N/2, z/MPT+N/2], 1).astype(np.float32); rr = np.maximum((r+soft*t)/MPT, .8).astype(np.float32); splat(S, Q, rr, (op*(r/MPT/rr)**1.2).astype(np.float32))
        if ao:
            st_ = max(1, len(P)//60); P = P[::st_]; ao = ao*st_; hgt = np.maximum(P[:, 1]-hat(P[:, 0], P[:, 2]), 0); q = np.stack([P[:, 0]/MPT+N/2, P[:, 2]/MPT+N/2], 1).astype(np.float32); splat(A4, q/4, ((r*aor+hgt*.35+.12)/MPT/4).astype(np.float32), (ao/(1+hgt*1.1)).astype(np.float32))
    def pts(V, I, per):
        a, b, c = V[I[:, 0]], V[I[:, 1]], V[I[:, 2]]; ar = np.linalg.norm(np.cross(b-a, c-a), axis=1)/2; n = np.maximum(1, np.round(ar/per).astype(int)); n = np.minimum(n, 400); k = np.repeat(np.arange(len(I)), n); u, v = g.random(len(k)), g.random(len(k)); f = u+v > 1; u[f], v[f] = 1-u[f], 1-v[f]; return a[k]+(b[k]-a[k])*u[:, None]+(c[k]-a[k])*v[:, None]
    PT = {}
    for i, k in enumerate(D['kinds']):
        m = D['mesh'][k][0]; F = m['I'].reshape(-1, 3); lay = m['L'][F[:, 0]]; leaf = np.isin(lay, (3, 4, 5, 6, 8, 9)); small = k in ('bush', 'fern', 'plant'); one = np.zeros((0, 3)); PT[i] = (pts(m['V'], F[leaf], LEAF if not small else .012) if leaf.any() else one, pts(m['V'], F[~leaf], .02) if (~leaf).any() else one)          # the closed cores of the crowns count as leaves
    for t in T:
        i = int(t[4]); s, c = math.sin(t[2]), math.cos(t[2]); base = np.array([t[0]*U, float(hat(np.array([t[0]*U]), np.array([t[1]*U]))[0])-.05, t[1]*U]); rock = D['kinds'][i].startswith('rock'); z_ = small_(D['kinds'][i]); small = D['kinds'][i] in ('bush', 'fern', 'plant')
        for j, P in enumerate(PT[i]):
            if not len(P): continue
            q = P*t[3]*z_; q = np.stack([c*q[:, 0]+s*q[:, 2], q[:, 1], -s*q[:, 0]+c*q[:, 2]], 1)+base
            if j == 0: cast(q, (.11 if not small else .06)*z_, .24 if not small else .3, .012, .026 if not small else .008, 3.)
            else: cast(q, .065*z_, .7, .006, .02 if not rock else .035, 2.5)
    M = json.load(open((_P.SITE+'/assets/map.json'))); kind = dict(tower1=0, tower2=0, tower3=0, rax=2, core=4, fountain=6)
    blds = [(n, b['x'], b['z'], face(b)+SZ.turn(n)) for b in M['buildings'] for n in [BN[kind[b['kind']]+b['team']]]]+[(BN[8+l[3]], l[0], l[1], l[2]) for l in lamps()]
    for n, x, z, ry in blds:
        if not os.path.exists(f'{OUT}/{n}.pkl'): continue
        o = the_house(n); z_ = small_(n); P = pts(o['V'].astype(float), o['I'], .010 if not n.startswith('core') else .02)*z_; s, c = math.sin(ry), math.cos(ry); cast(np.stack([c*P[:, 0]+s*P[:, 2], P[:, 1], -s*P[:, 0]+c*P[:, 2]], 1)+[x*U, float(hat(np.array([x*U]), np.array([z*U]))[0]), z*U], .07*z_, .55, .004, .02, 2.5)
    A = cv2.resize(A4, (N, N), interpolation=cv2.INTER_CUBIC)
    print('cast', round(time.time()-t0, 1), 's')
    if table: b = (1-.90*(1-np.exp(-S*.42)))*(.45+.55*np.exp(-A*.045)); print('light on the table', b.mean().round(3)); np.save(W_+'light_table.npy', b.astype(np.float32)); return
    # hills shade themselves
    h = cv2.resize(H, (N, N), interpolation=cv2.INTER_CUBIC)*U; ter = np.zeros((N, N), np.float32); st = 6
    for k in range(1, 46): d = k*st*MPT; sh = cv2.warpAffine(h, np.float32([[1, 0, -KEY[0]*k*st], [0, 1, -KEY[2]*k*st]]), (N, N), borderMode=cv2.BORDER_REPLICATE); ter = np.maximum(ter, np.clip((sh-(h+d*KEY[1]))/.35, 0, 1))
    np.save(W_+'raw.npy', np.stack([S, A], -1)); sun = 1-.90*(1-np.exp(-S*.42)); sun *= 1-cv2.GaussianBlur(ter, (0, 0), 5)*.80; amb = .40+.60*np.exp(-A*.045); bl = cv2.GaussianBlur(h, (0, 0), 16); amb *= np.clip(1-np.maximum(bl-h, 0)*.5, .45, 1); print('light', sun.mean().round(3), amb.mean().round(3)); np.save(W_+'light.npy', np.stack([sun, amb], -1).astype(np.float32)); return blds
def face(b):
    if b['kind'] in ('fountain', 'core'): return math.atan2(-b['x'], -b['z'])
    c = (-47.5, 47.5) if b['team'] == 0 else (47.5, -47.5); return math.atan2(b['x']-c[0], b['z']-c[1]) if b['kind'] != 'tower3' else math.atan2(-b['x'], -b['z'])
def mips(img, srgb):
    f = img.astype(np.float32)/255; lin = f.copy()
    if srgb: lin[..., :3] = np.where(f[..., :3] > .04045, ((f[..., :3]+.055)/1.055)**2.4, f[..., :3]/12.92)
    while True:
        o = lin.copy()
        if srgb: o[..., :3] = np.where(lin[..., :3] > .0031308, 1.055*np.maximum(lin[..., :3], 1e-9)**(1/2.4)-.055, lin[..., :3]*12.92)
        yield np.uint8(np.clip(o*255+.5, 0, 255)); h, w = lin.shape[:2]
        if w <= 4 and h <= 4: return
        lin = cv2.resize(lin, (max(1, w//2), max(1, h//2)), interpolation=cv2.INTER_AREA)
def astc(u, block, srgb, q='-medium'): cv2.imwrite((_P.TMP+'/w.png'), cv2.cvtColor(u, cv2.COLOR_RGBA2BGRA)); subprocess.run([ASTC, '-cs' if srgb else '-cl', (_P.TMP+'/w.png'), (_P.TMP+'/w.astc'), block, q, '-silent'], check=True); return open((_P.TMP+'/w.astc'), 'rb').read()[16:]
def write(name, imgs, block, srgb=True, q=88, cover=False, leaves=None):
    """one texture, or an array when several images are given; all RGBA uint8"""
    L = [list(mips(i, srgb)) for i in imgs]
    if cover:      # keep leaves from thinning out in the distance
        for m in [L[i] for i in leaves] if leaves else L:
            a0 = (m[0][..., 3] > 127).mean()
            for u in m[1:]:
                a = u[..., 3].astype(np.float32); lo, hi = .5, 6.
                for _ in range(12): k = (lo+hi)/2; (lo, hi) = (lo, k) if (a*k > 127).mean() > a0 else (k, hi)
                u[..., 3] = np.uint8(np.clip(a*k, 0, 255))
    lv = []; data = bytearray()
    for k in range(len(L[0])): b = b''.join(astc(m[k], block, srgb) for m in L); h, w = L[0][k].shape[:2]; lv.append([w, h, len(data), len(b)]); data += b
    head = json.dumps(dict(block=block, levels=lv, depth=len(imgs) if len(imgs) > 1 else 0)).encode(); head += b' '*((4-len(head) % 4) % 4); open(f'{WEB}/{name}.astc', 'wb').write(struct.pack('<I', len(head))+head+bytes(data)); s = np.vstack(imgs).copy(); s[..., 3] = np.maximum(s[..., 3], 2); al = s[..., 3].min() < 250; cv2.imwrite(f'{WEB}/{name}.webp', cv2.cvtColor(s, cv2.COLOR_RGBA2BGRA) if al else cv2.cvtColor(s[..., :3], cv2.COLOR_RGB2BGR), [cv2.IMWRITE_WEBP_QUALITY, q]); print(name, 'x', len(imgs), imgs[0].shape[:2], 'astc', len(data)//1024, 'KB webp', os.path.getsize(f'{WEB}/{name}.webp')//1024, 'KB')
def u8(a): return np.uint8(np.clip(a*255+.5, 0, 255))
def rgba(c, a=None): return np.dstack([u8(c), u8(a) if a is not None else np.full(c.shape[:2], 255, np.uint8)])
def main(tex=True, bake=True, woods=False, sizes=False):
    """woods: only what the forest changes, that is its paint, the light on the ground and world.bin/json. sizes: only what js/sizes.js changes, the same without the paint"""
    B = Bin(); J = dict(sizes=dict(shapes=SZ.stamp(*SZ.SHAPES), light=SZ.stamp(*SZ.LIGHT) if bake and (tex or woods or sizes) else SZ.packed('light')), outside=inside()); D = the_woods(); blds = light() if bake else None; bake and light(True); H = np.load(W_+'height.npy'); J['height'] = [B.add(np.round(H*1500).astype(np.int16)), 151]; J['place'] = [B.add(D['place'].astype(np.float32)), len(D['place'])]; J['kinds'] = []; J['lamps'] = [[round(v, 3) for v in l] for l in lamps()]
    def mesh(V, N_, UV, extra, lods, uvs=8.):
        c = (V.max(0)+V.min(0))/2; S = float(np.abs(V-c).max())*1.0001; n = len(V); p = np.zeros((n, 4), np.int16); p[:, :3] = np.round((V-c)/S*32767); nn = np.zeros((n, 4), np.int8); nn[:, :3] = np.round(N_/np.maximum(np.linalg.norm(N_, axis=1, keepdims=True), 1e-6)*127); return dict(n=n, c=[round(float(x), 4) for x in c], s=S, p=B.add(p), nm=B.add(nn), uv=B.add(np.int16(np.clip(UV/uvs, -1, 1)*32767)), x=B.add(extra.astype(np.uint8)), lod=[[B.add(l.astype(np.uint16)), len(l)] for l in lods], us=uvs)
    for k in D['kinds']:
        lv = D['mesh'][k]; V = np.vstack([l['V'] for l in lv]); o = 0; ids = []
        for l in lv: ids += [l['I'][:l['cut']]+o, l['I'][l['cut']:]+o] if not o else [l['I']+o]; o += len(l['V'])          # near: what is solid, what is cut out; middle: all of it
        L = np.concatenate([l['L'] for l in lv]); w = np.concatenate([l['w'] for l in lv]); ao = np.concatenate([l['ao'] for l in lv]); sw = np.concatenate([l['sw'] for l in lv]); J['kinds'].append(dict(name=k, thin=int(lv[1]['cut'] < len(lv[1]['I'])), **mesh(V, np.vstack([l['N'] for l in lv]), np.vstack([l['U'] for l in lv]), np.stack([L, ao*255, sw*255, w*255], 1), ids)))
    J['builds'] = {}; big = [n for n in BN if not n.startswith(('fountain', 'lamp', 'rubble'))]; small = [n for n in BN if n not in big]; T = []
    for n in BN:
        if not os.path.exists(f'{OUT}/{n}.pkl'): print('missing', n); continue
        o = the_house(n); L = [np.asarray(l, np.int64) for l in o['lods']]; allI = np.concatenate(L); _, first = np.unique(allI, return_index=True); vs = allI[np.sort(first)]; mp = np.full(len(o['V']), -1); mp[vs] = np.arange(len(vs)); uv = o['U'][vs].astype(float); lay = np.zeros(len(vs)); of = o['of'][vs] if 'of' in o else np.full(len(vs), n)
        for m in np.unique(of):          # whose paint it is: on a fountain stand parts of a heart or a tower
            s = of == m
            if m in small: q = small.index(m); lay[s] = len(big)+q//4; uv[s] = uv[s]*.5+[[.5*(q % 2), .5*(q//2 % 2)]]
            else: lay[s] = big.index(m)
        w = (o['bi'][vs]*0+(o['bi'][vs] == 2)*o['bw'][vs]*255).max(1); spin = ((o['bi'][vs] == 1)*o['bw'][vs]).max(1) > .5; J['builds'][n] = dict(**mesh(o['V'][vs], o['N'][vs], uv, np.stack([lay, np.clip(o['ao'][vs], 0, 1)*255, w, spin*255], 1), [mp[l] for l in L], 1.), muzzle=o['meta'].get('muzzle', 2))
    if blds: J['at'] = [[n, round(float(x), 3), round(float(z), 3), round(float(r), 4)] for n, x, z, r in blds]; json.dump(J['at'], open(W_+'at.json', 'w'))
    else: J['at'] = json.load(open(W_+'at.json'))
    if woods: write('nature', [rgba(l[..., :3], l[..., 3]) for l in D['layers']], '6x6', cover=True, leaves=(3, 4, 5, 6))
    elif tex:
        q = [np.zeros((1024, 1024, 4), np.uint8) for _ in range(len(big)+(len(small)+3)//4)]
        for i, n in enumerate(big):
            if os.path.exists(f'{OUT}/{n}.pkl'): q[i] = pickle.load(open(f'{OUT}/{n}.pkl', 'rb'))['tex']
        for i, n in enumerate(small):
            if os.path.exists(f'{OUT}/{n}.pkl'): t = pickle.load(open(f'{OUT}/{n}.pkl', 'rb'))['tex']; y, x = 512*(i//2 % 2), 512*(i % 2); q[len(big)+i//4][y:y+512, x:x+512] = t
        write('builds', q, '8x8')
        write('tiles', [rgba(*(lambda a: (a[..., :3], a[..., 3]*.98+.02))(np.load(W_+n+'.npy').astype(np.float32))) for n in ('grass', 'dirt', 'paving', 'basalt', 'mud', 'litter', 'cliff')], '8x8', q=84); write('nature', [rgba(l[..., :3], l[..., 3]) for l in D['layers']], '6x6', cover=True, leaves=(3, 4, 5, 6)); m = np.load(W_+'macro.npy'); write('macro', [rgba(m)], '8x8', q=90); s = cv2.cvtColor(cv2.imread(W_+'splat.png', -1), cv2.COLOR_BGRA2RGBA); write('splat', [s], '6x6', srgb=False, q=92)
    if tex and bake or woods or sizes: l = np.load(W_+'light.npy'); write('light', [rgba(np.dstack([l[..., 0], l[..., 1], np.load(W_+'light_table.npy')]))], '8x8', srgb=False, q=90)
    open(f'{WEB}/world.bin', 'wb').write(B.b); json.dump(J, open(f'{WEB}/world.json', 'w'), separators=(',', ':')); print('world', len(B.b)//1024, 'KB', 'lamps', len(J['lamps']), 'at', len(J['at']))
if __name__ == '__main__': main('-m' not in sys.argv and '-s' not in sys.argv, '-l' not in sys.argv, '-w' in sys.argv, '-s' in sys.argv)          # -s: after a change of js/sizes.js
