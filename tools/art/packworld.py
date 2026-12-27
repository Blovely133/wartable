"""Shadows painted into the ground, then everything static packed for the browser."""
import paths as _P
import sys, os, pickle, json, gzip, numpy as np, cv2, math, numba as nb, subprocess, struct
sys.path.insert(0, _P.ART); from pack import Bin, WEB, ASTC, OUT; import sizes as SZ, mapdata as md
W_ = (_P.WORLD+'/'); U = .7; HALF = float(md.RIM); GRID = 2*md.RIM+1; KEY = np.array([-.60, .62, .50]); KEY /= np.linalg.norm(KEY); N = 3072; MPT = 2*HALF*U/N          # HALF: how far the painted world reaches. The page finds it out by itself: world.json says how many heights lie in a row, one pace apart
SMALL = ('bush', 'fern', 'plant', 'hedge', 'log', 'stump', 'reed', 'wheel', 'carcass', 'pillar', 'cairn'); AROUND = np.stack([np.cos(np.arange(12)*math.pi/6), np.sin(np.arange(12)*math.pi/6)])
BN = ['tower_sun', 'tower_dusk', 'rax_sun', 'rax_dusk', 'core_sun', 'core_dusk', 'fountain_sun', 'fountain_dusk', 'lamp_sun', 'lamp_dusk', 'rubble_sun', 'rubble_dusk']
def rmap(img, x, y, *a, **k):
    """cv2.remap for any number of points (it refuses more than 32,767 rows)"""
    x = np.asarray(x, np.float32); y = np.asarray(y, np.float32); n = x.shape[0]
    if n < 32000: return cv2.remap(img, x, y, *a, **k)
    return np.concatenate([cv2.remap(img, x[i:i+32000], y[i:i+32000], *a, **k) for i in range(0, n, 32000)])
LAMPS = ['lamp_sun', 'lamp_dusk']          # all that the page still draws from here: towers, barracks, hearts, pools and ruins are packed by places.py. Both lamps share one sheet, in its lower half
def lamps(D):
    """light posts along the lanes, first on one side, then on the other, at the foot of the trees and never in a crown: each looks for a gap up to 4.5 paces from its place in the row, on the other side too if need be, and where there is none there is no lamp. In the homes one at the front corner of every barracks, on the side away from the road: it hides no door and stands in nobody's way. D: the woods as they are packed"""
    import planting; T = D['place'][D['place'][:, 4] < 12]; wide = np.array([np.percentile(np.hypot(*D['mesh'][n][0]['V'][:, [0, 2]].T), 97) for n in D['kinds'][:12]])/U; crown = wide[T[:, 4].astype(int)]*T[:, 3]; gap = lambda q: float((np.hypot(T[:, 0]-q[0], T[:, 1]-q[1])-crown).min())
    hid = np.array([p for h in planting.D['hidden'] for a, b in zip(h['line'], h['line'][1:]) for p in np.linspace(a[:2], b[:2], 9)]); K = [[int(c) for c in r] for r in planting.D['closed']]; code = lambda x, z: K[min(199, max(0, int(z+100)))][min(199, max(0, int(x+100)))]; out = []          # hid: the hidden ways, no light gives them away
    free = lambda q: float(md.river(q[0], q[1])[0]) >= 1.5 and min(math.dist(q, (b[2], b[3]))-md.RAD[b[0]] for b in md.ALLB) >= 1.6 and float(md.path_d(q[0], q[1])) >= 2.2 and np.hypot(*(hid-q).T).min() >= 2.6 and all(math.dist(q, o[:2]) >= 8 for o in out)
    for li, L in enumerate(md.LANES.values()):
        P = np.array(L, float); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P[:, :2], axis=0), axis=1))])
        def at(s): i = min(np.searchsorted(d, s)-1, len(P)-2); p = P[i]+(P[i+1]-P[i])*(s-d[i])/(d[i+1]-d[i]); v = (P[i+1]-P[i])[:2]; v = v/np.linalg.norm(v); return p, np.array([-v[1], v[0]])
        for k, s in enumerate(np.arange(13, d[-1]-12.9, (d[-1]-26)/round((d[-1]-26)/12.5))):
            p, n = at(s); side = (1, -1)[(k+li) % 2]
            if min(math.dist(p[:2], md.BASE_C), math.dist(p[:2], md.P(md.BASE_C))) < md.BASE_R-2: continue
            else:
                best = None
                for sd, less in ((side, 0), (-side, .8)):
                    for e in np.arange(-4.5, 4.6, .3):
                        p, n = at(min(d[-1]-1, max(1, s+e)))
                        for u in np.arange(p[2]-1.6, p[2]+2.2, .2):
                            q = p[:2]+n*sd*u
                            if not all(code(q[0]+a, q[1]+b) for a, b in ((.1, .1), (.1, -.1), (-.1, .1), (-.1, -.1))): continue
                            g = gap(q); c = 2*min(g, .45)-.08*abs(e)-less-.1*max(0, u-p[2])
                            if g > -.35 and (best is None or c > best[0]) and free(q): best = (c, p, q)
                found = [best[1:]] if best else []
            for p, q in found: out.append([float(q[0]), float(q[1]), float(math.atan2(p[0]-q[0], p[1]-q[1])), int(q[0] > q[1])])
    for b in json.load(open(_P.SITE+'/assets/map.json'))['buildings']:
        if b['kind'] != 'rax': continue
        r = face(b); L = np.array(list(md.LANES.values())[b['lane']], float)[:, :2]; q = max(([b['x']+4.0*math.sin(r+a), b['z']+4.0*math.cos(r+a)] for a in (1.08, -1.08)), key=lambda q: np.hypot(*(L-q).T).min()); out.append([q[0], q[1], r, int(q[0] > q[1])])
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
def the_house(n):
    """a building in the size it has in the game, or None. The sculpts of 25 December on (those with sheets, S) are made in their true size, places.py packs them and js/places.js draws them; here they only throw their shadow"""
    if not os.path.exists(f'{OUT}/{n}.pkl'): return None
    o = pickle.load(open(f'{OUT}/{n}.pkl', 'rb')); return SZ.build(n, o) if 'S' not in o else dict(V=np.asarray(o['V']), I=np.asarray(o['lods'][0], np.int64).reshape(-1, 3), new=True)
