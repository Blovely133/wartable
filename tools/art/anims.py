"""The motion set. Library clips (CC0) for locomotion and swordplay; everything weapon-specific is keyed here:
a few poses of hips, spine, hands and feet are splined through time and solved with inverse kinematics every frame."""
import paths as _P
from rig import *
import json, pickle
FPS = 30
A1 = Rig(C+'/ual1/UAL1_Standard.glb'); A2 = Rig(C+'/ual2/UAL2_Standard.glb'); LIB = {**A1.clips(FPS), **A2.clips(FPS)}; J = joints(A1).astype(float); I_ = IDX
def frame3(a, n): a = a/np.linalg.norm(a); n = n-a*(n@a); n = n/np.linalg.norm(n); return np.stack([a, n, np.cross(a, n)], 1)
def m2q(M):
    t = np.trace(M)
    if t > 0: s = np.sqrt(t+1)*2; q = [(M[2, 1]-M[1, 2])/s, (M[0, 2]-M[2, 0])/s, (M[1, 0]-M[0, 1])/s, s/4]
    else:
        i = int(np.argmax(np.diag(M))); j, k = (i+1) % 3, (i+2) % 3; s = np.sqrt(max(1e-12, 1+M[i, i]-M[j, j]-M[k, k]))*2; q = [0]*4; q[i] = s/4; q[3] = (M[k, j]-M[j, k])/s; q[j] = (M[j, i]+M[i, j])/s; q[k] = (M[k, i]+M[i, k])/s
    return qnorm(np.array(q, float))
def eul(yaw=0, pitch=0, roll=0):
    """yaw left, pitch forward/down, roll towards the character's right"""
    return qmul(qmul(aa((0, 1, 0), yaw), aa((1, 0, 0), pitch)), aa((0, 0, 1), roll))
OWN = False          # True while a beast with joints of its own is worked out: its bones are not quite straight at rest, and that is taken into account
def limb(S, T, l1, l2, pole, a0, n0, b0=None):
    d = T-S; L = np.linalg.norm(d); L2 = np.clip(L, abs(l1-l2)+.01, (l1+l2)*.9985); u = d/max(L, 1e-6); T = S+u*L2; p = pole-u*(pole@u); p /= max(np.linalg.norm(p), 1e-6); c = (l1*l1+L2*L2-l2*l2)/(2*l1*L2); E = S+u*l1*c+p*l1*np.sqrt(max(0, 1-c*c)); n = np.cross(E-S, T-E)
    if np.linalg.norm(n) < 1e-5: n = np.cross(-p, u)
    R0 = frame3(np.array(a0, float), np.array(n0, float)); R1 = R0 if b0 is None else frame3(np.array(b0, float), np.array(n0, float)); return m2q(frame3(E-S, n)@R0.T), m2q(frame3(T-E, n)@R1.T), T
def arm(D, P, s, T, pole, grip=None, fing=None, clav=(0, 0), twist=.55):
    """turns one arm so the hand lands on T; grip = where the thumb side of the fist points"""
    k = 'lr'.index(s); sg = 1 if s == 'l' else -1; ci, ui, li, hi = (I_[f'{b}_{s}'] for b in ('clavicle', 'upperarm', 'lowerarm', 'hand')); sp = I_['spine_03']; cq = qmul(aa((0, 0, 1), sg*clav[0]), aa((0, 1, 0), -sg*clav[1])); D[ci] = qmul(D[sp], cq); P[ci] = P[sp]+qrot(D[sp], J[ci]-J[sp]); P[ui] = P[ci]+qrot(D[ci], J[ui]-J[ci]); l1 = np.linalg.norm(J[li]-J[ui]); l2 = np.linalg.norm(J[hi]-J[li]); D[ui], D[li], T = limb(P[ui], np.asarray(T, float), l1, l2, np.asarray(pole, float), *((J[li]-J[ui], (0, -sg, 0), J[hi]-J[li]) if OWN else ((sg, 0, 0), (0, -sg, 0)))); P[li] = P[ui]+qrot(D[ui], J[li]-J[ui]); P[hi] = P[li]+qrot(D[li], J[hi]-J[li]); fa = (P[hi]-P[li])/l2
    if grip is None: D[hi] = D[li].copy(); return
    g = np.asarray(grip, float); g = g/np.linalg.norm(g); f = np.asarray(fing, float) if fing is not None else fa; f = f-g*(f@g); f = f/max(np.linalg.norm(f), 1e-6); D[hi] = m2q(np.stack([f, g, np.cross(f, g)], 1)@np.stack([[sg, 0, 0], [0, 0, 1], np.cross([sg, 0, 0], [0, 0, 1])], 1).T); r = qmul(D[hi], qinv(D[li])); w = r[:3]@fa; t = 2*np.arctan2(w, r[3]); t = (t+np.pi) % (2*np.pi)-np.pi; D[li] = qmul(aa(fa, np.degrees(t)*twist), D[li])
def leg(D, P, s, T, yaw, pitch, pole):
    ti, ci, fi, bi = (I_[f'{b}_{s}'] for b in ('thigh', 'calf', 'foot', 'ball')); pv = I_['pelvis']; P[ti] = P[pv]+qrot(D[pv], J[ti]-J[pv]); l1 = np.linalg.norm(J[ci]-J[ti]); l2 = np.linalg.norm(J[fi]-J[ci]); D[ti], D[ci], T = limb(P[ti], np.asarray(T, float), l1, l2, np.asarray(pole, float), *((J[ci]-J[ti], (1, 0, 0), J[fi]-J[ci]) if OWN else ((0, -1, 0), (1, 0, 0)))); P[ci] = P[ti]+qrot(D[ti], J[ci]-J[ti]); P[fi] = P[ci]+qrot(D[ci], J[fi]-J[ci]); D[fi] = eul(yaw, pitch); D[bi] = eul(yaw, max(0, 0)); P[bi] = P[fi]+qrot(D[fi], J[bi]-J[fi])
KEYS = dict(hip=3, hr=3, sp=3, nk=3, rh=3, rg=3, rp=3, rc=2, lh=3, lg=3, lp=3, lc=2, rf=3, rfr=2, lf=3, lfr=2, two=1, rk=3, lk=3, rw=3, lw=3)
STAND = dict(hip=(0, -.012, 0), hr=(0, 0, 0), sp=(0, 0, 0), nk=(0, 0, 0), rh=(-.27, .88, .06), rg=(0, .1, 1), rp=(-.5, -.3, -1), rc=(0, 0), lh=(.27, .88, .06), lg=(0, .1, 1), lp=(.5, -.3, -1), lc=(0, 0), rf=(-.12, .10, -.09), rfr=(-14, 0), lf=(.12, .10, .03), lfr=(10, 0), two=0, rk=(-.12, 0, 1), lk=(.12, 0, 1), rw=(0, 0, 0), lw=(0, 0, 0))          # rw, lw: where the fingers point. Nowhere: straight on from the forearm
def vec(d): return np.concatenate([np.atleast_1d(np.array(d[k], float)) for k in KEYS])
def split(v):
    out = {}; i = 0
    for k, n in KEYS.items(): out[k] = v[i:i+n]; i += n
    return out
def solve(p, loop_t=0.):
    D = np.zeros((NB, 4)); D[:, 3] = 1; P = J.copy(); D[0] = eul(*p['hr']); P[0] = J[0]+p['hip']; 
    for i, b in enumerate(('spine_01', 'spine_02', 'spine_03')): q = I_[b]; w = (.30, .34, .36)[i]; D[q] = qmul(D[PARI[q]], eul(*(p['sp']*w))); P[q] = P[PARI[q]]+qrot(D[PARI[q]], J[q]-J[PARI[q]])
    for i, b in enumerate(('neck_01', 'Head')): q = I_[b]; w = (.4, .6)[i]; D[q] = qmul(D[PARI[q]], eul(*(p['nk']*w))); P[q] = P[PARI[q]]+qrot(D[PARI[q]], J[q]-J[PARI[q]])
    way = lambda v: v if abs(v).sum() > .01 else None; arm(D, P, 'r', p['rh'], p['rp'], p['rg'], way(p['rw']), p['rc']); two = float(p['two'][0])
    if abs(two) > .01: g = p['rg']/np.linalg.norm(p['rg']); lh = P[I_['hand_r']]+g*two+np.array([.03, 0, .0]); arm(D, P, 'l', lh, p['lp'], g, None, p['lc'])
    else: arm(D, P, 'l', p['lh'], p['lp'], p['lg'], way(p['lw']), p['lc'])
    leg(D, P, 'r', p['rf'], p['rfr'][0], p['rfr'][1], p['rk']); leg(D, P, 'l', p['lf'], p['lfr'][0], p['lfr'][1], p['lk'])
    L = D.copy()
    for i in range(NB):
        if PARI[i] >= 0: L[i] = qmul(qinv(D[PARI[i]]), D[i])
    return L, P[0]-J[0]
def tidy(L):
    L = np.array(L)
    for k in range(1, len(L)): f = (L[k]*L[k-1]).sum(-1) < 0; L[k][f] *= -1
    return qnorm(L)
def keyed(keys, loop=False, base=STAND, hit=None, tension=.5):
    """keys: [(time, {changes})]; each key starts from the previous one. '=' True holds still through the key."""
    cur = {k: np.atleast_1d(np.array(v, float)) for k, v in base.items()}; T = []; V = []; H = []
    for t, d in keys: d = dict(d); h = d.pop('hold', False); cur = {**cur, **{k: np.atleast_1d(np.array(v, float)) for k, v in d.items()}}; T.append(t); V.append(vec(cur)); H.append(h)
    if loop: V[-1] = V[0]
    T = np.array(T, float); V = np.array(V); n = len(T); M = np.zeros_like(V)
    for i in range(n):
        if H[i]: continue
        a, b = (i-1, i+1); 
        if loop and n > 2: ta = T[a] if a >= 0 else T[-2]-T[-1]+T[0]; va = V[a] if a >= 0 else V[-2]; tb = T[b] if b < n else T[-1]+T[1]-T[0]; vb = V[b] if b < n else V[1]
        elif i in (0, n-1): continue
        else: ta, va, tb, vb = T[a], V[a], T[b], V[b]
        s0 = (V[i]-va)/max(T[i]-ta, 1e-4); s1 = (vb-V[i])/max(tb-T[i], 1e-4); w = (T[i]-ta)/max(tb-ta, 1e-4); m = s0*(1-w)+s1*w; M[i] = np.where(s0*s1 <= 0, m*.35, np.sign(m)*np.minimum(np.abs(m), 3*np.minimum(np.abs(s0), np.abs(s1))+.0))*(2*(1-tension))
    N = max(2, int(round(T[-1]*FPS))+1); L = []; h = []
    for t in np.linspace(0, T[-1], N):
        i = int(np.clip(np.searchsorted(T, t, 'right')-1, 0, n-2)); dt = T[i+1]-T[i]; x = (t-T[i])/dt; v = (2*x**3-3*x**2+1)*V[i]+(x**3-2*x**2+x)*dt*M[i]+(-2*x**3+3*x**2)*V[i+1]+(x**3-x**2)*dt*M[i+1]; l, o = solve(split(v)); L.append(l); h.append(o)
    return tidy(L), np.array(h)
def cut(name, a=0, b=None, rate=1.): L, h = LIB[name]; b = len(L)/FPS if b is None else b; i, j = int(a*FPS), min(len(L)-1, int(round(b*FPS))); n = max(2, int(round((j-i)/rate))+1); x = np.linspace(i, j, n); k = np.minimum(x.astype(int), len(L)-2); f = x-k; return tidy(slerp(L[k], L[k+1], np.repeat(f[:, None], NB, 1))), h[k]+(h[k+1]-h[k])*f[:, None]
def join(*cs, blend=4):
    L, h = cs[0]
    for M, g in cs[1:]:
        n = min(blend, len(L), len(M)); w = (np.arange(n)+1)/(n+1); m = slerp(L[-n:], M[:n], np.repeat(w[:, None], NB, 1)); q = h[-n:]*(1-w[:, None])+g[:n]*w[:, None]; L = np.concatenate([L[:-n], m, M[n:]]); h = np.concatenate([h[:-n], q, g[n:]])
    return tidy(L), h
