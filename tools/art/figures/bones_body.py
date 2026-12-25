"""The skeleton mage above his belt, made by calculation: the coat with its open front, the bare breast in it, belt and buckle, the plates on his shoulders, the leather sleeves.
Every measure is read off the approved front view (gen/bones/one_front_5.png), so that the painting lies on the shapes place by place; his back takes the painted coat of cb_4.png. What no picture shows is painted by rule in the same colours.
Metres; the arms straight out as in the picture, 1.667 high. python bones_body.py picture.jpg shows it from all sides"""
import os, sys, numpy as np, cv2; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
from scipy.ndimage import gaussian_filter1d
from bones_cloth import A, unit, step, noise, hash_, smooth, mix, leather, stitches, interp, WOOL, HOLLOW, LINING, LEATHER, EDGE, BLACK, WORN, THREAD, BRASS, MUD
from bones_shapes import melt, carve, blob, rod, line, slab, surface, normals, bone, DEEP
ART = paths.DATA+'/gen/bones/'
hyp = np.hypot; pic = lambda f: cv2.cvtColor(cv2.imread(ART+f), cv2.COLOR_BGR2RGB).astype(np.float32)/255
def filled(im, far=.09, rim=5):
    """no grey background: beyond the outline every place takes the colour of the nearest painted one"""
    from scipy.ndimage import distance_transform_edt, binary_opening, label; bg = np.concatenate([im[:30, :30], im[:30, -30:]]).reshape(-1, 3).mean(0); lab, n = label(np.abs(im-bg).max(2) <= far); out = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])); m = binary_opening(~np.isin(lab, out[out > 0]), iterations=2); m = cv2.erode(np.uint8(m), np.ones((3, 3), np.uint8), iterations=rim, borderValue=1) > 0; i = distance_transform_edt(~m, return_indices=True, return_distances=False); return im[i[0], i[1]]
def grab(im, x, y, k=30000): return np.clip(np.concatenate([cv2.remap(im, np.float32(x[i:i+k, None]), np.float32(y[i:i+k, None]), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).reshape(-1, 3) for i in range(0, len(x), k)]), 0, 1)
def rubbed(im, x0, x1, y0, y1, much=.040):
    """a few thin light scratches rubbed out of a painting: only the lines go, the wool between them stays"""
    a = np.uint8(np.clip(im[y0:y1, x0:x1], 0, 1)*255); l = a.astype(np.float32).mean(2)/255; m = np.uint8(l-cv2.GaussianBlur(cv2.medianBlur(np.uint8(l*255), 11), (0, 0), 3).astype(np.float32)/255 > much); m[:3] = m[-3:] = 0; m[:, :3] = m[:, -3:] = 0; im = im.copy(); im[y0:y1, x0:x1] = cv2.inpaint(a, cv2.dilate(m, np.ones((3, 3), np.uint8)), 4, cv2.INPAINT_TELEA).astype(np.float32)/255; return im
class Pictures:
    """front(x, y): the approved view. back(x, y): the painted back of the coat, in the brightness of the front"""
    def __init__(s): s.f, s.b = filled(pic('one_front_5.png')), rubbed(filled(pic('cb_4.png')), 560, 642, 794, 880); a = s.f[700:1000, 510:570].reshape(-1, 3).mean(0); c = s.b[600:1100, 380:480].reshape(-1, 3).mean(0); s.gain = np.clip(a/c, .6, 2.2); s.wool = a; x, y = [q.ravel() for q in np.meshgrid(np.linspace(.07, .23, 60), np.linspace(.45, 1., 90))]; s.half = s.back(x, y).mean()/s.back(-x, y).mean()          # his left half is painted lighter than the right one
    def front(s, x, y): return grab(s.f, 667.5+np.asarray(x)/.0018456, 1276-np.asarray(y)/.0018456)
    def on(s, take, ax, y, m, inner, start):
        """beyond the outline of the painted coat: above the belt the picture is mirrored there; on the skirts the wool begins anew from further in, with a soft passage, for mirrored wool makes faces"""
        k = step(ax, inner-.030, inner)[:, None]; low = step(y, 1.24, 1.17)[:, None]; return take(np.where(ax > m, 2*m-ax, ax))*(1-low)+low*(take(np.minimum(ax, inner))*(1-k)+k*take(np.clip(ax-inner+start, 0, inner)))
    rim = staticmethod(lambda y: interp(y, [.22, .3, .4, .6, .8, 1., 1.1, 1.2, 1.3, 1.4, 1.5, 1.54, 1.57], [.285, .400, .390, .352, .314, .277, .260, .246, .231, .231, .252, .270, 9.]))          # where the painted coat ends in the front view
    def coat(s, ax, y): m = s.rim(y); return s.front(-np.where(ax > m, 2*m-ax, ax), np.maximum(y, .232))          # his right half serves for both, for there no strap lies on it
    def back(s, x, y):
        y = np.maximum(np.asarray(y), .236); x = np.asarray(x); v = 538-(y-1.30)/.001503; gap = interp(v, [700, 800, 900, 1000, 1150, 1250], [0, 4, 9, 16, 18, 20]); m = interp(y, [.24, .35, .45, .62, .80, .96, 1.01, 1.10, 1.17, 1.28, 1.33, 1.42, 1.56, 1.66, 1.75], [.300, .312, .305, .294, .277, .262, .255, .243, .235, .222, .222, .236, .240, .330, .335]); sg = np.where(x >= 0, 1, -1); return np.clip(s.on(lambda a: grab(s.b, 516-sg*np.abs(a)/.00173-sg*gap, v), np.abs(x), y, m, m, .062)*s.gain, 0, 1)
