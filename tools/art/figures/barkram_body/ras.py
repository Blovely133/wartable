"""which triangle covers which place of the picture, and where in the triangle that is"""
import numpy as np, math
def raster(F, uv, size):
    tri = np.full((size, size), -1, np.int32); bc = np.zeros((size, size, 2), np.float32); T = uv[F]*size-.5
    for i, t in enumerate(T):
        x0, y0 = np.floor(t.min(0)).astype(int)-1; x1, y1 = np.ceil(t.max(0)).astype(int)+1; x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, size-1), min(y1, size-1)
        if x1 < x0 or y1 < y0: continue
        d = (t[1, 1]-t[2, 1])*(t[0, 0]-t[2, 0])+(t[2, 0]-t[1, 0])*(t[0, 1]-t[2, 1])
        if abs(d) < 1e-9: continue
        yy, xx = np.mgrid[y0:y1+1, x0:x1+1]; p = ((t[1, 1]-t[2, 1])*(xx-t[2, 0])+(t[2, 0]-t[1, 0])*(yy-t[2, 1]))/d; q = ((t[2, 1]-t[0, 1])*(xx-t[2, 0])+(t[0, 0]-t[2, 0])*(yy-t[2, 1]))/d; m = np.minimum(np.minimum(p, q), 1-p-q); e = -.75/max(1., math.sqrt(abs(d))); ok = m >= e; ok &= (tri[y0:y1+1, x0:x1+1] < 0) | (m >= 0); w = np.clip(np.stack([p, q, 1-p-q], -1), 0, 1); w /= w.sum(-1, keepdims=True); tri[y0:y1+1, x0:x1+1][ok] = i; bc[y0:y1+1, x0:x1+1][ok] = w[ok][:, :2]
    return tri, bc
