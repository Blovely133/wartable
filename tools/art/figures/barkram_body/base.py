"""what all the new steps share: the light body in its T-pose and in the stance, softer weights, the way there and back. Everything soft is made in the STANCE from now on (wool hangs down as he stands, cushions of moss are round where one sees them) and carried back into the T-pose"""
from see import *; from form2 import *; from parts import noise, hash_, unit
from scipy.spatial import cKDTree
import os
DR, PR = bones(full({}, BK)); MR = mats(DR, PR, J)          # the stance
def body():
    """the light body: T (T-pose, cleared of horns, disc, toes), S (as generated), F, W, green"""
    z = np.load('tmp/light.npz'); l = np.load('tmp/light_T.npz'); T, W, F, S = l['T'].astype(float), l['W'].astype(float), z['F'], z['V'].astype(float); W /= W.sum(1, keepdims=True); return T, W, F, S, z['green'], z
def blend(W, M): return np.einsum('nb,bij->nij', W, M)
def back_to_T(R, W, N=None, M=None):
    """from the stance into the T-pose, exactly"""
    return unskin(R, W, MR if M is None else M, N)
def normal_T(NR, W, M=None):
    """the way a point must face in the T-pose, so that the game (which turns it with the mixed bones) lets it face NR in the stance"""
    out = np.empty_like(NR, dtype=float)
    for i in range(0, len(NR), 100000): B = blend(W[i:i+100000], MR if M is None else M)[:, :, :3]; q = np.linalg.solve(B, NR[i:i+100000][..., None])[..., 0]; out[i:i+100000] = q/np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9)
    return out
VIEWS = [('front', (0, 9.4, 1.6, 30, .2, 0, 0)), ('quarter', (.7, 9.8, 1.6, 30, .2, 0, -.3)), ('left side', (1.571, 9.8, 1.6, 30, .2, 0, -.5)), ('behind34', (2.5, 9.8, 1.6, 30, .2, 0, -.5)), ('behind', (3.1416, 9.8, 1.6, 30, .2, 0, -.5)), ('right side', (-1.571, 9.8, 1.6, 30, .2, 0, -.5))]
def turn(m, out, mode='clay', boost=1.3, W=860, H=640, views=VIEWS, cols=3, **k):
    import see; ims = []
    for nm, v in views: see.KD = unit(np.array([np.sin(v[0]+.7)*.7, .55, np.cos(v[0]+.7)*.7])); ims.append(shot(m, v, W, H, mode, boost=boost, **k))
    sheet(ims, [n for n, _ in views], cols, out)
# ---------------------------------------------------------------- the pose in which everything is put together: arms out, legs apart, so that nothing grows together that does not belong together
def apart(deg=27.):
    a = lambda s, d: np.array([0, 0, np.sin(np.radians(d)/2)*s, np.cos(np.radians(d)/2)]); L = np.zeros((NB, 4)); L[:, 3] = 1; L[14], L[15], L[18], L[19] = a(1, deg), a(-1, deg), a(-1, deg), a(1, deg); D = L.copy(); P = J.copy()
    for i in range(1, NB): D[i] = qmul(D[PARI[i]], L[i]); P[i] = P[PARI[i]]+qrot(D[PARI[i]], J[i]-J[PARI[i]])
    return mats(D, P, J)
MU = apart()
