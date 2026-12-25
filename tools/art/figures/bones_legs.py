"""The legs of the skeleton mage, made by calculation: solid worn boots with a strap round the ankle and a folded top, leather trousers tucked into them and torn over the bare bone of his knees.
They stand straight down, as his joints do at rest. Metres. python bones_legs.py picture.jpg shows them"""
import numpy as np
from bones_cloth import A, unit, step, noise, mix, leather, stitches, interp, MUD, EDGE
from bones_shapes import melt, carve, blob, rod, line, slab, surface, normals, bone
HIPX, OUT = .125, .13          # toes turned out a little
hyp = np.hypot; middle = lambda y: interp(y, [.0, .106, .30, .45, .662, 1.187], [-.094, -.092, -.068, -.055, -.040, -.064])
LEATHER_, GLOW_ = A(.150, .105, .090), A(.300, .215, .165); BOOT, BOOTG = A(.140, .108, .083), A(.300, .238, .182); SHAFT_, SHAFTG = A(.125, .108, .100), A(.310, .265, .225)
def local(P):
    """one leg for both: side (outwards is +), height, ahead; and the same turned with the foot, from the ankle"""
    s = np.abs(P[:, 0])-HIPX; y = P[:, 1]; z = P[:, 2]; c, n = np.cos(OUT), np.sin(OUT); q = z+.094; return s, y, z, s*c-q*n, s*n+q*c
def creases(s, y, z, P):
    a = np.arctan2(s, z-middle(y)); n = noise(P, (9, 7, 9), 301); r = .75*np.sin(y*2*np.pi/.066+2.1*np.sin(a+.8)+3.4*n)+.45*np.sin(y*2*np.pi/.105-1.7*np.sin(a-.6)+2.8*noise(P, (6, 11, 6), 302)); near = np.exp(-((y-.655)/.10)**2)+.9*np.exp(-((y-.50)/.05)**2)+.25; return a, r*near
