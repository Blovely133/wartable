"""second try of the way from the generated body (S) to the T-pose: the head goes up as one piece, the belly is drawn in, the rump goes back"""
from form import *
BK = dict(hip=(0, -.22, -1.24), hr=(0, 48, 0), sp=(0, 2, 0), nk=(0, -48, 0), rh=(-1.42, .42, .42), rg=(.90, .10, .30), rw=(-.12, -.62, .78), rp=(-1, .5, -.5), rc=(0, 0), lh=(1.42, .42, .56), lg=(-.90, .10, .30), lw=(.12, -.62, .78), lp=(1, .5, -.5), lc=(0, 0), rf=(-.58, .25, -1.74), rfr=(-16, 0), lf=(.54, .25, -1.42), lfr=(16, 0), rk=(-.35, 0, 1), lk=(.35, 0, 1))
WR = dict(BK, hip=(0, -.28, -1.84), hr=(0, 54, 0), sp=(0, 6, 0), nk=(0, -56, 0), rh=(-1.58, .42, .02), lh=(1.55, .42, .60), rp=(-1, .8, -.6), lp=(1, .8, -.6), rf=(-.62, .25, -2.10), lf=(.58, .25, -1.86))
RR = dict(BK, hip=(0, -.41, -1.01), hr=(0, 30, 0), sp=(0, -6, 0), nk=(8, -44, 10), rh=(-1.66, 1.20, .95), rw=(-.1, -.2, .97), rg=(.9, .3, .2), lh=(1.38, .42, .30))
SW = dict(BK, hip=(.24, -.41, -1.13), hr=(0, 38, 0), sp=(20, -2, 8), nk=(-20, -38, -8), rh=(-2.02, 1.45, -.30), rw=(-.55, .1, .83), rg=(.7, .7, .1), rp=(-.6, .6, -.6), lh=(1.30, .42, .56))
def shapeT(S, W, H, horn=None, HS=1.45, RUMP=.25, BELLY=.34):
    L = level(S); arm = W[:, 6:14].sum(1); hd = np.clip(W[:, 5]+.6*W[:, 4], 0, 1); T = L.copy(); far = np.clip(np.abs(L[:, 0])-SHX, 0, WRX-SHX); T[:, 0] += np.sign(L[:, 0])*far*(1.30*ARM/(WRX-SHX)-1)*step(arm, .1, .6)
    for s, h in ((1, 9), (-1, 13)):
        m = (H > 0) & (S[:, 0]*s > 0); src = np.array([s*WRX, 1.73+.17, -.03]); q = J[h]-[0, UP, 0]+(L[m]-src)*HS; T[m] = T[m]*(1-H[m, None])+q*H[m, None]
    leg = W[:, 14:22].sum(1); body = W[:, 0:4].sum(1); y = L[:, 1]; k = step(y, .75, 1.95); k = np.maximum(k, hd); T[:, 1] += UP*(k*(1-leg)); T[:, 0] *= 1-(1-NAR)*(1-step(y, .8, 1.9))*np.clip(leg+body, 0, 1)*(1-hd)
    y, z = T[:, 1], T[:, 2]; b = np.clip(body+.7*leg*step(y, .5, .8), 0, 1)*(1-hd); T[:, 2] += b*(-RUMP*step(z, -.05, -.45)*step(y, .55, .95)*step(y, 2.35, 1.55)-BELLY*step(z, .0, .5)*step(y, .75, 1.25)*step(y, 2.75, 2.1))
    if horn is not None: T[horn] = S[horn]+[0, UP, 0]
    return T