# ---- the lines of the coat
def table(y, *v): y = A(*y); t = np.linspace(y[0], y[-1], 500); return t, [gaussian_filter1d(interp(t, y, A(*q)), 12, mode='nearest') for q in v]
T_, (HALF, FRONT, BACK) = table((1.15, 1.25, 1.32, 1.40, 1.50, 1.60, 1.70, 1.78, 1.84, 1.90), (.2575, .246, .243, .244, .256, .262, .246, .200, .150, .105), (.142, .134, .130, .132, .140, .140, .120, .080, .030, -.010), (-.200, -.190, -.188, -.192, -.205, -.218, -.222, -.205, -.180, -.150))
E_, (EDGE_,) = table((1.05, 1.10, 1.20, 1.30, 1.40, 1.50, 1.60, 1.70, 1.78, 1.86, 1.95), (.1255, .1235, .120, .113, .110, .107, .104, .098, .100, .118, .14))
edge = lambda y: interp(y, E_, EDGE_); FLOOR = .043          # how deep the breast lies behind the coat's edge
ARM0, ARM1, SEAM = (.205, 1.742, -.058), (.475, 1.663, -.060), 1.165
def torso(P): y = P[:, 1]; a, f, k = (interp(y, T_, q) for q in (HALF, FRONT, BACK)); c, b = (f+k)/2, (f-k)/2; r = (np.abs(P[:, 0]/a)**2.5+np.abs((P[:, 2]-c)/b)**2.5)**.4; return (r-1)*np.minimum(a, b)*.92
def side(P): Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); return Q
cuffline = lambda Q: (Q[:, 0]-.440)*.933-(Q[:, 1]-1.653)*.36          # 0 where the blue sleeve ends, slanting as in the picture
def shoulder(Q): e = cuffline(Q); return np.maximum(rod(Q, ARM0, ARM1, .148, .100)-.011*step(e, -.055, 0), e), e
def coat0(Q): return melt(torso(Q), shoulder(Q)[0], .05)
def folds(P, Q):
    """few, big, soft: down from the armpits, gathered at the waist, round the sleeves"""
    x, y, z = Q.T; a = np.arctan2(P[:, 0], P[:, 2]+.035); up = 1-step(x, .22, .30); w = np.sin(a*9+1.3*np.sin(a*2+.7)+2.2*noise(np.stack([a*1.2, y*1.1, 0*a], 1), 1., 5)); e = cuffline(Q); arm = np.arctan2(y-1.70, z+.06)
    return up*(.0045*w*step(y, 1.66, 1.36)+.002*noise(np.stack([a*7, y*5, 0*a], 1), 1., 6))+(1-up)*.0052*np.sin(e*2*np.pi/.062+1.5*np.sin(arm*1.2+.4)+2.4*noise(Q, (9, 7, 9), 7))*step(e, -.22, -.12)
YOKE = lambda x: interp(np.abs(x), [0, .035, .085, .15, .20, .245, .30], [1.612, 1.645, 1.692, 1.712, 1.712, 1.735, 1.77])          # lower edge of the leather over his back, as painted
def coat(P):
    """distance, and what it is: 0 wool, 1 border of the sleeve, 2 edge of the front, 3 inside, 4 yoke, 5 half belt, 6 leather sleeve"""
    Q = side(P); x, y, z = Q.T; d, e = shoulder(Q); t = torso(Q); d = melt(t, d, .05)-folds(P, Q); behind = step(z, -.06, -.10); yk = step(y-YOKE(x), -.003, .003)*behind*(x < .30); hb = step(np.abs(y-1.303), .0315, .0285)*behind*step(x, .205, .200)
    d = d-.0045*yk-.0075*hb-.0035*step(np.abs(e+.012), .0165, .0140)*(x > .3)-.003*step(x-edge(y), .0150, .0115)*(z > 0)*(y < 1.80)-.0016*step(np.abs(P[:, 0]), .012, .009)*behind; d = np.maximum(np.maximum(d, SEAM-y), y-1.872-1.6*np.clip(x-.118, 0, 1)); mouth = np.maximum(rod(Q, ARM0, ARM1, .126, .085), -(e+.024)); wall = d; d = carve(d, mouth, .004)
    fl = interp(y, T_, FRONT)-FLOOR-.010; way = np.maximum(x-edge(y), fl-z); neck = np.maximum((hyp(x/.103, (z+.045)/.098)-1)*.098, 1.735-y); hole = np.minimum(way, neck); d = carve(d, hole, .006)
    c = Q[:, 1]-1.667; g = np.clip((x-.40)/.25, 0, 1); r = .0925-.007*g; ang = np.arctan2(c, z+.061); wr = .72*np.sin(x*2*np.pi/.049+2.4*np.sin(ang+.6)+3.0*noise(P, (11, 8, 8), 9))+.50*np.sin(x*2*np.pi/.083-2.0*np.sin(ang-.9)+2.6*noise(P, (7, 9, 9), 10)); arm = np.maximum(np.maximum(hyp(c, z+.061)-r-.0055*wr*step(x, .42, .47), x-.655), .395-x); k = np.zeros(len(P), int); on = np.abs(e+.012) < .0165
    k[on & (x > .3)] = 1; k[(x-edge(y) < .0125) & (z > 0) & (y < 1.80) & (x < .2)] = 2; k[yk > .5] = 4; k[hb > .5] = 5; k[(hole < .0035) | (mouth < .003) & (mouth+wall < 0) & (x > .3)] = 3; k[arm < d] = 6; return np.minimum(d, arm*.9), k
def sharp(P, k):
    """the borders exactly, not as coarse as the points of the shape"""
    Q = side(P); x, y, z = Q.T; e = cuffline(Q); behind = step(z, -.06, -.10); j = np.zeros(len(P), int); j[(e > -.0285) & (x > .3)] = 1; j[(e > .009) & (x > .3)] = 6; j[(x-edge(y) < .0125) & (z > 0) & (y < 1.80) & (x < .2)] = 2; j[step(y-YOKE(x), -.003, .003)*behind*(x < .30) > .5] = 4; j[step(np.abs(y-1.303), .0315, .0285)*behind*step(x, .205, .200) > .5] = 5; return np.where(np.isin(k, (0, 1, 2, 4, 5)), j, k)
