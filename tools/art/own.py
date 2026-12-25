"""How a hero's own body looks to whoever looks out of their eyes. Your hands are the yardstick you measure a world with, so mitts, thick sleeves or a chest right under your chin make everything feel wrong. Solenne was found to be just right (hands of human size, slim arms, and looking down you see your own legs and feet), so everybody is measured against her.
own(o) gives dict(k=size of the own body, back=how far it stands behind the eyes, s={bone: scale along its three axes in the T-pose}). It counts only for your own eyes (js/actors.js, js/fps.js): everybody else sees the figure as it was made. pack.py puts it into the figure's meta. A recipe may overrule parts of it with `own` in its meta"""
import numpy as np
EYE = 1.665; HAND = {'open': (.1458, .2445), 'fist': (.0887, .3143)}; FORE, UPPER, CHEST = .345, .382, (.262, .262)          # Solenne: eyes above the ground; length and girth of a hand, girth of the forearm and the upper arm, width and depth of the chest, in metres
soft = lambda r, c, low: max(low, (1.05+(r-1.05)*c)/r) if r > 1.05 else 1.          # by how much a part that is r times as big as hers shrinks: of what is more than a twentieth, the share c stays
def own(o):
    s = float(o['size']); V = np.asarray(o['V'], float)*s; J = np.asarray(o['J'], float)*s; bi = np.asarray(o['bi']); bw = np.asarray(o['bw'], float); names = list(o['names']); par = [int(p) for p in o['par']]; T = np.asarray(o['lods'][0]).reshape(-1, 3); eye = float(o['meta'].get('eye', 1.6))*s
    A = np.linalg.norm(np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]), axis=1)/2; C = V[T].mean(1); W = lambda *b: (np.isin(bi, b)*bw).sum(1); F = lambda *b: W(*b)[T].mean(1); S = {}
    def girth(b, a, c): m = F(b) > .5; return A[m].sum()/np.linalg.norm(J[c]-J[a])
    hands = []
    for b, d in ((9, 1), (13, -1)): m = F(b) > .5; x = (C[m]-J[b])[:, 0]*d; L = np.quantile(x, .995)-max(np.quantile(x, .01), -.03); hands.append((L, A[m].sum()/L))
    L, G = max(hands); ref = HAND['open' if L/G > .33 else 'fist']; h = [soft(L/ref[0], .35, .62), soft(G/ref[1], .2, .62)]          # both hands of a person are equally big: the open one tells how big
    fore = soft((girth(8, 8, 9)+girth(12, 12, 13))/2/FORE, .3, .62); up = soft((girth(7, 7, 8)+girth(11, 11, 12))/2/UPPER, .3, .66); trunk = F(1, 2, 3) > .5; y = J[3][1]+.04*s; m = trunk & (np.abs(C[:, 1]-y) < .06); wide = soft(np.ptp(C[m][:, 0])/CHEST[0], .5, .7); deep = soft(np.ptp(C[m][:, 2])/CHEST[1], .3, .7)
    for b in (9, 13): S[b] = [h[0], h[1], h[1]]
    for b in (8, 12): S[b] = [1, fore, fore]
    for b in (7, 11): S[b] = [1, up, up]
    for b in (1, 2, 3, 6, 10): S[b] = [wide, 1, deep]
    S[0] = [(1+wide)/2, 1, (1+deep)/2]; grip = max(.78, (h[0]*h[1]*h[1])**(1/3))
    for i, n in enumerate(names):
        if n in ('weapon', 'weapon2'): S[i] = [grip]*3
        if n.startswith('f_'): S[i] = list(S[9 if n[2] == 'l' else 13])          # fingers with bones of their own stay in step with the hand they grow from
    # the body stands so far behind the eyes that its front begins where hers does when you look down
    k = 1+(EYE/eye-1)*.65; own = np.isin(np.arange(len(names)), [i for i, n in enumerate(names) if i >= 22 and not n.startswith(('hair', 'nape', 'scalp', 'beard', 'braid', 'weapon', 'f_'))]); hide = W(4, 5, 7, 8, 9, 11, 12, 13)+W(*[i for i in range(22, len(names)) if not own[i]]) > .3; P = V.copy()
    q = np.zeros_like(V); tot = np.zeros(len(V))
    for b in (0, 1, 2, 3, 6, 10):          # as the game will draw it: every bone scales what hangs on it about its own joint, and the joints that follow move along
        at = J[b].copy(); c = b
        while par[c] >= 0: a = par[c]; at += (np.array(S.get(a, [1, 1, 1]))-1)*(J[c]-J[a]); c = a
        w = ((bi == b)*bw).sum(1); q += w[:, None]*(at+(V-J[b])*S[b]); tot += w
    P = q+(1-tot)[:, None]*V; P = P[~hide]*k; e = eye*k
    def need(half, deg): m = (np.abs(P[:, 0]) < half) & (P[:, 1] < e-.08); z = P[m, 2]-(e-P[m, 1])/np.tan(np.radians(deg)); return np.quantile(z, .997)
    back = float(np.clip(max(need(.06, 90.5), need(.20, 86.5)), .115, .27)); r = lambda v: round(float(v), 3)
    out = dict(k=r(k), back=r(back/s/k), s={int(b): [r(x) for x in v] for b, v in S.items() if min(v) < .995}); mine = o['meta'].get('own') or {}; out.update({a: b for a, b in mine.items() if a != 's'}); out['s'].update({int(a): b for a, b in (mine.get('s') or {}).items()}); return out
if __name__ == '__main__':
    import sys, pickle, os, paths as _P; D = os.environ.get('FROM', _P.OUT)
    for n in sys.argv[1:]: o = pickle.load(open(f'{D}/{n}.pkl', 'rb')); w = own(o); s = w['s']; print(n.ljust(9), 'size', w['k'], 'eyes', round(o['meta'].get('eye', 1.6)*o['size']*w['k'], 3), 'back', w['back'], 'hand', s.get(9, 1), 'forearm', s.get(8, [1, 1])[1], 'upper arm', s.get(7, [1, 1])[1], 'chest', s.get(3, 1), 'weapon', next((s[i][0] for i, m in enumerate(o['names']) if m == 'weapon' and i in s), 1))
