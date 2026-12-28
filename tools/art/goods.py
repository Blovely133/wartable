"""goods: the 24 things of the shop as small models that turn before the page. A raw sculpt goes in (a million triangles, one paint of 4096), a light thing comes out: 6,000 to 10,000 triangles, a paint, a relief and a gleam.
The shape is the raw one, thinned out. Its paint, its fine relief (the way the surface looks, in the thing's OWN space: no tangents, no seams) and the shadow in its hollows are carried over by rays, for every point of the new picture.
Its colours come from its picture in the shop, laid over the thing with the same camera. What gives light is painted by rule. How the islands get into the picture: unfold.py.

    python goods.py make 9 23         all of it for these things: carry, match, paint, look
    python goods.py carry 9 23        the heavy half: thin out, unfold, ask the raw sculpt. 25 to 90 s and 1.3 GB a thing; what it found stays in the folder for trials
    python goods.py match 9 23        find the colours of the picture in the shop again (kept in goods_tint.json), then paint and look. 5 to 15 s and 0.5 GB
    python goods.py paint 9 23        the light half: colours, shine, light, files, then look. For every change of the table below that has nothing to do with the shape
    python goods.py look 9 23         pictures to judge by: beside its picture in the shop and beside the raw sculpt, near, from all sides, bare
    python goods.py raw 9 23          the raw sculpt from the same sides, for look. Again only when view or lean has changed
    python goods.py sheet             all 24 on one sheet, and all 24 beside their pictures
    python goods.py pack              the files of all of them into assets/goods, goods.json last
    instead of numbers: all

Python needs numpy, scipy, cv2, PIL, embreex, xatlas, fast_simplification. WARTABLE_ART: where gen/it00 to it23/body.glb lie. WARTABLE_TMP: for trials. WARTABLE_ICONS: the pictures of the shop (out/00.png ...) and their cameras (shots/00.npz ...); without it match is left out and the colours found last time are taken.
"""
import os, sys, json, struct, time, gzip, numpy as np, cv2
ART = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); sys.path.insert(0, ART)
import paths as P_
F = np.float32; PX, SS = 1024, 3                                                     # points of the picture, and how many small ones a side of each is asked with
GEN, TRY, ICONS, SITE = P_.DATA+'/gen', P_.TMP+'/goods', os.environ.get('WARTABLE_ICONS', ''), P_.SITE+'/assets/goods'; os.makedirs(TRY, exist_ok=True)
T0 = time.time(); say = lambda *a: print(f'{time.time()-T0:6.1f} s', *a, flush=True)
nz = lambda v: v/(np.linalg.norm(v, axis=-1, keepdims=True)+1e-12); ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
# ---------------------------------------------------------------- colours: OKLab, L 0 to 1
M1 = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]], F); M2 = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]], F); I1, I2 = np.linalg.inv(M1).astype(F), np.linalg.inv(M2).astype(F)
lin = lambda v: np.where(v <= .04045, v/12.92, ((np.maximum(v, 0)+.055)/1.055)**2.4).astype(F); gam = lambda v: np.where(v <= .0031308, v*12.92, 1.055*np.maximum(v, 1e-9)**(1/2.4)-.055).astype(F)
lab = lambda c: (np.cbrt(np.maximum(c, 0)@M1.T)@M2.T).astype(F); rgb = lambda l: ((l@I2.T)**3@I1.T).astype(F)          # from and to linear light
def lch(L, C, h): return np.array([L, C*np.cos(np.radians(h)), C*np.sin(np.radians(h))], F)
hue, chroma = lambda A: np.degrees(np.arctan2(A[..., 2], A[..., 1])) % 360, lambda A: np.hypot(A[..., 1], A[..., 2])
near = lambda h, m, w: 1-ss(w*.6, w, np.abs((h-m+180) % 360-180))                    # 1 where the hue is within w degrees of m
def hsv(c): v = c.max(-1); d = v-c.min(-1)+1e-6; r, g, b = c[..., 0], c[..., 1], c[..., 2]; h = np.where(v == r, (g-b)/d % 6, np.where(v == g, (b-r)/d+2, (r-g)/d+4))*60; return h, d/(v+1e-6), v
mix = lambda a, b, k: a*(1-k[..., None])+np.asarray(b, F)*k[..., None]

# ================================================================================ what every single thing needs
# view: yaw, pitch, roll of its picture in the shop: how far round it one has walked, from how high up one looks, how the picture is tilted. tris: triangles
# stand: a long thing is set upright and turns about its own length. lean: how far it then leans towards the eye, if not as far as in its picture (what leans much is held small by the depth of the stage)
# warp(P): moves the points of the raw sculpt. grow(P, N, I): changes the shape of a part for good (what hangs on the chain, the ice of the tooth). The thing does not fit its picture any more after that, so match leaves it alone and the colours found before stay: put it in last. twin(P): the same body once more. cut(m): triangles thrown away, by their middles. more: points, triangles that are added, more_paint: their colours
# swell=(x, z, y0, y1, y2, y3, f): between the heights y1 and y2 the thing is f times as thick about the upright line x, z while it is thinned out, so that part gets more triangles (or fewer), and then as before
#   the colours, in this order:
# smooth(q): where the generator has scribbled something into a side its picture does not show: paint, relief and shadow become even there
# even, clean: how strongly the light painted into the raw sculpt and its specks are taken out (else .6 and .85)
# tone(A, at): repaint, A in OKLab, at: the place on the raw sculpt
# parts(A, at, two): 0, 1, 2 ... : parts of a thing whose colours are compared with its picture on their own. two: this is the second body. like: how far the colours go towards the picture, lightness and colour, one pair for all parts or a pair for each
# over(q): a last hand on the colours. wear=(how much, colour, lo, hi, where(q)): pale worn edges, from which sharpness on
#   what the light of the page does with it:
# bend(q): a relief of our own on top of the raw one: which way, and how far, each place leans (dents, scars, warts and belly below make some). A quite flat piece of polished metal would mirror the lamp all at once, a white flash at every turn; with a slight belly a streak runs over it
# metal(A, at), gloss(A, at): where it mirrors and where it only gleams, 0 to 1. calm: how much of the finest unrest is taken out of the relief (else .3), or it glitters while it turns
# light(q): what gives light of its own, see below. glow: the colour of the light it throws, thrown: how strongly on its own surroundings, lamps: from where, if not from what gives light
hoop = lambda A: ss(.075, .115, chroma(A))*near(hue(A), 45, 34)
def rusty(A, at): B = A.copy(); B[..., 1:] *= 1+1.2*ss(.03, .07, chroma(A))[..., None]; return B
def redder(A, at): k = hoop(A)[..., None]; B = A.copy(); B[..., 1] = A[..., 1]*.6+.080; B[..., 2] = A[..., 2]*.5+.030; G = A.copy(); G[..., 1] *= .55; G[..., 2] = G[..., 2]*1.25+.025; G[..., 0] += .07; return B*(1-k)+G*k
def stone9(A, at): k = (ss(.055, .085, chroma(A))*near(hue(A), 85, 40))[..., None]; B = A.copy(); B[..., 0] *= .84; B[..., 1] = B[..., 1]*.55+.006; B[..., 2] = B[..., 2]*.6+.004; G = A.copy(); G[..., 0] += .12; G[..., 1:] *= 1.15; return B*(1-k)+G*k
def slate(A, at): B = A.copy(); B[..., 1:] *= .30; B[..., 2] -= .026; return B
def ivory(A, at): C = chroma(A); warm = ss(.035, .075, C)*near(hue(A), 85, 45); pale = (1-ss(.02, .045, C))*ss(.62, .80, A[..., 0])*(at[..., 1] > -.085); far = ss(.02, .07, at[..., 0]); ice = pale*far; bone = pale*(1-far); B = A.copy(); B[..., 1:] *= (1-.52*warm)[..., None]; B[..., 0] += .05*warm-.10*bone; B[..., 1] += .008*warm-.022*ice+.006*bone; B[..., 2] -= .055*ice-.038*bone; return B
def purple(A, at): k = (near(hue(A), 345, 60)*ss(.008, .022, chroma(A)))[..., None]; B = A.copy(); B[..., 0] -= .08; B[..., 1] = B[..., 1]*.80+.008; B[..., 2] = B[..., 2]*.6-.036; return A*(1-k)+B*k
def shell(q):          # dark round the foot of every spike, light and dark patches, and where the raw sculpt is bald, small warts and pores
    k = near(hue(q.R), 345, 60)*ss(.008, .022, chroma(q.R)); o = q.soft(q.open, 9); bald = (q.soft(q.edge(), 14) < .045) & (o > .955) & (k > .5); h, u, lean = warts(q, bald, 420, .008, .019, 5); p, v, dip = warts(q, bald & (u > 1.6), 520, .004, .008, 6, -.45); q.lean = lean+dip; c = clouds(q.at, .26, 2); B = q.A.copy()
    B[:, 0] += .034*c+.014*clouds(q.at, .06, 7)-.13*ss(.97, .80, q.soft(q.open, 4))+.060*h-.050*np.exp(-((u-1.15)/.30)**2)-.11*ss(0, .6, p); B[:, 1] += .005*c; B[:, 2] += .008*c; return mix(q.A, B, k)
def mended(A, at):         # the generator has laid a band of other, darker stone round the left shell: lifted to what lies above and below it, only its cracks stay
    x, y, z = np.moveaxis(at, -1, 0); w = np.degrees(np.arctan2(x, z)); up = np.interp(w, (-115, -105, -96, -90, -85, -72, -60, -42, -24, -15), (.004, .003, -.025, -.026, -.010, .004, .024, .033, .032, .025)); lo = np.interp(w, (-112, -106, -94, -83, -68, -56, -40, -26, -20), (-.123, -.142, -.132, -.133, -.122, -.127, -.115, -.106, -.094)); t = np.clip((y-lo)/(up-lo), 0, 1); k = ss(-100, -40, w)
    m = ss(-.004, .002, y-lo)*ss(.004, -.002, y-up)*ss(-122, -108, w)*ss(-12, -15, w)*ss(.295, .31, np.hypot(x, z)); return (A+(m*np.stack([(.025+.035*k)*(1-t)+(.07+.045*k)*t, 0*t, .003+.009*k], 0)).T).astype(F)
def wick(at): return ((np.hypot(at[..., 0], at[..., 2]+.013) < .021) & (at[..., 1] > .188)).astype(F)
def tallow(A, at):          # old wax: cream at the top, honey on the sides, brown towards the dish
    m = ss(.25, .232, np.hypot(at[..., 0]-.01, at[..., 2]+.01))*np.maximum(ss(-.195, -.17, at[..., 1]), ss(-.24, -.22, at[..., 1])*ss(.045, .062, chroma(A)))*(1-wick(at)); h = ss(-.18, .24, at[..., 1]); C, w = .100-.040*h, np.radians(57+17*h); L = .42+.33*h+(A[..., 0]-.39-.30*h)*.62; return mix(A, np.stack([L, C*np.cos(w), C*np.sin(w)], -1), m)
def clouds(at, size, seed, n=14):          # soft unrest, no two places alike, about -1 to 1, its spots about this large
    g = np.random.default_rng(seed); k = nz(g.normal(size=(n, 3)))*(3.4/size*g.uniform(.6, 1.4, n))[:, None]; return (np.cos(at@k.T+g.uniform(0, 6.28, n)).sum(1)/np.sqrt(n/2)).astype(F)
def warts(q, m, n, lo, hi, seed, up=.35):          # small warts on the places m: how high each place stands on one (0 to 1), how far it is from its middle (1: at its foot), which way it leans
    from scipy.spatial import cKDTree
    g = np.random.default_rng(seed); c = g.permutation(np.flatnonzero(m))[:n*6]; t = cKDTree(q.at[c]); gone = np.zeros(len(c), bool)
    for a in range(len(c)):
        if not gone[a]: b = np.array(t.query_ball_point(q.at[c[a]], 2.6*hi)); gone[b[b > a]] = True
    c = c[~gone][:n]; r = g.uniform(lo, hi, len(c)).astype(F); d, i = cKDTree(q.at[c]).query(q.at); u = (d/r[i]).astype(F); v = q.at-q.at[c[i]]; v = v-(v*q.n).sum(1, keepdims=True)*q.n; h = np.clip(1-u*u, 0, 1); return h*h, u, nz(v)*(4*u*h*up)[:, None]
