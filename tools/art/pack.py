"""Packs characters and motion into small binary files for the browser. ASTC textures for the headset, WebP for everything else."""
import paths as _P
import pickle, numpy as np, json, os, sys, cv2, subprocess, struct, zlib, hashlib
sys.path.insert(0, _P.ART)
from lie import rest
from own import own as inside
OUT = _P.OUT; WEB = _P.WEB; os.makedirs(WEB, exist_ok=True); ASTC = _P.ASTC
CHARS = ['garrun', 'wrenna', 'cindra', 'maelis', 'sable', 'solenne', 'tamaya', 'zeus', 'claudia', 'marina', 'gigi', 'footman', 'acolyte', 'husk', 'priest', 'badger', 'fox', 'goblin', 'hexer', 'boar', 'brute', 'fenmaw', 'siege_sun', 'siege_dusk', 'rowan', 'treeling', 'barkram', 'hummock', 'cairnling', 'ramlet', 'bramblehare', 'gloamcap', 'bones']
HEROES = ['garrun', 'wrenna', 'cindra', 'maelis', 'sable', 'solenne', 'tamaya', 'zeus', 'claudia', 'marina', 'gigi', 'rowan', 'bones']
TIPB = dict(siege_sun='shot', siege_dusk='shot')          # the catapults: the ball in the bowl
class Bin:
    def __init__(s): s.b = bytearray()
    def add(s, a):
        a = np.ascontiguousarray(a)
        while len(s.b) % 4: s.b.append(0)
        o = len(s.b); s.b += a.tobytes(); return o
