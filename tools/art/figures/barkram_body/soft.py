"""softer hand-overs from bone to bone on the finished triangles: the stance stays exactly as it is, only what follows which bone changes, and the T-pose (which is only a store) with it. Head, horns, hands and hooves stay stiff.   soften(R, W, F, part, rounds) -> weights of at most four bones, points in the T-pose"""
from base import *; from scipy import sparse
def four(W):
    k = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, k, 1); w[w < .02] = 0; w /= w.sum(1, keepdims=True); O = np.zeros_like(W); np.put_along_axis(O, k, w, 1); return O
def soften(R, W, F, part, rounds=16, legs=2.5):
    same = np.unique(np.round(R, 4), axis=0, return_inverse=True)[1].ravel(); n = same.max()+1; c = np.bincount(same).astype(float); G = np.stack([np.bincount(same, W[:, b], n) for b in range(W.shape[1])], 1)/c[:, None]; P = np.stack([np.bincount(same, R[:, k], n) for k in range(3)], 1)/c[:, None]; f = same[F]; e = np.concatenate([f[:, [i, (i+1) % 3]] for i in range(3)]); e = np.concatenate([e, e[:, ::-1]]); e = np.unique(e[e[:, 0] != e[:, 1]], axis=0); l = np.linalg.norm(P[e[:, 0]]-P[e[:, 1]], axis=1); w = 1/np.maximum(l, .015); A = sparse.csr_matrix((w, (e[:, 0], e[:, 1])), (n, n)); A = sparse.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(), 1e-9))@A
    stiff = np.zeros(n, bool); stiff[same[part != 0]] = True; hold = np.maximum(step(G[:, 5], .55, .9), np.maximum(step(G[:, [9, 13]].sum(1), .55, .9), step(P[:, 1], .34, .20)*step(G[:, 14:].sum(1), .5, .8))); hold[stiff] = 1; leg = step(G[:, 14:].sum(1)+.6*G[:, 0], .3, .8)
    X = G.copy(); many = int(rounds*legs)
    for r in range(many): k = np.where(r < rounds, 1., leg)*(1-hold)*.8; X = X*(1-k[:, None])+(A@X)*k[:, None]
    W2 = four(X[same]); T, det = back_to_T(R, W2); return W2, T, det