# light(q): what gives light of its own, 0 to 1 (in between: lit from within), and the colour it shows there (OKLab), or None (or nan): the paint itself, only lit. q: raw paint c (0 to 1), R and A (OKLab, before and after the repaint), at, n, open; q.deep(m, r): how far a place lies inside of the places m, 1 from r on
ramp = lambda x, *K: np.stack([np.interp(x, [k[0] for k in K], v) for v in zip(*[k[1] for k in K])], -1).astype(F)
def fern(q): h, s, v = hsv(q.c); m = near(h, 95, 42)*ss(.42, .68, s)*ss(.16, .45, v); return m*.62, ramp(q.R[:, 0], (.25, lch(.34, .11, 136)), (.45, lch(.55, .16, 135)), (.65, lch(.76, .20, 134)), (.85, lch(.90, .19, 130)))
def furrows(q): m = q.soft(ss(.66, .30, q.open)*ss(.36, .22, q.at[:, 1]), 2); return m*.26, np.where((m > .02)[:, None], ramp(m, (0, lch(.36, .13, 26)), (1, lch(.47, .175, 28))), np.nan).astype(F)
def ink(q): h, s, v = hsv(q.c); return near(h, 230, 26)*ss(.45, .7, s)*(.16+.22*ss(.4, .9, q.n[:, 1])), None
def drop(q):          # the glass on the grip of the knife: where it is, how far down on it (-1 to 1), its colours: light gathers at its bottom
    h, s, v = hsv(q.c); red = near(h, 2, 22)*ss(.55, .85, s)*ss(.08, .25, v)*(q.at[:, 1] > .27); g = q.at[red > .5]; c = (np.percentile(g, 1, 0)+np.percentile(g, 99, 0))/2; r = np.percentile(np.linalg.norm(g-c, axis=1), 80); y = (c[1]-q.at[:, 1])/r; d = np.linalg.norm(q.at-c, axis=1)/r
    return np.maximum(ss(1.045, 1.015, d), ss(1.12, 1.03, d)*ss(.3, .6, q.soft(red, 1.5))), y, ramp(y, (-1, lch(.18, .08, 20)), (0, lch(.27, .115, 22)), (.4, lch(.45, .180, 26)), (.75, lch(.62, .215, 30)), (1, lch(.70, .19, 38)))
def blood(q): ball, y, E = drop(q); q.glass = np.maximum(ball*.72, q.wet*.22); return np.maximum(ball*(.10+.45*ss(-.1, .8, y)), q.wet*.16), np.where((ball > .01)[:, None], E, np.nan).astype(F)
def wet(q):          # cool pale steel, in the groove of the knife dark wet red, and the glass clean of all painted lights
    g = (np.abs(q.at[:, 2]) < .0172)*ss(.10, .06, q.at[:, 1])*ss(-.17, -.05, q.at[:, 1])*ss(.0, -.010, q.at[:, 0]+.10*q.at[:, 1])*ss(-.10, -.085, q.at[:, 0]); q.wet = q.soft(g, 1.); k = q.metal = 1-ss(.06, .10, chroma(q.R)); A = q.A.copy(); L = q.soft(A[:, 0], 9); A[:, 0] += k*((L-A[:, 0])*.55-.035+.05*ss(.12, .08, q.at[:, 1])); A[:, 1:] *= (1-.62*k)[:, None]; A[:, 2] -= .013*k
    ball, _, E = drop(q); return mix(mix(A, np.stack([q.soft(q.A[:, 0], 2)*.30+.22, 0*g+.200, 0*g+.100], 1), q.wet), E, ball)
def steel(q):          # a flat blade mirrors one patch of the window only: soft slanted bands of light run across it, the crumbs of the raw paint are polished off (its red and blue specks too, a little brown rust stays at the guard), and the ground edges shine less, or they are one white line
    y, x = q.pos[:, 1], q.pos[:, 0]; k = ss(.045, .075, chroma(q.R)); m = ss(-.10, -.06, y); L = q.soft(q.A[:, 0], 7); t = y+.55*x*np.sign(q.n[:, 2]+1e-6); g = .13*np.exp(-((t-.05)/.06)**2)+.12*np.exp(-((t-.23)/.028)**2)-.05*np.exp(-((t-.14)/.05)**2)-.04*np.exp(-((t-.36)/.06)**2); S = q.soft(q.A[:, 0], 40); B = q.A.copy(); B[:, 0] = S+(L-S)*.45+(q.A[:, 0]-L)*.45+g-.055; B[:, 1:] *= (.55-k*(.33+.17*ss(-.07, .03, y)))[:, None]; B[:, 2] -= .013; q.wet, q.glass = .6*m*ss(.96, .84, np.abs(q.n[:, 2])), 0*m; o = mix(mix(q.A, q.A*np.array((.92, 1.22, .92), F)+np.array((0, .008, 0), F), k*ss(38, 56, hue(q.R))*(y < -.2)), B, m); o[:, 1:] *= (1-.78*k*ss(-.245, -.235, y)*(1-m))[:, None]; return o
def charred(q):          # the edge that was in the fire: black and cold, ash on its crests
    k = ss(.29, .35, q.at[:, 0])*ss(.15, .55, q.n[:, 0])*(1-ss(.52, .62, q.R[:, 0])); A = mix(q.A, np.stack([.215+(q.A[:, 0]-.36)*.75, 0*k+.002, 0*k-.016], 1), k*.88)
    x, _, z = q.at.T; p = pages(q)*ss(.36, .24, x); A[:, 0] += p*(.030*np.sin(z*230+2*np.sin(z*61))+.022*np.sin(z*410+1.3)-.02)          # and the lines of its pages
    t = x+.022*np.sin(z*47+3*np.sin(x*31))+.012*np.sin(z*113+x*90); p = pages(q); A = mix(A, np.stack([A[:, 0]*.66, 0*t+.030, 0*t+.052], 1), p*ss(.10, .26, t)*.8); A = mix(A, np.stack([A[:, 0]*.30+.13, 0*t+.004, 0*t-.012], 1), p*ss(.20, .33, t)*.9)          # the fire has crept over them: toasted, then black
    # and over the back of the book, which the raw paint has left one plain brown: it gets the spots of the front, upside down, and what has burnt there
    from scipy.spatial import cKDTree
    b = back(q); f = np.flatnonzero((q.n[:, 2] > .8) & (x < .13) & (x > -.29))[::7]; i = cKDTree(q.at[f][:, :2]).query(np.stack([-.27+(x+.33)*.55, -q.at[:, 1]*.96], 1)[b > 0], 6)[1]; S = A.copy(); S[b > 0] = A[f[i]].mean(1); A = mix(A, S-np.array((.035, -.004, 0), F), b*.85); s = scorch(q)
    A = mix(A, np.stack([A[:, 0]*.62, 0*x+.028, 0*x+.044], 1), b*ss(-.085, -.01, s)*.85); return mix(A, np.stack([.200+.035*clouds(q.at, .03, 8)+.13*ss(.5, 1.6, clouds(q.at, .014, 13))*ss(.12, .02, s), 0*x+.004, 0*x-.010], 1), b*ss(-.018, .012, s)*.94)
def back(q): return ss(-.55, -.8, q.n[:, 2])*(q.at[:, 2] < -.125)*(q.at[:, 0] > -.31)
def scorch(q):          # how far a place on the back lies behind the line up to which the fire has come: two tongues, a ragged edge
    x, y = q.at[:, 0], q.at[:, 1]; return x-.375+.045+.185*np.exp(-((y+.13)/.105)**2)+.135*np.exp(-((y-.27)/.085)**2)+.05*np.exp(-((y+.42)/.07)**2)+.020*clouds(q.at, .09, 6)+.009*clouds(q.at, .03, 7)
def pages(q): return ss(.435, .455, q.at[:, 1])*ss(.35, .7, q.n[:, 1])*ss(-.37, -.35, q.at[:, 0])
def curls(q): return ss(-.02, -.08, q.at[:, 2])*ss(-.21, -.16, q.at[:, 1])*ss(.13, .05, q.at[:, 1])*(np.hypot(q.at[:, 0]-.01, q.at[:, 2]+.01) < .25)
def amber(q):          # honey right through: the grey and mauve places of the raw paint turn to orange as well
    x, y, z = q.at.T; top = np.interp(x, (-.12, -.05, .03), (-.225, -.255, -.275)); edge = ss(top, top+.012, y)*ss(.052, .045, np.abs(z)); k = np.maximum(ss(.02, .05, chroma(q.R))*ss(-.285, -.255, y), edge); pale = edge*ss(.05, .02, chroma(q.R)); q.A = q.A.copy(); q.A[:, 0] += (np.clip(q.A[:, 0], .43, .74)-q.A[:, 0])*pale; h = np.radians(hue(q.A)+((68-hue(q.A)+180) % 360-180)*(.75+.23*pale)); C = np.maximum(chroma(q.A)*1.2, .115); own = bead(q); q.ring = np.where(own > .05, 0, q.halo(own > .5, .068)**1.6); return mix(mix(q.A, np.stack([q.A[:, 0]*.97+.02, C*np.cos(h), C*np.sin(h)], 1), k), lch(.68, .120, 165), q.ring*.66)
def copper(q):          # the pale freckles of the raw paint become one soft sheen, a painted hole is closed; dark between the plates, their edges are bright
    k = q.soft(ss(.016, .034, chroma(q.R))*near(hue(q.R), 45, 34)*(q.at[:, 2] > -.05)*(q.at[:, 1] < .08), 3); k = np.maximum(ss(.25, .60, k), ss(.42, .60, q.soft(k, 11))); S = q.soft(q.A, 14); B = S+(q.A-S)*.28; B[:, 0] = .385+(B[:, 0]-.46)*.7-.20*ss(.85, .40, q.open)
    h = np.radians(hue(B)+((43-hue(B)+180) % 360-180)*.8); C = .100+(chroma(B)-.09)*.4; q.glass = k*.46; q.metal = k; return mix(q.A, np.stack([B[:, 0], C*np.cos(h), C*np.sin(h)], 1), k)
def rock(q):
    k = (1-ss(.045, .075, chroma(q.R)))*(1-near(hue(q.R), 115, 45)*ss(.025, .045, chroma(q.R))); a, b = np.percentile(q.A[k > .5], 60, 0)[1:]; B = q.A.copy(); B[:, 1] = np.where(B[:, 1] < a, a+(B[:, 1]-a)*.35, B[:, 1]); B[:, 2] = np.where(B[:, 2] < b, b+(B[:, 2]-b)*.35, B[:, 2]); A = mix(q.A, B, k)          # the blue stains of the generator's sky go, the moss stays. And it grows behind as well, out of the cracks and where rain lies longest
    y = q.at[:, 1]; c = .6*clouds(q.at, .035, 6)+.6*clouds(q.at, .013, 7)+.4*clouds(q.at, .006, 8); m = np.maximum(ss(.985, .90, q.soft(q.open, 4))*ss(-.4, .8, clouds(q.at, .11, 4)), .8*ss(.8, 2.0, clouds(q.at, .15, 5)+.8*ss(.0, .35, y))); m = ss(.50, .95, m+.24*c)*ss(.02, -.06, q.at[:, 2])*k
    return mix(A, ramp(q.R[:, 0]-np.median(q.R[:, 0])+.09*c, (-.16, lch(.21, .034, 126)), (.0, lch(.31, .056, 120)), (.18, lch(.44, .070, 113))), m*.85)
def verdigris(q): S = q.soft(q.A, 15); return mix(q.A, S+(q.A-S)*np.array((.62, .55, .55), F), ss(.205, .19, q.at[:, 1]))          # the green and brown patches of the bell, calmer
def flesh(q):          # darker in its furrows and wet: its light comes from the shine. The deep ones are red to the bottom and do not shine, or a white streak lies in them
    B = q.A.copy(); B[:, 0] -= .035+.13*ss(.85, .45, q.open); B[:, 1:] *= 1.06; k = ss(.36, .27, q.soft(q.R[:, 0], 4)); q.wet, q.glass = .88*k, 0*k; B[:, 1] = np.maximum(B[:, 1], .085*k); B[:, 2] = np.maximum(B[:, 2], .030*k); return B
def silver(q):          # old silver: cold, with the patches of the raw paint, tarnished in its corners and inside the band, where nobody polishes. Whatever leans to blue is wax
    k = q.metal = 1-ss(.20, .45, q.soft(ss(.008, .024, chroma(q.R))*near(hue(q.R), 275, 62), 4)); L = q.soft(q.R[:, 0], 1); D = np.clip(L-q.soft(L, 45), -.12, .12); x, y, z = q.at.T; r = np.hypot(x, y+.03); hole = ss(.3, .8, -(x*q.n[:, 0]+(y+.03)*q.n[:, 1])/(r+1e-6))*(r < .40)
    B = np.stack([.445+D*.85-.10*hole-.16*ss(.97, .70, q.soft(q.open, 5)), -.001+0*L, -.020-.005*hole], 1); return mix(q.A, B, k)
def pits(q): return .92*(1-ss(.10, .22, q.edge()))*(1-(q.at[:, 1] > .41)*(np.hypot(q.at[:, 0], q.at[:, 2]) < .25))
def dents(at, n, size, seed=5):          # beaten with a small hammer, shallow hollows side by side: which way each place leans
    from scipy.spatial import cKDTree
    g = np.random.default_rng(seed); lo, hi = at.min(0), at.max(0); c = g.uniform(lo, hi, (int(np.prod((hi-lo)/size)), 3)); l, i = cKDTree(c).query(at, 5); w = np.exp((l[:, :1]**2-l**2)/(.35*size)**2)[..., None]; d = (((at[:, None]-c[i])*w).sum(1)/w.sum(1)).astype(F); return (d-(d*n).sum(1, keepdims=True)*n)/size
