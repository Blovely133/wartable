"""live: a raw sculpt of a million triangles becomes an animal that moves. One table (T), one line per beast.
goods.py does the same for things that stand still; from there come the rays, the colours and the evening out of painted light. What is new here is a body that bends: bones, what follows which bone, three versions on one list of points, and the finished figure for pack.py.

    python live.py raw gloamcap          the sculpt out of its file: points welded, crumbs thrown away, repairs of shape (`mend`), so many metres high, feet on the ground, y up, front +z
    python live.py peek gloamcap         look: from four sides and above with a net of half metres and the bones drawn on it. Here the joints of the table are set by hand
    python live.py skin gloamcap         which bone holds what: the body filled with small cubes, the way to every bone measured THROUGH the body, softened at the joints
    python live.py thin gloamcap         a closed shell round it (no second skin inside, no splinters), cut down to the near version; more triangles in the face, at the hands and where it bends
    python live.py flat gloamcap         laid flat into one picture (unfold.py); middle and far version on the same points
    python live.py ask gloamcap          asks the raw sculpt by rays, for every point of the picture: paint, fine relief, hollows
    python live.py paint gloamcap        colours, relief, shine, own light. Again and again: takes seconds, not minutes. Two pictures: tex.png and slope.png
    python live.py fig gloamcap          the figure: WARTABLE_ART/out/gloamcap.pkl, in exactly the form of figure.py
    python live.py look gloamcap         raw above, finished below, the same eight sides, the same light (the light of the field, worked out by rays)
    python live.py hues gloamcap         only the paint, without light: raw above, finished below
    python live.py face gloamcap         close to: raw, finished, finished at dusk in its deed (`face` in the table: x, y, z, half the width)
    python live.py dist gloamcap         raw above, finished below, from 3, 8 and 20 m, with as many points as a headset has for it
    python live.py pose gloamcap [clip]  the finished figure in the poses of its motions (moves/gloamcap.py), without the game
    python live.py check gloamcap [clip] the motions in numbers: what goes into the ground, which foot slides, where skin is torn, which part of the body goes into which
    python live.py all gloamcap          raw to fig. `from thin`: from this step on:  live.py from thin gloamcap

Every step leaves its result in WARTABLE_TMP/live/<name>/ and its picture in WARTABLE_TMP/live/<name>/look/, so the next one can be tried again on its own.
Needs numpy, scipy, cv2, embreex, xatlas, fast_simplification, and node with meshoptimizer (WARTABLE_TOOLS). WARTABLE_ART: where out/ lies. WARTABLE_GEN: where <raw>/body.glb lies, if not in WARTABLE_ART/gen.

One line of the table (T in this file, or `T['name'] = dict(...)` in a file of its own: tools/art/beasts/<name>.py):
  raw, high       folder of the sculpt; how many metres from the soles to the highest point
  shift           (x, z): how far it is pushed, so that it turns about the place under its hips
  mend(W, J, q)   repairs of shape, in metres: returns the points and which triangles stay. q.col: their paint
  J               joints, set by hand from peek. Names without _l or _r count for the left side (x > 0) and are mirrored
  ends            where the last bone of a row ends (Head, hand, foot, cap ...): only for the way through the body
  lines           bones that are not a line from joint to joint: a list of lines, for instance the spokes of a cap
  extra           bones of its own in the two places nobody else needs (the toes): {'ball_l': ('cap', 'Head')}: its name, what it hangs on
  chains          bones that swing by themselves: ears, tails. A list of dict(bones=[from the body outward], on=what they hang on, end=(the tip), stiff .5, drag .07, grav .12, rad .02, kind 3 for what stands up by itself, 1 for what hangs)
  wide            how thick the body is about each bone, metres. The border between two bones lies where the way to each, divided by this, is the same
  soft            how wide the hand-over from bone to bone is, metres; else half of `wide`
  stiff           bones that hold their part alone: a cap, horns, stones, a hive
  own(q)          corrections by hand: q.p places, q.l number of the bone; returns the numbers anew
  thorns          (how thin, rounds): what stands out thinner than about 1.7 hundredths of his height is drawn in before anything is cut down, or it ends as splinters; (.15, 80). Horns, claws and straws he is to keep must be stouter than that: put them on again with s.rod in `shape`; it says so when a rod leaves the box of the raw sculpt and would be cut off
  spare(p, n)     1 where something may stay as thin as it is: claws, the tips of horns
  bare(p, n)      1 where the raw sculpt has nothing to say about the relief, because `shape` put this place there: the skin counts as smooth, paint and q.lift do the rest
  fine, gaps      into how many cubes the height is cut for the closed shell (290); gaps of so many cubes are filled (2)
  shape(s)        carves this heap of cubes before the skin is drawn round it, see class Solid: rods put on or cut off, scabs taken off a roof
  calm            [(where(p, n), rounds)]: places made smooth before they are cut down (gills, fur): their fine relief comes back as paint
  big             [((x, y, z), radius, how much larger)]: balls inside which the body is held larger while it is cut down: more triangles there (the face, the hands)
  matter(p, n)    how much a turn of the surface counts, 1 = as everywhere
  tris, px        triangles near, middle, far; points of the picture
  reach           how far a ray looks for the raw skin, metres
  outer(p, n)     1 where the outermost skin counts and not the nearest (what `shape` has taken away)
  field           how much of the picture belongs to the far version alone (.042)
  even, quiet     how much of the painted light goes: by the direction of the skin (.8); and over places, [(radius in metres, how much), ...]: what is lighter or darker over a larger stretch is no paint but shadow. A second, small radius makes spotted skin quieter
  paint(q)        the colours, see below; returns A (OKLab), shine, own light. Own light: 0 none; .10 to .60 gills and the like, faint until the game raises them; from .76 on eyes, always bright. Which hue it has the game decides (amber or blue green): what counts here is only how light it is painted
                  What is fine comes twice, and each has its place. As RELIEF: `slopes` lays what the raw sculpt has and the thin body lacks into a picture of its own (<name>_n), which the game puts under its own light. A painter may add to it: q.lift, metres (cracks, seams, gills), and q.rough, how rough the skin is from close by (or `pores` in the table, .05 to .10, one number for all of him).
                  As PAINT: only what light does not do by itself. Dark in the cracks (q.crease()), dirt about them, worn edges
  relief, hollow  how strongly light from above is painted onto what is fine (.45, or a function of q; the game lights it a second time, so 1 makes brick steps of it), and how dark its hollows are (1.5)
  grain, clean    colours finer than so many metres are taken back (.002): more takes the drawing of small ones away; how much of single light and dark specks goes (.3)
  meta            what the game wants to know: eye (height of the eyes), weapon (a word of its own for each kind), wild (the first letters of its motions), solid=1 (closed everywhere), great=1 (one of the great ones: its near version is drawn up to 7 m instead of 4.6, the middle one up to 17 instead of 11),
                  lamp [x, y, z, how far, bone]: a light it carries, raised while it plays `slam`"""
import os
for v_ in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ.setdefault(v_, '4')
os.environ.setdefault('CUDA_VISIBLE_DEVICES', '-1')
import sys, json, time, pickle, subprocess, numpy as np, cv2
ART = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); sys.path.insert(0, ART)
import paths as P_
from goods import glb, cast, scene, smooth_dirs, places, around, fill, even, closed, seen, lin, gam, lab, rgb, lch, hue, chroma, near, ss, nz, mix, clouds as clouds_, finish
MORE = []; F = np.float32; GEN = os.environ.get('WARTABLE_GEN', P_.DATA+'/gen').replace('\\', '/'); TRY = P_.TMP+'/live'; T0 = time.time(); cv2.setNumThreads(4)
def most():
    """the most memory this run has taken so far, in megabytes"""
    try:
        import ctypes, ctypes.wintypes as w
        class M(ctypes.Structure): _fields_ = [('cb', w.DWORD), ('f', w.DWORD)]+[(k, ctypes.c_size_t) for k in 'abcdefgh']
        m = M(); m.cb = ctypes.sizeof(M); k = ctypes.windll.kernel32; k.GetCurrentProcess.restype = w.HANDLE; g = ctypes.windll.psapi.GetProcessMemoryInfo; g.argtypes = [w.HANDLE, ctypes.POINTER(M), w.DWORD]; g(k.GetCurrentProcess(), ctypes.byref(m), m.cb); return m.a/1e6
    except Exception: return 0.
def clouds(at, size, seed, n=14):
    """soft unrest (goods.py), worked out in small portions: three million places at once took a gigabyte"""
    return np.concatenate([clouds_(at[i:i+100000], size, seed, n) for i in range(0, max(len(at), 1), 100000)])
say = lambda *a: print(f'{time.time()-T0:6.1f} s {most():5.0f} MB ', *a, flush=True)
def home(n): os.makedirs(f'{TRY}/{n}/look', exist_ok=True); return f'{TRY}/{n}'
def keep(n, step, **a): f = f'{home(n)}/{step}.npz'; np.savez(f+'.new.npz', **a); os.replace(f+'.new.npz', f)
def got(n, step): z = np.load(f'{home(n)}/{step}.npz', allow_pickle=False); return {k: z[k] for k in z.files}
class Q:
    """what the functions of the table are asked with"""
    def __init__(s, **k): s.__dict__.update(k)
hexa = lambda h: lin(np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], F)/255)
step = lambda x, a, b: ss(0, 1, (np.asarray(x, F)-a)/(b-a))                      # 0 at a, 1 at b, whichever of them is larger