# ==== the open front: dark leather behind, the bones on it, sash, belt and buckle
RIBS = [[(.030, 1.757, .010, .0125), (.060, 1.764, .004, .0115), (.098, 1.782, -.012, .0105)], [(.020, 1.668, .022, .0125), (.055, 1.664, .021, .0120), (.108, 1.669, .008, .0135)], [(.022, 1.636, .022, .0125), (.060, 1.618, .021, .0120), (.114, 1.605, .008, .0135)], [(.022, 1.602, .021, .0115), (.060, 1.583, .021, .0112), (.116, 1.555, .008, .0125)], [(.020, 1.579, .020, .0105), (.048, 1.562, .023, .0112), (.068, 1.537, .025, .0112), (.086, 1.500, .023, .0110), (.114, 1.468, .010, .0120)], [(.068, 1.541, .017, .0100), (.114, 1.512, .006, .0110)], [(.095, 1.462, .008, .0095), (.116, 1.446, .002, .0110)]]
BAND = lambda x: 1.308+.055*x
def chest(P):
    """0 dark leather, 1 bone, 2 sash, 3 belt, 4 steel, 5 straps across"""
    Q = side(P); x, y, z = Q.T; X = P[:, 0]; f0 = interp(y, T_, FRONT)-FLOOR; curve = .55*x*x*4; f = f0-curve; yl = 1.408+.26*x; belly = step(y-yl, -.002, .003)*step(y, 1.56, 1.53); f = f+belly*(.010+.005*np.exp(-(x/.010)**2)+.003*step(y-yl, .014, .010)); sash = step(y, 1.332, 1.338)*step(y-yl, .006, -.004); fold = np.sin((y*210+(np.where(X > 0, 1, -1))*x*170)+2.5*noise(P, (22, 12, 1), 11)); f = f+sash*(.012+.0055*fold)
    d = (z-f)*.80; k = np.zeros(len(P), int); k[sash > .5] = 2; F_ = lambda pts: [(a, b, float(interp(b, T_, FRONT))-FLOOR-2.2*a*a+c+.004, r) for a, b, c, r in pts]
    b = np.full(len(P), 9.)
    for r in RIBS: b = np.minimum(b, line(Q, F_(r), (1, 1, 1.15)))
    s = line(Q, F_([(0, 1.752, .024, .017), (0, 1.720, .026, .017), (0, 1.690, .030, .020), (0, 1.655, .028, .016), (0, 1.600, .028, .0165), (0, 1.572, .025, .014)]), (.62, 1, 1.25)); s = melt(s, line(Q, F_([(.0, 1.750, .022, .0145), (.020, 1.752, .020, .0140)]), (1, 1, 1.2)), .010); s = melt(s, blob(Q, (0, 1.690, float(interp(1.69, T_, FRONT))-FLOOR+.037), (.0245, .024, .012)), .006); s = carve(s, blob(Q, (0, 1.776, .11), (.011, .011, .05)), .006); s = melt(s, line(Q, F_([(0, 1.577, .0235, .0135), (0, 1.538, .018, .0062)]), (.60, 1, 1.2)), .005); b = melt(b, s, .007)          # breastbone: handle, the bump, body, its thin end
    b = b+.0010*noise(P, 70, 21)+.0005*noise(P, 210, 22); st = line(P, [(-.110, 1.737, .082, .0125), (-.018, 1.706, .098, .0125)], (1, 1, 2.6)); st = np.minimum(st, line(P*A(-1, 1, 1), [(-.110, 1.737, .082, .0125), (-.018, 1.706, .098, .0125)], (1, 1, 2.6)))
    bz = f0-curve+.030; b1 = np.maximum(np.maximum(np.abs(y-BAND(X))-.0355, z-bz), bz-.03-z); b2 = np.maximum(np.maximum(np.abs(y-1.252-.10*X)-.020, z-bz+.009), bz-.03-z); belt = np.minimum(b1, b2)-.0015
    q = lambda *p: [(u, v, float(interp(v, T_, FRONT))-FLOOR-2.2*u*u+.036, r) for u, v, r in p]; bu = line(P, q((-.040, 1.317, .0052), (.015, 1.348, .0060), (.068, 1.326, .0055), (.080, 1.341, .0058), (.080, 1.262, .0062), (.068, 1.272, .0055), (.022, 1.243, .0058), (-.030, 1.254, .0052), (-.040, 1.279, .0045)), (1, 1, 1.25)); bu = np.minimum(bu, line(P, q((-.042, 1.279, .0050), (.076, 1.296, .0040)), (1, 1, 1.2)))
    out = d
    for m, i in ((b, 1), (st, 5), (belt, 3), (bu, 4)): k = np.where(m < out, i, k); out = np.minimum(out, m)
    return np.maximum(np.maximum(out, x-edge(y)-.012), np.maximum(SEAM-y, y-1.80)), k
# ==== the plates on his shoulders: outlines in the front view, laid round the shoulder before and behind alike
UPPER = A((.150, 1.790), (.206, 1.905), (.215, 2.02), (.52, 2.02), (.475, 1.835), (.452, 1.802), (.395, 1.785), (.345, 1.748), (.290, 1.700), (.235, 1.713), (.165, 1.713)); UNDER = A((.20, 1.75), (.225, 2.02), (.56, 2.02), (.500, 1.800), (.487, 1.768), (.420, 1.735), (.345, 1.688), (.285, 1.700), (.25, 1.725)); BOSS = A(.172, 1.742); BR = .0615
def inside(x, y, poly):
    """signed distance to an outline, negative inside"""
    d = np.full(len(x), 9.); s = np.ones(len(x)); P = np.stack([x, y], 1)
    for a, b in zip(poly, np.roll(poly, -1, 0)): e = b-a; w = P-a; t = np.clip(w@e/(e@e), 0, 1); d = np.minimum(d, hyp(*(w-t[:, None]*e).T)); c = np.stack([y >= a[1], y < b[1], e[0]*w[:, 1] > e[1]*w[:, 0]]); s = np.where(c.all(0) | (~c).all(0), -s, s)
    return d*s
