"""a glove with its pictures on it, lit as in the game: warm sun, sky, a little of the ground, metals mirror a simple room.   python see.py <glove.pkl> <out.jpg> [size] [sheet: big | poses | near]"""
import sys, pickle, place; from shapes import *; from PIL import Image; from pose import posed, POSES
def env(r, ro):
    """what a metal sees: bright sky above, a darker ring at the horizon, brown ground; blurred with its roughness"""
    y = r[:, 1]; k = .10+.55*ro; t = 1/(1+np.exp(-(y-.02)/k)); sky = A(.80, .90, 1.05)*1.15; ground = A(.30, .26, .22)*.6; c = ground+(sky-ground)*t[:, None]
    for l, s, w in ((unit(A(-.5, .75, .6)), 3.2, 60), (unit(A(.8, .35, .3)), .9, 18), (unit(A(.1, .3, -1.)), .8, 14)): p = w/(1+18*ro*ro*w/12); c = c+(np.clip(r@l, 0, 1)**p*s*min(1, 1))[:, None]*A(1.05, 1., .92)*np.clip(1.15-ro, .1, 1)[:, None]
    return c
def under(D, P, n):
    """the place on the picture that lies below (or just above) a place of the reduced shape"""
    R, F, uv = D; e = np.zeros((len(P), 2)); best = np.full(len(P), 9.)
    for s in (-1, 1): p, t, b1, b2 = R.cast(P-n*s*1e-5, n*s*1.); ok = (p >= 0) & (t < best) & (t < .02); B = np.stack([1-b1-b2, b1, b2], -1)[ok]; e[ok] = (uv[p[ok]]*B[..., None]).sum(1); best[ok] = t[ok]
    m = best > 5
    if m.any(): p, t, b1, b2 = R.cast(P[m]+n[m]*.02, -n[m]); B = np.stack([1-b1-b2, b1, b2], -1); e[m] = (uv[p]*B[..., None]).sum(1)
    return e
def look(r, V, yaw, pitch, C, rad, W=700, H=None, sun=(-.5, .8, .55), glow=1.5, bg=(.47, .49, .52), roll=0., persp=0.):
    H = H or W; F, uv, S = r['F'], r['C'], r['base'].shape[0]; R = Rays(V, F); N = normals(V, F) if 'pose' in r else r['N']; D = None
    if 'low' in r: D, F = (R, F, uv), r['low']; R = Rays(V, F); N = normals(V, F)*.5+N*.5          # the shape is the reduced one, its colours come from the full one, as the baker does it
    f = -A(np.sin(yaw)*np.cos(pitch), np.sin(pitch), np.cos(yaw)*np.cos(pitch)); x = unit(np.cross(f, A(0, 1, .0001))); u = np.cross(x, f); x, u = x*np.cos(roll)+u*np.sin(roll), u*np.cos(roll)-x*np.sin(roll)
    gx, gy = np.meshgrid((np.arange(W)+.5)/W*2-1, -((np.arange(H)+.5)/H*2-1)*H/W); o = (C-f*rad*4+(gx[..., None]*x+gy[..., None]*u)*rad).reshape(-1, 3); d = np.broadcast_to(f, o.shape); p, t, b1, b2 = R.cast(o, d); i = np.nonzero(p >= 0)[0]; B = np.stack([1-b1-b2, b1, b2], -1)[i]; q = F[p[i]]; P = o[i]+d[i]*t[i, None]; n = unit((N[q]*B[..., None]).sum(1)); e = (uv[p[i]]*B[..., None]).sum(1) if D is None else under(D, P, n); X, Y = e[:, 0]*S-.5, (1-e[:, 1])*S-.5
    from maps import at
    c = np.stack([at(r['base'][..., k], X, Y) for k in range(3)], 1); ro, me, gl = at(r['mr'][..., 1], X, Y), at(r['mr'][..., 2], X, Y), at(r['gl'], X, Y); c = c**2.2; L = unit(A(*sun))*1.; sh = R.cast(P+n*.0015, np.broadcast_to(L, P.shape))[0] < 0; oc = openness(P, n, R, 24, .10, .0012); lam = np.clip(n@L, 0, 1)*sh; sky = (.55+.45*n[:, 1:2])*A(.62, .72, .88)+(.45-.45*n[:, 1:2])*A(.34, .28, .24)
    diff = c*(1-me)[:, None]*(lam[:, None]*A(2.3, 2.15, 1.9)+sky*oc[:, None]*1.0); ref = f-2*(n@f)[:, None]*n; f0 = .04*(1-me)[:, None]+c*me[:, None]; fr = f0+(1-f0)*((1-np.clip(-(n@f), 0, 1))**5*(1-ro)**1.5)[:, None]; spec = fr*env(ref, ro)*(.25+.75*oc[:, None])*np.where(sh, 1, .72)[:, None]; col = diff+spec*1.15+(gl**1.3)[:, None]*c*glow*1.6
    out = np.tile(A(*bg)**2.2, (H*W, 1)); out[i] = col; a = out; a = a*(2.51*a+.03)/(a*(2.43*a+.59)+.14)*1.02; return np.clip(a, 0, 1)**(1/2.2)*1., i, H, W
