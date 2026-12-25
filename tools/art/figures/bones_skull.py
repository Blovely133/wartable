"""The skull of the skeleton mage: an old face without a lower jaw, worked out so that it fits the four approved paintings (gen/bones/skull_front.png, skull_v_left, skull_v_back, skull_v_right.png) place by place. They are its paint; only its underside, which no painting shows, is coloured by rule.
Metres, where it sits in the figure: the crown at 2.2, the row of teeth ends at 1.95. python bones_skull.py picture.jpg shows it from all sides"""
import os, numpy as np, cv2
from scipy.ndimage import gaussian_filter
from bones_cloth import A, unit, step, noise, mix, interp
from bones_shapes import melt, carve, blob, rod, line, surface, normals, bone, DEEP
from bones_body import filled, grab, pic, hyp
EYE = A(.0517, 2.0655); HOLE = A(.0302, .0308)          # the middle of a socket and its half width and height
WIDE, LOW = A(.0196, .0140, .0120, .0104, .0100, .0132, .0126), A(1.9502, 1.9526, 1.9512, 1.9535, 1.9542, 1.9554, 1.9568)          # teeth from the middle outwards, and where each one ends
_a = np.linspace(0, 1.75, 400); ARCH = lambda a: (.0458*np.sin(a), .030+.0845*np.cos(a)); _s = np.append(0, np.cumsum(hyp(*[np.diff(q) for q in ARCH(_a)]))); SPOT = [float(interp(s, _s, _a)) for s in np.append(0, np.cumsum(WIDE))[:-1]+WIDE/2]
def teeth(Q):
    """distance to the row of teeth, and to the bone swollen over their roots"""
    d = np.full(len(Q), 9.); g = d.copy()
    for i, (a, w, low) in enumerate(zip(SPOT, WIDE, LOW)):
        x, z = ARCH(a); dx, dz = ARCH(a+.01); t = unit(A(dx-x, 0, dz-z)); n = A(-t[2], 0, t[0]); n = n if n[0]*np.sin(a)+n[2]*np.cos(a) > 0 else -n; front = np.cos(a)**2; q = Q-A(x, low, z)-n*.0005; h = q[:, 1]; u = q@t; v = q@n+(h-.022)*.30*front; k = np.clip(h/.026, 0, 1); hw = w*.5*(1.015-.27*k**1.5)-.0003; ht = (.0052 if i > 3 else .0042)*(1-.10*k)+.0008
        tip = .0010*np.sin(i*2.1+u/w*3.1)+.0008*np.abs(u/w)*2; e = np.stack([np.abs(u)-hw+.0020, np.maximum(-h+tip, h-.030)+.0020, np.abs(v)-ht+.0020], 1); d = np.minimum(d, np.linalg.norm(np.maximum(e, 0), axis=1)+np.minimum(e.max(1), 0)-.0020)
        o = A(x, 1.9790, z)+n*.0002; g = np.minimum(g, rod(Q, o, o+A(0, .020+.006*(i == 2), 0)-n*.0075*front-n*.002, .0062, .0044))
    return d, g
def socket(Q):
    """a rounded opening, a little tired towards the outside, that narrows to its depth"""
    x, y, z = Q.T; s = interp(z, [.030, .050, .070, .088, .13], [.42, .80, .97, 1.02, 1.10]); cx = interp(z, [.030, .070, .13], [.0375, .0505, .0520]); u, v = x-cx, y-EYE[1]-.0006; c, n = np.cos(.24), np.sin(.24); p, q = u*c-v*n, u*n+v*c; r = (np.abs(p/(HOLE[0]*s))**3.1+np.abs(q/(HOLE[1]*s))**3.1)**(1/3.1); return np.maximum((r-1)*HOLE[0]*s*.85, .034-z)
