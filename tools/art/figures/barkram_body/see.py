"""my eyes without a browser: any mesh by casting rays, processor only. Cameras as (yaw, distance, height, fov, up, tox, toz): yaw 0 looks at his face, 1.571 at his left side"""
import numpy as np, os
from embreex.mesh_construction import TriangleMesh
from embreex import rtcore_scene as rs
from PIL import Image, ImageDraw, ImageFont
unit = lambda v: v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9); st = lambda x, a, b: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
lin = lambda c: np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4); enc = lambda c: np.where(c <= .0031308, c*12.92, 1.055*np.clip(c, 1e-9, None)**(1/2.4)-.055)
KD = unit(np.array([-.60, .62, .50])); KC, SKY, GND = np.array([1.62, 1.30, .92]), np.array([.52, .60, .84]), np.array([.32, .27, .27]); FT = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 16)
def finish(c): c = np.maximum(c, 0); c = c*(1+c*.10)/(1+c*.42)*1.12; k = np.minimum(c, 1); c = c+(k*k*(3-2*k)+(c-k)-c)*.34; l = (c*[.3, .59, .11]).sum(-1, keepdims=True); return np.maximum(l+(c-l)*1.10, 0)
def normals(V, F):
    n = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); N = np.stack([sum(np.bincount(F[:, c], n[:, i], len(V)) for c in range(3)) for i in range(3)], 1); return unit(N)
class Mesh:
    """V, F, and either vc (a colour a point, linear) or C (picture places a corner) with pic (uint8 picture)"""
    def __init__(s, V, F, N=None, vc=None, C=None, pic=None, both=True): s.V = np.asarray(V, np.float32); s.F = np.asarray(F); s.N = normals(s.V.astype(float), s.F).astype(np.float32) if N is None else np.asarray(N, np.float32); s.vc, s.C, s.pic, s.both = vc, C, pic, both; s.sc = rs.EmbreeScene(); TriangleMesh(s.sc, s.V[s.F].astype(np.float32))
    def cast(s, o, d): return s.sc.run(np.ascontiguousarray(o, np.float32), np.ascontiguousarray(d, np.float32), output=1)
    def look(s, f, b, uv=None):
        if s.vc is not None: return (s.vc[s.F[f]]*b[..., None]).sum(1)
        h, w = s.pic.shape[:2]; q = (s.C[f]*b[..., None]).sum(1); x = np.clip(q[:, 0]*w-.5, 0, w-1.001); y = np.clip(q[:, 1]*h-.5, 0, h-1.001); i, j = x.astype(int), y.astype(int); a, e = (x-i)[:, None], (y-j)[:, None]; g = lambda u, v: s.pic[np.minimum(v, h-1), np.minimum(u, w-1)].astype(np.float32)/255; return lin(((g(i, j)*(1-a)+g(i+1, j)*a)*(1-e)+(g(i, j+1)*(1-a)+g(i+1, j+1)*a)*e)[:, :3])
VIEW = dict(front=(0,), quarter=(.7,), side=(1.571,), back=(3.1416,), back34=(2.5,), quarter2=(-.7,), left=(-1.571,), back342=(-2.5,), above=(.3, 7, 2.2, 40, 6, 0, 0), face=(0, 3.4, 1.4, 34, .1, 0, 1.0), face34=(.8, 3.4, 1.4, 34, .1, 0, 1.0))
def shot(M, view, W=900, H=700, mode='light', dist=9.2, mid=1.6, fov=30, ground=True, SS=1, gain=1., boost=1.):
    v = VIEW.get(view, view) if isinstance(view, str) else view; yaw, D, y0, fv, up, tx, tz = (list(v)+[0, dist, mid, fov, .25, 0, 0][len(v):]); eye = np.array([tx+np.sin(yaw)*D, y0+up, tz+np.cos(yaw)*D]); to = np.array([tx, y0, tz]); fw = unit(to-eye); r = unit(np.cross(fw, [0, 1, 0])); u = np.cross(r, fw); w, h = W*SS, H*SS; th = np.tan(np.radians(fv)/2); X, Y = np.meshgrid(((np.arange(w)+.5)/w*2-1)*th*W/H, -((np.arange(h)+.5)/h*2-1)*th); d = unit(fw+X[..., None]*r+Y[..., None]*u).reshape(-1, 3); o = np.broadcast_to(eye, d.shape)
    q = M.cast(o, d); p = np.array(q['primID']); t = np.array(q['tfar']).astype(float); hit = p >= 0; col = np.tile(np.array([.115, .135, .142]), (len(d), 1)); i = np.nonzero(hit)[0]; bu, bv = np.array(q['u'])[i], np.array(q['v'])[i]; b = np.stack([1-bu-bv, bu, bv], -1); f = p[i]; P = eye+d[i]*t[i][:, None]; n = unit((M.N[M.F[f]].astype(float)*b[..., None]).sum(1)); V = -d[i]; back = (np.cross(M.V[M.F[f, 1]]-M.V[M.F[f, 0]], M.V[M.F[f, 2]]-M.V[M.F[f, 0]]).astype(float)*V).sum(1) < 0
    al = np.full((len(f), 3), .30) if mode == 'clay' else M.look(f, b)*gain
    if ground:
        g = np.nonzero(~hit & (d[:, 1] < -1e-4))[0]; tg = -eye[1]/d[g, 1]; k = tg < 40; g, tg = g[k], tg[k]; Pg = eye+d[g]*tg[:, None]; sh = np.array(M.cast(Pg+[0, .01, 0], np.broadcast_to(KD, Pg.shape))['primID']) < 0; col[g] = np.array([.16, .17, .13])*(SKY*.85+KC*KD[1]*sh[:, None])
    if mode == 'flat': c = al
    else:
        sh = (np.array(M.cast(P+n*.02, np.broadcast_to(KD, P.shape))['primID']) < 0).astype(float); nl = n@KD; dd = st(nl, -.18, .92)*(.12+.88*sh); up_ = n[:, 1]*.5+.5; am = GND+(SKY-GND)*up_[:, None]; c = al*(am*.95+KC*dd[:, None]); nv = np.maximum((n*V).sum(1), 0); c += ((1-nv)**3*st(n[:, 1]+.3, -.4, .7))[:, None]*(np.array([.42, .52, .78])*.75+KC*.25)*(.10+al*.85)*.8*.28; c = finish(c*boost)
    if mode == 'back': c[back] = [3, 0, 2]
    col[i] = c; im = np.clip(enc(col), 0, 1).reshape(h, w, 3); im = im.reshape(H, SS, W, SS, 3).mean((1, 3)) if SS > 1 else im; return Image.fromarray((im*255).astype(np.uint8))
def sheet(ims, names, cols, out):
    W, H = ims[0].size; S = Image.new('RGB', (cols*W, -(-len(ims)//cols)*H), (30, 30, 30)); dr = ImageDraw.Draw(S)
    for k, (im, t) in enumerate(zip(ims, names)): x, y = k % cols*W, k//cols*H; S.paste(im, (x, y)); dr.rectangle((x, y, x+dr.textlength(t, font=FT)+10, y+22), fill=(0, 0, 0)); dr.text((x+5, y), t, font=FT, fill=(255, 255, 255))
    S.save(out, quality=91); print(out, S.size, flush=True)
