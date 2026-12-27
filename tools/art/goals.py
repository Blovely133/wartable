"""Which paint gives the colour one wants to see. On the ground a picture shows the big painting times the tile that lies there, in the light of the sun (TERRAIN in js/field.js), so a wanted
colour cannot simply be painted. This turns the formula round.
   py -3.12 goals.py grass "#66793a" "#3f512c"     the paint for these colours on grass, and what one sees of it in the sun and in the shade
   py -3.12 goals.py -p earth "#7f7050"            the other way: what this paint looks like
Tiles: grass, earth, paving, dusk paving, mud, litter, cliff. The light is that of forest_look.py; whoever changes the sun there, or the tiles, asks again."""
import paths as _P
import sys, numpy as np, cv2, forest_look as FL
from scipy.optimize import least_squares
NAME = ['grass', 'earth', 'paving', 'dusk paving', 'mud', 'litter', 'cliff']; TILES = _P.SITE+'/assets/fp/tiles.webp'
lin = lambda c: np.where(c > .04045, ((c+.055)/1.055)**2.4, c/12.92); gam = lambda c: np.where(c > .0031308, 1.055*np.maximum(c, 1e-9)**(1/2.4)-.055, c*12.92)
H = lambda s: np.array([int(s[i:i+2], 16)/255 for i in (1, 3, 5)]); X = lambda c: '#%02x%02x%02x' % tuple(np.uint8(np.clip(c, 0, 1)*255+.5)); LAB = lambda c: 'L %.0f a %.0f b %.0f' % tuple(cv2.cvtColor(np.float32([[c]]), cv2.COLOR_RGB2LAB)[0, 0])
def tiles(): im = cv2.cvtColor(cv2.imread(TILES, -1), cv2.COLOR_BGRA2RGBA)/255.; k = im.shape[1]; return [(lin(t[..., :3]).reshape(-1, 3).mean(0), t[..., 3].mean()) for t in (im[i*k:i*k+k] for i in range(im.shape[0]//k))]
def seen(paint, tile, sun=1., sky=1.): t, h = tile; return gam(FL.finish((lin(np.asarray(paint, float))*(.36+.64*t*4.67)*(FL.SKYC*sky*(.72+.45*h)*1.30+FL.KEYC*FL.KEY[1]*sun))[None])[0])
def paint(goal, tile): return np.clip(least_squares(lambda p: seen(p, tile)-goal, np.asarray(goal)*.8, bounds=(0, 1)).x, 0, 1)
if __name__ == '__main__':
    A = sys.argv[1:]; back = '-p' in A; A = [a for a in A if a != '-p']
    if not A or A[0] not in NAME: sys.exit(__doc__)
    t = tiles()[NAME.index(A[0])]
    for c in A[1:]: p = H(c) if back else paint(H(c), t); s, d = seen(p, t), seen(p, t, .25, .8); print('paint', X(p), '  in the sun', X(s), LAB(s), '  in the shade', X(d), LAB(d))
