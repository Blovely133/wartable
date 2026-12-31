"""the smooth shell of the body in the stance. Writes r/shell.npz"""
from base import *; import time; t0 = time.time(); T, W, F, S, gr, z = body(); A = near(F, len(T)); green = even(gr[:, None], A, 3)[:, 0]; gen = np.load('tmp/gen.npz'); horny = gen['horn'][z['i']].astype(np.float32); hornw = np.clip(even(horny[:, None], A, 3)[:, 0]*4, 0, 1)
from clearing import clear; T = clear(T, W, S, hornw)
# softer hand-overs at thigh, armpit and belly; head, horns, hands and hooves stay stiff
hold = np.clip(W[:, 5]*1.0, 0, 1)**4; hold = np.maximum(hold, step(W[:, [9, 13]].sum(1), .6, .95)); hold = np.maximum(hold, step(T[:, 1], .42, .30)*step(W[:, 14:22].sum(1), .3, .6)); W2 = W.astype(np.float32)
for r in range(14): W2 = even(W2, A, 6)*(1-hold[:, None]).astype(np.float32)+W.astype(np.float32)*hold[:, None].astype(np.float32)
W2 = W2.astype(float); W2 /= W2.sum(1, keepdims=True); M = MR; R0 = skin(T, W, M); R = skin(T, W2, M)
print('box before', R0.min(0).round(2), R0.max(0).round(2), 'after', R.min(0).round(2), R.max(0).round(2), round(time.time()-t0, 1))
np.savez('r/light.npz', T=T.astype(np.float32), W=W2.astype(np.float32), F=F, R=R.astype(np.float32), green=green.astype(np.float32), hornw=hornw.astype(np.float32), hold=hold.astype(np.float32), S=S.astype(np.float32))
turn(Mesh(R, F, vc=lin(np.clip(z['col'], 0, 1))), 'look/r1.jpg', 'light', 1.7); print(round(time.time()-t0, 1))
