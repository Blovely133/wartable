"""Cuts a film of many.mjs ("plain": 1) into a moving picture in real time.
  py -3.12 tools/dev/gif.py <film.jpg> <out.gif> [width] [megabytes] [seconds the last picture stays]
Next to the film lies <film>.json with its size, how many pictures and how far apart. Whatever stays the same from one picture to the next is not stored again, so a still camera makes a light file. If it is too heavy all the same it is made again with coarser steps, then with fewer colours, then smaller."""
import json, os, sys, numpy as np
from PIL import Image
src, out = sys.argv[1:3]; width = int(sys.argv[3]) if len(sys.argv) > 3 else 560; most = float(sys.argv[4]) if len(sys.argv) > 4 else 3.9; rest = float(sys.argv[5]) if len(sys.argv) > 5 else .5
m = json.load(open(os.path.splitext(src)[0] + '.json')); film = Image.open(src).convert('RGB'); w, h = m['w'], m['h']
shots = [film.crop((i % m['cols'] * w, i // m['cols'] * h, i % m['cols'] * w + w, i // m['cols'] * h + h)) for i in range(m['count'])]
B = np.array([[0, 2], [3, 1]])
for _ in range(2): B = np.block([[4 * B, 4 * B + 2], [4 * B + 3, 4 * B + 1]])
B = (B + .5) / 64 - .5          # a fixed pattern in place of random dots: ground that stands still does not swim
def make(width, colours, same):
    size = (width, round(h * width / w)); P = [np.asarray(s.resize(size, Image.LANCZOS)).astype(np.int16) for s in shots]
    # one table of colours for the whole film: half of it for the first picture, half for whatever moves, or the many greens of the wood would leave nothing for the figures and the light
    pick = np.concatenate([p[np.abs(p - P[0]).max(2) > 24] for p in P[1:]] + [P[0].reshape(-1, 3)[:9]]); rnd = np.random.default_rng(1); half = P[0].reshape(-1, 3); pick = pick[rnd.integers(0, len(pick), len(half))]
    tab = lambda px, n: Image.fromarray(px.astype(np.uint8).reshape(size[1], size[0], 3)).quantize(n, method=Image.MEDIANCUT, kmeans=2).getpalette()[:n * 3]
    pal = tab(half, colours // 2) + tab(pick, colours - colours // 2); table = Image.new('P', (1, 1)); table.putpalette((pal + pal[:3] * 256)[:768]); dots = np.tile(B, (size[1] // 8 + 1, size[0] // 8 + 1))[:size[1], :size[0], None] * (1100 / colours)
    Q = []; shown = None
    for p in P:
        q = np.asarray(Image.fromarray(np.clip(p + dots, 0, 255).astype(np.uint8)).quantize(palette=table, dither=Image.Dither.NONE)).copy()
        if shown is None: shown = p.copy()
        else: still = np.abs(p - shown).max(2) <= same; q[still] = 255; shown[~still] = p[~still]
        i = Image.fromarray(q, 'P'); i.putpalette((pal + [0] * 768)[:768]); i.info['transparency'] = 255; Q.append(i)
    ms = round(m['step'] * 100) * 10; Q[0].save(out, save_all=True, append_images=Q[1:], duration=[ms] * (len(Q) - 1) + [int(rest * 1000)], loop=0, transparency=255, disposal=1, optimize=False); return os.path.getsize(out) / 1e6
for width_, colours, same in [(width, 240, 5), (width, 240, 9), (width, 160, 11), (width, 112, 13), (max(480, width - 60), 112, 13), (480, 80, 15)]:
    mb = make(width_, colours, same); print(f'{out}: {width_} wide, {colours} colours, {len(shots)} pictures, {mb:.2f} MB')
    if mb < most: break
