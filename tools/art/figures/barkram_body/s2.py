from see import *; from form2 import *; import see, sys, time; t0 = time.time(); z = np.load('tmp/light.npz'); S, F, i = z['V'].astype(float), z['F'], z['i']; g = np.load('tmp/gen.npz'); W = g['W'][i].astype(float); W /= W.sum(1, keepdims=True); horn = g['horn'][i]; H_ = ishand(S); T = shapeT(S, W, H_, horn); N0 = z['col']
vc = lin(np.clip(z['col'], 0, 1)); P_ = dict(rest=BK, warn=WR, roar=RR, sweep=SW)
def pose(p): D, P = bones(full({}, p)); return skin(T, W, mats(D, P, J))
np.savez('tmp/light_T.npz', T=T.astype(np.float32), W=W.astype(np.float32)); ims, nm = [], []
for n in (sys.argv[1:] or ['rest']):
    R = pose(P_[n]); m = Mesh(R, F, vc=vc); hd = W[:, 5] > .9; mu = hd & (S[:, 1] < 1.35) & (S[:, 2] > 1.05); print(n, 'box', R.min(0).round(2), R.max(0).round(2), 'length', np.ptp(R[:, 2]).round(2), 'chin', R[mu][:, 1].min().round(2), 'lowest of the trunk', R[(W[:, :4].sum(1) > .8)][:, 1].min().round(2))
    for k, v in (('front', (0, 9.4, 1.6, 30, .2, 0, 0)), ('quarter', (.7, 9.8, 1.6, 30, .2, 0, -.3)), ('left side', (1.571, 9.8, 1.6, 30, .2, 0, -.5)), ('behind', (2.7, 9.8, 1.6, 30, .2, 0, -.5))): see.KD = unit(np.array([np.sin(v[0]+.7)*.7, .55, np.cos(v[0]+.7)*.7])); ims.append(shot(m, v, 640, 480, 'light', boost=1.5)); nm.append(n+' '+k)
sheet(ims, nm, 4, 'look/s2.jpg'); print(round(time.time()-t0, 1))
