"""How somebody comes to lie after a fall. All who walk on two legs fall with one and the same motion, made for a thin body: a stone giant would end half in the ground, and with him everybody's hands and staffs. This looks at the finished figure in the last picture of the motion and finds how much higher the hips must end, and by how little each joint must turn, so that trunk, head, arms, legs and weapon rest on the ground.
rest(o, clip, ph) gives dict(up=how much higher the hips end, turn={bone: turn in front of its own one, as an axis times an angle}). pack.py puts it into the figure's meta, js/actors.js lays it over the motion while somebody falls, tests/fallen.mjs checks what comes out"""
import numpy as np
v3 = lambda *a: np.array(a, float)
def spin(v):
    """a turn (axis times angle) as a matrix"""
    a = float(np.linalg.norm(v)); K = np.zeros((3, 3))
    if a < 1e-9: return np.eye(3)
    x, y, z = np.asarray(v, float)/a; K[:] = [[0, -z, y], [z, 0, -x], [-y, x, 0]]; return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def mat(q): x, y, z, w = np.asarray(q, float)/np.linalg.norm(q); return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
class Body:
    def __init__(s, o, clip, ph):
        s.o, (s.L, s.h), s.ph = o, clip, ph; s.J = np.asarray(o['J'], float); s.par = [int(x) for x in o['par']]; s.V = np.asarray(o['V'], float); s.bi = np.asarray(o['bi'], int); s.bw = np.asarray(o['bw'], float); s.bw = s.bw/s.bw.sum(1, keepdims=True); s.names = list(o['names']); n = len(s.par)
        loose = {s.names.index(b) for q in o['chains'] for b in q['bones']}; s.weapons = [i for i in range(22, n) if s.names[i].startswith('weapon')]; s.kin = [i for i in range(n)]          # which of the 22 bones everybody has a point hangs on in the end; -1: hair and cloth, which find the ground themselves
        for i in range(22, n): s.kin[i] = -1 if i in loose or s.kin[s.par[i]] < 0 else i if i in s.weapons else s.kin[s.par[i]]
        use = np.zeros(len(s.V), bool); use[np.unique(np.concatenate([np.asarray(l).ravel() for l in o['lods'][:1]]))] = True; s.of = np.where(use, np.array(s.kin)[s.bi[np.arange(len(s.V)), s.bw.argmax(1)]], -1); s.up, s.turn = 0., {}
    def pose(s, f=-1, k=1.):
        """place and turn of every bone in picture f, with the share k of the correction"""
        n = len(s.par); p, R = np.zeros((n, 3)), np.zeros((n, 3, 3))
        for i in range(n):
            q = mat(s.L[f][i]) if i < 22 else np.eye(3); q = spin(np.asarray(s.turn[i])*k)@q if i in s.turn else q; j = s.par[i]
            if j < 0: p[i], R[i] = s.J[i]+np.asarray(s.h[f])*s.ph+v3(0, s.up*k, 0), q
            else: p[i], R[i] = p[j]+R[j]@(s.J[i]-s.J[j]), R[j]@q
        return p, R
    def low(s, bones, share, f=-1, k=1.):
        """how high the skin of these bones lies above the ground: the lowest `share` of it is left out, since soft things give way"""
        m = s.pts(bones); return np.quantile(s.high(m, *s.pose(f, k)), share) if len(m) else None
    def pts(s, bones): return np.nonzero(np.isin(s.of, bones))[0]
    def high(s, m, p, R): b = s.bi[m]; d = s.V[m][:, None]-s.J[b]; return ((p[b][..., 1]+np.einsum('nkj,nkj->nk', R[b][:, :, 1], d))*s.bw[m]).sum(1)
    def settle(s, joint, bones, end, share, most, slack=(-.004, .010)):
        """turns `joint` by the smallest angle that lays the skin of `bones` on the ground, about the level axis across the line from the joint to `end`"""
        m = s.pts(bones); p, R = s.pose(); d = (p[end] if np.isscalar(end) else R[end[0]]@np.asarray(end[1], float)+p[end[0]])-p[joint]; ax = np.cross(d, v3(0, 1, 0))
        if not len(m) or np.linalg.norm(ax) < 1e-4: return 0., None
        ax = R[s.par[joint]].T@(ax/np.linalg.norm(ax)); was = np.asarray(s.turn.get(joint, v3(0, 0, 0)), float); best = None
        def at(a): s.turn[joint] = mend(spin(ax*a)@spin(was)); return np.quantile(s.high(m, *s.pose()), share)
        tries = [(a, at(np.radians(a))) for a in sorted(np.arange(-most, most+.5, 1.), key=abs)]; best = next((a for a, y in tries if slack[0] <= y <= slack[1]), None); best = min(tries, key=lambda t: abs(t[1]))[0] if best is None else best
        fine = [(a, at(np.radians(a))) for a in np.arange(best-1, best+1.01, .1)]; a = min(fine, key=lambda t: (abs(np.clip(t[1], *slack)-t[1]) > 1e-9, abs(t[0]) if slack[0] <= t[1] <= slack[1] else abs(t[1])))[0]; y = at(np.radians(a))
        if abs(a) < .15: s.turn[joint] = was; y = at(0.)
        return a, y