def field(P0):
    """distance, kind: 0 bone, 1 tooth, 2 deep inside"""
    Q = P0.copy(); Q[:, 0] = np.abs(Q[:, 0]); x, y, z = Q.T
    d = blob(Q, (0, 2.0885, -.041), (.1015, .1115, .1160)); d = melt(d, blob(Q, (0, 2.1050, .0255), (.0830, .0760, .0690)), .024); d = melt(d, blob(Q, (0, 2.0560, -.0780), (.0850, .0740, .0705)), .022); d = melt(d, blob(Q, (.0540, 2.1050, -.054), (.0460, .0460, .0680)), .026); d = melt(d, blob(Q, (.0520, 2.0220, -.0480), (.0400, .0360, .0480)), .020)          # vault, forehead, back, the bumps above
    d = carve(d, blob(Q, (.1180, 2.0660, .0400), (.0390, .0560, .0500)), .016)          # hollow temples
    f = blob(Q, (0, 2.0260, .046), (.0520, .0560, .0440)); d = melt(d, f, .016)          # the middle of the face
    d = melt(d, line(Q, [(0, 2.1030, .0845, .0125), (.0250, 2.1075, .0860, .0125), (.0520, 2.1062, .0800, .0112), (.0725, 2.0985, .0690, .0100), (.0835, 2.0840, .0590, .0085)], (1, .95, 1)), .012)          # the heavy brow
    d = melt(d, line(Q, [(.0835, 2.0850, .0590, .0085), (.0868, 2.0660, .0555, .0078), (.0850, 2.0430, .0585, .0090), (.0770, 2.0260, .0660, .0125)], (1.12, 1, 1)), .008)          # the outer side of the socket
    d = melt(d, line(Q, [(.0800, 2.0330, .0640, .0095), (.0520, 2.0290, .0800, .0088), (.0310, 2.0430, .0850, .0080)]), .010)          # its lower edge
    d = melt(d, line(Q, [(0, 2.0950, .0830, .0120), (0, 2.0790, .0845, .0098), (0, 2.0640, .0945, .0086), (0, 2.0535, .1055, .0056)], (.84, 1, 1)), .011)          # the bridge of the nose
    d = melt(d, line(Q, [(.0150, 2.0880, .0790, .0080), (.0185, 2.0620, .0890, .0078), (.0245, 2.0380, .0935, .0082), (.0290, 2.0140, .0920, .0110), (.0235, 1.9960, .0945, .0118)]), .010)
    d = melt(d, line(Q, [(.0500, 2.0060, .0730, .0135), (.0660, 2.0170, .0720, .0150), (.0800, 2.0190, .0590, .0130)], (1, .92, 1)), .012)          # cheekbone
    arch = line(Q, [(.0820, 2.0185, .0560, .0108), (.0950, 2.0175, .0270, .0096), (.0995, 2.0180, -.0020, .0088), (.0960, 2.0200, -.0270, .0108)], (1.75, 1, 1))
    a = line(Q, [(0, 1.9850, .1000, .0115), (.0210, 1.9850, .0955, .0115), (.0385, 1.9865, .0720, .0112), (.0445, 1.9890, .0460, .0105), (.0445, 1.9910, .0260, .0090)]); t, roots = teeth(Q); a = melt(a, roots, .0045); d = melt(d, a, .010)          # the upper jaw with the roots in it
    d = carve(d, blob(Q, (.0640, 1.9900, .0580), (.0180, .0190, .0260)), .008); d = carve(d, blob(Q, (.0830, 2.0200, .0150), (.0150, .0420, .0330)), .007); d = melt(d, arch, .006)          # the hollow of the cheek; the arch stands free
    d = melt(d, line(Q, [(.0935, 2.0390, -.0300, .0060), (.0945, 2.0200, -.0330, .0105), (.0885, 2.0070, -.0420, .0130), (.0830, 1.9985, -.0440, .0100)]), .014); d = carve(d, blob(Q, (.1010, 2.0140, -.0305), (.0130, .0075, .0075)), .003)          # the root of the arch, the ear, the knob behind it
    d = carve(d, blob(Q, (0, 1.9660, .0530), (.0330, .0200, .0420)), .006); d = carve(d, blob(Q, (.0200, 1.9760, .0060), (.0230, .0130, .0180)), .010)          # palate and base are hollow
    sk = socket(Q); d = melt(d, np.maximum(sk-.0052, z-.0600), .004); d = carve(d, sk, .0035); d = carve(d, blob(Q, (.0445, 2.0215, .0900), (.0040, .0038, .0140)), .0020)
    n = melt(blob(Q, (.0108, 2.0165, .1000), (.0122, .0158, .0400)), blob(Q, (0, 2.0370, .1020), (.0108, .0215, .0420)), .006); d = carve(d, n, .0035); d = np.minimum(d, line(Q, [(0, 2.0500, .0690, .0016), (0, 2.0100, .0850, .0020)])); d = melt(d, line(Q, [(0, 2.0010, .0960, .0050), (0, 2.0030, .1040, .0020)]), .004)          # the hole of the nose, the thin wall in it, the thorn below it
    d = melt(d, blob(Q, (.0140, 1.9770, -.0180), (.0090, .0070, .0130)), .008); d = melt(d, line(Q, [(.0165, 1.9880, .0260, .0050), (.0190, 1.9840, .0120, .0042), (.0240, 1.9860, -.0040, .0050)]), .006); d = melt(d, line(Q, [(0, 1.9740, -.0640, .0040), (.0300, 1.9860, -.0820, .0036), (.0560, 2.0040, -.0780, .0036)]), .012);          # what one sees from below
    k = np.where(t < d, 1, 0); k = np.where((sk < .002) & (z < .066) | (n < .002) & (z < .080), 2, k); d = np.minimum(d, t); return d+.00045*noise(P0, 95, 3)+.00025*noise(P0, 300, 5), k
