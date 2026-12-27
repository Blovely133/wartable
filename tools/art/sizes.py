"""How big things are: brings the raw shapes of buildings and woods to the sizes of js/sizes.js just before they are packed. The raw models themselves are never changed, so packing twice changes nothing twice, and a new sculpt simply needs no rule.
packworld.py asks here in main() and in light(): the shadows on the ground belong to the shapes as you see them.
    python sizes.py            what comes out: height and width of every building and tree, before and after
A building is a heap of loose parts, triangles that share corners. Each part is asked where the middle of its box lies, and the first rule in `parts` whose `where` fits it is used. In `where` stand limits: x, y, z, ax and az (x and z without their sign), r (how far from the axis in the middle).
    drop    the part is left out
    steps   heights, old -> new, straight between the points and on beyond the last ones. With `thick` it becomes so many times as thick about its own middle
    even    the part becomes so many times as big about `about`, or about its own middle. `foot` says where its lower end stands afterwards; without `foot` it goes up and down with the building
    stack   the part stands there several times, one on top of the other: [foot, height, how many times as thick] for each. So a pillar grows and its paint is not pulled long
    none    what no rule fits follows `steps` and `wide` of the whole building
`more` puts parts of another building (`from`) on this one, in their own paint: so many times as big (`even`) about `about`, which then lies at `to`. Paint that was made for something large is fine enough on something small, the other way round it is a blur. `turn` turns the whole building where it stands, in degrees.
A tree keeps its trunk below the leaves nearly as long as it was, so that you can walk under it: from the ground to `begin` (where the lowest leaves of that kind hang, out where one can walk) it is stretched or pressed to `free` metres, and everything above that, and everything across, times `crown`. Bare trees too: moss and branches would hang in your face otherwise. Trees beyond the walls are made larger by `outside` and stand as high as ever. `beside`: within so many paces of a tower no tree is higher than so many towers."""
import paths as _P
import json, hashlib, numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
U = .7
def read(): t = open(_P.SITE+'/js/sizes.js', encoding='utf-8').read(); return json.loads(t[t.index('export default')+14:].strip().rstrip(';'))
S = read(); TABLE = {k: S['table'][k]*U for k in ('tree', 'low', 'rock', 'house', 'heart', 'lamp')}          # how much smaller things stand on the war table
def stamp(*what):
    """a short word for these parts of the list. It goes into world.json, and tests/sizes.mjs works out the same one: so it is seen when a number was changed and not packed"""
    def flat(v): return ''.join(f'{k}:{flat(v[k])},' for k in sorted(v)) if isinstance(v, dict) else '['+''.join(flat(x)+',' for x in v)+']' if isinstance(v, list) else str(v).lower() if isinstance(v, (bool, str)) else '%.6g' % v
    return hashlib.sha1(flat({k: S[k] if '.' not in k else S[k.split('.')[0]][k.split('.')[1]] for k in what}).encode()).hexdigest()[:12]
def packed(what):
    """the word that stands in the world.json of the site"""
    try: return json.load(open(_P.SITE+'/assets/fp/world.json')).get('sizes', {}).get(what, '')
    except FileNotFoundError: return ''
SHAPES = ('builds', 'trees'); LIGHT = SHAPES+tuple('table.'+k for k in TABLE)
def steps(y, P):
    """new heights, and how steeply they rise there"""
    a = np.array(P, float); k = np.diff(a[:, 1])/np.diff(a[:, 0]); i = np.clip(np.searchsorted(a[:, 0], y, 'right')-1, 0, len(k)-1); return a[i, 1]+(y-a[i, 0])*k[i], k[i]
def turned(N, x, y, z): n = N/np.stack([np.broadcast_to(x, len(N)), np.maximum(y, 1e-3), np.broadcast_to(z, len(N))], 1); return (n/np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)).astype(np.float32)
def loose(V, I):
    """which loose part every corner belongs to: corners in the same place (1 mm) are one. -1: no triangle asks for it"""
    use = np.unique(I); _, at = np.unique(np.round(V[use]/1e-3).astype(np.int64), axis=0, return_inverse=True); at = at.reshape(-1); one = np.full(len(V), -1); one[use] = at; t = one[I]; n = at.max()+1; g = coo_matrix((np.ones(len(t)*2), (np.r_[t[:, 0], t[:, 1]], np.r_[t[:, 1], t[:, 2]])), shape=(n, n)); _, lab = connected_components(g, directed=False); out = np.full(len(V), -1); out[use] = lab[at]; return out
