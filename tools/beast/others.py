"""nobody else may change when one beast is packed. pack.py measures everybody anew from the figures in art/out, and leaves out whoever is missing there; so kit.sh calls this before and after:
    others.py before              keeps the packed files of the game in art/tmp/before
    others.py after <name>        is everybody still there, with the same shape? Then all the others get their numbers (meta, stamps) back as they were. If not, the packed files go back and it stops"""
import sys, os, json, gzip, shutil
W = os.environ['W']+'/assets/fp/'; B = 'art/tmp/before/'; F = ('actors.bin.gz', 'actors.json', 'paint.json'); rd = lambda f: open(f, encoding='utf-8', newline='').read()
def put(f, o, like): open(f+'.new', 'w', encoding='utf-8', newline='').write((json.dumps(o, separators=(',', ':')) if '": ' not in like[:3000] else json.dumps(o))+('\n' if like.endswith('\n') else '')); os.replace(f+'.new', f)
if sys.argv[1] == 'before':
    os.makedirs(B, exist_ok=True)
    for f in F: shutil.copyfile(W+f, B+f)
    sys.exit()
n = sys.argv[2]; a, b = json.loads(rd(B+F[1])), json.loads(rd(W+F[1])); x, y = (gzip.decompress(open(d+F[0], 'rb').read()) for d in (B, W)); new = b['chars'].get(n)
gone = [k for k in a['chars'] if k not in b['chars']]+[k for k in a['clips'] if k not in b['clips']]; shape = lambda c, z: (z[c['p']:c['p']+c['n']*8], z[c['uv']:c['uv']+c['n']*4])
if gone or not new:
    for f in F: shutil.copyfile(B+f, W+f)
    sys.exit(f'STOPPED, the packed files are as before. Not packed: {gone or n}. Lay their .pkl into art/out (or: whose motions are missing in tools/art/moves?)')
other = [k for k, c in a['chars'].items() if k != n and shape(c, x) != shape(b['chars'][k], y)]
for k, c in a['chars'].items():
    if k != n: b['chars'][k]['meta'] = c['meta']
put(W+F[1], b, rd(B+F[1])); s, t = json.loads(rd(B+F[2])), json.loads(rd(W+F[2])); s[n] = t[n]; put(W+F[2], s, rd(B+F[2])); wild = new['meta'].get('wild', '?'); print(f"{n}: {new['n']} points, triangles {[l[1]//3 for l in new['lod']]}, motions {[k[len(wild):] for k in b['clips'] if k.startswith(wild)]}")
if other: print('CAREFUL, these have another shape than before, their figures in art/out are not the ones the game was packed from:', other)