class Pictures:
    """the four paintings, laid on in metres. The light that is painted into sides and back is partly taken out, for he turns"""
    def __init__(s):
        s.im = {}
        for n, f, flat in (('front', 'skull_front.png', .25), ('left', 'skull_v_left.png', .55), ('back', 'skull_v_back.png', .60), ('right', 'skull_v_right.png', .45)):
            im = filled(pic(f), .11, 3); l = im.mean(2); b = gaussian_filter(l, im.shape[0]*.07); s.im[n] = np.clip(im*((np.median(l[l > .2])/np.maximum(b, .08))**flat)[..., None], 0, 1)
        s.gain = dict.fromkeys(s.im, 1.)
    def take(s, n, P):
        x, y, z = P.T; h = s.im[n].shape[0]/1000
        if n in ('front', 'back'): m, c, top = (.0003556, 500, 47) if n == 'front' else (.0003415, 501, 42); u = c+(x if n == 'front' else -x)/m; v = top+(2.2-y)/m
        else: m = .0004202; u = 514-(z+.016)/m if n == 'left' else 490+(z+.016)/m; v = 125+(2.2-y)/m
        return grab(s.im[n], u*h, v*h)*s.gain[n]
    def shares(s, P, N):
        x, y, z = P.T; f = np.clip((N[:, 2]-.20)/.56, 0, 1)**1.5; face = step(z, .030, .056)*step(np.abs(x), .094, .084); l, r = (np.clip((N[:, 0]*g-.34)/.52, 0, 1)**1.5*(1-.85*face*(N[:, 2] > .05)) for g in (1, -1)); b = np.clip((-N[:, 2]-.28)/.52, 0, 1)**1.5; return dict(front=f*(1+3*face), left=l, right=r, back=b)
    def match(s, P, N):
        """sides and back in the brightness of the front"""
        w = s.shares(P, N)
        for n, m in (('left', 'front'), ('right', 'front'), ('back', 'left')):
            i = np.nonzero((w[n] > .06) & (w[m] > .06))[0]
            if len(i) > 200: a, b = s.take(m, P[i]).mean(1), s.take(n, P[i]).mean(1); s.gain[n] *= float(np.clip(np.median(a+.05)/np.median(b+.05), .80, 1.45))
        return s
    def look(s, P, N):
        w = s.shares(P, N); t = sum(w.values()); c = sum(w[n][:, None]*s.take(n, P) for n in w)/np.maximum(t, 1e-6)[:, None]; return c, np.clip(t/.12, 0, 1)