# ================================================================================ the bones everybody in the game has (rig.py)
BONES = ['pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'Head']+[f'{b}_{s}' for s in 'lr' for b in ('clavicle', 'upperarm', 'lowerarm', 'hand')]+[f'{b}_{s}' for s in 'lr' for b in ('thigh', 'calf', 'foot', 'ball')]
PAR = [-1, 0, 1, 2, 3, 4, 3, 6, 7, 8, 3, 10, 11, 12, 0, 14, 15, 16, 0, 18, 19, 20]
class Rig:
    """names, what hangs on what, where the joints are, and for each bone the lines it consists of"""
    def __init__(s, n):
        c = T[n]; g = c['J']; e = c.get('ends', {}); L = c.get('lines', {}); s.names, s.par = list(BONES), list(PAR); two = lambda d, b, i: np.array(d[b] if b in d else (lambda v: (v[0]*(-1 if b[-1] == 'r' else 1), v[1], v[2]))(d[b[:-2]]), float) if b in d or b[:-2] in d else None
        for slot, v in c.get('extra', {}).items(): i = BONES.index(slot); s.names[i] = v[0]; s.par[i] = BONES.index(v[1]) if v[1] in BONES else s.names.index(v[1])
        for ch in c.get('chains', []):
            for k, b in enumerate(ch['bones']): s.names.append(b); s.par.append(s.names.index(ch['on'] if k == 0 else ch['bones'][k-1]))
        s.n = len(s.names); s.J = np.zeros((s.n, 3)); s.used = np.ones(s.n, bool)
        for i, b in enumerate(s.names):
            v = two(g, b, i)
            if v is None: s.J[i] = s.J[s.par[i]]; s.used[i] = False                  # a place nobody needs here: it lies on the one before it and holds nothing
            else: s.J[i] = v
        s.lines = []
        for i, b in enumerate(s.names):
            if not s.used[i]: s.lines.append([]); continue
            l = L.get(b)
            if l is None and b[:-2] in L: l = [tuple((p[0]*(-1 if b[-1] == 'r' else 1), p[1], p[2]) for p in q) for q in L[b[:-2]]]
            if l is None:
                kids = [j for j in range(s.n) if s.par[j] == i and s.used[j] and s.names[j] not in s.own(c)]; t = two(e, b, i); l = [(s.J[i], s.J[j]) for j in kids if not (b == 'spine_03' and s.names[j][:8] == 'clavicle') and not (b == 'pelvis' and s.names[j][:5] == 'thigh')]+([(s.J[i], t)] if t is not None else [])
            s.lines.append([(np.array(a, float), np.array(z, float)) for a, z in l] or [(s.J[i], s.J[i]+1e-3)])
        side = lambda d, b, o: d.get(b, d.get(b[:-2] if b[-2:] in ('_l', '_r') else b, o)); s.wide = np.array([side(c.get('wide', {}), b, .2) for b in s.names], float); s.soft = np.array([side(c.get('soft', {}), b, s.wide[i]*.5) for i, b in enumerate(s.names)], float); s.stiff = np.array([b in c.get('stiff', ()) or b[:-2] in c.get('stiff', ()) for b in s.names])
    @staticmethod
    def own(c): return {v[0] for v in c.get('extra', {}).values()} | {b for ch in c.get('chains', []) for b in ch['bones']}

# ================================================================================ the table
def lifted(q, L=.335, foot=.35):
    """for a dark sculpt with fine drawing: its own paint, the middle raised to L (OKLab, .335 is brightness 22), what is darker keeps its distance; a little darker towards the ground"""
    A = q.A.copy(); l = A[:, 0]; m = np.median(l); A[:, 0] = (L+(l-m)*np.where(l < m, .75, 1.))*(.78+.22*step(q.at[:, 1], .0, foot*q.high)); return A, np.full(len(A), .06, F), np.zeros(len(A), F)
def plain(q):
    """colours as they are: only the light painted into the sculpt is taken out"""
    return q.A, np.full(len(q.A), .06, F), np.zeros(len(q.A), F)
# ---------------------------------------------------------------- Gloamcap: the cap is a roof that leans back. rim(p): how far out from the stalk; under(p): the height of its gills there
rim = lambda p: np.hypot(p[:, 0], p[:, 2]+.02)
under = lambda p: 2.295+.30*p[:, 2]
def capped(q):
    """the cap: everything above the plane of its gills. Where the head grows into it the border lies higher, so that brow and eyes stay with the head; at the rim lower, because it hangs"""
    p = q.p; r = rim(p); up = p[:, 1] > under(p)-.045+.10*step(r, .66, .50)-.15*step(r, .70, 1.0); up &= p[:, 1] > 1.92; l = np.where(up, q.i['cap'], q.l); l[~up & (q.l == q.i['cap'])] = q.i['Head']; return l
def gc_calm(): return [(lambda p, n: (p[:, 1] > under(p)-.12)*(n@nz(np.array([0, 1, -.30], F)) < -.25)*step(rim(p), .42, .52), 14), (lambda p, n: (p[:, 1] > under(p)+.12)*step(rim(p), 1.12, .96), 3)]          # the gills are made flat: their lines come back as paint
def gc_shape(s):
    """the loose scabs go off the roof: seen from the middle of the cap, nothing may stand further out than most of what lies round it, and nothing under it stays hollow"""
    from scipy.ndimage import gaussian_filter, percentile_filter, grey_dilation, distance_transform_edt, map_coordinates
    c = np.array([0, 2.30, -.02]); up = nz(np.array([0, 1, -.30])); a = nz(np.array([1., 0, 0])); b = np.cross(up, a)
    def polar(p): d = p-c; r = np.maximum(np.linalg.norm(d, axis=-1), 1e-6); t = np.degrees(np.arccos(np.clip(d@up/r, -1, 1))); f = np.arctan2(d@b, d@a); return r, t, np.stack([t*np.cos(f), t*np.sin(f)])/1.5+75
    p, n = s.P, s.N; r, t, q = polar(p); roof = (p[:, 1] > under(p)+.045) & ((n*(p-c)).sum(1) > .35*r) & (t < 88); i = np.round(q[:, roof]).astype(int).clip(0, 149); r = r[roof]; o = np.lexsort((r, i[1], i[0])); key = i[0][o]*150+i[1][o]; last = np.r_[key[1:] != key[:-1], True]; H = np.zeros((150, 150)); H[i[0][o][last], i[1][o][last]] = r[o][last]; _, x = distance_transform_edt(H == 0, return_indices=True); H = H[tuple(x)]; B = percentile_filter(H, 42, 9); m = np.clip(gaussian_filter(grey_dilation(((H-B) > .020).astype(float), 3), .9)*1.5, 0, 1); H = gaussian_filter(H+(gaussian_filter(B, 1.)-H)*m, .8)
    G, p = s.box((-1.6, 1.85, -1.6), (1.6, 3.4, 1.6)); r, t, q = polar(p); h = map_coordinates(H, q.reshape(2, -1), order=1).reshape(r.shape); k = step(p[..., 1]-under(p.reshape(-1, 3)).reshape(r.shape), .05, .11)*step(t, 80, 68); at = lambda d: np.clip((h+d-r)/s.cell+.5, 0, 1); N = np.minimum(G, at(.004)); N = np.where(r > h-.16, np.maximum(N, at(-.016)), N); G += (N-G)*k
def gc_band(p): x, y, z = p.T; a = np.arctan2(x, z); return step(abs(y-(.87+.13*step(np.cos(a), .8, -.4)+.03*np.sin(a*2+.6))), .20, .13)*step(np.hypot(x, z), .50, .60)*(abs(x) < .95)          # where the roots run round his belly
def gc_matter(p, n): r = rim(p); cap = p[:, 1] > under(p)-.10; return np.where(cap & (r > .5), np.where(n[:, 1] > 0, .70, .40), 1+.9*gc_band(p))
def gc_room(p, n):
    """how much of the picture each place gets: the face most, what nobody looks at least"""
    face = step(np.linalg.norm((p-[0, 2.08, .45])/[.46, .46, .42], axis=1), 1.25, .8); hand = step(abs(p[:, 0]), 1.02, 1.16); cap = p[:, 1] > under(p)-.10; r = rim(p); top = cap & (n[:, 1] > .2); g = cap & (n[:, 1] < -.2) & (r > .45); sole = (p[:, 1] < .06) & (n[:, 1] < -.6); low = (p[:, 1] < .75) & (n[:, 1] < -.5); return np.where(sole, .45, np.where(low, .7, np.where(top, .82, np.where(g, .85, 1+.55*face+.12*hand))))
def gc_parts(q):
    """0 skin, 1 roof, 2 gills. The neck of the cap, where his forehead grows into it, is skin"""
    c = q.who('cap') > .5; n = q.N@nz(np.array([0, 1, -.30], F)); r = rim(q.at); neck = (r < .60) & (n > -.62) & (n < .5) & (q.at[:, 1] < under(q.at)+.16); return np.where(c & ~neck, np.where((n < -.12) & (r < 1.02), 2, 1), 0)
def gc_lines(q):
    """the gills as unbroken rays: what is lighter there than its neighbours to the left and right, taken together from the stalk outward; 0 to 1"""
    from scipy.ndimage import gaussian_filter1d as g1, map_coordinates
    m = q.part == 2; p = q.at[m]; na, nr = 1700, 50; a = (np.arctan2(p[:, 0], p[:, 2]+.02)/(2*np.pi) % 1)*na; r = (rim(p)-.36)/.74*nr; k = np.clip(r.astype(int), 0, nr-1)*na+np.clip(a.astype(int), 0, na-1); two = lambda v: g1(g1(np.bincount(k, v, na*nr).reshape(nr, na), 5, 0, mode='nearest'), .7, 1, mode='wrap'); v = two(q.R[m, 0]+.15*q.fine[m])/np.maximum(two(np.ones(len(p))), 1e-6); d = g1(v, .6, 1, mode='wrap')-g1(v, 2.8, 1, mode='wrap'); d = d/np.sqrt(g1(g1(d*d, 60, 1, mode='wrap'), 8, 0, mode='nearest')+1e-9); o = np.zeros(len(m), F); o[m] = step(map_coordinates(d, [r-.5, a-.5], order=1, mode='grid-wrap'), -.35, 1.1); return o
def gc_belt(q):
    """the braided roots round the belly and the ones round his forearms, 0 to 1: where they run, and there what is darker than the skin beside it"""
    x, y, z = q.at.T; a = np.arctan2(x, z); mid = .87+.13*step(np.cos(a), .8, -.4)+.03*np.sin(a*2+.6); b = step(abs(y-mid), .24, .17)*step(np.hypot(x, z), .50, .60)*(abs(x) < .95)*(y < 1.35); f = step(abs(abs(x)-1.15-.10*(y-1.65)), .17, .11)*(y > 1.25)*(q.part == 0); w = np.maximum(b, f); L = q.R[:, 0]; k = w*step(L-around3(q.at, q.n, L, .22)[:, 0], .015, -.045); return (w*np.maximum(k*.6, step(around3(q.at, q.n, k, .030)[:, 0], .25, .50))).astype(F)
EYES = ((-.155, 2.236, .467), (.170, 2.243, .465))
def gloam(q):
    """dull and dark: his skin like the hide of an old elephant, bark round his belly, a plum-brown roof, and gills that hardly shine"""
    x, y, z = q.at.T; g = q.part; own = np.zeros(len(g), F); L = q.A[:, 0]; open_ = q.soft(q.fine, 1.5); shine = np.where(g == 0, .04+.05*step(open_, .55, .95), np.where(g == 1, .03+.05*step(open_, .55, .95), .04)).astype(F)
    A = q.turned([('#50473f', 1.1, .55), ('#432e2d', 1.25, .7), ('#352a24', 1.2, .5)]); k = gc_belt(q); B = lab(hexa('#2b2420'))[None]+(q.A-np.median(q.A[g == 0], 0))*np.array([1.0, .4, .4], F); B[:, 0] += .30*(np.clip(open_, .2, 1)-.72); A = mix(A, B, k*.9); shine = mix(shine[:, None], np.full((len(g), 1), .09, F), k)[:, 0]
    front = step(q.N[:, 2], -.15, .40)*(g == 0)*(1-k); pale = step(np.linalg.norm((q.at-[0, 1.24, .30])/[.62, .52, .55], axis=1), 1.15, .55)*front; snout = step(np.linalg.norm((q.at-[0, 2.03, .60])/[.30, .24, .26], axis=1), 1.15, .5)*front; tip = step(np.hypot(x, z), 1.26, 1.44)*(q.who('hand_l', 'hand_r') > .5); A = A+(lab(hexa('#7c6e5c'))-lab(hexa('#50473f')))[None]*(.85*pale+.45*snout+.40*tip)[:, None]
    A[:, 0] *= np.where(g == 0, (.66+.34*step(y, .0, 1.05))*(1+.10*step(y, 1.5, 2.2))*(1-.14*step(q.N[:, 2], .05, -.6)), 1); nail = (q.who('foot_l', 'foot_r') > .5)*step(z, .28, .36)*step(y, .03, .06)*step(y, .16, .10)+(q.who('hand_l', 'hand_r') > .5)*step(np.hypot(x, z), 1.40, 1.52); nail = nail*step(L-around3(q.at, q.n, L, .09)[:, 0], .0, .07); A[:, 0] += .07*nail*(g == 0); s = step(np.minimum(q.rise, 2.2*(q.rise-q.soft(q.rise, 16))), .007, .014)*(g == 1); A = mix(A, lab(hexa('#5d4f47'))[None]+np.clip((q.A-np.median(q.A[g == 1], 0))*np.array([.8, .4, .4], F), [-.12, -.02, -.02], [.025, .02, .02]).astype(F), s*.75); shine = np.where(s > .3, .02, shine).astype(F); A[:, 0] *= np.where(g == 1, 1+.13*clouds(q.at, .55, 5)+.05*clouds(q.at, .16, 6), 1); A[:, 0] -= .8*np.maximum(A[:, 0]-.41, 0)*(g == 1)          # lighter: nails, and the crusts on the roof (they stand out in the sculpt; here they lie in the paint), dull, or he wears white dots; the roof itself damp in some places and dry in others
    k = gc_lines(q); A[:, 0] *= np.where(g == 2, .72+.55*k, 1); line = k*step(rim(q.at), 1.03, .86)*step(rim(q.at), .47, .62)*(.55+.45*step(rim(q.at), 1.0, .6)); own = np.maximum(own, .176*step(line, .10, .42))
    for e in EYES:          # a narrow eye under a heavy lid that falls towards the nose; it glows from below, deep in its hole
        u, v, w = ((q.at-e)/[.036*np.sign(e[0]), .016, .05]/(1+.8*q.afar[:, None])).T; lid = v+.30-.42*u; d = np.sqrt(u*u+v*v+w*w); k = step(d, 1.22, .60)*step(lid, .72, .18)*(g == 0); own = np.maximum(own, k*.80); f = np.repeat(lab(hexa('#a39c86'))[None], len(k), 0); f[:, 0] *= .50+.50*step(v, .35, -.55)*step(abs(u), 1.1, .2); A = mix(A, f, k); s = step(d, 2.7, 1.0)*(1-k)*(g == 0); A[:, 0] *= 1-.50*s
    return A.astype(F), shine, own.astype(F)
# ---------------------------------------------------------------- Bramblehare: fur in clumps, long ears, long flat feet
def bh_head(p): return step(np.linalg.norm((p-[0, 1.22, .24])/[.26, .30, .34], axis=1), 1.15, .85)
def bh_fur(p, n): return (1-.75*bh_head(p))*step(p[:, 1], .10, .20)*(p[:, 1] < 1.42)*step(abs(p[:, 0]), .92, .82)
ANTLER = [((.10, 1.445, .345), (.21, 1.477, .308), .025, .020), ((.21, 1.477, .308), (.27, 1.508, .285), .020, .019), ((.27, 1.508, .285), (.352, 1.576, .318), .019, .015), ((.205, 1.480, .335), (.234, 1.556, .366), .019, .014), ((.225, 1.476, .312), (.310, 1.444, .290), .019, .014)]
def bh_antler(p):
    """how far each place is from the middle lines of his antlers"""
    p = np.c_[abs(p[:, 0]), p[:, 1], p[:, 2]]; o = np.full(len(p), 9.)
    for a, b, *_ in ANTLER: a, d = np.array(a), np.array(b)-np.array(a); o = np.minimum(o, np.linalg.norm(p-a-np.clip(((p-a)@d)/(d@d), 0, 1)[:, None]*d, axis=1))
    return o
def bh_own(q): return np.where((bh_antler(q.p) < .045) & (abs(q.p[:, 0]) > .135) & (q.p[:, 1] < 1.60), q.i['Head'], q.l)          # his antlers sit on the skull, not on the ears
def bh_shape(s):
    """his thorn antlers become as thick as a thumb, or nothing is left of them; the thread that hangs under his chin goes"""
    for a, b, r0, r1 in ANTLER:
        for x in (1, -1): s.rod((a[0]*x, a[1], a[2]), (b[0]*x, b[1], b[2]), r0, r1)
    w = ((.008, 1.026, .470), (.018, 1.002, .430), (.026, .986, .396), (.036, .973, .360))
    for a, b in zip(w, w[1:]): s.rod(a, b, .014, cut=True)
def bh_room(p, n): face = bh_head(p); ear = p[:, 1] > 1.52; sole = (p[:, 1] < .04) & (n[:, 1] < -.6); return np.where(sole, .4, np.where(ear, .75, 1+1.3*face))
def bh_parts(q):
    """0 fur, 1 moss round the neck, 2 ears, 3 horn and claws"""
    x, y, z = q.at.T; moss = (chroma(q.R) > .045) & (hue(q.R) > 88) & (y > .82) & (y < 1.40); ear = q.who('ear0_l', 'ear0_r', 'ear1_l', 'ear1_r') > .5; horn = (bh_antler(q.at) < .026) & (abs(x) > .13) | (q.who('hand_l', 'hand_r') > .5) & (abs(x) > .98) | (y < .07) & (z > .17); return np.where(horn, 3, np.where(ear, 2, np.where(moss, 1, 0)))
def hare(q):
    """dull russet fur, dark at its roots and towards the ground, a paler breast; moss; ears like old leather"""
    x, y, z = q.at.T; g = q.part; own = np.zeros(len(g), F); open_ = q.soft(q.fine, 1.5); shine = np.where(g == 0, .03, np.where(g == 1, .02, np.where(g == 2, .05, .14))).astype(F)*(.5+.5*step(open_, .5, .95))
    A = q.turned([('#503a2b', 1.1, .7), ('#33361f', 1.1, .8), ('#47322a', 1.1, .7), ('#4d3f2d', 1.2, .6)]); k = step(np.hypot(x/.30, (y-.72)/.34), 1.05, .55)*step(z, .08, .22)*(g == 0); A = mix(A, A+(lab(hexa('#6f604d'))-lab(hexa('#503a2b')))[None], k*.75); A[:, 0] *= (.74+.26*step(y, .0, .75))*(1+.10*step(y, 1.0, 1.35))
    for e in ((.100, 1.314, .447), (-.114, 1.306, .445)): d = np.linalg.norm((q.at-e)/[.030, .021, .036], axis=1)/(1+.6*q.afar); k = step(d, 1.15, .75)*(g == 0); hole = step(d, .56, .36)*(1-q.afar); own = np.maximum(own, k*.78*(1-hole)); f = np.repeat(lab(hexa('#a39c86'))[None], len(k), 0); f[:, 0] *= .55+.45*step(y-e[1], .012, -.014); A = mix(A, mix(f, np.repeat(lab(hexa('#14100d'))[None], len(k), 0), hole), k); shine = np.where(k*hole > .5, .20, shine).astype(F); s = step(d, 2.6, 1.)*(1-k)*(g == 0); A[:, 0] *= 1-.45*s
    return A.astype(F), shine, own.astype(F)
SPOKES = [((0, 2.62, -.02), (r*np.sin(a), 2.60+.30*r*np.cos(a), r*np.cos(a)-.02)) for a in np.arange(8)*np.pi/4 for r in (.92,)]
T = dict(
  gloamcap=dict(no=65, raw='gloamcap_gen2', high=3.2, crumbs=.06, shift=(0, -.05), tris=(11700, 4400, 1300), px=2048, reach=.11,
    J=dict(pelvis=(0, .80, -.04), spine_01=(0, 1.00, -.04), spine_02=(0, 1.26, -.04), spine_03=(0, 1.52, -.06), neck_01=(0, 1.84, -.04), Head=(0, 2.05, .04), clavicle=(.22, 1.72, -.17), upperarm=(.62, 1.72, -.21), lowerarm=(.95, 1.67, -.19), hand=(1.24, 1.66, -.01), thigh=(.44, .68, -.04), calf=(.52, .42, -.02), foot=(.52, .17, -.07), cap=(0, 2.42, .02)),
    ends=dict(Head=(0, 2.40, .16), hand=(1.46, 1.52, .31), foot=(.54, .06, .28)), lines=dict(cap=SPOKES, Head=[((0, 2.05, .04), (0, 2.40, .16)), ((0, 2.08, .10), (0, 2.18, .62)), ((0, 2.02, .16), (0, 1.90, .58)), ((0, 1.98, .20), (.30, 1.74, .50)), ((0, 1.98, .20), (-.30, 1.74, .50))]), extra=dict(ball_l=('cap', 'Head')), stiff=('cap',), own=capped,
    wide=dict(pelvis=.60, spine_01=.62, spine_02=.60, spine_03=.50, neck_01=.42, Head=.40, clavicle=.24, upperarm=.21, lowerarm=.18, hand=.20, thigh=.25, calf=.24, foot=.26, cap=.50),
    soft=dict(pelvis=.20, spine_01=.20, spine_02=.20, spine_03=.18, neck_01=.16, Head=.12, clavicle=.14, upperarm=.11, lowerarm=.08, hand=.05, thigh=.15, calf=.09, foot=.06, cap=.10),
    gaps=1, shape=gc_shape, outer=lambda p, n: (p[:, 1] > under(p)+.10) & (n[:, 1] > .1), calm=gc_calm(), matter=gc_matter, room=gc_room, parts=gc_parts, big=[((0, 2.08, .42), .50, 1.45), ((1.40, 1.60, .16), .32, 1.25)],
    quiet=[(.224, .7), (.08, .6), (.02, .72)], hollow=1.35, relief=lambda q: np.where(q.part == 1, 1.8-1.2*step(q.rise, .006, .013), 1.), paint=gloam, face=(0, 2.12, .3, .52), meta=dict(eye=2.25, weapon='gloam', wild='gc_', solid=1, great=1, lamp=[0, 2.28, .30, 1.6, 17])),
  bramblehare=dict(no=64, raw='bramblehare_gen2', high=2.05, crumbs=.05, shift=(0, .06), tris=(9000, 3400, 1100), px=1024, reach=.075, cubes=115,
    J=dict(pelvis=(0, .42, -.06), spine_01=(0, .56, -.08), spine_02=(0, .73, -.09), spine_03=(0, .91, -.08), neck_01=(0, 1.09, .02), Head=(0, 1.21, .13), clavicle=(.12, 1.02, -.05), upperarm=(.36, 1.02, -.05), lowerarm=(.63, .985, -.05), hand=(.88, .95, .02), thigh=(.23, .42, -.03), calf=(.32, .27, .14), foot=(.30, .11, -.10), ball=(.36, .045, .12), ear0=(.10, 1.50, .28), ear1=(.24, 1.76, .33)),
    ends=dict(Head=(0, 1.20, .55), hand=(1.04, .90, .06), ball=(.40, .03, .24), ear1=(.38, 2.02, .40)), chains=[dict(bones=['ear0_'+s, 'ear1_'+s], on='Head', end=(x, 2.02, .40), stiff=.55, drag=.07, grav=.12, rad=.02, kind=3) for s, x in (('l', .38), ('r', -.38))],
    wide=dict(pelvis=.34, spine_01=.34, spine_02=.34, spine_03=.32, neck_01=.24, Head=.26, clavicle=.17, upperarm=.13, lowerarm=.12, hand=.10, thigh=.19, calf=.11, foot=.10, ball=.10, ear0=.10, ear1=.10),
    soft=dict(pelvis=.11, spine_01=.11, spine_02=.11, spine_03=.10, neck_01=.09, Head=.07, clavicle=.09, upperarm=.07, lowerarm=.055, hand=.035, thigh=.09, calf=.05, foot=.035, ball=.03, ear0=.05, ear1=.07),
    own=bh_own, shape=bh_shape, calm=[(bh_fur, 4)], quiet=[(.144, .75), (.05, .7), (.016, .5)], room=bh_room, parts=bh_parts, big=[((0, 1.22, .30), .30, 1.35)], paint=hare, face=(0, 1.25, .3, .36), meta=dict(eye=1.32, weapon='hare', wild='bh_', solid=1)),
)

# ================================================================================ the sculpt out of its file
def raw(n):
    import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
    c = T[n]; P, N, U, I, im = glb(f"{GEN}/{c['raw']}/body.glb"); q = np.round((P-P.min(0))*1e5).astype(np.int64); _, a, b = np.unique((q[:, 0]*400009+q[:, 1])*400009+q[:, 2], return_index=True, return_inverse=True); W = P[a].astype(float); J = b.reshape(-1)[I]; ok = (J[:, 0] != J[:, 1]) & (J[:, 1] != J[:, 2]) & (J[:, 0] != J[:, 2]); I, J = I[ok], J[ok]
    k, l = cc(sp.coo_matrix((np.ones(len(J)*2, np.int8), (np.r_[J[:, 0], J[:, 1]], np.r_[J[:, 1], J[:, 2]])), (len(W),)*2), directed=False); lo = np.full((k, 3), 9.); hi = -lo; np.minimum.at(lo, l, W); np.maximum.at(hi, l, W); big = np.linalg.norm(hi-lo, axis=1) > c.get('crumbs', .06); ok = big[l[J[:, 0]]]; I, J = I[ok], J[ok]; say(f'{k} pieces, {int(big.sum())} kept, {len(J)} triangles')
    uv = U[I]; u = np.unique(J); lo, hi = W[u].min(0), W[u].max(0); s = c['high']/(hi[1]-lo[1]); W = (W-[0, lo[1], 0])*s+[c.get('shift', (0, 0))[0], 0, c.get('shift', (0, 0))[1]]
    if np.einsum('ij,ij->i', W[J[:, 0]], np.cross(W[J[:, 1]], W[J[:, 2]])).sum() < 0: J, uv = J[:, ::-1], uv[:, ::-1]; say('turned inside out')
    if 'mend' in c:
        h, w = im.shape[:2]; m = uv.mean(1); q = Q(col=im[np.clip((m[:, 1]*h).astype(int), 0, h-1), np.clip((m[:, 0]*w).astype(int), 0, w-1)], n=smooth_dirs(W, J)); W, stay = c['mend'](W, J, q)
        if stay is not None and not stay.all():
            J, uv = J[stay], uv[stay]; of = np.zeros((len(W)+4096, 2), F); of[J.reshape(-1)] = uv.reshape(-1, 2); a = len(J); W, J = closed(W.astype(F), J.astype(np.int64)); W = W.astype(float); x = J[a:]; z = of[x]; z[:, 2] = z[:, 0]; uv = np.r_[uv, z]; say(f'{(~stay).sum()} triangles cut away')
    u, J = np.unique(J, return_inverse=True); J = J.reshape(-1, 3).astype(np.int32); W = W[u].astype(F); keep(n, 'raw', W=W, J=J, uv=np.round(np.clip(uv, 0, 1)*65535).astype(np.uint16), im=cv2.imencode('.jpg', im[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 96])[1]); say('from', W.min(0).round(3), 'to', W.max(0).round(3), len(W), 'points')
def picture(z): return cv2.imdecode(z['im'], cv2.IMREAD_COLOR)[..., ::-1]

# ================================================================================ pictures by rays: the light of the field, or plain clay
KEY = nz(np.array([-.60, .62, .50], F)); KEYC, SKY, GND = (np.array(v, F) for v in ((1.82, 1.55, 1.18), (.40, .48, .61), (.255, .23, .22))); LUM = np.array([.3, .59, .11], F)
class Body:
    def __init__(s, P, I, N=None, uv=None, im=None, col=None, ao=None, wild=None, slope=None):
        s.P, s.I = np.ascontiguousarray(P, F), np.ascontiguousarray(I, np.int32); s.N = smooth_dirs(s.P, s.I) if N is None else np.asarray(N, F); s.uv, s.im, s.col, s.ao, s.wild = uv, im, col, ao, wild; s.sc = scene(s.P, s.I); s.slope = slope          # wild: a finished figure, lit as be03 lights the beasts in the game (the relief of the raw sculpt out of its picture of slopes, the lamp it carries: place, how far)
    def tap(s, i, w, im=None):
        """paint and shine at places of triangles"""
        im = s.im if im is None else im
        if im is None: c = s.col[s.I[i]] if s.col is not None and len(s.col) == len(s.P) else None; return ((c*w[..., None]).sum(1) if c is not None else s.col[i] if s.col is not None else np.full((len(i), 3), .22, F)), np.full(len(i), .10, F)
        h, k = im.shape[:2]; t = (s.uv[i].astype(F)/(65535. if s.uv.dtype == np.uint16 else 1)*w[..., None]).sum(1); x, y = t[:, 0]*k-.5, t[:, 1]*h-.5; x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = (x-x0)[:, None].astype(F), (y-y0)[:, None].astype(F); g = lambda a, b: im[np.clip(y0+b, 0, h-1), np.clip(x0+a, 0, k-1)].astype(F)/255; o = (g(0, 0)*(1-fx)+g(1, 0)*fx)*(1-fy)+(g(0, 1)*(1-fx)+g(1, 1)*fx)*fy; return lin(o[:, :3]), (o[:, 3] if o.shape[1] > 3 else np.full(len(o), .06, F))
    def lean(s, i, w, N):
        """which way the raw skin looks at places of triangles, out of the picture of slopes: the sums of SLOPE in js/actors.js, with two sides of the triangle in place of dFdx and dFdy"""
        h, k = s.slope.shape[:2]; f = s.I[i]; u = s.uv[i].astype(np.float64)/(65535. if s.uv.dtype == np.uint16 else 1); T_, B, _ = axes(s.P[f[:, 1]]-s.P[f[:, 0]], s.P[f[:, 2]]-s.P[f[:, 0]], u[:, 1]-u[:, 0], u[:, 2]-u[:, 0], N); t = (u*w[..., None]).sum(1); x, y = t[:, 0]*k-.5, t[:, 1]*h-.5; x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = (x-x0)[:, None], (y-y0)[:, None]; g = lambda a, b: s.slope[np.clip(y0+b, 0, h-1), np.clip(x0+a, 0, k-1), :2].astype(F)/127.5-1; q = (g(0, 0)*(1-fx)+g(1, 0)*fx)*(1-fy)+(g(0, 1)*(1-fx)+g(1, 1)*fx)*fy; return nz(T_*q[:, :1]+B*q[:, 1:]+N*np.sqrt(np.maximum(.04, 1-(q*q).sum(1)))[:, None]).astype(F)
def axes(e1, e2, d1, d2, N):
    """which way the picture runs on the body, to the right and downward, as the shader of the game finds it. e1, e2: two sides of a triangle, d1, d2: the same two in the picture. And how far apart two places of the picture lie on the body that are 1 apart in it"""
    r1, r2 = np.cross(e2, N), np.cross(N, e1); T_, B = r1*d1[:, :1]+r2*d2[:, :1], r1*d1[:, 1:]+r2*d2[:, 1:]; D = (e1*r1).sum(1); s = 1/np.sqrt(np.maximum((T_*T_).sum(1), (B*B).sum(1))+1e-30); g = np.sign(D)*s; return T_*g[:, None], B*g[:, None], abs(D)*s
def view(v, W, H):
    """v: yaw, pitch (degrees), how far (None: no depth, and the last number is metres across), what it looks at, field of view across. Where every ray starts and goes, and the three axes"""
    y, e, far, at, fov = v; a, e = np.radians(y), np.radians(e); f = np.array([np.sin(a)*np.cos(e), np.sin(e), np.cos(a)*np.cos(e)]); r = np.array([np.cos(a), 0, -np.sin(a)]); u = np.cross(f, r); X, Y = np.meshgrid((np.arange(W)+.5)/W*2-1, (1-(np.arange(H)+.5)/H*2)*H/W); X, Y = X.reshape(-1, 1), Y.reshape(-1, 1); at = np.array(at, float)
    if far is None: return (at+f*20+(r*X+u*Y)*fov/2).astype(F), np.repeat(-f[None].astype(F), W*H, 0), (r, u, f)
    t = np.tan(np.radians(fov)/2); return np.repeat((at+f*far).astype(F)[None], W*H, 0), nz(-f+(r*X+u*Y)*t).astype(F), (r, u, f)
def ember(k, dusk): m = lambda p, q, k: np.array(p, F)+(np.array(q, F)-np.array(p, F))*k; return m(m((.392, .127, .013), (.807, .456, .098), k), m((.0137, .159, .162), (.212, .584, .497), k), dusk)
def field(al, a, N, V, ao, sh, y, far, dusk=0., heat=0., glow=None, smooth=None):
    """the light of the field on a figure: FS in js/actors.js, line by line"""
    m = lambda p, q, k: p+(q-p)*k; al = al.copy(); sp = np.minimum(a*2, 1); gl = np.clip(a*2-1, 0, 1); d = ss(-.18, .92, (N@KEY))*m(.12, 1, sh); up = N[:, 1]*.5+.5; t = al; la = al@LUM; q = ss(1.4, 3.6, far); vf = ss(-.10, 1.5, y); al = la[:, None]+(al-la[:, None])*m(1.05, 1.2, vf)[:, None]; al = al*(m(.74, 1.08, vf)*m(m(.68, .54, q), m(1.08, 1.3, q), ss(.02, .30, la))*(1+.3*sp))[:, None]
    am = (GND+(SKY-GND)*up[:, None])*(.34+.92*ao)[:, None]; c = al*(1+.18*dusk)*(am*1.05+KEYC*(d*(.54+.46*ao))[:, None]); H = nz(KEY+V); nh, nv = np.maximum((N*H).sum(1), 0), np.maximum((N*V).sum(1), 0); c += ((nh**m(10., 70., sp))*sp*(.25+.75*sh)*2+(1-nv)**4*sp*.52*up)[:, None]*m(1., al*2.4, .65)*KEYC
    c = c if glow is None else c+al*glow; nv = nv if smooth is None else .7*np.maximum((smooth*V).sum(1), 0)+.3*nv; r = (1-nv)**3*ss(-.35, 1, N[:, 1]+.3)*(.3+.7*ao)*(1+.7*dusk); c += r[:, None]*m(np.array([.52, .6, .72], F), KEYC, .25)*(.3+al*1.3); lc = c@LUM; c *= np.clip((lc*15.3846+1e-4)**m(.28, .36, q), m(.82, .75, q), m(1.2, 1.5, q))[:, None]; c /= 1+np.maximum(c.max(1)-.6, 0)[:, None]*.8; g = t*1.25-(t@LUM)[:, None]*.25; return finish(c*(1-gl[:, None])+g*1.75*gl[:, None])
BACK = np.array([.085, .092, .080], F)
def shot(b, v, W=420, H=520, light='field', fine=2, dusk=0., heat=0., sky=0):
    """one picture (H, W, 3), 0 to 255. light: field, clay (only the shape), flat (only the paint). sky: so many rays a point find out how open it lies (for a raw body, which has no such number of its own)"""
    w, h = W*fine, H*fine; o, d, _ = view(v, w, h); i, t, u, k = cast(b.sc[0], o, d, 99.); m = np.nonzero(i >= 0)[0]; C = np.repeat(BACK[None], w*h, 0)
    if len(m):
        i, t, u, k = i[m], t[m], u[m], k[m]; w3 = np.stack([1-u-k, u, k], 1).astype(F); p = (o[m]+d[m]*t[:, None]).astype(F); N = nz((b.N[b.I[i]]*w3[..., None]).sum(1)).astype(F); V = -d[m]; N = np.where((N*V).sum(1, keepdims=True) < -.35, -N, N); al, a = b.tap(i, w3)
        if light == 'flat': C[m] = al
        else:
            sh = (cast(b.sc[0], p+N*.012+KEY*.004, np.repeat(KEY[None], len(p), 0), 99.)[0] < 0).astype(F); ao = (b.ao[b.I[i]]*w3).sum(1).astype(F) if b.ao is not None else around(p, N, b.sc[0], 1.2, sky, np.random.default_rng(1), .01).astype(F) if sky else np.full(len(p), .8, F)
            if light == 'clay': al, a = np.full_like(al, .30), np.full(len(al), .04, F)
            glow = nr = None
            if b.wild is not None and light != 'clay':
                own = ss(.54, .60, a); gill = own*(1-ss(.80, .87, a)); a = np.minimum(a, .22)*(1-own)+a*own; al = mix(al, ember(np.clip((al@LUM)*2.2+.35*heat, 0, 1)[:, None], dusk)*((1+.55*heat)*(1-gill)+(.30+1.25*heat)*gill)[:, None], own); a = a+.30*heat*gill; nr = N
                if b.slope is not None: N = b.lean(i, w3, N)
                if len(b.wild): q = np.array(b.wild[:3], F)-p; d2 = (q*q).sum(1)/b.wild[3]**2; glow = ember(np.clip(.35+.5*heat, 0, 1), dusk)*((1-own)*(.5+.5*ao)*np.maximum(0, (N*nz(q)).sum(1)*.8+.2)*np.maximum(0, 1-d2)**2*(.35+5.2*heat))[:, None]
            C[m] = field(al, a, N, V, ao, sh, p[:, 1], t, dusk, heat, glow, nr)
    C = np.clip(C, 0, 1).reshape(H, fine, W, fine, 3).mean((1, 3)); return np.clip(gam(C)*255+.5, 0, 255).astype(np.uint8)
def sheet(ims, names, cols, out):
    h, w = ims[0].shape[:2]; S = np.zeros((h*((len(ims)+cols-1)//cols), w*cols, 3), np.uint8)
    for i, (a, t) in enumerate(zip(ims, names)): a = np.ascontiguousarray(a); cv2.putText(a, t, (7, 18), 0, .48, (0, 0, 0), 3, cv2.LINE_AA); cv2.putText(a, t, (7, 18), 0, .48, (240, 236, 220), 1, cv2.LINE_AA); S[i//cols*h:(i//cols+1)*h, i % cols*w:(i % cols+1)*w] = a
    cv2.imwrite(out, S[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 91]); say(out); return out
def net(im, v, by=.5):
    """half metres over a picture without depth"""
    y, e, _, at, wide = v; H, W = im.shape[:2]; g = W/wide; im = np.ascontiguousarray(im); _, _, (r, u, f) = view(v, 2, 2); cx, cy = np.array(at)@r, np.array(at)@u
    for k in np.arange(-10, 10, by):
        x, z = int((k-cx)*g+W/2), int(H/2-(k-cy)*g); c = (255, 90, 80) if abs(k) < 1e-6 else (190, 170, 110)
        if 0 <= x < W: cv2.line(im, (x, 0), (x, H), c, 1); cv2.putText(im, f'{k:.1f}', (x+2, H-4), 0, .36, (255, 255, 255), 1, cv2.LINE_AA)
        if 0 <= z < H: cv2.line(im, (0, z), (W, z), c, 1); cv2.putText(im, f'{k:.1f}', (2, z-2), 0, .36, (255, 255, 255), 1, cv2.LINE_AA)
    return im
def stick(im, v, R):
    """the bones over a picture without depth"""
    H, W = im.shape[:2]; g = W/v[4]; _, _, (r, u, f) = view(v, 2, 2); at = np.array(v[3]); P = lambda p: (int(((p-at)@r)*g+W/2), int(H/2-((p-at)@u)*g)); im = np.ascontiguousarray(im)
    for i in range(R.n):
        if not R.used[i]: continue
        for a, z in R.lines[i]: cv2.line(im, P(a), P(z), (40, 255, 120) if R.stiff[i] else (80, 220, 255), 1, cv2.LINE_AA)
        if R.par[i] >= 0: cv2.line(im, P(R.J[R.par[i]]), P(R.J[i]), (255, 170, 60), 2, cv2.LINE_AA)
    for i in range(R.n):
        if R.used[i]: cv2.circle(im, P(R.J[i]), 4, (255, 40, 40), -1, cv2.LINE_AA); cv2.putText(im, R.names[i].replace('spine_0', 's').replace('clavicle', 'clav').replace('upperarm', 'arm').replace('lowerarm', 'fore'), (P(R.J[i])[0]+5, P(R.J[i])[1]-4), 0, .36, (255, 255, 160), 1, cv2.LINE_AA)
    return im
def sides(P, W=640):
    """front, left side, back, right side, above, below: without depth, all in the same measure"""
    lo, hi = P.min(0), P.max(0); m = (lo+hi)/2; w = max(hi[0]-lo[0], hi[1]-lo[1], hi[2]-lo[2])*1.06; return [(nm, (y, p, None, tuple(m), w)) for nm, y, p in (('front', 0, 0), ('left side', 90, 0), ('back', 180, 0), ('right side', 270, 0), ('above', 0, 89.9), ('below', 0, -89.9))]
def rawbody(n, W=None): z = got(n, 'raw'); P = z['W'] if W is None else W; return Body(P, z['J'], None, z['uv'], picture(z))
def peek(n, px=760):
    b = rawbody(n); R = Rig(n); V = sides(b.P); ims = [stick(net(shot(b, v, px, px, sky=6, fine=1), v), v, R) for _, v in V]; sheet(ims, [k for k, _ in V], 3, f'{home(n)}/look/peek.jpg')

# ================================================================================ what follows which bone
def cubes(P, I, cell):
    """how much of every small cube lies inside the body, 0 to 1, and where the first one begins. Counted along z; layers may lie in each other"""
    lo = P.min(0)-3*cell; nx, ny, nz_ = np.ceil((P.max(0)+3*cell-lo)/cell).astype(int); a = P[I]; fn = np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0])[:, 2]; sc = scene(P, I); X, Y = np.meshgrid(lo[0]+(np.arange(nx)+.5)*cell+1.3e-4, lo[1]+(np.arange(ny)+.5)*cell+.7e-4, indexing='ij'); N = nx*ny; at = np.zeros((N, nz_+1), F); ids = np.arange(N); w = np.zeros(N, int); o = np.stack([X.ravel(), Y.ravel(), np.full(N, lo[2]-.1)], 1).astype(F)
    def mark(r, z, s): q = np.clip((z-lo[2])/cell, 0, nz_-1e-3); k = q.astype(int); f = q-k; np.add.at(at, (r, k), s*(1-f)); np.add.at(at, (r, k+1), s*f)
    for _ in range(600):
        p, t, *_ = cast(sc[0], o, np.repeat(np.array([[0, 0, 1.]], F), len(o), 0), 99.); hit = p >= 0
        if not hit.any(): break
        ids, o, p, t = ids[hit], o[hit], p[hit], t[hit]; z = o[:, 2]+t; s = np.where(fn[p] < 0, 1, -1); old = w[ids]; new = old+s; en, ex = (old <= 0) & (new > 0), (old > 0) & (new <= 0); mark(ids[en], z[en], 1.); mark(ids[ex], z[ex], -1.); w[ids] = new; o = o.copy(); o[:, 2] = z+2e-5
    f = np.clip(np.cumsum(at, 1)[:, :nz_], 0, 1).reshape(nx, ny, nz_); bad = (w != 0).reshape(nx, ny)
    if bad.any(): from scipy import ndimage as ni; _, ix = ni.distance_transform_edt(bad, return_indices=True); g, h = np.nonzero(bad); f[g, h] = f[ix[0][g, h], ix[1][g, h]]
    return f, lo
def skin(n):
    import scipy.sparse as sp; from scipy.sparse.csgraph import dijkstra; from itertools import product
    c = T[n]; R = Rig(n); z = got(n, 'raw'); cell = c['high']/c.get('cubes', 125); f, lo = cubes(z['W'], z['J'], cell); full = f > .5; C = np.argwhere(full); N = len(C); idx = np.full(full.shape, -1, np.int32); idx[full] = np.arange(N); say(f'{N} cubes of {cell*100:.1f} cm, {f.sum()*cell**3:.2f} cubic metres'); r_, c_, l_ = [], [], []
    for d in product((-1, 0, 1), repeat=3):
        if d == (0, 0, 0): continue
        j = idx[tuple((C+d).T)]; m = j >= 0; r_.append(np.nonzero(m)[0].astype(np.int32)); c_.append(j[m]); l_.append(np.full(m.sum(), np.linalg.norm(d)*cell, F))
    at = lo+(C+.5)*cell; use = np.nonzero(R.used)[0]; from scipy.spatial import cKDTree; tree = cKDTree(at); sr, sc_, sl = [], [], []
    for k, b in enumerate(use):          # every bone is one more knot, with a one-way street to all cubes its lines run through
        p = np.concatenate([a+(e-a)*np.linspace(0, 1, max(2, int(np.linalg.norm(e-a)/cell*1.5)))[:, None] for a, e in R.lines[b]]); d, j = tree.query(p); j, i = np.unique(j, return_index=True); sr.append(np.full(len(j), N+k)); sc_.append(j); sl.append(d[i]+1e-6)
    G = sp.csr_matrix((np.concatenate(l_+sl), (np.concatenate(r_+sr), np.concatenate(c_+sc_))), (N+len(use),)*2); D = dijkstra(G, directed=True, indices=N+np.arange(len(use)))[:, :N].astype(F); say('the way to every bone')
    l = use[np.argmin(D/R.wide[use][:, None], 0)]; lost = ~np.isfinite(D.min(0))
    if lost.any(): ok = np.nonzero(~lost)[0]; l[lost] = l[ok[cKDTree(at[ok]).query(at[lost])[1]]]; say(f'{lost.sum()} cubes hang on nothing: they follow the nearest')
    for s_ in 'lr': f_ = R.names.index('foot_'+s_); l[(l == f_-1) & (at[:, 1] < R.J[f_][1]*1.05)] = f_          # what lies below the ankle does not hang on the shin
    if 'own' in c: l = np.asarray(c['own'](Q(p=at, l=l.copy(), R=R, D={R.names[b]: D[k] for k, b in enumerate(use)}, i={b: i for i, b in enumerate(R.names)})))
    X = np.zeros((N, R.n), F); X[np.arange(N), l] = 1; one = X.copy(); M = sp.csr_matrix((np.ones(sum(map(len, r_)), F), (np.concatenate(r_), np.concatenate(c_))), (N, N))+sp.eye(N, dtype=F, format='csr'); M = sp.diags((1/np.asarray(M.sum(1)).ravel()).astype(F))@M; hold = R.stiff[l]; s = R.soft; top = s.max(); many = int(np.ceil((top/cell)**2/.667)); say(f'softening, {many} rounds')
    for _ in range(many): k = np.clip((X@s)/top, 0, 1)**2; k[hold] = 0; X += (M@X-X)*k[:, None].astype(F)
    X[X < .004] = 0; X /= X.sum(1, keepdims=True); keep(n, 'skin', C=C.astype(np.int16), lo=lo, cell=cell, X=X.astype(np.float16), l=l.astype(np.uint8), shape=np.array(full.shape)); say('kept'); held(n)
class Hold:
    """what holds a place just under the skin"""
    def __init__(s, n):
        from scipy.spatial import cKDTree
        z = got(n, 'skin'); s.lo, s.cell, s.X, C = z['lo'], float(z['cell']), z['X'].astype(F), z['C'].astype(int); s.idx = np.full(tuple(z['shape']), -1, np.int32); s.idx[tuple(C.T)] = np.arange(len(C)); s.tree = cKDTree(s.lo+(C+.5)*s.cell); s.stiff = Rig(n).stiff
    def ask(s, P, N, four=True):
        out = np.zeros((len(P), s.X.shape[1]), F)
        for a in range(0, len(P), 200000):
            p = P[a:a+200000]-N[a:a+200000]*s.cell*1.2; q = (p-s.lo)/s.cell-.5; k = np.floor(q).astype(int); f = q-k; X = np.zeros((len(p), s.X.shape[1]), F); g = np.zeros(len(p), F)
            for i in range(8): b = np.array([i & 1, i >> 1 & 1, i >> 2 & 1]); w = np.prod(np.where(b, f, 1-f), 1).astype(F); j = s.idx[tuple(np.clip(k+b, 0, np.array(s.idx.shape)-1).T)]; w = np.where(j >= 0, w, 0); X += s.X[np.maximum(j, 0)]*w[:, None]; g += w
            no = g < .15; X[~no] /= g[~no, None]
            if no.any(): X[no] = s.X[s.tree.query(p[no])[1]]
            out[a:a+200000] = X
        if s.stiff.any(): k = out[:, s.stiff].max(1) > .55; j = np.argmax(np.where(s.stiff, out, -1), 1)[k]; out[k] = 0; out[np.nonzero(k)[0], j] = 1          # what is stiff follows one bone alone
        return fourth(out) if four else out
def fourth(W):
    """at most four bones hold a point"""
    k = np.argpartition(-W, 4, 1)[:, :4]; w = np.take_along_axis(W, k, 1); w[w < .015] = 0; w /= w.sum(1, keepdims=True); O = np.zeros_like(W); np.put_along_axis(O, k, w, 1); return O
def tints(k): return rgb(np.array([lch((.62, .74, .52)[i % 3], .15, i*137.5 % 360) for i in range(k)], F)).clip(0, 1)
def held(n, px=640):
    """who holds what: every bone its colour, mixed where two hold together"""
    z = got(n, 'raw'); N = smooth_dirs(z['W'], z['J']); X = Hold(n).ask(z['W'], N); b = Body(z['W'], z['J'], N, col=(X@tints(X.shape[1])).astype(F)); R = Rig(n); V = sides(b.P); sheet([stick(shot(b, v, px, px, sky=0, fine=1), v, R) for _, v in V], [k for k, _ in V], 3, f'{home(n)}/look/skin.jpg')

# ================================================================================ cut down
def node(n, jobs, V, A, I, weights, name='mesh'):
    """live.mjs: cuts a mesh down without moving its points. jobs: (triangles, [errors], [flags])"""
    if A.shape[1] > 32: k = A.shape[1]-32; g = np.argsort(A[:, -20:].sum(0))[:k+1]+A.shape[1]-20; A = np.c_[np.delete(A, g, 1), A[:, g].sum(1)]; weights = list(np.delete(weights, g))+[weights[-1]]          # meshoptimizer takes 32 numbers a point, no more: the bones that hold least go together
    fn = f'{home(n)}/{name}'; m = dict(k=len(weights), weights=[float(w) for w in weights], jobs=[dict(target=int(t), errors=e, flags=g) for t, e, g in jobs], parts=[]); o = 0
    with open(fn+'.bin', 'wb') as f:
        for a in (np.ascontiguousarray(V, np.float32), np.ascontiguousarray(A, np.float32), np.ascontiguousarray(I, np.uint32).reshape(-1)): b = a.tobytes(); m['parts'].append([str(a.dtype), o, int(a.size)]); f.write(b); o += len(b)
    json.dump(m, open(fn+'.json', 'w')); r = subprocess.run(['node', ART+'/live.mjs', fn], capture_output=True, text=True, env={**os.environ, 'WARTABLE_TOOLS': os.environ.get('WARTABLE_TOOLS', os.path.abspath(P_.SITE+'/../wartable-tools'))}); assert not r.returncode, r.stderr[-1500:]
    out = [np.fromfile(f'{fn}.{i}.out', np.uint32).reshape(-1, 3).astype(np.int64) for i in range(len(jobs))]; [os.remove(fn+e) for e in ('.bin', '.json', *(f'.{i}.out' for i in range(len(jobs))))]; return out
def ring(I, n):
    import scipy.sparse as sp
    e = np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]]); M = sp.csr_matrix((np.ones(len(e), F), (e[:, 0], e[:, 1])), (n, n)); M.data[:] = 1; return sp.diags((1/np.maximum(np.asarray(M.sum(1)).ravel(), 1)).astype(F))@M