class Plates:
    def __init__(s):
        s.seat = []
        for sg in (1, -1):          # where the bosses sit, before and behind
            z = np.linspace(-.30, .25, 1200); Q = np.stack([np.full(1200, BOSS[0]), np.full(1200, BOSS[1]), z], 1); d = coat0(Q); i = np.nonzero(d < 0)[0]; j = i[-1] if sg > 0 else i[0]; c = Q[j]; g = A(*[coat0((c+q)[None])[0]-coat0((c-q)[None])[0] for q in np.eye(3)*.01]); n = unit(unit(g)*.55+A(0, 0, sg)*.45); t = unit(np.cross(A(0, 1, 0), n))*sg; s.seat.append((c+n*.0245, n, t, np.cross(n, t*sg)))
    def field(s, P):
        """0 dark tooled upper plate, 1 brown lower one, 2 its rims, 3 steel boss, 4 stud"""
        Q = side(P); x, y, z = Q.T; c = coat0(Q); m1, m2 = inside(x, y, UPPER), inside(x, y, UNDER); near = np.maximum(-.105-z, z-.0)*0
        a = np.maximum(np.abs(c-.0215)-.0065, m1); r1 = np.maximum(np.abs(c-.0235)-.0088, np.abs(m1+.0062)-.0062); b = np.maximum(np.abs(c-.0095)-.0060, m2); r2 = np.maximum(np.abs(c-.0105)-.0085, np.abs(m2+.0050)-.0050); up = np.minimum(a, r1)-.0012; lo = np.minimum(b, r2)-.0012; k = np.where(up < lo, np.where(r1 < a, 2, 0), 1); d = np.minimum(up, lo)
        for (o, n, _, _), big in zip(s.seat, (1., .86)):
            q = Q-o; h = q@n; r = np.linalg.norm(q-h[:, None]*n, axis=1)/big; ring = np.maximum(np.abs(h-.002)-.010, np.maximum(r-BR, .0455-r))-.0015; dome = np.maximum(hyp(r, h+.062)-.0805, np.maximum(r-.0475, -.012-h)); st = np.linalg.norm(q-n*.0205, axis=1)-.0082; m = np.minimum(np.minimum(ring, dome), st); k = np.where(m < d, np.where(st <= m, 4, 3), k); d = np.minimum(d, m)
        return np.maximum(d, .02-x), k
# ==== paint
def lit(N, a=.10, b=.42): return step(N[:, 2], a, b)
def plain_back(pics, x, y, k, free):
    """the painted back. free: there is only wool beside the ends of the half belt, for in the picture its loops and a piece of background follow; and the painted shoulder caps stay away from the sleeves"""
    ax = np.abs(x); lim = interp(y, [1.60, 1.647, 1.7075, 1.72, 1.80], [.36, .306, .245, .232, .232]); x = np.where((k != 4) & (ax > lim), np.sign(x)*(2*lim-ax), x); c = pics.back(x, y)
    if free.any(): s = step(y[free], 1.255, 1.353)[:, None]; c[free] = pics.back(x[free], 2.486-y[free])*(1-s)+pics.back(x[free], 2.730-y[free])*s
    return c
def paint_coat(P, N, k, pics):
    x, y, z = P.T; ax = np.abs(x); own = -ax; U = np.stack([np.arctan2(x, z+.035)*.22, y, 0*y], 1); on_arm = step(ax, .24, .30); U = mix(U, np.stack([np.arctan2(y-1.70, z+.06)*.12, ax*1.25, 0*y], 1), on_arm); n = .55*noise(U, (5.5, 3.2, 1), 11)+.30*noise(U, (17, 9, 1), 12); fine = .6*noise(P, (330, 120, 330), 13)+.4*noise(P, (120, 330, 120), 14); base = pics.wool*1.02; c = mix(np.broadcast_to(base*.80, (len(x), 3)), base*1.45, .30+.55*n)*(1+.12*fine)[:, None]
    c = mix(c, HOLLOW, step(noise(U, (9, 2.2, 1), 15), .25, .75)*.35); c = mix(c, A(.255, .270, .305)*(1+.16*fine)[:, None], step(noise(U, (15, 3.4, 1), 16)+.35*noise(U, (52, 9, 1), 17), .12, .62)*.62); c = mix(c, A(.120, .112, .118), step(noise(U, (12, 2.8, 1), 18)+.3*noise(U, (40, 8, 1), 19), .30, .80)*.60);          # brushed like the painted wool: worn grey lights and brown shadows, in long strokes
    a = np.abs(np.arctan2(y-1.70, z+.06))/np.pi; c = mix(c, pics.coat(.170+.20*a, .36+(ax-.26)*1.7)*1.04, on_arm*.80)          # the sleeves show themselves when his arms hang down: they get the wool of the painted skirt
    rou = np.full(len(x), .86); met = np.zeros(len(x)); arm = (ax > .30) | (ax > .27) & (y < 1.66) & (y > 1.52); turn_ = np.clip(np.abs(np.arctan2(x, z+.035))/np.pi, 0, 1); round_ = np.sign(x)*(.236-.235*np.clip(.80-turn_, 0, .5)*np.pi*.62); bx, by = ax-BOSS[0], y-BOSS[1]; br = np.maximum(hyp(bx, by), 1e-4); far_ = np.maximum(br, BR+.016)/br; f = np.where(arm[:, None], pics.front(own, y), pics.coat(BOSS[0]+bx*far_, BOSS[1]+by*far_)); w = np.where(arm, step(np.abs(N[:, 2]), .10, .42), lit(N))*(k != 3); w = w*step(np.minimum(inside(ax, y, UPPER), inside(ax, y, UNDER)), .004, .016)*(1-step(ax, pics.rim(y)-.045, pics.rim(y)-.012)*step(y, 1.32, 1.22)*~arm); free = (np.abs(y-1.304) < .061) & (k != 5) & ((ax > .199) | (z > -.075)); c = mix(c, plain_back(pics, round_, y, k, free), .82*(~arm)*(y < 1.66)*step(turn_, .16, .26)); c = mix(c, f, w*.95); bk = step(-N[:, 2], .10, .42)*~arm*(y < 1.86); c = mix(c, plain_back(pics, x, y, k, free), bk*.95); e5 = .2025-ax; c = np.where((k == 5)[:, None], mix(mix(c, c*.32, step(e5, .0055, .0022)), THREAD*.75, stitches(e5, y, .0098, every=.0125, long=.0075, wide=.0013)*.7), c)
    lea = leather(U[:, 0], U[:, 1], 77, A(.185, .126, .104), A(.320, .230, .188)); s = np.isin(k, (1, 5)) | (k == 4); fill = s & (np.maximum(w, bk) < .9); c = np.where(fill[:, None], mix(lea*.92, c, np.maximum(w, bk)), c)
    e = cuffline(side(P))+.012; way = np.arctan2(y-1.70, z+.06)*.12; hem = mix(c, c*.32, step(np.abs(np.abs(e)-.0148), .0026, .0008)); hem = mix(hem, THREAD*.75, stitches(np.abs(e), way, .0106, every=.0125, long=.0075, wide=.0013)*.7); nail = hyp((way/.0377 % 1-.5)*.0377, e); hem = mix(hem, hem*.35, step(nail, .0056, .0042)); hem = mix(hem, BRASS*np.clip(1.15-nail/.0070, .45, 1.1)[:, None], step(nail, .0040, .0032)); c = np.where((k == 1)[:, None], mix(hem, c, np.maximum(w, bk)), c)          # the cuff goes on where the painting ends: dark edges, stitches, small nails
    rou = np.where(s, .60, rou)
    sl = k == 6; tone = A(.150, .098, .080); ls = leather(x, np.arctan2(y-1.667, z+.061)*.09, 81, tone, A(.300, .205, .165)); c = np.where(sl[:, None], mix(ls, f, w*.92*step(ax, .665, .64)), c); rou = np.where(sl, .52, rou); ins = k == 3; dark = mix(np.broadcast_to(LINING*.62, (len(x), 3)), LINING*.95, .4+.4*n); c = np.where(ins[:, None], dark*np.clip(interp(y, [1.72, 1.80, 1.90], [.35, .55, 1.]), 0, 1)[:, None], c); return np.clip(c, 0, 1), rou, met