def texture(img, name, block='8x8', q=86, amask=True, quality='-medium'):
    """img: RGB(A) uint8. Writes name.webp and name.astc (header, then every mip level)"""
    a = img.copy()
    if a.shape[2] == 4 and amask: a[..., 3] = np.round(cv2.GaussianBlur(a[..., 3], (0, 0), .8)/255.*31)*255/31
    cv2.imwrite(f'{WEB}/{name}.webp', cv2.cvtColor(a, cv2.COLOR_RGBA2BGRA if a.shape[2] == 4 else cv2.COLOR_RGB2BGR), [cv2.IMWRITE_WEBP_QUALITY, q]); lv = []; data = bytearray(); f = a.astype(np.float32)
    bx, by = map(int, block.split('x')); lin = np.where(f[..., :3] > 10.31, ((f[..., :3]/255+.055)/1.055)**2.4, f[..., :3]/255/12.92); rest = f[..., 3:]/255; k = 0
    while True:
        h, w = lin.shape[:2]; s = np.where(lin > .0031308, 1.055*np.maximum(lin, 1e-9)**(1/2.4)-.055, lin*12.92); u = np.uint8(np.clip(np.concatenate([s, rest], 2)*255+.5, 0, 255)); p = (_P.TMP+f'/mip.png'); cv2.imwrite(p, cv2.cvtColor(u, cv2.COLOR_RGBA2BGRA if u.shape[2] == 4 else cv2.COLOR_RGB2BGR)); subprocess.run([ASTC, '-cs', p, (_P.TMP+'/mip.astc'), block, quality, '-silent'], check=True); b = open((_P.TMP+'/mip.astc'), 'rb').read()[16:]; lv.append([w, h, len(data), len(b)]); data += b
        if w <= 4 and h <= 4: break
        lin = cv2.resize(lin, (max(1, w//2), max(1, h//2)), interpolation=cv2.INTER_AREA).reshape(max(1, h//2), max(1, w//2), 3); rest = cv2.resize(rest, (max(1, w//2), max(1, h//2)), interpolation=cv2.INTER_AREA).reshape(max(1, h//2), max(1, w//2), -1) if rest.shape[2] else rest.reshape(h, w, 0)[:max(1, h//2), :max(1, w//2)]
    head = json.dumps(dict(block=block, levels=lv)).encode(); head += b' '*((4-len(head) % 4) % 4); open(f'{WEB}/{name}.astc', 'wb').write(struct.pack('<I', len(head))+head+bytes(data)); return os.path.getsize(f'{WEB}/{name}.webp'), len(data)
HALF = ('gloamcap', 'hummock', 'barkram')          # the relief of the great ones is packed at half its size: at 3 m nobody can see it, and it saves 1.3 MB (compared on 28 December)
def slopes(im, name, block='6x6', q=90, half=False):
    """the relief of a beast (live.py: slopes), x to the right, y down, z away from the skin. Its smaller versions are means of the slopes, not of colours. In the .astc x lies in red and y in alpha, in the .webp in red and green: js/actors.js, SLOPE"""
    f = im.astype(np.float32)/127.5-1; s = f[..., :2]/np.maximum(f[..., 2:], .2); lv = []; data = bytearray(); p = _P.TMP+'/lean.png'
    if half: s = cv2.resize(s, (s.shape[1]//2, s.shape[0]//2), interpolation=cv2.INTER_AREA); z = 1/np.sqrt(1+(s*s).sum(-1, keepdims=True)); im = np.uint8(np.clip(np.round((np.dstack([s*z, z])*.5+.5)*255), 0, 255))
    cv2.imwrite(f'{WEB}/{name}.webp', cv2.cvtColor(im, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_WEBP_QUALITY, q])
    while True:
        h, w = s.shape[:2]; z = 1/np.sqrt(1+(s*s).sum(-1, keepdims=True)); cv2.imwrite(p, np.uint8(np.clip(np.round((np.dstack([s*z, z])*.5+.5)*255), 0, 255))[..., ::-1]); subprocess.run([ASTC, '-cl', p, _P.TMP+'/lean.astc', block, '-thorough', '-normal', '-silent'], check=True); b = open(_P.TMP+'/lean.astc', 'rb').read()[16:]; lv.append([w, h, len(data), len(b)]); data += b
        if w <= 4 and h <= 4: break
        s = cv2.resize(s, (max(1, w//2), max(1, h//2)), interpolation=cv2.INTER_AREA)
    head = json.dumps(dict(block=block, levels=lv)).encode(); head += b' '*((4-len(head) % 4) % 4); open(f'{WEB}/{name}.astc', 'wb').write(struct.pack('<I', len(head))+head+bytes(data)); return os.path.getsize(f'{WEB}/{name}.webp'), len(data)
def pack_mesh(o, B, skinned=True):
    L = [np.asarray(l, np.int64) for l in o['lods']]; used = np.zeros(len(o['V']), bool); order = []; pos = {}
    allI = np.concatenate(L); _, first = np.unique(allI, return_index=True); vs = allI[np.sort(first)]; mp = np.full(len(o['V']), -1); mp[vs] = np.arange(len(vs)); n = len(vs); assert n < 65536, n
    V = o['V'][vs]; c = (V.max(0)+V.min(0))/2; S = float(np.abs(V-c).max())*1.0001; p = np.zeros((n, 4), np.int16); p[:, :3] = np.round((V-c)/S*32767); nn = np.zeros((n, 4), np.int8); N = o['N'][vs]; nn[:, :3] = np.round(N/np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6)*127); nn[:, 3] = np.round(np.clip(o['ao'][vs], 0, 1)*127); u = np.uint16(np.clip(o['U'][vs], 0, 1)*65535+.5); d = dict(n=n, c=[round(float(x), 5) for x in c], s=S, p=B.add(p), nm=B.add(nn), uv=B.add(u), lod=[])
    if skinned: w = o['bw'][vs]; q = np.floor(w*255+.5).astype(int); q[:, 0] += 255-q.sum(1); d['b'] = B.add(o['bi'][vs].astype(np.uint8)); d['w'] = B.add(np.clip(q, 0, 255).astype(np.uint8))
    for l in L: d['lod'].append([B.add(mp[l].astype(np.uint16)), len(l)])
    return d
def lying(c, o, clip, ph):
    """how this figure comes to lie after a fall (lie.py). It takes a second each, so what is known is kept as long as body and motion stay the same"""
    F = f'{_P.TMP}/lie.json'; known = json.load(open(F)) if os.path.exists(F) else {}; crc = 0
    for a in (o['V'], o['bi'], o['bw'], o['J'], o['lods'][0], o['lods'][1], *clip): crc = zlib.crc32(np.ascontiguousarray(a), crc)
    stamp = '%08x' % zlib.crc32(open(_P.ART+'/lie.py', 'rb').read().replace(b'\r\n', b'\n'), crc)
    if known.get(c, [0])[0] != stamp: known[c] = [stamp, rest(o, clip, ph)]; json.dump(known, open(F, 'w'))
    return known[c][1]
def main(which=None, tex=True):
    # shapes are packed for everybody, paint only for those named. The stamps tell tests/paint.mjs whether the two still belong together
    PF = f'{WEB}/paint.json'; stamps = json.load(open(PF)) if os.path.exists(PF) else {}; sha = lambda f: hashlib.sha1(open(f, 'rb').read()).hexdigest()[:12]
    B = Bin(); J = dict(chars={}, clips={}); CL, META, J0 = pickle.load(open(OUT+'/clips.pkl', 'rb'))
    for k, (L, h, *o_) in CL.items(): m = META[k]; J['clips'][k] = dict(n=len(L), q=B.add(np.round(L*32767).astype(np.int16)), h=B.add(np.round(np.clip(h, -4, 4)*8000).astype(np.int16)), loop=int(m['loop']), hit=m['hit'], speed=m['speed'], **(dict(ob=[int(i) for i in o_[0][0]], o=B.add(np.round(np.clip(o_[0][1], -4, 4)*8000).astype(np.int16))) if o_ else {}))          # ob, o: stones that are also pushed (be16)
    for c in CHARS:
        if not os.path.exists(f'{OUT}/{c}.pkl') or c in os.environ.get('WARTABLE_SKIP', '').split(): print('left out', c); continue
        o = pickle.load(open(f'{OUT}/{c}.pkl', 'rb')); d = pack_mesh(o, B); ix = {n: i for i, n in enumerate(o['names'])}; own = o.get('clips'); clip = lambda L, h, m: dict(n=len(L), q=B.add(np.round(np.clip(L, -1, 1)*32767).astype(np.int16)), h=B.add(np.round(np.clip(h, -4, 4)*8000).astype(np.int16)), loop=int(m['loop']), hit=round(float(m['hit']), 4), speed=round(float(m['speed']), 4))
        if own: d['clips'] = {k: clip(*v) for k, v in own.items()}; d['nb0'] = len(o['names'])
        d['tb'] = ix.get(TIPB.get(c), ix.get('weapon', ix.get('hand_r', 13))); d.update(par=[int(x) for x in o['par']], J=np.round(o['J'], 4).ravel().tolist(), names=[] if own else o['names'][22:], size=o['size'], meta=o['meta'], ph=1 if own else round(float(o['J'][0][1]/J0[0][1]), 4), chains=[dict(b=[ix[b] for b in q['bones']], end=np.round(q['end'], 4).tolist(), k=q['stiff'], d=q['drag'], g=q['grav'], r=q['rad'], t=q['kind']) for q in o['chains']], paint='%08x' % zlib.crc32(np.ascontiguousarray(o['tex']), 0 if o.get('slope') is None else zlib.crc32(np.ascontiguousarray(o['slope'])))); J['chars'][c] = d
        if not own and not o['meta'].get('wild') and o['meta'].get('weapon') not in ('boss', 'troll', 'hog', 'wood', 'ram'): d['meta'] = dict(o['meta'], lie=lying(c, o, CL['death'], d['ph']))          # the beasts have falls of their own
        if c in HEROES: d['meta'] = dict(d['meta'], own=inside(o))          # what they see of themselves
        if tex and (which is None or c in which): print(c, 'verts', d['n'], 'lods', [l[1]//3 for l in d['lod']], 'tex', texture(o['tex'], c)); stamps[c] = [d['paint'], sha(f'{WEB}/{c}.webp'), sha(f'{WEB}/{c}.astc')]
        if tex and (which is None or c in which) and o.get('slope') is not None: print(c, 'relief', slopes(o['slope'], c+'_n', half=c in HALF)); stamps[c] += [sha(f'{WEB}/{c}_n.webp'), sha(f'{WEB}/{c}_n.astc')]
    json.dump(stamps, open(PF, 'w'), indent=0); open(f'{WEB}/actors.bin', 'wb').write(B.b); json.dump(J, open(f'{WEB}/actors.json', 'w'), separators=(',', ':')); print('actors', len(B.b)//1024, 'KB', os.path.getsize(f'{WEB}/actors.json')//1024, 'KB')
if __name__ == '__main__': main([a for a in sys.argv[1:] if a[0] != '-'] or None, '-m' not in sys.argv)
