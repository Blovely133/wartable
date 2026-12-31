"""what the game has to know about a new beast: his number, how high he stands, the circle he stands in, his little figure on the war table, his place in the packer. kit.sh calls it:
    know.py first <name> <number> <letters_> <metres high> [folder of the sculpt]     lays the patterns into your folder: line.py, moves/<name>.py, show.json, know.json. Nothing that lies there is overwritten
    know.py                                                                          writes know.json into the game (again whenever a number has changed)
He lives nowhere yet after that: BEASTS (life, blows, worth) and CAMPS (who comes together) in js/data.js are written by hand, last of all."""
import sys, os, re, json
D = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); W = os.environ['W'].rstrip('/')+'/'; rd = lambda f: open(f, encoding='utf8', newline='').read()
def put(f, s): open(f+'.new', 'w', encoding='utf8', newline='').write(s); os.replace(f+'.new', f)
def once(s, a, b): assert s.count(a) == 1, f'not once but {s.count(a)} times: {a[:70]}'; return s.replace(a, b)
if sys.argv[1:2] == ['first']:
    name, no, letters, high = sys.argv[2:6]; raw = sys.argv[6] if len(sys.argv) > 6 else name; high = float(high); great = high > 2.3; letters = letters.rstrip('_')+'_'
    assert re.fullmatch('[a-z]+', name) and re.fullmatch('[a-z]{2}_', letters), 'the name in small letters, two letters for his motions'
    if not os.path.exists('line.py'): s = rd(D+'/line.py'); s, k = re.subn(r"NAME, NO, RAW, h = .*?(?= {4,}#)", f"NAME, NO, RAW, h = '{name}', {int(no)}, '{raw}', {high:.2f}", s, count=1); assert k; s = once(s, "weapon='ram', wild='rl_'", f"weapon='{name}', wild='{letters}'"+(', great=1' if great else '')); s = once(s, 'tris=(9000, 3400, 1100), px=1024', 'tris=(11700, 4400, 1300), px=2048') if great else s; put('line.py', s)
    if not os.path.exists(f'moves/{name}.py'): s = rd(D+'/moves.py'); s = once(s, "NAME, A_ = 'ramlet', 'rl_'", f"NAME, A_ = '{name}', '{letters}'"); s = once(s, 'HEAVY = .4 ', f'HEAVY = {1. if great else .4} '); s = once(s, 'FAR = 1.79 ', f'FAR = {2.34 if great else 1.79} '); put(f'moves/{name}.py', s)
    if not os.path.exists('show.json'): put('show.json', re.sub(r'"gloamcap"', '"boar"', rd(D+'/show.json')))
    if not os.path.exists('know.json'): put('know.json', json.dumps(dict(name=name, number=int(no), high=high, circle=1.5 if great else 1. if high > 1.7 else .8, table=[round(.5+1.27*high, 2), round(.4*high, 2)], piece=[1.2, 3, 1.7]), indent=1)+'\n')
    print('line.py, moves/'+name+'.py, show.json, know.json'); sys.exit()
"""know.json: high: metres as he STANDS in idle, not as the sculpt is (tests/sizes.mjs says it) | circle: paces from his middle within which nobody else stands | table: paces high on the war table, and half as wide
piece: how rich his colours are there (1 as he is), over how many neighbours the hue is blended, how strong his light and dark is (1.7: a drawing one still reads at the size of a thumb)"""
q = json.load(open('know.json', encoding='utf8')); n, no, high, ring, (tall, wide), (rich, soft, marks) = (q[k] for k in ('name', 'number', 'high', 'circle', 'table', 'piece')); told = []
def edit(f, *steps):
    s = t = rd(W+f)
    for there, pattern, new, after in steps:          # is he there already? then only his number is written anew; else he comes behind `after`
        if re.search(there, s, re.S): s = re.sub(pattern, lambda m: new, s, count=1) if pattern else s
        else: m = re.findall(after, s, re.S); assert len(m) == 1, f'{f}: {len(m)} places for him behind {after[:60]}'; i = re.search(after, s, re.S).end(); s = s[:i]+new+s[i:]
    if s != t: put(W+f, s); told.append(f)
d = rd(W+'js/data.js'); other = re.search(rf"CAST\[{no}\] = '(\w+)'", d); assert not other or other[1] == n, f'number {no} belongs to {other[1]}'
edit('js/data.js', (rf"CAST\[{no}\] = '{n}'", None, f" CAST[{no}] = '{n}';", r"CAST\[60\] = 'treeling';"))
S = rd(W+'js/sizes.js'); s = S
for key, v in (('tall', high), ('circle', ring), ('pieces', tall)):
    m = re.search(rf'"{key}": \{{[^}}]*\}}', s, re.S); assert m, f'no "{key}" in js/sizes.js'; b = m[0]; b = re.sub(rf'"{n}": [\d.]+', f'"{n}": {v}', b) if f'"{n}": ' in b else re.sub(r'("brute": [\d.]+, )', lambda k: k[1]+f'"{n}": {v}, ', b, count=1); assert f'"{n}": {v}' in b; s = s[:m.start()]+b+s[m.end():]
if s != S: put(W+'js/sizes.js', s); told.append('js/sizes.js')
edit('js/board.js', (rf"NAMES\[{no}\] = ", rf"NAMES\[{no}\] = 'neutral_{n}'; RAD\[{no}\] = [\d.]+;", f"NAMES[{no}] = 'neutral_{n}'; RAD[{no}] = {wide}; ", r"Object\.assign\(NAMES, \{ 60: 'treeling' \}\); "))
edit('tools/art/pack.py', (rf"'rowan', 'treeling'[^\n]*'{n}'", None, f", '{n}'", r"'rowan', 'treeling'"))
edit('tools/dev/pieces.mjs', (rf"\b{n}: \['neutral_{n}'", rf"\b{n}: \['neutral_{n}'[^\]]*\]", f"{n}: ['neutral_{n}', HIGH.{n}, 3800, 1.05, {rich}, {soft}, {{ marks: {marks} }}]"+('' if f"{n}: ['neutral_{n}'" in rd(W+'tools/dev/pieces.mjs') else ', '), r"const OWN = \{ "))
print('written into the game:', ', '.join(told) or 'nothing, it knew all of it')