def scars(u, v, n, long, seed, wide=.0045):          # a few long fine scratches on the ground u, v, nearly along u: how much each place leans towards v
    g = np.random.default_rng(seed); o = np.zeros(len(u), F)
    for a, b, l, s, d in zip(g.uniform(u.min(), u.max(), n), g.uniform(v.min(), v.max(), n), g.uniform(.35, 1, n)*long, g.normal(0, .07, n), g.uniform(.35, 1, n)): x = (v-b-s*(u-a))/wide; o += d*x*np.exp(-x*x)*ss(l/2, l/2*.6, np.abs(u-a))
    return o
def beaten(q):          # hammered all over, only its hole is worn smooth by the finger; scratches run round the band, and across the box
    (x, y, z), n = q.at.T, q.n; r = np.hypot(x, y+.03); u = np.arctan2(x, y+.03)*.42; box = (np.abs(x) < .285) & (y > .105); side = np.abs(n[:, 2]) > .8; hole = r < .385; Z, X, Y = np.eye(3, dtype=F)[[2, 0, 1]]; m = -.30*dents(q.at, n, .075)*np.where(hole & ~box, .25, 1.)[:, None]
    a = scars(u, z, 26, 1.1, 1)*(~box & ~side); b = scars(u, r, 16, .9, 2)*(~box & side); c = scars(x, y, 9, .5, 3)*(box & side); d = scars(z, y, 9, .5, 4)*(box & (np.abs(n[:, 0]) > .8)); m += .9*(a[:, None]*Z+b[:, None]*np.stack([x, y+.03, 0*x], 1)/r[:, None]+(c+d)[:, None]*Y); return m*q.metal[:, None]
def cloth(q): k = ss(.028, .055, chroma(q.A))*near(hue(q.A), 85, 34); B = q.A.copy(); B[:, 0] = B[:, 0]-.035+.9*np.clip(q.soft(q.open, 2)-q.soft(q.open, 14), -.12, .08); B[:, 1:] *= (np.maximum(chroma(B), .098)/(chroma(B)+1e-6)*1.08)[:, None]; return mix(q.A, B, k)          # deeper yellow, its folds drawn a little stronger
def clay(q):          # one stump behind is black in the raw paint, and it has blue stains: burnt clay like all the rest
    x, y, z = q.at.T; r = np.hypot(x, z-.03); k = (1-ss(.010, .030, chroma(q.soft(q.A, 2)))*ss(.0, .5, near(hue(q.soft(q.A, 2)), 95, 32)))*np.maximum(ss(.35, .38, r), ss(.14, .11, y)); m = np.median(q.A[(k > .9) & (z < 0) & (chroma(q.A) > .04)], 0); s = ss(.075, .055, np.linalg.norm(q.at-(.44, -.025, -.06), axis=1)); B = q.A.copy(); B[:, 0] += (m[0]-.03+(q.soft(B[:, 0], 2)-np.median(B[s > .5, 0]))*.55-B[:, 0])*s
    w = k*np.maximum(s, ss(.045, .02, chroma(q.soft(q.A, 3)))*.85); B[:, 1:] = mix(B[:, 1:], np.broadcast_to(m[1:], B[:, 1:].shape), w); return B
def fire(L): return ramp(L, (.18, lch(.18, .05, 24)), (.30, lch(.30, .10, 26)), (.42, lch(.42, .155, 30)), (.54, lch(.55, .185, 38)), (.66, lch(.67, .180, 50)), (.80, lch(.81, .160, 72)), (.95, lch(.95, .085, 96)))          # whatever burns goes through the colours of real embers: dark red, orange, yellow, never pink
def embers(q):          # hottest in the deep between the coals and in the middle of the crack
    h, s, v = hsv(q.c); at = q.at; r = np.hypot(at[:, 0], at[:, 2]-.03); hot = near(h, 24, 24)*ss(.66, .86, s)*ss(.45, .80, v); bed = ss(.72, .40, q.open)*ss(.37, .31, r)*ss(.13, .20, at[:, 1])*ss(.47, .36, at[:, 1]); m = np.maximum(hot, bed*.85); d = q.deep(m > .45, .022); return ss(.25, .60, m), fire(.36+.30*d+(.26+.17*ss(.20, .12, at[:, 1]))*ss(.45, .85, hot)+.10*ss(.6, .25, q.open)*bed)
def cinders(q):          # in the holes of the cover, and still along the line where it eats its way over the back, and deep in a few cracks of the burnt side
    h, s, v = hsv(q.c); m = near(h, 17, 30)*ss(.58, .80, s)*ss(.38, .70, v)*(q.at[:, 0] > .02); d = q.deep(m > .4, .03); own, E = ss(.2, .6, m), fire(.27+.62*q.R[:, 0]+.26*d); c = scorch(q); on = ss(.0, 1., clouds(q.at, .10, 9)); r = back(q)*np.exp(-((c-.006)/(.0028+.0052*on))**2)*on*(.68+.32*np.clip(clouds(q.at, .035, 12), -1, 1))
    k = (q.at[:, 0] > .335)*ss(.62, .40, q.open)*ss(.1, .9, clouds(q.at, .12, 11))*(q.at[:, 1] < .40)*(1-ss(.05, .2, own)); w = np.maximum(r, k*.85); return np.maximum(own, w), mix(E, fire(.32+.32*r+.24*k*ss(.55, .30, q.open)), ss(.02, .10, w-own))
def crystal(q): h, s, v = hsv(q.c); m = near(h, 266, 34)*ss(.33, .5, s); return m*(.10+.55*ss(.16, -.24, q.at[:, 1])), None
def melt(at): return ss(-.35, .55, clouds(at, .15, 21)*.45-np.tanh((at[:, 2]+.015)/.035))          # the raw ice is a mirror image of itself and shows faces there: on this half it has melted to a smooth glaze and frozen again
def thawed(P, N, I):          # and the whole crust is pushed about a little, everywhere another way
    import scipy.sparse as sp
    _, a, j = np.unique(np.round(P*1e5).astype(np.int64), axis=0, return_index=True, return_inverse=True); W = P[a].astype(np.float64); f = j.reshape(-1)[I]; n = len(W); x, y, z = W.T; b = np.linspace(-.12, .46, 30); mid = np.abs(z+.015) < .03; tip = np.array([np.percentile(x[mid & (np.abs(y-h) < .02)], 99) for h in b]); e = ss(.15, .07, np.interp(y, b, tip)-x)*ss(-.11, -.06, y)
    g = sp.coo_matrix((np.ones(f.size), (f.reshape(-1), f[:, [1, 2, 0]].reshape(-1))), (n, n)).tocsr(); g = g+g.T; g.data[:] = 1; d = 1/np.maximum(np.asarray(g.sum(1)).reshape(-1), 1)[:, None]; s = (.6*e*melt(W.astype(F)))[:, None]
    for _ in range(160): W += (d*(g@W)-W)*s
    A = W.astype(F); W += np.stack([.007*clouds(A, .12, 31), .017*clouds(A, .14, 32), .013*clouds(A, .13, 33)], 1)*e[:, None]; w = np.cross(W[f[:, 1]]-W[f[:, 0]], W[f[:, 2]]-W[f[:, 0]]); M = np.stack([np.bincount(f.reshape(-1), np.repeat(w[:, i], 3), n) for i in range(3)], 1); j = j.reshape(-1); M = nz(M)[j].astype(F); M *= np.sign((M*N).sum()); k = ss(.0, .15, e)[j].astype(F); return W[j].astype(F), nz(mix(N, M, k)).astype(F)
def frost(q): h, s, v = hsv(q.c); f = (1-ss(.22, .36, s))*ss(.55, .78, v); return np.maximum(f, melt(q.at)*ss(.30, .55, q.soft(f, 6)))*(q.at[:, 1] > -.085)*ss(.02, .07, q.at[:, 0])
def rime(q): return frost(q)*.13, None
def snow(q): return clouds(q.at, .13, 3)*.8+clouds(q.at, .045, 4)*.35          # the raw sculpt is the same on both sides, its snow is not
def ice(q):          # deep blue in its hollows, lighter on its crests, and it gleams. The iron keeps none of its blue
    f = frost(q); w = q.open-.18*(1-ss(.55, .85, q.R[:, 0]))+.15*snow(q)+.07; q.wet, q.glass = f, f*(.72-.30*ss(.95, 1.2, w)); B = q.A.copy(); B[:, 1:] *= (1-.75*near(hue(B), 250, 55)*ss(-.115, -.135, q.at[:, 1]))[:, None]
    return mix(B, ramp(w, (.25, lch(.27, .105, 262)), (.50, lch(.38, .135, 259)), (.75, lch(.50, .135, 254)), (.95, lch(.62, .110, 249)), (1.12, lch(.78, .065, 244)), (1.28, lch(.90, .030, 240))), f*.92)
def storm(q):          # it shines out of every gap of the ropes, on the back too, where the raw paint is only dark blue
    h, s, v = hsv(q.c); D = np.linalg.norm(q.at-(.359, -.007, -.005), axis=1)/.103; m = np.maximum(near(h, 214, 44)*ss(.36, .58, s)*ss(.14, .42, v), q.soft(near(h, 235, 60)*ss(.28, .45, s)*ss(1.08, 1.04, D), 1.5)); d = q.deep(m > .4, .020)
    return ss(.2, .55, m), ramp(.14+.30*q.R[:, 0]+.75*d, (.05, lch(.40, .16, 262)), (.30, lch(.62, .17, 254)), (.60, lch(.82, .115, 242)), (.95, lch(.965, .035, 226)))
def bead(q): h, s, v = hsv(q.c); return ss(.15, .5, near(h, 162, 30)*ss(.30, .5, s)*ss(.25, .5, v))
def beads(q):          # four beads of cold light in a blade of honey: the light of the room goes a little way into it, theirs colours it round about (amber has painted that)
    own = bead(q); d = q.deep(own > .5, .009); honey = ss(.03, .06, chroma(q.R))*near(hue(q.R), 65, 34)*ss(-.29, -.12, q.at[:, 1])
    return np.maximum(own, np.maximum(honey*.20, q.ring*.42)), np.where((own > .05)[:, None], ramp(d, (0, lch(.62, .125, 172)), (.4, lch(.85, .125, 170)), (.9, lch(.97, .05, 165))), np.nan).astype(F)
def jade(q): h, s, v = hsv(q.c); m = near(h, 130, 45)*ss(.18, .36, s)*ss(.12, .30, v)*(q.at[:, 2] > .0)*ss(.02, .06, q.at[:, 1])*ss(.30, .26, q.at[:, 1]); return ss(.2, .6, m)*.9, ramp(q.R[:, 0], (.20, lch(.30, .075, 160)), (.45, lch(.50, .115, 155)), (.70, lch(.74, .150, 150)), (.90, lch(.93, .085, 140)))
def eyes(q):          # two round panes of cloudy glass: amber at the edge, nearly white in the middle, the heavy brows shade the upper third
    own = np.zeros(len(q.at), F); E = np.zeros((len(own), 3), F)
    for c in ((-.131, .065, .166), (.142, .062, .166)):
        d = q.at-np.array(c, F); f = (np.linalg.norm(d, axis=1) < .05); d -= np.median(d[f], 0)*(0, 0, 1); o = nz(np.median(q.n[f], 0)); x = nz(np.cross([0, 1, 0], o)); u, v = d@x/.0715, d@np.cross(o, x)/.0715; w = ss(1.05, .97, np.hypot(u, v))*(np.abs(d@o) < .03); own = np.maximum(own, w)
        E = np.where((w > 0)[:, None], ramp(np.hypot(u, v+.08)+.30*ss(.0, 1., v), (0, lch(.985, .03, 104)), (.30, lch(.96, .075, 100)), (.62, lch(.86, .145, 92)), (.92, lch(.72, .150, 80)), (1.2, lch(.54, .120, 68))), E)
    return own, E
def dish(q):          # how much of the flame's light the inside of the dish gets
    x, y, z = q.at.T; r = np.hypot(x-.01, z+.01); i = -(x*q.n[:, 0]+z*q.n[:, 2])/(r+1e-6); return ss(.19, .23, r)*ss(.455, .40, r)*(y < -.13)*ss(.05, .45, np.maximum(q.n[:, 1], i))*(1-.45*ss(.24, .42, r))
def warmed(q): d = dish(q)[:, None]; return q.A+d*np.array((.050, .014, .034), F)
def wax(q): r = np.hypot(q.at[:, 0]-.01, q.at[:, 2]+.01); return .20*dish(q)+(r < .235)*(1-wick(q.at))*ss(.0, .05, q.at[:, 1]+.20)*(.10+.34*ss(-.12, .26, q.at[:, 1])), None
def belly(q):          # a forged blade is never quite flat: hollow and full along its length, a little round across it
    at, n = q.at, q.n; w, l = np.array([.69, .72, -.08], F), np.array([-.72, .69, -.05], F); s = at@l; k = ss(.5, .9, np.abs(n[:, 2]))*ss(-.24, -.18, s); return (k*.30*np.clip(at@w/.09, -1, 1))[:, None]*w+(k*.22*np.sin(7.*s+.4))[:, None]*l