def mend(M):
    """a matrix back to axis times angle"""
    a = np.arccos(np.clip((np.trace(M)-1)/2, -1, 1)); w = v3(M[2, 1]-M[1, 2], M[0, 2]-M[2, 0], M[1, 0]-M[0, 1]); return w*0 if a < 1e-7 else w/(2*np.sin(a))*a
TRUNK, HEAD, ARM, LEG = [0, 1, 2, 3, 6, 10], [4, 5], ((7, 8, 9), (11, 12, 13)), ((14, 15, 16, 17), (18, 19, 20, 21))
def rest(o, clip, ph, talk=None):
    s = Body(o, clip, ph); before = {n: s.low(b, .0) for n, b in parts(s)}; s.up = -float(s.low(TRUNK, .03)); told = {}
    told['neck'] = s.settle(4, HEAD, 5, .03, 25)
    for sd, (t, c, f, b) in zip('LR', LEG): told['thigh'+sd] = s.settle(t, [c, f, b], f, .01, 30)
    for sd, (u, l, h) in zip('LR', ARM): told['arm'+sd] = s.settle(u, [u, l], l, .02, 45); told['fore'+sd] = s.settle(l, [h], h, .01, 60)
    for w in s.weapons:
        j = s.par[w]; m = s.pts([w]); c = s.V[m]-s.J[w]; far = c[np.linalg.norm(c, axis=1).argmax()]          # the end that sticks out furthest decides which way the wrist turns
        if np.linalg.norm(far) < .03: continue          # only the hidden stand-in of somebody who throws with empty hands
        told[s.names[w]] = s.settle(j if j < 22 else s.par[j], [w], (w, far), .01, 75)
    s.turn = {k: v for k, v in s.turn.items() if np.linalg.norm(v) > .002}
    if talk: talk(s, before, told)
    return dict(up=round(s.up, 4), turn={int(k): np.round(v, 4).tolist() for k, v in s.turn.items()})
def parts(s): return [('trunk', TRUNK), ('head', HEAD), ('armL', [7, 8]), ('handL', [9]), ('armR', [11, 12]), ('handR', [13]), ('legL', LEG[0]), ('legR', LEG[1])]+[(s.names[w], [w]) for w in s.weapons]
if __name__ == '__main__':
    import sys, pickle, os, paths as _P
    CL, META, J0 = pickle.load(open(_P.OUT+'/clips.pkl', 'rb')); D = os.environ.get('FROM', _P.OUT)
    def talk(s, before, told): print(n.ljust(9), 'up', round(s.up*100, 1), ' '.join(f'{k} {a:+.0f}' for k, (a, y) in told.items() if abs(a) > .1)); print('   cm before', {k: round(v*100, 1) for k, v in before.items() if v is not None}); print('   cm after ', {k: round(s.low(b, .0)*100, 1) for k, b in parts(s) if before[k] is not None})
    for n in sys.argv[1:]:
        o = pickle.load(open(f'{D}/{n}.pkl', 'rb'))
        if o.get('clips'): print(n, 'has motions of its own'); continue
        rest(o, CL['death'], round(float(o['J'][0][1]/J0[0][1]), 4), talk)
