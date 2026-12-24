"""The sun's mage of the lanes: a slender fox in a white and gold robe with a blue hood and a big tail, who carries a sun lantern on a staff. Takes the place of `acolyte`"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import figure
from squad import *
from far import far
QU = lambda n: max(20, n//8) if figure.QUICK else n
F = Figure('fox', 1.50, 'f'); F.handy = .35; b = F.body('body.glb', skull=.905, tris=6900); b.views(F.lib); b.thin = True
F.fit(pelvis=(0, .812, .045), spine_01=(0, .912, .055), spine_02=(0, 1.005, .060), spine_03=(0, 1.105, .045), neck_01=(0, 1.275, .010), Head=(0, 1.345, .020), clavicle=(.030, 1.185, .010), hand=(.556, 1.182, -.016), thigh=(.078, .805, .045), calf=(.058, .435, .055), foot=(.057, .095, .000), ball=(.060, .020, .100))
if os.environ.get('STOP') == 'fit': F.proof(); print({k: v.round(3).tolist() for k, v in F.Js.items() if not k.endswith('_r')}); sys.exit()
F.fist('l', curl=(22, 34, 22), thumb=(-.80, -.45, .40))
def kinds():
    x, y, z = b.S.T; h, sa, v = b.hsv(); orange = (h > .02) & (h < .105) & (sa > .60) & (v > .36); blue = (h > .54) & (h < .72) & (sa > .40); tail = (z < -.170) & (y < .90) | orange & (z < -.090) & (y > .41) & (y < .90) | (z < -.085) & (y <= .41); return x, y, z, np.abs(x), h, sa, v, orange, blue, tail
x, y, z, ax, h, sa, v, orange, blue, tail = kinds(); glove = np.median(b.col[(x < -.60)], 0)
# what nobody can see goes: thighs and hips inside the robe, and the hand that a closed fist replaces
gone = orange & ~tail & (y > .745) & (y < .93) & (z > -.10) | unseen(b, (y > .66) & (y < .90) & (ax < .22) & (z > -.10)) | (x < -.558); say('gone', int(gone.sum()), 'glove', glove.round(3)); b.drop(gone)
x, y, z, ax, h, sa, v, orange, blue, tail = kinds(); sever(b, tail, ~tail); legs = orange & ~tail & (y > .20) & (y < .76) & (z > -.10) | (y < .36) & ~tail; sever(b, legs, ~legs & ~tail); b.drop(crumbs(b, 900)); x, y, z, ax, h, sa, v, orange, blue, tail = kinds(); legs = orange & ~tail & (y > .20) & (y < .76) & (z > -.10) | (y < .36) & ~tail
_, lab = connected_components(b.links(), directed=False); c = np.bincount(lab); say('pieces', [(int(c[i]), b.S[lab == i].mean(0).round(2).tolist()) for i in np.argsort(-c)[:8]])
F.pose(); X, Y, Z = b.P.T
# ==== who follows which bone
ownleg(b, legs, x); hood = b.soften(blue & ((y > 1.045) | (z < -.080) & (y > .97)), 4); k = (.50*step(ax, .125, .235))[:, None]; follow(b, hood, (1-k)*(.80*of('spine_03')+.20*both(x, 'clavicle'))+k*both(x, 'upperarm')); ease(b, np.clip(hood*3, 0, 1)*step(ax, .10, .16), QU(160))
pit = np.exp(-((ax-.150)**2+(y-1.115)**2)/(2*.045**2)); ease(b, np.clip(pit*1.4, 0, 1)*(1-hood), QU(400))
robe = ~legs & ~tail & (y > .34) & (y < .945); k = ((.42+.30*step(z, -.06, .10))*step(y, .915, .66))[:, None]; s_ = step(x, -.09, .09)[:, None]; follow(b, robe, of('pelvis')*(1-k)+k*(s_*of('thigh_l')+(1-s_)*of('thigh_r'))); follow(b, b.soften((y > .945) & (y < 1.03), 6), .55*of('pelvis')+.45*of('spine_01'))
ease(b, b.soften(legs*np.exp(-((y-.435)/.075)**2), 4), QU(260))
coat = robe*step(y, .72, .52)*step(z, .045, -.085); r = F.chain('coat', [(0, .700, -.105), (0, .385, -.125)], 'pelvis', stiff=.42, drag=.10, grav=.8, rad=.05); F.hang(b, .72*b.soften(coat, 6), [r], root=.55)
r = F.chain('tail', [(0, .800, -.125), (0, .640, -.255), (0, .420, -.305), (0, .110, -.360)], 'pelvis', stiff=.50, drag=.07, grav=.25, rad=.03, kind=2); names = BONES+[q[0] for q in F.bones]; t0, t1, t2 = (np.eye(len(names), dtype=np.float32)[names.index(q)] for q in r[0]); pl = np.zeros(len(names), np.float32); pl[IDX['pelvis']] = 1; a = step(Y, .84, .74)*np.maximum(step(Z, -.115, -.185), step(Y, .70, .58)); p1 = step(Y, .72, .52); p2 = step(Y, .50, .31); follow(b, tail, ((1-a)[:, None]*pl+a[:, None]*((1-p1)[:, None]*t0+(p1*(1-p2))[:, None]*t1+(p1*p2)[:, None]*t2)))
# ==== the lantern on its staff
gp = F.D['hand_r']+v3(-.084, -.006, .004); F.bone('weapon', 'hand_r', gp); paw(F, 'r', gp, r=.0150, bar=.0165, color=glove, back=.125, wrist=.034, tris=380)
W = 'weapons/w_fox.glb'; M, _, _, w = upright(W, wide=(0, -1, 0), pole=lambda S: S[:, 1] < -.02); L = 1.30; st = F.add('staff', W, 1350, texel=1.15, bone='weapon', scale=1., at=(0, 0, 0)); S = st.S.copy(); head = step(S[:, 1], .055, .085); ax_ = -.267; S[:, 2] = ax_+(S[:, 2]-ax_)*(1-head*.80)-head*.028; low = S[:, 1] < -.02; mid = S[low].mean(0); q = (S-mid)@M.T; q[:, :2] *= (1-.22*(1-head))[:, None]; q[:, 2] -= q[:, 2].min(); st.P = q*L+gp+v3(0, 0, -.600); st.thin = True; st.views(f'{GEN}/weapons', names=('front',), prefix='w_fox_')
d = np.hypot(st.S[:, 0], st.S[:, 1]-.212); lamp = (st.S[:, 2] > -.045) & (d < .088); hh, ss, vv = st.hsv(); say('staff', q[:, 2].max().round(3)*L, 'lamp', int(lamp.sum()), 'its colour', np.median(st.col[lamp], 0).round(2)); lamp = lamp & (vv > .70); st.glow = st.soften(lamp*1., 3)*(.72+.28*step(d, .085, .02)); st.tint = np.concatenate([np.stack([np.ones(len(d)), .93-.22*step(d, .02, .085), .62-.34*step(d, .015, .080)], 1), st.soften(lamp*1., 2)[:, None]], 1).astype(np.float32)
picture(b, .55, .30); F.proof(); F.proof(pose='P')
far(F.finish(size=1024, lods=(9000, 3400, 1100), out=f'{figure._P.OUT}/acolyte.pkl', meta=dict(weapon='staff', solid=1, grip=gp.tolist(), tip=(gp+[0, 0, .50]).tolist())))
