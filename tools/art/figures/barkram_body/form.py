"""from the generated body (S) to his new T-pose (T): longer trunk, longer arms, larger hands, narrower hips. And who follows which bone"""
import numpy as np
from rig2 import *
from scipy import sparse
step = lambda v, a, b: (lambda t: t*t*(3-2*t))(np.clip((np.asarray(v, float)-a)/(b-a), 0, 1))
UP, ARM, NAR = .70, 1.25, .66          # the trunk is so much longer, the arms so many times as long, the hips so many times as wide
J0 = joints(dict(pelvis=(0, 1.00, -.12), spine_01=(0, 1.26, -.14), spine_02=(0, 1.54, -.16), spine_03=(0, 1.84, -.18), neck_01=(0, 2.02, .16), Head=(0, 1.96, .50), clavicle=(.34, 2.00, -.12), upperarm=(1.02, 1.92, -.10), lowerarm=(1.68, 1.91, -.10), hand=(2.32, 1.90, -.06), thigh=(.58, .98, -.10), calf=(.63, .60, .00), foot=(.64, .27, -.06), ball=(.64, .08, .20)))
def newjoints():
    j = J0.copy(); j[1, 1] += UP*.28; j[2, 1] += UP*.64; j[3:14, 1] += UP; j[14:22, 0] *= NAR
    for u, l, h, s in ((7, 8, 9, 1), (11, 12, 13, -1)): a = abs(j[u, 0]); j[l, 0] = s*(a+(abs(J0[l, 0])-a)*ARM); j[h, 0] = s*(a+(abs(J0[h, 0])-a)*ARM)
    return j
J = newjoints(); use(J)
SHX, WRX = 1.02, 1.97          # shoulder and wrist of the generated body, from the middle
def isarm(S): return step(np.abs(S[:, 0]), .95, 1.35)*step(S[:, 1], .98, 1.10)*step(S[:, 1], 2.46, 2.34)
def ishand(S): return step(np.abs(S[:, 0]), 1.88, 2.06)*(S[:, 1] < 2.3)*(S[:, 1] > 1.2)
def level(S): W = S.copy(); W[:, 1] += .17*isarm(S); return W          # his arms lie a little lower than the joints
def wish(P):
    """soft hand-overs a hand wide or more. P: the generated body with its arms lifted and stretched to the old length"""
    I = IDX; x, y, z = np.asarray(P, float).T; ax = np.abs(x); o = step(ax, 1.12, 1.50); W = np.zeros((len(x), NB)); a = step(ax, .74, 1.36)*step(y, 1.27-.60*o, 1.51-.60*o)*(1-step(y, 2.20, 2.80)*step(ax, 1.55, 1.05)); a = np.where((y > 2.42) & (z > .30), 0, a); c = a*(1-step(ax, 1.00, 1.60))*.55; f = step(ax, 1.42, 1.98); h = step(ax, 2.18, 2.40)
    for sd, side in (('l', x > 0), ('r', x <= 0)): W[:, I['clavicle_'+sd]] = c*side; W[:, I['upperarm_'+sd]] = (a-c)*(1-f)*side; W[:, I['lowerarm_'+sd]] = (a-c)*f*(1-h)*side; W[:, I['hand_'+sd]] = (a-c)*f*h*side
    w = 1-a; l = step(x, -.16, .16); bk = step(z, -.15, -.75); leg = w*step(y, 1.16+.50*bk, .68-.10*bk)*step(ax, -.05, .42); k = step(y, .80, .40); ft = step(y, .34, .24)
    for sd, side in (('l', l), ('r', 1-l)): W[:, I['thigh_'+sd]] = leg*side*(1-k); W[:, I['calf_'+sd]] = leg*side*k*(1-ft); W[:, I['foot_'+sd]] = leg*side*k*ft
    w = w-leg; g = z-.40-.18*step(y, 2.3, 2.9); s = step(g, -.12, .24)*step(y, .90, 1.24)*np.where(y > 2.42, 1, step(ax, .98, .58)); n = np.maximum(step(g, -.44, .02)*step(y, 1.05, 1.45)*step(ax, 1.08, .60)-s, 0); W[:, I['Head']] = w*s; W[:, I['neck_01']] = w*n; w = w*(1-s-n)
    for b, at in (('pelvis', 1.14), ('spine_01', 1.44), ('spine_02', 1.74)): g = step(y+.10*z, at-.16, at+.16); W[:, I[b]] += w*(1-g); w = w*g
    W[:, I['spine_03']] += w; return W/np.maximum(W.sum(1, keepdims=True), 1e-6)
