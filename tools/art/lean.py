"""lean.py: makes the pictures for the headset smaller to load, without touching how they look.
A picture is packed in blocks of 16 bytes. The zip on top of it can only save where bytes repeat, and two blocks that look alike almost never have the same bytes. So: where a block looks like one that was written shortly before it (the zip looks 32 KB back), it gets the bytes of that one. What "looks alike" may mean stands in KEEP: the largest difference, as an average over the block, in steps out of 255.
With a second number behind it that is only for blocks full of detail, and a smooth one, where a pattern of equal blocks would show, may differ less: down to three tenths where nothing varies, all of it where the detail (its spread) reaches that number.
    python tools/art/lean.py                 all pictures named in KEEP which have not been through here
    python tools/art/lean.py -n              only says what it would save (nature=3:10 behind it tries other numbers)
A picture that has been through here says so in its head (lean), so nothing goes through twice. packworld.py, places.py and tone.py (nature) write new ones: run this once after them"""
import gzip, json, os, struct, subprocess, sys, numpy as np, cv2
from numba import njit
try: import paths as _P
except ImportError: from tools.art import paths as _P
FP = _P.SITE+'/assets/fp'; ASTC = os.environ.get('ASTCENC', 'astcenc')
KEEP = {'macro': 2.4, 'light': 1.6, 'splat': 3.0, 'nature': (3.0, 10), 'places.a': 3.2, 'places.b': 3.2}
@njit(cache=True)
def alike(P, M, B, T, back=2040):
    """P: blocks x points (float32), M: their averages, B: blocks x 2 (uint64), changed in place. T: largest average square, one for each block. -> how many were changed, the sum of squares that were added"""
    n, m = P.shape; hit = 0; add = 0.; last = 0; src = np.arange(n)
    for i in range(1, n):
        best = T[i]*m; at = -1; lo = max(0, i-back)
        if last and i-last >= lo:          # the zip likes one long piece more than many short ones: go on where the last one came from
            j = i-last; d = 0.; lim = best*1.6
            for k in range(m):
                e = P[i, k]-P[src[j], k]; d += e*e
                if d > lim: break
            if d <= lim: best = d*.6; at = j
        for j in range(i-1, lo-1, -1):
            s = src[j]; q = M[i]-M[s]
            if q*q*m >= best: continue
            d = 0.
            for k in range(m):
                e = P[i, k]-P[s, k]; d += e*e
                if d >= best: break
            if d < best: best = d; at = j
        if at >= 0:
            s = src[at]; d = 0.
            for k in range(m): d += (P[i, k]-P[s, k])**2
            src[i] = s; B[i, 0] = B[s, 0]; B[i, 1] = B[s, 1]; last = i-at; hit += 1; add += d
        else: last = 0
    return hit, add
def seen(body, w, h, block):
    """how the blocks look: blocks x (points x 4)"""
    bx, by = map(int, block.split('x')); t = _P.TMP+'/lean'; open(t+'.astc', 'wb').write(b'\x13\xab\xa1\x5c'+bytes([bx, by, 1])+w.to_bytes(3, 'little')+h.to_bytes(3, 'little')+b'\x01\0\0'+body); subprocess.run([ASTC, '-dl', t+'.astc', t+'.png', '-silent'], check=True)
    a = cv2.imread(t+'.png', cv2.IMREAD_UNCHANGED).astype(np.float32); X, Y = -(-w//bx), -(-h//by); a = np.pad(a, ((0, Y*by-h), (0, X*bx-w), (0, 0)), mode='edge'); return a.reshape(Y, by, X, bx, a.shape[2]).transpose(0, 2, 1, 3, 4).reshape(Y*X, -1)
def room(P, tol, calm):
    """how far each block may be off, squared"""
    return np.full(len(P), tol*tol) if not calm else (tol*np.minimum(1, .3+.7*P.reshape(len(P), -1, 4).std(1).max(1).astype(float)/calm))**2
def lean(name, tol, write=True):
    tol, calm = tol if isinstance(tol, tuple) else (tol, 0)
    f = f'{FP}/{name}.astc.gz'; b = gzip.open(f).read(); n = struct.unpack('<I', b[:4])[0]; head = json.loads(b[4:4+n]); was = os.path.getsize(f)
    if head.get('lean'): return print(f'{name}: has been through here'), 0
    body = np.frombuffer(b[4+n:], np.uint64).reshape(-1, 2).copy(); at = 0; hits = total = 0; err = 0.; bx, by = map(int, head['block'].split('x'))
    for l in head['levels']:
        w, h = l[:2]; k = -(-w//bx)*-(-h//by)
        for _ in range(head.get('depth') or 1):
            part = body[at:at+k]; at += k
            if k < 64: continue
            P = seen(part.tobytes(), w, h, head['block']); c, e = alike(P, P.mean(1), part, room(P, tol, calm)); hits += c; err += e/P.shape[1]; total += k
    assert at == len(body), (at, len(body)); head['lean'] = tol; j = json.dumps(head).encode(); j += b' '*((4-len(j) % 4) % 4); z = gzip.compress(struct.pack('<I', len(j))+j+body.tobytes(), 9, mtime=0); print(f'{name}: {was/1e6:.2f} -> {len(z)/1e6:.2f} MB, {hits/total*100:.0f} % of the blocks taken from a neighbour, on the whole {(err/total)**.5:.2f} steps of 255 off')
    if write: open(f, 'wb').write(z)
    return len(z)
if __name__ == '__main__':
    a = [q for q in sys.argv[1:] if q != '-n']
    for q in a or KEEP: lean(q.split('=')[0], (*map(float, q.split('=')[1].split(':')), 0)[:2] if '=' in q else KEEP[q], '-n' not in sys.argv)
