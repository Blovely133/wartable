"""the fine figure from which the picture is taken: every piece in the T-pose and in the stance, with its numbers"""
from base import *; from parts import *
KIND = dict(gen=0, lock=1, moss=2, horn=3, splint=4, disc=5, hoof=6, skin=7); SOFT, HARD = ('gen', 'lock', 'moss', 'skin'), ('horn', 'splint', 'disc', 'hoof')
def piece(n):
    """arms and legs apart, stance, triangles, extra"""
    if n == 'gen':
        c = np.load('r/clear.npz'); F = np.load('tmp/raw.npz')['F'].astype(np.int32); k = c['keep']; use = np.nonzero((k[F] > .02).any(1))[0].astype(np.int32); return skin(c['T'].astype(float), c['W'].astype(float), MU).astype(np.float32), c['R'], F[use], use          # what lies deep under moss and new wool is left out
    if n == 'lock': d = np.load('r/dress.npz'); return skin(np.load('r/wool.npz')['T'].astype(float), np.load('r/shell.npz')['W'][d['LJ']].astype(float), MU).astype(np.float32), d['LV'], d['LF'], None
    if n == 'moss': m = np.load('r/moss.npz'); return skin(m['T'].astype(float), m['W'].astype(float), MU).astype(np.float32), m['R'], m['F'], None
    if n == 'skin': w = np.load('r/wool.npz'); h = np.load('r/shell.npz'); return skin(w['ST'].astype(float), h['W'].astype(float), MU).astype(np.float32), w['SR'], h['F'], None
    H = [x for x in dense_hard() if x[0] == {'splint': 'break'}.get(n, n)]; V, F = join(*[(x[1], x[2]) for x in H]); b = np.concatenate([np.full(len(x[1]), 5 if n != 'hoof' else (16 if x[1][:, 0].mean() > 0 else 20)) for x in H]); return skin(V, np.eye(NB)[b], MU).astype(np.float32), skin(V, np.eye(NB)[b], MR).astype(np.float32), F.astype(np.int32), None if H[0][3] is None else np.concatenate([x[3] for x in H]).astype(np.float32)
def scene(names, at=0):
    """all these pieces in one. at 0: T-pose, 1: stance. Scene, points, triangles, where every piece's points and triangles begin"""
    V, F = [], []; o = t = 0; po, to = [0], [0]
    for n in names: q = piece(n); V.append(q[at].astype(np.float32)); F.append(q[2]+o); o += len(q[at]); t += len(q[2]); po.append(o); to.append(t)
    V, F = np.concatenate(V), np.concatenate(F); s = rs.EmbreeScene(); TriangleMesh(s, V[F]); return s, V, F, np.array(po), np.array(to)