def carry(clip, r=None, l=None, lean=(0, 0, 0), hip=(0, 0, 0), sway=1., both=None):
    """re-aims the arms of a library clip. r, l: dict(pos, grip, pole, sw) in chest space, so the weapon rides with the body"""
    L, h = clip; O = []; ho = []
    for f in range(len(L)):
        l_ = L[f].copy(); 
        for i, b in enumerate(('spine_01', 'spine_02', 'spine_03')): l_[I_[b]] = qmul(l_[I_[b]], eul(*(np.array(lean)*(.3, .34, .36)[i])))
        q = eul(*(-np.array(lean)*.8)); l_[I_['neck_01']] = qmul(q, l_[I_['neck_01']]); D, P = fk(l_, h[f]+np.array(hip), J); sp = I_['spine_03']; ph = 2*np.pi*f/max(1, len(L)-1)
        # follow the chest only partly, so the weapon stays calm while the body works
        fw = qrot(D[sp], np.array([0, 0, 1.])); yaw = np.arctan2(fw[0], fw[2])*.5*sway; B = aa((0, 1, 0), np.degrees(yaw))
        for s, a in (('r', r), ('l', l)):
            if a is None: continue
            k = a.get('sw', (0, 0, 0)); off = np.array([k[0]*np.sin(ph), k[1]*np.cos(2*ph), k[2]*np.sin(ph)]); T = P[sp]+qrot(B, np.array(a['pos'], float)-J[sp]+off); g = qrot(B, np.array(a['grip'], float)+np.array(a.get('gs', (0, 0, 0)))*np.sin(ph)); arm(D, P, s, T, qrot(B, np.array(a.get('pole', (-.5 if s == 'r' else .5, -.6, -.8)), float)), g, None, a.get('clav', (0, 0)))
        if both: g = qrot(D[I_['hand_r']], np.array([0, 0, 1.])); arm(D, P, 'l', P[I_['hand_r']]+g*both, np.array([.6, -.5, -.3]), g, None, (0, 8))
        M = D.copy()
        for i in range(NB):
            if PARI[i] >= 0: M[i] = qmul(qinv(D[PARI[i]]), D[i])
        O.append(M); ho.append(P[0]-J[0])
    return tidy(O), np.array(ho)