def field(P):
    """distance, kind: 0 trousers, 1 boot, 2 shaft, 3 bone, 4 dark hole, 5 sole, 6 steel, 7 strap, 8 toe cap"""
    s, y, z, u, w = local(P); X = np.abs(P[:, 0]); c = middle(y); a, cr = creases(s, y, z, P)
    r = interp(y, [.40, .47, .52, .60, .662, .74, .90, 1.05, 1.16], [.060, .064, .073, .070, .071, .077, .089, .096, .100]); leg = np.maximum((hyp(s/r, (z-c)/(r*1.07))-1)*r+.0-.0046*cr, np.maximum(y-1.150, .42-y)); hip = blob(np.stack([X, y, z], 1), (0, 1.115, -.055), (.192, .110, .112)); d = np.maximum(melt(leg, hip, .035), y-1.150)
    tear = (np.abs(y-.664-.05*a*a)-.027*(1-(a/.92)**2))*.9; front = np.maximum(np.maximum(tear, c-z), .046-(z-c)); d = carve(d, front, .004); hole = front < .0045
    cap = melt(blob(np.stack([s, y, z], 1), (.001, .661, float(middle(.661))+.048), (.036, .034, .025)), rod(np.stack([s, y, z], 1), (0, .74, -.035), (0, .60, -.043), .038, .034), .012)+.0009*noise(P, 80, 303); k = np.where(hole, 4, 0); k = np.where(cap < d, 3, k); d = np.minimum(d, cap)
    # the boot: a foot of soft shapes on a hard sole
    Q = np.stack([u, y, w], 1); up = melt(rod(Q, (0, .115, .004), (0, .058, -.026), .0500, .0440), line(Q, [(0, .128, .008, .0515), (0, .082, .100, .0490), (-.003, .054, .185, .0480)], (.80, 1, 1)), .028); up = melt(up, blob(Q, (-.004, .046, .205), (.0635, .0500, .0760)), .020); up = up-.0016*np.sin(w*2*np.pi/.034+1.5*u/.05+2*noise(P, 14, 304))*step(np.abs(w-.110), .045, .015)*step(y, .05, .08)
    seam = w-(.098-.55*(y-.075)+.35*np.abs(u)); toe = w-(.178-.9*np.maximum(y-.06, -.05)*.35+2.2*u*u/.06*.5); up = up-.0022*step(toe, -.0015, .0015)-.0030*step(np.abs(seam), .0042, .0018)
    d2 = line(np.stack([u, 0*u, w], 1), [(0, 0, -.031, .0440), (0, 0, .070, .0450), (-.004, 0, .165, .0640), (-.005, 0, .218, .0560)]); low = interp(w, [.006, .013, .062, .100], [0, .021, .012, 0])+.010*step(w, .20, .285); top = interp(w, [-.08, .05, .11, .285], [.040, .035, .028, .034]); sole = np.maximum(np.maximum(d2-.0055, y-top), low-y)-.0015; heel = np.maximum(np.maximum(d2-.0035, y-.030), np.maximum(w-.012, .0016-y))-.0015; sole = np.minimum(sole, heel); up = np.maximum(up, .018-y)
    rs = interp(y, [.08, .13, .19, .30, .385, .47], [.0480, .0520, .0560, .0665, .0745, .0765]); wr = np.sin(y*2*np.pi/.040+1.2*np.sin(a+2)+2.4*noise(P, (12, 9, 12), 305))*np.exp(-((y-.205)/.055)**2); sh = (hyp(s/rs, (z-c)/(rs*1.08))-1)*rs-.0030*wr; edge = .146+.024*np.cos(a)-.016*np.cos(2*a+.5); shaft = np.maximum(sh-.0035, np.maximum(edge-y, y-.462)); neck = np.maximum(sh+.003, np.maximum(.10-y, y-.40)); up = melt(up, neck, .020)
    lip = .388+.012*np.sin(2*a+.6)+.006*np.sin(5*a); fold = np.maximum(np.abs(sh-.0075)-.0070, np.maximum(lip-y, y-.466))-.0015; shaft = np.minimum(shaft, fold)
    b = y-(.128+.30*(w-.02)*step(w, .0, .03)); band = np.maximum(np.maximum(np.minimum(sh, up)-.0072, np.abs(b)-.0115), np.maximum(-.02-np.minimum(sh, up), -9.))-.0008; o = A(.0575, .126, .022); q = Q-o; fr = np.maximum(np.maximum(np.abs(q[:, 1])-.0185, np.abs(q[:, 2])-.0150), .0-np.maximum(np.abs(q[:, 1])-.0125, np.abs(q[:, 2])-.0090)); steel = np.maximum(fr*.8, np.abs(np.minimum(sh, up)-.0085)-.0045)-.0008
    for m, i in ((up, 1), (shaft, 2), (sole, 5), (band, 7), (steel, 6)): k = np.where(m < d, i, k); d = np.minimum(d, m)
    k = np.where((k == 1) & (toe > 0), 8, k); return d*.9, k
