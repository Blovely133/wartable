"""The tone of the paint. Takes the finished pictures of the fighters, the buildings, the woods and the ground and makes them older, quieter and heavier, by rules instead of by hand.

Why: since 24 December 2026 the players want less of a cartoon and more of the worn, earthy look of Dota 2. Ideas, shapes, sizes and names
stay. What moves is the finish: colour only where it means something (magic, crystals, eyes, the two sides), everything else worn stone, old wood, linen, leather and dull metal. The other half of the
same step is in the shaders (finish, PALETTE, keyCol in js/gfx.js and js/world.js, FS in js/actors.js, BUILDS in js/field.js). The two were measured together, so do not take one without the other.

    python tools/art/tone.py                   everything that has a rule
    python tools/art/tone.py zeus builds       only these
    python tools/art/tone.py -n zeus           changes nothing in the game: writes the untouched and the new picture into WARTABLE_TMP/tone, to look at
    python tools/art/tone.py -c                only says which pictures wear their tone and which are still as they were painted

When: after every `pack.py <name>` and `squash.py` for a figure with a rule, and after `packworld.py`. Those write the picture as it was painted, bright as before. tests/paint.mjs notices a figure that
lost its tone. Then take again what is photographed from the paint: tools/dev/maps.mjs (ground, woods), portraits.mjs, pieces.mjs and share.mjs (figures).

It never adds up. A rule only ever reads the untouched picture:
- a figure's own paint out of its finished model (WARTABLE_ART/out/<name>.pkl, never changed here), if it is the paint the game shows. The stamp `paint` in actors.json decides that.
- everything else, and a figure whose model is not at hand, out of git: tools/art/tone.json knows for every picture which one it was made from (its number in git) and what came out (the stamp of the .webp).
  A picture with another stamp has been packed anew, so it is untouched itself and becomes the new source. It has to be in git first (`git add` is enough), or the untouched one would be lost.
Run twice in a row it writes the same files, byte for byte.

Needs what pack.py needs: ARM's astcenc (ASTCENC=...), WARTABLE_ART for the finished models, WARTABLE_ASSETS when the pictures belong into another copy of the game (paths.py has the list).
Everybody together takes about a quarter of an hour on a busy computer and at most about 1 GB. Works in a folder of its own below WARTABLE_TMP, so it may run beside pack.py.

The rules use Lab as in a colour picker: L brightness 0 to 100, C strength of colour, H hue in degrees. Three rules hold for whoever adds a fighter:
- Every material has three tones, dark, middle and light. The old paint decides which place gets which, so the drawing stays; only the steps are new.
- Every fighter keeps one large part below L 22 and one above L 45. A first version of these rules was prettier and wrong: enemies could be told from the ground worse than before.
- Colour strong enough to be noticed (C above 40) covers less than a tenth of anybody.
Left as painted because they already are what the player wants: Solenne, Garrun, Sable, the thorn boar, Mossback, the badger knight and the hexer. New ground, woods or buildings can be painted in the
right tone from the start. Then this must not run over them as well: write the numbers of their layers into ASIS, or, when the whole map of the ground is painted anew, take `macro` out of LAND.
"""
import paths as _P
import cv2, functools, gzip, hashlib, json, numpy as np, os, pickle, shutil, subprocess, sys, zlib
from scipy import ndimage as ndi
sys.path.insert(0, _P.ART); cv2.setNumThreads(2); F = np.float32
ASSETS = os.environ.get('WARTABLE_ASSETS', _P.SITE+'/assets').replace('\\', '/'); FP = ASSETS+'/fp'; BOOK = _P.ART+'/tone.json'

# ---------------------------------------------------------------- colour and noise
lin = lambda x: np.where(x > .04045, ((x+.055)/1.055)**2.4, x/12.92)
srgb = lambda x: np.where(x > .0031308, 1.055*np.maximum(x, 1e-9)**(1/2.4)-.055, x*12.92)
smooth = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((np.asarray(x, F)-a)/(b-a), 0, 1))
tolab = lambda rgb: cv2.cvtColor(rgb.astype(F)/255, cv2.COLOR_RGB2LAB)
def torgb(L, a, b): return np.clip(cv2.cvtColor(np.dstack([np.clip(L, 0, 100), a, b]).astype(F), cv2.COLOR_LAB2RGB), 0, 1)
u8 = lambda x: np.uint8(np.clip(x*255+.5, 0, 255))
hexlab = lambda h: tolab(np.uint8([[[int(h[i:i+2], 16) for i in (1, 3, 5)]]]))[0, 0]
def wrap(x, f, q=128, tiled=True):
    """runs a filter over a picture that repeats, so that no seam appears at its edge"""
    return f(np.pad(x, ((q, q), (q, q))+((0, 0),)*(x.ndim-2), mode='wrap' if tiled else 'reflect'))[q:-q, q:-q]
def blur(x, r, tiled=True): return wrap(x, lambda y: cv2.GaussianBlur(y, (0, 0), r), max(8, int(r*3)+2), tiled)
round_ = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n | 1, n | 1))
def close_(L, n): return wrap(L, lambda y: cv2.morphologyEx(y, cv2.MORPH_CLOSE, round_(n)), n+8)
def open_(L, n): return wrap(L, lambda y: cv2.morphologyEx(y, cv2.MORPH_OPEN, round_(n)), n+8)
def noise(h, w, cell, seed):
    """soft noise, 0 to 1, that repeats with the picture. cell: how high and wide one spot is"""
    r = np.random.default_rng(seed); n = (max(2, round(h/cell[0])), max(2, round(w/cell[1]))); g = np.pad(r.random(n, dtype=F), 2, mode='wrap'); H, W = round(h*(n[0]+4)/n[0]), round(w*(n[1]+4)/n[1])
    b = cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC); y, x = (H-h)//2, (W-w)//2; return np.clip(b[y:y+h, x:x+w], 0, 1)
