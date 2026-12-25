"""What the two drawings say: where the lava runs and the stones stand (right glove), where the wave, its foam and the wind lines are (left glove). Masks and distances in the drawing's own pixels, plus the way from the hand's own places (u, w) back into the drawing."""
import numpy as np, os; from PIL import Image; from scipy import ndimage as nd; from scipy.interpolate import RBFInterpolator; from skimage.morphology import skeletonize, remove_small_objects, remove_small_holes, disk, binary_closing, binary_opening
from place import DRAWN as G
pic = lambda n: np.asarray(Image.open(G+n).convert('RGB'), float)/255
def at(img, x, y, order=1):
    q = np.stack([y, x]); return np.stack([nd.map_coordinates(img[..., k], q, order=order, mode='nearest') for k in range(img.shape[2])], -1) if img.ndim == 3 else nd.map_coordinates(img, q, order=order, mode='nearest')
def small(m, n, connectivity=1): return remove_small_objects(m, max_size=n-1, connectivity=connectivity)
def holes(m, n): return remove_small_holes(m, max_size=n-1)
def signed(m): return nd.distance_transform_edt(~m)-nd.distance_transform_edt(m)          # px: positive outside the mask, negative inside
def read_fire(I, rows=None, scale=1.):
    """lava mask, distance to it in px, and the drawing without its white lines and its light"""
    r, g, b = I.transpose(2, 0, 1); hot = (r > .42) & (r-b > .30) & (r-g > .10); dim = (r > .27) & (r-b > .19) & (r-g > .09); hot = hot | dim if rows is None else hot | (dim & rows); k = max(1, round(2*scale)); hot = nd.binary_closing(hot, iterations=k+1); hot = small(hot, int(420*scale**2)); hot = holes(hot, int(160*scale**2)); far = signed(nd.gaussian_filter(hot.astype(float), 2.4*scale) > .5)
    l = I.mean(2); white = (l > .34) & (I.max(2)-I.min(2) < .16); white = nd.binary_dilation(white, iterations=k) | nd.binary_dilation(hot, iterations=round(5*scale)); w = 1.-white; J = I*w[..., None]; stone = np.zeros_like(I); done = np.zeros(w.shape)
    for sig in (2.2, 5, 11, 24, 60): sig = sig*scale; a = nd.gaussian_filter(w, sig); f = np.stack([nd.gaussian_filter(J[..., q], sig) for q in range(3)], -1)/np.maximum(a, 1e-4)[..., None]; t = np.clip(a*4-.4, 0, 1)*(1-done); stone += f*t[..., None]; done += t
    return hot, far, np.where(white[..., None], stone/np.maximum(done, .05)[..., None], I)
class Fire:
    """right glove, thumb at the image's left"""
    pts = [((548, 452), (.214, .087)), ((664, 432), (.224, .016)), ((783, 452), (.213, -.053)), ((868, 500), (.192, -.114)), ((665, 792), (.016, 0)), ((527, 796), (.016, .083)), ((800, 796), (.016, -.083)), ((489, 470), (.205, .118)), ((487, 600), (.130, .116)), ((497, 700), (.072, .103)), ((897, 545), (.172, -.139)), ((860, 640), (.112, -.118)), ((838, 700), (.070, -.104))]
    def __init__(s):
        I = s.I = pic('gfire.png'); s.lava, s.far, s.stone = read_fire(I, np.zeros((I.shape[0], 1), bool))
        s.back = RBFInterpolator(np.array([p[1] for p in s.pts])*1000, np.array([p[0] for p in s.pts], float), kernel='thin_plate_spline')
        x0, y0, x1, y1, k = s.box = (262, 540, 618, 984, 3); J = Image.open(G+'gloves_1.png').convert('RGB').crop((x0, y0, x1, y1)); s.I2 = np.asarray(J.resize((J.width*k, J.height*k), Image.LANCZOS), float)/255; row = np.arange(s.I2.shape[0])[:, None]/k+y0; _, far, s.stone2 = read_fire(s.I2, row > 612, 1.5); s.far2 = far*.00079/k          # metres
    def hand(s, u, w): return s.back(np.stack([u, w], 1)*1000).T
    def cuff(s, X, t): x0, y0, _, _, k = s.box; h = 103+46*t; x = 441-X*h; y = 612+(944-64*X**2-612)*t; return (x-x0+.5)*k-.5, (y-y0+.5)*k-.5
