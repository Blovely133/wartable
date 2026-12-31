"""the two things for the players, out of what the camera took (bash $K show <mark> does both)
shots/show.jpg, 2000 x 1100: large on top the beast in his camp, five small ones below. shots/show.gif: the film, under 6 MB.
show.json says where the camera stands. One word for one picture: big (large) and side, behind, blow, roar, beside (the row below, in this order; other names: "row": ["side", ...] in show.json). What a picture knows:
  size [width, height] of the picture | spot: which camp (bash $K look a1 spots shows all), or half 0 (sun) / 1 (dusk) | side: from how far beside the sunny line (radians) | turn: how far he is turned away from you (0: he looks at you, 1.571: you see his right side, 3.1416: his back)
  dist, fov, up (height of the eyes), look (height they look at), aim (metres to the side) | clip and t: a motion and its second | x, z: where he stands, in paces | who [[name, to the side, towards you, turn], ...]: who stands with him | cut [x, y, zoom]: which part is shown (.5, .5, 1: the middle, all of it)
  film: size, spot, dist, fov, look, turn (how he stands before he notices you), wakes (at which second), long (seconds), fps, wide (of the gif), rest (how long the last picture stays), follow (1: the eyes go down with him when he comes near, as they do by themselves for everything under 2.3 m; 0: the camera stands still)"""
import json, os, sys, cv2, numpy as np
from PIL import Image
mark = sys.argv[1]; J = json.load(open('show.json', encoding='utf8')); W, H, G = 2000, 1100, 8; row = J.get('row') or [n for n in ('side', 'behind', 'blow', 'roar', 'beside') if n in J]; n = max(1, len(row)); w = (W-G*(n-1))//n; h = 306; top = H-h-G; out = np.full((H, W, 3), 12, np.uint8)
def fit(name, w, h):
    a = cv2.imread(f'shots/{mark}_{name}.jpg')
    if a is None: print('no picture', name); return np.full((h, w, 3), 40, np.uint8)
    cx, cy, zoom = J[name].get('cut', (.5, .5, 1)); k = max(w/a.shape[1], h/a.shape[0])*zoom; b = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC); x = int(np.clip(b.shape[1]*cx-w/2, 0, b.shape[1]-w)); y = int(np.clip(b.shape[0]*cy-h/2, 0, b.shape[0]-h)); return b[y:y+h, x:x+w]
if os.path.exists(f'shots/{mark}_big.jpg'):
    out[:top] = fit('big', W, top)
    for i, q in enumerate(row): x = i*(w+G); out[top+G:, x:x+w] = fit(q, w, h)
    cv2.imwrite('shots/show.new.jpg', out, [1, 92]); os.replace('shots/show.new.jpg', 'shots/show.jpg'); print('shots/show.jpg', out.shape[1], 'x', out.shape[0], f"{os.path.getsize('shots/show.jpg')/1e6:.2f} MB")
def film(src, out, wide, most, rest):
    """cut into pictures, in real time. What stays the same from one picture to the next is not stored again. A tenth of the 255 colours is kept for the strongest ones (eyes, gills, a shining disc), or they turn grey among all the greens and browns; too heavy: coarser steps, then fewer pictures' worth of colours, then smaller"""
    m = json.load(open(src[:-4]+'.json')); a = Image.open(src).convert('RGB'); w, h = m['w'], m['h']; P0 = [a.crop((i % m['cols']*w, i//m['cols']*h, i % m['cols']*w+w, i//m['cols']*h+h)) for i in range(m['count'])]
    B = np.array([[0, 2], [3, 1]]); B = np.block([[4*B, 4*B+2], [4*B+3, 4*B+1]]); B = np.block([[4*B, 4*B+2], [4*B+3, 4*B+1]]); B = (B+.5)/64-.5; rnd = np.random.default_rng(1)
    def table(px, n):          # the colours lie where the eye sees differences: hue counts more than light, or a plum brown cap turns grey
        px = px[rnd.integers(0, len(px), 30000)].astype(np.float32).reshape(-1, 1, 3)/255; q = cv2.cvtColor(px, cv2.COLOR_RGB2LAB).reshape(-1, 3)*np.float32([1, 1.7, 1.7]); cv2.setRNGSeed(1); c = cv2.kmeans(q, n, None, (3, 14, .3), 1, cv2.KMEANS_PP_CENTERS)[2]/np.float32([1, 1.7, 1.7]); return np.clip(cv2.cvtColor(c.reshape(-1, 1, 3), cv2.COLOR_LAB2RGB)*255+.5, 0, 255).astype(int).ravel().tolist()
    for wide, colours, same in [(wide, 250, 6), (wide, 250, 9), (wide, 250, 12), (wide, 180, 14), (wide-60, 180, 14), (wide-120, 140, 15)]:
        size = (wide, round(h*wide/w)); P = [np.asarray(q.resize(size, Image.LANCZOS)).astype(np.int16) for q in P0]; first = P[0].reshape(-1, 3); moves = np.concatenate([q[np.abs(q-P[0]).max(2) > 24] for q in P[1:]]+[first[:9]]); hot = moves[(moves.max(1)-moves.min(1) > 90) & (moves[:, 0:3].max(1) > 120)]; n = colours//10 if len(hot) > 40 else 0
        pal = table(first, (colours-n)*2//5)+table(moves, colours-n-(colours-n)*2//5)+(table(hot, n) if n else []); T = Image.new('P', (1, 1)); T.putpalette((pal+pal[:3]*256)[:768]); dots = np.tile(B, (size[1]//8+1, size[0]//8+1))[:size[1], :size[0], None]*(900/colours); Q = []; shown = None
        for q in P:
            z = np.asarray(Image.fromarray(np.clip(q+dots, 0, 255).astype(np.uint8)).quantize(palette=T, dither=Image.Dither.NONE)).copy()
            if shown is None: shown = q.copy()
            else: still = np.abs(q-shown).max(2) <= same; z[still] = 255; shown[~still] = q[~still]
            f = Image.fromarray(z, 'P'); f.putpalette((pal+[0]*768)[:768]); f.info['transparency'] = 255; Q.append(f)
        ms = round(m['step']*100)*10; Q[0].save(out, save_all=True, append_images=Q[1:], duration=[ms]*(len(Q)-1)+[int(rest*1000)], loop=0, transparency=255, disposal=1, optimize=False); mb = os.path.getsize(out)/1e6; print(f'{size[0]} x {size[1]}, {colours} colours ({n} of them for what shines), {len(Q)} pictures, {mb:.2f} MB')
        if mb < most: return
if os.path.exists(f'shots/{mark}_film.jpg'): f = J.get('film', {}); film(f'shots/{mark}_film.jpg', 'shots/show.new.gif', f.get('wide', 560), f.get('mb', 5.8), f.get('rest', .8)); os.replace('shots/show.new.gif', 'shots/show.gif'); print('shots/show.gif')