def grown(P, big):
    """inside each ball the body is held larger, running out softly at its rim"""
    O = P.astype(float).copy()
    for at, r, k in big: d = P-np.array(at); O += d*((k-1)*ss(1.35, .75, np.linalg.norm(d, axis=1)/r))[:, None]
    return O
def single(I):
    """without twins: two triangles on the same three points, back to back, a skin without thickness. The cutting down leaves one now and then, and nobody can lay it flat"""
    _, a, k = np.unique(np.sort(I, 1), axis=0, return_inverse=True, return_counts=True); return I[k[a.reshape(-1)] == 1]
def slim(solid, P, t, r):
    """r: a hundredth of his height (a fixed 3.2 cm took everything thinner than 5 cm from the small ones, however stout it was for them). 1 where a place has hardly any body about it: thorns, scraps, threads. On a flat skin half of what lies about it is body, on a finger a third"""
    from scipy.ndimage import gaussian_filter, map_coordinates
    G, lo, cell = solid; return step(map_coordinates(gaussian_filter(G, r/cell, truncate=3.), ((P-lo)/cell-.5).T, order=1), t+.05, t-.03).astype(F)
class Solid:
    """the body as a heap of small cubes, G: how full each one is (0 to 1); lo, cell: where the first one begins and how large they are; P, N: the points of the raw skin and which way they look. This is what `shape` of the table may carve"""
    def __init__(s, **k): s.__dict__.update(k)
    def box(s, lo, hi):
        """the cubes between two corners (metres), to be read and written, and the places of their middles"""
        a = np.clip(np.floor((np.array(lo)-s.lo)/s.cell).astype(int), 0, s.G.shape); b = np.clip(np.ceil((np.array(hi)-s.lo)/s.cell).astype(int), 0, s.G.shape); g = np.meshgrid(*[s.lo[i]+(np.arange(a[i], b[i])+.5)*s.cell for i in range(3)], indexing='ij'); return s.G[a[0]:b[0], a[1]:b[1], a[2]:b[2]], np.stack(g, -1).astype(F)
    def rod(s, a, b, r0, r1=None, cut=False):
        """a rod from a to b, so thick at its two ends, put on (or cut out)"""
        a, b = np.array(a, float), np.array(b, float); r1 = r0 if r1 is None else r1; m = max(r0, r1)+s.cell*2; lo, hi = np.minimum(a, b)-m, np.maximum(a, b)+m; top = s.lo+np.array(s.G.shape)*s.cell
        if not cut and ((lo < s.lo).any() or (hi > top).any()): say(f'WARNING: a rod from {a.round(2)} to {b.round(2)} leaves the box of the raw sculpt ({s.lo.round(2)} to {top.round(2)}): what stands out of it is cut off')
        G, p = s.box(np.minimum(a, b)-m, np.maximum(a, b)+m); d = b-a; t = np.clip(((p-a)@d)/(d@d+1e-9), 0, 1); q = np.clip((r0+(r1-r0)*t-np.linalg.norm(p-a-t[..., None]*d, axis=-1))/s.cell+.5, 0, 1); G[:] = np.minimum(G, 1-q) if cut else np.maximum(G, q)