CL = {}; META = {}
def add(name, c, loop=False, hit=0., speed=0.): CL[name] = c; META[name] = dict(loop=loop, hit=round(hit, 3), speed=speed, len=round((len(c[0])-1)/FPS, 3))
# ---------------------------------------------------------------- shared
JOG, SPR, WLK = cut('Jog_Fwd_Loop'), cut('Sprint_Loop'), cut('Walk_Loop')
add('idle', cut('Idle_Loop'), True); add('death', cut('Death01', .10, 2.1)); add('hit', cut('Hit_Chest'), False); add('roll', cut('Roll', .10, 1.28, 1.9)); add('kneel', cut('Fixing_Kneeling', 1.1, 3.9), True); add('win', cut('Yes', .2, 2.3), True); add('dance', cut('Dance_Loop'), True)
add('stun', keyed([(0, dict(hip=(.015, -.075, -.01), hr=(4, 4, 3), sp=(6, 18, 5), nk=(8, 26, 10), rh=(-.25, .80, .14), lh=(.25, .82, .12), rf=(-.14, .10, -.12), lf=(.13, .10, .06))), (.45, dict(hip=(.0, -.085, .015), hr=(0, 6, 0), sp=(-2, 23, -3), nk=(-4, 32, -4), rh=(-.23, .78, .20), lh=(.27, .80, .17))), (.9, dict(hip=(-.018, -.072, 0), hr=(-4, 3, -3), sp=(-6, 17, -6), nk=(-9, 24, -11), rh=(-.27, .82, .12), lh=(.23, .80, .14))), (1.35, dict(hip=(0, -.085, -.02), hr=(0, 5, 0), sp=(2, 21, 3), nk=(4, 30, 4), rh=(-.24, .79, .10), lh=(.25, .81, .07))), (1.8, {})], True), True)
# ---------------------------------------------------------------- staff
SI = dict(hip=(.028, -.018, 0), hr=(-14, 0, 2.5), sp=(10, 2, -3), nk=(6, 2, 1), rh=(-.36, 1.13, .20), rg=(.05, 1, .10), rp=(-.6, -.6, -.5), lh=(.30, .93, .02), lg=(-.25, .15, 1), lp=(.8, .1, -.8), rf=(-.17, .10, -.02), rfr=(-32, 0), lf=(.09, .10, .035), lfr=(4, 0))
up = lambda d, **k: {**d, **k}
add('staff_idle', keyed([(0, SI), (1.4, dict(hip=(.024, -.026, .004), sp=(9, 4.2, -2.4), nk=(8, .5, 2), rh=(-.36, 1.118, .20), rg=(.03, 1, .11), lh=(.308, .925, .03))), (2.8, {})], True), True)
Ra = dict(pos=(-.30, 1.14, .17), grip=(.10, .80, .62), pole=(-.8, -.5, -.6), sw=(.012, .014, .035), gs=(0, .03, .05)); add('staff_run', carry(JOG, r=Ra), True, speed=3.9); add('staff_sprint', carry(SPR, r=up(Ra, grip=(.1, .45, .9), pos=(-.31, 1.08, .14))), True, speed=6.4)
add('staff_atkA', keyed([(0, SI), (.15, dict(hip=(-.02, -.03, -.045), hr=(-30, -2, 2), sp=(-22, -4, 2), nk=(34, 2, 0), rh=(-.42, 1.33, -.10), rg=(.10, .92, -.38), rp=(-1, -.2, -.6), rc=(10, -14), lh=(.16, 1.22, .40), lg=(-.4, .8, .3))), (.32, dict(hip=(.035, -.05, .085), hr=(14, 5, -1), sp=(26, 8, -3), nk=(-26, -4, 0), rh=(-.10, 1.34, .60), rg=(.04, .42, .90), rp=(-.7, -.8, -.1), rc=(4, 20), lh=(.36, 1.02, -.12), lg=(-.1, .2, 1), lf=(.11, .10, .13))), (.43, dict(hip=(.03, -.045, .075), rh=(-.10, 1.30, .575), rg=(.05, .47, .88), sp=(23, 7, -3))), (.80, dict(SI))]), False, .32)
add('staff_atkB', keyed([(0, SI), (.14, dict(hip=(.03, -.03, -.03), hr=(16, 0, -1), sp=(30, 0, 3), nk=(-32, 2, 0), rh=(.02, 1.26, .34), rg=(.70, .70, -.12), rp=(-.6, -.9, .2), rc=(2, 24), lh=(.36, 1.0, .0))), (.32, dict(hip=(-.02, -.05, .06), hr=(-22, 5, 1), sp=(-30, 7, -2), nk=(40, -2, 0), rh=(-.46, 1.22, .42), rg=(-.52, .36, .78), rp=(-1, -.4, -.4), rc=(2, -6), lh=(.20, 1.14, .36), lg=(-.6, .7, .3))), (.44, dict(rh=(-.52, 1.16, .30), rg=(-.70, .30, .60), sp=(-34, 6, -2))), (.82, dict(SI))]), False, .32)
add('staff_castF', keyed([(0, SI), (.07, dict(hip=(0, -.03, -.03), sp=(-14, -4, 0), rh=(-.36, 1.30, .10), rg=(.1, .95, .1), lh=(.18, 1.22, .30), lg=(-.6, .7, .2))), (.17, dict(hip=(.03, -.07, .10), hr=(4, 5, 0), sp=(10, 11, 0), nk=(-6, -8, 0), rh=(-.16, 1.38, .60), rg=(.02, .30, .95), rc=(6, 16), lh=(.16, 1.42, .58), lg=(-.75, .65, .0), lc=(6, 16), lf=(.12, .10, .15))), (.36, dict(rh=(-.16, 1.37, .575), lh=(.17, 1.41, .55), hip=(.028, -.066, .09), hold=True)), (.72, dict(SI))]), False, .16)
add('staff_castUp', keyed([(0, SI), (.09, dict(hip=(0, -.05, -.01), sp=(0, 8, 0), rh=(-.32, 1.10, .28), lh=(.24, 1.05, .22))), (.18, dict(hip=(0, .02, -.02), hr=(-6, -2, 0), sp=(4, -13, 0), nk=(2, -14, 0), rh=(-.24, 1.92, .12), rg=(.06, 1, .06), rp=(-1, -.1, -.4), rc=(26, 0), lh=(.42, 1.58, .16), lg=(-.6, .7, .3), lp=(.9, -.5, -.3), lc=(16, 0))), (.40, dict(rh=(-.24, 1.90, .12), sp=(4, -11, 0), hold=True)), (.56, dict(hip=(.02, -.06, .05), sp=(4, 12, 0), nk=(-2, -6, 0), rh=(-.24, 1.18, .42), rg=(.03, 1, .16), lh=(.34, 1.05, .16))), (.92, dict(SI))]), False, .16)
add('staff_scream', keyed([(0, SI), (.07, dict(hip=(0, -.02, -.07), hr=(-4, -5, 0), sp=(0, -16, 0), nk=(0, -18, 0), rh=(-.30, 1.30, .22), lh=(.28, 1.32, .22), lg=(-.6, .6, .3))), (.16, dict(hip=(0, -.10, .09), hr=(-4, 12, 0), sp=(0, 24, 0), nk=(0, -34, 0), rh=(-.52, 1.02, -.26), rg=(-.35, .75, -.4), rp=(-.5, .1, -1), rc=(4, -20), lh=(.52, 1.02, -.26), lg=(.3, .4, -.7), lp=(.5, .1, -1), lc=(4, -20), lf=(.13, .10, .16), rf=(-.18, .10, -.14))), (.42, dict(hip=(0, -.105, .10), sp=(0, 26, 0), nk=(0, -36, 0), rh=(-.54, 1.05, -.24), lh=(.54, 1.05, -.24), hold=True)), (.82, dict(SI))]), False, .16)
add('staff_ult', keyed([(0, SI), (.08, dict(hip=(0, -.06, 0), sp=(0, 12, 0), rh=(-.26, 1.10, .26), lh=(.24, 1.08, .26))), (.18, dict(hip=(0, .10, .0), hr=(0, -4, 0), sp=(0, -20, 0), nk=(0, -12, 0), rh=(-.44, 1.82, .16), rg=(-.10, 1, .12), rp=(-1, -.4, -.3), rc=(24, -6), lh=(.44, 1.80, .16), lg=(.3, .9, .2), lp=(1, -.4, -.3), lc=(24, -6), rf=(-.10, .17, -.10), rfr=(-6, 30), lf=(.10, .20, .02), lfr=(6, 34))), (.60, dict(hip=(0, .13, .0), rh=(-.47, 1.80, .13), lh=(.47, 1.78, .13), sp=(0, -23, 0))), (.78, dict(hip=(0, -.09, .06), sp=(0, 14, 0), nk=(0, -10, 0), rh=(-.34, 1.12, .34), lh=(.36, 1.02, .22), rf=(-.17, .10, -.02), rfr=(-32, 0), lf=(.09, .10, .035), lfr=(4, 0))), (1.15, dict(SI))]), False, .16)
add('staff_blink', keyed([(0, SI), (.06, dict(hip=(0, -.12, 0), hr=(40, 6, 0), sp=(20, 14, 0), rh=(-.10, 1.05, .30), lh=(.12, 1.10, .30), rg=(.4, .9, .1))), (.20, dict(hip=(0, -.05, .02), hr=(-10, 0, 0), sp=(-14, -4, 0), rh=(-.48, 1.24, .18), rg=(-.35, .9, .2), lh=(.50, 1.18, .14), lg=(.2, .5, .6))), (.55, dict(SI))]), False, .10)
add('staff_recall', keyed([(0, dict(hip=(0, .02, 0), hr=(0, 0, 0), sp=(0, -5, 0), nk=(0, 6, 0), rh=(-.20, 1.22, .36), rg=(0, 1, .05), lh=(.20, 1.24, .34), lg=(-.5, .8, .2), rf=(-.10, .12, -.06), rfr=(-8, 16), lf=(.10, .13, .0), lfr=(8, 18))), (.7, dict(hip=(0, .06, 0), sp=(0, -8, 0), rh=(-.22, 1.26, .36), lh=(.22, 1.28, .34))), (1.4, {})], True), True)
# ---------------------------------------------------------------- throwing dagger
KI = dict(hip=(.030, -.022, 0), hr=(-18, 0, 3), sp=(13, 1.5, -4), nk=(6, 1, 2), rh=(-.33, 1.055, .235), rg=(.30, .46, .84), rp=(-.9, -.35, -.7), rc=(0, 0), lh=(.262, 1.015, .005), lg=(-.45, -.25, .85), lp=(1, .15, -.55), lc=(0, 0), rf=(-.17, .10, -.02), rfr=(-32, 0), lf=(.09, .10, .035), lfr=(4, 0))
add('kn_idle', keyed([(0, KI), (1.3, dict(hip=(.026, -.031, .004), sp=(12, 3.6, -3.2), nk=(9, -.5, 3), rh=(-.33, 1.038, .245), rg=(.24, .52, .82), lh=(.268, 1.006, .010))), (2.1, dict(rh=(-.322, 1.046, .250), rg=(.40, .40, .82))), (2.8, {})], True), True)
Kr = dict(pos=(-.285, 1.09, .06), grip=(.16, .22, .96), pole=(-.8, -.2, -.9), sw=(.018, .014, .105), gs=(.03, .05, 0)); Kl = dict(pos=(.285, 1.07, .04), grip=(-.16, .12, .98), pole=(.8, -.2, -.9), sw=(-.018, .014, -.125))
add('kn_run', carry(JOG, r=Kr, l=Kl), True, speed=3.9); add('kn_sprint', carry(SPR, r=up(Kr, pos=(-.29, 1.06, -.02), grip=(.10, -.10, .99)), l=up(Kl, pos=(.29, 1.06, -.02))), True, speed=6.4)
add('kn_atkA', keyed([(0, KI), (.09, dict(hip=(-.01, -.03, -.03), hr=(-32, -1, 2), sp=(-14, -4, 2), nk=(26, 2, 0), rh=(-.42, 1.40, .02), rg=(.12, .72, -.30), rp=(-1, .1, -.5), rc=(10, -10), lh=(.20, 1.30, .40), lg=(-.5, .75, .2), lp=(.8, -.6, 0))), (.17, dict(hip=(-.025, -.035, -.06), hr=(-44, -3, 2), sp=(-30, -9, 3), nk=(54, 4, 0), rh=(-.33, 1.66, -.13), rg=(.05, .20, -.97), rp=(-1, .35, -.35), rc=(18, -16), lh=(.12, 1.40, .52), lf=(.11, .10, .09))), (.32, dict(hip=(.045, -.065, .125), hr=(16, 7, -1), sp=(28, 15, -3), nk=(-30, -12, 0), rh=(-.07, 1.45, .64), rg=(.02, .02, 1), rp=(-.8, -.4, -.2), rc=(8, 24), lh=(.37, 1.04, -.12), lg=(-.1, .1, 1), lp=(.8, 0, -.8), lf=(.115, .10, .18))), (.41, dict(hip=(.045, -.075, .12), rh=(.09, 1.13, .53), rg=(.32, -.62, .72), rp=(-.8, .1, -.1), sp=(35, 20, -4), nk=(-36, -16, 0))), (.58, dict(hip=(.02, -.04, .04), hr=(0, 2, 1), sp=(14, 6, -3), nk=(-6, -2, 0), rh=(-.30, .99, .02), rg=(.10, -.10, .99), rp=(-1, 0, -.7), rc=(0, 0), lh=(.30, 1.0, .0), lf=(.10, .10, .09))), (.86, dict(KI))]), False, .32)
add('kn_atkB', keyed([(0, KI), (.15, dict(hip=(.03, -.045, -.03), hr=(22, 0, -2), sp=(34, 2, 3), nk=(-40, 2, 0), rh=(.15, 1.42, .20), rg=(.70, .30, -.62), rp=(-.5, -.8, .35), rc=(6, 28), lh=(.36, 1.02, -.02), lg=(0, 0, 1))), (.32, dict(hip=(-.02, -.055, .085), hr=(-22, 5, 1), sp=(-24, 7, -2), nk=(36, -4, 0), rh=(-.37, 1.42, .56), rg=(-.20, .04, .98), rp=(-1, -.35, -.35), rc=(6, -2), lh=(.22, 1.12, .30), lg=(-.6, .5, .5), lf=(.10, .10, .13))), (.41, dict(rh=(-.61, 1.32, .24), rg=(-.82, .12, .52), sp=(-34, 6, -2), nk=(46, -4, 0))), (.58, dict(hip=(.01, -.03, .03), hr=(-18, 1, 2), sp=(-4, 3, -3), nk=(18, 0, 1), rh=(-.34, 1.0, .03), rg=(.10, -.10, .99), rp=(-1, 0, -.7), lh=(.27, 1.02, .05))), (.86, dict(KI))]), False, .32)
add('kn_castF', keyed([(0, KI), (.07, dict(hip=(-.01, -.07, -.05), hr=(-34, 2, 1), sp=(-20, 8, 2), nk=(40, -8, 0), rh=(-.40, .98, -.24), rg=(-.10, -.55, -.80), rp=(-1, .2, .1), rc=(0, -12), lh=(.20, 1.26, .42), lg=(-.6, .7, .2))), (.17, dict(hip=(.03, -.09, .11), hr=(8, 7, 0), sp=(16, 10, -2), nk=(-14, -10, 0), rh=(-.13, 1.30, .63), rg=(0, .22, .97), rp=(-.8, -.6, 0), rc=(6, 20), lh=(.36, 1.08, -.08), lg=(0, .1, 1), lf=(.12, .10, .17))), (.34, dict(rh=(-.13, 1.36, .61), rg=(0, .40, .91), hold=True)), (.74, dict(KI))]), False, .16)
add('kn_blink', keyed([(0, KI), (.06, dict(hip=(0, -.12, 0), hr=(40, 6, 0), sp=(20, 14, 0), nk=(-20, -4, 0), rh=(.02, 1.20, .32), rg=(.85, .45, .2), rp=(-.8, -.6, .2), lh=(-.02, 1.26, .34), lg=(-.85, .45, .2), lp=(.8, -.6, .2))), (.20, dict(hip=(0, -.05, .02), hr=(-14, 0, 0), sp=(-14, -5, 0), nk=(14, -4, 0), rh=(-.56, 1.28, .14), rg=(-.70, .25, .66), rp=(-.8, -.5, -.6), lh=(.55, 1.26, .12), lg=(.55, .45, .6), lp=(.8, -.5, -.6))), (.36, dict(hold=True)), (.66, dict(KI))]), False, .10)
add('kn_scream', keyed([(0, KI), (.07, dict(hip=(0, -.02, -.07), hr=(-4, -5, 0), sp=(0, -16, 0), nk=(0, -18, 0), rh=(-.30, 1.30, .22), lh=(.28, 1.32, .22), lg=(-.6, .6, .3))), (.16, dict(hip=(0, -.10, .09), hr=(-4, 12, 0), sp=(0, 24, 0), nk=(0, -34, 0), rh=(-.52, 1.02, -.26), rg=(-.35, .75, -.4), rp=(-.5, .1, -1), rc=(4, -20), lh=(.52, 1.02, -.26), lg=(.3, .4, -.7), lp=(.5, .1, -1), lc=(4, -20), lf=(.13, .10, .16), rf=(-.18, .10, -.14))), (.42, dict(hip=(0, -.105, .10), sp=(0, 26, 0), nk=(0, -36, 0), rh=(-.54, 1.05, -.24), lh=(.54, 1.05, -.24), hold=True)), (.82, dict(KI))]), False, .16)
add('kn_ult', keyed([(0, KI), (.08, dict(hip=(0, -.06, 0), sp=(0, 12, 0), rh=(-.26, 1.10, .26), lh=(.24, 1.08, .26))), (.18, dict(hip=(0, .10, .0), hr=(0, -4, 0), sp=(0, -20, 0), nk=(0, -12, 0), rh=(-.44, 1.82, .16), rg=(-.10, 1, .12), rp=(-1, -.4, -.3), rc=(24, -6), lh=(.44, 1.80, .16), lg=(.3, .9, .2), lp=(1, -.4, -.3), lc=(24, -6), rf=(-.10, .17, -.10), rfr=(-6, 30), lf=(.10, .20, .02), lfr=(6, 34))), (.60, dict(hip=(0, .13, .0), rh=(-.47, 1.80, .13), lh=(.47, 1.78, .13), sp=(0, -23, 0))), (.78, dict(hip=(0, -.09, .06), sp=(0, 14, 0), nk=(0, -10, 0), rh=(-.34, 1.12, .34), lh=(.36, 1.02, .22), rf=(-.17, .10, -.02), rfr=(-32, 0), lf=(.09, .10, .035), lfr=(4, 0))), (1.15, dict(KI))]), False, .16)
add('kn_castUp', keyed([(0, KI), (.09, dict(hip=(0, -.05, -.01), sp=(0, 8, 0), rh=(-.32, 1.10, .28), lh=(.24, 1.05, .22))), (.18, dict(hip=(0, .02, -.02), hr=(-6, -2, 0), sp=(4, -13, 0), nk=(2, -14, 0), rh=(-.24, 1.92, .12), rg=(.06, 1, .06), rp=(-1, -.1, -.4), rc=(26, 0), lh=(.42, 1.58, .16), lg=(-.6, .7, .3), lp=(.9, -.5, -.3), lc=(16, 0))), (.40, dict(rh=(-.24, 1.90, .12), sp=(4, -11, 0), hold=True)), (.56, dict(hip=(.02, -.06, .05), sp=(4, 12, 0), nk=(-2, -6, 0), rh=(-.24, 1.18, .42), rg=(.03, 1, .16), lh=(.34, 1.05, .16))), (.92, dict(KI))]), False, .16)
# ---------------------------------------------------------------- bow
BI = dict(hip=(-.02, -.018, 0), hr=(-24, 0, -2), sp=(12, 2, 2), nk=(12, 2, 0), rh=(-.26, .95, .10), rg=(.3, .1, 1), rp=(-.8, .1, -.8), lh=(.33, 1.02, .22), lg=(-.18, .92, .36), lp=(.7, -.5, -.6), rf=(-.13, .10, -.10), rfr=(-40, 0), lf=(.12, .10, .06), lfr=(-6, 0))
add('bow_idle', keyed([(0, BI), (1.35, dict(hip=(-.016, -.026, .003), sp=(11, 4, 1.6), nk=(14, .6, 0), lh=(.33, 1.010, .225), rh=(-.262, .943, .11))), (2.7, {})], True), True)
La = dict(pos=(.27, 1.12, .20), grip=(-.42, .74, .52), pole=(.8, -.5, -.6), sw=(.012, .014, -.03), gs=(0, .03, .04)); add('bow_run', carry(JOG, l=La), True, speed=3.9); add('bow_sprint', carry(SPR, l=up(La, grip=(-.35, .5, .8))), True, speed=6.4)
DR = dict(hip=(-.01, -.045, 0), hr=(-58, 0, 0), sp=(-14, 0, 0), nk=(66, 2, 0), lh=(.075, 1.455, .585), lg=(-.10, .98, .06), lp=(.7, -.7, -.1), lc=(4, 6), rh=(-.02, 1.44, .40), rg=(0, .98, .2), rp=(-.9, .25, -.3), rc=(8, 10), rf=(-.10, .10, -.22), rfr=(-86, 0), lf=(.05, .10, .16), lfr=(-24, 0))
add('bow_atkA', keyed([(0, BI), (.12, DR), (.27, dict(rh=(-.135, 1.485, .015), rp=(-1, .35, -.4), rc=(10, -14), sp=(-19, -2, 0), nk=(70, 2, 0), hold=True)), (.32, dict(rh=(-.150, 1.485, -.005))), (.37, dict(rh=(-.31, 1.44, -.12), rg=(.5, .7, .4), lh=(.085, 1.44, .60), sp=(-22, -3, 0))), (.50, dict(rh=(-.32, 1.40, -.11), hold=True)), (.85, dict(BI))]), False, .32)
add('bow_atkB', keyed([(0, BI), (.11, up(DR, hip=(0, -.12, 0), rf=(-.12, .10, -.26), lf=(.06, .10, .20))), (.27, dict(rh=(-.135, 1.41, .015), lh=(.075, 1.40, .585), rp=(-1, .3, -.4), rc=(10, -14), sp=(-18, 2, 0), hold=True)), (.33, dict(rh=(-.15, 1.41, .0))), (.38, dict(rh=(-.34, 1.32, -.12), rg=(.5, .6, .5), sp=(-24, 0, 0))), (.52, dict(hold=True)), (.86, dict(BI))]), False, .32)
add('bow_castF', keyed([(0, BI), (.06, DR), (.14, dict(rh=(-.14, 1.485, .0), rp=(-1, .35, -.4), rc=(10, -14), sp=(-20, -3, 0))), (.18, dict(rh=(-.42, 1.44, -.14), rg=(.6, .6, .4), lh=(.09, 1.45, .62), hip=(-.01, -.06, -.03), sp=(-26, -6, 0))), (.42, dict(rh=(-.44, 1.42, -.12), hold=True)), (.80, dict(BI))]), False, .16)
add('bow_castUp', keyed([(0, BI), (.07, up(DR, lh=(.07, 1.78, .36), lg=(-.1, .62, -.74), rh=(-.02, 1.66, .26), nk=(62, -26, 0), sp=(-12, -14, 0))), (.15, dict(rh=(-.12, 1.44, -.02), rp=(-1, .1, -.3), rc=(8, -14))), (.19, dict(rh=(-.36, 1.36, -.16), rg=(.6, .6, .4))), (.48, dict(hold=True)), (.86, dict(BI))]), False, .16)
add('bow_buff', keyed([(0, BI), (.10, dict(hip=(0, -.09, 0), sp=(0, 14, 0), nk=(0, 6, 0), lh=(.20, 1.14, .30), rh=(-.12, 1.18, .30))), (.24, dict(hip=(0, 0, 0), hr=(-10, -2, 0), sp=(0, -10, 0), nk=(0, -10, 0), lh=(.42, 1.70, .20), lg=(-.2, .95, .1), lc=(18, 0), rh=(-.40, 1.06, -.05))), (.5, dict(hold=True)), (.86, dict(BI))]), False, .16)
# ---------------------------------------------------------------- two-handed maul
MI = dict(hip=(0, -.055, 0), hr=(-20, 1, 0), sp=(6, 6, 0), nk=(14, 0, 0), rh=(-.20, 1.00, .22), rg=(.52, .76, .30), rp=(-.9, -.3, -.6), rc=(0, 8), two=.36, lp=(.9, -.5, -.3), lc=(4, 10), rf=(-.22, .10, -.14), rfr=(-46, 0), lf=(.19, .10, .10), lfr=(6, 0))
add('maul_idle', keyed([(0, MI), (1.5, dict(hip=(.006, -.068, .004), sp=(5, 8.5, 0), nk=(15, -1.5, 0), rh=(-.20, .985, .225))), (3.0, {})], True), True)
add('maul_run', carry(JOG, r=dict(pos=(-.21, 1.24, .20), grip=(-.16, .72, -.66), pole=(-.8, -.6, -.2), sw=(.01, .016, .02), clav=(6, 6)), lean=(0, 6, 0), hip=(0, -.03, 0)), True, speed=3.8); add('maul_sprint', carry(SPR, r=dict(pos=(-.21, 1.22, .18), grip=(-.16, .66, -.72), pole=(-.8, -.6, -.2), sw=(.01, .016, .02), clav=(6, 6))), True, speed=6.2)
add('maul_atkA', keyed([(0, MI), (.17, dict(hip=(-.04, -.03, -.06), hr=(-46, -4, 0), sp=(-30, -8, 4), nk=(62, 4, 0), rh=(-.30, 1.52, -.10), rg=(-.10, .60, -.80), rp=(-1, .2, -.2), rc=(16, -10), two=.26, lc=(16, 16))), (.255, dict(hip=(0, -.06, .02), hr=(-14, 4, 0), sp=(0, 6, 0), nk=(16, -2, 0), rh=(-.14, 1.56, .30), rg=(.05, .85, .52))), (.32, dict(hip=(.05, -.16, .11), hr=(16, 12, 0), sp=(22, 24, 0), nk=(-24, -22, 0), rh=(-.05, 1.00, .56), rg=(.08, -.20, .98), rp=(-.9, -.1, -.4), rc=(-4, 20), lf=(.20, .10, .22))), (.40, dict(hip=(.05, -.175, .11), rh=(.02, .88, .50), rg=(.20, -.38, .90), sp=(27, 27, 0))), (.55, dict(hold=True)), (1.0, dict(MI))]), False, .32)
add('maul_atkB', keyed([(0, MI), (.17, dict(hip=(.05, -.07, -.03), hr=(26, 0, 0), sp=(44, 4, 0), nk=(-56, 0, 0), rh=(.20, 1.14, .20), rg=(.86, .30, -.42), rp=(-.4, -1, .2), rc=(0, 30), two=.24, lc=(4, -10))), (.32, dict(hip=(-.03, -.09, .06), hr=(-22, 6, 0), sp=(-26, 8, 0), nk=(40, -4, 0), rh=(-.30, 1.14, .52), rg=(-.32, .10, .94), rp=(-1, -.4, -.2), rc=(0, 6))), (.42, dict(hr=(-34, 6, 0), sp=(-42, 8, 0), rh=(-.52, 1.10, .22), rg=(-.92, .10, .34), nk=(62, -4, 0))), (.56, dict(hold=True)), (1.0, dict(MI))]), False, .32)
add('maul_slam', keyed([(0, MI), (.08, dict(hip=(0, .02, -.04), hr=(0, -6, 0), sp=(0, -18, 0), nk=(0, 6, 0), rh=(-.12, 1.88, .06), rg=(.02, .72, -.70), rp=(-1, .3, .2), rc=(26, 0), two=.22, lc=(26, 0))), (.17, dict(hip=(0, -.30, .10), hr=(0, 18, 0), sp=(0, 36, 0), nk=(0, -36, 0), rh=(-.09, .78, .50), rg=(.02, -.50, .86), rp=(-1, -.2, -.3), rc=(-6, 16), lc=(-6, 16), rf=(-.26, .10, -.10), lf=(.25, .10, .10))), (.24, dict(hip=(0, -.33, .10), rh=(-.09, .70, .48), rg=(.02, -.58, .80))), (.62, dict(hold=True)), (1.15, dict(MI))]), False, .17)
add('maul_wave', keyed([(0, MI), (.07, dict(hip=(-.03, -.04, -.04), hr=(-36, -2, 0), sp=(-26, -8, 0), nk=(52, 0, 0), rh=(-.34, 1.44, -.04), rg=(-.3, .62, -.72), rc=(12, -8), two=.24)), (.16, dict(hip=(.05, -.22, .14), hr=(18, 14, 0), sp=(24, 30, 0), nk=(-28, -28, 0), rh=(-.02, .74, .54), rg=(.10, -.42, .90), rp=(-.9, -.1, -.4), lf=(.20, .10, .26))), (.46, dict(hold=True)), (.95, dict(MI))]), False, .16)
add('maul_guard', keyed([(0, MI), (.12, dict(hip=(0, -.16, .02), hr=(0, 6, 0), sp=(0, 16, 0), nk=(0, -10, 0), rh=(-.30, 1.22, .36), rg=(.98, .12, .02), rp=(-1, -.7, 0), two=.50, lp=(1, -.7, 0))), (.45, dict(hip=(0, -.15, .02), hold=True)), (.85, dict(MI))]), False, .16)
add('charge', carry(cut('Sprint_Loop'), r=dict(pos=(-.24, 1.06, .02), grip=(-.25, .35, -.9), pole=(-.9, -.4, -.6)), l=dict(pos=(.10, 1.24, .34), grip=(-.9, .35, .1), pole=(.8, -.4, .3), clav=(6, 26)), lean=(-24, 22, 0), hip=(0, -.10, 0)), True, speed=6.)
# ---------------------------------------------------------------- twin daggers
DI = dict(hip=(0, -.115, 0), hr=(-26, 4, 0), sp=(8, 14, 0), nk=(18, -8, 0), rh=(-.33, .98, .10), rg=(.42, .22, .88), rp=(-.8, .1, -.9), lh=(.16, 1.12, .40), lg=(-.72, .28, .62), lp=(.8, -.6, -.3), lc=(0, 10), rf=(-.16, .10, -.23), rfr=(-52, 0), lf=(.15, .10, .15), lfr=(4, 0))
add('dag_idle', keyed([(0, DI), (1.1, dict(hip=(.008, -.13, .006), sp=(6, 16, 0), nk=(20, -10, 0), rh=(-.335, .965, .115), lh=(.165, 1.105, .405))), (2.2, {})], True), True)
add('dag_run', carry(JOG, r=dict(pos=(-.30, 1.02, -.10), grip=(-.25, -.35, -.92), pole=(-.6, .3, -1), sw=(.02, .012, .06)), l=dict(pos=(.30, 1.02, -.10), grip=(.25, -.35, -.92), pole=(.6, .3, -1), sw=(-.02, .012, -.06)), lean=(0, 16, 0), hip=(0, -.05, 0)), True, speed=4.1); add('dag_sprint', carry(SPR, r=dict(pos=(-.32, 1.10, -.22), grip=(-.25, -.1, -.95), pole=(-.6, .3, -1), sw=(.01, .012, .03)), l=dict(pos=(.32, 1.10, -.22), grip=(.25, -.1, -.95), pole=(.6, .3, -1), sw=(-.01, .012, -.03)), lean=(0, 12, 0)), True, speed=6.6)
add('dag_atkA', keyed([(0, DI), (.16, dict(hip=(-.03, -.09, -.05), hr=(-48, 0, 0), sp=(-26, 4, 0), nk=(66, 0, 0), rh=(-.44, 1.40, -.16), rg=(-.30, .80, -.40), rp=(-1, .1, -.4), rc=(8, -20), lh=(.22, 1.20, .34))), (.27, dict(hip=(.03, -.15, .09), hr=(6, 6, 0), sp=(16, 12, 0), nk=(-14, -10, 0), rh=(-.12, 1.30, .56), rg=(.30, .34, .88), rp=(-.9, -.3, .1), rc=(0, 20))), (.32, dict(hip=(.05, -.17, .13), hr=(20, 8, 0), sp=(30, 16, 0), nk=(-42, -14, 0), rh=(.18, 1.12, .50), rg=(.92, -.10, .34), lh=(.42, 1.02, -.02), lg=(.2, .2, .9), lf=(.16, .10, .26))), (.42, dict(rh=(.27, 1.02, .36), rg=(.94, -.24, .0), sp=(36, 17, 0), hold=True)), (.80, dict(DI))]), False, .30)
add('dag_atkB', keyed([(0, DI), (.15, dict(hip=(.03, -.09, -.05), hr=(34, 0, 0), sp=(26, 4, 0), nk=(-52, 0, 0), lh=(.46, 1.38, -.12), lg=(.30, .80, -.40), lp=(1, .1, -.4), lc=(8, -20), rh=(-.20, 1.16, .34), rg=(.6, .3, .7))), (.26, dict(hip=(-.02, -.15, .09), hr=(-12, 6, 0), sp=(-16, 12, 0), nk=(24, -10, 0), lh=(.12, 1.30, .56), lg=(-.30, .34, .88), lp=(.9, -.3, .1), lc=(0, 20))), (.32, dict(hip=(-.04, -.17, .12), hr=(-28, 8, 0), sp=(-30, 16, 0), nk=(50, -14, 0), lh=(-.18, 1.12, .48), lg=(-.92, -.10, .34), rh=(-.42, 1.0, -.04), rg=(-.2, .2, .9))), (.42, dict(lh=(-.27, 1.02, .34), lg=(-.94, -.24, 0), hold=True)), (.80, dict(DI))]), False, .30)
add('dag_stab', keyed([(0, DI), (.07, dict(hip=(0, -.06, -.06), sp=(0, -6, 0), nk=(0, 0, 0), hr=(-10, 0, 0), rh=(-.38, 1.62, .0), rg=(0, -.30, .95), rc=(18, -8), lh=(.38, 1.62, .0), lg=(0, -.30, .95), lc=(18, -8))), (.16, dict(hip=(0, -.20, .18), hr=(0, 16, 0), sp=(0, 28, 0), nk=(0, -30, 0), rh=(-.10, 1.10, .60), rg=(.10, -.52, .84), rp=(-1, .2, 0), rc=(0, 18), lh=(.10, 1.10, .60), lg=(-.10, -.52, .84), lp=(1, .2, 0), lc=(0, 18), lf=(.15, .10, .34))), (.44, dict(hold=True)), (.84, dict(DI))]), False, .16)
add('dag_fan', keyed([(0, DI), (.07, dict(hip=(0, -.20, 0), hr=(60, 6, 0), sp=(26, 16, 0), nk=(-10, 0, 0), rh=(.16, 1.14, .34), rg=(.8, .1, .5), lh=(-.14, 1.22, .34), lg=(-.8, .1, .5))), (.17, dict(hip=(0, -.10, 0), hr=(-60, 0, 0), sp=(-40, 0, 0), nk=(30, -4, 0), rh=(-.60, 1.34, .10), rg=(-.70, .1, .7), rp=(-.4, -.8, -.5), lh=(.60, 1.34, .10), lg=(.70, .1, .7), lp=(.4, -.8, -.5))), (.40, dict(hold=True)), (.80, dict(DI))]), False, .16)
add('dag_veil', keyed([(0, DI), (.12, dict(hip=(0, -.24, 0), hr=(0, 10, 0), sp=(0, 26, 0), nk=(0, 10, 0), rh=(.10, 1.36, .30), rg=(.9, .3, .2), rp=(-1, 0, .2), lh=(-.10, 1.28, .33), lg=(-.9, .3, .2), lp=(1, 0, .2))), (.34, dict(hold=True)), (.66, dict(DI))]), False, .16)
# ---------------------------------------------------------------- lane creeps
SH = dict(pos=(.16, 1.16, .34), grip=(-.86, .42, .28), pole=(.9, -.6, -.2), sw=(.006, .01, .0), clav=(0, 12)); add('sh_idle', cut('Idle_Shield_Loop'), True); add('sh_run', carry(JOG, l=SH, r=dict(pos=(-.30, 1.02, .08), grip=(.05, .60, .80), sw=(.015, .012, .07)), lean=(0, 6, 0)), True, speed=3.7)
def withshield(c): return carry(c, l=SH, sway=1.6)
add('sh_atkA', join(withshield(cut('Sword_Attack', .06, 1.05, 1.18))), False, .33); add('sh_atkB', withshield(join(cut('Sword_Regular_A', .08, .45, 1.0), cut('Sword_Regular_A_Rec', 0, .7, 1.4))), False, .24)
HR = dict(pos=(-.32, 1.06, .16), grip=(-.10, .74, .62), pole=(-.9, -.3, -.6), sw=(.02, .014, .06)); add('zo_idle', carry(cut('Zombie_Idle_Loop'), r=dict(pos=(-.34, .96, .16), grip=(-.05, .42, .90), pole=(-.9, 0, -.6))), True); add('zo_run', carry(JOG, r=HR, l=dict(pos=(.34, .92, .22), grip=(-.3, .2, .9), pole=(.9, .1, -.6), sw=(-.03, .016, -.10)), lean=(0, 24, 0), hip=(0, -.09, 0)), True, speed=3.6)
ZI = dict(hip=(0, -.10, 0), hr=(-14, 6, 0), sp=(4, 24, 0), nk=(8, -16, 0), rh=(-.34, .94, .18), rg=(0, .42, .9), rp=(-.9, 0, -.6), lh=(.32, .90, .20), lg=(-.3, .1, .9), lp=(.9, .1, -.6), rf=(-.18, .10, -.16), rfr=(-34, 0), lf=(.16, .10, .10), lfr=(8, 0))
add('zo_atkA', keyed([(0, ZI), (.18, dict(hip=(-.02, -.05, -.07), hr=(-34, -2, 0), sp=(-22, -2, 4), nk=(44, 0, 0), rh=(-.40, 1.62, -.10), rg=(-.10, .72, -.62), rp=(-1, .3, -.1), rc=(20, -14), lh=(.26, 1.16, .36))), (.33, dict(hip=(.04, -.19, .12), hr=(14, 14, 0), sp=(18, 34, 0), nk=(-16, -30, 0), rh=(-.06, .96, .56), rg=(.12, -.34, .92), rp=(-1, 0, -.3), rc=(-4, 18), lh=(.42, .86, -.10), lf=(.17, .10, .22))), (.46, dict(rh=(-.02, .86, .50), rg=(.18, -.50, .84), hold=True)), (.95, dict(ZI))]), False, .32)
add('zo_atkB', keyed([(0, ZI), (.17, dict(hip=(.02, -.07, -.04), hr=(22, 2, 0), sp=(30, 6, 0), nk=(-40, 0, 0), lh=(.46, 1.44, -.08), lg=(.2, .8, -.3), lp=(1, .2, -.3), lc=(12, -16))), (.32, dict(hip=(-.03, -.17, .10), hr=(-20, 12, 0), sp=(-24, 28, 0), nk=(34, -24, 0), lh=(-.08, 1.08, .54), lg=(-.7, .1, .6), lp=(1, 0, .1), lc=(0, 20), rh=(-.40, .92, .0))), (.44, dict(lh=(-.20, .98, .42), hold=True)), (.92, dict(ZI))]), False, .32)
FL = up(SI, hip=(0, .10, 0), hr=(0, 2, 0), sp=(0, 6, 0), rh=(-.38, 1.22, .22), lh=(.34, 1.02, .16), rf=(-.08, .16, -.10), rfr=(0, 40), lf=(.08, .14, -.04), lfr=(0, 40)); add('fl_idle', keyed([(0, FL), (1.1, dict(hip=(.01, .15, 0), sp=(0, 8, 0), rh=(-.38, 1.25, .22), lh=(.35, 1.06, .17))), (2.2, {})], True), True); add('fl_run', keyed([(0, up(FL, hr=(0, 16, 0), sp=(0, 8, 0), nk=(0, -20, 0), rh=(-.36, 1.20, .34), rg=(.05, .85, .45), lh=(.38, 1.00, -.06), rf=(-.08, .20, -.38), rfr=(0, 60), lf=(.08, .18, -.32), lfr=(0, 60))), (.8, dict(hip=(0, .15, 0), rh=(-.36, 1.23, .34), lh=(.39, 1.03, -.08))), (1.6, {})], True), True, speed=3.5)
fix = lambda d: {**d, 'rf': FL['rf'], 'rfr': FL['rfr'], 'lf': FL['lf'], 'lfr': FL['lfr']}
add('fl_atkA', keyed([(0, FL), (.17, dict(hip=(0, .13, -.06), sp=(-20, -6, 0), nk=(16, 0, 0), rh=(-.42, 1.52, -.04), rg=(0, .92, -.36), rc=(14, -10), lh=(.18, 1.24, .38), lg=(-.6, .7, .3))), (.32, dict(hip=(0, .06, .11), sp=(18, 14, 0), nk=(-14, -8, 0), rh=(-.12, 1.36, .60), rg=(.02, .40, .92), rc=(4, 20), lh=(.36, 1.06, -.06))), (.46, dict(hold=True)), (.9, dict(FL))]), False, .32)
# ---------------------------------------------------------------- the beasts of the wood: arms, legs and backs of their own, so each is solved on its own joints, in its own metres
JH, PH = J, 1.
def on(name=None):
    """whose joints hands and feet are solved with from here on. Without a name: everybody else's"""
    global J, PH, OWN; OWN = name is not None; J = JH if name is None else np.asarray(pickle.load(open(f'{_P.OUT}/{name}.pkl', 'rb'))['J'][:NB], float); PH = J[0][1]/JH[0][1]