def hollow(P, F, h=.001, x0=-.10, z0=-.13, nx=200, nz=250):
    """The sculpt has a hundred small grooves between palate and neck, which no few triangles can hold. They are cut out, and one calm vault closes the place, for he is seen from below by everybody smaller than him.
    Returns the points, the faces that stay, and the vault"""
    from scipy.ndimage import map_coordinates
    Q = np.concatenate([P, P[F].mean(1), (P[F]+P[np.roll(F, -1, 1)]).reshape(-1, 3)/2]); i = ((Q[:, [0, 2]]-[x0, z0])/h).astype(int); ok = (i >= 0).all(1) & (i[:, 0] < nx) & (i[:, 1] < nz); lo = np.full(nz*nx, 9., np.float32); np.minimum.at(lo, i[ok, 1]*nx+i[ok, 0], Q[ok, 1].astype(np.float32)); lo = lo.reshape(nz, nx); lo = np.where(lo > 8, cv2.erode(lo, np.ones((3, 3), np.uint8)), lo)          # how low every place hangs
    X, Z = np.meshgrid(x0+(np.arange(nx)+.5)*h, z0+(np.arange(nz)+.5)*h); roof = np.float32((lo > 1.992) & (lo < 2.045) & (Z > -.036) & (Z < .050) & (np.abs(X) < .088)); roof = cv2.morphologyEx(roof, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); g = lambda a, s: cv2.GaussianBlur(a, (0, 0), s); S = g(np.where(roof > 0, lo, 0), 7)/np.maximum(g(roof, 7), 1e-4); S = np.where(g(roof, 7) > .004, S, 2.015); m = step(g(roof, 2.5), .45, .85); at = lambda a, x, z: map_coordinates(np.float32(a), [(z-z0)/h-.5, (x-x0)/h-.5], order=1, mode='nearest')
    x, y, z = P.T; k = at(m, x, z)*(np.abs(x) < .098)*(z > -.128)*(z < .118)*(1-step(y-at(lo, x, z), .008, .016)); V = np.stack([x, y*(1-k)+k*at(S, x, z), z], 1); stay = k[F].min(1) < .6
    gx, gz = np.arange(-.096, .0961, .006), np.arange(-.044, .0601, .0065); X, Z = np.meshgrid(gx, gz); n, w = X.shape; a = np.arange(n*w).reshape(n, w)[:-1, :-1].ravel(); T = np.concatenate([np.stack([a, a+1, a+w], 1), np.stack([a+1, a+w+1, a+w], 1)]); v = np.stack([X.ravel(), at(S, X.ravel(), Z.ravel())+.0018, Z.ravel()], 1); in_ = at(g(roof, 3.), X.ravel(), Z.ravel()) > .16; reach = np.interp(v[:, 2], [-.045, -.020, -.008, .015, .030, .050], [.077, .074, .082, .087, .070, .062]); T = T[in_[T].any(1) & (np.abs(v[:, 0]) < reach)[T].all(1)];          # it must not look out above his cheekbones and behind his ears
    u, j = np.unique(T, return_inverse=True); return V, stay, (v[u], j.reshape(-1, 3))
