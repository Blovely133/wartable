"""bones and poses in my folder: the solver of tools/art/anims.py and a file of motions, without touching anything there"""
import sys, os, pickle, numpy as np; H = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); sys.dont_write_bytecode = True; os.environ['WARTABLE_ART'] = H+'/art'; os.environ['WARTABLE_TMP'] = H+'/art/tmp'; A = os.environ['BK_ART']; sys.path.insert(0, A)
_s = open(A+'/anims.py', encoding='utf8').read(); _c = lambda a, b: _s[_s.index(a):_s.index(b, _s.index(a)+5)]
G = {'__name__': 'x', '__file__': A+'/anims.py'}; JH = np.asarray(pickle.load(open(H+'/art/out/clips.pkl', 'rb'))[2], float)
G['J'] = JH; exec(compile(_s[:_s.index("FPS = 30")]+"FPS = 30\nLIB = {}\nI_ = IDX\n"+_c("def frame3(", "def cut(")+"CL = {}; META = {}\n"+_c("def add(name", "\n")+"\nimport paths as _P\n"+_c("JH, PH = J, 1.", "# Old Fenmaw:")+_c("def ring(p", "# Mossback:")+_c("def even(", "unroll('tr_atkA'"), 'anims_part', 'exec'), G)
NB, PARI, BONES, IDX, qmul, qrot, qinv, eul = (G[k] for k in ('NB', 'PARI', 'BONES', 'IDX', 'qmul', 'qrot', 'qinv', 'eul')); SIDED = ('clavicle', 'upperarm', 'lowerarm', 'hand', 'thigh', 'calf', 'foot', 'ball')
def joints(j):
    J = np.zeros((NB, 3))
    for k, p in j.items():
        if k in SIDED: J[IDX[k+'_l']] = p; J[IDX[k+'_r']] = (-p[0], p[1], p[2])
        else: J[IDX[k]] = p
    return J
def use(J): G['J'] = np.asarray(J, float); G['OWN'] = True; G['PH'] = J[0][1]/JH[0][1]
def full(d, b): v = lambda x: {k: np.atleast_1d(np.array(q, float)) for k, q in x.items() if k != 'hold'}; return {**v(G['STAND']), **v(b), **v(d)}
def bones(p, solve=None):
    """turn and place of every bone in this pose"""
    J = G['J']; L, o = (solve or G['solve'])(p); D = L.copy(); P = J.copy(); P[0] = J[0]+o
    for i in range(1, NB): D[i] = qmul(D[PARI[i]], L[i]); P[i] = P[PARI[i]]+qrot(D[PARI[i]], J[i]-J[PARI[i]])
    return D, P
def mats(D, P, J):
    """3x4 matrices of the bones, T-pose to pose"""
    x, y, z, w = D.T; R = np.stack([np.stack([1-2*(y*y+z*z), 2*(x*y-w*z), 2*(x*z+w*y)], -1), np.stack([2*(x*y+w*z), 1-2*(x*x+z*z), 2*(y*z-w*x)], -1), np.stack([2*(x*z-w*y), 2*(y*z+w*x), 1-2*(x*x+y*y)], -1)], 1); return np.concatenate([R, (P-np.einsum('bij,bj->bi', R, J))[..., None]], 2)
def skin(V, W, M):
    """points of the T-pose in the pose M (bones, 3, 4)"""
    out = np.empty_like(V, dtype=float)
    for i in range(0, len(V), 100000): B = np.einsum('nb,bij->nij', W[i:i+100000], M); v = V[i:i+100000]; out[i:i+100000] = np.einsum('nij,nj->ni', B[:, :, :3], v)+B[:, :, 3]
    return out
def unskin(V, W, M, N=None):
    """and back: from the pose into the T-pose. Also how much the skin shrinks there (determinant)"""
    out = np.empty_like(V, dtype=float); det = np.empty(len(V)); n = None if N is None else np.empty_like(V, dtype=float)
    for i in range(0, len(V), 100000):
        B = np.einsum('nb,bij->nij', W[i:i+100000], M); R = B[:, :, :3]; det[i:i+100000] = np.linalg.det(R); out[i:i+100000] = np.linalg.solve(R, (V[i:i+100000]-B[:, :, 3])[..., None])[..., 0]
        if N is not None: q = np.einsum('nji,nj->ni', R, N[i:i+100000]); n[i:i+100000] = q/np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9)
    return (out, det) if N is None else (out, det, n)