def heap(W, J, cell):
    """how full every cube is: asked along all three directions, the middle of the three answers"""
    G = 0
    for k in range(3): p = [(k+1) % 3, (k+2) % 3, k]; f, lo = cubes(W[:, p], J, cell); G = G+np.transpose(f, np.argsort(p))/3; at = lo[np.argsort(p)]
    return G.astype(F), at
def shell(G, lo, cell, iso=.5):
    """the skin round everything that is more than half full: closed, in small even triangles, without anything inside"""
    n = np.array(G.shape)-1; s = G > iso; keys, cross, quads = [], [], []
    for a in range(3):
        b, c = (a+1) % 3, (a+2) % 3; cut = lambda x, y: tuple(slice(x, y) if i == a else slice(None) for i in range(3)); i = np.argwhere(s[cut(0, -1)] != s[cut(1, None)]); i = i[(i[:, b] > 0) & (i[:, c] > 0) & (i[:, b] < n[b]) & (i[:, c] < n[c])]; j = i.copy(); j[:, a] += 1; g0, g1 = G[tuple(i.T)], G[tuple(j.T)]; p = i.astype(float); p[:, a] += (iso-g0)/(g1-g0); q = []
        for db, dc in ((1, 1), (0, 1), (0, 0), (1, 0)): k = i.copy(); k[:, b] -= db; k[:, c] -= dc; q.append(np.ravel_multi_index(tuple(k.T), tuple(n))); keys.append(q[-1]); cross.append(p)
        q = np.stack(q, 1); f = s[tuple(i.T)]; quads.append(np.where(f[:, None], q, q[:, ::-1]))
    u, k = np.unique(np.concatenate(keys), return_inverse=True); p = np.concatenate(cross); m = np.bincount(k); P = np.stack([np.bincount(k, p[:, i])/m for i in range(3)], 1); q = np.searchsorted(u, np.concatenate(quads)); x = np.linalg.norm(P[q[:, 0]]-P[q[:, 2]], axis=1) < np.linalg.norm(P[q[:, 1]]-P[q[:, 3]], axis=1); I = np.concatenate([np.where(x[:, None], q[:, [0, 1, 2]], q[:, [0, 1, 3]]), np.where(x[:, None], q[:, [0, 2, 3]], q[:, [1, 2, 3]])]); return (lo+(P+.5)*cell).astype(F), I.astype(np.int64)