def whole_(P, F, stay, least=1000):
    """which faces stay when the shreds are gone that the cut has left hanging in the air"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    _, inv = np.unique(np.round(P*2e5).astype(np.int64), axis=0, return_inverse=True); t = inv.ravel()[F[stay]]; n = t.max()+1; _, lab = connected_components(coo_matrix((np.ones(2*len(t)), (t[:, :2].T.ravel(), t[:, 1:].T.ravel())), (n, n)), directed=False); out = stay.copy(); out[stay] = np.bincount(lab[t[:, 0]])[lab[t[:, 0]]] >= least; return out
def even(pics, much=dict(front=.15, left=.62, right=.55, back=.90), tone=dict(front=0, left=-.10, right=-.10, back=-.13), wide=.050):
    """The paintings have a sun of their own, on the back of the head even a shadow with an edge. The game brings its own light: here the large light and dark goes out of them, cracks, stains and pores stay"""
    lum = lambda a: np.log(a.mean(2)+.03); f = next(p for p in pics if p['name'] == 'front'); L = lum(f['img']); m = f['mask'] > .9; T = np.quantile(L[m], .60); tint = f['img'][m & (L > T-.35)].mean(0); tint = tint/tint.mean()
    for p in pics:
        m = np.float32(p['mask']); L = np.float32(lum(p['img'])); s = wide*p['img'].shape[1]; blur = lambda a: cv2.GaussianBlur(a, (0, 0), s); n = np.maximum(blur(m), 1e-3); G = blur(L*m)/n; k = much[p['name']]; c = np.stack([blur(np.float32(p['img'][..., i])*m)/n for i in range(3)], 2); c = c/np.maximum(c.mean(2, keepdims=True), 1e-3); p['img'] = np.clip(p['img']*np.clip(np.exp(k*(T+tone[p['name']]-G)), .55, 1.42)[..., None]*(tint/np.maximum(c, .2))**(.72*k), 0, 1).astype(np.float32)
    return pics
def vault(P, N, k, pics=None):
    """nearly black, a little bone in it towards the edges"""
    c = mix(bone(P, .5+0*P[:, 0], 420)*.42, DEEP*.85, .55+.45*step(np.abs(P[:, 0]), .080, .030)); return np.clip(c*TINT, 0, 1), np.full(len(P), .8), np.zeros(len(P))
def shaded(c, P, N):
    """what faces down between teeth and neck lies in the dark, and so do the small splinters at the rim of the vault"""
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; deep = step(x, .087, .078)*step(z, .046, .036)*step(z, -.042, -.030)*step(y, 2.026, 2.012); return scar(mix(c*((1-.60*step(-N[:, 1], .10, .70)*step(y, 2.040, 2.015))*(1-.62*deep))[:, None], A(.020, .015, .011), dark(P, N)), P)
def dark(P, N):
    """from the rim inwards the sockets sink into the dark: lit to their bottom he looked surprised. And in his nose one sees the dark, not its splinters"""
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; s = interp(z, [.030, .050, .070, .088, .13], [.42, .80, .97, 1.02, 1.10]); u, v = x-interp(z, [.030, .070, .13], [.0375, .0505, .0520]), y-EYE[1]-.0006; p, q = u*np.cos(.24)-v*np.sin(.24), u*np.sin(.24)+v*np.cos(.24); r = (np.abs(p/(HOLE[0]*s))**3.1+np.abs(q/(HOLE[1]*s))**3.1)**(1/3.1); d = step((r-1)*HOLE[0]*s*.85, .0045, .0015)*step(z, .0800, .0600)*(z > .02); out = (u*N[:, 0]*np.sign(P[:, 0])+v*N[:, 1])/np.maximum(hyp(u, v), 1e-6); d = d*np.where(r < .90, 1, step(-out, -.05, .30));          # only what looks into the socket, not the temple behind its wall
    nose = step(x, .023, .019)*step(y, 2.002, 2.008)*step(y, 2.054, 2.050)*step(z, .099, .091)*(z > -.02); return np.maximum(.90*d, .88*nose)
SCAR = A((-.0807, 2.1006), (-.0569, 2.1137), (-.0200, 2.1314), (-.0015, 2.1507))
def scar(c, P):
    """a thin old crack from the temple over his right brow, where the approved drawing has it, with a light lower lip"""
    x, y, z = P.T; jag = .0016*noise(P, 130, 5)+.0008*noise(P, 420, 6); best = np.full(len(P), 9.); way = np.zeros(len(P))
    for k in range(3): a, e = SCAR[k], SCAR[k+1]-SCAR[k]; t = np.clip(((x-a[0])*e[0]+(y-a[1])*e[1])/(e@e), 0, 1); d = hyp(x-a[0]-t*e[0], y-a[1]-t*e[1]+jag); m = d < best; best, way = np.where(m, d, best), np.where(m, (k+t)/3, way)
    w = .0011*(1-.75*way); on = z > .02; c = mix(c, A(.060, .042, .028), step(best, w+.0007, w-.0002)*on); return mix(c, A(.74, .68, .54), np.exp(-((best-w-.0016)/.0009)**2)*on*(1-way)*.35)
PICS = None; TINT = A(.862, .935, 1.045)          # the warm light of the game makes the bone more orange than the drawing is: so much is taken back
def glow(P, lamp):
    """how much of the cold light in the sockets falls on the bone around it"""
    q = P.copy(); q[:, 0] = np.abs(q[:, 0]); r = np.linalg.norm((q-A(*lamp[:3]))*A(1, 1, .8), axis=1); return np.exp(-(r/.0085)**2)*.75*(P[:, 2] < lamp[2]+.019)*(P[:, 2] > .012)
def paint(P, N, k, pics=None):
    global PICS
    if PICS is None: PICS = Pictures().match(P, N)
    x, y, z = P.T; c, w = PICS.look(P, N); own = bone(P, .55+0*x, 400)*.80; own = mix(own, DEEP*1.5, step(-N[:, 1], .35, .95)*step(y, 2.02, 1.99)*.62); under = step(-N[:, 1], .70, .95)*step(y, 2.020, 2.000)*(k != 1); c = mix(own, c, w*(1-under)); c = mix(c, c*.42, step(-N[:, 1], .5, .9)*(k == 1)*.6)
    c = mix(c, np.minimum(c, DEEP*1.15), (k == 2)*.72); return np.clip(c*TINT, 0, 1), np.where(k == 1, .42, .60)+.15*(k == 2), np.zeros(len(x))
def build(cell=.0015): V, F = surface(lambda P: field(P)[0], (-.115, 1.935, -.172), (.115, 2.212, .136), cell); return V, F, field(V)[1]
if __name__ == '__main__':
    import sys, time; sys.path.insert(0, os.environ.get('SEE', '.')); from see2 import show; t = time.time(); V, F, k = build(.0024 if 'QUICK' in os.environ else .0015); print(len(V), len(F), round(time.time()-t, 1), 's', V.min(0).round(4), V.max(0).round(4)); N = normals(V, F); c = paint(V, N, k)[0]; print('gains', PICS.gain); kw = dict(C=A(0, 2.075, -.016), rad=.150)
    show(V, F, sys.argv[1], col=c if 'CLAY' not in os.environ else np.full((len(V), 3), .62), views=((0, 0), (.6, .1), (1.57, 0), (3.14, .1), (-.7, -.35), (.5, -.95)), size=640, rows=2, ao=False, **kw); print(round(time.time()-t, 1), 's')