def tile(r, V, views, C, rad, size, H=None, **k): return np.concatenate([(lambda q: q[0].reshape(q[2], q[3], 3))(look(r, V, *v, C, rad, size, H, **k)) for v in views], 1)
if __name__ == '__main__':
    r = pickle.load(open(sys.argv[1], 'rb')); left = r['V'][:, 0].max() > .35; s = 1 if left else -1; size = int(sys.argv[3]) if len(sys.argv) > 3 else 560; kind = sys.argv[4] if len(sys.argv) > 4 else 'big'; rows = []
    if '--low' in sys.argv: r['low'] = r['near'] if 'near' in r else pickle.load(open(sys.argv[1].replace('.pkl', '_small.pkl'), 'rb')); r['N'] = r.get('M', r['N'])
    top, bot = (0, 1.45), (0, -1.45)
    over = A(1, -1, -1); q_ = {**r, 'N': r['N']*over}          # turned over, palm to the sky
    if kind == 'big': rows = [np.concatenate([tile(r, r['V'], [top], A(s*.10, 0, .02), .375, size, int(size*.62)), tile(q_, r['V']*over, [top], A(s*.10, 0, -.02), .375, size, int(size*.62))], 1), tile(r, r['V'], [(s*.9, .75), (-s*.7, .55)], A(s*.10, 0, .02), .375, size, int(size*.62))]
    if kind == 'poses':
        for k in ('open', 'half', 'fist', 'point'): V = posed(r, POSES[k]); q = {**r, 'pose': 1}; rows.append(tile(q, V, [top, bot, (s*.75, .65), (s*2.3, .4)], A(s*.10, -.02, .02), .375, size, int(size*.70)))
    if kind == 'palm': rows = [np.concatenate([tile(q_, r['V']*over, [top], A(s*.085, 0, 0), .125, size, int(size*.8)), tile(q_, r['V']*over, [(s*.5, .85)], A(s*.085, 0, 0), .125, size, int(size*.8))], 1)]
    if kind == 'near': rows = [tile(r, r['V'], [(0, 1.45)], A(s*.13, 0, 0), .16, size, int(size*.8)), tile(r, r['V'], [(s*.35, .9)], A(s*-.13, 0, 0), .17, size, int(size*.8)), tile(r, r['V'], [(0, 1.3)], A(s*.33, 0, .02), .14, size, int(size*.8))]; rows = [np.concatenate(rows, 1)]
    Image.fromarray(np.uint8(np.concatenate(rows, 0)*255)).save(sys.argv[2], quality=90); print(sys.argv[2])