def inside(): return len(json.load(open(_P.SITE+'/assets/map.json'))['trees'])          # the trees the rules know come first, all others stand beyond the walls
def marks(hat, big=1., post=1.):
    """the big things one steers by (marks.py) as they are packed for the page: points in metres, triangles, which of them are leaves. And whether something that grows at a place makes room for one of them, as js/marks.js decides it. big, post: how large they are, those of the hills and the river, those along the lanes"""
    f = _P.SITE+'/assets/fp/marks.bin.gz'
    if not os.path.exists(f): return [], lambda x, z, rules: False
    B = gzip.open(f).read(); n = struct.unpack('<I', B[:4])[0]; J = json.loads(B[4:4+n]); B = B[4+n:]; out = []; L = []
    for k, x, z, r, side, y in J['at']:
        d = J['kinds'][k]; c, s = math.cos(r), math.sin(r); feet = d.get('feet') or [[0, 0]]; L += [(x+(c*a+s*b)/U, z+(c*b-s*a)/U, d['clear']/U, d.get('hill')) for a, b in feet]; q = (12 if d.get('feet') else d['clear']*.6)/U*.6; w = np.arange(8)*.7854; low = float(hat((x+np.cos(w)*q)*U, (z+np.sin(w)*q)*U).min()); m = big if d.get('hill') or d.get('feet') else post
        V = (np.frombuffer(B, np.int16, d['n']*4, d['p']).reshape(-1, 4)[:, :3]/32767*d['s']+np.array(d['c']))*m; I = np.concatenate([np.frombuffer(B, np.uint16, b, a) for a, b in d['lod'][:2]]).reshape(-1, 3).astype(int); lay = np.frombuffer(B, np.uint8, d['n']*4, d['x']).reshape(-1, 4)[I[:, 0], 0]
        y = min(float(hat(np.array([x*U]), np.array([z*U]))[0]), low+.25)-.05 if y is None else y*(1 if m == 1 else .49); out.append((np.stack([c*V[:, 0]+s*V[:, 2], V[:, 1], -s*V[:, 0]+c*V[:, 2]], 1)+[x*U, y, z*U], I, (lay > 2) & (lay < 7) | (lay == 8) | (lay == 9)))
    return out, lambda x, z, rules: any((h or not rules) and math.hypot(a-x, b-z) < c for a, b, c, h in L)
