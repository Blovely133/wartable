"""Cindra, the Ashcaller: a volcanic sorceress in black stone and a gown of embers, crowned with living flame, with a staff of obsidian"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import figure
from squad import *
from far import far
QU = lambda n: max(20, n//8) if figure.QUICK else n
F = Figure('cindra', 1.80, 'f'); b = F.body('body.glb', skull=.877, tris=9500); b.thin = True; b.drop(crumbs(b, 9000)); b.views(F.lib); keepviews(b)
# she was sculpted with her thumbs up and her palms forward. Both forearms turn a quarter from the elbow on, as a real arm does, so the palms look down like everybody else's. The drawings follow: `place` turns back
def quarter(q, way):
    ax = np.abs(q[:, 0]); r = q[:, 0] < 0; cy = np.interp(ax, [.448, .716], [1.457, 1.460]); cz = np.where(r, np.interp(ax, [.448, .716], [-.160, -.157]), np.interp(ax, [.448, .716], [-.134, -.126])); a = way*np.pi/2*step(ax, .475, .715)*(q[:, 1] > 1.2); c, s = np.cos(a), np.sin(a); dy, dz = q[:, 1]-cy, q[:, 2]-cz; return np.stack([q[:, 0], cy+dy*c-dz*s, cz+dy*s+dz*c], 1)
b.S = quarter(b.S, 1); b.P = b.S.copy(); drawn = b.place; b.place = lambda q: drawn(quarter(q, -1))
# CUT 0
F.fit(pelvis=(0, .985, -.036), spine_01=(0, 1.100, -.020), spine_02=(0, 1.205, -.008), spine_03=(0, 1.325, -.022), neck_01=(0, 1.522, -.070), Head=(0, 1.607, -.030), clavicle=(.030, 1.462, -.055), upperarm=(.172, 1.462, -.104), upperarm_r=(-.172, 1.462, -.114), lowerarm=(.448, 1.457, -.134), lowerarm_r=(-.448, 1.459, -.160), hand=(.716, 1.460, -.126), hand_r=(-.716, 1.461, -.157), knuckle=(.802, 1.428, -.118), knuckle_r=(-.802, 1.426, -.152),
    thigh=(.099, .955, -.034), thigh_r=(-.096, .955, -.038), calf=(.168, .556, -.078), calf_r=(-.166, .556, -.082), foot=(.243, .108, -.114), foot_r=(-.238, .108, -.118), ball=(.264, .024, .014), ball_r=(-.259, .024, .010))
if os.environ.get('STOP') == 'fit': F.proof(); sys.exit()
g = fingers(F, 'r')+v3(.004, .005, 0); fingers(F, 'l', (26, 56, 78), .6, ((.70, .20, .68), (.86, .32, .40))); say('grip', g)
F.pose(); X, Y, Z = b.P.T
# CUT 1
# ==== the shoulder plates hang from the collarbones and follow a lifted arm only a little: otherwise their high rims would go through her face. Nothing but the head itself may turn with the head
x, y, z = b.S.T; ax = np.abs(x); h, sa, v = b.hsv(); steel = (sa < .46) | (h > .52) & (h < .72); zone = (y > 1.40) & (y < 1.70) & (ax > .102+.010*((z > -.02) & (y < 1.50))) & (ax < .36); plate = zone & (steel | (h < .045) & (sa > .7) & (y > 1.515) & (y < 1.66) & (ax < .17)); plate = b.soften(plate, 2) > .5; plate |= islands(b, zone & ~plate, 500); plate &= ~islands(b, plate, 900)
sever(b, plate, ~plate); follow(b, plate, .30*both(x, 'upperarm')+.70*both(x, 'clavicle')); skull = (y > 1.70) & (ax < .2) | (y > 1.552) & (ax < .105); k = b.W[:, [IDX['Head'], IDX['neck_01']]].sum(1)*~skull; b.W[~skull, IDX['Head']] = b.W[~skull, IDX['neck_01']] = 0; b.W[:, IDX['spine_03']] += k
# ==== the head. Face, ears, crown and spiked collar come from the finely sculpted head. That was drawn from the front only: the back of her skull and the tall flames are the body's, and the two meet behind the ears
top = twin(b, 'flame', 2300, 1.5); x, y, z = top.P.T; ax = np.abs(x); h, sa, v = top.hsv(); steel = (sa < .42) & (v < .60) & (z > -.035); front = z > np.interp(y, [1.735, 1.750, 1.780, 1.830], [-.036, .005, .040, .062]); ear = (y < 1.714) & (z > -.080) & (ax > np.interp(y, [1.60, 1.64, 1.66, 1.68, 1.70, 1.714], [.056, .050, .052, .057, .066, .085]))
top.drop(~((y > 1.70) & (ax < .2) | (y > 1.535) & (ax < .105)) | front | ear | steel & (y > 1.60) & (y < 1.84)); top.drop(crumbs(top, 1500)); F.parts.append(top)
hd = F.head('head.glb', cut=1.0, tris=5600, drop=lambda b: (b.P[:, 1] > 1.70) & (np.abs(b.P[:, 0]) < .2) | (b.P[:, 1] > 1.552) & (np.abs(b.P[:, 0]) < .105), keep=lambda p: np.ones(len(p.S), bool)); hd.thin = True; hd.seam = hd.seamcol = None; keepviews(hd)
x, y, z = hd.P.T; ax = np.abs(x); h, sa, v = hd.hsv(); fire = hd.grow(y > 1.845, (y > 1.788-.040*(x/.062)**2) & (z < .080) & (ax < .078)); back = z < np.where(y > 1.576, -.046, -9)
hd.drop(fire | back); hd.drop(crumbs(hd, 700))
x, y, z = top.P.T; # behind the ears the fine head still has the edge of a hood over her skin: away with it. SKIN: how far out her real skin lies there. Then neck and old skull reach out to the same width
SY, SKIN = [1.56, 1.58, 1.60, 1.62, 1.64, 1.66, 1.68, 1.70, 1.72], [.048, .0475, .049, .051, .054, .056, .058, .0645, .062]; hx, hy, hz = hd.P.T; off = np.abs(hx-.003)-np.interp(hy, SY, SKIN)-.4*(hz+.044); hd.drop((hz < -.0335) & (hy > 1.606) & (hy < 1.702) & (off > .0045) & (off < .020)); hd.drop(crumbs(hd, 700))
ks = np.arange(1.555, 1.706, .01)
for sg in (1, -1):
    q = (x*sg > .02) & (np.abs(z+.046) < .006); w = np.array([np.median(np.abs(x[q & (np.abs(y-a) < .006)])) if (q & (np.abs(y-a) < .006)).sum() > 3 else np.nan for a in ks]); ok = np.isfinite(w); k = np.clip((np.interp(ks, SY, SKIN)+.003*sg+.0018)/np.interp(ks, ks[ok], w[ok]), .92, 1.5); k = np.convolve(np.pad(k, 1, mode='edge'), [.25, .5, .25], 'valid'); say('neck wider', k.round(2).tolist()); m = x*sg > 0; top.P[m, 0] *= 1+(np.interp(y[m], ks, k)-1)*step(y[m], 1.725, 1.700)*step(z[m], -.110, -.055)
for p in (b, hd, top): say(p.name, 'open edges', [(len(l), p.P[l].mean(0).round(3).tolist(), np.ptp(p.P[l], 0).round(3).tolist()) for l in sorted(loops(p.F), key=lambda l: -len(l))[:9]])
# CUT 2
# ==== what is open is closed, so nobody looks into her when she lifts an arm or bows: shoulders and plates under each other, the neck, the rims of the collar. The front of the flames runs down onto her head
for l in loops(b.F):
    if len(l) > 20: lid(b, l, 10 if len(l) > 200 else 6, 200 if len(l) > 200 else 80, sink=0. if len(l) > 200 else .012)
for l in loops(hd.F):
    q = hd.P[l]
    if len(l) > 5 and abs(q[:, 1].mean()-1.576) < .006 and np.ptp(q[:, 1]) < .012: lid(hd, l, 3, 6)
from scipy.ndimage import uniform_filter1d
for l in sorted(loops(top.F), key=lambda l: -len(l)):
    if len(l) > 200:
        V = top.P[l]; k = (step(V[:, 2], -.034, -.010)*step(V[:, 1], 1.732, 1.745))[:, None]
        for _ in range(5): V = uniform_filter1d(V, 9, axis=0, mode='wrap')
        top.P[l] += (V-top.P[l])*k; q = top.P[l]; hem(top, l, lambda V: np.stack([-.22*V[:, 0], -np.maximum(V[:, 1]-1.752, 0)-.004, -.012*step(V[:, 1], 1.76, 1.80)], 1), 4, only=(q[:, 1] > 1.728) & (q[:, 2] > -.040)); q = top.P[l]; hem(top, l, lambda V: np.tile([0, -.020, 0], (len(V), 1)), 2, only=q[:, 1] < 1.560)
    elif len(l) > 8: lid(top, l, 4, 40)
# ==== paint for what the drawing from the front never saw: all of her crown and collar is one black stone, and nothing is plain white
def seen(p, d):
    """what lies open to somebody looking from the direction d"""
    from embreex import rtcore_scene as rtcs; from embreex.mesh_construction import TriangleMesh
    sc = rtcs.EmbreeScene(); TriangleMesh(sc, p.P[p.F].astype(np.float32)); N = p.normals(p.P, 1); d = unit(np.asarray(d, float)); return (N@d > .22) & (sc.run((p.P+N*.0012+d*.0012).astype(np.float32), np.broadcast_to(d, N.shape).astype(np.float32).copy()) < 0)
def dye(p, how, color):
    """lays a colour over the points, as far as `how` says"""
    how = np.clip(np.asarray(how, np.float32), 0, 1); p.tint = np.zeros((len(p.S), 4), np.float32) if p.tint is None else p.tint; a = p.tint[:, 3]*(1-how)+how; k = how/np.maximum(a, 1e-6); p.tint[:, :3] = p.tint[:, :3]*(1-k[:, None])+np.asarray(color, np.float32)*k[:, None]; p.tint[:, 3] = a
x, y, z = hd.P.T; ax = np.abs(x); h, sa, v = hd.hsv(); front = seen(hd, (0, 0, 1)); grey = (sa < .42) & (v < .62)
neck = np.hypot(x, z+.060) < np.interp(y, [1.52, 1.55, 1.575, 1.60], [.058, .062, .066, .075]); collar = hd.grow((y < 1.505), (y < 1.5775) & ~(hd.soften(neck & (z > -.10), 1) > .5)); collar = hd.soften(collar, 2) > .5
crown = (y > 1.712-.014*step(z, .02, -.02)) & ~((ax > .070) & (z < -.012) & (y < 1.714)); rock = np.median(hd.col[front & grey & (y > 1.72)], 0); lum = hd.col.mean(1); say('stone', rock.round(3), 'collar', int(collar.sum())); shade = np.clip(.70+.5*lum/np.median(lum[crown]), .7, 1.5)[:, None]
brown = (sa > .38) & (h < .16) & (y > np.interp(ax, [0, .015, .04, .055, .065], [1.698, 1.714, 1.735, 1.731, 1.712])+.002); dye(hd, hd.soften(crown & (~front | brown) | collar & (sa > .30) & ~(front & grey), 2), rock*shade)
x, y, z = top.P.T; h, sa, v = top.hsv(); t = step(y, 1.755, 1.905)[:, None]; way = np.arctan2(x, z+.04); lick = .5+.5*np.sin(way*9+2.2*np.sin(y*34+way*2)+y*22); lick = (lick*lick*(3-2*lick))[:, None]; fire = v3(1, .74, .24)*(1-t)+v3(1, .50, .09)*t; fire = fire*(1-.45*lick*(.35+.65*t))+v3(1, .36, .04)*.45*lick*(.35+.65*t); dye(top, top.soften((sa < .55) & (v > .62) & (y > 1.70) | (y > 1.74) & (z > -.05) & (v < .75) & (y < 1.83), 5)*.92, fire)
def plate_(p): q, ay = p.S, np.abs(p.S[:, 0]); s_, vv = p.hsv()[1:]; return (q[:, 1] > 1.40) & (ay > .10) & (ay < .36) & (s_ < .46)
# CUT 3
# ==== who follows which bone
def neckw(P): q = step(P[:, 1]-1.607+(P[:, 2]+.030)*.45, -.030, .006)[:, None]; return q*of('Head')+(1-q)*of('neck_01')
hd.W = neckw(hd.P); follow(hd, hd.soften(collar, 1), .65*of('spine_03')+.35*of('neck_01')); x, y, z = hd.P.T; drop_ = hd.grow((y < 1.62) & (y > 1.605) & (np.abs(x) > .068) & (z > -.01) & (sa.max() > 0), (np.abs(x) > .052) & (z > -.02) & (y > 1.552) & (y < 1.70) & ~collar & ((sa < .42) | (hd.hsv()[2] > .60) | (np.abs(x) > .072))) if False else (np.abs(x) > .056) & (z > -.014) & (y > 1.556) & (y < 1.70) & ~collar; follow(hd, hd.soften(drop_, 1), of('Head'))
top.W = neckw(top.P); x, y, z = top.P.T
for a in np.arange(1.78, 2.05, .04): m = np.abs(y-a) < .012; say('flame', round(a, 2), *(f'{n}: x {x[k].min():+.3f} {x[k].max():+.3f} z {z[k].min():+.3f} {z[k].max():+.3f}' if k.any() else '-' for n, k in (('mid', m & (np.abs(x) < .06)), ('l', m & (x > .06)), ('r', m & (x < -.06)))))
FL = [F.chain(n, p, 'Head', stiff=.34, drag=.10, grav=-.5, rad=.02, kind=3) for n, p in (('flC', [(0, 1.80, -.030), (0, 1.92, -.040), (0, 2.05, -.045)]), ('flL', [(.075, 1.77, -.050), (.105, 1.86, -.055), (.125, 1.95, -.055)]), ('flR', [(-.075, 1.77, -.050), (-.105, 1.86, -.055), (-.125, 1.95, -.055)]))]; names = [*BONES, *[q[0] for q in F.bones]]
s_ = np.stack([1-step(np.abs(x), .040, .085), step(x, .040, .085), step(-x, .040, .085)], 1); W = np.pad(top.W, ((0, 0), (0, len(names)-top.W.shape[1])))
for (ns, pts), w in zip(FL, s_.T): g_ = w*step(y, pts[0][1], pts[0][1]+.07); k = step(y, pts[1][1]-.035, pts[1][1]+.035); W -= g_[:, None]*np.pad(top.W, ((0, 0), (0, len(names)-top.W.shape[1]))); W[:, names.index(ns[0])] += g_*(1-k); W[:, names.index(ns[1])] += g_*k
top.W = W.astype(np.float32)
# ---- gown and front panel hang where they were sculpted, only a little closer to her straight legs
X, Y, Z = b.P.T; x, y, z = b.S.T; ax = np.abs(x); h, sa, v = b.hsv(); warm = ((h < .17) | (h > .96)) & (sa > .45); red = ((h < .036) | (h > .96)) & (sa > .70) & (y < 1.09) & (ax < .45); zone = (ax < .135) & (y > .25) & (y < 1.075) & (z > np.interp(y, [.26, .84, .96, 1.08], [.060, .064, .080, .088]))
panel = b.grow(red & (z > .075) & (ax < .09) & (np.abs(y-.50) < .02), zone & (warm | (y < .50) & (ax < .085))); skirt = b.soften(red & ~panel, 2) > .5; skirt &= ~panel; cloth = skirt | panel; cloth |= islands(b, ~cloth & (y < 1.05) & (y > .10), 500) & (y > .10); skirt = cloth & ~panel; skirt &= ~islands(b, skirt, 400); cloth = skirt | panel; b.mark = skirt+2.*panel
sever(b, cloth & (y < 1.045), ~cloth & (y < 1.045)); b.P[cloth] = b.S[cloth]
for l in loops(b.F):          # where a leg touched the gown its lining has a gap
    q = b.S[l]
    if cloth[l].all() and len(l) > 14 and q[:, 1].mean() < 1.0:
        say('lining', len(l), q.mean(0).round(2), np.ptp(q, 0).round(2)); o = len(b.S); lid(b, l, 12 if len(l) > 80 else 5, 260 if len(l) > 80 else 60); n = len(b.S)-o; skirt, panel, cloth = (np.r_[m, np.full(n, m[l].mean() > .5)] for m in (skirt, panel, cloth))
# where the outside of a thigh was one with the gown it is open now. A round inlay just under the skin closes it: the leg's own outline, slice by slice, carried on across the gap
def inlay(sd):
    P = b.P; m = ~cloth & (P[:, 0]*sd > .004) & (np.abs(P[:, 0]) < .26) & (P[:, 1] > .54) & (P[:, 1] < 1.06); ix = np.nonzero(m)[0]; Q = P[ix]; hs = np.linspace(.565, 1.00, 17); A = np.radians(np.arange(-20, 181, 10.)); G = np.radians(np.arange(-180, 180, 10.)); V = np.zeros((len(hs), len(A), 3))
    for i, h0 in enumerate(hs):
        q = Q[np.abs(Q[:, 1]-h0) < .012]; q = q[(q[:, 0]*sd < .200)]; z0, z1 = np.percentile(q[:, 2], [1, 99]); cz = (z0+z1)/2; cx = np.percentile(q[:, 0]*sd, 2)+(z1-z0)/2; dx, dz = q[:, 0]*sd-cx, q[:, 2]-cz; a = np.arctan2(dx, dz); r = np.hypot(dx, dz); k = [np.abs((a-g+np.pi) % (2*np.pi)-np.pi) < .10 for g in G]; ok = np.array([w.sum() > 3 for w in k]); R = np.array([np.percentile(r[w], 60) if o else 0 for w, o in zip(k, ok)]); R = np.interp(A, G[ok], R[ok], period=2*np.pi)-.003-.022*step(h0, .625, .575)-.020*step(h0, .76, .90); V[i] = np.stack([sd*(cx+R*np.sin(A)), np.full(len(A), h0), cz+R*np.cos(A)], 1)
    for _ in range(3): V[1:-1] = (V[:-2]+2*V[1:-1]+V[2:])/4
    from scipy.ndimage import zoom; V = zoom(V, (6, 3, 1), order=1); wide = np.interp(V[..., 1], [.30, .60, .90, 1.02], [.320, .253, .212, .200])*(1-.22*step(V[..., 1], 1.0, .3))-.024; V[..., 0] = sd*np.minimum(V[..., 0]*sd, wide)          # close together, or the painter mixes in what lies behind; and always inside the gown
    n = V.shape[1]; i, j = [w.ravel() for w in np.meshgrid(np.arange(len(V)-1), np.arange(n-1), indexing='ij')]; a, c, d, e = i*n+j, i*n+j+1, (i+1)*n+j, (i+1)*n+j+1; T = np.r_[np.c_[a, c, e], np.c_[a, e, d]]; T = T if sd > 0 else T[:, ::-1]; V = V.reshape(-1, 3); near = ix[cKDTree(Q*[1, 4, 1]).query(V*[1, 4, 1])[1]]; f = b.hsv(); fl = ix[(f[0][ix] > .022) & (f[0][ix] < .078) & (f[1][ix] > .45) & (f[2][ix] < .8)]
    new = more(b, near, V, T+len(b.S), np.median(b.col[fl], 0)); b.S[new, 2] -= 2.; return len(V)          # colours are looked up by place in the sculpt, where the inlay touches the gown: so it lies apart there
for l in loops(b.F):          # and the boots have small holes there
    q = b.P[l]
    if ~cloth[l].any() and len(l) > 14 and .36 < q[:, 1].mean() < .60 and np.abs(q[:, 0]).max() < .30: say('boot', len(l), q.mean(0).round(2)); o = len(b.S); near = ~cloth & (np.linalg.norm(b.P-q.mean(0), axis=1) < .09) & (b.hsv()[0] > .45) & (b.hsv()[0] < .75); hue = np.median(b.col[near], 0); lid(b, l, 6, 80, hue); n = len(b.S)-o; b.tint[l, :3] = hue; b.tint[l, 3] = 1; skirt, panel, cloth = (np.r_[w, np.zeros(n, bool)] for w in (skirt, panel, cloth))
rim = np.zeros(len(b.S), bool)          # the frayed edge the gown left on the thigh goes
for l in loops(b.F): rim[l] = True
rim &= ~cloth & (b.P[:, 1] > .60) & (b.P[:, 1] < .97) & (np.abs(b.P[:, 0]) < .24)
for _ in range(5): rim = (b.links()@rim.astype(np.float32) > 0) | rim
rim &= ~cloth & (b.P[:, 1] < .985); k = ~rim[b.F].any(1); say('frayed', int((~k).sum())); b.F, b.C, b._A = b.F[k], b.C[k], None
for sd in (1, -1): n = inlay(sd); skirt, panel, cloth = (np.r_[w, np.zeros(n, bool)] for w in (skirt, panel, cloth))
b.S[cloth] = b.P[cloth]; b.mark = skirt+2.*panel; X, Y, Z = b.P.T; x, y, z = b.S.T; ax = np.abs(x); h, sa, v = b.hsv(); legs = (y < .97) & ~cloth & (ax < .40)
k_ = lambda y: 1-.22*step(np.asarray(y, float), 1.0, .3)
b.P[skirt, 0] *= k_(y[skirt])
GY = [.12, .30, .60, .90, 1.02]; GX, GZ, GB = [.362, .320, .253, .212, .150], [-.125, -.120, -.068, -.002, -.030], [-.340, -.315, -.239, -.195, -.176]          # her gown, slice by slice: half width, middle and back edge
def gown(a, y0): a = math.radians(a); m = np.interp(y0, GY, GZ); return v3(np.interp(y0, GY, GX)*float(k_(y0))*math.sin(a), y0, m+(m-np.interp(y0, GY, GB))*math.cos(a))
way = np.degrees(np.arctan2(x/np.interp(y, GY, GX), (z-np.interp(y, GY, GZ))/(np.interp(y, GY, GZ)-np.interp(y, GY, GB)))); DIR = np.array([72, 108, 144, 180, -144, -108, -72.]); u = np.clip(np.where(way < 0, way+360, way), 72, 288)
sh = np.exp(-((u[:, None]-(72+36*np.arange(7)))/42)**2/2); sh = sh/sh.sum(1, keepdims=True)*skirt[:, None];          # wide shares: the front edges fly, and the cloth beside them has to come along
sh = np.concatenate([sh, panel[:, None]], 1).astype(np.float32)
t = .28*step(np.abs(way), 170, 110)*skirt; w = step(x, -.03, .03); follow(b, cloth, of('pelvis')*(1-t[:, None])+of('thigh_l')*(t*w)[:, None]+of('thigh_r')*(t*(1-w))[:, None])
runs = [F.chain(f'gn{i}', [gown(a, y0) for y0 in (1.02, .74, .44, .13)], 'pelvis', stiff=.60, drag=.13, grav=.9, rad=.02) for i, a in enumerate(DIR)]+[F.chain('pnl', [(.003, 1.03, .088), (.003, .85, .092), (.003, .66, .096), (.003, .47, .100), (.003, .27, .100)], 'pelvis', stiff=.50, drag=.12, grav=1., rad=.02)]
swing(F, b, sh, runs); ease(b, .97*skirt*step(y, .16, .26)*step(y, .74, .62), QU(500))          # knee high the links of the gown bend most when she falls
# ---- what is stiff stays stiff: belt and hip plates, bracers, boots with their knee guards
grey = (sa < .46) | (h > .45) & (h < .75); belt = b.soften(grey & (y > .93) & (y < 1.21) & (ax < .27) & ~cloth, 3); follow(b, belt, of('pelvis')); ownleg(b, legs, x)
ease(b, np.clip(1.4*np.exp(-(x**2+(y-.885)**2)/(2*.05**2)), 0, 1)*legs, QU(400)); ease(b, b.soften((y > 1.13) & (y < 1.23) & ~cloth & (ax < .2) & (belt < .5), 6)*.8, QU(300))
boot = legs & (h > .42) & (h < .78) & (y > .17) & (y < .68); boot |= legs & (y > .17) & (y < .50); follow(b, b.soften(boot, 3), both(x, 'calf'))
AX = np.abs(X); follow(b, b.soften(step(AX, .450, .464)*step(AX, .728, .712), 1), both(X, 'lowerarm'))
pit = np.exp(-((AX-.190)**2+(Y-1.375)**2)/(2*.055**2)); ease(b, np.clip(pit*1.4, 0, 1)*~(b.soften(plate_(b), 1) > .5), QU(420))
thicken(b, cloth)
# ---- one skin all over: the drawing of her face is brown, that of her body nearly red
def tan(p, m, k=.80): lum = p.col.mean(1); lum = np.clip(lum/np.median(lum[m]), .55, 1.6)[:, None]; dye(p, p.soften(m, 2)*k, np.clip(np.array([.385, .207, .115])*lum**.8, 0, 1))
x, y, z = b.S.T; ax = np.abs(x); h, sa, v = b.hsv(); flesh = (h > .022) & (h < .078) & (sa > .45) & (v < .80); glowing = b.soften((h > .078) & (h < .19) & (v > .60), 2) > .25; tan(b, ((ax > .20) & (y > 1.30) & flesh | (ax > .735) & (y > 1.2) | legs & flesh | (z < -.06) & (y > 1.20) & (ax < .16) & (h > .036) & flesh) & ~cloth & ~glowing)
x, y, z = top.P.T; h, sa, v = top.hsv(); tan(top, (y < 1.76) & (z < -.03) & (h < .078) & (v < .74) & (sa > .4) & (top.tint[:, 3] < .3)); x, y, z = hd.P.T; h, sa, v = hd.hsv(); tan(hd, (y < 1.715) & ~collar & ~front & (sa > .42) & (h < .115) & (z < .02) & (v < .85) & (hd.tint[:, 3] < .3) & ~((np.abs(x) > .056) & (z > -.014) & (y < 1.65)), .55)
# ---- light: the flames, the earrings, the cracks full of lava, her eyes
x, y, z = b.S.T; h, sa, v = b.hsv(); lava = (h > .055) & (h < .19) & (sa > .35) & (v > .66); b.glow = (b.soften(lava & (y > 1.02), 1)*.30+b.soften(panel & (h > .055) & (h < .19) & (v > .66), 2)*.34).astype(np.float32)
x, y, z = top.P.T; h, sa, v = top.hsv(); top.glow = (top.soften((y > 1.70) & ((v > .70) | (top.tint[:, 3] > .5)), 3)*np.interp(y, [1.72, 1.78, 1.90, 2.05], [.35, .62, .75, .85])).astype(np.float32)
x, y, z = hd.P.T; ax = np.abs(x); h, sa, v = hd.hsv(); fire = (h > .05) & (h < .18) & (sa > .50) & (v > .62); drop_ = fire & (ax > .060) & (y > 1.555) & (y < 1.645) & (z > -.02); iris = fire & (np.abs(y-1.683) < .009) & (np.abs(ax-.034) < .011) & (z > .03); crack = fire & (h > .115) & (z > -.03) & (ax < .075) & ~iris & (y < 1.705) & ~drop_; hd.glow = np.maximum(np.maximum(hd.soften(drop_, 2)*.55, hd.soften(iris, 1)*.12), hd.soften(crack, 1)*.16).astype(np.float32); say('irises', int(iris.sum()), 'cracks', int(crack.sum()), 'drops', int(drop_.sum()))
# CUT 4
# ==== the staff: a claw of black stone around a fire. Its paint is taken straight from the drawing, for the back as well
import cv2
def seen_(p): p.P = p.S; m = seen(p, (0, 0, 1)); return p.soften(m, 1) > .4
gp = F.at(g, 'hand_r'); F.bone('weapon', 'hand_r', gp); W3 = 'weapons/w_cindra.glb'; M = upright(W3)[0]; st = F.add('staff', W3, 1650, texel=1.2, bone='weapon'); lab, c = st.pieces(); say('staff pieces', np.sort(c)[::-1][:8].tolist()); st.drop(c[lab] < c.max()*.06); st.drop((st.S[:, 1] > .30) & (st.col.max(1) < .06)); st.drop(crumbs(st, 400))
im = cv2.cvtColor(cv2.imread(f'{GEN}/weapons/w_cindra_f_front.png'), cv2.COLOR_BGR2RGB).astype(np.float32)/255; full = im.max(2) > .045; full = cv2.erode(np.uint8(full), np.ones((3, 3), np.uint8), iterations=3) > 0; lab, k = cv2.connectedComponents(np.uint8(full))[1], 0; k = np.argmax(np.bincount(lab[lab > 0])); im = bleed(im, (lab == k)); im = cv2.GaussianBlur(im, (0, 0), .8); ys = np.nonzero((lab == k).any(1))[0]; S = st.S; K = np.ptp(ys)/np.ptp(S[:, 1]); mid = np.abs(S[:, 1]+.25) < .05; cx = np.median(np.nonzero((lab == k)[int(ys[-1]-(-.25-S[:, 1].min())*K)])[0]); px = np.clip(cx+(S[:, 0]-(S[mid, 0].min()+S[mid, 0].max())/2)*K, 0, 1023).astype(int); py = np.clip(ys[-1]-(S[:, 1]-S[:, 1].min())*K, 0, 1023).astype(int); c = im[py, px].copy(); H = cv2.cvtColor(c[None], cv2.COLOR_RGB2HSV)[0]; back = ~seen_(st); own = st.hsv(); stone = back & ((own[1] < .74) | (own[2] < .45)); lum = st.col.mean(1); lum = lum/np.median(lum[stone]); c[stone] = (np.array([.105, .092, .100])*np.clip(lum, .5, 1.9)[:, None])[stone].astype(np.float32); H = cv2.cvtColor(c[None].astype(np.float32), cv2.COLOR_RGB2HSV)[0]; fire = (H[:, 0] < 62) & (H[:, 1] > .62) & (H[:, 2] > .55) | (H[:, 0] < 66) & (H[:, 1] > .22) & (H[:, 2] > .88) & ~back; fire |= islands(st, ~fire & ~back, 260) & (c.max(1) > .6) & (S[:, 1] > .1); fire = st.soften(fire, 2)
c = np.where((fire > .5)[:, None], c, np.clip(c*1.25+.030, 0, 1)); st.tint = np.c_[c, np.ones(len(c))].astype(np.float32); st.glow = (step(fire, .25, .8)*.95).astype(np.float32)
q = S@M.T; m = (q[:, 2] > -.33) & (q[:, 2] < -.08); q[:, :2] -= (q[m, :2].min(0)+q[m, :2].max(0))/2; L = 1.69/np.ptp(q[:, 2]); q[:, 2] = (q[:, 2]-q[:, 2].min())*L-.66; q[:, :2] *= L*(.56+.26*step(q[:, 2], .15, .45)+.20*step(-q[:, 2], .40, .52))[:, None]; st.P = q+gp; st.thin = True; say('staff', q.min(0).round(3), q.max(0).round(3), 'thick', np.abs(q[np.abs(q[:, 2]) < .05, :2]).max(0).round(3))
# CUT 5
picture = None; F.proof(pose='P'); far(F.finish(meta=dict(weapon='staff', solid=1, eye=1.683, grip=gp.tolist(), tip=(gp+[0, 0, 1.03]).tolist())))