def fits(m, w): v = dict(x=m[0], y=m[1], z=m[2], ax=abs(m[0]), az=abs(m[2]), r=float(np.hypot(m[0], m[2]))); return all(a <= v[k] <= b for k, (a, b) in w.items())
def raw(n):
    """a building as forge_out.py wrote it"""
    import pickle; return pickle.load(open(f'{_P.OUT}/{n}.pkl', 'rb'))
def turn(n): return float(np.radians(S['builds'].get(n, {}).get('turn', 0)))
def heap(o, s, V, N, n):
    """the corners s of a building in new places, with the triangles between them: something that can be added to a building. It wears the paint of building n"""
    at = np.cumsum(s)-1; tri = lambda I: np.asarray(I, np.int64).reshape(-1, 3); cut = lambda I: at[I[s[I].all(1)]]; return dict(V=V, N=N, **{k: o[k][s] for k in ('U', 'bi', 'bw', 'ao')}, I=cut(tri(o['I'])), lods=[cut(tri(l)) for l in o['lods']], of=np.full(int(s.sum()), n))
def build(n, o, say=None):
    """one building as it is packed: o is what forge_out.py wrote. Gives a new one. Where parts of others stand on it, `of` says of every corner whose paint it wears"""
    R = S['builds'].get(n)
    if not R: return o
    V = o['V'].astype(float); N = o['N'].astype(float); L = [np.asarray(l, np.int64).reshape(-1, 3) for l in o['lods']]; w = R.get('wide', 1.); y, k = steps(V[:, 1], R['steps']); Q = np.stack([V[:, 0]*w, y, V[:, 2]*w], 1); M = turned(N, w, k, w); gone = np.zeros(len(V), bool); more = []
    if R.get('parts'):
        P = loose(V, L[0]); known = P >= 0
        if not known.all():          # corners that only a simpler version asks for go with the nearest one
            from scipy.spatial import cKDTree
            P[~known] = P[known][cKDTree(V[known]).query(V[~known])[1]]
        for i in range(P.max()+1):
            s = P == i; q = known & s; lo, hi = V[q].min(0), V[q].max(0); m = (lo+hi)/2; r = next((r for r in R['parts'] if fits(m, r['where'])), None)
            if r is None: continue
            if say is not None: say[r['name']] = say.get(r['name'], 0)+1
            if r.get('drop'): gone |= s; continue
            if 'stack' in r:          # the first stays the part itself, the others are copies of it
                for j, (foot, high, thick) in enumerate(r['stack']):
                    e = high/(hi[1]-lo[1]); q = np.stack([m[0]+(V[s, 0]-m[0])*thick, foot+(V[s, 1]-lo[1])*e, m[2]+(V[s, 2]-m[2])*thick], 1); f = turned(N[s], thick, np.full(len(q), e), thick)
                    if j: more.append(heap(o, s, q, f, n))
                    else: Q[s] = q; M[s] = f
            elif 'even' in r: e = r['even']; c = np.array(r.get('about', m), float); q = (V[s]-c)*e+c; q[:, 1] += r['foot']-((lo[1]-c[1])*e+c[1]) if 'foot' in r else float(steps(c[1:2], R['steps'])[0][0])-c[1]; Q[s] = q; M[s] = N[s]
            else: t = r.get('thick', 1.); y, k = steps(V[s, 1], r['steps']); Q[s] = np.stack([m[0]+(V[s, 0]-m[0])*t, y, m[2]+(V[s, 2]-m[2])*t], 1); M[s] = turned(N[s], t, k, t)
    for r in R.get('more', []):
        b = raw(r['from']); v = b['V'].astype(float); P = loose(v, np.asarray(b['lods'][0], np.int64).reshape(-1, 3)); at = [i for i in range(P.max()+1) if fits((v[P == i].min(0)+v[P == i].max(0))/2, r['where'])]
        if not at: raise SystemExit('sizes.py: the %s of %s should stand on %s, and there is no such part in it any more (a new sculpt?). Take that line out of more in js/sizes.js' % (r['name'], r['from'], n))
        s = np.isin(P, at); more.append(heap(b, s, (v[s]-r['about'])*r['even']+r['to'], b['N'][s], r['from']))
        if say is not None: say[r['name']] = len(at)
    keep = lambda I: I[~gone[I].all(1)]; q = {**o, 'V': Q.astype(np.float32), 'N': M.astype(np.float32), 'I': keep(np.asarray(o['I'], np.int64)), 'lods': [keep(l) for l in L]}
    if more: q['of'] = np.full(len(V), n)
    for h in more: k = len(q['V']); q.update({a: np.concatenate([q[a], h[a] if a == 'of' else h[a].astype(q[a].dtype)]) for a in ('V', 'N', 'U', 'bi', 'bw', 'ao', 'of')}, I=np.concatenate([q['I'], h['I']+k]), lods=[np.concatenate([l, h['lods'][min(j, len(h['lods'])-1)]+k]) for j, l in enumerate(q['lods'])])
    q['lods'] = [l.ravel() for l in q['lods']]; return q