def flame_off(m): return (m[:, 1] > .235) & (np.hypot(m[:, 0]-.056, m[:, 2]+.125) < .058)          # the painted flame of the raw candle
WICK = np.array([.002, .2155, -.012])
def flames():
    """a flame that has a bright heart and an orange edge from every side: a white core, and round it three skins turned inside out. The page draws front faces only, so of those one sees just the far half, as a rim round the core. Gives points, triangles, and for each point which skin and how high up"""
    P, I, Q, n, g, h = [], [], [], 12, 11, .23
    for skin, (wide, lo, hi) in enumerate(((.66, .075, .75), (.79, .05, .84), (.90, .025, .92), (1., 0, 1.))):
        t = lo+(hi-lo)*(np.arange(g)/(g-1))**.9; r = .0377*(1.9*np.clip((t-lo)/(hi-lo), 1e-4, 1)**.55*(1-np.clip((t-lo)/(hi-lo), 0, 1))**.85+.05*(1-(t-lo)/(hi-lo)))*wide; m = .0151*np.sin(t*2.9)-.006*t; k = len(P) and sum(map(len, P)); w = np.arange(n)/n*2*np.pi
        ring = np.stack([m[:, None]+r[:, None]*np.cos(w), np.repeat((t*h)[:, None], n, 1), r[:, None]*np.sin(w)], -1)[:-1].reshape(-1, 3); ends = np.array([[m[0], t[0]*h-.002, 0], [m[-1], t[-1]*h, 0]]); P.append(np.r_[ring, ends]+WICK); Q.append(np.c_[np.full(len(ring)+2, skin), np.r_[np.repeat(t[:-1], n), t[0], t[-1]]])
        a = np.arange((g-2)*n).reshape(g-2, n); b = np.roll(a, -1, 1); f = np.r_[np.stack([a, a+n, b], -1).reshape(-1, 3), np.stack([b, a+n, b+n], -1).reshape(-1, 3), np.stack([np.arange(n), np.roll(np.arange(n), -1), np.full(n, len(ring))], -1), np.stack([np.roll(np.arange(n), -1), np.arange(n), np.full(n, len(ring)+1)], -1)+np.array([(g-2)*n, (g-2)*n, 0])]
        I.append((f[:, ::-1] if skin else f)+k)
    return np.concatenate(P).astype(F), np.concatenate(I).astype(np.int32), np.concatenate(Q).astype(F)
def flame_paint(q):
    """its colours in OKLab: which skin, how high up"""
    t = q[:, 1]; c = lambda *K: np.stack([np.interp(t, (0, .12, .5, .8, 1), v) for v in zip(*K)], -1); L = (c(lch(.88, .110, 76), lch(.97, .050, 95), lch(.99, .020, 100), lch(.98, .040, 97), lch(.95, .085, 90)), c(lch(.78, .140, 66), lch(.94, .085, 90), lch(.975, .045, 97), lch(.95, .080, 91), lch(.89, .130, 80)), c(lch(.62, .150, 52), lch(.85, .135, 78), lch(.91, .115, 85), lch(.86, .140, 77), lch(.78, .160, 65)), c(lch(.44, .120, 43), lch(.66, .160, 56), lch(.75, .160, 65), lch(.70, .170, 58), lch(.60, .172, 48))); k = np.round(q[:, 0]).astype(int); return np.choose(k[:, None], L).astype(F)
def mirror(P): P = P.copy(); P[:, 2] *= -1; return P                                 # the clean side of the boot, toe to the left
def trophies(P, N, I):          # what hangs on the chain is what its picture is about: each piece is larger by a third or more, grown out of its own hook, and they fan out a little, so that none touches the next. hook, how much, how far round (degrees, to the left)
    x, y, z = P.T.copy(); e = .165+np.maximum(0, z-.25)*.5; P, N = P.copy(), N.copy()
    for hook, s, a, m in (((-.243, -.023, .108), 1.30, 6, (x < -.195) & (z > .108)), ((-.072, .003, .165), 1.38, 10, (x > -.205) & (x < .01) & (z > .165)), ((.062, .003, .165), 1.30, 9, (x > .02) & (x < e) & (z > .165)), ((.241, -.008, .147), 1.38, -14, (x > e) & (z > .147))):
        q = P[m]-np.array(hook, F); t = ss(0, .03, q[:, 2]); q *= (1+(s-1)*t)[:, None]; c, d = np.cos(np.radians(a)*t), np.sin(np.radians(a)*t); turn = lambda v: np.stack([v[:, 0]*c-v[:, 2]*d, v[:, 1], v[:, 0]*d+v[:, 2]*c], 1); P[m], N[m] = turn(q)+np.array(hook, F), turn(N[m])
    return P.astype(F), N.astype(F)
def second_boot(P):                                                                  # the other one of the pair, a step behind: mirrored, heel lifted
    a = np.radians(12); x0, y0 = -.45, -.45; x, y, z = P[:, 0]-x0, P[:, 1]-y0, -P[:, 2]; x, y = x0+x*np.cos(a)-y*np.sin(a), y0+x*np.sin(a)+y*np.cos(a)
    r, u, f = np.array([.914, 0, .407]), np.array([.098, .971, -.221]), np.array([-.395, .242, .886]); return (np.stack([x, y, z], 1)+(-.30*r+.17*u-.50*f)).astype(F)

T = {
 0: dict(name='Swift Boots', view=(-24, 14, -16), tris=9800, warp=mirror, twin=second_boot, gloss=.25, like=((1., 1.15), (.85, .9)), wear=(.24, lch(.70, .075, 62), .08, .24), parts=lambda A, at, two: two),
 1: dict(name='Iron Blade', view=(172, 6, 0), stand=True, parts=lambda A, at, two: chroma(A) > .05, tris=6000, metal=lambda A, at: .30*(1-ss(.045, .08, chroma(A))), gloss=.3, bend=belly, tone=rusty, over=steel, wear=(.8, lch(.93, .012, 250), .12, .30, lambda q: ss(-.10, -.05, q.pos[:, 1]))),
 2: dict(name='Vital Stone', view=(4, 12, -12), tris=8500, parts=lambda A, at, two: chroma(A) > .075, gloss=.04, calm=.5, tone=mended, over=rock, wear=(.35, lch(.78, .045, 84), .10, .30, lambda q: chroma(q.R) < .07), light=fern, glow=lch(.74, .17, 132), thrown=2.2),
 3: dict(name="Scholar's Ring", view=(28, 32, -12), parts=lambda A, at, two: (chroma(A) > .07) & (near(hue(A), 275, 45) > .5), metal=.45, gloss=lambda A, at: .20+.8*ss(.05, .10, chroma(A))*near(hue(A), 275, 40), smooth=pits, over=silver, wear=(.7, lch(.88, .016, 250), .06, .20, lambda q: q.metal), bend=beaten, light=ink),
 4: dict(name='Warplate', view=(16, 14, -10), tris=8500, parts=lambda A, at, two: (chroma(A) > .055) & (near(hue(A), 45, 32) > .5), metal=.6),
 5: dict(name='Gale Gauntlet', view=(-14, 10, -34), tris=8500, like=((.9, 1.), (.9, .75)), over=copper, wear=(.50, lch(.84, .055, 48), .07, .22, lambda q: q.metal), parts=lambda A, at, two: (chroma(A) > .055) & (near(hue(A), 45, 40) > .5), metal=.10),
 6: dict(name='Bloodletter', view=(14, 12, -42), metal=lambda A, at: .54*(1-ss(.05, .10, chroma(A))), parts=lambda A, at, two: (chroma(A) > .06) & (near(hue(A), 20, 34) > .5), over=wet, wear=(.6, lch(.90, .012, 250), .10, .28, lambda q: q.metal*(1-q.wet)), light=blood, glow=lch(.56, .20, 24), thrown=1.0),
 7: dict(name='Ember Focus', view=(-12, 30, -8), parts=lambda A, at, two: np.where((np.hypot(at[:, 0], at[:, 2]-.03) < .36) & (at[:, 1] > .13) & (chroma(A) < .05), 1, 0), metal=lambda A, at: .65*ss(.05, .085, chroma(A))*near(hue(A), 92, 26), over=clay, light=embers, glow=lch(.70, .18, 50), thrown=2.4),
 8: dict(name="Giant's Heart", view=(-14, 8, -20), tris=8500, like=(.9, .55), calm=.42, tone=redder, metal=lambda A, at: .6*hoop(A), gloss=lambda A, at: .92-.44*ss(.03, -.09, at[..., 2]), over=flesh, wear=(.35, lch(.74, .11, 32), .06, .20), light=furrows),
 9: dict(name='Kingsmaul', view=(-28, 14, -34), parts=lambda A, at, two: np.where((chroma(A) > .06) & (near(hue(A), 80, 34) > .5), 1, np.where(at[..., 1] < .09, 2, 0)), gloss=.05, calm=.4, tone=stone9, wear=(.55, lch(.70, .035, 32), .07, .22, lambda q: (1-ss(.05, .08, chroma(q.R)))*(q.at[:, 1] > .09)), metal=lambda A, at: .75*ss(.06, .09, chroma(A))*near(hue(A), 85, 34)),
 10: dict(name='Archmage Crown', view=(-25, 12, -14), tris=9000, like=(.8, .85), parts=lambda A, at, two: chroma(A) > .06, metal=lambda A, at: .55*(1-ss(.045, .08, chroma(A))), gloss=lambda A, at: .15+.47*ss(.045, .08, chroma(A)), light=crystal, glow=lch(.66, .19, 312)),
 11: dict(name='Nullstone', view=(-28, 8, -10), tris=7000, gloss=.10, calm=.4, tone=slate, like=(.9, .9), wear=(.85, lch(.78, .055, 283), .07, .22)),
 12: dict(name="Winter's Tooth", view=(12, 12, 0), grow=thawed, tris=8000, swell=(.258, 0, -.262, -.235, -.185, -.165, .42), calm=.4, parts=lambda A, at, two: at[:, 1] < -.16, tone=ivory, smooth=lambda q: .95*frost(q)*np.maximum(ss(-.15, .45, snow(q)), melt(q.at)), bend=lambda q: -.55*frost(q)[:, None]*dents(q.at, q.n, .05, 9), over=ice, wear=(.72, lch(.93, .032, 238), .06, .20, lambda q: frost(q)*(.35+.65*ss(-.45, .45, snow(q)))), light=rime, metal=lambda A, at: .6*(1-ss(.02, .04, chroma(A)))*(at[..., 1] < -.13)),
 13: dict(name='Storm Cord', view=(-55, 35, 0), stand=True, lean=-15, like=(.95, .05), light=storm, glow=lch(.72, .15, 248), thrown=1.6),
 14: dict(name='Spellflint', view=(12, 8, -42), parts=lambda A, at, two: at[:, 1] < -.27, like=(.9, 1.), calm=.55, gloss=.10, over=amber, light=beads, glow=lch(.80, .13, 172), thrown=1.2),
 15: dict(name='Wind-Up Frog', view=(-32, 16, 6), tris=9800, swell=(-.087, .068, .10, .20, 9, 10, 2.3), metal=.7),
 16: dict(name='Scorched Tome', view=(32, 14, -12), tris=8500, smooth=pages, over=charred, wear=(.40, lch(.60, .05, 54), .10, .28), light=cinders, glow=lch(.69, .185, 45), thrown=2.0),
 17: dict(name='Urchin Shell', view=(-20, 24, 10), tris=9000, parts=lambda A, at, two: near(hue(A), 345, 60)*ss(.02, .05, chroma(A)) < .5, tone=purple, over=shell, bend=lambda q: q.lean, gloss=.17, wear=(.35, lch(.66, .075, 330), .10, .30, lambda q: near(hue(q.R), 345, 60))),
 18: dict(name='Stoic Idol', view=(24, 8, 8), gloss=.05, calm=.35, wear=(.40, lch(.76, .050, 98), .07, .20), light=jade, glow=lch(.80, .14, 152), thrown=1.6),
 19: dict(name='Stubborn Candle', view=(12, 18, 0), tris=9000, cut=flame_off, more=flames, more_paint=flame_paint, lamps=[(.012, .315, -.012)], thrown=2.2, tone=tallow, like=((.9, .9), (.75, .35)), over=warmed, smooth=curls, light=wax, wear=(.40, lch(.64, .035, 60), .10, .28, lambda q: q.at[:, 1] < -.20), glow=lch(.82, .15, 72), parts=lambda A, at, two: (np.hypot(at[:, 0]-.01, at[:, 2]+.01) < .235) & (at[:, 1] > -.20) & (wick(at) < 1)),
 20: dict(name='Owl Lantern', view=(16, 8, -8), metal=.5, light=eyes, glow=lch(.86, .150, 94), thrown=1.2),
 21: dict(name='Lifeboat Bell', view=(12, 6, -14), tris=9000, parts=lambda A, at, two: at[:, 1] > .20, like=(.9, .8), over=verdigris, metal=lambda A, at: .5*(at[..., 1] < .20), gloss=lambda A, at: .08+.2*(at[..., 1] < .20)),
 22: dict(name="Captain's Banner", view=(18, 6, -26), tris=9500, calm=.62, parts=lambda A, at, two: np.where((chroma(A) > .07) & (near(hue(A), 85, 30) > .5), 1, np.where(at[:, 1] > .30, 2, 0)), like=(.9, 1.), over=cloth, gloss=lambda A, at: .16+.20*(at[..., 1] > .36)),
 23: dict(name="Braggart's Chain", view=(5, 44, -12), grow=trophies, parts=lambda A, at, two: np.where((chroma(A) > .06) & (near(hue(A), 20, 30) > .5), 2, chroma(A) < .035), metal=.7, tris=9900),
}