def whole(n):
    """a closed shell round the raw sculpt: no second skin below, no splinters, nothing that hangs loose. Gaps narrower than `gaps` cubes are closed; `shape` may carve; then the skin is drawn round it"""
    from scipy import ndimage as ni
    c = T[n]; z = got(n, 'raw'); cell = c['high']/c.get('fine', 290); G, lo = heap(z['W'], z['J'], cell); say(f'{(G > .5).sum()/1e6:.2f} million full cubes of {cell*1000:.1f} mm'); g = c.get('gaps', 2)
    if g: B = G > .5; k = ni.generate_binary_structure(3, 1); D = ni.binary_erosion(ni.binary_dilation(B, k, g), k, g); G[D & ~B] = 1; say(f'{(D & ~B).sum()} cubes of narrow gaps filled')
    if 'shape' in c: c['shape'](Solid(G=G, lo=lo, cell=cell, P=z['W'], N=smooth_dirs(z['W'], z['J'])))
    G = ni.gaussian_filter(G, c.get('round', .75)); l, k = ni.label(G > .5)
    if k > 1: m = np.bincount(l.ravel()); m[0] = 0; G[(l > 0) & (l != m.argmax())] = 0; say(f'{k-1} loose pieces left out')
    P, I = shell(G, lo, cell); say(f'a closed shell of {len(I)} triangles'); return P, I, (G, lo, cell)
