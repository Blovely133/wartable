# the raw sculpt, every triangle of it, ready to be drawn by the game in place of the finished figure: held by the same bones, its own picture. One minute, up to 2.5 GB:  bash $K py rawpack NAME   -> files/raw.bin, files/raw.jpg; then `try` and `look` show it as `raw`
# Needs the steps raw and skin and a finished figure (art/out/<name>.pkl). light=1: its picture as light or dark as it came; else its middle is brought to the middle of the finished one, so that you compare the drawing and not the brightness (it says by how much)
import sys, os, pickle, numpy as np, cv2; n = sys.argv[1]; asis = 'light=1' in sys.argv; H = os.getcwd().replace('\\', '/'); sys.argv = sys.argv[:1]; sys.path.insert(0, os.environ['W']+'/tools/art')
import live as L
from scipy.spatial import cKDTree
z = L.got(n, 'raw'); P, J, uv = z['W'], z['J'], z['uv']; f = np.cross(P[J[:, 1]]-P[J[:, 0]], P[J[:, 2]]-P[J[:, 0]]); N = np.zeros_like(P)
for i in range(3): np.add.at(N, J[:, i], f)
N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]; X = L.Hold(n).ask(P, N); k = np.argsort(-X, 1)[:, :4]; w = np.take_along_axis(X, k, 1); w = np.round(w/w.sum(1, keepdims=True)*255).astype(np.uint8); del X
fig = pickle.load(open(f"{os.environ['WARTABLE_ART']}/out/{n}.pkl", 'rb')); ao = np.asarray(fig['ao'], np.float32); ao = ao/ao.max() if ao.max() > 1.01 else ao; d, j = cKDTree(fig['V']).query(P); a = np.round(np.clip(ao[j], 0, 1)*127).astype(np.uint8)
key = J.reshape(-1).astype(np.int64)*(1 << 32)+uv.reshape(-1, 2)[:, 0].astype(np.int64)*65536+uv.reshape(-1, 2)[:, 1]; u, first, inv = np.unique(key, return_index=True, return_inverse=True); v = J.reshape(-1)[first]; T = uv.reshape(-1, 2)[first]; I = inv.reshape(-1).astype(np.uint32); del key, u, inv
im = L.picture(z); lin = lambda c: np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4); gam = lambda c: np.where(c <= .0031308, c*12.92, 1.055*np.maximum(c, 1e-9)**(1/2.4)-.055)
h, W = im.shape[:2]; c = im[np.clip((T[:, 1]/65535*h).astype(int), 0, h-1), np.clip((T[:, 0]/65535*W).astype(int), 0, W-1)]/255.; t = np.asarray(fig['tex']); U = np.asarray(fig['U']); q = t[np.clip((U[:, 1]*t.shape[0]).astype(int), 0, t.shape[0]-1), np.clip((U[:, 0]*t.shape[1]).astype(int), 0, t.shape[1]-1), :3]/255.; lum = lambda x: (lin(x)*[.2126, .7152, .0722]).sum(-1).mean(); s = lum(q)/lum(c)
print(f'{len(P)} points, {len(I)//3} triangles; the sculpt is {1/s:.2f} times as light as the finished one'+('; left as it is' if asis else '; brought to the same')); s = 1. if asis else s
if s != 1: im = np.concatenate([(gam(np.clip(lin(r/255.)*s, 0, 1))*255+.5).astype(np.uint8) for r in np.array_split(im, 16)])
os.makedirs(H+'/files', exist_ok=True); cv2.imwrite(H+'/files/raw.jpg', im[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 95]); g = H+'/files/raw.bin'
with open(g+'.new', 'wb') as o:
    np.array([len(v), len(I)], np.uint32).tofile(o); P[v].astype(np.float32).tofile(o); N[v].astype(np.float32).tofile(o); (T/65535).astype(np.float32).tofile(o); I.tofile(o); k[v].astype(np.uint8).tofile(o); w[v].tofile(o); a[v].tofile(o)
os.replace(g+'.new', g); print('files/raw.bin', os.path.getsize(g)//1000000, 'MB')
