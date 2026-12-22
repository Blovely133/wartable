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
def limb(S, T, l1, l2, pole, a0, n0):
    d = T-S; L = np.linalg.norm(d); L2 = np.clip(L, abs(l1-l2)+.01, (l1+l2)*.9985); u = d/max(L, 1e-6); T = S+u*L2; p = pole-u*(pole@u); p /= max(np.linalg.norm(p), 1e-6); c = (l1*l1+L2*L2-l2*l2)/(2*l1*L2); E = S+u*l1*c+p*l1*np.sqrt(max(0, 1-c*c)); n = np.cross(E-S, T-E)
    if np.linalg.norm(n) < 1e-5: n = np.cross(-p, u)
    R0 = frame3(np.array(a0, float), np.array(n0, float)); return m2q(frame3(E-S, n)@R0.T), m2q(frame3(T-E, n)@R0.T), T
def arm(D, P, s, T, pole, grip=None, fing=None, clav=(0, 0), twist=.55):
    """turns one arm so the hand lands on T; grip = where the thumb side of the fist points"""
    k = 'lr'.index(s); sg = 1 if s == 'l' else -1; ci, ui, li, hi = (I_[f'{b}_{s}'] for b in ('clavicle', 'upperarm', 'lowerarm', 'hand')); sp = I_['spine_03']; cq = qmul(aa((0, 0, 1), sg*clav[0]), aa((0, 1, 0), -sg*clav[1])); D[ci] = qmul(D[sp], cq); P[ci] = P[sp]+qrot(D[sp], J[ci]-J[sp]); P[ui] = P[ci]+qrot(D[ci], J[ui]-J[ci]); l1 = np.linalg.norm(J[li]-J[ui]); l2 = np.linalg.norm(J[hi]-J[li]); D[ui], D[li], T = limb(P[ui], np.asarray(T, float), l1, l2, np.asarray(pole, float), (sg, 0, 0), (0, -sg, 0)); P[li] = P[ui]+qrot(D[ui], J[li]-J[ui]); P[hi] = P[li]+qrot(D[li], J[hi]-J[li]); fa = (P[hi]-P[li])/l2
    if grip is None: D[hi] = D[li].copy(); return
    g = np.asarray(grip, float); g = g/np.linalg.norm(g); f = np.asarray(fing, float) if fing is not None else fa; f = f-g*(f@g); f = f/max(np.linalg.norm(f), 1e-6); D[hi] = m2q(np.stack([f, g, np.cross(f, g)], 1)@np.stack([[sg, 0, 0], [0, 0, 1], np.cross([sg, 0, 0], [0, 0, 1])], 1).T); r = qmul(D[hi], qinv(D[li])); w = r[:3]@fa; t = 2*np.arctan2(w, r[3]); t = (t+np.pi) % (2*np.pi)-np.pi; D[li] = qmul(aa(fa, np.degrees(t)*twist), D[li])
def leg(D, P, s, T, yaw, pitch, pole):
    ti, ci, fi, bi = (I_[f'{b}_{s}'] for b in ('thigh', 'calf', 'foot', 'ball')); pv = I_['pelvis']; P[ti] = P[pv]+qrot(D[pv], J[ti]-J[pv]); l1 = np.linalg.norm(J[ci]-J[ti]); l2 = np.linalg.norm(J[fi]-J[ci]); D[ti], D[ci], T = limb(P[ti], np.asarray(T, float), l1, l2, np.asarray(pole, float), (0, -1, 0), (1, 0, 0)); P[ci] = P[ti]+qrot(D[ti], J[ci]-J[ti]); P[fi] = P[ci]+qrot(D[ci], J[fi]-J[ci]); D[fi] = eul(yaw, pitch); D[bi] = eul(yaw, max(0, 0)); P[bi] = P[fi]+qrot(D[fi], J[bi]-J[fi])
KEYS = dict(hip=3, hr=3, sp=3, nk=3, rh=3, rg=3, rp=3, rc=2, lh=3, lg=3, lp=3, lc=2, rf=3, rfr=2, lf=3, lfr=2, two=1, rk=3, lk=3)
STAND = dict(hip=(0, -.012, 0), hr=(0, 0, 0), sp=(0, 0, 0), nk=(0, 0, 0), rh=(-.27, .88, .06), rg=(0, .1, 1), rp=(-.5, -.3, -1), rc=(0, 0), lh=(.27, .88, .06), lg=(0, .1, 1), lp=(.5, -.3, -1), lc=(0, 0), rf=(-.12, .10, -.09), rfr=(-14, 0), lf=(.12, .10, .03), lfr=(10, 0), two=0, rk=(-.12, 0, 1), lk=(.12, 0, 1))
def vec(d): return np.concatenate([np.atleast_1d(np.array(d[k], float)) for k in KEYS])
def split(v):
    out = {}; i = 0
    for k, n in KEYS.items(): out[k] = v[i:i+n]; i += n
    return out
def solve(p, loop_t=0.):
    D = np.zeros((NB, 4)); D[:, 3] = 1; P = J.copy(); D[0] = eul(*p['hr']); P[0] = J[0]+p['hip']; 
    for i, b in enumerate(('spine_01', 'spine_02', 'spine_03')): q = I_[b]; w = (.30, .34, .36)[i]; D[q] = qmul(D[PARI[q]], eul(*(p['sp']*w))); P[q] = P[PARI[q]]+qrot(D[PARI[q]], J[q]-J[PARI[q]])
    for i, b in enumerate(('neck_01', 'Head')): q = I_[b]; w = (.4, .6)[i]; D[q] = qmul(D[PARI[q]], eul(*(p['nk']*w))); P[q] = P[PARI[q]]+qrot(D[PARI[q]], J[q]-J[PARI[q]])
    arm(D, P, 'r', p['rh'], p['rp'], p['rg'], None, p['rc']); two = float(p['two'][0])
    if abs(two) > .01: g = p['rg']/np.linalg.norm(p['rg']); lh = P[I_['hand_r']]+g*two+np.array([.03, 0, .0]); arm(D, P, 'l', lh, p['lp'], g, None, p['lc'])
    else: arm(D, P, 'l', p['lh'], p['lp'], p['lg'], None, p['lc'])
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
