"""Reads woods.json for the tools that build the field: mapdata.py (rules), forest.py (what is drawn), terrain.py (paint of the ground). Put it beside woods.json and layout.py in tools/art.
    mapdata.build():   from planting import rules; d.update(rules())            -> trees, blocked, camps
    forest.place():    from planting import plants; P = plants(KINDS)           -> x, z (paces), turn, size, number of the model, tint: solid trees first, then crowns that are only drawn, then hedges and bushes
    terrain.main():    from planting import dark; shade = dark(x, z)            -> 0 to 1: how much a place lies in the shade of a wood
Everything on the dusky half is the image of the sunny half through the middle; the lists keep that order (row i + n/2 is the image of row i) as long as nothing is sorted."""
import json, math, os, numpy as np
D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'woods.json')))
TOP = {'oak1': 6.88, 'oak2': 7.92, 'oak3': 5.77, 'oak4': 7.27, 'fir1': 8.14, 'fir2': 7.24, 'fir3': 8.64, 'twist1': 7.06, 'twist2': 6.72, 'twist3': 7.09, 'dead1': 6., 'dead2': 6.4, 'bush': 1.07, 'hedge': 1.9}          # metres that each model is high at size 1
def one_of(i, k): return (i*2654435761 >> 7) % k
MOOD = {(0, 0): (1, 1, 3, 0), (0, 1): (0, 2, 2, 1), (1, 0): (3, 1, 3, 1), (1, 1): (2, 1, 2, 3)}          # (dusky, second wood): leaves for the colours 0 to 3 of woods.json. Sunny: 0 olive, 1 deep green, 2 ochre, 3 dark green; dusky: 0 crimson, 1 violet grey, 2 rust, 3 slate
def tint(x, z, c):
    """the colour of leaves at a place. Every wood has a mood of its own, so one knows where one is: between the lane at the left and the middle one moss and deep green, below the middle one straw and ochre; on the other side cold slate and rust. 4 stays gold. Crimson is loud, so only one in seven of the rusty trees has it (red), and never a bush"""
    return c if c > 3 else MOOD[int(x > z), int((x+z > 0) != (x > z))][int(c)]
def red(i, x, z, c): return 0 if c == 2 and x > z and one_of(i, 7) == 3 else c
def model(i, family, x, z): m = D['families'][family]['models']['dusky' if x > z else 'sunny']; return m[one_of(i, len(m))]
def rules():
    """for the rules of the game. trees: x, z, kind, size of the trunk, turn, side; blocked: 200 rows of 0 and 1 (never 2: twos push harder, they belong to buildings); camps: with how far their beasts follow"""
    T = [[t[0], t[1], 0, {'gate': 1.2, 'landmark': 1.8}.get(t[7], 1.), t[5], int(t[0] > t[1])] for t in D['trees']]
    return dict(half=D['meta']['half'], trees=T, blocked=[''.join('0' if c == '0' else '1' for c in r) for r in D['closed']], camps=[dict(x=m['camp'][0], z=m['camp'][1], big=int(m['size'] != 'small'), level=m['size'], side=int(m['side'] == 'dusky'), leash=m['leash']) for m in D['mouths']])
def edge(i, x, z, family, height, near):
    """The outer edges of the field are long: 200 paces of firs in a row look like a hedge. So a few leafy trees or a dead one stand between them now and then, one fir in nine towers over the rest, and on the dusky side, where no shade falls on the lanes, all are older. Only what is drawn changes, the same on both sides. near: paces to the next tower, there nothing gets taller"""
    s = 1 if x < z else -1; a, b = x*s, z*s
    if family != 'fir' or a > -84 and b < 84: return family, height
    u = b if a < -84 else a+300; v = math.sin(.23*u+1.3)+.8*math.sin(.101*u+4.1)+.6*math.sin(.53*u+.7); hid = i % 2 and min(math.dist((a, b), p) for h in D['hidden'] for p in h['line']) < 7          # beside a hidden way every second tree stays a fir with boughs to the ground
    if v > 1.0 and not hid: return ('birch' if one_of(i, 4) == 1 else 'leafy'), 4.9*(.95+.045*one_of(i, 4))
    if v < -1.5 and one_of(i, 2) and not hid: return 'bare', 4.2*(1+.05*one_of(i, 3))
    return family, max(5.4, height*(1 if near < 12 else (.98+.07*math.sin(.37*u+2)+(.27 if one_of(i, 9) == 4 else 0))*(1 if s > 0 else 1.13)))          # smaller ones would hang their boughs into faces
def plants(kinds, top=TOP, towers=()):
    """for the drawing: every tree at its true height, every hedge and bush. top: how high each model is at size 1. towers: their places"""
    k = {n: i for i, n in enumerate(kinds)}; P = []
    def half(rows, put):
        n = len(rows)//2
        for i, r in enumerate(rows): put(i % n if n else i, r)
    def tree(i, x, z, family, height, turn, c): col = red(i, x, z, tint(x, z, c)); m = model(i, family, x, z); P.append([x, z, turn, height/top[m], k[m], col])
    gap = lambda x, z: min([math.dist((x, z), q) for q in towers] or [99]); half(D['trees'], lambda i, t: tree(i, t[0], t[1], *edge(i, t[0], t[1], t[3], t[4], gap(t[0], t[1])), t[5], t[8]))
    for q in ('fill', 'rim'): half(D[q], lambda i, t: tree(i+7, t[0], t[1], *edge(i+7, t[0], t[1], t[2], t[3], gap(t[0], t[1])), (i*2.4) % 6.283, one_of(i, 4)))
    for q in ('bushes', 'plugs'): half(D[q], lambda i, b: P.append([b[0], b[1], (i*2.4) % 6.283, b[2]/top[m], k[m], tint(b[0], b[1], one_of(i, 4))]) if (m := 'hedge' if b[2] > 1.4 and 'hedge' in k else 'bush') else 0)
    return P
def dark(x, z):
    """shade of the woods on the ground: 1 on closed ground, fading out 1.6 paces before it"""
    import cv2
    n = len(D['closed']); w = np.array([[c == '1' for c in r] for r in D['closed']], np.float32); w = cv2.GaussianBlur(cv2.resize(w, None, fx=4, fy=4, interpolation=cv2.INTER_NEAREST), (0, 0), 3.2); a = lambda v: np.float32((np.asarray(v)+n/2)*4-.5)
    return np.clip(cv2.remap(w, a(x), a(z), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)*1.25, 0, 1)
if __name__ == '__main__':
    KINDS = ['oak1', 'oak2', 'oak3', 'oak4', 'fir1', 'fir2', 'fir3', 'twist1', 'twist2', 'twist3', 'dead1', 'dead2', 'bush', 'fern', 'plant', 'rock1', 'rock2', 'rock3']; r = rules(); P = np.array(plants(KINDS)); print({a: len(b) if hasattr(b, '__len__') else b for a, b in r.items()}, 'closed', sum(s.count('1') for s in r['blocked']), 'rows for place()', P.shape, 'per model', {n: int((P[:, 4] == i).sum()) for i, n in enumerate(KINDS)}, 'sizes', P[:, 3].min().round(2), P[:, 3].max().round(2), 'hedges of 1.5 m and more', int(((P[:, 4] == 12) & (P[:, 3]*1.07 > 1.5)).sum()))
