"""The ground: its heights and its paint. mapdata.py says where everything lies, woods.json where the woods stand; here it gets earth, grass, stone and mud.
   py -3.12 terrain.py             writes height.npy, macro.npy (the big painting, 18 points a pace) and splat.png (which tile lies where) into the folder of the world
   py -3.12 terrain.py look x z r  only a piece round (x, z), r paces to each side, as a picture: for trying out colours
The painting reaches as far as the painted world, RIM paces from the middle to each side.
What it follows: where one can walk it is light, where one cannot it is dark (12 to 15 steps of lightness by day, 10 at dusk). Quiet ground, and now and then one thing worth a look. No line that a ruler could have drawn. Nothing shines: loud colour belongs to magic and to the marks of the two sides.
The colours are those the player likes (tone.py): brown earth, worn stone, dull green, and at dusk slate instead of violet. So the finished painting needs no second treatment."""
import paths as _P
import inspect, os, sys, math, zlib, numpy as np, cv2, numba as nb
sys.path.insert(0, _P.ART); import mapdata as md, planting
OUT = _P.WORLD+'/'; RIM = md.RIM; N = 4096; K = N/(2*RIM); S = md.smooth; R2 = math.sqrt(2)
C = lambda h: np.array([int(h[i:i+2], 16)/255 for i in (1, 3, 5)], np.float32)
def mix(a, b, t): return a+(b-a)*np.asarray(t)[..., None]
def tone(s, sun, dusk): return mix(C(sun), C(dusk), s)
def up(F, k, x, z):
    if np.ndim(x) == 1 and len(x) > 30000: return np.concatenate([up(F, k, x[i:i+30000], z[i:i+30000]) for i in range(0, len(x), 30000)])
    return cv2.remap(F[k], np.float32((x+RIM)*md.FINE), np.float32((z+RIM)*md.FINE), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def fields():
    f = _P.TMP+'/fields_%d.npz' % zlib.crc32(b''.join(open(_P.ART+'/'+n, 'rb').read() for n in ('mapdata.py', 'woods.json'))+inspect.getsource(gather).encode())
    if os.path.exists(f): return dict(np.load(f))
    F = gather(); np.savez(f, **F); return F
def gather():
    F = dict(md.fields()); X, Z = F['x'], F['z']; near = lambda p: np.minimum(np.hypot(X-p[0], Z-p[1]), np.hypot(X+p[0], Z+p[1])); F['court'] = near(md.HEART); F['pool'] = near(md.FOUNTAIN)
    F['house'] = np.float32(np.minimum.reduce([np.hypot(X-b[2], Z-b[3])-md.RAD[b[0]] for b in md.ALLB if b[0] not in ('heart', 'fountain')]))          # how far from the wall of the next tower or barracks
    g = np.gradient(md.fine()); F['steep'] = np.float32(np.hypot(*g)*md.FINE); q = cv2.GaussianBlur(F['wd']-F['fd'], (0, 0), .62*md.FINE); F['wd'], F['fd'] = np.maximum(q, 0), np.maximum(-q, 0); return F          # the rules know the woods as squares one pace wide; the painting must not show them
def paint(x, z, F):
    """colour and tiles at any places. x, z: arrays of paces"""
    u = lambda k: up(F, k, x, z); n = md.fbm; shape = x.shape+(3,); e = np.maximum(np.abs(x), np.abs(z)); big, mid, fin = n(x, z, .035, 21, 4), n(x, z, .17, 22, 4), n(x, z, .9, 23, 3); wob, w2, w3 = (n(x, z, .35, 11)-.5)*2, (n(x, z, 1.1, 12)-.5)*2, (n(x, z, 3.1, 13, 2)-.5)*2; rag = wob*1.1+w2*.75+w3*.4          # rag: the ragged edge of everything
    sd = (x-z)/R2; s = np.float32(S(-2, 2, sd+wob*.8)); mood = np.float32(S(-9, 9, (x+z)/R2*np.where(sd < 0, 1, -1)+wob*3))          # mood: 0 the wood between the middle lane and the side lane at the left (mossy, on the other side cold), 1 the wood at the bottom (straw and ochre, on the other side rust)
    ld, lw, lu, ls, pd, pw, cd, cr, dm, mw, rv, hd, bd, kd, gd, wd, fd, cl, hd2, court, pool, house = (u(k) for k in ('ld', 'lw', 'lu', 'ls', 'pd', 'pw', 'cd', 'cr', 'md', 'mw', 'rv', 'hd', 'bd', 'kd', 'gd', 'wd', 'fd', 'cl', 'hd2', 'court', 'pool', 'house'))
    # ---- what lies where, each from 0 to 1
    along = .5+(n(lu, ls*7, .05, 14, 3)-.5)*(1-S(8, 14, ld)); core = 3.5+1.7*along; road = 1-S(core-.7, core+.9, ld+rag); room = 1-S(1.6, 3.6, house+rag*.8); road = np.maximum(road, room*.9); edge = np.clip(1-np.abs(ld+rag-core)/1.2, 0, 1)*(room < .5)
    way = 1-S(pw*.22+.1, pw*.36+1.15, pd+rag*.9); way = np.where(ld < core, 0, way)*(1-S(-.6, .9, -rv+w2*.5)); slip = (1-S(.25, 1.15, hd2+rag*.45))*.85          # slip: a hidden way shows as a pale thread of earth
    floor = 1-S(cr-1.5, cr+.5, cd+rag*.8); spill = 1-S(mw*.45, mw*.95+.1, dm+rag*.9); floor = np.maximum(floor, spill*S(cr-3, cr, cd)); gold = 1-S(2.4, 4.2, gd+rag*.6)
    base = 1-S(md.BASE_R-1.6, md.BASE_R-.2, bd+w3*.2); den = 1-S(md.CAVE_OUT-.6, md.CAVE_OUT+1.4, kd+w2*.6); wet = 1-S(-.9, .7, rv+w2*.5+w3*.2); shore = 1-S(.2, 3.4, rv+rag*.7); wet = wet*(1-den); shore = shore*(1-den)*(1-base); ford = (1-S(4.5, 8, ld+rag))*np.maximum(wet, shore)
    wood = S(-1., .5, wd-fd+rag*.35)*(1-S(97, 100, e))*S(.3, 1.6, cl); deep = S(1.2, 4., wd+rag*.4); foot = S(-2.6, -.4, wd-fd+rag*.5)*(1-wood)*(bd > md.BASE_R)          # foot: the last strip of free ground before the trees, full of leaves and shade
    hill = 1-S(md.HILL_R-2, md.HILL_R, hd); rock = S(.52, .72, n(x, z, .16, 31, 4))*hill*(1-way)*(1-floor); out = S(97.3, 99.4, e+rag*.9+.8*wob)
    # ---- the tiles
    dirt = np.maximum.reduce([road, way*(.72+.23*S(.3, .6, fin)), slip, floor*.97, gold*.85, foot*.42, deep*.30*wood, S(.62, .80, n(x, z, .23, 33, 4))*.55*(1-wood)*(1-base)]); isl = S(.55, .70, n(x, z, .42, 34, 3))*(1-S(.5, 1.5, np.abs(ld-.3)))*(1-room)*.75; dirt = dirt*(1-isl)*(1-out*.85)
    broken = S(.50, .66, .55*n(x, z, .15, 15, 3)+.45*n(x, z, .7, 16, 3)+.13*S(16, 35, bd)-.16*(1-S(4.5, 8, ld))-.3*(1-S(10, 12.5, np.minimum(court, pool)))-.05); pav = base*(1-broken*.92)*(1-out)
    old = (1-base)*(1-den)*S(.60, .68, n(x, z, .115, 17, 3)*.6+n(x, z, .9, 18, 2)*.4+.05*room)*road*(1-wet); pav = np.maximum(pav, old*.85)          # an old road shows here and there under the earth of the lanes
    stone = np.maximum(rock*.55, gold*.45*S(.40, .55, fin)); pav = np.maximum(pav, stone*(1-dirt)); dirt = np.maximum(dirt, den*.8)
    mud = np.maximum(wet, shore*.75*S(.35, .6, fin+.25*(1-rv/3)))*(1-.5*ford)+den*.2; pav = pav*(1-mud); dirt = np.maximum(dirt, base*broken*.7*S(.45, .6, mid))*(1-pav)*(1-np.clip(mud, 0, 1)*.9); grs = np.clip(1-pav-dirt-mud, 0, 1); W = np.stack([grs, dirt, pav, np.clip(mud, 0, 1)], -1); W /= W.sum(-1, keepdims=True)
    # ---- the colours of each tile: the sunny ones, the dusky ones, and what a wood of its own mood does to them
    blot = S(.40, .62, big); spot = S(.50, .72, mid); flat = lambda h: np.broadcast_to(C(h), shape); dry = 1-S(1.5, 4.5, np.minimum(pd, cd-cr+1)+rag*.6); side = 1-S(core, core+4.2, ld+rag)
    sg = mix(mix(mix(C('#536538'), C('#5d653d'), mood), mix(C('#617241'), C('#6a6d48'), mood), blot), mix(C('#42532f'), C('#4b5234'), mood), spot*.75); sg = mix(sg, C('#747250'), np.clip(side*.34+S(.60, .78, fin)*.12+dry*.15, 0, .6)); sg = mix(sg, mix(C('#39492d'), C('#42462f'), mood), np.clip(foot*.62+wood*.72, 0, .9)); sg = mix(sg, mix(C('#303e29'), C('#373a29'), mood), deep*.6)
    sg = mix(sg, C('#59603c')*(.86+.28*fin)[..., None], base*.8)
    dg = mix(mix(mix(C('#444956'), C('#4a4948'), mood), mix(C('#4f5563'), C('#565553'), mood), blot), mix(C('#373d49'), C('#3a383a'), mood), spot*.75); dg = mix(dg, C('#555660'), np.clip(side*.5+S(.60, .78, fin)*.12+dry*.28, 0, .6)); dg = mix(dg, C('#584844'), S(.56, .74, n(x, z, .13, 27))*mood*.42); dg = mix(dg, mix(C('#343a44'), C('#373638'), mood), np.clip(foot*.55+wood*.72, 0, .9)); dg = mix(dg, mix(C('#2b2f38'), C('#2c2b2d'), mood), deep*.6)
    worn = S(.30, .75, .6*mid+.4*along); se = mix(mix(flat('#7f7050'), C('#948564'), worn), C('#685c44'), S(.52, .72, big)*.55+edge*.35); de = mix(mix(flat('#51525f'), C('#60616d'), worn), C('#40414c'), S(.52, .72, big)*.55+edge*.35); lift = floor*.42; damp = way*(1-floor)*(1-road)*.55; se = mix(se, C('#837759'), damp); de = mix(de, C('#565760'), damp); se = mix(se, C('#948564'), lift); de = mix(de, C('#686973'), lift)          # the floors of the camps are the lightest earth, one finds them by that
    sp = mix(mix(flat('#7c7b6b'), C('#8e8e80'), S(.40, .66, mid)), C('#626354'), S(.50, .72, big)*.6); dp = mix(mix(flat('#4b4e5d'), C('#5a5f70'), S(.40, .66, mid)), C('#3a3d48'), S(.50, .72, big)*.65); joint = S(.55, .72, fin)*base*S(12, 30, bd); sp = mix(sp, C('#575b3c'), joint*.45); dp = mix(dp, C('#343b43'), joint*.45); sp = mix(sp, C('#5d5a4b'), rock*.6); dp = mix(dp, C('#3e424b'), rock*.6)
    gravel = S(.48, .70, n(x, z, .5, 35, 3)); peb = np.clip(gravel*.55*S(-6, 0, rv)+ford*.75, 0, .9); bank = np.clip(1-np.abs(rv-1.+rag*.4)/1.7, 0, 1)*(1-ford)*(1-den)*.6; sm = mix(mix(mix(flat('#4b5647'), C('#3a4843'), S(.4, .7, mid)), C('#79745f'), peb), C('#463d2a'), bank); dm_ = mix(mix(mix(flat('#464e55'), C('#353e47'), S(.4, .7, mid)), C('#5e6069'), peb*.95), C('#302f37'), bank)
    col = sum(W[..., i:i+1]*mix(a, b, s) for i, (a, b) in enumerate(((sg, dg), (se, de), (sp, dp), (sm, dm_)))); col *= (.88+.24*fin)[..., None]
    # ---- ruts and tracks: carts have gone here for a hundred years
    q = ls*ld-(n(lu, ls*0, .021, 41, 3)-.5)*5.5; there = road*(1-room)*(1-np.maximum(pav, wet)); pair = lambda q, a, w: np.maximum(np.exp(-((q-a)/w)**2), np.exp(-((q+a)/w)**2)); q2 = ls*ld-(n(lu, ls*0+50, .034, 43, 3)-.5)*8; track = np.maximum(pair(q, .95, .24)*S(.36, .56, n(lu, q*.4, .11, 42, 3)), .7*pair(q2, .8, .2)*S(.46, .62, n(lu, q2*.4+30, .09, 44, 3)))
    col = col*(1-.24*track*there)[..., None]+(.030*np.exp(-((np.abs(q)-1.45)/.2)**2)*there)[..., None]; tread = np.clip(1-np.abs(pd)/(.55+.2*wob), 0, 1)*way*.5; col = mix(col, tone(s, '#9a8b69', '#696a74'), tread*.5*(1-wet)*(1-den))          # one narrow line in every way through the woods is trodden bare
    # ---- the two homes: big slabs laid in rings round the heart, no two alike, sunk and overgrown further out. Before the heart a round court: on the sunny side the rays of a sun, let into the stone and worn by feet, on the other side a ground broken like ice
    g = np.where(sd < 0, 1, -1); X, Z = x-g*md.HEART[0]+w2*.10, z-g*md.HEART[1]+w3*.08; c = np.hypot(X, Z); a = np.arctan2(Z, X); turn = np.where(sd < 0, -math.pi/4, math.pi*.75); w_ = 1.85; k = np.floor(c/w_); m = np.maximum(np.round(2*math.pi*(k+.5)*w_/2.7), 1); q = (a/(2*math.pi)+.5)*m+k*.37; i = np.floor(q); one = lambda f: np.modf(np.abs(np.sin(k*127.1+i*311.7+f)*43758.5453))[0]; gap = np.minimum(np.minimum(c-k*w_, (k+1)*w_-c), np.minimum(q-i, i+1-q)*2*math.pi*c/m); laid = base*(1-out)*(1-S(.3, .8, broken)*.7)
    col = col*(1+(one(1.)-.5)*.17*laid+(one(5.)-.5)*.06*laid)[..., None]; col = mix(col, tone(s, '#4e4a38', '#2f303c'), (1-S(.04, .20, gap+w3*.05))*laid*(.30+.35*fin)*.68); inn = (1-S(11., 11.3, c))*(1-out); col = mix(col, tone(s, '#949182', '#555a67')*(.80+.24*fin+.16*one(1.))[..., None], inn*.5)
    ray = lambda n, r0, r1, w0, w1: (1-S(-.10, .10, np.abs((a-turn+math.pi/n*(n > 7)+math.pi/7) % (2*math.pi/7)-math.pi/7)*c-(w0+(w1-w0)*np.clip((c-r0)/(r1-r0), 0, 1))+w3*.07))*S(r0-.2, r0+.2, c)*(1-S(r1-.3, r1+.1, c)); fade = S(.12, .42, mid)*(.7+.5*fin); col = mix(col, tone(s, '#5b513a', '#33333f'), np.clip(ray(7, 5.8, 10.6, .74, .30)+(1-S(.13, .24, np.abs(c-11.1+w3*.06)))*(1-out), 0, 1)*np.where(c > 10.8, .55, .55*(1-s))); col = mix(col, tone(s, '#8d7d57', '#33333f'), ray(7, 5.8, 10.4, .54, .10)*fade*(1-s)*.62)
    # ---- the hall of the cave: pale river stone, and in it the ripples of his steps, one goes exactly as far as his blow
    if (kd < 16).any():
        g = np.where(x+z < 0, -1., 1.)*46*(1+1.5/(46*R2)); r = np.hypot(x-g, z-g); s_ = np.float32(S(-9, 9, sd+wob*2)); hall = mix(flat('#9a907a'), C('#7e818b'), s_)*(.84+.20*mid+.14*fin)[..., None]; rip = sum(np.exp(-((r-q+w2*.10)/.34)**2)-.8*np.exp(-((r-q-.62+w2*.10)/.36)**2) for q in (3.14, 6.29)); hall = hall*(1+.17*rip)[..., None]; hearth = 1-S(2.7, 3.3, r+rag*.3); crack = np.clip(1-np.abs(n(x, z, .8, 45, 3)-.5)/.022, 0, 1)
        hall = mix(hall, C('#3c3838')*(.8+.4*fin)[..., None], hearth*.85); hall = mix(hall, C('#8c5230'), hearth*crack*.7); hall = mix(hall, tone(s_, '#5f5a48', '#43464f'), S(md.CAVE_IN-1.6, md.CAVE_IN+.6, kd+rag*.6)*.65); col = mix(col, hall, den)
    # ---- outside the walls it gets darker, so that the eye stays inside
    col = mix(col, tone(s, '#2f3a26', '#2b2e39')*(.75+.5*mid)[..., None], S(98, 109, e)*.62); return np.clip(col, 0, 1).astype(np.float32), W.astype(np.float32)
# ---------------------------------------------------------------- things that lie on it, point by point
@nb.njit(cache=True, fastmath=True)
def pebbles(M, P):
    """P: x, y, length, width (in points), turn, r, g, b, how strongly it covers, height of its edge. The light comes from the lower left, as in the game"""
    n, m = M.shape[0], M.shape[1]
    for i in range(len(P)):
        x, y, a, b, t, r, g, l, o, h = P[i]; c, s = math.cos(t), math.sin(t); q = max(a, b)*1.35+2; f = min(a, b)
        for v in range(max(0, int(y-q)), min(n, int(y+q)+2)):
            for u in range(max(0, int(x-q)), min(m, int(x+q)+2)):
                dx, dy = u+.5-x, v+.5-y; p = (c*dx+s*dy)/a; w = (-s*dx+c*dy)/b; d = math.sqrt(p*p+w*w); sx, sy = dx-h*.55, dy+h*.45; ps = (c*sx+s*sy)/a; ws = (-s*sx+c*sy)/b; k = min(1., max(0., (1.12-math.sqrt(ps*ps+ws*ws))*f*.6+.5))*.42*o*min(1., h)
                if k > 0:
                    for j in range(3): M[v, u, j] *= 1-k
                k = min(1., max(0., (1-d)*f+.5))*o
                if k > 0: li = 1+.22*min(1., h)*d*(-dx*.77+dy*.64)/(math.sqrt(dx*dx+dy*dy)+.6)+.07*math.sin(u*.61+v*.23+i*2.1)*math.sin(v*.57-u*.17+i*1.3); M[v, u, 0] += (r*li-M[v, u, 0])*k; M[v, u, 1] += (g*li-M[v, u, 1])*k; M[v, u, 2] += (l*li-M[v, u, 2])*k
@nb.njit(cache=True, fastmath=True)
def strokes(M, P):
    """P: x0, y0, x1, y1, radius at both ends, r, g, b, cover, height: roots, straws, blades, cracks"""
    n, m = M.shape[0], M.shape[1]
    for i in range(len(P)):
        x0, y0, x1, y1, a, b, r, g, l, o, h = P[i]; dx, dy = x1-x0, y1-y0; L = dx*dx+dy*dy+1e-6; q = max(a, b)+2+h
        for v in range(max(0, int(min(y0, y1)-q)), min(n, int(max(y0, y1)+q)+2)):
            for u in range(max(0, int(min(x0, x1)-q)), min(m, int(max(x0, x1)+q)+2)):
                X, Y = u+.5, v+.5; t = min(1., max(0., ((X-x0)*dx+(Y-y0)*dy)/L)); w = a+(b-a)*t; ex, ey = X-x0-t*dx, Y-y0-t*dy; d = math.sqrt(ex*ex+ey*ey)
                if h > 0:
                    fx, fy = ex-h*.6, ey+h*.5; k = min(1., max(0., w-math.sqrt(fx*fx+fy*fy)+.9))*.45*o
                    for j in range(3): M[v, u, j] *= 1-k
                k = min(1., max(0., w-d+.5))*o
                if k > 0: li = 1+.30*min(1., h)*(-ex*.77+ey*.64)/(w+.5); M[v, u, 0] += (r*li-M[v, u, 0])*k; M[v, u, 1] += (g*li-M[v, u, 1])*k; M[v, u, 2] += (l*li-M[v, u, 2])*k
def scatter(n, F, seed, chance, box):
    """n dice over the whole field, those stay whose place has a chance of them. box: only this piece (x0, z0, x1, z1)"""
    g = np.random.default_rng(seed); p = g.uniform(-RIM, RIM, (n, 2)).astype(np.float32); r = g.random((n, 8)).astype(np.float32); keep = (p[:, 0] > box[0]-1)&(p[:, 0] < box[2]+1)&(p[:, 1] > box[1]-1)&(p[:, 1] < box[3]+1); p, r = p[keep], r[keep]; i = np.clip(np.round((p+RIM)*md.FINE).astype(int), 0, md.SIDE-1); keep = r[:, 7] < chance(lambda k: F[k][i[:, 1], i[:, 0]], p[:, 0], p[:, 1]); return p[keep], r[keep]
def things(M, F, x0, z0):
    """stones, leaves, straws and roots on the finished painting. x0, z0: the corner of the piece in paces"""
    box = (x0, z0, x0+M.shape[1]/K, z0+M.shape[0]/K); px = lambda p: (p-[x0, z0])*K; dusk = lambda p: (p[:, 0] > p[:, 1])[:, None]; pick = lambda p, sun, dk: np.where(dusk(p), C(dk), C(sun)); between = lambda a, b, r: a+(b-a)*r; one = lambda p, v: np.full((len(p), 1), v); e = lambda x, z: np.maximum(np.abs(x), np.abs(z)); bump = lambda v, m, w: np.exp(-((v-m)/w)**2)
    def put(p, r, lo, hi, cs, cd, cover, h, flat=(.55, .95)): a = between(lo, hi, r[:, 0:1]**3)*K; return np.hstack([px(p), a, a*between(*flat, r[:, 2:3]), r[:, 3:4]*6.283, pick(p, cs, cd)*(.72+.56*r[:, 1:2]), one(p, cover), one(p, h)])
    # leaves under the trees: brown and ochre by day, rust and slate at dusk
    p, r = scatter(620000, F, 61, lambda at, x, z: np.clip((1-S(0, 3.4, at('fd')))*(at('bd') > 38)*(at('rv') > 1)*.75*np.where((at('ld') < at('lw')*.8)|(at('pd') < at('pw')*.7), .28, 1), 0, 1)*(e(x, z) < 104), box); m = ((p[:, 0]+p[:, 1])*np.where(p[:, 0] < p[:, 1], 1, -1) > 0)[:, None]; k = r[:, 4:5]
    sun = np.where(k < .45, C('#5d4a2a'), np.where(k < .8, np.where(m, C('#7d6831'), C('#5a5f30')), C('#40361f'))); dk = np.where(k < .5, np.where(m, C('#65463d'), C('#48505e')), np.where(k < .8, C('#4b4644'), C('#2c2c33'))); a = between(.055, .105, r[:, 0:1])*K; pebbles(M, np.hstack([px(p), a, a*.55, r[:, 3:4]*6.283, np.where(dusk(p), dk, sun)*(.75+.5*r[:, 1:2]), one(p, .62), one(p, .25)]))
    # straws and blades along the edges of roads, where the grass gives way
    p, r = scatter(420000, F, 62, lambda at, x, z: np.clip(bump(at('ld'), 5., 1.5)+.9*bump(at('pd'), at('pw')*.42+1, .8)+.8*bump(at('cd'), at('cr'), .8)+.10, 0, 1)*(at('rv') > 1)*(at('bd') > 38)*.62, box); t = r[:, 3]*6.283; L = between(.16, .42, r[:, 0])*K; q = px(p); strokes(M, np.hstack([q, q+np.stack([np.cos(t)*L, np.sin(t)*L], 1), one(p, .62), one(p, .2), pick(p, '#837b4c', '#64646e')*(.62+.62*r[:, 1:2]), one(p, .5), one(p, 0.)]))
    # pebbles: many at the edges of the roads and at the river, few elsewhere; and now and then a flat stone
    p, r = scatter(150000, F, 63, lambda at, x, z: np.clip(.55*bump(at('ld'), 4.6, 1.3)+.12*(at('ld') < 5)+.30*bump(at('pd'), at('pw')*.5, .8)+.35*bump(at('cd'), at('cr')-.4, .9)+.8*bump(at('rv'), .9, 1.3)+.30*(at('rv') < 0), 0, 1)*(at('bd') > 36.5)*(at('kd') > 12.5)*(e(x, z) < 101), box); pebbles(M, put(p, r, .05, .20, '#7b735f', '#5a5c66', .72, .8))
    p, r = scatter(9000, F, 64, lambda at, x, z: np.clip(.45*bump(at('ld'), 5.2, 1.6)+.10*(at('ld') < 5)+.22*bump(at('pd'), at('pw')*.6, 1.)+.9*bump(at('rv'), -.2, 2.2)+.2*(at('hd') < 12), 0, 1)*(at('bd') > 36)*(at('kd') > 13)*(e(x, z) < 101), box); pebbles(M, put(p, r, .18, .55, '#746e5d', '#545763', .78, 1.2, (.45, .85)))
    # roots: every trunk sends some out over the ground
    Q = []
    for i, t in enumerate(planting.D['trees']):
        x, z, h = t[0], t[1], t[4]
        if not (box[0]-5 < x < box[2]+5 and box[1]-5 < z < box[3]+5): continue
        g = np.random.default_rng(6500+i); great = h > 9; k = 9 if great else 3+int(g.random()*2.2); a0 = g.random()*6.283; c = C('#454549' if x > z else '#5b5140')
        for j in range(k):
            a = a0+j*6.283/k+g.normal(0, .45); L = g.uniform(.7, 2.3)*(2.2 if great else 1); r0 = g.uniform(.07, .14)*(1.8 if great else 1); p = np.array([x+math.cos(a)*.35, z+math.sin(a)*.35]); f = .85+.3*g.random()
            for q in range(6): a += g.normal(0, .34); o = p+np.array([math.cos(a), math.sin(a)])*L/6; Q.append([*((p-[x0, z0])*K), *((o-[x0, z0])*K), r0*(1-q/6.5)*K, r0*(1-(q+1)/6.5)*K, *(c*f), .62-.07*q, .9*(1-q/8)]); p = o
    if Q: strokes(M, np.array(Q, np.float64))
    # the court before the dusky heart is split like ice: jagged cracks run away from it, and deep down in some of them there is a faint light
    cx, cz = -md.HEART[0], -md.HEART[1]
    if box[0]-17 < cx < box[2]+17 and box[1]-17 < cz < box[3]+17:
        g = np.random.default_rng(77); Q, G = [], []
        def crack(p, a, L, w, deep):
            q = p; n = max(3, int(L/.85)); w0 = w
            for i in range(n):
                f = 1-i/n; o = q+np.array([math.cos(a), math.sin(a)])*L/n*g.uniform(.7, 1.3); Q.append([*((q-[x0, z0])*K), *((o-[x0, z0])*K), (w0*f+.018)*K, (w0*max(f-1/n, 0)+.018)*K, *C('#262733'), .82, .5])
                if deep and i < n*.62: G.append([*((q-[x0, z0])*K), *((o-[x0, z0])*K), (w0*f*.42)*K, (w0*max(f-1/n, 0)*.42)*K, *C('#54888a'), .8*f, 0.])
                if i > 0 and g.random() < .34 and L > 3: crack(o, a+g.choice([-1, 1])*g.uniform(.5, 1.0), L*f*g.uniform(.3, .55), w0*f*.7, deep and g.random() < .5)
                a += g.choice([-1, 1])*g.uniform(.12, .55); a += .35*((math.atan2(o[1]-cz, o[0]-cx)-a+math.pi) % (2*math.pi)-math.pi); q = o
        for i in range(11): a = (i+g.uniform(-.3, .3))*2*math.pi/11; crack(np.array([cx, cz])+np.array([math.cos(a), math.sin(a)])*g.uniform(3.2, 3.7), a+g.normal(0, .2), g.uniform(7.5, 12.), g.uniform(.10, .18), i % 3 == 0)
        strokes(M, np.array(Q, np.float64)); strokes(M, np.array(G, np.float64))
    return M
def piece(F, x0, z0, w):
    """w x w points of the painting from the corner x0, z0 on"""
    a = np.float32(x0+(np.arange(w)+.5)/K); b = np.float32(z0+(np.arange(w)+.5)/K); return paint(*np.meshgrid(a, b), F)
def main():
    H = md.land(); np.save(OUT+'height.npy', H.astype(np.float32)); print('height', H.min().round(2), H.max().round(2), H.shape); F = fields(); col = np.zeros((N, N, 3), np.float32); W = np.zeros((N//2, N//2, 4), np.float32); q = 512
    for j in range(0, N, q):
        for i in range(0, N, q): c, w = piece(F, i/K-RIM, j/K-RIM, q); col[j:j+q, i:i+q] = c; W[j//2:(j+q)//2, i//2:(i+q)//2] = cv2.resize(w, (q//2, q//2), interpolation=cv2.INTER_AREA)
    col = np.clip(things(col, F, -RIM, -RIM), 0, 1); np.save(OUT+'macro.npy', col.astype(np.float16)); cv2.imwrite(OUT+'macro.png', np.uint8(col[..., ::-1]*255+.5)); cv2.imwrite(OUT+'splat.png', cv2.cvtColor(np.uint8(np.clip(cv2.resize(W, (1536, 1536), interpolation=cv2.INTER_AREA), 0, 1)*255+.5), cv2.COLOR_RGBA2BGRA))          # which tile lies where changes slowly, a third as many points are enough for it
    return col, W
if __name__ == '__main__':
    if 'look' in sys.argv: x, z, r = map(float, sys.argv[2:5]); F = fields(); n = int(2*r*K); c, w = piece(F, x-r, z-r, n); c = things(np.ascontiguousarray(c), F, x-r, z-r); cv2.imwrite(_P.TMP+'/look.png', np.uint8(np.clip(c, 0, 1)[..., ::-1]*255+.5)); cv2.imwrite(_P.TMP+'/look_w.png', np.uint8(np.clip(w[..., [3, 1, 0]]+w[..., 2:3]*.8, 0, 1)*255)); print('look', c.shape)
    else: main()
