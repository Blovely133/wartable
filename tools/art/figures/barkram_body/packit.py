"""finds the largest measure in which all pieces of r/pieces.npz fit into the picture (packer.py). Runs with the python that has numba"""
import numpy as np, time; from packer import pack; t0 = time.time(); SIZE = 2048; z = np.load('r/pieces.npz'); U, F, lab, k = z['U'], z['F'], z['lab'], int(z['k']); e, f = U[F[:, 1]]-U[F[:, 0]], U[F[:, 2]]-U[F[:, 0]]; area = np.abs(e[:, 0]*f[:, 1]-e[:, 1]*f[:, 0]).sum()/2; lo, hi = SIZE*np.sqrt(.50/area), SIZE*np.sqrt(.92/area); best = None
for i in range(7):
    m = (lo+hi)/2 if i else SIZE*np.sqrt(.68/area); uv, q = pack(U, F, lab, k, m, SIZE); print(f'{m:.0f} points a metre, filled {area*m*m/SIZE**2:.3f}', f'fits, up to {q}' if uv is not None else f'does not (piece {q})', round(time.time()-t0, 1), flush=True)
    if uv is not None: best = (m, uv); lo = m*(SIZE/q if q < SIZE*.97 else 1)**.5
    else: hi = m
    if hi/lo < 1.012: break
np.savez('r/packed.npz', uv=best[1], m=best[0])
