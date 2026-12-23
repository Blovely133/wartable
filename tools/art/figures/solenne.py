"""Solenne, the demon queen: pale blue skin, horned black hair, black and gold plate, crimson cloth, bat wings and throwing daggers."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from figure import *
from far import far
F = Figure('solenne', 1.80, 'f'); b = F.body('body.glb', skull=.925, tris=9200); b.views(F.lib); F.fit()
g = F.fist('r'); F.fist('l', curl=(22, 30, 18), thumb=(-.62, -.25, .75), bend=12)
# ---- crimson cloth: one panel in front, a split cape behind. What is left of it under the belt stays put
h, sa, v = b.hsv(); x, y, z = b.S.T; belt = F.R['pelvis'][1]; red = ((h < .045) | (h > .93)) & (sa > .42); gold = (h > .05) & (h < .15) & (sa > .3)
front = (np.abs(x) < .083) & (z > .040) & (y < belt-.02); cape = b.grow(red & (z < -.05) & (y < belt-.05), (red | gold | (v < .22)) & (z < -.02) & (y < belt-.03) & ((np.abs(x) > .20) | (z < -.115)))
F.pose(); fr = F.sheet(b, front, thick=.009, tris=520, name='tabard', up=.055); cp = F.sheet(b, cape, thick=.009, tris=1500, name='cape', smooth=1.4, axis='back', centre=(0, .02), up=.05); b.drop(front | cape | (red & (y > belt-.17) & (y < belt+.005) & (np.abs(x) < .15) & (np.abs(z) > .03)))
for p in (fr, cp): p.P = F.move(p.S, np.eye(len(BONES), dtype=np.float32)[[IDX['pelvis']]*len(p.S)]); p.W = np.zeros((len(p.S), len(BONES)), np.float32); p.W[:, IDX['pelvis']] = 1
py = F.D['pelvis'][1]; r1 = F.chain('tab', [(0, py-.03, .066), (0, py-.24, .072), (0, py-.44, .072), (0, py-.63, .070)], 'pelvis', stiff=.50, drag=.12, grav=.9, rad=.012); F.hang(fr, np.ones(len(fr.P)), [r1])
runs = [F.chain(n, [(sx*.10, py-.03, -.15), (sx*.17, py-.24, -.19), (sx*.215, py-.45, -.20), (sx*.25, py-.66, -.20)], 'pelvis', stiff=.46, drag=.12, grav=.9, rad=.006) for n, sx in (('capeL', 1), ('capeR', -1))]; F.hang(cp, np.ones(len(cp.P)), runs)
# ---- hair falling down the back. The back plate of her belt is as dark as the hair: below the shoulder blades only what hangs clear of her back counts, and nothing below the tip, or the plate is torn up with the hair
x, y, z = b.P.T; h, sa, v = b.hsv(); dark = v < .42; tip = F.D['neck_01'][1]-.50; hair = b.grow(dark & (z < -.17) & (y < F.D['neck_01'][1]-.05) & (np.abs(x) < .16) & (y > tip), dark & (z < -.10-.065*(1-step(y, 1.25, 1.45))) & (np.abs(x) < .19) & (y > tip)); m = b.soften(hair, 6)*step(y, F.D['Head'][1]+.03, F.D['neck_01'][1]-.02); ny = F.D['neck_01'][1]
hi = step(y, ny-.03, ny+.05)[:, None]; E = np.eye(b.W.shape[1], dtype=np.float32); b.W = b.W*(1-hair[:, None])+hair[:, None]*(E[IDX['Head']]*hi+E[IDX['spine_03']]*(1-hi)); F.hang(b, m, [F.chain('hair', [(0, ny+.03, -.17), (0, ny-.16, -.215), (0, ny-.36, -.235), (0, ny-.56, -.215)], 'Head', stiff=.30, drag=.06, grav=1., rad=.05, kind=2)])
# ---- the finely sculpted head
if os.path.exists(f'{F.lib}/head.glb'): hd = F.head('head.glb'); eyes = (hd.hsv()[1] > .55) & (hd.hsv()[0] > .09) & (hd.hsv()[0] < .17) & (hd.P[:, 2] > .03) & (hd.P[:, 1] > F.D['Head'][1]+.04) & (np.abs(hd.P[:, 0]) < .06); hd.glow = hd.soften(eyes, 1)*.10
# ---- wings, folded and opened by the game
W2 = f'{F.lib}/wing_2.png'; mk = cv2.imread(f'{F.lib}/m_wing_2.png', 0); hh, ww = mk.shape; cv2.fillPoly(mk, [np.int32([[0, .80*hh], [.27*ww, .775*hh], [.36*ww, .79*hh], [.50*ww, .99*hh], [0, hh]])], 0); cv2.imwrite(f'{F.lib}/m_wing.png', mk); sy = F.D['spine_03'][1]
ribs = lambda im: (im.max(2) < .26).astype(np.float32); root = v3(.055, sy+.02, -.125)
for sd, sg in (('L', 1), ('R', -1)):
    p = F.flat('wing'+sd, W2, f'{F.lib}/m_wing.png', root=(.315, .775), scale=1.02, shape=lambda u, vv: .03+.16*np.clip(u/.6, 0, 2)**1.4+.05*np.clip(-u/.2, 0, 1)-.035*np.sin(np.clip(vv/.7, 0, 1)*3.1), tris=1000, texel=.62, ribs=ribs, mirror=sg < 0)
    p.P = p.S+root*[sg, 1, 1]; a = F.bone('wing'+sd+'0', 'spine_03', root*[sg, 1, 1]); c = F.chain('wing'+sd+'x', [root*[sg, 1, 1]+v3(sg*.16, .42, -.06), root*[sg, 1, 1]+v3(sg*.42, .36, -.12), root*[sg, 1, 1]+v3(sg*.68, .28, -.22)], a, stiff=.80, drag=.16, grav=.10, rad=.02, kind=2)
    names = BONES+[q[0] for q in F.bones]; p.W = np.zeros((len(p.P), len(names)), np.float32); p.W[:, names.index(a)] = 1; u = np.abs(p.P[:, 0]-root[0]*sg); F.hang(p, step(u, .14, .30), [c], root=.6)
# ---- the dagger in her fist
gp = F.at(g, 'hand_r'); F.bone('weapon', 'hand_r', gp); L = .42
if os.path.exists(f'{F.lib}/dagger.glb'): d = F.add('dagger', 'dagger.glb', 760, texel=1.7, bone='weapon', scale=L, turn_=[[1, 0, 0], [0, 0, -1], [0, 1, 0]], at=gp, centre=(.5, .20, .5)); d.views(F.lib, prefix='d_')
far(F.finish(meta=dict(solid=1, eye=1.665, weapon='knife', throw=1, lift=(8, 12), grip=gp.tolist(), tip=(gp+[0, 0, L*.78]).tolist())))
