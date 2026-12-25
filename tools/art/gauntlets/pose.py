"""a glove with its fingers bent, as the game does it.   python pose.py <glove.pkl> <out.jpg> [size]"""
import sys, pickle; from shapes import *
def turnv(P, c, ax, a): k = unit(A(*ax)); q = P-c; s, co = np.sin(a), np.cos(a); return c+q*co+np.cross(k, q)*s+np.outer(q@k, k)*(1-co)
def turnm(ax, a): return turnv(np.eye(3), np.zeros(3), ax, a).T
def posed(r, b, wrist=0.):
    """b: five numbers 0 to 1 (0 spread, 1 closed). Every bone moves its points stiffly, the shares mix them"""
    V, W, J = r['V'], r['W'], r['joints']; out = V*(W[:, 0]+W[:, 1])[:, None]
    for i in range(5):
        ax = r['bend'][i][:3]; a, c = np.radians(r['bend'][i][3])*b[i], np.radians(r['bend'][i][4])*b[i]; ka, kb = J[2*i], J[2*i+1]; out = out+W[:, 2+2*i, None]*turnv(V, ka, ax, a); q = turnv(turnv(V, kb, ax, c), ka, ax, a); out = out+W[:, 3+2*i, None]*q
    return out
POSES = dict(open=(0, 0, 0, 0, 0), rest=(.25, .3, .3, .32, .35), half=(.5, .55, .55, .55, .55), fist=(1, 1, 1, 1, 1), point=(.9, .0, 1, 1, 1), claw=(.35, .7, .5, .45, .6))
if __name__ == '__main__':
    from see_clay import show; from PIL import Image
    r = pickle.load(open(sys.argv[1], 'rb')); left = r['V'][:, 0].max() > .35; s = 1 if left else -1; size = int(sys.argv[3]) if len(sys.argv) > 3 else 420; rows = []; em = r['glow'][:, None]**1.5*(A(1., .30, .03) if not left else A(.02, .5, .55))*.9
    for k in ('open', 'half', 'fist', 'point'): V = posed(r, POSES[k]); show(V, r['F'], 'tmp_pose.jpg', col=np.clip(r['col'], 0, 1), views=((0, 1.45), (0, -1.45), (s*.55, .55), (s*2.2, .4), (s*1.2, -.35)), size=size, emit=em, C=A(s*.10, -.02, .02), rad=.40); rows.append(Image.open('tmp_pose.jpg').copy())
    o = Image.new('RGB', (rows[0].width, rows[0].height*len(rows))); [o.paste(im, (0, i*rows[0].height)) for i, im in enumerate(rows)]; o.save(sys.argv[2], quality=88)