def n3(p, seed=1):
    """noise in space, 0 to 1: no seams between the pieces of a figure's picture. p: points in metres, divided by the size of a grain"""
    k = max(1, (1 << 18)*3*len(p)//max(p.size, 1))
    if len(p) > k: return np.concatenate([n3(p[i:i+k], seed) for i in range(0, len(p), k)])          # in strips, or it takes gigabytes
    i = np.floor(p).astype(np.int64); f = (p-i).astype(F); f = f*f*(3-2*f); r = 0
    for k in range(8):
        d = np.array([k & 1, k >> 1 & 1, k >> 2 & 1]); q = i+d; h = (q[..., 0]*374761393+q[..., 1]*668265263+q[..., 2]*2147483647+seed*1274126177) & 0xffffffff
        h = ((h ^ (h >> 13))*1274126177) & 0xffffffff; h = (h ^ (h >> 16)) & 0xffff; r = r+(h.astype(F)/65535)*np.prod(np.where(d == 1, f, 1-f), -1)
    return r
def same_light(new, old, keep=1.):
    """on the whole as bright as before: the shaders count on it. keep: how far it is brought back"""
    m = lambda x: float((lin(x)@np.array([.2126, .7152, .0722])).mean()); g = 1+keep*(m(old.astype(np.float64)/255)/max(m(new.astype(np.float64)), 1e-4)-1); return srgb(lin(new.astype(np.float64))*g)

# ---------------------------------------------------------------- ground (tiles.webp): one calm contrast for each kind, no blue pebbles, no shining straws
def calm(q, up, down, big=22, keep=1., grey=0., tint=1.):
    """what stands out from its surroundings by more than a little is held back. up: how many L a light spot may keep, down: how many a dark one. grey: how much of its colour a spot loses"""
    L = tolab(q[..., :3]); l = L[..., 0]; m = blur(l, big); d = l-m; s = lambda x, k: k*np.tanh(x/k); d2 = np.where(d > 0, s(d, up), s(d, down)); f = (1-grey*smooth(up*.6, up*1.8, np.abs(d)))*tint; am, bm = blur(L[..., 1], big), blur(L[..., 2], big)
    return same_light(torgb(m+d2, am+(L[..., 1]-am)*f, bm+(L[..., 2]-bm)*f), q[..., :3], keep)
def paving(q, joint=.75, slabs=7., seed=1):
    """slabs: joints `joint` as bright as the stone beside them instead of black, filled with earth and a little moss, uneven, here and there closed; no white rim round each slab; slabs differ by at most `slabs` L; soft dirt"""
    L = tolab(q[..., :3]); l = L[..., 0]; sz = l.shape; stone = blur(open_(close_(l, 45), 31), 7); j = np.maximum(smooth(8, 20, blur(stone, 2)-l)*smooth(-2, 3, -L[..., 1]), smooth(.42, .20, q[..., 3].astype(F)/255))
    e = open_(l, 15); l2 = l-.9*smooth(2, 9, l-e)*(l-blur(e, 2)); l2 = l2*(1-j)+stone*j; wide = blur(l2, 70); mid = blur(l2, 11)
    n = noise(*sz, (30, 30), seed)*.6+noise(*sz, (9, 9), seed+1)*.4; dirt = smooth(.50, .85, noise(*sz, (170, 170), seed+2)*.6+noise(*sz, (50, 50), seed+3)*.4); body = wide+slabs*np.tanh((mid-wide)/slabs*.8)+(l2-mid)*.40-7*dirt+(noise(*sz, (5, 5), seed+4)-.5)*3
    open_j = j*smooth(.18, .50, noise(*sz, (110, 110), seed+5)*.7+noise(*sz, (28, 28), seed+6)*.3); f = joint+(n-.5)*.22; ls = body*(1-open_j)+open_j*body*f; a = L[..., 1]*(1-open_j)*.8+open_j*(-1.2-1.6*n); b = L[..., 2]*(1-open_j)*.8+open_j*(4+4*n)+dirt*2
    return same_light(torgb(ls, a, b), q[..., :3])
def tiles(img):
    """layers: grass, earth, sunny paving, dusky paving, pebbles, litter, cliff"""
    S = 1024; o = img.copy(); lay = lambda i: img[i*S:i*S+S]
    def put(i, q): o[i*S:i*S+S, :, :3] = u8(q)
    put(0, calm(lay(0), 13, 13)); put(1, calm(lay(1), 7, 8, grey=.5, tint=.40)); put(4, calm(lay(4), 9, 9, grey=.3, tint=.55)); put(5, calm(lay(5), 8, 9, grey=.35)); put(6, calm(lay(6), 9, 10))
    put(2, paving(lay(2), seed=21)); put(3, paving(lay(3), joint=.72, slabs=7., seed=31)); return o

# ---------------------------------------------------------------- the painted map of the land (macro.webp)
GROUND = dict(road=.78, green=.86, dusk=.58,                                                                       # how much colour stays
              paleTint=(1.05, 1.05, 1.10), roadTint=(.92, 1.13, 1.03), greenTint=(1.08, 1.11, .87), duskTint=(.98, 1.02, 1.12),
              down=1.5, pave=.30, rune=1.15, glow=1.25)                                                            # light places lose more than dark ones; the pale paving of the sunny home a third; circles of runes gain
def macro(img, splat, E=GROUND):
    """by day the road loses its orange and the green its poison, the dusk side turns blue grey, and all of it darker: the ground is the stage, whoever stands on it is seen first. Worked into the
    picture and not into the shader, so a headset calculates nothing for it. splat: what lies where, blue is paving"""
    h, w = img.shape[:2]; z, x = np.mgrid[0:h, 0:w].astype(F); du = smooth(-7, 7, ((x+.5)/w-(z+.5)/h)*105*.7071)[..., None]; c = lin(img[..., :3].astype(F)/255).astype(F); l = (c@np.array([.2126, .7152, .0722], F))[..., None]
    k = (c[..., 1:2]-c[..., 0:1])/(l+.001); g = smooth(-.2, .05, k); mix = lambda a, b, t: a*(1-t)+b*t; v = lambda n: np.array(E[n], F)
    q = mix(l, c, mix(mix(E['road'], E['green'], g), E['dusk'], du))*mix(mix(mix(v('paleTint'), v('roadTint'), smooth(.3, .7, -k)), v('greenTint'), g), v('duskTint'), du)/(1+l*E['down'])
    q = mix(q, mix(c, c*E['glow']-l*(E['glow']-1), du)*E['rune'], np.maximum(smooth(1.1, 1.9, (c[..., 2:3]-c[..., 1:2])/(l+.001)), smooth(.42, .54, c[..., 0:1]-c[..., 2:3])))          # runes stay what they are
    p = cv2.resize(splat, (w, h), interpolation=cv2.INTER_LINEAR)[..., 2].astype(F)/255; q = q*(1-E['pave']*p*(1-du[..., 0]))[..., None]; o = img.copy(); o[..., :3] = u8(srgb(np.clip(q, 0, 1))); return o

# ---------------------------------------------------------------- the woods (nature.webp)
def patched(q, below=15, n=21):
    """covers the black holes of the twisted bark with other places of the same picture, each with the one that suits it best. The grain runs up and down, so only the seam sideways has to be soft"""
    q = q.astype(F).copy(); h, w = q.shape[:2]
    for _ in range(2):
        l = tolab(np.uint8(q[..., :3]))[..., 0]; hole = np.uint8(close_(l, n) < below); hole = np.uint8(wrap(hole.astype(F), lambda y: cv2.dilate(y, np.ones((51, 27), np.uint8)), 64) > .5); k, lab = cv2.connectedComponents(hole)
        for i in range(1, k):
            m = np.uint8(lab == i)
            if m.sum() < 60: continue
            r = np.random.default_rng(i); best = None; ring = np.uint8(wrap(m.astype(F), lambda y: cv2.dilate(y, np.ones((41, 41), np.uint8)), 48) > .5)-m
            for _t in range(60):
                dy, dx = int(r.integers(h)), int(r.integers(w)); s_ = np.roll(l, (dy, dx), (0, 1)); e = np.abs(s_-l)[ring > 0].mean()+2.2*np.maximum(26-s_[m > 0], 0).mean()
                if best is None or e < best[0]: best = (e, dy, dx)
            soft = np.clip(wrap(m.astype(F), lambda y: cv2.GaussianBlur(cv2.dilate(y, np.ones((21, 9), np.uint8)), (0, 0), 7, sigmaY=12), 64)*1.5, 0, 1)[..., None]; q = q*(1-soft)+np.roll(q, best[1:], (0, 1))*soft
    return np.uint8(np.clip(q+.5, 0, 255))
def seamless(q, n=4, reach=70):
    """the old bark has a thin discoloured line where it repeats from top to bottom. The rows beside it are joined anew, and what is left of the step is spread over a hand's breadth"""
    m = q.shape[0]//2; q = np.roll(q.astype(F), m, 0); d = cv2.blur((q[m+n]-q[m-1-n])[None], (5, 1))[0]
    for k in range(reach): f = .5*(1-k/reach)**2; q[m-1-n-k] += d*f; q[m+n+k] -= d*f
    a, b = q[m-1-n].copy(), q[m+n].copy()
    for k in range(2*n): t = (k+1)/(2*n+1); q[m-n+k] = a*(1-t)+b*t
    return np.uint8(np.clip(np.roll(q, -m, 0)+.5, 0, 255))
def folds(src, cols, lum, flip=False, roll=(0, 0), rep=1, seed=1, fine=1.6):
    """bark in long soft folds instead of cobbles with black joints, taken from the twisted bark of the dusk side, which has them already (src: that picture after patched and seamless). cols: dark, middle, light. lum: the L of the darkest 3 %, the
    middle and the lightest 3 %. rep: how often it repeats across, so narrower folds"""
    q = src.copy()
    if rep > 1: q = np.hstack([cv2.resize(q, (q.shape[1]//rep, q.shape[0]), interpolation=cv2.INTER_AREA)]*rep)
    if flip: q = q[:, ::-1]
    q = np.roll(q, roll, (0, 1)); L = tolab(q[..., :3]); l = L[..., 0]; e = open_(l, 9); l = l-.6*smooth(3, 10, l-e)*(l-blur(e, 1.6))          # the drawn bright rims go
    p = np.percentile(l, (3, 50, 97)); l = np.interp(l, (0, p[0], p[1], p[2], 100), (lum[0]-5, lum[0], lum[1], lum[2], lum[2]+10)).astype(F)
    l += fine*((noise(*l.shape, (90, 3), seed)-.5)*1.2+(noise(*l.shape, (34, 6), seed+1)-.5)*.8+(noise(*l.shape, (300, 170), seed+2)-.5)*2.2)
    c = np.array([hexlab(h) for h in cols], F); a = np.interp(l, c[:, 0], c[:, 1]); b = np.interp(l, c[:, 0], c[:, 2]); m = np.median(L[..., 1:], (0, 1)); a += (L[..., 1]-m[0])*.25; b += (L[..., 2]-m[1])*.25
    o = q.copy(); o[..., :3] = u8(torgb(l, a, b)); return o
def sprays(cells, n, scale, seed, size=512, cover=1.0):
    """one card of leaves out of many small sprays: the old rosettes, shrunk, laid one over the other from the rim to the middle with gaps between, so that the card keeps its outline while its leaves become
    small and its edge ragged. cells: the pictures the small ones are taken from"""
    r = np.random.default_rng(seed); S = size; out = np.zeros((S, S, 4), F); K = [(np.sqrt((i+.35)/n), i*2.39996+r.uniform(-.3, .3)) for i in range(n)]          # places like the seeds of a sunflower
    for rr, an in sorted(K, key=lambda k: -k[0]):
        c = cells[r.integers(len(cells))]; w = int(S*scale*r.uniform(.78, 1.2)); q = cv2.resize(c, (w, w), interpolation=cv2.INTER_AREA).astype(F); q[..., :3] *= q[..., 3:]/255.; p = int(w*.25); q = np.pad(q, ((p, p), (p, p), (0, 0))); w += 2*p
        turn = np.degrees(an)-90+r.uniform(-30, 30); q = cv2.warpAffine(q, cv2.getRotationMatrix2D((w/2, w/2), 180-turn, 1.), (w, w), flags=cv2.INTER_LINEAR); R = (S/2-w*.30)*cover*rr; x, y = S/2+R*np.cos(an), S/2+R*np.sin(an)*.97; x0, y0 = int(x-w/2), int(y-w/2)
        a0, b0, a1, b1 = max(0, x0), max(0, y0), min(S, x0+w), min(S, y0+w); q = q[b0-y0:b1-y0, a0-x0:a1-x0]; al = q[..., 3:]/255.; under = out[b0:b1, a0:a1]
        light = (1.16-.36*y/S)*(1.08-.22*rr)*r.uniform(.84, 1.12); sh = cv2.GaussianBlur(al[..., 0], (0, 0), 6)[..., None]; under[..., :3] *= 1-.55*sh*(1-al); out[b0:b1, a0:a1] = np.dstack([q[..., :3]*light+under[..., :3]*(1-al), q[..., 3:]+under[..., 3:]*(1-al)])
    a = out[..., 3:]/255.; o = out.copy(); o[..., :3] = np.where(a > .02, out[..., :3]/np.maximum(a, .02), 0); return o
def bleed(q):
    """colour under the clear parts, or the small copies of the picture get dark rims"""
    a = (q[..., 3] > 100).astype(F); c = q[..., :3]*a[..., None]; w = a.copy()
    for s in (2, 5, 12, 30, 80): k = cv2.GaussianBlur(a, (0, 0), s); m = cv2.GaussianBlur(q[..., :3]*a[..., None], (0, 0), s); f = (w < .5) & (k > .004); c[f] = m[f]/k[f][:, None]; w[f] = 1
    c[w < .5] = (q[..., :3]*a[..., None]).sum((0, 1))/max(a.sum(), 1); o = q.copy(); o[..., :3] = c; return o
def nature(img):
    """layers: 0 to 2 bark (oak, dusk, fir), 3 broad leaves, 4 long leaves, 5 boughs of a fir, 6 flowers and mushrooms, 7 rock, 8 the leaves behind the leaves, 9 needles. 5, 7 and 9 stay"""
    S, H = 1024, 512; o = img.copy(); lay = lambda i: img[i*S:i*S+S]; P = seamless(patched(lay(1))); quarter = ((0, 0), (0, 1), (1, 0))
    o[0:S] = folds(P, ('#2c2723', '#57493f', '#8b8174'), (19, 33, 51), flip=True, roll=(211, 317), seed=3)
    o[S:2*S] = folds(P, ('#221f27', '#443c46', '#7b7a88'), (13, 27, 46), seed=5)
    o[2*S:3*S] = folds(P, ('#2b211e', '#523d35', '#80695c'), (16, 28, 43), roll=(500, 130), rep=2, seed=7)
    for i, n, sc in ((3, 16, .31), (4, 15, .32)):          # leaves a third as large. The fourth card (fern, hanging moss) stays
        q = lay(i).astype(F).copy(); C = [q[a*H:a*H+H, b*H:b*H+H].copy() for a, b in quarter]
        for t, (a, b) in enumerate(quarter):
            c = sprays(C, n, sc, i*7+t*13+n); was, now = C[t][C[t][..., 3] > 128][:, 0].mean(), c[c[..., 3] > 128][:, 0].mean(); c[..., :3] *= was/max(now, 1); q[a*H:a*H+H, b*H:b*H+H] = bleed(c)
        o[i*S:i*S+S] = np.uint8(np.clip(q+.5, 0, 255))
    k = 3; q = lay(8); s = np.tile(cv2.resize(q, (S//k, S//k), interpolation=cv2.INTER_AREA), (k, k, 1)); s = cv2.resize(s, (S, S), interpolation=cv2.INTER_CUBIC).astype(F); big = blur(q[..., 0].astype(F), 60); s[..., :3] *= (big/big.mean())[..., None]**.8; o[8*S:9*S] = np.uint8(np.clip(s+.5, 0, 255))          # the cover of leaves three times finer
    # layer 6: the flower no bigger than a hand and quieter, the cap of the mushroom dark with a glowing rim and without dots, its stalk greyer, the single leaf olive
    q = lay(6).astype(F).copy(); f = q[:H, :H].copy(); f[..., :3] *= f[..., 3:]/255; z = int(H*.5); f = cv2.resize(f, (z, z), interpolation=cv2.INTER_AREA); g = np.zeros((H, H, 4), F); g[(H-z)//2:(H-z)//2+z, (H-z)//2:(H-z)//2+z] = f; al = np.maximum(g[..., 3:]/255, .02)
    g[..., :3] = np.where(g[..., 3:] > 5, g[..., :3]/al, 0)*np.array([.80, .77, .70], F); q[:H, :H] = bleed(g); y, x = np.mgrid[0:H, 0:H].astype(F); r = np.hypot(x-H/2, y-H/2)/(H/2); m = q[:H, H:, :3]; st = np.clip(m/np.maximum(cv2.GaussianBlur(m, (0, 0), 30), 1), .6, 1.15); w = smooth(.62, .92, r)[..., None]
    q[:H, H:, :3] = (np.array([24, 62, 60], F)*(1-w)+np.array([70, 168, 152], F)*w)*st*.95; q[H:, H:, :3] = q[H:, H:, :3]*np.array([.62, .50, .55], F); t = q[H:, H//2:H, :3]; q[H:, H//2:H, :3] = t.mean(-1, keepdims=True)*.45+t*np.array([.55, .45, .50], F); o[6*S:7*S] = np.uint8(np.clip(q+.5, 0, 255)); return o

# ---------------------------------------------------------------- buildings (builds.webp)
def builds(img):
    """eight sheets: tower, barracks and Heart of both sides, fountains and lamps, rubble. Materials are found by hue, strength of colour, brightness and by alpha (below 128 shine, above it own light)"""
    S = 1024; o = img.copy(); el = lambda k: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    for i in range(img.shape[0]//S):
        q = img[i*S:i*S+S]; lab = tolab(q[..., :3]); l0, a0, b0 = lab[..., 0], lab[..., 1], lab[..., 2]; C = np.hypot(a0, b0); H = np.degrees(np.arctan2(b0, a0)) % 360; al = q[..., 3].astype(F); glow = smooth(120, 140, al); shine = smooth(70, 95, al)*(1-glow); l, a, b = l0.copy(), a0.copy(), b0.copy()
        near = lambda lo, hi, s=9: smooth((hi-lo)/2+s, (hi-lo)/2, np.abs((H-(hi+lo)/2+180) % 360-180)); dull = 1-np.clip(glow+shine, 0, 1)
        # drawn bright rims go, dark lines get softer. Looked for on a slightly blurred picture, so that grains of sand in the stone are not taken for lines
        q1 = blur(l0, 1.5, False); e = cv2.morphologyEx(q1, cv2.MORPH_OPEN, el(13)); m = dull*.65*smooth(5, 15, q1-e); l = l*(1-m)+(blur(e, 1.6, False)+(l0-q1)*.5)*m; e = cv2.morphologyEx(q1, cv2.MORPH_CLOSE, el(9)); m = dull*.25*smooth(6, 18, e-q1); l = l*(1-m)+(blur(e, 1.6, False)+(l0-q1)*.5)*m
        def turn(m, c=1., k=1., to=None, mix=0.):
            """c: strength of colour, k: brightness, to: a colour it moves towards by the share mix"""
            nonlocal l, a, b
            t = hexlab(to) if to else (0, 0, 0); A, B = a*c*(1-mix)+t[1]*mix, b*c*(1-mix)+t[2]*mix; l, a, b = l*(1-m)+l*k*m, a*(1-m)+A*m, b*(1-m)+B*m
        turn(near(60, 112)*smooth(44, 34, C)*dull, .55, .93)                                                         # pale stone: chalk instead of cream
        turn(near(262, 350)*smooth(30, 22, C)*dull, .55, .97)                                                        # dusk stone: blue grey instead of lilac
        turn(near(178, 240)*smooth(8, 14, C)*(1-glow), .60, .80, '#3a5f62', .45)                                     # turquoise roofs and flags: weathered teal
        turn(near(296, 345)*smooth(24, 34, C)*(1-glow), .62, .84)                                                    # violet cloth
        m = near(50, 105)*smooth(80, 92, al)*(1-glow)*smooth(26, 40, C); l, a, b = l*(1-m)+np.interp(l, (0, 35, 78, 96), (0, 21, 49, 76)).astype(F)*m, a*(1-.42*m)+1.5*m, b*(1-.42*m)     # gold becomes old gold: bronze in the shade, pale only at the edges
        turn(near(96, 150)*smooth(16, 26, C)*dull, .62, .80)                                                         # ivy and moss
        # window panes and the glass of lamps (own light full, alpha 255; crystals have 223 and 230): dark fire behind old glass, brightest at the lower edge, darker towards the frame
        full = smooth(236, 246, al); hot = np.uint8(al > 240); n, lb, st, _ = cv2.connectedComponentsWithStats(hot, connectivity=8); t = np.zeros((S, S), F)
        for k in range(1, n):
            x, y, w, h, A = st[k]
            if A > 40: m = lb[y:y+h, x:x+w] == k; t[y:y+h, x:x+w][m] = np.linspace(0, 1, h, dtype=F)[:, None].repeat(w, 1)[m]
        up, dn, rim = smooth(.0, .55, t)[..., None], smooth(.55, 1., t)[..., None], smooth(0, 7, cv2.distanceTransform(hot, cv2.DIST_L2, 5))[..., None]
        for ok, cols in ((near(88, 125, 10), ('#5c3813', '#a0671e', '#d2953a')), (near(295, 335, 10), ('#35224d', '#63448c', '#9d78c6'))):
            c = [hexlab(h) for h in cols]; q2 = ((c[0]*(1-up)+c[1]*up)*(1-dn)+c[2]*dn)*(.70+.30*rim); m = full*ok; l, a, b = l*(1-m)+q2[..., 0]*m, a*(1-m)+q2[..., 1]*m, b*(1-m)+q2[..., 2]*m
        rest = glow*(1-full); turn(rest*near(60, 100), .74, .88, '#9a5f1e', .25); turn(rest*near(290, 345), .72, .90)          # crystals: honey amber, deep violet
        # weather: stains in two sizes, darker and a little warmer by day, only where nothing glows
        sun = i in (0, 2, 4, 6, 7); s1 = smooth(.50, .85, noise(S, S, (150, 90), 40+i)*.55+noise(S, S, (42, 22), 60+i)*.45); s2 = noise(S, S, (7, 7), 80+i)-.5; l = l*(1-(1-glow)*(.17*s1)); l += (1-glow)*s2*3.2; b += (1-glow)*s1*(1.6 if sun else -.6)
        r = same_light(torgb(l, a, b), q[..., :3], .35); o[i*S:i*S+S, :, :3] = np.uint8(np.clip(r*255+.5, 0, 255))
    return o

# ---------------------------------------------------------------- where on the body every point of a figure's picture lies
@functools.lru_cache(None)
def packed(): return json.load(open(FP+'/actors.json')), gzip.open(FP+'/actors.bin.gz').read()
def onbody(name, size):
    """for every point of the picture: its place in metres in the T-pose, the way it faces, the bone it hangs on"""
    J, raw = packed(); d = J['chars'][name]; n = d['n']; A = lambda t, o, k: np.frombuffer(raw, dtype=t, count=n*k, offset=o).reshape(n, k); P = A('<i2', d['p'], 4)[:, :3]/32767.*d['s']+np.array(d['c']); N = A('i1', d['nm'], 4)[:, :3]/127.; uv = A('<u2', d['uv'], 2)/65535.
    bone = A('u1', d['b'], 4)[np.arange(n), A('u1', d['w'], 4).argmax(1)]; I = np.frombuffer(raw, dtype='<u2', count=d['lod'][0][1], offset=d['lod'][0][0]).reshape(-1, 3).astype(int); idx = np.full((size, size), -1, np.int32); T = uv[I]*size
    for k, t in enumerate(T): cv2.fillConvexPoly(idx, np.round((t-.5)*16).astype(np.int32), int(k), 8, 4)
    on = idx >= 0; y, x = np.nonzero(on); t = idx[y, x]; a, b, c = T[t, 0], T[t, 1], T[t, 2]; q = np.stack([x+.5, y+.5], 1); v0, v1, v2 = b-a, c-a, q-a; den = v0[:, 0]*v1[:, 1]-v1[:, 0]*v0[:, 1]; den = np.where(np.abs(den) < 1e-9, 1e-9, den)
    v = np.clip((v2[:, 0]*v1[:, 1]-v1[:, 0]*v2[:, 1])/den, -.2, 1.2); w = np.clip((v0[:, 0]*v2[:, 1]-v2[:, 0]*v0[:, 1])/den, -.2, 1.2); bc = np.stack([1-v-w, v, w], 1)
    def put(X): o = np.zeros((size, size)+X.shape[1:], F); o[y, x] = (X[I[t]]*bc.reshape(bc.shape+(1,)*(X.ndim-1))).sum(1); return o
    pos, nrm = put(P.astype(F)), put(N.astype(F)); bo = np.full((size, size), 255, np.uint8); bo[y, x] = bone[I[t, bc.argmax(1)]]
    return dict(pos=pos, nrm=nrm/np.maximum(np.linalg.norm(nrm, axis=-1, keepdims=True), 1e-6), bone=bo, on=on, J=np.array(d['J']).reshape(-1, 3), names=d.get('names', []), n0=d.get('nb0', 22))

# ---------------------------------------------------------------- figures: which part becomes which material
class Fig:
    """A figure's picture and what is known about it. x: to its left, y: up, z: forward, in metres, in the T-pose. l0, c0, h0: brightness, strength of colour and hue of the untouched picture. Every mask is
    taken from those, never from what a rule has already done, so the order of the rules matters little"""
    def __init__(s, name, img):
        s.name, s.img = name, img; at = onbody(name, img.shape[0]); i = ndi.distance_transform_edt(~at['on'], return_distances=False, return_indices=True); g = lambda X: X[i[0], i[1]]; s.at = at; s.pos = g(at['pos']); s.x, s.y, s.z = s.pos[..., 0], s.pos[..., 1], s.pos[..., 2]; s.nrm = g(at['nrm']); s.bone = g(at['bone']); s.J = at['J']
        lab = tolab(img[..., :3]); s.l0, s.a0, s.b0 = lab[..., 0], lab[..., 1], lab[..., 2]; s.c0 = np.hypot(s.a0, s.b0); s.h0 = np.degrees(np.arctan2(s.b0, s.a0)) % 360; s.L, s.a, s.b = s.l0.copy(), s.a0.copy(), s.b0.copy(); s.al = img[..., 3].astype(F); s.glow = smooth(120, 140, s.al); s.head = s.J[5] if len(s.J) > 5 else np.zeros(3)
    def fromface(s): return np.linalg.norm(s.pos-(s.head+np.array([0, .10, 0])), axis=-1)          # how far from the middle of the head
    def R(s, h=None, c=None, l=None, y=None, where=None, glow=False, soft=(9, 6, 5)):
        """a part of the figure: by hue, strength of colour, brightness, height, or any condition. What glows is left out unless asked for"""
        m = np.ones_like(s.l0)
        if h: mid, w = (h[0]+h[1])/2, (h[1]-h[0])/2; d = np.abs((s.h0-mid+180) % 360-180); m *= smooth(w+soft[0], w, d)
        if c: m *= smooth(c[0]-soft[1], c[0], s.c0)*smooth(c[1]+soft[1], c[1], s.c0)
        if l: m *= smooth(l[0]-soft[2], l[0], s.l0)*smooth(l[1]+soft[2], l[1], s.l0)
        if y: m *= smooth(y[0]-.02, y[0]+.02, s.y)*smooth(y[1]+.02, y[1]-.02, s.y)
        if where is not None: m = m*(where.astype(F) if where.dtype != F else where)
        return m if glow else m*(1-s.glow)
    def on(s, *bones):
        """what hangs on these bones: numbers, or the beginning of a name"""
        ids = [b for b in bones if isinstance(b, int)]+[s.at['n0']+i for i, n in enumerate(s.at['names']) for b in bones if isinstance(b, str) and n.startswith(b)]; return np.isin(s.bone, ids)
    def paint(s, m, cols, mix=1., keep=.25, span=1.):
        """gives a part the dark, middle and light of a material. The painted light and shade stays, only stretched to the new steps, by 14 L down and 18 up at the least, so that flat paint does not become loud.
        keep: how much of the old differences of colour stays"""
        w = m > .5
        if w.sum() < 50: print('   nothing found in', s.name, cols); return
        p = np.percentile(s.l0[w], (4, 50, 96)); p[0] = min(p[0], p[1]-14); p[2] = max(p[2], p[1]+18); c = np.array([hexlab(h) for h in cols], F); t = c[1, 0]+(c[:, 0]-c[1, 0])*span; l = np.interp(s.l0, (0, p[0], p[1], p[2], 100), (max(t[0]-6, 2), t[0], t[1], t[2], min(t[2]+9, 97)))
        a = np.interp(l, c[:, 0], c[:, 1])+(s.a0-np.median(s.a0[w]))*keep; b = np.interp(l, c[:, 0], c[:, 2])+(s.b0-np.median(s.b0[w]))*keep; k = m*mix; s.L, s.a, s.b = s.L*(1-k)+l*k, s.a*(1-k)+a*k, s.b*(1-k)+b*k
    def tone(s, m, C=1., L=1., cap=None, add=0., hue=0.):
        """only turns the knobs: strength of colour, brightness, an upper limit for colour, a turn of the hue"""
        c = np.hypot(s.a, s.b); f = np.full_like(c, C)
        if cap: q = c*C; f = np.where(q > cap*.7, cap*.7+cap*.3*np.tanh((q-cap*.7)/(cap*.3)), q)/np.maximum(c, .1)
        t = np.radians(hue); a, b = (s.a*np.cos(t)-s.b*np.sin(t))*f, (s.a*np.sin(t)+s.b*np.cos(t))*f; l = s.L*L+add; s.L, s.a, s.b = s.L*(1-m)+l*m, s.a*(1-m)+a*m, s.b*(1-m)+b*m
    def wear(s, m, amp=5., size=(.035, .16, .035), seed=1, fine=.35):
        """middle-sized unevenness, size in metres across, up and deep: folds and stains on cloth, strands in hair, blotches on leather"""
        w = m > 0; q = s.pos[w]/np.array(size); v = (n3(q, seed)-.5)*2*(1-fine)+(n3(q*2.7+5, seed+1)-.5)*2*fine; s.L[w] = s.L[w]+m[w]*amp*v*1.5
    def dirt(s, m, y0, y1, col='#3b3128', most=.6, seed=9):
        """earth that climbs from below: full at height y0, gone at y1, with an uneven edge"""
        w = (m > 0) & (s.y < y1+.56*(y1-y0)); k = smooth(y1, y0, s.y[w]+(n3(s.pos[w]/.045, seed)-.5)*(y1-y0)*1.1)*m[w]*most; c = hexlab(col); L = s.L[w]; l = np.minimum(L, c[0]*.55+L*.45); s.L[w], s.a[w], s.b[w] = L*(1-k)+l*k, s.a[w]*(1-k)+c[1]*k, s.b[w]*(1-k)+c[2]*k
    def shade(s, m, k): s.L = s.L*(1-m*k)
    def dull(s, m, k):
        """takes the shine off: no plastic hair"""
        s.al = np.where(s.al < 128, s.al*(1-m*(1-k)), s.al)
    def out(s): r = s.img.copy(); r[..., :3] = u8(torgb(s.L, s.a, s.b)); r[..., 3] = np.uint8(np.clip(s.al+.5, 0, 255)); return r
# materials that more than one of them wears: dark, middle, light
LINEN = ('#55483a', '#8f806b', '#c4b69d'); BRASS = ('#382717', '#765833', '#cbab6b'); COPPER = ('#2a0f0a', '#74311a', '#c87040'); OLIVE = ('#171c0f', '#3d4723', '#767e48')

def claudia(f):
    r = f.fromface(); hair = f.R(h=(22, 62), c=(50, 140), where=(f.y > 1.20) & (r > .095) & ~((np.abs(f.x) < .075) & (f.z > .085) & (f.y < 1.56))); hair = np.maximum(hair, f.R(h=(24, 56), c=(50, 140), l=(8, 60), where=(f.y > 1.512) & (r <= .20)))
    f.paint(hair, COPPER, .92, .30); f.wear(hair, 6, (.012, .07, .012), 3); f.shade(hair*smooth(.17, .10, r), .30); f.dull(hair, .6)
    body = (f.y < 1.36) & (f.y > .60) & (np.abs(f.x) < .33); red = f.R(h=(18, 56), c=(48, 140), where=body); f.paint(red, ('#331410', '#7a3222', '#b8653d'), .9, .35); f.wear(red, 4, (.03, .12, .03), 5); gold = f.R(h=(58, 100), c=(38, 140), where=body); f.paint(gold, ('#4a2a14', '#96662c', '#d8a957'), .8, .3)
    f.paint(f.R(l=(66, 100), c=(0, 30), where=(f.y < 1.40)), LINEN, .9); f.paint(f.R(h=(55, 90), c=(25, 80), where=(np.abs(f.x) > .16) & (f.y > 1.0)), BRASS, .75); leg = f.R(where=(f.y < .80) & (f.y > .07), c=(0, 45)); f.paint(leg, ('#1b1113', '#3f2728', '#6d4a44'), .8)
    f.dirt(f.R(where=f.y < .5), .02, .34); f.shade(f.R(where=f.y < .62)*smooth(.62, .1, f.y), .18)
    face = f.R(h=(20, 80), c=(12, 48), l=(35, 100), where=(r < .20) & (f.z > .0)); f.tone(face, C=.88, L=.95); f.tone(f.R(h=(5, 45), c=(26, 60), l=(45, 90), where=(r < .20) & (f.z > .03)), C=.78, hue=8)          # cheeks without a doll's red
def marina(f):
    arms = np.abs(f.x) > .30; hair = f.R(h=(195, 262), c=(18, 90), l=(28, 100), where=(f.y > .55) & ~arms); f.paint(hair, ('#143445', '#45829a', '#97c6d3'), .92, .25); f.wear(hair, 6, (.010, .12, .010), 3); r = f.fromface(); f.dull(hair, .6)
    f.paint(f.R(h=(225, 290), c=(14, 90), l=(20, 70), where=(r < .19) & (f.z > .03) & (f.y > 1.537) & (f.y < 1.557) & (f.x > .016) & (f.x < .059)), ('#142a35', '#2b5361', '#5f8d99'), .9, .25)          # one eye was painted lighter than the other
    blue = f.R(h=(262, 312), c=(24, 140)); dress = blue*(1-hair); f.paint(dress*(f.y > .74), ('#0c1130', '#29427f', '#7a98d2'), .92, .25); f.wear(dress*(f.y > .74), 4, (.03, .12, .03), 5)          # darker tones were tried and hid her in the wood
    f.paint(dress*(f.y <= .74), ('#0c0e15', '#222838', '#4b5872'), .95, .2); f.paint(dress*(np.abs(f.x) > .27), ('#0e1018', '#272d42', '#56648a'), .9, .2)
    f.paint(f.R(l=(62, 100), c=(0, 20)), ('#6a655b', '#a59f91', '#cdc7b6'), .9); f.dirt(f.R(where=(f.y < .55)), .02, .30, most=.5)
    face = f.R(h=(10, 85), c=(8, 48), l=(40, 100), where=(r < .19) & (f.z > .0)); f.tone(face, C=.9, L=.95); f.tone(f.R(h=(0, 42), c=(20, 60), l=(45, 90), where=(r < .19) & (f.z > .02)), C=.75, hue=8)
def gigi(f):
    r = f.fromface(); green = f.R(h=(135, 185), c=(22, 120)); hair = np.maximum(green*(f.y > 1.36), f.R(h=(135, 185), c=(22, 120), l=(46, 100), where=(f.y > 1.32) & (f.y < 1.38))); f.paint(hair, ('#123021', '#366c4c', '#7cad8a'), .95, .2); f.wear(hair, 6, (.012, .06, .012), 3); f.dull(hair, .5)
    f.paint(green*(f.y <= 1.36)*(1-hair), ('#102a1e', '#2e6248', '#70a486'), .85, .25); white = f.R(l=(58, 100), c=(0, 30), where=f.y < 1.42); low = white*smooth(.70, .58, f.y)*smooth(.105, .075, np.hypot(np.abs(f.x)-.10, f.z+.02)); robe = np.clip(white-low, 0, 1)          # low: the stockings inside the robe
    f.paint(robe, ('#5b4f3f', '#93866f', '#bfb39a'), .95, .2); f.wear(robe, 5, (.03, .14, .03), 5); f.paint(low, ('#2a241f', '#544840', '#8a7a69'), .95, .2); f.wear(low, 4, (.05, .05, .05), 6)
    f.dirt(f.R(where=f.y < .95), .16, .78, '#43372a', .62); f.paint(f.R(h=(60, 105), c=(30, 110), where=f.y < 1.40), BRASS, .7); f.paint(green*(f.y < .14), ('#0f1b14', '#22402f', '#4a6f58'), .9)
    face = f.R(h=(20, 80), c=(12, 55), l=(25, 100), where=(r < .19)); f.tone(face, C=.88, L=.95); f.tone(f.R(h=(5, 42), c=(30, 60), l=(30, 90), where=(r < .19) & (f.z > .02)), C=.8, hue=6)
def wrenna(f):
    lime = f.R(h=(98, 140), c=(26, 120)); f.paint(lime, OLIVE, .92, .3); f.wear(lime, 4.5, (.035, .11, .035), 3); braid = f.R(h=(28, 62), c=(46, 120), where=(f.y > 1.10) & (np.abs(f.x) < .3)); f.paint(braid, ('#341510', '#77361f', '#bd7643'), .9, .3); f.wear(braid, 4, (.012, .05, .012), 4)
    f.paint(f.R(h=(35, 75), c=(16, 60), l=(8, 60), where=(f.y < 1.36)), ('#1f1410', '#583c2b', '#96714f'), .6, .4); f.dirt(f.R(where=f.y < .5), .02, .42); f.tone(f.R(h=(5, 45), c=(24, 60), l=(45, 90), where=(f.y > 1.45) & (f.z > .02)), C=.82, hue=5)
def tamaya(f):
    red = f.R(h=(22, 52), c=(50, 140)); f.paint(red*(f.y > .62), ('#2a0b0c', '#5f1b19', '#a04f38'), .92, .3); f.wear(red*(f.y > .62), 4, (.03, .11, .03), 3); f.paint(red*(f.y <= .62), ('#180d0d', '#41211d', '#7a4a3d'), .96, .15); f.wear(red*(f.y <= .62), 3.5, (.05, .05, .05), 4)
    yel = f.R(h=(66, 100), c=(40, 120), where=(f.y < 1.45)); f.paint(yel*(f.y > .16), BRASS, .7, .3); f.paint(yel*(f.y <= .16), ('#241a12', '#5a4729', '#8e7448'), .95); f.paint(f.R(h=(315, 358), c=(30, 120)), ('#270b18', '#5f1c37', '#a4496a'), .92, .2)
    f.paint(f.R(l=(66, 100), c=(0, 24), where=f.y < 1.42), LINEN, .85); f.paint(f.R(h=(180, 230), c=(18, 90), where=np.abs(f.x) < .3), ('#132a2c', '#2f5a5d', '#6a9490'), .85); f.dirt(f.R(where=f.y < .4), .02, .30, most=.5)
def maelis(f):
    teal = f.R(h=(180, 262), c=(12, 90)); r = f.fromface(); skin = teal*np.maximum(np.maximum((r < .27).astype(F), (f.y < .27).astype(F)), (np.abs(f.x) > .52).astype(F)); f.paint(skin, ('#142a29', '#3d6764', '#86a797'), .9, .2); cloth = teal*(1-skin); f.paint(cloth, ('#0d1a23', '#264250', '#5f828c'), .92, .25); f.wear(cloth, 4.5, (.035, .16, .035), 3)
    f.paint(f.R(h=(5, 48), c=(32, 110), where=(f.y > 1.72)), ('#33130f', '#753a30', '#c08e74'), .92, .2); f.paint(f.R(h=(0, 50), c=(14, 70), where=(r < .20) & (f.z > .02) & (f.y < 1.80)), ('#142a29', '#3d6764', '#86a797'), .75, .1); f.paint(f.R(l=(66, 100), c=(0, 16), where=(f.y > 1.05)), ('#6a6258', '#aea491', '#ddd6c4'), .85)
    f.dirt(f.R(where=f.y < .7), .10, .55, most=.5)
def rowan(f):
    leaf = f.R(h=(28, 135), c=(38, 140), where=(f.y < 1.70)); f.tone(leaf, C=.66, L=.78, cap=42); f.wear(leaf, 4, (.03, .08, .03), 3); f.tone(f.R(h=(100, 135), c=(20, 90), where=f.y > 1.55), C=.72, L=.88); f.tone(f.R(h=(20, 42), c=(50, 140)), C=.75, L=.9, cap=46)
def zeus(f):
    blue = f.R(h=(262, 300), c=(30, 140)); f.paint(blue, ('#0f1628', '#233a66', '#5f80ae'), .8, .3); f.wear(blue, 5, (.03, .16, .03), 3); f.dirt(blue, .30, .62, '#1c2030', .5); f.tone(f.R(h=(98, 130), c=(24, 90), where=f.y > 1.6), C=.62, L=.8); f.tone(f.R(h=(35, 72), c=(28, 70), l=(40, 95)), C=.88, L=.97)
def cindra(f):
    r = f.fromface(); red = f.R(h=(22, 55), c=(55, 140), where=(f.y < 1.52)); f.paint(red, ('#270908', '#641a13', '#a84c31'), .6, .4); f.wear(red, 4.5, (.035, .16, .035), 3); f.dirt(red, .16, .60, '#1d0f0d', .55)
    hair = f.R(h=(25, 100), c=(45, 140), where=(f.y > 1.60) & (r > .10), glow=True); k = hair*smooth(.21, .12, r); f.L *= 1-.5*k; f.a += 8*k; f.b -= 14*k          # her flame is dark at the root
def acolyte(f):
    fur = f.R(h=(38, 78), c=(38, 120)); f.paint(fur, ('#351a0d', '#7d4322', '#c08a52'), .9, .3); f.wear(fur, 4, (.02, .05, .02), 3); f.paint(f.R(l=(64, 100), c=(0, 22), where=(f.y < 1.36) & (f.y > .35)), LINEN, .92); f.paint(f.R(l=(64, 100), c=(0, 22), where=(f.y >= 1.36) | (f.y <= .35)), ('#5d5142', '#9d8f7a', '#cfc3ac'), .8)
    blue = f.R(h=(262, 305), c=(24, 120)); f.paint(blue, ('#121828', '#2c4063', '#667ca0'), .9, .2); f.wear(blue, 4, (.03, .09, .03), 4); f.dirt(f.R(where=f.y < .85), .50, .80, most=.5); f.dirt(f.R(where=f.y < .3), .02, .25, most=.5)
def husk(f):
    g = f.R(h=(98, 130), c=(30, 120)); f.paint(g, ('#20270e', '#5f6931', '#a3a960'), .92, .3); f.wear(g, 4, (.03, .03, .03), 3); f.paint(f.R(h=(66, 97), c=(34, 110), where=f.y > 1.0), ('#30260f', '#6a592d', '#a5925a'), .7, .4)
    v = f.R(h=(300, 345), c=(16, 90)); f.paint(v, ('#130b17', '#2f1c33', '#604464'), .92, .25); f.wear(v, 4, (.03, .09, .03), 5); e = f.R(h=(300, 340), c=(40, 140), glow=True)*f.glow; f.L -= 8*e; f.tone(e, C=.85)
def siege(f, sun):
    """the only one whose alpha changes: the ball was one bright lamp and becomes a dark crust with glowing cracks"""
    b = f.glow; q = f.pos/.055; crack = np.minimum(np.abs(n3(q, 3)-.5), np.abs(n3(q*1.7+3, 4)-.5))*2; hot = smooth(.22, .03, crack); lo, hi = (hexlab('#2f2118'), hexlab('#ffb640')) if sun else (hexlab('#241a2c'), hexlab('#c98cff')); c = lo+(hi-lo)*hot[..., None]
    f.L, f.a, f.b = f.L*(1-b)+c[..., 0]*b, f.a*(1-b)+c[..., 1]*b, f.b*(1-b)+c[..., 2]*b; f.al = np.where(b > .5, 20+235*hot, f.al)
    if sun: f.paint(f.R(h=(55, 80), c=(18, 52), l=(15, 75)), ('#2a1d13', '#6a4b31', '#a58257'), .75, .3); f.paint(f.R(h=(78, 100), c=(38, 110)), BRASS, .8); f.paint(f.R(h=(180, 240), c=(14, 90)), ('#142a2c', '#355b5e', '#7a9a94'), .9)
    else: f.paint(f.R(h=(290, 340), c=(4, 26), l=(8, 60)), ('#17141a', '#443b45', '#80737a'), .8, .2); f.paint(f.R(h=(290, 325), c=(30, 120)), ('#1a1026', '#47306a', '#7f669f'), .9)
    f.wear(f.R(), 4, (.05, .05, .05), 8)
def treeling(f):
    leaf = f.R(h=(25, 145), c=(30, 140), where=(f.y > 1.0)); f.tone(leaf, C=.58, L=.66, cap=38); f.tone(f.R(h=(98, 140), c=(24, 90), where=f.y <= 1.0), C=.7, L=.82); e = f.R(h=(110, 160), c=(40, 140), glow=True)*f.glow; c = hexlab('#e2963a'); f.a, f.b, f.L = f.a*(1-e)+c[1]*e, f.b*(1-e)+c[2]*e, f.L*(1-e)+(f.L*.35+c[0]*.60)*e
def fenmaw(f):
    """he is what the player wants already. Only worn, lighter edges beside the glowing cracks, and drier moss"""
    lava = np.uint8(f.glow > .5); d = cv2.distanceTransform(1-lava, cv2.DIST_L2, 5)*2048/f.img.shape[0]; dark = f.R(c=(0, 14), l=(0, 34)); f.L += dark*(11*smooth(4, 9, d)*smooth(26, 11, d)+5*(n3(f.pos/.06, 3)-.4)); f.tone(f.R(h=(100, 135), c=(24, 90)), C=.75, L=.85)
FIGURES = dict(claudia=claudia, marina=marina, gigi=gigi, wrenna=wrenna, tamaya=tamaya, maelis=maelis, rowan=rowan, zeus=zeus, cindra=cindra, acolyte=acolyte, husk=husk, siege_sun=lambda f: siege(f, True), siege_dusk=lambda f: siege(f, False), treeling=treeling, fenmaw=fenmaw)
LAND = dict(tiles=tiles, macro=macro, nature=nature, builds=builds)
ASIS = dict(tiles=(), nature=(), builds=())          # layers that were painted in this tone from the start, counted from 0. The rule leaves them alone: a new Heart or tower belongs here, or it would be toned twice

def rule(name, img, splat=None):
    """the new picture. img: RGBA uint8, for tiles, nature and builds all layers one below the other. splat: only for macro"""
    if name in FIGURES: f = Fig(name, img); FIGURES[name](f); return f.out()
    o = macro(img, splat) if name == 'macro' else LAND[name](img) if name in LAND else img; S = img.shape[1]
    for i in ASIS.get(name, ()): o[i*S:i*S+S] = img[i*S:i*S+S]
    return o

# ---------------------------------------------------------------- the untouched pictures, and the way back into the game
sha = lambda b: hashlib.sha1(b).hexdigest()[:12]
number = lambda b: hashlib.sha1(b'blob %d\0' % len(b)+b).hexdigest()          # by which git knows a file
git = lambda *a: subprocess.run(['git', '-C', _P.SITE, *a], capture_output=True)
book = lambda: json.load(open(BOOK)) if os.path.exists(BOOK) else {}
file = lambda n: open(f'{FP}/{n}.webp', 'rb').read()
def picture(b): m = cv2.imdecode(np.frombuffer(b, np.uint8), cv2.IMREAD_UNCHANGED); return cv2.cvtColor(m, cv2.COLOR_BGRA2RGBA if m.shape[2] == 4 else cv2.COLOR_BGR2RGBA)
def untouched(name):
    """-> the picture as it was painted, its number in git, and whether it is a figure's own paint (which has never been through a .webp)"""
    now = file(name); old = book().get(name); no = old[0] if old and sha(now) in old[1:] else number(now)
    if name in FIGURES and os.path.exists(f'{_P.OUT}/{name}.pkl'):
        t = pickle.load(open(f'{_P.OUT}/{name}.pkl', 'rb'))['tex']
        if '%08x' % zlib.crc32(np.ascontiguousarray(t)) == packed()[0]['chars'][name]['paint']: return t, no, True
    r = git('cat-file', 'blob', no)
    if r.returncode: sys.exit(f'{name}: the untouched picture is not in git ({no[:12]}). If it was packed just now, `git add assets/fp/{name}.webp` first, or it would be lost under its new tone')
    if name in FIGURES: print('   ', name, 'taken from git: no finished model with this paint in', _P.OUT)
    return picture(r.stdout), no, False
def run(names, dry=False):
    T = _P.TMP+('/tone' if dry else '/tone%d' % os.getpid()); shutil.rmtree(T, ignore_errors=True); os.makedirs(T); _P.WEB = _P.TMP = T; B = book(); PF = FP+'/paint.json'; stamps = json.load(open(PF))
    if not dry: import pack, packworld          # they write into WEB and TMP as they find them now, and are slow to load
    for n in names:
        img, no, own = untouched(n); new = rule(n, img, picture(file('splat')) if n == 'macro' else None)
        if dry:
            for q, w in ((img, 'was'), (new, 'new')): cv2.imwrite(f'{T}/{n}_{w}.png', cv2.cvtColor(q, cv2.COLOR_RGBA2BGRA))
            print(n, '->', f'{T}/{n}_new.png', flush=True); continue
        if n in FIGURES: pack.texture(new, n, amask=own)          # what comes from git has had its alpha smoothed already
        else: S = new.shape[1]; L = [new[i:i+S] for i in range(0, new.shape[0], S)]; packworld.write(n, L, *{'builds': ('8x8',), 'tiles': ('8x8', True, 84), 'macro': ('8x8', True, 90), 'nature': ('6x6', True, 88, True, (3, 4, 5, 6))}[n])          # as in packworld.main
        w, a = open(f'{T}/{n}.webp', 'rb').read(), open(f'{T}/{n}.astc', 'rb').read(); note = lambda *q: (B.__setitem__(n, [no, *q]), json.dump(B, open(BOOK, 'w'), indent=0, sort_keys=True))
        note(sha(w), sha(file(n))); open(f'{FP}/{n}.webp', 'wb').write(w); open(f'{FP}/{n}.astc.gz', 'wb').write(gzip.compress(a, 9, mtime=0)); note(sha(w))          # both stamps while it writes: a run that is broken off does no harm
        if n in stamps: stamps[n][1:] = [sha(w), sha(a)]; json.dump(stamps, open(PF, 'w'), indent=0)
        print(f'{n:<11}{len(w) >> 10:>6} KB webp {os.path.getsize(f"{FP}/{n}.astc.gz") >> 10:>6} KB astc.gz', flush=True)
    if not dry: shutil.rmtree(T, ignore_errors=True)
def check(names):
    B = book(); lost = [n for n in names if n not in B or sha(file(n)) != B[n][1]]; print('as painted, without their tone:', ' '.join(lost)) if lost else print('all', len(names), 'wear their tone'); return len(lost)
if __name__ == '__main__':
    A = [a for a in sys.argv[1:] if a[0] != '-']; bad = [a for a in A if a not in FIGURES and a not in LAND]
    if bad: sys.exit('no rule for '+' '.join(bad)+'. There are rules for '+' '.join([*LAND, *FIGURES]))
    A = A or [*LAND, *FIGURES]
    if '-c' in sys.argv: sys.exit(1 if check(A) else 0)
    run(A, '-n' in sys.argv)