def old_bone(P, N, f, STAIN=A(.430, .325, .190), DEEP=A(.130, .095, .062)):
    """the open breast: one kind of bone all over, the colour of his skull. From the painting come only the light and shade within the breastbone, never its outlines; seams, cracks and brown undersides are worked out, for the painting is too coarse for them"""
    x, y, z = P.T; ax = np.abs(x); thin = lambda d, w: np.clip(1-np.abs(d)/w, 0, 1); jag = .0016*noise(P, 90, 61)+.0009*noise(P, 260, 62); mid = step(ax, .034, .029); let_in = ax-.0335-.0042*noise(P, 30, 67)-.6*jag
    c = bone(P, .20+.45*step(ax, .060, .110)+.30*step(-N[:, 1], .1, .8), 40, (60, 330, 330))*A(.735, .828, .985); m = f.mean(1); inner = step(ax, .0255, .0175)*step(y, 1.565, 1.580); c = c*(1+(np.clip(m/.62, .55, 1.18)-1)*inner)[:, None]
    old = step(noise(P, 17, 68)+.55*noise(P, 58, 69)+.55*np.exp(-(let_in/.010)**2)+.5*np.exp(-((y-1.6665-26*x*x)/.007)**2)*mid, .22, .95); c = mix(c, STAIN*A(.80, .82, .90), old*.72)                      # brown where it was damp longest: in the joints
    dark = .90*thin(y-1.6665-26*x*x+jag, .0021)*mid*step(y, 1.700, 1.692)                      # the seam under the handle of the breastbone
    dark = np.maximum(dark, .85*thin(let_in, .0017)*step(np.abs(N[:, 0]), .92, .75)*step(noise(P, 44, 70), -.42, -.12))      # where the ribs are let into it
    for q, s in ((1.632, .5), (1.604, .4)): dark = np.maximum(dark, s*thin(y-q-8*x*x+jag, .0013)*mid*step(ax, .004, .012))
    crack = np.clip(1-np.abs(noise(P, 21, 63))/.020, 0, 1)*step(noise(P, 13, 64), .06, .22); dark = np.maximum(dark, .80*crack); dark = np.maximum(dark, .45*np.clip(1-np.abs(noise(P, (26, 150, 150), 65))/.05, 0, 1)*step(noise(P, 40, 66), .05, .30)*(1-mid))          # and the grain along the ribs
    under = step(-N[:, 1], .05, .75); c = mix(c, STAIN*A(.48, .47, .50), under*.82); c = mix(c, DEEP*1.10, dark); c = c*(1+.13*step(N[:, 1], .20, .8)*(1-under))[:, None]; return c*(1-.50*step(ax, .064, .122)-.14*mid*step(ax, .016, .030))[:, None]
def dark(P, k):
    """behind his ribs, and black what closes the small collar under his neck"""
    return (k == 0)*np.maximum(.42*step(P[:, 1], 1.46, 1.54), step(P[:, 1], 1.636, 1.664))
def paint_chest(P, N, k, pics):
    x, y, z = P.T; f = pics.front(x, y); w = lit(N, .05, .30); c = np.broadcast_to(A(.055, .052, .055), (len(x), 3)).copy(); rou = np.full(len(x), .62); met = np.zeros(len(x)); m = f.mean(1); warm = f[:, 0]-f[:, 2]
    c = np.where((k == 0)[:, None], np.minimum(mix(c, f*(1-.62*step(warm, .05, .14))[:, None], w*.95), A(.20, .19, .19)), c)          # behind the bones it stays dark, even if a bit of painted bone lies there
    c = np.where((k == 0)[:, None], c*(1-dark(P, k))[:, None]+.007, c)
    b = k == 1; c[b] = old_bone(P[b], N[b], f[b]); g = leather(x, y, 91, A(.110, .100, .100), A(.230, .215, .210)); c = np.where((k == 2)[:, None], mix(g, f, w*.95), c); lea = leather(x, y, 92, LEATHER*.85, EDGE*.9); c = np.where((k == 3)[:, None], mix(lea, f, w*.95), c); st = mix(np.broadcast_to(A(.30, .30, .31), (len(x), 3)), A(.62, .61, .58), .5+.5*noise(P, 60, 93)); c = np.where((k == 4)[:, None], mix(st, np.maximum(f, .26), w*.9), c); c = np.where((k == 5)[:, None], mix(g*.8, f, w*.95), c); rou = np.select([(k == 0) & (y > 1.64), k == 1, k == 2, k == 3, k == 4, k == 5], [1., .62, .85, .55, .40, .5], .62); return np.clip(c, 0, 1), rou, np.where(k == 4, .85, 0.)
