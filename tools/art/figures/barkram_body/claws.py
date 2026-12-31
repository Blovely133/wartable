"""finds the tips of the claws of the generated hands: where smoothing draws the skin back most. tmp/claws.npz: tip, axis, for each claw"""
import numpy as np; from form import near, even
z = np.load('tmp/light.npz'); S, F, col = z['V'].astype(float), z['F'], z['col']; ax = np.abs(S[:, 0]); A = near(F, len(S)); sm = even(S, A, 60); d = np.linalg.norm(S-sm, axis=1); r, g, b = col.T; cool = (r-b)/np.maximum(r, .05) < .40; k = (ax > 1.75) & (S[:, 1] < 2.25) & (S[:, 1] > 1.15) & cool; ix = np.nonzero(k)[0]; ix = ix[np.argsort(-d[ix])]; tips = []
for i in ix:
    if d[i] < .035: break
    if any(np.linalg.norm(S[i]-t[:3]) < .17 for t in tips): continue
    n = np.nonzero((np.linalg.norm(S-S[i], axis=1) < .20) & cool & (ax > 1.6))[0]; q = S[n]; c = q.mean(0); a = S[i]-c; a /= np.linalg.norm(a); t = (q-S[i])@a; w = [np.round(np.linalg.norm((q-S[i]-t[:, None]*a)[(t < -x) & (t > -x-.03)], axis=1).max() if ((t < -x) & (t > -x-.03)).any() else 0, 3) for x in (.02, .05, .08, .11, .14)]; tips.append(np.r_[S[i], a]); print(len(tips)-1, 'tip', S[i].round(3), 'axis', a.round(2), 'drawn back', d[i].round(3), 'radius behind the tip', [float(x) for x in w], 'colour', col[i].round(2))
np.savez('tmp/claws.npz', tips=np.array(tips))
