"""python tools/dev/cmp.py <out folder of cmp.mjs> [how many of the worst pairs to draw, 6]        needs numpy and opencv (cv2)
Compares every pair of pictures point by point. A line for each: the biggest difference after a slight blur (what an eye would notice, 0 to 255), the share of points that are off by more than 2, 8 and 24, and the mean. SAME: nothing above 12 after the blur and fewer than one point in ten thousand off by more than 8; that is what rounding leaves on the edges of leaves. Anything more has to be looked at.
Writes result.txt and worst.jpg (A | B | their difference, eight times as strong). Pairs that are the same are thrown away, a run takes 600 MB otherwise; of the others the 12 worst stay. KEEP=1 keeps them all"""
import cv2, json, numpy as np, os, sys
d = sys.argv[1]; k = int(sys.argv[2]) if len(sys.argv) > 2 else 6; R = []; names = json.load(open(d + '/names.json')); here = [n for n in names if os.path.exists(f'{d}/{n}_A.png') and os.path.exists(f'{d}/{n}_B.png')]
if len(here) < len(names): print(f'{len(names) - len(here)} of {len(names)} pairs were compared before and thrown away: see result.txt, or run cmp.mjs again')
for n in here:
    a, b = [cv2.imread(f'{d}/{n}_{s}.png').astype(np.float32) for s in 'AB']; e = np.abs(a - b).max(2); q = np.abs(cv2.GaussianBlur(a, (0, 0), 2) - cv2.GaussianBlur(b, (0, 0), 2)).max(2); R.append((float(q.max()), n, *[float((e > v).mean() * 100) for v in (2, 8, 24)], float((b - a).mean()), np.unravel_index(q.argmax(), q.shape)))
R.sort(key=lambda r: (-r[0], r[1])); L = [f'{n:22s} blurred most {q:5.1f} at x {at[1]}, y {at[0]} | points off by >2: {x2:6.3f} %, >8: {x8:6.3f} %, >24: {x24:6.3f} % | mean {m:+.3f}' for q, n, x2, x8, x24, m, at in R]
if R: L.append(('SAME' if max(r[0] for r in R) < 12 and max(r[3] for r in R) < .01 else 'DIFFERENT') + f' | {len(R)} pairs, worst after the blur {R[0][0]:.1f}, at most {max(r[3] for r in R):.3f} % of the points off by more than 8')
print('\n'.join(L)); open(d + ('/result.txt' if len(here) == len(names) else '/result_again.txt'), 'w', encoding='utf-8').write('\n'.join(L) + '\n'); rows = []
for q, n, *_ in R[:k]:
    a, b = [cv2.imread(f'{d}/{n}_{s}.png') for s in 'AB']; r = np.concatenate([a, b, np.clip(128 + (b.astype(np.float32) - a) * 8, 0, 255).astype(np.uint8)], 1); cv2.putText(r, n, (12, 40), 0, 1.1, (255, 255, 255), 3); rows.append(cv2.resize(r, None, fx=.45, fy=.45, interpolation=cv2.INTER_AREA))
if rows: w = max(r.shape[1] for r in rows); cv2.imwrite(d + '/worst.jpg', np.concatenate([cv2.copyMakeBorder(r, 0, 0, 0, w - r.shape[1], cv2.BORDER_CONSTANT) for r in rows], 0), [1, 88])
if not os.environ.get('KEEP'):
    for i, (q, n, x2, x8, *_) in enumerate(R):
        if (q < 12 and x8 < .01) or i >= 12: [os.remove(f'{d}/{n}_{s}.png') for s in 'AB']