def paint_plates(P, N, k, pics, seat=[]):
    """the tooling of the picture, wound round the shoulder: from the lower edge in front over the top to the lower edge behind"""
    x, y, z = P.T; ax = np.abs(x); t = np.clip((ax-ARM0[0])/(ARM1[0]-ARM0[0]), -.4, 1.2); yc = ARM0[1]+(ARM1[1]-ARM0[1])*t; top = interp(ax, [.15, .215, .28, .35, .41, .45, .487], [1.80, 1.900, 1.886, 1.860, 1.822, 1.800, 1.772])-.010; a = np.arctan2(y-yc, np.abs(z+.058)); v = np.where(a > 0, yc+(top-yc)*np.clip(a/(np.pi/2), 0, 1)**.92, y); v = np.minimum(v, top); f = pics.front(x, v); c = np.clip(f, 0, 1); t = step(np.minimum(c[:, 1], c[:, 2])-c[:, 0], .03, .09)[:, None]; c = c*(1-t)+c.mean(1)[:, None]*A(1.03, 1., .95)*t; boss = k >= 3; seat = seat or Plates().seat          # steel, not teal: only his gauntlets are coloured
    for i, (o, n, tx, ty) in enumerate(seat): q = np.stack([ax, y, z], 1)-o; big = (1., .86)[i]; on = boss & ((z > -.06) == (i == 0)); c = np.where(on[:, None], pics.front(-(BOSS[0]+(q@tx)/big), BOSS[1]+(q@ty)/big), c)
    g = c.mean(1); c = c*np.where((k == 1), .92, .78)[:, None]; met = np.select([boss, k == 0, k == 2], [.70, .30, .35], .06)*step(g, .10, .35); rou = np.select([boss, k == 0, k == 2], [.40, .48, .45], .58); under = N[:, 1] < -.55; c = np.where(under[:, None], c*.45, c); return np.clip(c, 0, 1), rou, met
def old_iron(P, N, k, c, sp, ao):
    """the shoulder plates as they end up in the picture: plain hammered iron that has seen much weather, one dark groove inside the outline with a worn lower lip and a faint second one, rubbed rims, dark undersides. The bosses keep the colours they have"""
    x, y, z = P.T; ax = np.abs(x); m1, m2 = inside(ax, y, UPPER), inside(ax, y, UNDER); top = step(y, 1.842, 1.866)*step(ax, .285, .262)*(k <= 2); m = np.where((k == 1) & (top < .5), m2, m1); n1, n2, n3 = noise(P, 14, 3), noise(P, 60, 4), noise(P, 240, 5); v = np.stack([noise(P, 24, 201+i)+.6*noise(P, 58, 211+i) for i in range(3)], 1); s = (unit(N+.42*v)*unit(A(0, .82, .46))).sum(1)+.12*noise(P, 8, 71); wear = np.clip(.45+.9*n2+.5*n1, 0, 1)
    l = .128*(.64+.42*step(s, .10, .75)+.70*step(s, .82, 1.0)*(.55+.45*n1)-.20*step(s, .15, -.35))*(1+.12*n2+.09*n3); scr = np.clip(1-np.abs(noise(P, (26, 130, 130), 12))/.045, 0, 1)*np.clip(noise(P, 11, 13)*1.6-.35, 0, 1); o = np.clip(l*(1+.7*scr), .02, .55)[:, None]*A(1., .985, .975); o = mix(o, A(.150, .098, .062)*(1+.4*n2)[:, None], step(noise(P, 24, 9), .15, .65)*.50)
    g = lambda at, w: np.exp(-((m-at+.0012*n2)/w)**2); o = o*(1-.75*g(-.0205, .0016))[:, None]; o = mix(o, A(.42, .405, .38), g(-.0232, .0011)*np.clip(.5+.7*n2, 0, 1)*.85); o = o*(1-.50*g(-.0290, .0012))[:, None]; r = np.minimum(np.abs(m1+.0062), np.abs(m2+.0050)); rim = (k == 2)*(1-top); o = mix(o*np.where(k == 1, .82+.18*top, 1)[:, None], mix(A(.150, .140, .130)*(1+.2*n2)[:, None], A(.47, .45, .42), np.exp(-(r/.0026)**2)*wear), rim)
    o = o*np.where(N[:, 1] < -.55, .5, 1.)[:, None]*(.55+.45*np.clip(ao*1.15, 0, 1))[:, None]; a = np.clip(.15+.08*n2+.16*step(s, .78, .98)+.16*scr+.14*rim*wear, .06, .44); q = k <= 2; return np.where(q[:, None], np.clip(o, .010, .60), c), np.where(q, a, sp)
def calm_wool(c):
    """the light clouds of the painted wool made it look like denim: what is blue and light is taken back by half. Where the wool ran out into grey (down both front edges) it gets the slate blue of the cloth beside it; leather, brass and mud stay as they are"""
    g = c@A(.3, .59, .11); k = np.where((c[:, 2] >= c[:, 0]*.97) & (g > .17), (.17+.38*(g-.17))/np.maximum(g, .01), 1); c, g = c*k[:, None], g*k; return mix(c, g[:, None]*A(.970, 1.135, 1.430), .70*step(c[:, 2]-c[:, 0], -.045, -.005))