def near(F, n):
    E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); A = sparse.coo_matrix((np.ones(len(E)*2, np.float32), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), shape=(n, n)).tocsr(); A.data[:] = 1; d = 1/np.maximum(np.asarray(A.sum(1)).ravel(), 1); return sparse.diags(d.astype(np.float32))@A
def even(X, A, rounds):
    X = X.astype(np.float32)
    for _ in range(rounds): X = .5*X+.5*(A@X)
    return X
def stretch(S, W, HAND, HS=1.45):
    """S to T. W: weights, HAND: 1 where it belongs to the hand"""
    L = level(S); arm = W[:, 6:14].sum(1); T = L.copy(); far = np.clip(np.abs(L[:, 0])-SHX, 0, WRX-SHX); T[:, 0] += np.sign(L[:, 0])*far*(1.30*ARM/(WRX-SHX)-1)*step(arm, .1, .6)
    for s, h in ((1, 9), (-1, 13)):
        m = (HAND > 0) & (S[:, 0]*s > 0); src = np.array([s*WRX, 1.73+.17, -.03]); q = J[h]-[0, UP, 0]+(L[m]-src)*HS; T[m] = T[m]*(1-HAND[m, None])+q*HAND[m, None]
    leg = W[:, 14:22].sum(1); body = W[:, 0:4].sum(1); y = L[:, 1]; k = step(y, .75, 1.95)          # what is above the hips moves up, evenly over the length of the trunk
    lift = UP*np.where(leg > .5, 0, 1); T[:, 1] += UP*(k*(1-leg)); T[:, 0] *= 1-(1-NAR)*(1-step(y, .8, 1.9))*np.clip(leg+body, 0, 1); return T
# ---------------------------------------------------------------- the generated body itself: who follows which bone, and where his horns run
def headish(P):
    """1 on face, ears, sawn disc and horns, falling to 0 a forearm's length away from them"""
    q = np.asarray(P, float); ax = np.abs(q[:, 0]); r = np.sqrt((ax/.60)**2+((q[:, 1]-1.52)/.66)**2+((q[:, 2]-1.02)/.52)**2); a = (r-1)*.52; b = np.hypot(np.hypot(ax, q[:, 1]-2.27)-.42, 0*ax); b = np.where(np.hypot(ax, q[:, 1]-2.27) < .42, 0, b)+np.maximum(.86-q[:, 2], 0)*.9; e = np.sqrt((np.maximum(ax-.62, 0)/.42)**2+((q[:, 1]-1.68)/.24)**2+((q[:, 2]-.92)/.26)**2); e = (e-1)*.25; d = np.minimum(np.minimum(a, b-.12), e); return step(d, .34, .02)
def horned(S, green): return (np.abs(S[:, 0]) > .52) & (S[:, 1] > 2.38) & (green < .5) & (S[:, 1]-2.45 > (np.abs(S[:, 0]) < 1.45)*(-.35+.0*S[:, 0])) & (S[:, 2] > -.12) & (S[:, 1] > 2.40)
def wear(S, green, horn, A):
    """weights of the generated body, smoothed along its surface"""
    H = ishand(S); L = level(S); far = np.clip(np.abs(L[:, 0])-SHX, 0, WRX-SHX); W0 = L.copy(); W0[:, 0] += np.sign(L[:, 0])*far*(1.30/(WRX-SHX)-1)*isarm(S); W = wish(W0); h = headish(S); W[:, IDX['Head']] = 0; n = W[:, IDX['neck_01']].copy(); W[:, IDX['neck_01']] = 0; s = W.sum(1, keepdims=True); lone = s[:, 0] < 1e-3; W[lone, IDX['spine_03']] = 1; W /= W.sum(1, keepdims=True); k = np.clip(n, 0, .5)*(1-h); W *= (1-h-k)[:, None]; W[:, IDX['neck_01']] += k+.35*h*(1-h); W[:, IDX['Head']] += h*(1-.35*(1-h)); W[horn] = 0; W[horn, IDX['Head']] = 1; W[H > .5] = 0; W[(H > .5) & (S[:, 0] > 0), 9] = 1; W[(H > .5) & (S[:, 0] < 0), 13] = 1
    hold = horn | (H > .98) | (h > .995); keep = W[hold].copy(); W = W.astype(np.float32)
    for _ in range(12): W = even(W, A, 8); W[hold] = keep
    W = W.astype(float); return W/W.sum(1, keepdims=True), H