def both(b): return [(((-x, y, z), r, k) if s else ((x, y, z), r, k)) for (x, y, z), r, k in b for s in ((0, 1) if abs(x) > 1e-6 else (0,))]
def thin(n):
    import fast_simplification as fs
    c = T[n]; P, I, solid = whole(n); P, I = fs.simplify(P, I.astype(np.int32), target_count=170000, agg=4.); P, I = P.astype(F), I.astype(np.int64); I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]; u, b = np.unique(I, return_inverse=True); P, I = P[u], b.reshape(-1, 3); say(f'{len(I)} triangles to begin with')
    M = ring(I, len(P)); N = smooth_dirs(P, I); t, many = c.get('thorns', (.15, 80)); k = slim(solid, P, t, .010*c['high'])[:, None]; del solid; k = k*(1-np.asarray(c['spare'](P, N), F)[:, None]) if 'spare' in c else k; say(f'{(k > .5).sum()} points stand out thin: they are drawn in')
    for _ in range(many): P = P+(M@P-P)*k*.75
    N = smooth_dirs(P, I)
    if 'calm' in c:
        for where, rounds in c['calm']:
            k = np.asarray(where(P, N), F)[:, None]; say(f'{(k > .5).sum()} points made smooth')
            for _ in range(rounds): P = P+(M@P-P)*k*.6
    # what has been pressed flat still lies there in folds: a cut that only looks at the places takes them away first, because they cost nothing
    P, I = fs.simplify(P.astype(F), I.astype(np.int32), target_count=c.get('fold', 70000), agg=3.); P, I = P.astype(F), I.astype(np.int64); I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]; u, b = np.unique(I, return_inverse=True); P, I = P[u], b.reshape(-1, 3); M = ring(I, len(P))
    N = smooth_dirs(P, I); H = Hold(n); X = H.ask(P, N); m = np.asarray(c['matter'](P, N), F) if 'matter' in c else np.ones(len(P), F); B = grown(P, both(c.get('big', []))); w = c.get('bend', .12); J = node(n, [(c['tris'][0], [.004, .012, .05, .2, 1.], ['Prune'])], B, np.c_[N*m[:, None], X], I, [.40]*3+[w]*X.shape[1])[0]; J = single(J)
    u, b = np.unique(J, return_inverse=True); J = b.reshape(-1, 3); M = ring(I, len(P)); S = N.copy()
    for _ in range(6): S = M@S
    p = P[u]; q = nz(smooth_dirs(p, J)*.35+nz(S[u])*.65); keep(n, 'thin', P=p, N=q.astype(F), I=J, X=X[u]); say(f'{len(p)} points, {len(J)} triangles'); b = Body(p, J, q); V = sides(p); sheet([shot(b, v, 640, 640, 'clay', fine=1, sky=6) for _, v in V], [k for k, _ in V], 3, f'{home(n)}/look/thin.jpg')