def beast(name, c, *a, **k): add(name, (c[0], c[1]/PH), *a, **k)          # the game makes the hip's way longer for long legs, so it is stored for short ones
def mir(d):
    """the same pose with left and right exchanged"""
    x = lambda v: (-v[0], v[1], v[2]); o = {}
    for k, v in d.items():
        q = {'r': 'l', 'l': 'r'}[k[0]]+k[1:] if k in ('rh', 'rg', 'rp', 'rc', 'rw', 'rf', 'rfr', 'rk', 'lh', 'lg', 'lp', 'lc', 'lw', 'lf', 'lfr', 'lk') else k; o[q] = (-v[0], v[1], -v[2]) if k in ('hr', 'sp', 'nk') else (-v[0], v[1]) if k in ('rfr', 'lfr') else x(v) if k not in ('rc', 'lc', 'two', 'hold') else v
    return o
def made(f, T, base):
    """a loop whose every moment is worked out: f(0..1) gives what differs from the base"""
    N = int(round(T*FPS))+1; L = []; h = []
    for k in range(N): l, o = solve({a: np.atleast_1d(np.array(v, float)) for a, v in {**STAND, **base, **f(k/(N-1) % 1)}.items()}); L.append(l); h.append(o)
    return tidy(L), np.array(h)
