"""The motions of the powers. Every hero has a recipe of their own, tools/art/casts/<hero>.py, and a packed file of their own, assets/fp/casts/<hero>.bin.gz.
Bodies (actors.bin.gz) and everybody's other motions (out/clips.pkl) stay as they are, so several people can work side by side and a new motion is ready in seconds.
   py -3.12 tools/art/casts.py                 every hero (without a recipe: an empty file, and the hero keeps the shared motions in CASTS)
   py -3.12 tools/art/casts.py zeus solenne    only these
   py -3.12 tools/art/casts.py zeus -s         and a sheet of stick figures: $WARTABLE_TMP/casts_zeus.png
A recipe sees everything anims.py defines (keyed, up, eul, cut, join, carry, STAND and the resting poses SI staff, KI throwing hand, BI bow, MI maul, DI daggers) and calls
   cast(0, keyed([(0, KI), (.12, dict(...)), (.30, dict(...)), (.95, KI)]), hit=.30)
0 to 3 is the power; a further part gets a letter ('2b': the landing of power 2). hit: the moment it lets go. full=True: hips and legs too, also in the middle of a run. thrust=True: a long shaft slides forward through the hand.
Instead of a number also idle, run, sprint (speed: metres a second at which the feet do not slide), atk0, atk1: then the hero stands, walks or strikes in a way of their own.
fingers=[(seconds, left, right), ...]: for hands with fingers of their own, 0 spread to 1 a fist: one number for all five, or five from the thumb to the little one. None: as they please."""
import paths as _P
import ast, gzip, json, os, struct, sys, time, numpy as np
from rig import C, IDX, NB, PARI, BONES, Rig, joints, fk, qrot, slerp
HEROES = ['garrun', 'wrenna', 'cindra', 'maelis', 'sable', 'solenne', 'tamaya', 'zeus', 'claudia', 'marina', 'gigi', 'rowan', 'bones']; HERE = _P.ART+'/casts'
OUT = os.environ.get('WARTABLE_ASSETS', _P.SITE+'/assets')+'/fp/casts'
class Lib(dict):
    """the library motions take most of the time of anims.py. They are only read when a recipe asks for one (cut)"""
    def __missing__(s, k):
        if not s: [s.update(Rig(C+f).clips(30)) for f in ('/ual1/UAL1_Standard.glb', '/ual2/UAL2_Standard.glb')]
        return dict.__getitem__(s, k)
def kit():
    """imports, functions and poses of anims.py, without working out a single one of its motions"""
    G = dict(__name__='anims', LIB=Lib(), J=joints(Rig(C+'/ual1/UAL1_Standard.glb')).astype(float), I_=IDX); skip = {'A1', 'A2', 'LIB', 'J', 'I_', 'JOG', 'SPR', 'WLK'}
    names = lambda n: {x.id for t in n.targets for x in ast.walk(t) if isinstance(x, ast.Name)}; T = ast.parse(open(_P.ART+'/anims.py', encoding='utf8').read())
    T.body = [n for n in T.body if isinstance(n, (ast.Import, ast.ImportFrom, ast.FunctionDef)) or isinstance(n, ast.Assign) and not names(n) & skip]; exec(compile(T, 'anims.py', 'exec'), G); return G
def strides(G):
    """for a run of a hero's own. stride: between walking (0) and running (1), a loop of two steps, the left foot in front in the first picture. heavy: presses the feet down, so that he strides and does not leap"""
    J, cut, tidy, leg, qmul, qinv = (G[k] for k in ('J', 'cut', 'tidy', 'leg', 'qmul', 'qinv'))
    def stride(run=.5, n=31):
        def even(name, front):
            L, h = cut(name); m = len(L)-1; x = (np.linspace(0, m, n)[:-1]+front) % m; i = x.astype(int); f = x-i; j = (i+1) % m; return slerp(L[i], L[j], np.repeat(f[:, None], NB, 1)), h[i]+(h[j]-h[i])*f[:, None]
        (A, a), (B, b) = even('Walk_Loop', 0), even('Jog_Fwd_Loop', 27); L = slerp(A, B, np.full((n-1, NB), run)); h = a*(1-run)+b*run; return tidy(np.concatenate([L, L[:1]])), np.concatenate([h, h[:1]])
    def heavy(c, press=.09, sink=.03, step=1.):
        """whatever foot is lower than `press` stands on the ground. sink: how much lower the hips are carried, step: how long the steps are"""
        L, h = c; O = []; H = []; D, P = fk(L, h, J); low = {s: float(np.minimum(P[:, IDX[f'foot_{s}'], 1]-.10, P[:, IDX[f'ball_{s}'], 1]-.02).min()) for s in 'lr'}; mid = h[:, 1].mean()
        for f in range(len(L)):
            o = h[f].copy(); o[1] = mid-sink+(o[1]-mid)*.55; d, p = fk(L[f:f+1], o[None], J); d, p = d[0].copy(), p[0].copy(); ref = P[f]
            for s in 'lr':
                i, k = IDX[f'foot_{s}'], IDX[f'ball_{s}']; t = ref[i].copy(); e = t[1]-.10-low[s]; g = min(e, ref[k][1]-.02-low[s]); q = max(0, g); y = q*q/(q+press*1.2) if q > 0 else 0; t[1] = .10+y+max(0, e-g); t[2] *= step; fo, ba = d[i].copy(), d[k].copy(); a = .10 if s == 'l' else -.10
                leg(d, p, s, t, 0, 0, (a, 0, 1)); d[i] = slerp(fo[None], np.array([[0, np.sin(a/2), 0, np.cos(a/2)]]), np.array([np.clip(1-y/.10, 0, 1)*.3]))[0]; d[k] = ba
            M = d.copy()
            for i in range(NB):
                if PARI[i] >= 0: M[i] = qmul(qinv(d[PARI[i]]), d[i])
            O.append(M); H.append(o)
        return tidy(O), np.array(H)
    return dict(stride=stride, heavy=heavy)
