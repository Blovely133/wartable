# the motions of a file for the page and for the measuring tools, WITHOUT packing (three seconds instead of a minute):  bash $K clips <mark>   -> files/<mark>.json, files/<mark>.bin; then CLIPS=<mark> in front of `rules`, `eyes` or `look`
import sys, os, json, pickle, numpy as np
W = os.environ['W']; sys.path.insert(0, W+'/tools/art'); mark, mine = sys.argv[1:3]; src = open(mine, encoding='utf8').read().replace('\nb.told()', '\n'); G = {}; exec(compile(src, mine, 'exec'), G); b = G['b']; os.makedirs('files', exist_ok=True)
o = b.rec; J0 = pickle.load(open(os.environ['WARTABLE_ART']+'/out/clips.pkl', 'rb'))[2]; PH = round(float(o['J'][0][1]/J0[0][1]), 4)          # the game makes the way of the hips longer for long legs, so it is stored for short ones (anims.py, beast())
NAME = dict(atkA='atk0', atkB='atk1'); D = bytearray(); J = {}
def pushed(h):
    """bones that are also pushed off their place (a heap of stones that comes apart)"""
    if h.shape[1] == 3: return {}
    o = h[:, 3:].reshape(len(h), -1, 3); own = [i for i in range(o.shape[1]) if abs(o[:, i]).max() > 5e-5]; return dict(ob=[i+1 for i in own], o=add(np.round(np.clip(o[:, own], -4, 4)*8000).astype(np.int16)))
def add(a):
    while len(D) % 4: D.append(0)
    k = len(D); D.extend(np.ascontiguousarray(a).tobytes()); return k
for k, ((L, h), loop, hit, speed) in b.clips.items(): n = k.split('_', 1)[1]; J[NAME.get(n, n)] = dict(n=len(L), q=add(np.round(np.clip(L, -1, 1)*32767).astype(np.int16)), h=add(np.round(np.clip(h[:, :3]/PH, -4, 4)*8000).astype(np.int16)), loop=int(loop), hit=round(float(hit), 4), speed=round(float(speed)/PH, 4), **pushed(h))
open(f'files/{mark}.bin.new', 'wb').write(D); os.replace(f'files/{mark}.bin.new', f'files/{mark}.bin'); json.dump(J, open(f'files/{mark}.json', 'w')); print('clips', list(J), len(D)//1024, 'KB, legs', PH)
if 'told' in sys.argv: b.told()
