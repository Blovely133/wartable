"""weights, T-pose and stance of the generated body: tmp/gen.npz"""
from see import *; from form import *; import see, time; t0 = time.time(); z = np.load('tmp/raw.npz'); S, F = z['V'].astype(float), z['F']; m = np.load('tmp/masks.npz'); green = m['green']; A = near(F, len(S))
from scipy.sparse.csgraph import connected_components
def grow(seed, ok):
    ix = np.nonzero(ok | seed)[0]; n = len(S); k = np.full(n, -1); k[ix] = np.arange(len(ix)); f = k[F]; e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]]]); e = e[(e >= 0).all(1)]; _, lab = connected_components(sparse.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(ix),)*2), directed=False); hit = np.unique(lab[seed[ix]]); out = np.zeros(n, bool); out[ix[np.isin(lab, hit)]] = True; return out
ax = np.abs(S[:, 0]); g2 = even(green[:, None], A, 4)[:, 0]; horn = grow(m['horn'] & (ax > 1.4), (ax > .50) & (S[:, 1] > 2.40) & (g2 < .25) & (S[:, 2] > -.15)); print('horn points', horn.sum(), round(time.time()-t0, 1))
W, H_ = wear(S, green, horn, A); print('weights', round(time.time()-t0, 1)); T = stretch(S, W, H_); T[horn] = S[horn]+[0, UP, 0]
BK = dict(hip=(0, -.22, -1.24), hr=(0, 48, 0), sp=(0, 2, 0), nk=(0, -48, 0), rh=(-1.42, .42, .42), rg=(.90, .10, .30), rw=(-.12, -.62, .78), rp=(-1, .5, -.5), rc=(0, 0), lh=(1.42, .42, .56), lg=(-.90, .10, .30), lw=(.12, -.62, .78), lp=(1, .5, -.5), lc=(0, 0), rf=(-.58, .25, -1.74), rfr=(-16, 0), lf=(.54, .25, -1.42), lfr=(16, 0), rk=(-.35, 0, 1), lk=(.35, 0, 1))
D, P = bones(full({}, BK)); M = mats(D, P, J); R = skin(T, W, M); np.savez('tmp/gen.npz', T=T.astype(np.float32), R=R.astype(np.float32), W=W.astype(np.float16), horn=horn, M=M, P=P); print('posed', round(time.time()-t0, 1), 'box', R.min(0).round(2), R.max(0).round(2), 'joints', dict(zip(BONES, P.round(2).tolist())))
hd = W[:, 5] > .9; print('head in the stance: chin', R[hd & (S[:, 1] < 1.3)][:, 1].min().round(3), 'nose', R[hd & (S[:, 1] < 1.5)][:, 2].max().round(2))
pic = np.load('tmp/raw_pic.npy', mmap_mode='r'); mm = Mesh(R, F, C=z['C'], pic=pic); L_ = [('front', (0, 9.2, 1.6, 30, .2, 0, 0)), ('quarter', (.7, 9.6, 1.6, 30, .2, 0, -.3)), ('his left side', (1.571, 9.6, 1.6, 30, .2, 0, -.5)), ('back34', (2.5, 9.6, 1.6, 30, .2, 0, -.5)), ('back', (3.1416, 9.6, 1.6, 30, .2, 0, -.5)), ('above', (.6, 8, 1.6, 34, 6, 0, -.4))]; ims = []
for n, v in L_: see.KD = unit(np.array([np.sin(v[0]+.7)*.7, .55, np.cos(v[0]+.7)*.7])); ims.append(shot(mm, v, 860, 640, 'clay', boost=1.3))
sheet(ims, [n for n, _ in L_], 3, 'look/pose2.jpg'); print(round(time.time()-t0, 1))