# ================================================================================ laid flat, and the two smaller versions
def flat(n):
    """near and middle version share their places in the picture. The far one gets a small field of its own there: its triangles are so large that they would lie across a dozen pieces of the others"""
    from unfold import unfold
    c = T[n]; z = got(n, 'thin'); P, N, I, X = (z[k] for k in 'PNIX'); big = both(c.get('big', [])); w = np.clip(.40+.75*np.sqrt(seen(P, I)), .40, 1); w = w*np.asarray(c['room'](P[I].mean(1), nz(N[I].mean(1))), F) if 'room' in c else w; e = min(c['px'], 1024); a = np.linalg.norm(np.cross(P[I[:, 1]]-P[I[:, 0]], P[I[:, 2]]-P[I[:, 0]]), axis=1)/2; f = c.get('field', .042); s = np.sqrt((a*w*w).sum()*f/(.66-f)); n0 = len(P); sq = np.array([[50, 0, 0], [50+s, 0, 0], [50+s, s, 0], [50, s, 0]], F)
    m, J, U = unfold(np.r_[P, sq], np.r_[I, [[n0, n0+1, n0+2], [n0, n0+2, n0+3]]], e, 8*e//c['px'], np.r_[w, 1, 1].astype(F), say=say); at = [np.nonzero(m == n0+k)[0][0] for k in range(4)]; O, dx, dy = U[at[0]], U[at[1]]-U[at[0]], U[at[3]]-U[at[0]]; J = J.astype(np.int64)[:len(I)]; assert (m[J] < n0).all()
    keep_ = np.unique(J); of = np.full(len(m), -1); of[keep_] = np.arange(len(keep_)); J = of[J]; m, U = m[keep_], U[keep_]; P0, N0, X0 = P, N, X; P, N, X = P0[m], N0[m], X0[m]
    M = node(n, [(c['tris'][1], [.01, .03, .08, .2, .5], [])], grown(P, [(a, r, 1+(k-1)*.7) for a, r, k in big]), np.c_[N, U*2.2, X], J, [.34]*3+[.45]*2+[c.get('bend', .12)*.8]*X.shape[1], 'mid')[0]; M = single(M); say(f'middle: {len(M)} triangles')
    G = node(n, [(c['tris'][2], [.02, .05, .12, .3, 1.], ['Prune'])], grown(P0, [(a, r, 1+(k-1)*.5) for a, r, k in big]), np.c_[N0, X0], I, [.22]*3+[c.get('bend', .12)*.8]*X.shape[1], 'far')[0]; G = single(G); u, b = np.unique(G, return_inverse=True); G = b.reshape(-1, 3); side = int(np.linalg.norm(dx)*c['px']); fm, FI, FU = unfold(P0[u], G, side, 4, None, say=say); fm = u[fm]; say(f'far: {len(FI)} triangles in a field of {side} points')
    keep(n, 'flat', P=np.r_[P, P0[fm]], N=np.r_[N, N0[fm]], X=np.r_[X, X0[fm]], U=np.r_[U, O+FU[:, :1]*dx+FU[:, 1:]*dy].astype(F), I=J, M=M, G=FI.astype(np.int64)+len(P), near=len(P))
def cells(U, I, px):
    im = np.zeros((px, px, 3), np.uint8); r = np.random.default_rng(1)
    for t in np.round(U[I]*px*16).astype(np.int32): cv2.fillPoly(im, [t], tuple(int(v) for v in r.integers(60, 230, 3)), cv2.LINE_8, 4)
    return im

# ================================================================================ what the raw sculpt says for every point of the picture
def ask(n, small=2):
    from scipy.spatial import cKDTree
    c = T[n]; z = got(n, 'flat'); P, N, U, I = (z[k] for k in 'PNUI'); I = np.r_[I, z['G']]; r = got(n, 'raw'); W, J, uv, im = r['W'], r['J'], r['uv'], picture(r); RN = smooth_dirs(W, J); sc = scene(W, J); px = c['px']; R = px*small; tri, bar = places(U, I, R); ys, xs = np.nonzero(tri >= 0); t = tri[ys, xs]; b = bar[ys, xs]; del tri, bar; cell = (ys//small)*px+xs//small; say(f'{len(t)/1e6:.1f} million places to ask for')
    lut = lin(np.arange(256)/255); h, w = im.shape[:2]; col, nor, at, pos, own = (np.zeros((px*px, 3), F) for _ in range(5)); cnt = np.zeros(px*px, F); lost = 0; tree = None; reach = c.get('reach', c['high']*.035); fN = np.cross(W[J[:, 1]]-W[J[:, 0]], W[J[:, 2]]-W[J[:, 0]])
    for e in (slice(a, a+600000) for a in range(0, len(t), 600000)):
        f = I[t[e]]; k = np.stack([b[e, 0], b[e, 1], 1-b[e].sum(1)], 1).astype(F)[..., None]; p = (P[f]*k).sum(1); d = nz((N[f]*k).sum(1)).astype(F); hit = []
        for way in (d, -d): i, far, u, v = cast(sc[0], p+d*2e-4, way, reach); hit.append((np.where((i >= 0) & ((fN[np.maximum(i, 0)]*d).sum(1) > 0), far, 9.), i, u, v))
        a = hit[0][0] < hit[1][0]; far, i, u, v = (np.where(a, x, y) for x, y in zip(*hit))
        if 'outer' in c:          # here the outermost skin counts, not the nearest: what was carved off is asked from outside
            o = np.nonzero(np.asarray(c['outer'](p, d)))[0]
            if len(o): i2, f2, u2, v2 = cast(sc[0], p[o]+d[o]*reach*1.25, -d[o], reach*2); ok = (i2 >= 0) & ((fN[np.maximum(i2, 0)]*d[o]).sum(1) > 0); o = o[ok]; far[o], i[o], u[o], v[o] = f2[ok], i2[ok], u2[ok], v2[ok]
        no = far > 8; lost += int(no.sum())
        if no.any():
            if tree is None: tree = cKDTree(np.concatenate([W, RN*.05], 1)); of = np.zeros(len(W), np.int32); of[J.reshape(-1)] = np.repeat(np.arange(len(J)), 3)
            i[no] = of[tree.query(np.concatenate([p[no], d[no]*.05], 1))[1]]; u[no] = v[no] = .33
        g = J[i]; ww = np.stack([1-u-v, u, v], 1).astype(F)[..., None]; q = (uv[i].astype(F)/65535*ww).sum(1); s = cell[e]; one = np.bincount(s, minlength=px*px); L = np.nonzero(one)[0]; cnt += one
        for S, V in ((col, lut[im[np.clip((q[:, 1]*h).astype(np.int32), 0, h-1), np.clip((q[:, 0]*w).astype(np.int32), 0, w-1)]]), (nor, np.where(no[:, None], d, nz((RN[g]*ww).sum(1)))), (at, (W[g]*ww).sum(1)), (pos, p), (own, d)):
            for a in range(3): S[L, a] += np.bincount(s, V[:, a], px*px)[L]
    j = np.nonzero(cnt)[0]; col, nor, at, pos, own = col[j]/cnt[j, None], nz(nor[j]), at[j]/cnt[j, None], pos[j]/cnt[j, None], nz(own[j]); say(f'paint and relief carried over, {lost/len(t)*100:.2f} % had to take the nearest point')
    if 'bare' in c: k = np.asarray(c['bare'](pos, own), F)[:, None]; nor = nz(nor*(1-k)+own*k).astype(F); at = (at*(1-k)+pos*k).astype(F)
    fine = around(at, nor, sc[0], c['high']*.055, 28, np.random.default_rng(3), .004); say('hollows'); wide = around(at, nor, sc[0], c['high']*.28, 20, np.random.default_rng(4), .010); say('shade')
    keep(n, 'ask', j=j.astype(np.int32), col=np.round(np.sqrt(np.clip(col, 0, 1))*65535).astype(np.uint16), nor=np.round(nor*32767).astype(np.int16), own=np.round(own*32767).astype(np.int16), at=at.astype(F), rise=((at-pos)*own).sum(1).astype(np.float16), fine=np.round(np.clip(fine, 0, 1)*65535).astype(np.uint16), wide=np.round(np.clip(wide, 0, 1)*65535).astype(np.uint16)); say('kept')

# ================================================================================ colours, relief, shine, own light
def around3(p, n, v, r, m=None):
    """what lies round each place within some r metres, on the body and not in the picture: the mean of v there. Places of the other side count less, because each one is asked a little in front of the skin. m: only among those"""
    from scipy.ndimage import gaussian_filter, map_coordinates
    v = np.asarray(v, F).reshape(len(p), -1); h = r/2.5; q = (p+n*r*.55)/h; lo = q.min(0)-6; q = q-lo; s = tuple(np.ceil(q.max(0)+7).astype(int)); k = np.floor(q).astype(int); f = q-k; g = np.ones(len(p), F) if m is None else np.asarray(m, F); sums = [np.zeros(np.prod(s)) for _ in range(v.shape[1]+1)]
    for i in range(8):
        b = np.array([i & 1, i >> 1 & 1, i >> 2 & 1]); w = np.prod(np.where(b, f, 1-f), 1)*g; j = np.ravel_multi_index(tuple((k+b).T), s)
        for c in range(v.shape[1]): sums[c] += np.bincount(j, w*v[:, c], len(sums[c]))
        sums[-1] += np.bincount(j, w, len(sums[-1]))
    sums = [map_coordinates(gaussian_filter(x.reshape(s), 1.6), q.T, order=1) for x in sums]; return (np.stack(sums[:-1], 1)/np.maximum(sums[-1], 1e-9)[:, None]).astype(F)
def quieted(c, A, p, n, part, q=None):
    """see `quiet` in the table. Radii below 4 cm are worked out in the picture, in space they would take a gigabyte"""
    for r, k in c.get('quiet', [(c['high']*.07, .3)]):
        if r >= .04: A = calmed(A, p, n, part, r, k)
        elif q is not None:
            s = q.soft(A, max(r/2/q.dot, .5)); A = A.copy()
            for i in np.unique(part): g = part == i; A[g] += k*(np.median(s[g], 0)-s[g])*np.array([1, .8, .8], F)
    return A
def calmed(A, p, n, part, r, k):
    """the light painted into the sculpt also throws shadows (under a roof, beside a nose), and these do not follow the direction of the skin. So whatever is lighter or darker over more than r metres is drawn towards the middle of its part; what is finer stays"""
    B = A.copy()
    for i in np.unique(part):
        g = np.nonzero(part == i)[0]
        if len(g) > 2000: s = around3(p[g], n[g], A[g], r); B[g] += k*(np.median(s, 0)-s)*np.array([1, .8, .8], F)
    return B
class Paint(Q):
    """what paint(q) of the table is asked with, one entry for every point of the picture:
    A colour in OKLab with the painted light taken out; R as it came; at place on the raw sculpt; n which way the raw skin looks; N which way the thin one looks; fine, wide: how open it lies (hollows of some 15 cm; the wide shade)
    afar: 1 in the little field that belongs to the far version (eyes are painted larger there, or they are gone at 20 m)
    lift, rough: for the painter to fill, see `paint` in the table; crease(): how the raw skin bends, below 0 in cracks
    dot: how large one point of the picture is on the body, metres; high: his height; rise: how far the raw skin stands out of the thin one, metres; hold: number of the bone that holds it most; who(name): 1 where that bone holds it"""
    def grid(s, v, bg=0): o = np.full((s.px*s.px,)+v.shape[1:], bg, F); o[s.j] = v; return o.reshape((s.px, s.px)+v.shape[1:])
    def soft(s, v, r): v = np.asarray(v, F); return cv2.GaussianBlur(fill(s.grid(v.reshape(len(v), -1)), s.have), (0, 0), r).reshape(s.px*s.px, -1)[s.j].reshape(v.shape)
    def crease(s, steps=(1, 2, 3)):
        """how the raw skin bends, 1 through metres: below 0 in cracks and folds (-60 is a sharp one), above 0 on edges. Out of what neighbouring points of the picture say, so it costs no rays"""
        G, P, H = s.grid(s.n), s.grid(s.at), s.have; o, m = np.zeros((s.px, s.px), F), np.zeros((s.px, s.px), F)
        for d in steps:
            for ax in (0, 1):
                for e in (d, -d): D = np.roll(P, e, ax)-P; l = (D*D).sum(-1); ok = H & np.roll(H, e, ax) & (l < (4*d*s.dot)**2) & (l > 1e-12); o += np.where(ok, np.clip(((np.roll(G, e, ax)-G)*D).sum(-1)/np.maximum(l, 1e-9), -600, 600), 0); m += ok
        return (o/np.maximum(m, 1)).reshape(-1)[s.j]
    def who(s, *b): return np.isin(s.hold, [s.names.index(k) for k in b]).astype(F)
    def tones(s, L, dark, mid, light, lo=.12, hi=.88):
        """three colours laid over dark, middle and light places. L: which is which, 0 to 1 by rank"""
        a, b, c = (lab(hexa(h)) for h in (dark, mid, light)); k = np.clip((L-lo)/(hi-lo), 0, 1)[:, None]; return np.where(k < .5, a+(b-a)*k*2, b+(c-b)*(k*2-1)).astype(F)
    def turned(s, to):
        """each part of the body towards a colour of its own: `to` has for every number of s.part (the colour of its middle, how much of its light and dark stays, how much of its other colours)"""
        A = s.A.copy()
        for i, (h, c, k) in enumerate(to):
            g = s.part == i
            if g.any(): A[g] = lab(hexa(h))+(s.A[g]-np.median(s.A[g], 0))*np.array([c, k, k], F)
        return A.astype(F)
    def rank(s, v, m):
        """how light each place is among those of m, 0 to 1"""
        o = np.zeros(len(v), F); g = np.nonzero(m > .5)[0]
        if len(g): x = np.quantile(v[g], np.linspace(0, 1, 201)); o = np.interp(v, x+np.arange(201)*1e-7, np.linspace(0, 1, 201)).astype(F)
        return o
def pores(px):
    """unrest of two sizes, 5 and 13 points of the picture, about -2 to 2: the rough skin of close by, which no sculpt has"""
    g = np.random.default_rng(7); o = 0
    for s, k in ((1.7, .55), (4.4, .85)): a = cv2.GaussianBlur(g.standard_normal((px, px), F), (0, 0), s); o = o+a/a.std()*k
    return o
def slopes(n, lift=None, q=None):
    """the relief of the raw sculpt as the game lays it on the thin body (SLOPE in js/actors.js): for every point of the picture, how the raw skin leans against the thin one to the right and downward, tangents of the two angles, never steeper than 63 degrees. lift: relief of the painter's own on top of it, metres (cracks, seams, bark the sculpt does not have)"""
    from scipy import ndimage as ni
    c = T[n]; px = c['px']; z = got(n, 'flat'); P, N, U = (z[k].astype(np.float64) for k in 'PNU'); I = np.r_[z['I'], z['G']]; a = got(n, 'ask'); j = a['j']; nor, own = nz(a['nor']/32767.), nz(a['own']/32767.); tri, _ = places(U.astype(F), I, px); t = tri.reshape(-1)[j]; miss = t < 0
    if miss.any(): ix = ni.distance_transform_edt(tri < 0, return_distances=False, return_indices=True); t[miss] = tri[ix[0].reshape(-1)[j[miss]], ix[1].reshape(-1)[j[miss]]]
    f = I[t]; T_, B, wide = axes(P[f[:, 1]]-P[f[:, 0]], P[f[:, 2]]-P[f[:, 0]], U[f[:, 1]]-U[f[:, 0]], U[f[:, 2]]-U[f[:, 0]], own); h = (nor*own).sum(1); g = nor-own*h[:, None]; tt, tb, bb, gt, gb = ((x*y).sum(1) for x, y in ((T_, T_), (T_, B), (B, B), (g, T_), (g, B))); det = np.maximum(tt*bb-tb*tb, 1e-6); S = np.stack([gt*bb-gb*tb, gb*tt-gt*tb], 1)/det[:, None]/np.maximum(h, .2)[:, None]
    if lift is not None: H = fill(q.grid(np.asarray(lift, F)[:, None]), q.have)[..., 0]; S -= np.stack([cv2.Sobel(H, cv2.CV_32F, *w, ksize=3).reshape(-1)[j]/8*px for w in ((1, 0), (0, 1))], 1)/np.maximum(wide, 1e-6)[:, None]
    k = c.get('pores', 0.) if q is None or q.rough is None else q.rough
    if np.any(k): H = pores(px); g = [cv2.Sobel(H, cv2.CV_32F, *w, ksize=3).reshape(-1)[j]/8 for w in ((1, 0), (0, 1))]; S -= np.stack(g, 1)/np.std(g)*np.reshape(k, (-1, 1))
    S *= np.minimum(1, 2/np.maximum(np.linalg.norm(S, axis=1), 1e-9))[:, None]; G = np.zeros((px*px, 2), F); G[j] = S; have = np.zeros(px*px, bool); have[j] = True; G = cv2.resize(fill(G.reshape(px, px, 2), have.reshape(px, px)), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); w = 1/np.sqrt(1+(G*G).sum(-1, keepdims=True)); im = np.uint8(np.clip(np.round((np.dstack([G*w, w])*.5+.5)*255), 0, 255)); f = f'{home(n)}/slope.png'; cv2.imwrite(f+'.new.png', im[..., ::-1]); os.replace(f+'.new.png', f); say('slopes, degrees at 50 75 90 97 %:', *np.degrees(np.arctan(np.percentile(np.linalg.norm(S, axis=1), (50, 75, 90, 97)))).round(0).astype(int)); return im
def alike(q, A, shine, own):
    """the far version wears what the near one wears: every point of its small field the mean of what lies round it on the near body, or the beast changes its face at the distance where the one gives way to the other. What gives light of its own there (eyes) keeps the paint it has, larger on purpose"""
    from scipy.spatial import cKDTree
    f = np.nonzero((q.afar > .5) & (own < .02))[0]; m = np.nonzero((q.afar < .5) & (own < .02))[0]
    if len(f) < 100: return A, shine
    m = np.random.default_rng(2).permutation(m)[:600000]; d, i = cKDTree(np.c_[q.at[m], q.n[m]*.06]).query(np.c_[q.at[f], q.n[f]*.06], k=8); w = 1/(d+.004); w = (w/w.sum(1, keepdims=True))[..., None]; A, shine = A.copy(), np.array(shine, F); A[f] = (A[m][i]*w).sum(1); shine[f] = (shine[m][i]*w[..., 0]).sum(1); return A, shine
def clean(q, L, bright=.09, dark=.14, size=70):
    G = fill(q.grid(L[:, None]), q.have)[..., 0]; g = np.clip(G*255, 0, 255).astype(np.uint8); m = cv2.GaussianBlur(cv2.medianBlur(g, 15).astype(F)/255, (0, 0), 1.); d = G-m; k = np.zeros_like(G)
    for b in (d > bright, d < -dark): _, lb, st, _ = cv2.connectedComponentsWithStats(b.astype(np.uint8), connectivity=8); k[(st[:, 4] < size)[lb] & b] = 1
    k = cv2.GaussianBlur(cv2.dilate(k, np.ones((3, 3), np.uint8)), (0, 0), .8); return (d*k).reshape(-1)[q.j]
def asked(n):
    c = T[n]; z = got(n, 'ask'); R = Rig(n); px = c['px']; j = z['j']; have = np.zeros(px*px, bool); have[j] = True; col = (z['col']/65535.).astype(F)**2; nor = nz(z['nor']/32767.).astype(F); own = nz(z['own']/32767.).astype(F); B = lab(col); H = Hold(n).ask(z['at'], nor, False)
    q = Paint(px=px, j=j, have=have.reshape(px, px), at=z['at'], n=nor, N=own, fine=(z['fine']/65535.).astype(F), wide=(z['wide']/65535.).astype(F), rise=z['rise'].astype(F), R=B, X=H, hold=H.argmax(1), names=R.names); part = c['parts'](q) if 'parts' in c else np.zeros(len(j), int); q.part = part; A = even(B, nor, part, c.get('even', .8)); f = got(n, 'flat'); x = f['P'][f['I']]; k = int(f['near']); a, b = f['U'][k:].min(0)*px-2, f['U'][k:].max(0)*px+2; q.afar = ((j % px > a[0]) & (j % px < b[0]) & (j//px > a[1]) & (j//px < b[1])).astype(F); q.dot = float(np.sqrt(np.linalg.norm(np.cross(x[:, 1]-x[:, 0], x[:, 2]-x[:, 0]), axis=1).sum()/2/len(j))); q.lift = q.rough = None; q.high = float(c['high']); A = quieted(c, A, q.at, nor, part, q); A[:, 0] -= clean(q, A[:, 0])*c.get('clean', .3); q.A = A; return q
def paint(n):
    c = T[n]; q = asked(n); say('asked'); A, shine, own = c['paint'](q); k = c.get('relief', .45); rough = np.asarray(c.get('pores', 0.) if q.rough is None else q.rough, F)
    # The game lays the raw sculpt's own relief on him (slopes) and lights it. So only a little light from above is painted here, for the shade, where no sun shows any relief, and the dark in the hollows. `relief` over .5 paints him twice
    k = np.asarray(k(q), F) if callable(k) else k; up = nz(np.array([0, .82, .30], F)); b = (q.n-q.N)@up+.35*((q.n*q.N).sum(1)-1); A = A.copy(); g = 1-ss(.3, .7, own); r = c.get('grain', .002)/q.dot; b = q.soft(b, max(r, .4)); L = A[:, 0]; A[:, 0] = np.where(own > .02, L, L+.7*(q.soft(L, max(r, .4))-L)); A[:, 0] += (np.clip(b, -.6, .6)*.115*k-(1-q.soft(q.fine, .8))*.21*c.get('hollow', 1.5)*k)*g*ss(.05, .35, A[:, 0]); A[:, 0] *= 1+np.clip(rough*pores(q.px).reshape(-1)[q.j], -.3, .3)*.28*g; lo, hi = c.get('range', (.20, .80)); A[:, 0] = np.where(own > .3, A[:, 0], np.clip(A[:, 0], lo, hi)); A, shine = alike(q, A, shine, own); al = np.clip(rgb(A), .0015, 1); a = np.where(own > .02, .5+.5*np.clip(own, 0, 1), np.clip(shine, .04, .98)*.5)
    im = np.clip(gam(fill(q.grid(al), q.have))*255+.5, 0, 255).astype(np.uint8); al8 = np.clip(fill(q.grid(a[:, None]), q.have)[..., 0]*255+.5, 9, 255).astype(np.uint8); f = f'{home(n)}/tex.png'; cv2.imwrite(f+'.new.png', np.dstack([im[..., ::-1], al8])); os.replace(f+'.new.png', f); told(q, al, a); say('painted'); slopes(n, q.lift, q); return q
def told(q, al, a):
    """the numbers the look of the game asks for, measured on the body, not on the picture"""
    L = cv2.cvtColor(gam(al).reshape(1, -1, 3).astype(F), cv2.COLOR_RGB2Lab)[0]; C = np.hypot(L[:, 1], L[:, 2]); hsv = cv2.cvtColor(gam(al).reshape(1, -1, 3).astype(F), cv2.COLOR_RGB2HSV)[0]; p = np.percentile(L[:, 0], (1, 10, 25, 50, 75, 90, 95, 99)); say('L of 1 10 25 50 75 90 95 99 %:', *p.round(0).astype(int), f'| below 22: {(L[:, 0] < 22).mean()*100:.0f} %, above 45: {(L[:, 0] > 45).mean()*100:.0f} %, strong colour (C > 40): {(C > 40).mean()*100:.1f} %, S middle {np.median(hsv[:, 1])*100:.0f} %, own light: {(a > .52).mean()*100:.1f} %')
def texture(n): t = cv2.imread(f'{home(n)}/tex.png', -1); return cv2.cvtColor(t, cv2.COLOR_BGRA2RGBA)
def leaning(n): f = f'{home(n)}/slope.png'; return cv2.imread(f)[..., ::-1].copy() if os.path.exists(f) else None

# ================================================================================ the figure as pack.py wants it
def sky(P, N, I, rays=160, far=2.4):
    """how open to the sky every point lies, over the ground"""
    sc = scene(P, I); q = np.arange(rays)+.5; ph = q*2.399963; cz = np.sqrt(1-q/rays); sz = np.sqrt(q/rays); H = np.stack([np.cos(ph)*sz, np.sin(ph)*sz, cz], 1); o = np.zeros(len(P), F)
    for i in range(0, len(P), 4000):
        p, n = P[i:i+4000], N[i:i+4000]; a = nz(np.cross(np.where(np.abs(n[:, 1:2]) < .9, [[0, 1., 0]], [[1., 0, 0]]), n)); b = np.cross(n, a); d = (a[:, None]*H[None, :, :1]+b[:, None]*H[None, :, 1:2]+n[:, None]*H[None, :, 2:]).reshape(-1, 3); s = np.repeat(p+n*.02, rays, 0); free = (cast(sc[0], s, d, far)[0] < 0).reshape(-1, rays); d = d.reshape(-1, rays, 3); up = np.clip(d[..., 1]*.5+.62, 0, 1); g = p[:, None, 1]+d[..., 1]*far > 0; o[i:i+4000] = np.clip((free*np.where(g, up, .30)).sum(1)/up.sum(1)*1.30, 0, 1)
    return o
def fig(n):
    from far import lost
    c = T[n]; R = Rig(n); z = got(n, 'flat'); P, N, X, U, I, M, G = (z[k] for k in ('P', 'N', 'X', 'U', 'I', 'M', 'G')); tex = texture(n); ao = sky(P, N, I); same = np.unique(np.round(P, 4), axis=0, return_inverse=True)[1].ravel(); A = ring(same[I], same.max()+1); s = np.bincount(same, ao)/np.bincount(same); s = (.5*s+.5*(A@s.astype(F))); ao = s[same].astype(F); say('open to the sky', np.percentile(ao, (5, 25, 50, 75, 95)).round(2))
    o = np.argsort(-X, 1)[:, :4]; bw = np.take_along_axis(X, o, 1); bw /= bw.sum(1, keepdims=True)
    meta = {k: v for k, v in c.get('meta', {}).items()}; rec = dict(name=n, names=R.names, par=[int(x) for x in R.par], V=P.astype(F), N=N.astype(F), U=U.astype(F), bi=o.astype(np.uint8), bw=bw.astype(F), ao=ao, I=I.astype(np.uint32), J=R.J.astype(F), tex=np.dstack([tex[..., :3], np.maximum(tex[..., 3], 9)]), lods=[a.astype(np.uint32).ravel() for a in (I, M, G)], who=X.argmax(1).astype(np.uint8), parts=list(R.names), size=1.0, clips=None, slope=leaning(n), chains=[dict(bones=h['bones'], end=np.array(h['end'], float), stiff=h.get('stiff', .4), drag=h.get('drag', .4), grav=h.get('grav', 2.), rad=h.get('rad', .05), kind=h.get('kind', 3)) for h in c.get('chains', [])], meta=meta)
    if rec['slope'] is not None: meta['slope'] = 1
    os.makedirs(P_.OUT, exist_ok=True); p = f'{P_.OUT}/{n}.pkl'; pickle.dump(rec, open(p+'.new', 'wb')); os.replace(p+'.new', p); say(p, 'points', len(rec['V']), 'triangles', [len(l)//3 for l in rec['lods']], f'far: {lost(rec)*100:.0f} % of the skin lost')
def figure(n): return pickle.load(open(f'{P_.OUT}/{n}.pkl', 'rb'))
def done(r, lod=0, P=None, N=None, lamp=None): I = r['lods'][lod].reshape(-1, 3).astype(int); return Body(r['V'] if P is None else P, I, r['N'] if N is None else N, r['U'][I], r['tex'], ao=r['ao'], wild=(r['meta'].get('lamp') if P is None else lamp) or (), slope=r.get('slope'))

# ================================================================================ pictures to judge by
def look(n, W=400, H=440):
    """raw above, finished below, the same eight sides"""
    a, r = rawbody(n), figure(n); b = done(r); m = (a.P.min(0)+a.P.max(0))/2; d = np.ptp(a.P, 0).max()*2.05; V = [(f'{y}', (y, p, d, tuple(m), 34)) for y, p in ((0, 4), (40, 6), (90, 4), (140, 6), (180, 4), (220, 6), (270, 4), (320, 6))]
    ims = [shot(a, v, W, H, sky=10) for _, v in V]+[shot(b, v, W, H) for _, v in V]; sheet(ims, ['raw '+k for k, _ in V]+['finished '+k for k, _ in V], 8, f'{home(n)}/look/turn.jpg')
    sheet([shot(done(r, l), (y, 6, d, tuple(m), 34), W, H) for y in (30, 200) for l in (0, 1, 2)], [f'{k} {y}' for y in (30, 200) for k in ('near', 'middle', 'far')], 3, f'{home(n)}/look/lods.jpg')
def hues(n, W=420, H=460):
    """only the paint, without any light: raw above, finished below. Here one sees whether the light painted into the sculpt is gone"""
    a = rawbody(n); z = got(n, 'flat'); b = Body(z['P'], z['I'], z['N'], z['U'][z['I']], texture(n)); m = (a.P.min(0)+a.P.max(0))/2; d = np.ptp(a.P, 0).max()*2.05; V = [(y, p, d, tuple(m), 34) for y, p in ((0, 4), (90, 4), (180, 4), (270, 4), (20, 60), (0, -40))]; sheet([shot(c, v, W, H, 'flat', fine=1) for c in (a, b) for v in V], [f'{t}, {v[0]} {v[1]}' for t in ('raw paint', 'finished paint') for v in V], 6, f'{home(n)}/look/hues.jpg')
def face(n, at=None, half=None, W=760, H=760):
    """close to: raw left, finished right, from half left, in front, half right. The place: `face` in the table (x, y, z, half the width)"""
    x, y, z, half = T[n].get('face', (0, T[n]['meta'].get('eye', 1.5), .3, .45)); a, r = rawbody(n), figure(n); V = [(yaw, 4, half*6, (x, y, z), 2*np.degrees(np.arctan(1/6))) for yaw in (-35, 0, 35)]; sheet([shot(b, v, W, H, sky=12 if b is a else 0, heat=h, dusk=k) for b, h, k in ((a, 0, 0), (done(r), 0, 0), (done(r), 1, 1)) for v in V], [f'{t} {v[0]}' for t in ('raw', 'finished', 'finished, dusk, deed') for v in V], 3, f'{home(n)}/look/face.jpg')
def dist(n, yaw=25, px=620):
    """raw above, finished below, as a hero sees him from 3, 8 and 20 m: in as many points as a headset has for him (22 for a degree), and with the version the game draws there"""
    a, r = rawbody(n), figure(n); hi = a.P.max(0)[1]; ims, names = [], []
    for dusk in (0, 1):
        for b in ('raw', 'finished'):
            for d, l in ((3, 0), (8, 1), (20, 2)):
                f = 2*np.degrees(np.arctan(hi*.62/d)); e = np.degrees(np.arcsin((1.65-hi*.5)/d)); q = int(min(px, f*22)); q += q % 2; i = shot(a if b == 'raw' else done(r, l), (yaw, e, d, (0, hi*.5, 0), f), q, q, dusk=dusk, sky=10 if b == 'raw' else 0); ims.append(cv2.resize(i, (px, px), interpolation=cv2.INTER_CUBIC) if q != px else i); names.append(f"{b}, {d} m, {'dusk' if dusk else 'sun'}")
    sheet(ims, names, 3, f'{home(n)}/look/dist.jpg')
def motions(n):
    """his motions: from the folder of whoever is working on them (WARTABLE_LINE's), if they lie there, else from tools/art/moves"""
    import runpy; f = f"{os.path.dirname(os.environ.get('WARTABLE_LINE', ''))}/moves/{n}.py"; return runpy.run_path(f if os.path.exists(f) else f'{ART}/moves/{n}.py')['b']
def pose(n, W=330, H=330, cols=8):
    """every motion (or those named behind the name of the beast) from half front and from the side; the red frame is the moment of the blow. The camera stands so far off that all of it is in the picture"""
    b = motions(n); r = b.rec; lamp = r['meta'].get('lamp'); ims, names = [], []
    for k in MORE or list(b.clips):
        (L, h), loop, hit, speed = b.clips[k]; m = len(L)-1; at = np.unique(np.round(np.linspace(0, m*(1-1/cols if loop else 1), cols)).astype(int)); at[np.argmin(abs(at-hit*30))] = round(hit*30) if hit else at[np.argmin(abs(at-hit*30))]; Q = [b.skin(L[f], h[f]) for f in at]; lo, hi = np.min([q[0].min(0) for q in Q], 0), np.max([q[0].max(0) for q in Q], 0); lo[1] = min(lo[1], 0); mid = (lo+hi)/2; big = max(hi[1]-lo[1], np.hypot(hi[0]-lo[0], hi[2]-lo[2])*.80)*1.06; D, G = b.world(L, h)
        for yaw, pitch in ((35, 8), (90, 2)):
            for i in range(cols):
                f = at[min(i, len(at)-1)]; P, N = Q[min(i, len(at)-1)]; t = f/30; e = m/30; y = lambda a, z: float(ss(a, z, t)); hot = y(.10, hit)*(1-y(hit+.12, e-.15))*(1 if k.endswith('slam') else .35) if hit and k[-4:] in ('slam', 'roar') else 0.; w = None
                if lamp: from two_legs import qrot; w = [*(G[f, lamp[4]]+qrot(D[f, lamp[4]], np.array(lamp[:3])-b.J[lamp[4]])), *lamp[3:]]
                a = np.ascontiguousarray(shot(done(r, 0, P.astype(F), N.astype(F), w), (yaw, pitch, big*4.2, tuple(mid), 2*np.degrees(np.arctan(.5/4.2))), W, H, fine=1, heat=hot)); g = int(H*.5+mid[1]/big*W); cv2.line(a, (0, g), (W, g), (70, 78, 66), 1)
                if hit and f == round(hit*30): cv2.rectangle(a, (1, 1), (W-2, H-2), (230, 60, 50), 2)
                ims.append(a); names.append(f'{k} {f/30:.2f} s')
    sheet(ims, names, cols, f'{home(n)}/look/pose.jpg')
def inside(P, I, q):
    """how many skins lie round each place: 0 is outside, 1 inside something. Asked in two directions, the smaller answer counts"""
    sc = scene(P, I); fn = np.cross(P[I[:, 1]]-P[I[:, 0]], P[I[:, 2]]-P[I[:, 0]]); out = []
    for d in ((.31, .83, .46), (-.52, .21, .83)):
        d = nz(np.array(d, F)); o = q.astype(F).copy(); w = np.zeros(len(q), int); go = np.arange(len(q))
        for _ in range(60):
            i, t, *_ = cast(sc[0], o[go], np.repeat(d[None], len(go), 0), 99.); hit = i >= 0; go, i, t = go[hit], i[hit], t[hit]
            if not len(go): break
            w[go] += np.where(fn[i]@d > 0, 1, -1); o[go] += d*(t[:, None]+1e-4)
        out.append(w)
    return np.minimum(*out)
def check(n):
    """what two_legs has to say about every motion, and which part of the body goes into which: only what is not so in the sculpt itself, deeper than 2 cm, and not two neighbours at their joint"""
    from scipy.spatial import cKDTree
    b = motions(n); I = b.lods[0]; same = np.unique(np.round(b.V, 4), axis=0, return_index=True)[1]; T_ = {'arm': 'lowerarm hand', 'shoulder': 'clavicle upperarm', 'trunk': 'pelvis spine', 'head': 'neck Head', 'leg': 'thigh', 'foot': 'calf foot ball'}; kind = np.array([next((k for k, v in T_.items() if any(b.names[i].startswith(w) for w in v.split())), b.names[i]) for i in b.first]); near_ = {('arm', 'shoulder'), ('shoulder', 'trunk'), ('trunk', 'head'), ('head', 'cap'), ('leg', 'trunk'), ('leg', 'foot'), ('shoulder', 'head')}; rest = inside(b.V.astype(F), I, (b.V+b.N*.006)[same]) > 0; ar = np.linalg.norm(np.cross(b.V[I[:, 1]]-b.V[I[:, 0]], b.V[I[:, 2]]-b.V[I[:, 0]]), axis=1); g_ = np.random.default_rng(1); ti = g_.choice(len(I), 60000, p=ar/ar.sum()); tb = g_.dirichlet((1, 1, 1), 60000); tk = kind[I[ti][np.arange(60000), tb.argmax(1)]]          # 60,000 places on the skin: how deep something is, is measured to them
    for k in MORE or list(b.clips):
        (L, h), loop, hit, speed = b.clips[k]; bad = {}
        for f in range(0, len(L), 2):
            P, N = b.skin(L[f], h[f]); g = same[(inside(P.astype(F), I, (P+N*.006)[same]) > 0) & ~rest]
            S = (P[I[ti]]*tb[..., None]).sum(1)
            for a in np.unique(kind[g]):
                q = g[kind[g] == a]; o = np.nonzero(tk != a)[0]; d, j = cKDTree(S[o]).query(P[q]); to = tk[o[j]]
                for c in np.unique(to):
                    m = (to == c) & (d > .02) & (d < .25)
                    if m.sum() < 2 or tuple(sorted((a, c))) in {tuple(sorted(x)) for x in near_} and d[m].max() < .07: continue
                    x = bad.get((a, c), (0, 0, 0)); bad[(a, c)] = max(x, (round(float(d[m].max())*100, 1), int(m.sum()), round(f/30, 2)))
        print(f'{k}: '+('; '.join(f'{a} in {c} {v[0]} cm deep ({v[1]} points at {v[2]} s)' for (a, c), v in sorted(bad.items(), key=lambda t: -t[1][0])) or 'nothing goes into anything'), flush=True)
STEPS = dict(check=check, raw=raw, peek=peek, skin=skin, thin=thin, flat=flat, ask=ask, paint=paint, fig=fig, look=look, held=held, pose=pose, dist=dist, hues=hues, face=face); ALL = ('raw', 'skin', 'thin', 'flat', 'ask', 'paint', 'fig')
# lines of further beasts, each in a file of its own (tools/art/beasts/<name>.py), so that nobody has to write in this one; and the line somebody is working on (WARTABLE_LINE). They may use every name of this file, what they name themselves stays theirs
import glob
for f_ in sorted(glob.glob(ART+'/beasts/*.py'))+[x for x in [os.environ.get('WARTABLE_LINE', '')] if os.path.exists(x)]: exec(compile(open(f_, encoding='utf8').read(), f_, 'exec'), dict(globals()))
if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] in ('-h', '--help'): sys.exit(__doc__)
    do = ALL if a[0] == 'all' else ALL[ALL.index(a.pop(1)):] if a[0] == 'from' else a[0].split(',')
    MORE = [w for w in a[1:] if w not in T]
    for n in [w for w in a[1:] if w in T]:
        for s in do: say('==', s, n); STEPS[s](n)
