"""The dusk's hex caster of the lanes: a thin old goblin witch doctor in a ragged purple hood and robe, with a skull on the hood, crow feathers, a necklace of teeth and a skull staff. Takes the place of `priest`"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import figure
from squad import *
from far import far
QU = lambda n: max(20, n//8) if figure.QUICK else n
F = Figure('hexer', 1.60, 'm'); F.handy = .35; b = F.body('body.glb', skull=.90, tris=6950); b.views(F.lib); b.thin = True
F.fit(pelvis=(0, .850, -.035), spine_01=(0, .950, -.030), spine_02=(0, 1.050, -.025), spine_03=(0, 1.160, -.035), neck_01=(0, 1.300, -.050), Head=(0, 1.375, -.030), clavicle=(.040, 1.275, -.045), upperarm=(.185, 1.268, -.055), lowerarm=(.430, 1.262, -.026), hand=(.648, 1.256, .008), thigh=(.090, .830, -.045), calf=(.116, .500, -.032), foot=(.172, .100, -.105), ball=(.215, .020, .000))
if os.environ.get('STOP') == 'fit': F.proof(); sys.exit()
def kinds():
    x, y, z = b.S.T; h, sa, v = b.hsv(); skin = (h > .46) & (h < .70) & (sa < .66) & (y < .80); return x, y, z, np.abs(x), h, sa, v, skin
rim = lambda: np.interp(y, [1.30, 1.32, 1.40], [.102, .112, .168])          # half the width of the hood: outside of it lie the feathers
feathers = lambda: biggest(b, b.soften((v < .17) & (sa < .58) & (ax > rim()) & (ax < .345) & (y > 1.19) & (y < 1.43) & (z < .075), 4) > .5, 2)
x, y, z, ax, h, sa, v, skin = kinds(); hue = np.median(b.col[(ax > .46) & (ax < .58)], 0); claw = np.median(b.col[(ax > .84)], 0)
# what nobody can see goes: hips and thighs under the robe, and the hand that a closed fist replaces
inner = lambda: np.hypot(x*.78, z+.045) < .118
gone = skin & (y > .650) & (y < .880) & inner() | unseen(b, (y > .60) & (y < .90) & (ax < .19)) & inner() | (x < -.669); say('gone', int(gone.sum()), 'skin', hue.round(3), 'claw', claw.round(3)); b.drop(gone)
x, y, z, ax, h, sa, v, skin = kinds(); legs = (y < .700) & (np.hypot((ax-np.interp(y, [.10, .50, .70], [.170, .110, .100]))/1.0, z-np.interp(y, [.10, .30, .50, .70], [-.105, -.108, -.055, -.046])) < np.interp(y, [.05, .12, .30, .50, .70], [.40, .075, .062, .078, .082])) | (y < .30); legs &= (b.soften((h > .46) & (h < .705), 5) > .5) | (y < .410); legs = biggest(b, b.soften(legs, 3) > .5, 2); sever(b, legs, ~legs); quill = feathers(); sever(b, quill, ~quill); beak = (z > .080+.35*np.maximum(y-1.33, 0)) & (ax < .050) & (y > 1.200) & (y < 1.400); beak &= b.near(beak, 0) if hasattr(b, 'near') else beak; sever(b, beak & (y < 1.330), ~beak); say('feathers', int(quill.sum()), 'nose', int(beak.sum())); b.drop(crumbs(b, 250)); x, y, z, ax, h, sa, v, skin = kinds()
_, lab = connected_components(b.links(), directed=False); c = np.bincount(lab); top = np.zeros(lab.max()+1); np.maximum.at(top, lab, y); legs = (top[lab] < .74) & (y < .72); robe = ~legs & (y < .900); say('pieces', [(int(c[i]), b.S[lab == i].mean(0).round(2).tolist()) for i in np.argsort(-c)[:9]], 'legs up to', round(float(y[legs].max()), 3), 'robe down to', round(float(y[robe].min()), 3))
F.pose(); X, Y, Z = b.P.T
# ==== who follows which bone
ownleg(b, legs, x); follow(b, step(ax, .655, .680), both(x, 'hand')); nose = (z > .085) & (ax < .050) & (y > 1.215)
crow = b.soften(feathers(), 1); hood = (ax < .125+.60*np.maximum(y-1.30, 0)+.30*step(y, 1.395, 1.420)); hd = b.soften(np.maximum(step(y-(1.318+.10*z), -.025, .025)*hood*(crow < .5), nose), 3)*(crow < .5); q = b.W[:, IDX['Head']]+b.W[:, IDX['neck_01']]; b.W[:, IDX['spine_03']] += q; b.W[:, [IDX['Head'], IDX['neck_01']]] = 0; follow(b, hd, of('Head')); ease(b, np.clip(b.soften(((hd > .04) & (hd < .96))*1., 24)*3, 0, 1)*(1-nose), QU(260))
pit = np.exp(-((ax-.190)**2+(y-1.140)**2)/(2*.060**2)); ease(b, np.clip(pit*1.5, 0, 1), QU(600))
k = step(ax, .120, .280)[:, None]; follow(b, crow, (1-k)*(.70*of('spine_03')+.30*both(x, 'clavicle'))+k*(.45*both(x, 'clavicle')+.55*both(x, 'upperarm')))
s_ = step(x, -.09, .09)[:, None]; k = ((.44+.34*step(z, -.12, .05))*step(y, .870, .580))[:, None]; follow(b, b.soften(robe, 3), of('pelvis')*(1-k)+k*(s_*of('thigh_l')+(1-s_)*of('thigh_r'))); follow(b, b.soften((y > .900) & (y < 1.010) & (ax < .24), 6), .65*of('pelvis')+.35*of('spine_01'))
ease(b, b.soften(legs*np.exp(-((y-.500)/.075)**2), 4), QU(260))
r = F.chain('apron', [(0, .800, .070), (0, .430, .068)], 'pelvis', stiff=.42, drag=.10, grav=.8, rad=.05); F.hang(b, .66*b.soften(robe*step(y, .80, .56)*step(ax, .130, .050)*step(z, .000, .045), 5), [r], root=.5); r = F.chain('train', [(0, .800, -.165), (0, .440, -.188)], 'pelvis', stiff=.42, drag=.10, grav=.8, rad=.05); F.hang(b, .68*b.soften(robe*step(y, .80, .56)*step(z, -.090, -.150), 5), [r], root=.5)
r = F.chain('tip', [(0, 1.625, -.045), (.095, 1.735, -.040)], 'Head', stiff=.50, drag=.06, grav=.30, rad=.01, kind=3); F.hang(b, step(Y, 1.610, 1.720)*(ax < .22), [r], root=.2)
pink = (h > .80) & (h < .95) & (sa > .60) & (v > .25); eyes = b.soften(pink & (y > 1.38) & (y < 1.56) & (z > .02) & (ax < .11), 1); vial = b.soften(pink & (y > .86) & (y < .99) & (z > .02), 1); b.glow = eyes*.85+vial*.35
# ==== the skull staff
gp = F.D['hand_r']+v3(-.098, -.006, .004); F.bone('weapon', 'hand_r', gp); paw(F, 'r', gp, r=.0158, bar=.0160, color=hue, nail=hue*.55, back=.132, wrist=.026, long=1.10, tris=400)
W = 'weapons/w_hexer.glb'; M, lo, hi, _ = upright(W, wide=(0, -1, 0), pole=lambda S: (S[:, 1] < .12) & (S[:, 1] > -.44)); st = F.add('staff', W, 1500, texel=1.10, bone='weapon', scale=1., at=(0, 0, 0)); q = st.S@M.T; L = 1.38/np.ptp(q[:, 2]); low = q[:, 2].min(); u = (q[:, 2]-low)/np.ptp(q[:, 2]); ks = np.arange(.04, .66, .04); mid = np.array([[(q[np.abs(u-a) < .02][:, i].max()+q[np.abs(u-a) < .02][:, i].min())/2 for i in (0, 1)] for a in ks]); c = np.stack([np.interp(np.minimum(u, .62), ks, mid[:, i]) for i in (0, 1)], 1); GR = .44; g_ = np.array([np.interp(GR, ks, mid[:, i]) for i in (0, 1)]); q[:, :2] = q[:, :2]-c+(c-g_)*.45
wide = np.median(np.hypot(q[:, 0], q[:, 1])[np.abs(u-GR) < .015])*L; k = np.exp(-((u-GR)/.07)**4); q[:, :2] *= (1-(1-min(1, .0165/wide))*k)[:, None]; say('staff', round(float(L), 2), 'handle', round(float(wide), 4), 'from', q.min(0).round(3), 'to', q.max(0).round(3)); st.P = (q-[0, 0, low+GR*np.ptp(q[:, 2])])*L+gp; st.thin = True; st.views(f'{GEN}/weapons', names=('front',), prefix='w_hexer_'); hh, ss, vv = st.hsv(); st.glow = st.soften((hh > .78) & (hh < .95) & (ss > .55) & (vv > .25), 1)*.85
picture(b, .45, .30); F.proof(); F.proof(pose='P')
def lift(c, q): k = 1-step(c.max(1), .30, .62); g = c.mean(1)[:, None]; return np.clip((g+(c-g)*1.12)*(1+.62*k)[:, None]+.012*k[:, None], 0, 1)          # his cloth and skin are so dark that he would be a mere shadow from afar
far(F.finish(size=1024, lods=(9000, 3400, 1100), light=lift, out=f'{figure._P.OUT}/priest.pkl', meta=dict(weapon='staff', solid=1, grip=gp.tolist(), tip=(gp+[0, 0, .62]).tolist())))