def tree(k, m):
    """one version of one kind of tree: m is what forest.py wrote. Gives a new one"""
    T = S['trees']; c = T['crown']; V = m['V'].astype(float); y = V[:, 1]
    if k not in T['begin']: return m
    b, f = T['begin'][k], T['free']; g = np.where(y < 0, c, np.where(y < b, f/b, c)); h = np.where(y < 0, y*c, np.where(y < b, y*f/b, f+(y-b)*c)); return {**m, 'V': np.stack([V[:, 0]*c, h, V[:, 2]*c], 1).astype(np.float32), 'N': turned(m['N'].astype(float), c, g, c)}
def wood(D, inside, table=False):
    """the whole woods: D is world/forest.pkl. inside: so many of its trees are those the rules know, they stand first in the list; all trees after them stand beyond the walls, and only the war table shows them as high as the others"""
    T = S['trees']; kinds = D['kinds']; P = D['place'].copy(); far = np.flatnonzero(P[:, 4] < 12); far = far[far >= inside]
    if not table: P[far, 3] *= np.array([T['outside'].get(k, 1.) for k in kinds[:12]], np.float32)[P[far, 4].astype(int)]
    M = {k: [tree(k, m) for m in D['mesh'][k]] for k in kinds}; high = np.array([M[k][0]['V'][np.unique(M[k][0]['I']), 1].max() for k in kinds[:12]])
    N = T.get('beside', dict(tower=1.25, within=10))
    for b in json.load(open(_P.SITE+'/assets/map.json'))['buildings']:
        if b['kind'].startswith('tower'): i = np.flatnonzero((P[:, 4] < 12) & (np.hypot(P[:, 0]-b['x'], P[:, 1]-b['z']) < N['within'])); P[i, 3] = np.minimum(P[i, 3], N['tower']*S['tall']['tower_dusk' if b['team'] else 'tower_sun']/high[P[i, 4].astype(int)])
    for x, z, a in T['turn']:          # so that a gap in their leaves lies before a tower, and not a branch
        i = np.flatnonzero(np.hypot(P[:inside, 0]-x, P[:inside, 1]-z) < .02)
        if len(i): P[i, 2] += np.radians(a)
        else: print(f'sizes.py: no tree stands at {x}, {z} any more, nothing is turned there')
    return {**D, 'place': P, 'mesh': M}
if __name__ == '__main__':
    import os, pickle; box = lambda V, I: (V[np.unique(I)].min(0), V[np.unique(I)].max(0)); line = lambda n, a, b, more='': print(n.ljust(14), *('%.2f x %.2f x %.2f' % (hi[1], *(hi-lo)[[0, 2]]) for lo, hi in (a, b)), more)
    for n in S['builds']:
        if os.path.exists(f'{_P.OUT}/{n}.pkl'): o = pickle.load(open(f'{_P.OUT}/{n}.pkl', 'rb')); f = {}; q = build(n, o, f); line(n, box(o['V'], o['lods'][0]), box(q['V'], q['lods'][0]), f or '')
    if os.path.exists(_P.WORLD+'/forest.pkl'):
        D = pickle.load(open(_P.WORLD+'/forest.pkl', 'rb'))
        for k in D['kinds'][:12]: a, b = D['mesh'][k][0], tree(k, D['mesh'][k][0]); line(k, box(a['V'], a['I']), box(b['V'], b['I']))