def light(table=False):
    """what lies in the shade, and how open to the sky every place is. table: the same for the war table, where trees and houses are small and the sun stands a little higher"""
    import time; t0 = time.time(); KEY = np.array([-.52, .76, .39]) if table else globals()['KEY']; KEY = KEY/np.linalg.norm(KEY); small_ = lambda n: 1. if not table else TABLE['rock' if n.startswith('rock') else 'low' if n in SMALL else 'lamp' if n.startswith('lamp') else 'heart' if n.startswith('core') else 'house' if n in BN else 'tree']
    D = the_woods(table); T = D['place']; H = np.load(W_+'height.npy').astype(np.float32); S = np.zeros((N, N), np.float32); A4 = np.zeros((N//4, N//4), np.float32); hat = lambda x, z: rmap(H, np.float32(x/U+HALF).reshape(-1, 1), np.float32(z/U+HALF).reshape(-1, 1), cv2.INTER_LINEAR)[:, 0]*U; g = np.random.default_rng(1)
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
        m = D['mesh'][k][0]; F = m['I'].reshape(-1, 3); lay = m['L'][F[:, 0]]; leaf = np.isin(lay, (3, 4, 5, 6, 8, 9)); small = k in SMALL; one = np.zeros((0, 3)); PT[i] = (pts(m['V'], F[leaf], LEAF if not small else .012) if leaf.any() else one, pts(m['V'], F[~leaf], .02) if (~leaf).any() else one)          # the closed cores of the crowns count as leaves
    steer, yields = marks(hat, .66, .60) if table else marks(hat); known = inside()
    for n_, t in enumerate(T):
        if not D['kinds'][int(t[4])].startswith('rock') and yields(t[0], t[1], t[4] < 12 and n_ < known): continue
        i = int(t[4]); s, c = math.sin(t[2]), math.cos(t[2]); rock = D['kinds'][i].startswith('rock'); y = float(hat(np.array([t[0]*U]), np.array([t[1]*U]))[0]); w = D['mesh'][D['kinds'][i]][0]['V'] if rock else None; y -= min(y-float(hat(t[0]*U+AROUND[0]*np.abs(w[:, 0]).max()*t[3], t[1]*U+AROUND[1]*np.abs(w[:, 2]).max()*t[3]).min()), .72*float(w[:, 1].max())*t[3])+.09 if rock else 0; base = np.array([t[0]*U, y-.05, t[1]*U]);          # a stone on a slope stands on its lowest side, as field.js draws it
        z_ = small_(D['kinds'][i]); small = D['kinds'][i] in SMALL
        for j, P in enumerate(PT[i]):
            if not len(P): continue
            q = P*t[3]*z_; q = np.stack([c*q[:, 0]+s*q[:, 2], q[:, 1], -s*q[:, 0]+c*q[:, 2]], 1)+base
            if j == 0: cast(q, (.11 if not small else .06)*z_, .24 if not small else .3, .012, .026 if not small else .008, 3.)
            else: cast(q, .065*z_, .7, .006, .02 if not rock else .035, 2.5)
    M = json.load(open((_P.SITE+'/assets/map.json'))); kind = dict(tower1=0, tower2=0, tower3=0, tower4=0, rax=2, core=4, fountain=6); new = great()
    blds = [(BN[kind[b['kind']]+b['team']], b['x'], b['z'], face(b)+SZ.turn(n)) for b in M['buildings'] for n in [BN[kind[b['kind']]+b['team']]]]+[(BN[8+l[3]], l[0], l[1], l[2]) for l in lamps(D)]
    for n, x, z, ry in blds+[(n, x, z, ry) for n, (_, at) in new.items() if not table or not n.startswith('cave') for x, z, ry in at]:
        if n in new: o = new[n][0]
        elif n.startswith(('core', 'fountain')) and new: continue
        else: o = the_house(n)
        if o is None: continue
        z_ = small_('core' if n in new else n); P = pts(o['V'].astype(float), o['I'], .010 if n not in new and not n.startswith('core') else .02)*z_; s, c = math.sin(ry), math.cos(ry); cast(np.stack([c*P[:, 0]+s*P[:, 2], P[:, 1], -s*P[:, 0]+c*P[:, 2]], 1)+[x*U, float(hat(np.array([x*U]), np.array([z*U]))[0]), z*U], .07*z_, .55, .004, .02, 2.5)
    for V, I, leaf in steer:
        if leaf.any(): cast(pts(V, I[leaf], LEAF), .11, .24, .012, .026, 3.)
        cast(pts(V, I[~leaf], .007), .065, .5, .006, .008, 2.5)
    A = cv2.resize(A4, (N, N), interpolation=cv2.INTER_CUBIC)
    print('cast', round(time.time()-t0, 1), 's')
    if table:
        ax = (np.arange(N, dtype=np.float32)+.5)/N*2*HALF-HALF; cave = np.minimum.reduce([np.hypot(ax[None]-c[0], ax[:, None]-c[1]) for c in md.CAVES])
        b = (1-.90*(1-np.exp(-S*.42)))*(.45+.55*np.exp(-A*.045))*(1-.40*(1-md.smooth(md.CAVE_IN-1, md.CAVE_OUT+.5, cave)))          # the caves stand open there: their pale floor, made for the shade of the rock, would be the brightest spot of all
        print('light on the table', b.mean().round(3)); np.save(W_+'light_table.npy', b.astype(np.float32)); return
    # hills shade themselves
    h = cv2.resize(H, (N, N), interpolation=cv2.INTER_CUBIC)*U; ter = np.zeros((N, N), np.float32); st = 6
    for k in range(1, 46): d = k*st*MPT; sh = cv2.warpAffine(h, np.float32([[1, 0, -KEY[0]*k*st], [0, 1, -KEY[2]*k*st]]), (N, N), borderMode=cv2.BORDER_REPLICATE); ter = np.maximum(ter, np.clip((sh-(h+d*KEY[1]))/.35, 0, 1))
    np.save(W_+'raw.npy', np.stack([S, A], -1)); sun = 1-.90*(1-np.exp(-S*.42)); sun *= 1-cv2.GaussianBlur(ter, (0, 0), 5)*.80; amb = .40+.60*np.exp(-A*.045); bl = cv2.GaussianBlur(h, (0, 0), 16); amb *= np.clip(1-np.maximum(bl-h, 0)*.5, .45, 1); ax = (np.arange(N, dtype=np.float32)+.5)/N*2*HALF-HALF; cleft = np.exp(-(np.minimum(np.hypot(ax[None]-100.4, ax[:, None]-100.4), np.hypot(ax[None]+100.4, ax[:, None]+100.4))/2.6)**4); sun *= 1-.97*cleft; amb *= 1-.86*cleft;          # cleft: the dark gap between the rocks out of which the river comes
    print('light', sun.mean().round(3), amb.mean().round(3)); np.save(W_+'light.npy', np.stack([sun, amb], -1).astype(np.float32)); return blds
def great():
    """the great pieces as they are packed for the page (places.py): hearts, pools with their statues, caves. name: shape, places. Without them the old hearts and fountains throw the shadows"""
    f = _P.SITE+'/assets/fp/places.json'
    if not os.path.exists(f): return {}
    J = json.load(open(f)); B = gzip.open(_P.SITE+'/assets/fp/places.bin.gz').read(); out = {}
    for n, at in (('heart_sun', J['at']['heart'][:1]), ('heart_moon', J['at']['heart'][1:]), ('pool_sun', J['at']['pool'][:1]), ('pool_moon', J['at']['pool'][1:]), ('cave', J['at']['cave'])):
        m = J['things'][n]['mesh']; a, k = m['lod'][0]; q = np.frombuffer(B, np.uint8, m['n']*8, m['p']).reshape(4, 2, -1).astype(np.int64); z = q[:, 0]|q[:, 1] << 8; d = (z >> 1)^-(z&1); V = (((np.cumsum(d, 1)+32768)&65535)-32768)[:3].T*m['q']/32767*m['s']+np.array(m['c']); w = sum(l[1] for l in m['lod']); q = np.frombuffer(B, np.uint8, w*2, m['i']).reshape(2, -1).astype(np.int64); c = q[0]|q[1] << 8; I = np.r_[0, np.cumsum(c == 0)[:-1]]-c; out[n] = (dict(V=V, I=I[a:a+k].reshape(-1, 3)), at)          # unpacked as js/places.js does it (its first lines): steps instead of numbers, low bytes before high ones
    return out
def face(b):
    """towers and barracks of a lane look along it, away from home; everything at the heart looks to the middle of the field"""
    if b.get('lane', -1) < 0: return math.atan2(-b['x'], -b['z'])
    L = np.array([p[:2] for p in list(md.LANES.values())[b['lane']]]); i = int(np.clip(np.hypot(L[:, 0]-b['x'], L[:, 1]-b['z']).argmin(), 3, len(L)-4)); d = (L[i+3]-L[i-3])*(1 if b['team'] == 0 else -1); return math.atan2(d[0], d[1])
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
    """one texture, or an array when several images are given; all RGBA uint8. The lamps (builds) are one image, but the page reads them as an array"""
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
    head = json.dumps(dict(block=block, levels=lv, depth=len(imgs) if len(imgs) > 1 or name == 'builds' else 0)).encode(); head += b' '*((4-len(head) % 4) % 4); open(f'{WEB}/{name}.astc', 'wb').write(struct.pack('<I', len(head))+head+bytes(data)); s = np.vstack(imgs).copy(); s[..., 3] = np.maximum(s[..., 3], 2); al = s[..., 3].min() < 250; cv2.imwrite(f'{WEB}/{name}.webp', cv2.cvtColor(s, cv2.COLOR_RGBA2BGRA) if al else cv2.cvtColor(s[..., :3], cv2.COLOR_RGB2BGR), [cv2.IMWRITE_WEBP_QUALITY, q]); print(name, 'x', len(imgs), imgs[0].shape[:2], 'astc', len(data)//1024, 'KB webp', os.path.getsize(f'{WEB}/{name}.webp')//1024, 'KB')
def u8(a): return np.uint8(np.clip(a*255+.5, 0, 255))
def rgba(c, a=None): return np.dstack([u8(c), u8(a) if a is not None else np.full(c.shape[:2], 255, np.uint8)])
def main(tex=True, bake=True, woods=False, sizes=False, ground=False):
    """woods: only what the forest changes, that is its paint, the light on the ground and world.bin/json. sizes: only what js/sizes.js changes, the same without the paint. ground: the painted map, where which tile lies, the light and world.bin/json; the sheets of the woods, tiles and buildings stay as they are, in the tone they wear"""
    B = Bin(); J = dict(sizes=dict(shapes=SZ.stamp(*SZ.SHAPES), light=SZ.stamp(*SZ.LIGHT) if bake and (tex or woods or sizes or ground) else SZ.packed('light')), outside=inside()); D = the_woods(); blds = light() if bake else None; bake and light(True); H = np.load(W_+'height.npy'); J['height'] = [B.add(np.round(H*1500).astype(np.int16)), GRID]; J['place'] = [B.add(D['place'].astype(np.float32)), len(D['place'])]; J['kinds'] = []; J['lamps'] = [[round(v, 3) for v in l] for l in lamps(D)]
    def mesh(V, N_, UV, extra, lods, uvs=8.):
        c = (V.max(0)+V.min(0))/2; S = float(np.abs(V-c).max())*1.0001; n = len(V); p = np.zeros((n, 4), np.int16); p[:, :3] = np.round((V-c)/S*32767); nn = np.zeros((n, 4), np.int8); nn[:, :3] = np.round(N_/np.maximum(np.linalg.norm(N_, axis=1, keepdims=True), 1e-6)*127); return dict(n=n, c=[round(float(x), 4) for x in c], s=S, p=B.add(p), nm=B.add(nn), uv=B.add(np.int16(np.clip(UV/uvs, -1, 1)*32767)), x=B.add(extra.astype(np.uint8)), lod=[[B.add(l.astype(np.uint16)), len(l)] for l in lods], us=uvs)
    for k in D['kinds']:
        lv = D['mesh'][k]; V = np.vstack([l['V'] for l in lv]); o = 0; ids = []
        for l in lv: ids += [l['I'][:l['cut']]+o, l['I'][l['cut']:]+o] if not o else [l['I']+o]; o += len(l['V'])          # near: what is solid, what is cut out; middle: all of it
        L = np.concatenate([l['L'] for l in lv]); w = np.concatenate([l['w'] for l in lv]); ao = np.concatenate([l['ao'] for l in lv]); sw = np.concatenate([l['sw'] for l in lv]); J['kinds'].append(dict(name=k, **({'reach': D['reach'][k]} if k in D.get('reach', {}) else {}), thin=int(lv[1]['cut'] < len(lv[1]['I'])), **mesh(V, np.vstack([l['N'] for l in lv]), np.vstack([l['U'] for l in lv]), np.stack([L, ao*255, sw*255, w*255], 1), ids)))
    J['builds'] = {}
    for i, n in enumerate(LAMPS):
        o = the_house(n)
        if o is None or 'new' in o:          # its old body is gone from the art folder: it stays as it was packed last
            f = _P.SITE+'/assets/fp/world'; was, b = json.load(open(f+'.json'))['builds'].get(n), np.frombuffer(gzip.open(f+'.bin.gz').read(), np.uint8)
            if was: k = was['n']; x = b[was['x']:was['x']+k*4].copy(); x[::4] = 0; J['builds'][n] = {**was, 'p': B.add(b[was['p']:was['p']+k*8]), 'nm': B.add(b[was['nm']:was['nm']+k*4]), 'uv': B.add(b[was['uv']:was['uv']+k*4]), 'x': B.add(x), 'lod': [[B.add(b[a:a+c*2]), c] for a, c in was['lod']]}
            print(n, 'stays as it was' if was else 'is missing'); continue
        L = [np.asarray(l, np.int64) for l in o['lods']]; allI = np.concatenate(L); _, first = np.unique(allI, return_index=True); vs = allI[np.sort(first)]; mp = np.full(len(o['V']), -1); mp[vs] = np.arange(len(vs)); uv = o['U'][vs].astype(np.float32)*.5+[[.5*i, .5]]
        w = (o['bi'][vs]*0+(o['bi'][vs] == 2)*o['bw'][vs]*255).max(1); spin = ((o['bi'][vs] == 1)*o['bw'][vs]).max(1) > .5; J['builds'][n] = dict(**mesh(o['V'][vs], o['N'][vs], uv, np.stack([np.zeros(len(vs)), np.clip(o['ao'][vs], 0, 1)*255, w, spin*255], 1), [mp[l] for l in L], 1.), muzzle=o['meta'].get('muzzle', 2))
    if blds: J['at'] = [[n, round(float(x), 3), round(float(z), 3), round(float(r), 4)] for n, x, z, r in blds]; json.dump(J['at'], open(W_+'at.json', 'w'))
    else: J['at'] = json.load(open(W_+'at.json'))
    if woods: write('nature', [rgba(l[..., :3], l[..., 3]) for l in D['layers']], '6x6', cover=True, leaves=(3, 4, 5, 6))
    elif tex:
        q = np.zeros((1024, 1024, 4), np.uint8)
        for i, n in enumerate(LAMPS):
            if os.path.exists(f'{OUT}/{n}.pkl'): q[512:, 512*i:512*i+512] = pickle.load(open(f'{OUT}/{n}.pkl', 'rb'))['tex']
        write('builds', [q], '8x8')
        write('tiles', [rgba(*(lambda a: (a[..., :3], a[..., 3]*.98+.02))(np.load(W_+n+'.npy').astype(np.float32))) for n in ('grass', 'dirt', 'paving', 'basalt', 'mud', 'litter', 'cliff')], '8x8', q=84); write('nature', [rgba(l[..., :3], l[..., 3]) for l in D['layers']], '6x6', cover=True, leaves=(3, 4, 5, 6))
    if tex and not woods or ground: write('macro', [rgba(np.load(W_+'macro.npy').astype(np.float32))], '10x10', q=88); s = cv2.cvtColor(cv2.imread(W_+'splat.png', -1), cv2.COLOR_BGRA2RGBA); write('splat', [s], '6x6', srgb=False, q=92)
    if tex and bake or woods or sizes or ground: l = np.load(W_+'light.npy'); write('light', [rgba(np.dstack([l[..., 0], l[..., 1], np.load(W_+'light_table.npy')]))], '8x8', srgb=False, q=90)
    open(f'{WEB}/world.bin', 'wb').write(B.b); json.dump(J, open(f'{WEB}/world.json', 'w'), separators=(',', ':')); print('world', len(B.b)//1024, 'KB', 'lamps', len(J['lamps']), 'at', len(J['at']))
if __name__ == '__main__': A = sys.argv; main(not {'-m', '-s', '-g'} & set(A), '-l' not in A, '-w' in A, '-s' in A, '-g' in A)          # -s: after a change of js/sizes.js. -g: after terrain.py or forest.py -m and -p