# ==== the high collar, open behind his skull, and the small dark one round the neck
from bones_cloth import Cloth, flat, lin
def ring(half):
    """points (x, y, z) from the front edge on his left to the middle behind, mirrored to the other side"""
    h = smooth(A(*half), 8); s = np.append(0, np.cumsum(np.linalg.norm(np.diff(h, axis=0), axis=1))); return lambda t: (lambda w, m: np.stack([interp(w*s[-1], s, h[:, i])*(m if i == 0 else 1) for i in range(3)], -1))(1-np.abs(2*t-1), np.where(t <= .5, 1, -1)[...])
def funnel(name, rim, base, cols, rows, bend, paint, thick, dense=.0):
    t = lin(0, 1, cols); t = t+.0*t; v = lin(0, 1, rows); R, B = ring(rim)(t), ring(base)(t); P = np.zeros((rows, cols, 3)); out = (R-B)*A(1, 0, 1)
    for i, q in enumerate(v): P[i] = R+(B-R)*q-out*bend*np.sin(np.pi*q)
    U = np.append(0, np.cumsum(np.linalg.norm(np.diff(P[0], axis=0), axis=1))); U = -(U-U[-1]/2); hgt = np.concatenate([np.zeros((1, cols)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)]); s = Cloth(name, P, np.broadcast_to(U, (rows, cols)).copy(), hgt, np.zeros((rows-1, cols-1), bool), paint, (np.unique(np.r_[0, np.arange(2, rows, 2), rows-1]), np.unique(np.r_[np.arange(0, cols, 2), cols-1])), ((0, rows-1), np.unique(np.r_[np.arange(0, cols, 4), cols-1])), thick); s.half = U[0]; s.flat = np.stack(np.broadcast_arrays(U[None], -hgt.mean(1)[:, None], 0.), -1).reshape(-1, 3); return s
def place(c, u, v): """where in space these places of a funnel lie"""; uu = -c.U[0]; q = np.stack([np.stack([interp(-u, uu, c.P[i, :, k]) for k in range(3)], 1) for i in range(len(c.P))], 0); hh = np.stack([interp(-u, uu, c.V[i]) for i in range(len(c.P))], 0); out = np.zeros((len(u), 3)); j = np.clip((hh[:-1] <= v).sum(0)-1, 0, len(c.P)-2); n = np.arange(len(u)); f = np.clip((v-hh[j, n])/np.maximum(hh[j+1, n]-hh[j, n], 1e-6), 0, 1)[:, None]; return q[j, n]*(1-f)+q[j+1, n]*f
def collar(pics):
    c = funnel('collar', [(.250, 1.942, .045), (.222, 1.966, .000), (.180, 1.992, -.065), (.120, 2.008, -.135), (.060, 2.012, -.180), (0, 2.013, -.195)], [(.099, 1.722, .112), (.116, 1.795, .062), (.134, 1.842, .000), (.134, 1.858, -.060), (.108, 1.866, -.118), (.058, 1.868, -.154), (0, 1.868, -.166)], 21, 6, .26, None, .010)
    def paint(u, v, inner=False):
        X = place(c, u, v); Q = flat(u, v, 0*u); n = .55*noise(Q, (7, 4, 1), 211)+.3*noise(Q, (24, 12, 1), 212); fine = noise(Q, (330, 120, 1), 213); k = mix(np.broadcast_to(pics.wool*.80, (len(u), 3)), pics.wool*1.40, .32+.5*n)*(1+.13*fine)[:, None]; e = np.minimum(v, (c.half-np.abs(u))*.92); rou, met = np.full(len(u), .86), np.zeros(len(u)); ax = np.abs(X[:, 0])
        if inner: f = pics.front(-ax, X[:, 1]); w = step(ax, .105, .125)*step(e, .020, .030)*step(X[:, 1], 1.76, 1.80); k = mix(k*.72, f, w*.9); k = k*interp(X[:, 1], [1.74, 1.86, 1.96], [.26, .50, .88])[:, None]
        else: k = mix(k, pics.back(X[:, 0]*.62, 1.885+(1-np.clip(v/.15, 0, 1))*.075), .75*step(np.abs(X[:, 2]+.10), .20, .02)*(X[:, 2] < .0)*step(e, .030, .040))
        b = step(e, .0150, .0138); k = mix(k, leather(u, v, 215, A(.130, .098, .084), A(.260, .195, .155)), b); k = mix(k, k*.36, step(np.abs(e-.0156), .0026, .0008)); k = mix(k, THREAD*.62, stitches(e, u+v, .0105, every=.0135, long=.0080, wide=.0014)*.75); k = mix(k, EDGE*.95, step(e, .0045, .0010)*(.35+.35*np.clip(fine, 0, 1))); t = c.half-np.abs(u); r = np.min([hyp(t-a, v-q) for a, q in ((.028, .027), (.058, .026), (.027, .056))], 0); k = mix(k, k*.35, step(r, .0098, .0062)); k = mix(k, BRASS*(1.00-.55*step(r, .001, .0058))[:, None], step(r, .0064, .0054)); m = r < .0058; return np.clip(k, 0, 1), np.where(m, .42, np.where(b > .5, .6, rou)), np.where(m, .8, met)
    c.paint = paint; return c
def stand():
    c = funnel('stand', [(.036, 1.760, .104), (.070, 1.806, .086), (.098, 1.868, .046), (.099, 1.892, .000), (.085, 1.902, -.062), (.048, 1.907, -.108), (0, 1.908, -.124)], [(.050, 1.742, .092), (.082, 1.752, .062), (.098, 1.766, .020), (.099, 1.776, -.040), (.084, 1.780, -.092), (.046, 1.782, -.128), (0, 1.782, -.140)], 15, 3, .06, None, .008)
    def paint(u, v, inner=False): k = leather(u, v, 221, A(.105, .098, .098), A(.250, .232, .222)); e = np.minimum(v, (c.half-np.abs(u))); k = mix(k, k*.4, step(np.abs(e-.011), .0022, .0008)); k = mix(k, A(.34, .32, .30), step(e, .0045, .001)*.6); return np.clip(k*(np.clip(1-v/.10, .18, 1)[:, None] if inner else .8), 0, 1), np.full(len(u), .6), np.zeros(len(u))
    c.paint = paint; return c