class Sea:
    """left glove, thumb at the image's right"""
    pts = [((770, 462), (.214, .087)), ((658, 447), (.224, .016)), ((548, 470), (.213, -.053)), ((448, 520), (.192, -.114)), ((662, 792), (.016, 0)), ((800, 800), (.016, .083)), ((527, 800), (.016, -.083)), ((824, 480), (.205, .118)), ((830, 600), (.130, .116)), ((832, 700), (.072, .103)), ((440, 560), (.172, -.139)), ((462, 660), (.112, -.118)), ((484, 720), (.070, -.104))]
    def __init__(s):
        I = s.I = pic('gsea.png'); r, g, b = I.transpose(2, 0, 1); l = I.mean(2); Y, X = np.mgrid[:I.shape[0], :I.shape[1]]; low = Y > 1008; grey = nd.binary_opening(np.abs(I-I[8, 8]).max(2) < .05, iterations=2); ins = low & ~nd.binary_dilation(grey, iterations=5) & (np.abs(X-665) < 139+58*np.clip((Y-900)/300, 0, 1)+2) & (Y < 1255-72*((X-665)/197)**2)
        teal = ins & (g-r > .028) & (g > .09) & (b-r > .02) & (Y > 1040+70*(np.abs(X-740) < 26)); teal = small(nd.binary_opening(teal, iterations=1), 300)
        core = small(nd.binary_opening(ins & (l > .80), iterations=3), 60) | small(nd.binary_opening(ins & (l > .70) & (X < 562) & (Y > 1095), iterations=2), 40); foam = nd.binary_propagation(core, mask=ins & (l > .57) & (r-b < .2) & (r-b > .0)); foam &= ~((X > 690) & (X < 760) & (Y < 1150)); foam = small(nd.binary_opening(foam, iterations=2), 200); foam = holes(nd.binary_dilation(foam, iterations=2), 400) & ins
        wave = holes(nd.binary_closing(teal | foam | (ins & (Y > 1215)), iterations=5), 900) & ins; wave = small(wave, 2000); s.wave, s.foam = wave, foam & nd.binary_dilation(wave, iterations=3); Y_, X_ = np.mgrid[-6:7, -6:7]; s.foam = small(nd.binary_opening(s.foam, X_**2+Y_**2 <= 37), 600)          # only the round crests, no torn strips
        s.dwave, s.dfoam = signed(nd.gaussian_filter(wave.astype(float), 2.4) > .5), signed(nd.gaussian_filter(s.foam.astype(float), 2.6) > .5)
        ridge = l-nd.gaussian_filter(l, 5); fine = (ridge > .075) & (l > .27); s.streak = small(fine & wave & ~nd.binary_dilation(s.foam, iterations=2), 90); s.soft = nd.gaussian_filter(s.streak.astype(float), 1.1)*1.25
        zone = (Y > 600) & (Y < 785) & (X > 492) & (X < 815); zone |= (Y > 855) & (Y < 1010) & (np.abs(X-665) < 128); sk = skeletonize(small(nd.binary_closing(fine & zone & ~wave, iterations=1), 70)); s.wind = small(sk, 26, connectivity=2); s.dwind = nd.distance_transform_edt(~s.wind)
        s.calm = nd.gaussian_filter(nd.median_filter(I[::2, ::2], size=(15, 15, 1)), (1, 1, 0))          # the metal without its thin drawn lines, half as large
        s.back = RBFInterpolator(np.array([p[1] for p in s.pts])*1000, np.array([p[0] for p in s.pts], float), kernel='thin_plate_spline')
    def hand(s, u, w): return s.back(np.stack([u, w], 1)*1000).T
    def cuff(s, X, t): h = 138+59*t**1.1; x = 665+X*h; return x, 858+(1250-72*X**2-858)*t
if __name__ == '__main__':
    f, s = Fire(), Sea(); Image.fromarray(np.uint8(np.concatenate([f.I2, f.stone2.clip(0, 1), np.repeat(np.clip(f.far2/.03+.5, 0, 1)[..., None], 3, -1)], 1)*255)).save('maps2.jpg', quality=88); o = lambda a: np.uint8(np.clip(a, 0, 1)*255); c = np.s_[400:1300, 300:1000]; t = lambda m: np.repeat(m[c][..., None], 3, -1).astype(float)
    a = np.concatenate([f.I[c], f.stone[c], t(np.clip(f.far/40+.5, 0, 1))], 1); b = np.concatenate([s.I[c], np.stack([s.wave[c]*.5+s.wind[c]*1., s.foam[c]*1.+s.streak[c]*.6, s.wave[c]*.8], -1).clip(0, 1), t(np.clip(1-s.dwind/12, 0, 1))], 1); Image.fromarray(np.concatenate([o(a), o(b)], 0)).save('maps.jpg', quality=88)
