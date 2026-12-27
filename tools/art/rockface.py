"""The rock on every steep place of the ground: broken faces that catch the light differently, a few deep cracks, a little layering. It repeats without a seam. Only brightness; the colour of the side comes from the shader (TERRAIN in js/field.js). tone.py lays it into the seventh layer of the tiles.
   py -3.12 rockface.py out.png     a look at it, twice beside itself"""
import sys, numpy as np, cv2
from scipy.spatial import cKDTree
def soft(H, g, lo, hi, fall):
    """clouds that repeat: waves of lo to hi per picture, the short ones weaker"""
    f = np.fft.fftfreq(H)*H; k = np.hypot(*np.meshgrid(f, f)); q = np.fft.ifft2(np.fft.fft2(g.normal(size=(H, H)))*np.where((k >= lo) & (k <= hi), np.maximum(k, 1)**-fall, 0)).real; return q/q.std()
def blocks(H, g, nx, ny, x, y, lean):
    """blocks, nx across and ny up, each with a face of its own. Gives the height of their faces, how near the next block is (in parts of the picture), and a number for each"""
    j = np.stack(np.meshgrid(np.arange(nx), np.arange(ny)), -1).reshape(-1, 2)+g.uniform(.12, .88, (nx*ny, 2)); P = np.stack([(j[:, 0]+.5*(j[:, 1].astype(int) % 2))/nx % 1, j[:, 1]/ny], 1); w = nx/ny; n = len(P)          # w: so many times as wide as high
    A = np.concatenate([P+[a, b] for a in (-1, 0, 1) for b in (-1, 0, 1)])*[1, 1/w]; Q = np.stack([(x % 1).ravel(), (y % 1).ravel()/w], 1); d, i = cKDTree(A).query(Q, k=2); v = A[i[:, 0]]-A[i[:, 1]]; mid = (A[i[:, 0]]+A[i[:, 1]])/2; edge = np.abs(((Q-mid)*v).sum(1))/np.linalg.norm(v, axis=1)
    own = i[:, 0] % n; r = g.normal(0, lean, (n, 2)); up = g.uniform(-1, 1, n); q = (Q-A[i[:, 0]])*nx; return (up[own]*.5+(q*r[own]).sum(1)).reshape(H, H), edge.reshape(H, H), g.random(n)[own].reshape(H, H)
def face(H=1024, seed=5):
    """rgb and height, both 0 to 1. Upwards in the game is downwards in the picture"""
    g = np.random.default_rng(seed); y, x = np.mgrid[0:H, 0:H]/H; wx, wy = soft(H, g, 1, 40, 1.7)*.011, soft(H, g, 1, 40, 1.7)*.011; S = lambda a, b, t: (lambda q: q*q*(3-2*q))(np.clip((t-a)/(b-a), 0, 1))
    h1, e1, r1 = blocks(H, g, 4, 6, x+wx, y+wy, .55); h2, e2, r2 = blocks(H, g, 11, 17, x+wx*.8+.31, y+wy*.8+.17, .60); layer = np.sin(2*np.pi*(y*9+soft(H, g, 1, 5, 1.2)*.10)); rough = soft(H, g, 6, 220, 1.25); open_ = soft(H, g, 1, 9, .8)
    c1 = np.exp(-(e1/(.0042*(1+.9*np.clip(open_, -.8, 2))))**2)*S(-.9, .3, open_); c2 = np.exp(-(e2/.0019)**2)*S(.1, 1., soft(H, g, 2, 14, .8))*.65          # cracks: deep ones between the great blocks, not everywhere, and fine ones here and there
    h = h1*1.+h2*.34+layer*.05+rough*.062; h = cv2.GaussianBlur(np.tile(h, (3, 3)).astype(np.float32), (0, 0), 1.6)[H:2*H, H:2*H]; k = H/34; gx, gy = [np.clip((np.roll(h, -2, a)-np.roll(h, 2, a))/4*k, -1.6, 1.6) for a in (1, 0)]          # the light comes from above and a little from the side
    lit = (.42*gx+.66*-gy*-1+.8)/np.sqrt(1+gx*gx+gy*gy); b = .50+.20*(lit-.8)+.12*(r1-.5)+.055*(r2-.5)+.016*rough+.022*soft(H, g, 1, 6, 1.); b = b*(1-.55*c1)*(1-.40*c2); b = .435*b/b.mean(); return np.clip(np.stack([b*.965, b*1.015, b], -1), 0, 1), np.clip(.80+.13*np.tanh(h)-.62*c1-.34*c2, 0, 1)
if __name__ == '__main__':
    c, a = face(); L = cv2.cvtColor(np.float32(c), cv2.COLOR_RGB2LAB)[..., 0]; print('L mean %.1f, spread %.1f, 5 to 95 of 100: %s' % (L.mean(), L.std(), np.percentile(L, [5, 95]).round(1)), 'height', a.mean().round(2)); cv2.imwrite(sys.argv[1], np.uint8(np.hstack([np.tile(c, (1, 2, 1))[..., ::-1], np.repeat(a[..., None], 3, 2)])*255))