# ================================================================================ the raw sculpt
def glb(path):
    """points, their directions, their places in the paint, triangles, the paint"""
    b = open(path, 'rb').read(); L = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+L]); at = 28+L; K = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}; D = {5126: np.float32, 5125: np.uint32, 5123: np.uint16}
    def acc(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; k = K[a['type']]; return np.frombuffer(b, D[a['componentType']], a['count']*k, at+v.get('byteOffset', 0)+a.get('byteOffset', 0)).reshape(-1, k)
    p = j['meshes'][0]['primitives'][0]; a = p['attributes']; v = j['bufferViews'][j['images'][0]['bufferView']]; im = cv2.imdecode(np.frombuffer(b, np.uint8, v['byteLength'], at+v.get('byteOffset', 0)), cv2.IMREAD_COLOR)[..., ::-1]
    return acc(a['POSITION']).astype(F), acc(a['NORMAL']).astype(F), acc(a['TEXCOORD_0']).astype(F), acc(p['indices']).reshape(-1, 3).astype(np.int32), im
class Spot:
    """what the table is asked with: lists, one entry for every point of the picture"""
    def __init__(s, **k): s.__dict__.update(k)
    def deep(s, m, r):
        from scipy.spatial import cKDTree
        o = np.zeros(len(m), F)
        if m.any() and not m.all(): o[m] = np.minimum(cKDTree(s.at[~m]).query(s.at[m], distance_upper_bound=r)[0], r)/r
        return o
    def halo(s, m, r):
        """1 on the places m, 0 where the nearest of them is r away"""
        from scipy.spatial import cKDTree
        return (1-np.minimum(cKDTree(s.at[m]).query(s.at, distance_upper_bound=r)[0], r)/r).astype(F) if m.any() else np.zeros(len(m), F)
    def soft(s, v, r):
        """v without its small unrest: r points wide"""
        v = np.asarray(v, F); return cv2.GaussianBlur(fill(grid(s.z, v.reshape(len(v), -1)), s.have), (0, 0), r).reshape(PX*PX, -1)[s.z['j']].reshape(v.shape)
    def quiet(s, v, m, r):
        """v, but where m is 1 the mean of all that lies within about r and looks the same way: not across the islands of the picture but in space, so there is no seam"""
        from scipy.spatial import cKDTree
        g = np.random.default_rng(3).permutation(len(s.at))[:90000]; a = np.nonzero(m > .01)[0]; d, i = cKDTree(s.at[g]).query(s.at[a], 90); w = np.exp(-(d/r)**2*2)*np.maximum((s.n[g][i]*s.n[a, None]).sum(-1), 0)+1e-9; o = v.astype(F).copy(); u = v[g][i].reshape(len(a), 90, -1); o[a] = mix(v[a].reshape(len(a), -1), (u*w[..., None]).sum(1)/w.sum(1)[:, None], m[a]).reshape(o[a].shape); return o
    def edge(s, n=16):
        """how sharply the thing bends outwards here: 0 on flat ground and in hollows, .3 on a square edge. What looks the other way does not count (the back of a thin plate), nor what lies straight below and looks the same way (the next plate)"""
        from scipy.spatial import cKDTree
        g = np.random.default_rng(2).permutation(len(s.at))[:60000]; d, i = cKDTree(s.at[g]).query(s.at, n); f = (s.n[g][i]*s.n[:, None]).sum(-1); u = ((s.at[:, None]-s.at[g][i])*s.n[:, None]).sum(-1); w = (f > -.4) & ((f < .5) | (u < d*.6)); return np.maximum((u*w).sum(1)/((d*w).sum(1)+1e-6), 0).astype(F)
class Raw:
    """a raw sculpt, with everything the table wants moved, doubled or cut away already"""
    def __init__(s, k):
        c = T[k]; P, N, U, I, im = glb(f'{GEN}/it{k:02d}/body.glb'); at = P
        if 'cut' in c: I = I[~c['cut'](P[I].mean(1))]
        if 'warp' in c: P = c['warp'](P); N = c['warp'](N); f = np.cross(P[I[:200, 1]]-P[I[:200, 0]], P[I[:200, 2]]-P[I[:200, 0]]); I = I[:, ::-1].copy() if (f*N[I[:200, 0]]).sum(1).mean() < 0 else I; at = P
        if 'grow' in c: P, N = c['grow'](P, N, I); at = P
        if 'twin' in c: Q = c['twin'](P); M = c['twin'](N)-c['twin'](np.zeros_like(N)); n = len(P); flip = np.linalg.det(c['twin'](np.eye(3, dtype=F))-c['twin'](np.zeros((3, 3), F))) < 0; I = np.r_[I, (I[:, ::-1] if flip else I)+n]; P, N, U, at = np.r_[P, Q], np.r_[N, M], np.r_[U, U], np.r_[at, at]
        s.B, s.rest = stand(P, c['view']) if c.get('stand') else (np.eye(3, dtype=F), c['view']); P, N = P@s.B.T, N@s.B.T
        s.k, s.P, s.N, s.U, s.I, s.im, s.at = k, P.astype(F), nz(N).astype(F), U, I.astype(np.int32), im, at
        s.lut = lin(np.arange(256)/255); s.scene, s.mesh = scene(s.P, s.I)
    def weld(s, crumbs=.07):
        """the seams of the paint split its points: together again, without the crumbs that float round some bodies"""
        import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
        q = np.round((s.P-s.P.min(0))*1e5).astype(np.int64); _, a, b = np.unique((q[:, 0]*400009+q[:, 1])*400009+q[:, 2], return_index=True, return_inverse=True); W = s.P[a]; I = b.reshape(-1)[s.I].astype(np.int32); I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]
        n, l = cc(sp.coo_matrix((np.ones(len(I)*2, np.int8), (np.r_[I[:, 0], I[:, 1]], np.r_[I[:, 1], I[:, 2]])), (len(W),)*2), directed=False); lo = np.full((n, 3), 9.); hi = -lo; np.minimum.at(lo, l, W); np.maximum.at(hi, l, W); big = np.linalg.norm(hi-lo, axis=1) > crumbs; I = I[big[l[I[:, 0]]]]; say(f'{n} pieces, {int(big.sum())} kept, {len(I)} triangles'); return W, I
    def tap(s, uv): h, w = s.im.shape[:2]; return s.lut[s.im[np.clip((uv[:, 1]*h).astype(np.int32), 0, h-1), np.clip((uv[:, 0]*w).astype(np.int32), 0, w-1)]]
def closed(P, I):
    """closes what a cut has left open: every loop of open sides gets a lid"""
    e = np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]).astype(np.int64); k = e[:, 0]*len(P)+e[:, 1]; b = e[~np.isin(k, e[:, 1]*len(P)+e[:, 0])]; nxt = dict(zip(b[:, 1].tolist(), b[:, 0].tolist())); Q, J = [], []          # the lid runs against the open side
    while nxt:
        a, z = nxt.popitem(); l = [a]
        while z != a and z in nxt: l.append(z); z = nxt.pop(z)
        if z != a or len(l) < 3: continue
        m = len(P)+len(Q); Q.append(P[l].mean(0)); J += [(x, y, m) for x, y in zip(l, l[1:]+l[:1])]
    if J: say(f'{len(Q)} lids, {len(J)} triangles'); return np.r_[P, np.array(Q, F)], np.r_[I, np.array(J, I.dtype)]
    return P, I
def scene(P, I):
    from embreex import rtcore_scene as R; from embreex.mesh_construction import TriangleMesh
    s = R.EmbreeScene(); return s, TriangleMesh(s, np.ascontiguousarray(P, F), np.ascontiguousarray(I, np.int32))
def cast(sc, o, d, far): r = sc.run(np.ascontiguousarray(o, F), np.ascontiguousarray(d, F), np.full(len(o), far, F), output=1); return r['primID'], r['tfar'], r['u'], r['v']

# ================================================================================ the heavy half: a light shape, its places in the picture, and what the raw sculpt says for each
def smooth_dirs(P, I): f = np.cross(P[I[:, 1]]-P[I[:, 0]], P[I[:, 2]]-P[I[:, 0]]); n = np.zeros_like(P); [np.add.at(n, I[:, k], f) for k in range(3)]; return nz(n).astype(F)
def thin(W, I, n):
    import fast_simplification as fs
    P, J = fs.simplify(W.astype(F), I, target_count=n, agg=5.); P, J = P.astype(F), J.astype(np.int64); J = J[(J[:, 0] != J[:, 1]) & (J[:, 1] != J[:, 2]) & (J[:, 0] != J[:, 2])]; _, a = np.unique(np.sort(J, 1), axis=0, return_index=True); J = J[np.sort(a)]; u, b = np.unique(J, return_inverse=True); return P[u], b.reshape(-1, 3).astype(np.uint32)
def seen(P, I, W=150):
    """how much of its life each triangle is in sight while the thing turns and somebody leans over it or under it: 0 never, 1 like the outside of a ball"""
    sc = scene(P, I)[0]; c = (P.min(0)+P.max(0))/2; r = np.linalg.norm(P-c, axis=1).max(); g = ((np.arange(W)+.5)/W*2-1)*r; X, Y = np.meshgrid(g, g); n = np.zeros(len(I)); V = [(t, l) for l in (-32, 4, 36) for t in range(0, 360, 30)]+[(t, 68) for t in range(0, 360, 90)]
    for t, l in V: M = turned(t+l, l, 0); i, *_ = cast(sc, (np.stack([X.ravel(), Y.ravel(), np.full(W*W, 2*r)], 1)@M+c), np.repeat((np.array([0, 0, -1.])@M)[None], W*W, 0), 99.); n += np.bincount(i[i >= 0], minlength=len(I))
    area = np.linalg.norm(np.cross(P[I[:, 1]]-P[I[:, 0]], P[I[:, 2]]-P[I[:, 0]]), axis=1)/2; return n*(2*r/W)**2/(area+1e-12)/len(V)/.25
def stand(P, view):
    """a long thing turns about its own length: the turn that sets it upright, and the view from there that is the view of its picture"""
    q = P[::7]-P[::7].mean(0); a = np.linalg.eigh(q.T@q)[1][:, 2]; M = turned(-view[0], view[1], view[2]); a = a if (M@a)[1] > 0 else -a; v = np.cross(a, [0, 1, 0]); s, c = np.linalg.norm(v), a[1]; v = v/(s+1e-12); K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); B = np.eye(3)+s*K+(1-c)*K@K
    m = M@B.T; p = np.arcsin(np.clip(m[2, 1], -1, 1)); return B.astype(F), (float(np.degrees(np.arctan2(m[2, 0], m[2, 2]))), float(np.degrees(p)), float(np.degrees(np.arctan2(-m[0, 1], m[1, 1]))))
def places(U, I, R):
    """which triangle lies on every small point of the picture, and where on it"""
    tri = np.full((R, R), -1, np.int32); bar = np.zeros((R, R, 2), F); Q = U.astype(np.float64)*R
    for t, (a, b, c) in enumerate(I):
        A, B, C = Q[a], Q[b], Q[c]; x0, y0 = np.maximum(np.floor(np.minimum(np.minimum(A, B), C)-.5).astype(int), 0); x1, y1 = np.minimum(np.ceil(np.maximum(np.maximum(A, B), C)+.5).astype(int), R-1); d = (B[1]-C[1])*(A[0]-C[0])+(C[0]-B[0])*(A[1]-C[1])
        if abs(d) < 1e-9: continue
        X, Y = np.arange(x0, x1+1)[None]+.5, np.arange(y0, y1+1)[:, None]+.5; u = ((B[1]-C[1])*(X-C[0])+(C[0]-B[0])*(Y-C[1]))/d; v = ((C[1]-A[1])*(X-C[0])+(A[0]-C[0])*(Y-C[1]))/d; ok = (u >= -1e-4) & (v >= -1e-4) & (u+v <= 1.0001); tri[y0:y1+1, x0:x1+1][ok] = t; bar[y0:y1+1, x0:x1+1][ok] = np.stack([u[ok], v[ok]], 1)
    return tri, bar