wv = lambda p, at=0.: np.cos(2*np.pi*(p-at))
def tread(p, reach, up, y, stay=.5, toe=34):
    """one foot through one stride: on the ground it goes back as fast as the ground does, so it never slides. Returns z, y, pitch"""
    if p < stay: u = p/stay; return reach*(1-2*u), y+max(0, u-.7)*.22*y, max(0, u-.62)/.38*toe
    u = (p-stay)/(1-stay); e = u*u*(3-2*u); return reach*(2*e-1), y+up*np.sin(np.pi*u**.8), toe*(1-u)**2-16*np.sin(np.pi*u)*u
# Old Fenmaw: almost four metres of stone. Nothing he does is quick except the end of a blow
on('fenmaw')
BO = dict(hip=(0, -.17, 0), hr=(0, 2, 0), sp=(0, 10, 0), nk=(0, -13, 0), rh=(-1.36, 1.86, .46), rg=(.95, .22, .24), rw=(-.26, -.12, .96), rp=(-1, .15, -.6), rc=(0, 0), lh=(1.36, 1.86, .46), lg=(-.95, .22, .24), lw=(.26, -.12, .96), lp=(1, .15, -.6), lc=(0, 0), rf=(-.58, .26, -.24), rfr=(-20, 0), lf=(.58, .26, .10), lfr=(16, 0), rk=(-.35, 0, 1), lk=(.35, 0, 1))
beast('bs_idle', keyed([(0, BO), (1.5, dict(hip=(.015, -.13, .01), sp=(1, 4, 0), nk=(-1, -6, 0), rh=(-1.46, 1.97, .38), lh=(1.46, 1.97, .38), rw=(-.30, .02, .95), lw=(.30, .02, .95), rc=(5, 0), lc=(5, 0))), (2.1, dict(hip=(.012, -.135, .01), sp=(1, 4.5, 0), nk=(-2, -7, 0))), (3.6, {})], True), True)
def walk(p):
    r, l = tread(p, .66, .34, .26), tread((p+.5) % 1, .66, .34, .26); c, s = wv(p), np.sin(2*np.pi*p); b = wv(2*p, .16)
    return dict(hip=(-.09*s, -.21-.055*b, .02), hr=(9*c, 7, -4*s), sp=(-21*c, 15+3*b, 8*s), nk=(12*c, -20-3*b, -4*s), rf=(-.50, r[1], r[0]-.06), rfr=(-8, r[2]), lf=(.50, l[1], l[0]-.06), lfr=(8, l[2]), rh=(-1.46-.16*c, 1.84+.14*c*c, .46-.56*c), lh=(1.46-.16*c, 1.84+.14*c*c, .46+.56*c), rw=(-.22, -.42-.34*c, .8), lw=(.22, -.42+.34*c, .8))