def build(cell=.0032): V, F = surface(lambda P: field(P)[0], (-.33, -.004, -.21), (.33, 1.16, .24), cell); return V, F, field(V)[1]
def paint(P, N, k, pics=None):
    s, y, z, u, w = local(P); a, cr = creases(s, y, z, P); g = noise(P, 60, 311); fine = noise(P, 240, 312); big = noise(P, 11, 313); t = a*.075
    c = leather(t, y, 314, LEATHER_, GLOW_); c = mix(c, GLOW_*1.15, np.clip(cr, 0, 1)*.34); c = mix(c, LEATHER_*.45, np.clip(-cr, 0, 1)*.55); rou = np.full(len(y), .60); met = np.zeros(len(y)); side_ = np.abs(np.abs(a)-1.62)*.075; c = mix(c, c*.4, step(side_, .0030, .0010)); c = mix(c, A(.36, .25, .16), stitches(side_, y, .0060, every=.0125, long=.0075, wide=.0013)*.6)
    rim = np.abs((np.abs(y-.664-.05*a*a)-.027*(1-(a/.92)**2))); c = mix(c, GLOW_*1.6, step(rim, .0060, .0020)*(k == 0)*(np.abs(a) < 1.)*.6)
    b = leather(u, w, 315, BOOT, BOOTG); b = mix(b, BOOT*.45, np.clip(-big, 0, 1)*.6); seam = np.abs(w-(.098-.55*(y-.075)+.35*np.abs(u))); b = mix(b, BOOTG*1.15, step(seam, .0040, .0010)*.5); b = mix(b, BOOT*.35, step(np.abs(seam-.0058), .0022, .0006)*.8); toe = k == 8; sc = step(noise(P, (34, 34, 60), 316), .05, .45)*toe; b = mix(b, A(.40, .32, .24), sc*.50); b = mix(b, A(.10, .075, .06), step(noise(P, 48, 317), .35, .6)*toe*.7)
    q = leather(t, y, 318, SHAFT_, SHAFTG); edge = .146+.024*np.cos(a)-.016*np.cos(2*a+.5); lip = .388+.012*np.sin(2*a+.6)+.006*np.sin(5*a); e = np.where(y > .375, y-lip, y-edge); q = mix(q, SHAFTG*1.25, step(np.abs(e-.002), .0050, .0010)*.55); q = mix(q, A(.36, .29, .21), stitches(e, t, .0095, every=.0125, long=.0075, wide=.0013)*.75)
    so = mix(np.broadcast_to(A(.115, .095, .078), (len(y), 3)), A(.26, .215, .165), .35+.4*g); top = interp(w, [-.08, .05, .11, .285], [.040, .035, .028, .034]); so = mix(so, A(.44, .36, .26), stitches(top-y, u-w, .0035, every=.0105, long=.0065, wide=.0014)*(N[:, 1] < .7)*.8); so = mix(so, so*.45, step(np.abs(top-y-.012), .0025, .0006)*(w > .05)); st = leather(t, y, 319, A(.105, .085, .078), A(.27, .21, .17)); me = mix(np.broadcast_to(A(.19, .18, .17), (len(y), 3)), A(.42, .39, .34), .5+.5*g); kn = bone(P, step(np.abs(a), .10, .60)*.6+.28, 330)*A(.74, .73, .65)
    c = np.select([(k == i)[:, None] for i in (0, 1, 8, 2, 3, 4, 5, 6, 7)], [c, b, b, q, kn, np.broadcast_to(A(.030, .022, .020), c.shape), so, me, st], c); rou = np.select([k == 1, k == 8, k == 2, k == 3, k == 4, k == 5, k == 6, k == 7], [.52, .55, .58, .62, .95, .82, .42, .52], .60); met = np.where(k == 6, .85, 0.)
    dirt = step(y+.045*noise(P, (16, 9, 16), 320)+.02*noise(P, 60, 321), .095, -.01)*(k != 3); c = mix(c, MUD*.9*(1+.2*fine)[:, None], dirt*.58); return np.clip(c, 0, 1), np.where(dirt > .5, .92, rou), met*(1-.5*dirt)
def share(P, foot_z=-.094, ball_z=.075):
    """how much of each place goes with: pelvis, thigh, calf, foot, toes. The side is the sign of x"""
    y, z = P[:, 1], P[:, 2]; mid = .11*step(np.abs(P[:, 0]), .10, .03); up = step(y, 1.02-mid, 1.13-mid); kn = step(y, .725, .595); sh = step(y-.45*np.maximum(0, z-foot_z-.045), .135, .088); to = step(z, ball_z-.035, ball_z+.030)*sh; return np.stack([up, (1-up)*(1-kn), (1-up)*kn*(1-sh), (1-up)*kn*(sh-to), (1-up)*kn*to], 1)
if __name__ == '__main__':
    import sys, os, time; sys.path.insert(0, os.environ.get('SEE', '.')); from see2 import show; t = time.time(); V, F, k = build(.0045 if 'QUICK' in os.environ else .0032); print(len(V), len(F), round(time.time()-t, 1), 's'); N = normals(V, F); show(V, F, sys.argv[1], col=paint(V, N, k)[0], views=((0, .1), (.8, .15), (1.57, .05), (3.14, .1), (.6, .35), (.6, .35)), size=640, rows=2, ao=False); print(round(time.time()-t, 1), 's')