def around(p, q, sc, far, n, rng, lift=.006):
    """how open each place is, 0 to 1: n rays over the half room above it, what is near counts more"""
    o = np.zeros(len(p), F); h = np.where(np.abs(q[:, :1]) > .8, np.array([[0., 1, 0]], F), np.array([[1., 0, 0]], F)); a = nz(np.cross(h, q)).astype(F); b = np.cross(q, a); turn = rng.random(len(p), F)*6.2832
    for g in range(n): z = np.sqrt((g+.5)/n); r = np.sqrt(1-z*z); w = turn+g*2.399963; i, t, *_ = cast(sc, p+q*lift, a*(np.cos(w)*r)[:, None]+b*(np.sin(w)*r)[:, None]+q*z, far); o += np.where(i >= 0, 1-np.clip(t/far, 0, 1), 0)
    return 1-o/n
def shape(k, s):
    """the light shape and its islands: P, N, I, U, how the numbers of the file become places of the raw sculpt, and which way it rests"""
    from unfold import unfold
    c = T[k]; W, I = s.weld()
    if 'cut' in c: W, I = closed(W, I)
    if 'swell' in c: x, z_, a, b, d, e, f = c['swell']; big = lambda y: (1+(f-1)*ss(a, b, y)*(1-ss(d, e, y)))[:, None].astype(F); W = W.copy(); W[:, ::2] = (W[:, ::2]-(x, z_))*big(W[:, 1])+np.array((x, z_), F)
    P, I = thin(W, I, c.get('tris', 8000))
    if 'swell' in c: P[:, ::2] = (P[:, ::2]-(x, z_))/big(P[:, 1])+np.array((x, z_), F)
    w = np.clip(.40+.75*np.sqrt(seen(P, I)), .40, 1); say(f'{len(P)} points, {len(I)} triangles, {(w < .41).sum()} never seen'); s.own = len(I)
    if 'more' in c: Q, J, s.more = c['more'](); I = np.r_[I, (J+len(P)).astype(I.dtype)]; s.more = np.r_[np.zeros((len(P), 2), F), s.more]; P = np.r_[P, Q@s.B.T]; w = np.r_[w, np.full(len(J), .55)]
    m, I, U = unfold(P, I, PX, 8, w, say=say); s.more = s.more[m] if 'more' in c else None; N = smooth_dirs(P, _weld(I, m))[m]; P = P[m]
    lo, hi = P.min(0), P.max(0); mid = (lo+hi)/2; half = float((hi-lo).max()/2); q = np.clip(np.round((P-mid)/half*4095)*8, -32760, 32760).astype(np.int16); return q, N, I, np.round(U*4096)/4096, mid, half