five = lambda v: None if v is None else [round(float(x), 3) for x in (v if hasattr(v, '__len__') else [v]*5)]
def make(hero, G):
    out = {}; f = f'{HERE}/{hero}.py'
    def cast(slot, clip, hit=0., full=False, thrust=False, loop=False, speed=0., fingers=None):
        L, h = clip; assert L.shape[1:] == (NB, 4) and 0 <= hit <= (len(L)-1)/30, (hero, slot, L.shape, hit); out[str(slot)] = (L, h, dict(n=len(L), hit=round(float(hit), 3), **{k: 1 for k, v in dict(full=full, thrust=thrust, loop=loop).items() if v}, **({'speed': round(float(speed), 3)} if speed else {}), **({'fingers': [[round(float(t), 3), *([five(l), five(r)])] for t, l, r in fingers]} if fingers else {})))
    if os.path.exists(f): exec(compile(open(f, encoding='utf8').read(), f, 'exec'), dict(G, __name__='cast', cast=cast, **strides(G)))
    return out
def pack(clips):
    b = bytearray(); J = {}
    def add(a):
        while len(b) % 4: b.append(0)
        o = len(b); b.extend(np.ascontiguousarray(a).tobytes()); return o
    for k, (L, h, m) in clips.items(): J[k] = dict(m, q=add(np.round(np.clip(L, -1, 1)*32767).astype(np.int16)), h=add(np.round(np.clip(h, -4, 4)*8000).astype(np.int16)))
    j = json.dumps(J, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4); return struct.pack('<I', len(j))+j+bytes(b)
def sheet(hero, clips, J, nf=10, cell=150):
    import cv2; im = np.full((max(1, len(clips))*(cell*2+4), nf*cell, 3), 24, np.uint8)
    for n, (k, (L, h, m)) in enumerate(clips.items()):
        D, P = fk(L, h, J); y0 = n*(cell*2+4); H = int(round(m['hit']*30)); F = sorted({int(round(f*(len(L)-1)/(nf-2))) for f in range(nf-1)} | {H})[:nf]
        for f, i in enumerate(F):
            for v, (ax, sg) in enumerate(((2, 1), (0, -1))):
                q = lambda a: (int(f*cell+cell/2+sg*a[ax]*60), int(y0+v*cell+cell-10-a[1]*62))
                for b in range(NB):
                    if PARI[b] >= 0: cv2.line(im, q(P[i][PARI[b]]), q(P[i][b]), (90, 90, 255) if BONES[b].endswith('_r') else (255, 170, 80) if BONES[b].endswith('_l') else (220, 220, 220), 2, cv2.LINE_AA)
                cv2.circle(im, q(P[i][IDX['Head']]+qrot(D[i, IDX['Head']], np.array([0, .1, .02]))), 7, (220, 220, 220), 1, cv2.LINE_AA)
            cv2.putText(im, ('lets go ' if i == H else '')+'%.2f' % (i/30), (f*cell+4, y0+14), 0, .42, (80, 255, 160) if i == H else (190, 190, 190), 1, cv2.LINE_AA)
        cv2.putText(im, f'{hero} {k}', (4, y0+2*cell-4), 0, .45, (120, 230, 255), 1, cv2.LINE_AA)
    f = f'{_P.TMP}/casts_{hero}.png'; cv2.imwrite(f, im); print(f)
if __name__ == '__main__':
    t = time.perf_counter(); which = [a for a in sys.argv[1:] if a[0] != '-'] or HEROES; assert set(which) <= set(HEROES), which; G = kit(); os.makedirs(OUT, exist_ok=True)
    for h in which:
        c = make(h, G); d = pack(c); z = gzip.compress(d, 9, mtime=0); open(f'{OUT}/{h}.bin.gz', 'wb').write(z); print(f'{h}: {" ".join(c) or "nothing of their own yet"}  {len(z)/1024:.1f} KB  {time.perf_counter()-t:.1f} s')
        if '-s' in sys.argv: sheet(h, c, G['J'])
