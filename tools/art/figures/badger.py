"""The sun's foot soldier: a small stout badger knight in a blue tunic, with steel plates, a helmet with a feather, a broad short sword and a shield with a sun on it. Takes the place of `footman`"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import figure
from squad import *
from far import far
F = Figure('badger', 1.45, 'm'); F.handy = .35; b = F.body('body.glb', skull=.905, tris=6300); b.views(F.lib); b.thin = True
# ==== a stout little body: his joints are set by hand
F.fit(pelvis=(0, .600, .010), spine_01=(0, .700, .015), spine_02=(0, .820, .020), spine_03=(0, .950, .010), neck_01=(0, 1.095, .000), Head=(0, 1.165, .010), clavicle=(.055, 1.085, -.010), upperarm=(.232, 1.066, -.024), lowerarm=(.475, 1.058, -.028), hand=(.694, 1.054, -.030), thigh=(.128, .575, .008), calf=(.176, .352, .012), foot=(.224, .098, -.004), ball=(.248, .020, .130))
if os.environ.get('STOP') == 'fit': F.proof(); sys.exit()
F.fist('l', curl=(66, 86, 50))
x, y, z = b.S.T; ax = np.abs(x); h, sa, v = b.hsv(); fur = np.median(b.col[(x < -.74) & (v < .30)], 0)
# what nobody can see goes: his legs under the tunic, and the paw that a closed fist replaces
in_ = (y > .515) & (y < .610) & (ax < .28) & ~((h > .54) & (h < .72) & (sa > .42) & (v > .16)) & (v < .40) & (np.hypot(x*.82, z+.02) < .205); gone = unseen(b, (y > .41) & (y < .625) & (ax < .31)) | in_ | (x < -.648) & ~((h > .07) & (h < .18) & (sa > .48) & (v > .30) & (x > -.670)); say('unseen', int(gone.sum()), 'fur', fur.round(3)); b.drop(gone)
x, y, z = b.S.T; h, sa, v = b.hsv(); spot = (y > .335) & (y < .385) & (z > .105) & (np.abs(x) > .11); warm = (h > .075) & (h < .70) & (sa > .50); sever(b, spot & warm, spot & ~warm)          # one knee plate touches the hem
# ==== which piece is which
x, y, z = b.S.T; ax = np.abs(x); h, sa, v = b.hsv(); blue = (h > .54) & (h < .72) & (sa > .42); gold = (h > .07) & (h < .18) & (sa > .48) & (v > .40); steel = (sa < .34) & (v > .20)
F.pose(); X, Y, Z = b.P.T
plate = b.grow(steel & (ax > .24) & (ax < .36) & (y > 1.11) & (y < 1.18), (sa < .36) & (ax > .162) & (ax < .455) & (y > .925) & (y < 1.245)); plate = (b.soften(plate, 10) > .42) | (ax > .162) & (ax < .42) & (y > 1.165) & (y < 1.245) & (np.abs(z+.03) < .16) & ~(y > 1.20-.10*(z > .02))          # with its rivets
_, lab = connected_components(b.links(), directed=False); top = np.zeros(lab.max()+1); np.maximum.at(top, lab, y); legs = (top[lab] < .60) & (y < .60); belt = (y > .648) & (y < .742) & (ax < .30); skirt = ~legs & (y < .665); say('pieces', len(top), 'legs', int(legs.sum()), 'highest leg', round(float(y[legs].max()), 3), 'lowest cloth', round(float(y[skirt].min()), 3)); neck = 1.128+.10*step(z, .10, -.10); fence = .160+.30*step(y, 1.175, 1.235); plate &= ax > np.minimum(fence, .165); say('plate', int(plate.sum()), 'belt', int(belt.sum()), 'skirt', int(skirt.sum()))
# ==== who follows which bone
QU = lambda n: max(20, n//8) if figure.QUICK else n
hd = b.soften(step(y-neck, -.022, .026)*(ax < fence)*(1-plate*1.), 4); q = b.W[:, IDX['Head']]+b.W[:, IDX['neck_01']]; b.W[:, IDX['spine_03']] += q; b.W[:, [IDX['Head'], IDX['neck_01']]] = 0; follow(b, hd, of('Head')); ease(b, np.clip(b.soften(((hd > .04) & (hd < .96))*1., 30)*3, 0, 1), QU(260))          # his head sits right on the collar
pit = np.exp(-((ax-.285)**2+(y-.925)**2)/(2*.075**2)); ease(b, np.clip(pit*1.5, 0, 1), QU(700))
k = step(ax, .165, .300)[:, None]; follow(b, b.soften(plate, 3), .74*k*both(x, 'upperarm')+(.26+.24*(1-k))*both(x, 'clavicle')+.50*(1-k)*of('spine_03')); follow(b, step(ax, .500, .525)*step(ax, .730, .715), both(x, 'lowerarm')); follow(b, b.soften(belt, 3), of('pelvis'))
q = (.30*step(ax, .425, .455)*step(ax, .512, .490)*(1-b.soften(plate, 4)))[:, None]; b.P -= q*(b.P-np.stack([X, np.full(len(X), F.D['lowerarm_l'][1]), np.full(len(X), F.D['lowerarm_l'][2])], 1))          # slimmer at the elbow: a short thick arm would tear when it bends
boot = step(y, .405, .365)*step(y, .085, .115)*legs; follow(b, b.soften(boot, 2), both(x, 'calf')); ease(b, b.soften(legs*step(y, .368, .385), 6)*step(y, .366, .385), QU(300))          # the greaves are one hard piece up to the knee
for sg, nm in ((1, 'l'), (-1, 'r')): q = (.27*step(y, .372, .398)*legs*(x*sg > 0))[:, None]; b.P -= q*(b.P-np.stack([np.full(len(X), F.D['thigh_'+nm][0]), Y, np.full(len(X), -.02)], 1))          # and what the tunic hides above it is slim
t = b.soften(skirt, 3); s_ = step(x, -.10, .10)[:, None]; k = ((.50+.42*step(z, -.10, .08))*step(y, .655, .47))[:, None]; follow(b, t, of('pelvis')*(1-k)+k*(s_*of('thigh_l')+(1-s_)*of('thigh_r')))          # the tunic goes along with his thighs
plume = b.grow(blue & (y > 1.50), (y > 1.462) & (ax < .13)); r = F.chain('plume', [(0, 1.468, .040), (0, 1.600, .010)], 'Head', stiff=.60, drag=.05, grav=.15, rad=.01, kind=3); F.hang(b, step(Y, 1.462, 1.52)*b.soften(plume, 2), [r], root=.2)
# ==== sword and shield
gp = F.D['hand_r']+v3(-.118, -.006, .004); F.bone('weapon', 'hand_r', gp); paw(F, 'r', gp, color=fur, back=.190, wrist=.060); M, lo, hi, _ = upright('weapons/w_badger_sword.glb'); L = .76/(hi[2]-lo[2]); sw = F.add('sword', 'weapons/w_badger_sword.glb', 620, texel=1.15, bone='weapon', scale=L, turn_=M, at=gp); q = sw.P-gp; q -= (q.max(0)+q.min(0))/2; q[:, 2] -= q[:, 2].min(); sw.thin = True; sw.views(f'{GEN}/weapons', names=('front',), prefix='w_badger_sword_')
say('sword', [(round(a, 2), round(float(np.ptp(q[np.abs(q[:, 2]-a) < .008][:, 0])), 3)) for a in np.arange(.02, .34, .02)])
HILT = (.068, .208); mid = sum(HILT)/2; k = step(q[:, 2], HILT[0]-.008, HILT[0]+.010)*step(q[:, 2], HILT[1]+.008, HILT[1]-.010); q[:, :2] *= (1-.42*k)[:, None]; g_ = 1.16; q[:, 2] = np.where(q[:, 2] < HILT[0], q[:, 2]-HILT[0]-(mid-HILT[0])*g_, np.where(q[:, 2] > HILT[1], q[:, 2]-HILT[1]+(HILT[1]-mid)*g_, (q[:, 2]-mid)*g_)); sw.P = q+gp          # a handle as long as his fist is wide
A, H_ = F.D['lowerarm_l'], F.D['hand_l']; c = A+(H_-A)*.60+v3(0, .088, -.060); F.bone('weapon2', 'lowerarm_l', c); sh = F.add('shield', 'weapons/w_badger_shield.glb', 900, texel=1.05, bone='weapon2', scale=.53, turn_=[[-1, 0, 0], [0, 0, 1], [0, 1, 0]], at=c, centre=(.5, .5, .32)); sh.thin = True; sh.views(f'{GEN}/weapons', names=('front',), prefix='w_badger_shield_')
picture(b, .40, .30); F.proof(); F.proof(pose='P')
far(F.finish(size=1024, lods=(9000, 3400, 1100), out=f'{figure._P.OUT}/footman.pkl', meta=dict(weapon='sword', solid=1, grip=gp.tolist(), tip=(gp+[0, 0, float(q[:, 2].max())]).tolist())))