def _weld(I, m): return m[I].astype(np.int64)
def carry(k):
    s = Raw(k); say(k, T[k]['name'], len(s.P), 'points'); q, N, I, U, mid, half = shape(k, s); P = (q/32767*half+mid).astype(F); R = PX*SS; tri, bar = places(U, I, R); ys, xs = np.nonzero(tri >= 0); t = tri[ys, xs]; b = bar[ys, xs]; del tri, bar; say(f'{len(t)/1e6:.1f} million places to ask for')
    w3 = lambda b: np.stack([b[:, 0], b[:, 1], 1-b.sum(1)], 1).astype(F); col, nor, at, pos, add = (np.zeros((PX*PX, 3), F) for _ in range(5)); n = np.zeros(PX*PX, F); cell = (ys//SS)*PX+xs//SS; tree = None; lost = 0
    for e in (slice(a, a+700000) for a in range(0, len(t), 700000)):
        f = I[t[e]]; w = w3(b[e])[..., None]; p = (P[f]*w).sum(1); d = nz((N[f]*w).sum(1)).astype(F); hit = []
        for way in (d, -d): i, far, u, v = cast(s.scene, p+d*1e-4, way, .035); g = s.P[s.I[np.maximum(i, 0)]]; hit.append((np.where((i >= 0) & ((np.cross(g[:, 1]-g[:, 0], g[:, 2]-g[:, 0])*d).sum(1) > 0), far, 9.), i, u, v))
        a = hit[0][0] < hit[1][0]; far, i, u, v = (np.where(a, x, y) for x, y in zip(*hit)); no = far > 8; lost += int(no.sum())
        if no.any():
            if tree is None: from scipy.spatial import cKDTree; tree = cKDTree(s.P); of = np.zeros(len(s.P), np.int32); of[s.I.reshape(-1)] = np.repeat(np.arange(len(s.I)), 3)
            i[no] = of[tree.query(p[no])[1]]; u[no] = v[no] = .33
        g = s.I[i]; ww = np.stack([1-u-v, u, v], 1).astype(F)[..., None]; z = cell[e]; one = np.bincount(z, minlength=PX*PX); L = np.nonzero(one)[0]; n += one
        for S, V in ((col, s.tap((s.U[g]*ww).sum(1))), (nor, np.where(no[:, None], d, nz((s.N[g]*ww).sum(1)))), (at, (s.at[g]*ww).sum(1)), (pos, p), *([(add, np.c_[t[e] >= s.own, (s.more[f]*w).sum(1)])] if s.more is not None else [])):
            for j in range(3): S[L, j] += np.bincount(z, V[:, j], PX*PX)[L]
    j = np.nonzero(n)[0]; col, nor, at, pos, add = col[j]/n[j, None], nz(nor[j]), at[j]/n[j, None], pos[j]/n[j, None], add[j]/n[j, None]; say(f'paint and relief carried over, {lost/len(t)*100:.2f} % had to take the nearest point')
    ao = around(pos+nor*.002, nor, s.scene, .30, 40, np.random.default_rng(3)); say('shadow')
    np.savez(f'{TRY}/{k}.npz', q=q, I=I.astype(np.uint16), U=U.astype(F), N=N, mid=mid, half=half, rest=np.array(s.rest), B=s.B, j=j.astype(np.int32), col=np.round(np.sqrt(col)*65535).astype(np.uint16), nor=np.round(nor*32767).astype(np.int16), at=at.astype(np.float16), pos=pos.astype(F), own=s.own, add=add.astype(np.float16) if s.more is not None else np.zeros(0), ao=np.round(np.clip(ao, 0, 1)*65535).astype(np.uint16)); say('kept'); return s

# ================================================================================ the light half: colours, shine, light, files
def finish(c):
    """what the game does to every colour before it reaches the eye (FINISH in js/gfx.js), in linear light"""
    c = np.maximum(c, 0); c = c*(1+c*.10)/(1+c*.42)*1.12; l = (c@np.array([.3, .59, .11], F))[..., None]; k = np.minimum(l, 1); m = c.max(-1, keepdims=True); q = 1-c.min(-1, keepdims=True)/(m+.001); s = 1.38+(1-1.38)*q*q; s = s+(1.32-s)*ss(1.05, 1.45, m); return np.maximum((l+(c-l)*s)*(1+(k*(3-2*k)-1)*.36), 0).astype(F)
def before(x, n=14):
    """what has to go into finish() so that x comes out"""
    c = np.asarray(x, F).copy()
    for _ in range(n): c = np.maximum(c+(x-finish(c))*.9, 0)
    return c
def fill(A, have, soft=6):
    """what lies between the islands: their own colours, running out softly, so that no smaller version of the picture takes up anything foreign"""
    A = A.astype(F).copy(); f = have.astype(F); K = np.ones((3, 3), F)
    for _ in range(soft):
        c = cv2.filter2D(f, -1, K, borderType=cv2.BORDER_CONSTANT); b = np.stack([cv2.filter2D(A[..., i]*f, -1, K, borderType=cv2.BORDER_CONSTANT) for i in range(A.shape[-1])], -1); g = (f == 0) & (c > 0); A[g] = (b/np.maximum(c, 1)[..., None])[g]; f[g] = 1
    P, W = [A*f[..., None]], [f]
    while P[-1].shape[0] > 2: P.append(cv2.resize(P[-1], None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA).reshape(P[-1].shape[0]//2, -1, A.shape[-1])); W.append(cv2.resize(W[-1], None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
    g = P[-1]/np.maximum(W[-1], 1e-6)[..., None]
    for p, w in zip(P[-2::-1], W[-2::-1]): u = cv2.resize(g, (p.shape[1], p.shape[0]), interpolation=cv2.INTER_LINEAR).reshape(p.shape); k = np.minimum(w, 1)[..., None]; g = p/np.maximum(w, 1e-6)[..., None]*k+u*(1-k)
    return np.where(f[..., None] > 0, A, g)
TINTS = ART+'/goods_tint.json'
def terms(A): L = A[:, :1]; return np.concatenate([np.ones_like(L), L, L*L, A[:, 1:], A[:, 1:]*L], 1).astype(F)
SAME = np.array([[0, 1, 0, 0, 0, 0, 0], [0, 0, 0, 1, 0, 0, 0], [0, 0, 0, 0, 1, 0, 0]], F).T          # the colours as they are
def match(k):
    """the picture in the shop is painted with a light of its own; what paint has to be on the thing so that the light of the page gives the same colours? Every point one sees in the picture says something about that; seven numbers for each of L, a, b, kept in goods_tint.json"""
    c = T[k]
    if 'grow' in c: return say(k, 'has not the shape of its picture any more: it keeps the colours found before that')
    z = np.load(f'{TRY}/{k}.npz'); cam = np.load(f'{ICONS}/shots/{k:02d}.npz'); f, r, u, eye, q, cx, cy = (cam[n] for n in ('f', 'r', 'u', 'eye', 'k', 'cx', 'cy')); z = {n: z[n] for n in z.files}; al, A, ao, own, shine, nor = colours(k, z, tint=False); pos = z['pos']; P = (z['q']/32767*float(z['half'])+z['mid']).astype(F)
    d = pos@z['B']-eye; w = -(d@f); x, y = (d@r/w-cx)/q, (d@u/w-cy)/q; e = (eye@z['B'].T).astype(F); g = pos-e; far = np.linalg.norm(g, axis=1); i, t, *_ = cast(scene(P, z['I'].astype(np.int32))[0], np.repeat(e[None], len(g), 0), g/far[:, None], 99.); M = rest(z['rest']).astype(F); n = nor@M.T; v = nz(-g@M.T).astype(F); face = (n*v).sum(1); ok = (t > far-.012) & (np.abs(x) < .97) & (np.abs(y) < .97) & (face > .3) & ((own < .05) | z['tinted'])
    im = lin(cv2.imread(f'{ICONS}/out/{k:02d}.png')[..., ::-1]/255.); im = cv2.GaussianBlur(im, (0, 0), 1.6); im = bilinear(im, np.stack([(x+1)/2, (1-y)/2], 1)[ok]); want = before(im); im = lab(im); n, v, a, sp, gl = n[ok], v[ok], al[ok], shine[ok], own[ok, None]; one = np.ones_like(a); E = shade(one, n, v, sp*0, sp*0)-shade(one*0, n, v, sp*0, sp*0)
    sb = shade(a, n, v, sp, sp*0)-shade(a, n, v, sp*0, sp*0); need = np.clip((want-(sb*.8+shade(a*0, n, v, sp*0, sp*0))*(1-gl))/(E*(1-gl)+2*gl)/(ao[ok])[:, None], .001, 1); B = lab(need); X = terms(A[ok]); w = face[ok]*ss(.10, .8, E.mean(1))*(1-.8*ss(.15, .7, sb.mean(1)))+1e-4; m = lambda Q, g: np.average(np.linalg.norm(Q-B[g], axis=1), weights=w[g]); part = parts(c, lab((z['col']/65535.).astype(F)**2), z)[ok]; Cs = []
    for l in range(int(part.max())+1 if len(part) else 1):          # every part of a thing (wax and iron, first and second boot) on its own
        g = part == l; C = SAME.copy(); W = w[g].sum()+1e-3; lam = (.02*W+20)*np.diag([.2, .4, .4, 2, 2, 1, 1]).astype(F)
        for _ in range(6 if g.sum() > 300 else 0): h = w[g]/np.maximum(np.linalg.norm(X[g]@C-B[g], axis=1)/.06, 1); Y = X[g]*h[:, None]; q_ = h.sum()/W; C = np.linalg.solve(Y.T@X[g]+lam*q_, Y.T@B[g]+lam@SAME*q_).astype(F)
        for _ in range(3 if g.sum() > 300 else 0): o = lab(np.minimum(finish(shade(np.clip(rgb(X[g]@C), .002, 1)*ao[ok][g, None], n[g], v[g], sp[g], gl[g, 0])), 1)); C[0] += np.average(np.clip(im[g]-o, -.15, .15), 0, weights=w[g])          # and the same colours on the whole
        Cs.append([[round(float(v), 4) for v in r] for r in C.T]); say(k, f'part {l}: {g.sum()} points seen in the picture'+(f'; how far off: {m(A[ok][g], g):.3f}, now {m(X[g]@C, g):.3f}' if g.any() else ''))
    J = json.load(open(TINTS)) if os.path.exists(TINTS) else {}; J[str(k)] = Cs; open(TINTS, 'w', newline='\n').write('{\n'+',\n'.join(f' "{a}": {json.dumps(J[a])}' for a in sorted(J, key=int))+'\n}\n')
def even(A, n, l, k=.6):
    """the paint of a raw sculpt holds a soft light from the front, up on the left: its back is darker and bluer. What follows the direction of the surface is taken out again, part by part"""
    x, y, z = n.T; Y = np.stack([np.ones_like(x), x, y, z, x*y, y*z, x*z, x*x-z*z, 3*y*y-1], 1); B = A.copy()
    for i in np.unique(l):
        g = l == i
        if g.sum() < 3000: continue
        w = np.ones(g.sum(), F); lam = np.diag([0]+[.02*g.sum()]*8).astype(F)
        for _ in range(4): C = np.linalg.solve((Y[g]*w[:, None]).T@Y[g]+lam, (Y[g]*w[:, None]).T@A[g]); w = 1/np.maximum(np.abs(Y[g]@C-A[g])[:, 0]/.08, 1)
        f = Y[g]@C; d = np.quantile(f[:, 0], .6)-f[:, 0]; q = (np.average(f[:, 1:], 0, weights=w)-f[:, 1:]); B[g] += k*np.c_[np.clip(d, -.12, .28), np.clip(q, -.03, .03)]
    return B.astype(F)
def clean(L, z, have, bright=.09, dark=.14, size=70):
    """white specks and crumbs of dirt that the generator has left in the paint: small spots that stand out from everything round them sink into it"""
    G = fill(grid(z, L[:, None]), have)[..., 0]; g = np.clip(G*255, 0, 255).astype(np.uint8); m = cv2.GaussianBlur(cv2.medianBlur(g, 15).astype(F)/255, (0, 0), 1.); d = G-m; k = np.zeros_like(G)
    for q in (d > bright, d < -dark): n, lb, st, _ = cv2.connectedComponentsWithStats(q.astype(np.uint8), connectivity=8); k[(st[:, 4] < size)[lb] & q] = 1
    k = cv2.GaussianBlur(cv2.dilate(k, np.ones((3, 3), np.uint8)), (0, 0), .8); return (d*k).reshape(-1)[z['j']]
def parts(c, A, z): return np.asarray(c['parts'](A, z['at'].astype(F), np.linalg.norm(z['pos']@z['B']-z['at'], axis=1) > .02)).astype(int) if 'parts' in c else np.zeros(len(A), int)
def thrown(z, src, w, n=10, r0=.03):
    """the light that glowing places src (n, 3), w: how strong, throw on every place of the thing"""
    g = np.random.default_rng(5); p, q = z['pos'], nz(z['nor']/32767.).astype(F); P = (z['q']/32767*float(z['half'])+z['mid']).astype(F); sc = scene(P, z['I'][:int(z['own'])].astype(np.int32))[0]; o = np.zeros(len(p), F); w = w/w.sum()
    for _ in range(n): d = src[g.choice(len(src), len(p), p=w)]-p; r2 = (d*d).sum(1); r = np.sqrt(r2)+1e-9; d = d/r[:, None]; c = np.maximum((q*d).sum(1), 0)*.85+.15*(r < .1); a = np.nonzero(c > .01)[0]; i, t, *_ = cast(sc, p[a]+q[a]*.006, d[a], 9.); v = np.zeros(len(p), F); v[a] = (i < 0) | (t > r[a]-.012); o += v*c*.01/(r2+r0*r0)
    return o/n
def lid(z):
    """what closes a cut has no raw sculpt below it, its rays found something far away: it takes the colour of its surroundings"""
    from scipy.spatial import cKDTree
    p = (z['pos']@z['B']).astype(F); o = np.linalg.norm(p-z['at'], axis=1) > .03; o &= z['add'][:, 0] < .5 if len(z['add']) else True; g = np.flatnonzero(~o)[::5]
    if o.any(): n = g[cKDTree(p[g]).query(p[o], 24)[1]]; z['col'], z['at'] = z['col'].copy(), z['at'].copy(); z['col'][o] = z['col'][n].mean(1); z['at'][o] = p[o]
def colours(k, z, tint=True):
    """paint before its shadow (linear, and in OKLab), its shadow, what gives light, what shines, which way it looks"""
    c = T[k]; lid(z) if 'cut' in c else None; col = (z['col']/65535.).astype(F)**2; nor = nz(z['nor']/32767.).astype(F); at = z['at'].astype(F); ao = (z['ao']/65535.).astype(F); call = lambda n, d, A: c.get(n, d)(A, at) if callable(c.get(n, d)) else np.full(len(A), c.get(n, d), F); j = z['j']; have = np.zeros(PX*PX, bool); have[j] = True; have = have.reshape(PX, PX)
    if 'smooth' in c: q = Spot(at=at, n=nor@z['B'], c=gam(col), z=z, have=have); m = np.asarray(c['smooth'](q), F); nor, col, ao = nz(q.quiet(nor, m, .035)).astype(F), q.quiet(col, m, .035), q.quiet(ao, m, .035)
    R = lab(col); l = parts(c, R, z); A = even(R, nor@z['B'], l, c.get('even', .6)); A[:, 0] -= clean(A[:, 0], z, have)*c.get('clean', .85); A = c['tone'](A, at).astype(F) if 'tone' in c else A; shine = np.clip(np.maximum(call('metal', 0, A), call('gloss', .12, A)*.8), 0, 1); own = np.zeros(len(A), F); z['tinted'] = own > 1
    if tint and os.path.exists(TINTS):
        J = json.load(open(TINTS)).get(str(k))
        if J: X = terms(A); d = sum((X@np.array(m, F).T-A)*(l == i)[:, None] for i, m in enumerate(J)); q = np.array(c.get('like', (.9, .75)), F); q = q[l] if q.ndim > 1 else q[None]; A = A+d*q[:, [0, 1, 1]]
    q = Spot(c=gam(col), R=R, A=A, at=at, pos=z['pos'], n=nor@z['B'], open=ao, glass=None, wet=np.zeros(len(A), F), ring=np.zeros(len(A), F), metal=np.zeros(len(A), F), z=z, have=have)
    if 'over' in c and tint: A = q.A = c['over'](q).astype(F)
    if 'wear' in c and tint: k_, w, lo, hi, *m = c['wear']; A = q.A = mix(A, A*.35+w*.65, ss(lo, hi, q.soft(q.edge(), 1.2))*k_*(m[0](q) if m else 1)).astype(F)
    soft = cv2.GaussianBlur(fill(grid(z, ao[:, None]), have), (0, 0), 1.).reshape(-1)[j]; dark = .42+.58*soft; al = np.clip(rgb(A), .002, 1)*dark[:, None]; B = lab(al); B[:, 0] += .40*np.maximum(.30-B[:, 0], 0); B[:, 0] += .55*ss(.55, .92, -nor[:, 1])*np.maximum(.50-B[:, 0], 0)*(abs(z['rest'][2]) < 25); al = np.clip(rgb(B), .002, 1)          # dark, but never a black hole
    if 'light' in c:
        own, E = c['light'](q); own = np.clip(own, 0, 1).astype(F); z['tinted'] = np.full(len(own), True)
        if E is not None: k_ = ~np.isnan(E[:, 0]); al = np.where(k_[:, None], mix(al, np.clip(before(np.clip(rgb(np.nan_to_num(E)), 0, 1.2))/2, 0, 1), ss(.02, .30, own)), al); z['tinted'] = ~k_
    if q.glass is not None: shine = np.maximum(shine*(1-q.wet), q.glass)
    if tint and 'thrown' in c:
        on = own > .45; src = np.array(c['lamps'], F)@z['B'].T if 'lamps' in c else z['pos'][on]+nor[on]*.004
        if len(src) > 20 or 'lamps' in c: l = np.minimum(thrown(z, src, np.ones(len(src)) if 'lamps' in c else own[on].astype(float)), 3)*c['thrown']*(1-ss(.0, .5, own)); al = al+l[:, None]*np.clip(rgb(c['glow']), 0, None)*(.10+.9*al)*.45; al = al/np.maximum(1, al.max(1, keepdims=True)); own = np.maximum(own, np.minimum(.45, l*.30))
    if len(z['add']): m = z['add'][:, 0] > .5; al[m] = np.clip(before(np.clip(rgb(c['more_paint'](z['add'][m, 1:].astype(F))), 0, 1.2))/2, 0, 1); own[m] = 1; shine[m] = 0
    if 'bend' in c: nor = nz(nor+c['bend'](q)@z['B'].T).astype(F)
    return al, A, dark, own, shine, nor
def grid(z, v, bg=0): o = np.full((PX*PX,)+v.shape[1:], bg, F); o[z['j']] = v; return o.reshape((PX, PX)+v.shape[1:])
def rests(k, z): y, p, r = z['rest']; return y, T[k].get('lean', p), r          # how it rests on the page: as in its picture, or leaning less
def keen(T, n=6):
    """WebP keeps colour at half the size only. For a relief all three channels count alike: colour and brightness are chosen so that what comes out of the file again is as near as possible in all of them (a sixth truer at the same size)"""
    T = T.astype(F)-.5; CB, CR = np.array([0, -.344136, 1.772], F), np.array([1.402, -.714136, 0], F); up = lambda a: cv2.resize(a, None, fx=2, fy=2, interpolation=cv2.INTER_LINEAR); half = lambda a: cv2.resize(a, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); wide = lambda a: np.repeat(np.repeat(a, 2, 0), 2, 1)[..., None]; Y = T@np.array([.299, .587, .114], F); b, r = half((T[..., 2]-Y)/1.772), half((T[..., 0]-Y)/1.402)
    for _ in range(n): C = T-up(b)[..., None]*CB-up(r)[..., None]*CR; E = C-C.mean(-1, keepdims=True); b += half(E@CB)/(CB@CB)*.8; r += half(E@CR)/(CR@CR)*.8
    return np.clip((T-up(b)[..., None]*CB-up(r)[..., None]*CR).mean(-1)[..., None]+wide(b)*CB+wide(r)*CR+.5, 0, 255).astype(np.uint8)
def save(k, name, im, q=None, **o):
    from PIL import Image
    f = f'{TRY}/{k}{name}'; Image.fromarray(im).save(f, quality=q, method=6, **o); return os.path.getsize(f)
def paint(k):
    c = T[k]; z = np.load(f'{TRY}/{k}.npz'); z = {n: z[n] for n in z.files}; al, A, _, own, shine, nor = colours(k, z); have = np.zeros(PX*PX, bool); have[z['j']] = True; have = have.reshape(PX, PX)
    im = np.clip(gam(fill(grid(z, al), have))*255+.5, 0, 255).astype(np.uint8); n = fill(grid(z, nor), have); f = c.get('calm', .3); n = nz(n)*(1-f)+cv2.GaussianBlur(n, (0, 0), 3.)*f; n = keen(np.clip(nz(n)*127.5+128, 0, 255)); g = fill(grid(z, np.stack([shine, own, own*0], 1)), have); g = np.clip(cv2.resize(g, (512, 512), interpolation=cv2.INTER_AREA)*255+.5, 0, 255).astype(np.uint8); g[..., 2] = 0
    b = [save(k, '.webp', im, 84), save(k, 'n.webp', n, 78), save(k, 'g.webp', g, 80)]
    I = z['I']; q = z['q']; U = np.round(z['U']*65535).astype(np.uint16); raw = np.c_[q, np.zeros(len(q), np.int16)].tobytes()+U.tobytes()+I.astype(np.uint16).tobytes(); y = gzip.compress(raw, 9, mtime=0); open(f'{TRY}/{k}.bin.gz', 'wb').write(y)
    box = np.ptp(q.astype(float), 0)/32767; G = mid = None; lit = own > (.5 if (own > .5).sum() > 50 else .3)
    if 'glow' in c and lit.sum() > 50: G = [round(float(v), 3) for v in np.clip(rgb(c['glow']), 0, 1)]; mid = [round(float(v), 3) for v in (np.average(z['pos'][lit], 0, own[lit])-z['mid'])/float(z['half'])]
    json.dump(dict(name=c['name'], n=len(q), t=int(I.size), size=[round(float(v), 4) for v in box], rest=[round(float(v), 2) for v in rests(k, z)], glow=G, at=mid), open(f'{TRY}/{k}.json', 'w')); say(k, c['name'], 'kB: shape', len(y)//1024, 'paint', b[0]//1024, 'relief', b[1]//1024, 'gleam', b[2]//1024, '= ', (sum(b)+len(y))//1024)
def pack():
    """everything into assets/goods: first beside the old files, then all of them change places at once, the list last. A file that somebody is just reading cannot be replaced on Windows: wait a moment, then write into it"""
    os.makedirs(SITE, exist_ok=True); L, W = [], []
    for k in range(24):
        f = f'{TRY}/{k}.json'
        if not os.path.exists(f): L.append(dict(name=T[k]['name'], n=0, t=0, size=[2, 2, 2], rest=[float(v) for v in T[k]['view']], glow=None, at=None)); continue
        L.append(json.load(open(f))); W += [(f'{k}{e}', open(f'{TRY}/{k}{e}', 'rb').read()) for e in ('.bin.gz', '.webp', 'n.webp', 'g.webp')]
    W.append(('goods.json', ('{ "v": 3, "things": [\n'+',\n'.join('  '+json.dumps(e, ensure_ascii=False) for e in L)+'\n] }\n').encode()))
    for n, b in W: open(f'{SITE}/{n}.new', 'wb').write(b)
    for n, b in W:
        for t in range(9):
            try: os.replace(f'{SITE}/{n}.new', f'{SITE}/{n}'); break
            except PermissionError: time.sleep(.25)
        else: open(f'{SITE}/{n}', 'wb').write(b); os.remove(f'{SITE}/{n}.new'); say(n, 'was held open by somebody: written over in its place')
    say(sum(1 for e in L if e['n']), 'things,', sum(len(b) for _, b in W)//1024, 'kB')

# ================================================================================ pictures to judge by: the light of the page (THING in js/goods.js), by rays
LAMP, BACK, SIDE = (nz(np.array(v, F)) for v in ((-.62, .64, .46), (.80, .26, -.54), (.88, .20, .10))); WARM, COLD, SKY, GROUND = (np.array(v, F) for v in ((2.70, 2.22, 1.62), (.42, .60, .95), (.34, .37, .46), (.17, .14, .13)))
def shade(al, n, v, sp, gl):
    nv = np.maximum((n*v).sum(-1), 0); r = 2*(n*v).sum(-1, keepdims=True)*n-v; nh = np.maximum((n*nz(LAMP+v)).sum(-1), 0); up = (n[..., 1:2]*.5+.5); c = al*(GROUND+(SKY-GROUND)*up+WARM*.95*ss(-.22, 1, n@LAMP)[..., None])
    c = c+((sp*(1.25*nh**(10+60*sp)+.55*sp*ss(.45, .92, r@LAMP)))[..., None]*WARM+(.30*sp*sp*ss(.55, .95, r@SIDE))[..., None]*COLD)*(1+(al*2.4-1)*.65)
    c = c+((1-np.clip(nv, 0, 1))**2.6*ss(-.15, .75, n@BACK))[..., None]*COLD*(.15+al*2.25); return c+(al*2-c)*gl[..., None]
def turned(yaw, pitch, roll):
    """a place p of the thing is seen at Rz(roll) Rx(pitch) Ry(yaw) p: x right, y up, z towards the eye"""
    a, b, c = np.radians([yaw, pitch, roll]); s, k = np.sin, np.cos; return np.array([[k(c), -s(c), 0], [s(c), k(c), 0], [0, 0, 1]])@np.array([[1, 0, 0], [0, k(b), -s(b)], [0, s(b), k(b)]])@np.array([[k(a), 0, s(a)], [0, 1, 0], [-s(a), 0, k(a)]])
def bilinear(im, uv): h, w = im.shape[:2]; x, y = uv[:, 0]*w-.5, uv[:, 1]*h-.5; a, b = np.floor(x).astype(int), np.floor(y).astype(int); f, g = (x-a)[:, None].astype(F), (y-b)[:, None].astype(F); q = lambda i, j: im[np.clip(j, 0, h-1), np.clip(i, 0, w-1)]; return (q(a, b)*(1-f)+q(a+1, b)*f)*(1-g)+(q(a, b+1)*(1-f)+q(a+1, b+1)*f)*g
class Good:
    """a finished thing, read back from its files, as the page gets it"""
    def __init__(s, k):
        d = TRY; s.j = json.load(open(f'{d}/{k}.json')); n, t = s.j['n'], s.j['t']; b = gzip.decompress(open(f'{d}/{k}.bin.gz', 'rb').read()); assert len(b) == n*12+t*2; s.P = np.frombuffer(b, np.int16, n*4, 0).reshape(-1, 4)[:, :3].astype(F)/32767; s.U = np.frombuffer(b, np.uint16, n*2, n*8).reshape(-1, 2).astype(F)/65535; s.I = np.frombuffer(b, np.uint16, t, n*12).reshape(-1, 3).astype(np.int32); a, w = np.unique(s.P, axis=0, return_inverse=True); w = w.reshape(-1); s.N = smooth_dirs(a, w[s.I])[w]
        r = lambda e: cv2.imread(f'{d}/{k}{e}.webp')[..., ::-1]; s.al = lin(r('')/255.); s.n = r('n').astype(F)/127.5-1; s.g = r('g').astype(F)/255; s.scene, s.mesh = scene(s.P, s.I); s.rest = s.j['rest']
    def at(s, i, u, v, bare=False):
        f = s.I[i]; w = np.stack([1-u-v, u, v], 1)[..., None]; uv = (s.U[f]*w).sum(1); a, b, c = (s.P[f[:, j]] for j in range(3)); face = np.cross(b-a, c-a)
        if bare: return np.full((len(i), 3), .30, F), nz((s.N[f]*w).sum(1)), np.full(len(i), .1, F), np.zeros(len(i), F), face
        g = bilinear(s.g, uv); return bilinear(s.al, uv), nz(bilinear(s.n, uv)), g[:, 0], g[:, 1], face
class Dense:
    """the raw sculpt in the same light, moved into the frame of the finished one"""
    def __init__(s, raw, mid, half): s.r = raw; s.P = (raw.P-mid)/half; s.scene, s.mesh = scene(s.P, raw.I)
    def at(s, i, u, v, bare=False): f = s.r.I[i]; w = np.stack([1-u-v, u, v], 1)[..., None]; a, b, c = (s.P[f[:, j]] for j in range(3)); return s.r.tap((s.r.U[f]*w).sum(1)), nz((s.r.N[f]*w).sum(1)), np.full(len(i), .3, F), np.zeros(len(i), F), np.cross(b-a, c-a)
def page(h, w):
    """the card in the shop behind the thing: a violet glow that dies away"""
    y, x = np.mgrid[:h, :w]; r = np.hypot((x+.5)/w-.5, (y+.5)/h-.5)*2/1.25; a, b, c = (np.array(v, F)/255 for v in ((87, 80, 119), (42, 37, 64), (20, 17, 30))); k = np.clip(r/.55, 0, 1)[..., None]; q = np.clip((r-.55)/.45, 0, 1)[..., None]; return a+(b-a)*k+(c-b)*q
def draw(o, M, px, size=1.12, bare=False, mid=(0, 0), fine=3, bg=None, holes=False):
    """o: Good or Dense, M: how it is turned, size: half the width of the picture in half measures of the thing. holes: what shows its inside (the page draws only front faces) in red"""
    R = px*fine; g = (np.arange(R)+.5)/R*2-1; X, Y = np.meshgrid(g*size+mid[0], -g*size+mid[1]); eye = np.array([0, 0, 12.]); d = nz(np.stack([X, Y, np.zeros_like(X)], -1).reshape(-1, 3)-eye).astype(F); e = np.repeat((eye@M)[None], len(d), 0).astype(F); w = (d@M).astype(F); i, t, u, v = cast(o.scene, e, w, 99.); on = np.nonzero(i >= 0)[0]; back = np.zeros(len(d), bool)
    al, n, sp, gl, face = o.at(i[on], u[on], v[on], bare); inside = (face*w[on]).sum(1) > 0; back[on] = inside
    for _ in range(4):          # front faces only: go on through whatever shows its back
        b = np.nonzero(inside)[0]
        if not len(b): break
        q = on[b]; e2 = e[q]+w[q]*(t[q]+1e-4)[:, None]; i2, t2, u2, v2 = cast(o.scene, e2, w[q], 99.); t[q] += t2+1e-4; h = i2 >= 0; r = o.at(np.maximum(i2, 0), u2, v2, bare); al[b], n[b], sp[b], gl[b] = r[0], r[1], r[2], r[3]; al[b[~h]] = -1; inside[b] = h & ((r[4]*w[q]).sum(1) > 0)
    n = n@M.T.astype(F); c = finish(shade(al, n, -d[on], sp, gl)); f = lin(page(px, px) if bg is None else bg)[..., None, :].repeat(fine*fine, 2).reshape(px, px, fine, fine, 3).swapaxes(1, 2).reshape(-1, 3); ok = al[:, 0] >= 0; f[on[ok]] = np.minimum(c[ok], 1)
    if holes: f[back] = (1, 0, 0)
    return (gam(f.reshape(px, fine, px, fine, 3).mean((1, 3)))*255+.5).astype(np.uint8), int(back.sum())
def rest(o, turn=0, lean=0): y, p, r = o['rest'] if isinstance(o, dict) else o; return turned(turn-y, p+lean, r)
def word(im, t, x=6, y=18): cv2.putText(im, t, (x, y), 0, .5, (255, 235, 150), 1, cv2.LINE_AA); return im
def icon(k, px): im = cv2.imread(f'{ICONS}/out/{k:02d}.png'); return np.zeros((px, px, 3), np.uint8) if im is None else cv2.resize(im[..., ::-1], (px, px), interpolation=cv2.INTER_AREA)
def reach(o, M):
    """half the width of a picture that just holds the thing in this view, and its middle"""
    q = o.P[::max(1, len(o.P)//4000)]@M.T; lo, hi = q[:, :2].min(0), q[:, :2].max(0); return float((hi-lo).max()/2*1.06), (lo+hi)/2
TURNS = (0, 45, 90, 135, 180, 225, 270, 315)
def raws(k, s=None):
    """the raw sculpt from the same sides, kept for later: only here it has to be read again"""
    z = np.load(f'{TRY}/{k}.npz'); s = s or Raw(k); o = Dense(s, z['mid'], float(z['half'])); v = rests(k, z); M = rest(v); size, mid = reach(o, M); L = [draw(o, M, 512, size, mid=mid)[0]]+[draw(o, rest(v, t), 230)[0] for t in TURNS]; np.savez(f'{TRY}/{k}_raw.npz', near=L[0], small=np.stack(L[1:])); say('raw pictures')
def look(k):
    o = Good(k); v = o.rest; M = rest(v); size, mid = reach(o, M); a = draw(o, M, 512, size, mid=mid)[0]; r = np.load(f'{TRY}/{k}_raw.npz') if os.path.exists(f'{TRY}/{k}_raw.npz') else None; top = [word(icon(k, 512).copy(), 'in the shop'), word(a, f'{k} ours'), word(r['near'].copy(), 'raw') if r is not None else a*0]
    H = []; row = lambda L: np.hstack(L); rows = [np.hstack(top+[np.vstack([draw(o, rest(v, 0, l), 256)[0] for l in (-35, 35)])])]; w = rows[0].shape[1]; fit = lambda L: cv2.copyMakeBorder(row(L), 0, 0, 0, w-row(L).shape[1], cv2.BORDER_CONSTANT)
    rows.append(fit([word(draw(o, rest(v, t), 230)[0], f'{t}') for t in TURNS[:7]])); rows += [fit(list(r['small'][:7]))] if r is not None else []
    for l, tt in ((0, TURNS[:7]), (-40, (20, 110, 200, 290)), (50, (65, 155, 245))):
        L = [draw(o, rest(v, t, l), 230, bare=True, holes=True) for t in tt]; H += [n for _, n in L]
        if l == 0: rows.append(fit([word(i, f'{n}' if n else '') for i, n in L]))
    im = np.vstack(rows); cv2.imwrite(f'{TRY}/{k}_look.jpg', im[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 91]); say(k, T[k]['name'], 'pictures', im.shape, 'small points that show an inside:', H)
def sheet():
    A, B = [], []
    for k in range(24):
        if not os.path.exists(f'{TRY}/{k}.json'): im = np.zeros((420, 420, 3), np.uint8)
        else: o = Good(k); M = rest(o.rest); size, mid = reach(o, M); im = draw(o, M, 420, size, mid=mid, fine=2)[0]
        A.append(word(im.copy(), f'{k} {T[k]["name"]}')); B.append(np.hstack([icon(k, 300), cv2.resize(im, (300, 300), interpolation=cv2.INTER_AREA)]))
    g = lambda L, n: np.vstack([np.hstack(L[i:i+n]) for i in range(0, 24, n)]); cv2.imwrite(f'{TRY}/all24.jpg', g(A, 6)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 90]); cv2.imwrite(f'{TRY}/all24_icons.jpg', g(B, 4)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 90]); say('sheets')

if __name__ == '__main__':
    what, A = (sys.argv[1:] or [''])[0], sys.argv[2:]; K = list(range(24)) if 'all' in A else [int(a) for a in A]
    if what not in ('make', 'carry', 'match', 'paint', 'look', 'raw', 'sheet', 'pack'): print(__doc__)
    if what == 'pack': pack()
    for k in K:
        s = carry(k) if what in ('carry', 'make') else None
        if what in ('match', 'make') and ICONS: match(k)
        if what in ('match', 'paint', 'make'): paint(k)
        if what == 'raw' or what == 'make' and not os.path.exists(f'{TRY}/{k}_raw.npz'): raws(k, s)
        if what in ('look', 'match', 'paint', 'make'): look(k)
    if what == 'sheet': sheet()