# ==== what the skirts are laid through: the outline of the picture, with a few deep folds
def skirts(rows=170, cols=720):
    y = lin(1.22, .20, rows); a = np.arange(cols)*2*np.pi/cols; Y, B = np.meshgrid(y, a, indexing='ij'); w = interp(-Y, [-1.22, -1.17, -1.1, -1., -.8, -.6, -.4, -.3, -.2], [.254, .262, .276, .2935, .331, .370, .408, .424, .436]); f = interp(-Y, [-1.22, -1.17, -1., -.8, -.6, -.4, -.2], [.136, .141, .156, .173, .191, .209, .225]); k = -interp(-Y, [-1.22, -1.17, -1., -.8, -.6, -.4, -.2], [-.191, -.198, -.222, -.250, -.278, -.305, -.330])
    c, b = (f-k)/2, (f+k)/2; sx, cz = np.sin(B), np.cos(B); n = 2.5-.35*np.clip((1.2-Y)/.8, 0, 1); r = 1/((np.abs(sx)/w)**n+(np.abs(cz)/b)**n)**(1/n); t = np.clip((1.12-Y)/.88, 0, 1); q = B+.10*np.sin(2*B+.6); wave = np.cos(q*11+.5*np.sin(3*B)); wave = np.sign(wave)*np.abs(wave)**.8; r = r*(1+0*t)+(.021+.007*np.sin(B*2+1))*t**.85*wave+.010*t*np.cos(5*B+1.1); P = np.stack([r*sx, Y, c+r*cz], -1); i = np.arange(rows*cols).reshape(rows, cols); j = np.roll(i, -1, 1); T = np.concatenate([np.stack([i[:-1], i[1:], j[:-1]], -1).reshape(-1, 3), np.stack([j[:-1], i[1:], j[1:]], -1).reshape(-1, 3)]); return P.reshape(-1, 3), T
def look_skirt(pics):
    def look(X, N):
        x, y, z = X.T; m = pics.rim(y); f, b = lit(N, .08, .40)*(1-step(np.abs(x), m-.062, m-.026)), step(-N[:, 2], .08, .40);          # at the outline of the painted front the wool of the back takes over
        c = pics.coat(np.abs(x), y)*f[:, None]+pics.back(x, y)*b[:, None]; w = f+b; a = np.abs(x); s = np.clip(1-w, 0, 1); t = np.clip(z+.27, 0, .40); k = step(t, .165, .195)[:, None]; g = np.sign(x); side_ = pics.back(g*np.minimum(.055+t, .24), y)*(1-k)+k*np.clip(pics.back(-g*np.maximum(.055+t-.165, .05), y)*(pics.half**g)[:, None], 0, 1); c = c+side_*s[:, None]
        j = np.nonzero(y > 1.02)[0]; t = step(y[j], 1.02, 1.14)[:, None]; c[j] = c[j]*(1-t)+t*paint_coat(X[j], N[j], np.zeros(len(j), int), pics)[0]; return np.clip(c, 0, 1), np.full(len(x), .95)          # at the waist the same wool as above, or one sees where the skirts begin
    return look
def meet(P, zc=-.03):
    """the upper rows of the skirts, laid on the coat: they come out from under it without a step"""
    X = P.reshape(-1, 3).copy(); j = np.nonzero(X[:, 1] > 1.08)[0]; y = X[j, 1]; a = np.arctan2(X[j, 0], X[j, 2]-zc); r0 = hyp(X[j, 0], X[j, 2]-zc); r = r0.copy(); q = lambda r: np.stack([r*np.sin(a), np.maximum(y, SEAM+.007), zc+r*np.cos(a)], 1)
    for _ in range(25): o = q(r); r = r-.8*np.clip(coat0(side(o))-folds(o, side(o)), -.03, .03)
    t = step(y, 1.085, 1.160); r = r0*(1-t)+t*(r+interp(y, [1.160, 1.178, 1.206], [.0045, .0020, -.0070])); X[j, 0], X[j, 2] = r*np.sin(a), zc+r*np.cos(a); return X.reshape(P.shape)
def build(cell=.0034, quick=False):
    """{name: points, triangles, kind of each point}"""
    if quick: cell *= 1.5
    pl = Plates(); out = {}; V, F = surface(lambda P: coat(P)[0], (-.665, SEAM-.01, -.27), (.665, 1.93, .175), cell); out['coat'] = (V, F, coat(V)[1]); V, F = surface(lambda P: chest(P)[0], (-.15, SEAM-.01, -.05), (.15, 1.81, .175), cell*.72); out['chest'] = (V, F, chest(V)[1]); V, F = surface(lambda P: pl.field(P)[0], (-.53, 1.64, -.28), (.53, 1.95, .175), cell*.85); out['plates'] = (V, F, pl.field(V)[1]); return out
PAINT = dict(coat=paint_coat, chest=paint_chest, plates=paint_plates)
if __name__ == '__main__':
    import sys, time; sys.path.insert(0, os.environ.get('SEE', '.')); from see2 import show; t = time.time(); pics = Pictures(); B = build(quick='QUICK' in os.environ); print({n: (len(q[0]), len(q[1])) for n, q in B.items()}, round(time.time()-t, 1), 's', 'wool', pics.wool.round(3), 'gain behind', pics.gain.round(2)); V, F, C, o = [], [], [], 0
    for n, (v, f, k) in B.items(): N = normals(v, f); c = PAINT[n](v, N, k, pics)[0]; V.append(v); F.append(f+o); C.append(c); o += len(v)
    V, F, C = np.concatenate(V), np.concatenate(F), np.concatenate(C); np.savez(sys.argv[1]+'.npz', V=V, F=F, C=C); kw = dict(C=A(0, 1.55, -.03), rad=.56); show(V, F, sys.argv[1], col=C, views=((0, 0), (.75, .15), (1.57, .05), (3.14, .05), (3.9, .25), (0, .9)), size=640, rows=2, ao=False, **kw); print(round(time.time()-t, 1), 's')
