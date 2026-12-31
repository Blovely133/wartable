"""the generated body loses what will be made anew: the flap at his right flank, horns, disc; the legs move under their bones"""
from form2 import *; from parts import UP
def noflap(T, W, S):
    """his right flank hangs out like a wing where the hips became narrower: in with it"""
    ax = np.abs(S[:, 0]); lo = (1-step(S[:, 1], 1.15, 1.45))*step(S[:, 1], .5, .7)*step(ax, .72, .95)*(1-W[:, [9, 13]].sum(1)); T = T.copy(); want = np.sign(T[:, 0])*(.72+(np.abs(T[:, 0])-.72)*.30); far = np.abs(T[:, 0]) > .72; T[:, 0] = np.where(far, T[:, 0]*(1-lo)+want*lo, T[:, 0]); return T
def rooted(T, hw, S):
    """the generated horns shrink into the head"""
    T = T.copy()
    for sd in (1, -1): m = (S[:, 0]*sd > 0); T[m] = T[m]*(1-hw[m, None])+hw[m, None]*np.array([sd*.40, 2.52+UP, .80])
    return T
def small(T, S):
    """the generated disc hides behind the new one"""
    r = np.hypot(S[:, 0], S[:, 1]-2.29); w = step(r, .72, .56)*step(S[:, 2], 1.02, 1.16); T = T.copy(); c = np.array([0, 2.29+UP]); T[:, :2] = T[:, :2]*(1-w[:, None])+w[:, None]*(c+(T[:, :2]-c)*.84); T[:, 2] -= .10*w; return T
def forward(T, W):          # his legs stand under his bones
    T = T.copy(); T[:, 2] += .12*step(T[:, 1], 1.05, .55)*np.clip(W[:, 14:22].sum(1)*1.5, 0, 1); return T
def clear(T, W, S, hw): return forward(small(rooted(noflap(T, W, S), hw, S), S), W)