beast('bs_run', made(walk, .80, BO), True, speed=round(2.64/.8/PH, 3))
SA = [(.12, dict(hip=(-.07, -.15, -.06), hr=(-12, 0, 2), sp=(-18, 1, 3), nk=(26, -5, 0), rh=(-1.98, 2.30, -.02), rg=(.65, .5, .5), rw=(-.80, .30, .45), rp=(-1, 0, -.6), rc=(4, -4), lh=(1.24, 1.90, .66), lf=(.59, .32, .22), lfr=(12, -4))),
      (.24, dict(hip=(-.12, -.13, -.14), hr=(-24, -2, 3), sp=(-36, -6, 5), nk=(52, 0, 0), rh=(-1.88, 2.98, -.74), rg=(.35, .62, .70), rw=(-.62, .72, -.30), rp=(-1, -.3, -.6), rc=(12, -16), lh=(1.12, 1.92, .86), lw=(.05, -.05, 1), lf=(.60, .40, .34), lfr=(10, -10))),
      (.36, dict(hip=(.0, -.20, .16), hr=(-4, 6, 0), sp=(-6, 8, 0), nk=(8, -10, 0), rh=(-1.86, 2.32, .66), rg=(.10, .98, .05), rw=(-.80, .02, .60), rp=(-1, .2, -.4), rc=(2, 8), lf=(.60, .26, .66), lfr=(8, 0))),
      (.44, dict(hip=(.08, -.30, .36), hr=(14, 9, 0), sp=(24, 17, 0), nk=(-32, -20, 0), rh=(-.46, 1.52, 1.84), rg=(.02, .98, .12), rw=(-.02, -.12, .99), rp=(-1, .3, -.1), rc=(0, 22), lh=(1.56, 1.92, -.46), lw=(.80, -.42, .10))),
      (.58, dict(hip=(.10, -.33, .36), hr=(22, 9, 0), sp=(38, 19, 0), nk=(-50, -20, 0), rh=(.46, 1.10, 1.66), lh=(1.36, 1.98, -.92), lw=(.80, -.42, -.30), rg=(.0, .92, .34), rw=(.86, -.24, .44), rc=(0, 26))),
      (.80, dict(hip=(.08, -.29, .30), sp=(33, 17, 0), nk=(-43, -22, 0), rh=(.34, 1.12, 1.58), lh=(1.40, 1.96, -.84), lw=(.80, -.42, -.24))),
      (1.06, dict(hip=(.05, -.23, .16), hr=(10, 5, 0), sp=(15, 13, 0), nk=(-20, -16, 0), rh=(-1.10, 1.42, 1.26), rg=(.55, .60, .3), rw=(.10, -.30, .92), rp=(-1, .3, -.4), rc=(0, 10), lh=(1.62, 1.90, -.10), lw=(.50, -.34, .70)))]
beast('bs_atkA', keyed([(0, BO), *SA, (1.42, dict(BO))]), False, .44); MB = up(mir(BO), rf=BO['rf'], lf=BO['lf'], rfr=BO['rfr'], lfr=BO['lfr'])
def other(d): d = mir(d); [d.pop(k, 0) for k in ('rf', 'rfr', 'lf', 'lfr')]; return d
SB = [(t, up(other(d), **f)) for (t, d), f in zip(SA, ({}, {}, {}, dict(rf=(-.60, .26, .02), rfr=(-14, 0)), {}, {}, {}))]; SB[2][1].update(lh=(1.84, 2.80, .66), lw=(.62, .35, .70), lg=(-.55, .80, .1)); SB[1][1].update(lh=(1.80, 3.24, -.58)); SB[3][1].update(lh=(.46, 1.74, 1.82), lw=(.10, -.10, .99), lg=(-.55, .82, .1)); SB[4][1].update(lh=(-.42, 1.02, 1.60), lw=(-.70, -.45, .55), lg=(-.45, .80, .3))
beast('bs_atkB', keyed([(0, BO), *SB, (1.42, dict(BO))]), False, .44)
UP = dict(hip=(0, -.06, -.14), hr=(0, -4, 0), sp=(0, -17, 0), nk=(0, 4, 0), rh=(-1.42, 3.74, -.42), rg=(.94, .10, .30), rw=(-.10, .92, -.38), rp=(-1, .1, -.2), rc=(26, -8), lh=(1.42, 3.74, -.42), lg=(-.94, .10, .30), lw=(.10, .92, -.38), lp=(1, .1, -.2), lc=(26, -8), rf=(-.66, .26, -.16), lf=(.66, .26, .10))
DN = dict(hip=(0, -.62, .12), hr=(0, 22, 0), sp=(0, 46, 0), nk=(0, -54, 0), rh=(-1.10, .72, 1.58), rg=(.98, .0, -.05), rw=(-.08, .04, 1), rp=(-1, .5, -.2), rc=(-8, 22), lh=(1.10, .72, 1.58), lg=(-.98, .0, -.05), lw=(.08, .04, 1), lp=(1, .5, -.2), lc=(-8, 22), rk=(-.6, 0, 1), lk=(.6, 0, 1))
beast('bs_slam', keyed([(0, BO), (.12, dict(hip=(0, -.36, .02), sp=(0, 18, 0), nk=(0, -16, 0), rh=(-1.34, 1.62, .46), lh=(1.34, 1.62, .46))), (.27, dict(hip=(0, -.12, -.08), sp=(0, -4, 0), rh=(-1.94, 2.76, .30), rw=(-.55, .55, .5), lh=(1.94, 2.76, .30), lw=(.55, .55, .5), rc=(14, 0), lc=(14, 0))), (.46, UP), (.70, dict(hip=(0, -.03, -.18), sp=(0, -21, 0), nk=(0, 7, 0), rh=(-1.38, 3.80, -.50), lh=(1.38, 3.80, -.50))), (.80, dict(hip=(0, -.22, .04), hr=(0, 8, 0), sp=(0, 12, 0), nk=(0, -18, 0), rh=(-1.70, 2.56, 1.06), rg=(.96, .2, .1), rw=(.0, .25, .96), rc=(4, 14), lh=(1.70, 2.56, 1.06), lg=(-.96, .2, .1), lw=(.0, .25, .96), lc=(4, 14))), (.90, DN), (1.00, dict(hip=(0, -.68, .12), sp=(0, 50, 0))), (1.32, dict(hip=(0, -.63, .12), sp=(0, 47, 0))), (2.0, dict(BO))]), False, .90)
RO = dict(hip=(0, -.24, .26), hr=(0, 6, 0), sp=(0, 17, 0), nk=(0, -40, 0), rh=(-1.80, 2.42, .10), rg=(.60, .70, .30), rw=(-.55, .72, .42), rp=(-.5, -.8, -.6), rc=(10, -14), lh=(1.80, 2.42, .10), lg=(-.60, .70, .30), lw=(.55, .72, .42), lp=(.5, -.8, -.6), lc=(10, -14), lf=(.60, .26, .30))
beast('bs_roar', keyed([(0, BO), (.26, dict(hip=(0, -.40, -.10), hr=(0, 4, 0), sp=(0, 22, 0), nk=(0, 10, 0), rh=(-1.16, 1.66, .98), rw=(.12, -.55, .83), lh=(1.16, 1.66, .98), lw=(-.12, -.55, .83), rc=(0, 14), lc=(0, 14))), (.44, RO)]+[(.44+.10*(i+1), dict(sp=((-1)**i*3, 17+(i % 2)*2, 0), nk=((-1)**i*7, -40+(i % 2)*4, (-1)**i*4), rh=(-1.82, 2.42+.05*(i % 2), .08), lh=(1.82, 2.47-.05*(i % 2), .08))) for i in range(7)]+[(1.75, dict(BO))]), False, .44)
KN = dict(hip=(0, -.70, .16), hr=(0, 4, 0), sp=(0, 20, 0), nk=(0, 16, 0), rh=(-1.34, .98, .74), rw=(-.10, -.6, .8), lh=(1.36, 1.02, .68), lw=(.10, -.6, .8), rf=(-.52, .22, -.74), rfr=(-6, 62), lf=(.52, .22, -.70), lfr=(6, 62), rk=(-.2, -1, .6), lk=(.2, -1, .6))
LY = dict(hip=(.05, -.70, .42), hr=(2, 74, 0), sp=(0, 2, 3), nk=(16, -86, 10), rh=(-1.80, .36, 1.44), rg=(.10, .99, 0), rw=(-.45, .06, .89), rp=(-.6, .8, -.3), rc=(0, 10), lh=(1.62, .36, .95), lg=(-.10, .99, 0), lw=(.65, .06, .76), lp=(.7, .8, -.3), rf=(-.46, .24, -1.10), rfr=(-14, 82), lf=(.50, .24, -1.04), lfr=(14, 82), rk=(-.2, -1, .2), lk=(.2, -1, .2))
beast('bs_death', keyed([(0, BO), (.22, dict(hip=(0, -.14, -.16), hr=(0, -6, 0), sp=(8, -14, 6), nk=(-12, -28, 10), rh=(-1.55, 2.30, .10), lh=(1.62, 2.05, .20), rw=(-.5, .3, .8), lw=(.5, .1, .8))), (.72, KN), (.84, dict(hip=(0, -.74, .18), sp=(0, 25, 0), nk=(0, 22, 0))), (1.18, dict(hip=(.02, -.69, .16), hr=(2, 6, 0), sp=(4, 15, 5), nk=(6, 10, 8))), (1.62, LY), (1.72, dict(hip=(.05, -.67, .42), nk=(16, -80, 10))), (1.84, LY), (2.3, dict(hold=True))]), False)

def ring(p, *K):
    """a value that goes round: K are (moment 0..1, value), smoothly joined, the last to the first"""
    K = sorted(K, key=lambda k: k[0]); n = len(K); T = np.array([K[-1][0]-1]+[k[0] for k in K]+[K[0][0]+1, K[1 % n][0]+1]); V = [np.atleast_1d(np.array(v, float)) for v in [K[-1][1]]+[k[1] for k in K]+[K[0][1], K[1 % n][1]]]; V0 = np.atleast_1d(np.array(K[-2][1], float)); T = np.r_[K[-2][0]-1, T]; V = [V0]+V; i = int(np.searchsorted(T, p, 'right')-1); i = min(max(i, 1), len(T)-3); a, b = T[i], T[i+1]; x = (p-a)/(b-a); m0 = (V[i+1]-V[i-1])/(T[i+1]-T[i-1])*(b-a); m1 = (V[i+2]-V[i])/(T[i+2]-T[i])*(b-a); r = (2*x**3-3*x*x+1)*V[i]+(x**3-2*x*x+x)*m0+(3*x*x-2*x**3)*V[i+1]+(x**3-x*x)*m1; return r if len(r) > 1 else float(r[0])
# Mossback: one arm is a boulder. He leans on it, vaults over it when he runs, and hits with it
on('brute')
TR = dict(hip=(-.03, -.05, 0), hr=(-6, 2, 1), sp=(4, 5, 5), nk=(4, -4, -4), rh=(-.94, 1.21, .10), rg=(.35, .10, .93), rw=(-.36, -.91, .20), rp=(-1, .4, -.4), rc=(-9, 0), lh=(1.12, 1.18, .26), lg=(-.5, .2, .85), lw=(.12, -.86, .5), lp=(1, .1, -.7), lc=(-4, 0), rf=(-.41, .192, -.14), rfr=(-14, 0), lf=(.39, .192, .12), lfr=(16, 0), rk=(-.3, 0, 1), lk=(.3, 0, 1))
beast('tr_idle', keyed([(0, TR), (1.0, dict(hip=(-.035, -.025, .005), sp=(5, 2, 5), nk=(-6, -2, -3), lh=(1.17, 1.24, .22), lc=(2, 0))), (1.6, dict(hip=(-.03, -.03, .005), sp=(5, 2.5, 5), nk=(-9, -1, -2), lh=(1.13, 1.27, .32), lw=(.0, -.72, .69))), (2.3, dict(hip=(-.03, -.048, 0), sp=(4, 5, 5), nk=(8, -5, -5), lh=(1.11, 1.19, .29), lw=(.1, -.84, .53))), (3.2, {})], True), True)
def vault(p):
    """he plants the boulder, swings himself over it, lands on both feet and leaps on. 2.4 metres each time"""
    D = 2.4; c = .62-D*p if p < .45 else None; q = ((p-.45)/.55) if p >= .45 else 0; e = q*q*(3-2*q); cz = c if c is not None else -.46+1.08*e; cy = .62+(.34*np.sin(np.pi*q) if q else 0); an = np.radians(30-60*p/.45 if p < .45 else -30+60*e); ax = np.array([-.24, -np.cos(an), np.sin(an)]); ax /= np.linalg.norm(ax); w = np.array([-1.0, cy, cz])-ax*.66
    def foot(at, x):
        u = (p-at) % 1; st = .28
        if u < st: v = u/st; return (x, .192+max(0, v-.6)*.12, .34-D*u), max(0, v-.55)/.45*38
        v = (u-st)/(1-st); g = v*v*(3-2*v); return (x, .24+.34*np.sin(np.pi*v**.8), .34-D*st+D*st*g), 38*(1-v)**1.5-18*np.sin(np.pi*v)*v
    r, rp = foot(.58, -.38); l, lp = foot(.50, .38); hy = ring(p, (0, -.05), (.20, .07), (.48, -.07), (.66, -.13), (.86, .02)); pt = ring(p, (0, 25), (.30, 6), (.50, 8), (.74, 24), (.90, 30)); y = ring(p, (0, 16), (.42, -10), (.75, 4)); a = ring(p, (0, (1.05, 1.30, .62)), (.35, (1.28, 1.42, -.05)), (.62, (1.18, 1.02, -.18)), (.85, (1.12, 1.35, .42)))
    return dict(hip=(-.04, hy, .02), hr=(y*.6, pt*.35, ring(p, (.2, 5), (.7, -2))), sp=(y*.4, pt*.75, ring(p, (.2, 5), (.7, -1))), nk=(-y*.9, -pt*1.05, -3), rh=tuple(w), rw=tuple(ax), rg=(.3, .25*np.sin(an), .92), rc=(ring(p, (.2, 6), (.7, -8)), 8), lh=tuple(a), lw=(.15, -.75, .6), rf=r, rfr=(-8, rp), lf=l, lfr=(8, lp))
beast('tr_run', made(vault, .70, TR), True, speed=round(2.4/.70/PH, 3))
beast('tr_atkA', keyed([(0, TR), (.20, dict(hip=(-.06, -.12, -.10), hr=(-22, -2, 5), sp=(-24, -8, 9), nk=(40, 0, -8), rh=(-1.02, 1.78, -.28), rg=(.5, .6, -.2), rw=(-.55, .48, -.68), rp=(-1, -.2, -.5), rc=(12, -14), lh=(1.10, 1.42, .66), lw=(.1, -.1, 1), lf=(.40, .192, .30))), (.32, dict(hip=(-.02, .0, .10), hr=(-8, 0, 2), sp=(-10, -6, 4), nk=(16, -2, -4), rh=(-.86, 2.12, .06), rg=(.8, .1, -.4), rw=(-.22, .97, .08), rc=(24, 0), lf=(.40, .192, .52), lfr=(12, -8))), (.44, dict(hip=(.06, -.17, .34), hr=(12, 14, 0), sp=(16, 22, -2), nk=(-22, -28, 0), rh=(-.42, 1.10, .92), rg=(.95, .1, .1), rw=(.14, -.52, .84), rp=(-1, .5, -.2), rc=(-6, 24), lh=(1.22, 1.15, -.10), lw=(.4, -.7, -.2), lf=(.40, .192, .60), lfr=(12, 0), rf=(-.41, .22, -.16), rfr=(-14, 16))), (.52, dict(hip=(.06, -.21, .36), sp=(17, 25, -2), rh=(-.41, 1.00, .90), rw=(.14, -.62, .77))), (.78, dict(hip=(.06, -.19, .35), sp=(16, 23, -2), hold=True)), (1.32, dict(TR))]), False, .44)
beast('tr_atkB', keyed([(0, TR), (.21, dict(hip=(-.08, -.14, -.12), hr=(-34, 2, 2), sp=(-38, 4, 4), nk=(66, -4, -4), rh=(-1.00, 1.44, -.52), rg=(.55, .30, -.65), rw=(-.70, -.10, -.70), rp=(-1, .3, .2), rc=(4, -18), lh=(1.00, 1.34, .74), lw=(-.2, -.1, 1), lf=(.40, .192, .30))), (.35, dict(hip=(.0, -.13, .10), hr=(-6, 6, 0), sp=(-8, 10, 0), nk=(14, -12, 0), rh=(-1.10, 1.40, .32), rg=(.45, .60, .55), rw=(-.80, -.06, .60), rc=(2, 6), lf=(.40, .192, .50), lfr=(10, -6))), (.44, dict(hip=(.07, -.16, .30), hr=(16, 8, 0), sp=(24, 13, 0), nk=(-36, -17, 0), rh=(-.52, 1.36, .96), rg=(.55, .80, .1), rw=(.18, -.10, .98), rp=(-1, .5, 0), rc=(0, 24), lh=(1.30, 1.20, -.20), lw=(.5, -.6, -.3), lf=(.40, .192, .56), lfr=(10, 0), rf=(-.41, .22, -.16), rfr=(-10, 16))), (.57, dict(hip=(.09, -.17, .28), hr=(28, 7, 0), sp=(40, 12, -2), nk=(-58, -16, 0), rh=(.02, 1.28, .92), rg=(.2, .95, .2), rw=(.86, -.16, .48))), (.78, dict(sp=(37, 11, -2), hold=True)), (1.32, dict(TR))]), False, .44)
def even(names, joints, a, b):
    """from frame a to frame b these joints turn evenly. The solver may flip an elbow there, and a boulder for a fist would leap along"""
    t = np.arange(1, b-a)/(b-a); t = t*t*(3-2*t)
    for c in names:
        for i in (I_[n] for n in joints): L = CL[c][0]; L[a+1:b, i] = slerp(np.repeat(L[a:a+1, i], b-a-1, 0), np.repeat(L[b:b+1, i], b-a-1, 0), t)
def unroll(c, at=0, first=0):
    """forearm and wrist share the roll of the hand. Where that passes half a turn, both shares used to jump to the other side, and between two frames the fist shot through the air. Now it is counted on, starting from the frame `at`; the frames before `first` stay as they are"""
    L = CL[c][0]; half = lambda q: (2*np.arctan2(q[:, 0], q[:, 3])+np.pi) % (2*np.pi)-np.pi; T = lambda a: np.stack([np.sin(a/2), 0*a, 0*a, np.cos(a/2)], 1)
    for s in 'lr':
        f, h = I_['lowerarm_'+s], I_['hand_'+s]; r = half(L[:, f])+half(L[:, h]); w = (r+np.pi) % (2*np.pi)-np.pi; u = np.unwrap(w); u += w[at]-u[at]; d = np.round((u-r)/(2*np.pi))*2*np.pi; d[:first] = 0
        if abs(d[-1]) > 1 or abs(d[0]) > 1: print(c, s, 'does not come back to where it started')
        L[:, f] = qmul(L[:, f], T(d/2)); L[:, h] = qmul(T(d/2), L[:, h])
unroll('tr_atkA', 13); unroll('tr_atkB', 13, 6)
even(('tr_atkA', 'tr_atkB'), ('clavicle_r', 'upperarm_r', 'lowerarm_r', 'hand_r'), 0, 6)
beast('tr_death', keyed([(0, TR), (.18, dict(hip=(-.02, -.08, -.14), hr=(-4, -8, -3), sp=(8, -12, -8), nk=(-10, -16, 8), rh=(-1.05, 1.35, .10), lh=(1.30, 1.55, .20), lw=(.5, .4, .7))), (.55, dict(hip=(.0, -.24, .10), hr=(0, 12, 0), sp=(0, 18, 0), nk=(0, 10, 0), rh=(-.92, 1.05, .42), rw=(-.2, -.75, .62), lh=(1.10, .85, .52), lw=(.1, -.6, .78), rf=(-.40, .20, -.36), rfr=(-6, 48), lf=(.38, .20, -.30), lfr=(6, 44), rk=(-.2, -.6, 1), lk=(.2, -.6, 1))), (.80, dict(hip=(.01, -.25, .12), sp=(3, 14, 3), nk=(6, 14, 6))), (1.22, dict(hip=(.04, -.11, .62), hr=(4, 76, 2), sp=(2, 8, 2), nk=(8, -26, 4), rh=(-1.06, .36, 1.58), rg=(.6, .8, 0), rw=(-.15, .0, .99), rp=(-.7, .7, 0), rc=(0, 10), lh=(1.30, .14, 1.55), lg=(-.3, .95, 0), lw=(.35, .05, .93), lp=(.7, .7, 0), rf=(-.40, .22, -.42), rfr=(-14, 80), lf=(.42, .22, -.34), lfr=(18, 78), rk=(-.2, -1, .2), lk=(.2, -1, .2))), (1.32, dict(hip=(.04, -.07, .62), nk=(8, -22, 4))), (1.44, dict(hip=(.04, -.11, .62), nk=(8, -26, 4))), (1.9, dict(hold=True))]), False)
# The Thicket Boar: he stands on two legs, scrapes the ground, and charges on all fours with his thorns in front
on('boar')
HG = dict(hip=(0, -.045, 0), hr=(0, 6, 0), sp=(0, 13, 0), nk=(0, -12, 0), rh=(-.52, .555, .15), rg=(.45, .1, .88), rw=(-.10, -.86, .48), rp=(-1, .1, -.6), rc=(-6, 0), lh=(.52, .555, .15), lg=(-.45, .1, .88), lw=(.10, -.86, .48), lp=(1, .1, -.6), lc=(-6, 0), rf=(-.215, .112, -.07), rfr=(-16, 0), lf=(.215, .112, .05), lfr=(18, 0), rk=(-.3, 0, 1), lk=(.3, 0, 1))
LW = dict(hip=(.045, -.055, .03), hr=(3, 9, -3), sp=(3, 20, -2), nk=(-4, 0, 3)); OF = dict(rf=(-.215, .235, .10), rfr=(-14, -14)); BK = dict(rf=(-.215, .135, -.215), rfr=(-14, 34))
beast('hg_idle', keyed([(0, HG), (.7, dict(hip=(0, -.030, 0), sp=(0, 9, 0), nk=(4, -8, 0), rh=(-.54, .580, .12), lh=(.54, .580, .12))), (1.4, dict(hip=(0, -.047, 0), sp=(0, 13, 0), nk=(-5, -10, 0), rh=(-.52, .555, .15), lh=(.52, .555, .15))), (1.68, up(LW, **OF)), (1.86, up(LW, **BK)), (2.10, up(LW, **OF)), (2.28, up(LW, **BK)), (2.62, dict(HG)), (2.95, dict(hip=(0, -.030, -.01), sp=(0, 4, 0), nk=(9, -26, 7))), (3.2, dict(sp=(0, 8, 0), nk=(-8, -18, -7))), (3.8, {})], True), True)
def gallop(p):
    """hind hoofs, a long leap, both hands, and gather again. 1.5 metres each time"""
    D = 1.5; th = ring(p, (0, 72), (.11, 63), (.30, 66), (.50, 82), (.62, 85), (.82, 80)); sp = ring(p, (0, 34), (.22, 14), (.36, 8), (.60, 22), (.86, 38)); hy = ring(p, (0, -.10), (.11, -.13), (.26, -.05), (.40, -.01), (.60, -.05), (.82, -.05))
    def hoof(at, x):
        u = (p-at) % 1; st = .22
        if u < st: v = u/st; return (x, .112+max(0, v-.55)*.11, -.06-D*u), max(0, v-.45)/.55*46
        v = (u-st)/(1-st); g = v*v*(3-2*v); return (x, .16+.17*np.sin(np.pi*v**.8)-.048*v, -.06-D*st+D*st*g), 46*(1-v)**1.5-24*np.sin(np.pi*v)*v
    def paw(at, x):
        u = (p-at) % 1; st = .20
        if u < st: v = u/st; return (x, .185+.05*(2*v-1)**2, .34-D*u), (-.04*np.sign(x), -.92, .40-.95*v)
        v = (u-st)/(1-st); g = v*v*(3-2*v); return (x, .235+.20*np.sin(np.pi*v**.85), .34-D*st+D*st*g), (-.04*np.sign(x), -.75, -.55+.95*v+.5*np.sin(np.pi*v))
    r, rp = hoof(.05, -.20); l, lp = hoof(.0, .20); a, aw = paw(.55, -.33); c, cw = paw(.50, .33); s = np.sin(2*np.pi*p)
    return dict(hip=(0, hy, -.24), hr=(0, th-sp, 0), sp=(3*s, sp, 0), nk=(-3*s, 26-th+5*wv(p, .55), 0), rh=a, rg=(.93, 0, .3), rw=aw, rp=(-1, .5, -.6), rc=(0, 12), lh=c, lg=(-.93, 0, .3), lw=cw, lp=(1, .5, -.6), lc=(0, 12), rf=r, rfr=(-5, rp), lf=l, lfr=(5, lp), rk=(-.4, .2, 1), lk=(.4, .2, 1))
beast('hg_run', made(gallop, .42, HG), True, speed=round(1.5/.42/PH, 3))
beast('hg_atkA', keyed([(0, HG), (.26, dict(hip=(.0, -.13, -.13), hr=(10, 20, 4), sp=(14, 32, 6), nk=(10, 20, 10), rh=(-.58, .60, -.16), rw=(-.3, -.6, -.6), rg=(.2, .7, .5), lh=(.58, .52, -.02), lw=(.3, -.75, .3), lf=(.215, .112, .16))), (.36, dict(hip=(.0, -.15, .06), hr=(2, 24, 0), sp=(2, 34, 0), nk=(0, 14, 0), lf=(.215, .112, .28), lfr=(16, 0), rh=(-.62, .56, -.12), lh=(.62, .56, -.10))), (.44, dict(hip=(.0, -.05, .22), hr=(-7, 10, 0), sp=(-10, 8, -4), nk=(-10, -22, -8), rh=(-.66, .66, .02), rw=(-.7, -.6, .2), lh=(.66, .66, .02), lw=(.7, -.6, .2), rf=(-.215, .145, -.10), rfr=(-14, 24))), (.54, dict(hip=(.0, -.01, .22), hr=(-10, -2, 0), sp=(-14, -10, -6), nk=(-14, -38, -12), rh=(-.68, .74, .04), lh=(.68, .74, .04))), (.72, dict(hip=(.0, -.03, .18), sp=(-8, 0, -3), nk=(-8, -26, -6))), (1.15, dict(HG))]), False, .44)
beast('hg_atkB', keyed([(0, HG), (.25, dict(hip=(0, -.012, -.09), hr=(0, -5, 0), sp=(0, -15, 0), nk=(0, -10, 0), rh=(-.50, 1.235, .06), rg=(.90, .2, -.3), rw=(-.25, .92, .1), rp=(-1, .1, -.3), rc=(20, 0), lh=(.50, 1.235, .06), lg=(-.90, .2, -.3), lw=(.25, .92, .1), lp=(1, .1, -.3), lc=(20, 0), lf=(.215, .20, .16), lfr=(16, -12))), (.35, dict(hip=(0, -.010, .10), hr=(0, 6, 0), sp=(0, 4, 0), nk=(0, -12, 0), rh=(-.44, 1.15, .36), rw=(-.05, .55, .83), rc=(14, 14), lh=(.44, 1.15, .36), lw=(.05, .55, .83), lc=(14, 14), lf=(.215, .17, .30), lfr=(16, -8))), (.44, dict(hip=(0, -.13, .24), hr=(0, 17, 0), sp=(0, 26, 0), nk=(0, -30, 0), rh=(-.27, .72, .66), rg=(.95, .1, .1), rw=(.05, -.45, .89), rc=(0, 22), lh=(.27, .72, .66), lg=(-.95, .1, .1), lw=(-.05, -.45, .89), lc=(0, 22), lf=(.215, .112, .34), rf=(-.215, .15, -.08), rfr=(-14, 26))), (.54, dict(hip=(0, -.17, .24), hr=(0, 20, 0), sp=(0, 32, 0), nk=(0, -36, 0), rh=(-.25, .46, .54), rw=(.1, -.92, .38), lh=(.25, .46, .54), lw=(-.1, -.92, .38))), (.70, dict(hip=(0, -.15, .22), hold=True)), (1.15, dict(HG))]), False, .44)
HL = dict(hip=(.02, -.275, .18), hr=(4, 72, 5), sp=(4, 10, 4), nk=(14, -62, 10), rh=(-.50, .115, .74), rg=(.4, .9, 0), rw=(-.35, .02, .93), rp=(-.7, .7, -.2), rc=(0, 10), lh=(.60, .115, .56), lg=(-.4, .9, 0), lw=(.65, .02, .76), lp=(.7, .7, -.2), lc=(0, 6), rf=(-.23, .11, -.19), rfr=(-16, 84), lf=(.26, .11, -.16), lfr=(20, 80), rk=(-.3, -1, .2), lk=(.3, -1, .2))
unroll('hg_atkA'); unroll('hg_atkB')
beast('hg_death', keyed([(0, HG), (.15, dict(hip=(0, -.02, -.13), hr=(5, -9, 4), sp=(8, -18, 6), nk=(12, -26, 10), rh=(-.68, .86, .05), rw=(-.8, .3, .4), lh=(.70, .80, .0), lw=(.8, .2, .4))), (.42, dict(hip=(.02, -.20, .02), hr=(0, 16, 0), sp=(0, 26, 0), nk=(0, 6, 0), rh=(-.46, .42, .36), rw=(-.1, -.7, .7), lh=(.48, .42, .30), lw=(.1, -.7, .7), rf=(-.215, .13, -.20), rfr=(-10, 56), lf=(.215, .13, -.16), lfr=(12, 52), rk=(-.2, -.6, 1), lk=(.2, -.6, 1))), (.56, dict(hip=(.02, -.21, .04), sp=(2, 24, 2), nk=(4, 10, 4))), (.86, HL), (.94, dict(hip=(.02, -.245, .18), nk=(14, -56, 10))), (1.04, HL), (1.5, dict(hold=True))]), False)
on()
if __name__ == '__main__':
    pickle.dump((CL, META, J), open((_P.OUT+'/clips.pkl'), 'wb')); print(len(CL), 'clips', round(sum(len(v[0]) for v in CL.values())/30, 1), 's')
    import cv2; names = [k for k in CL if k not in ('idle', 'death', 'hit', 'kneel', 'win', 'dance', 'roll')]; cell = 124; nf = 8; cols = 2; rows = (len(names)+1)//2
    def sheet(names, fn):
        rows = (len(names)+1)//2; im = np.full((rows*(cell*2+4), cols*(nf*cell+8), 3), 24, np.uint8)
        for n, k in enumerate(names):
            L, h = CL[k]; D, P = fk(L, h, J); x0 = (n % 2)*(nf*cell+8); y0 = (n//2)*(cell*2+4)
            for f in range(nf):
                i = int(round(f*(len(L)-1)/(nf-1))); p = P[i]
                for v, (ax, sg) in enumerate(((2, 1), (0, -1))):
                    q = lambda a: (int(x0+f*cell+cell/2+sg*a[ax]*52), int(y0+v*cell+cell-10-a[1]*55))
                    for b in range(NB):
                        if PARI[b] >= 0: c = (90, 90, 255) if BONES[b].endswith('_r') else (255, 170, 80) if BONES[b].endswith('_l') else (220, 220, 220); cv2.line(im, q(p[PARI[b]]), q(p[b]), c, 2, cv2.LINE_AA)
                    cv2.circle(im, q(p[I_['Head']]+qrot(D[i, I_['Head']], np.array([0, .1, .02]))), 6, (220, 220, 220), 1, cv2.LINE_AA)
                    for s, c in (('r', (80, 255, 120)), ('l', (80, 220, 255))):
                        if s == 'l' and not k.startswith(('bow', 'dag')): continue
                        hd = p[I_['hand_'+s]]; d = qrot(D[i, I_['hand_'+s]], np.array([0, 0, 1.])); a, b = (-.6, .8) if k.startswith(('staff', 'fl')) else (-.6, .6) if s == 'l' and k.startswith('bow') else (-.3, .8) if k.startswith('maul') else (0, .45); cv2.line(im, q(hd+d*a), q(hd+d*b), c, 1, cv2.LINE_AA)
            cv2.putText(im, f'{k} {META[k]["len"]}s hit {META[k]["hit"]}', (x0+4, y0+12), 0, .42, (120, 230, 255), 1, cv2.LINE_AA)
        cv2.imwrite(fn, im)
    sheet(names[:26], (_P.TMP+'/c1.png')); sheet(names[26:], (_P.TMP+'/c2.png'))
