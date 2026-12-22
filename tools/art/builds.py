"""Buildings for both sides. Original designs. Metres; the front faces +Z. Bones: root (still), spin (turns and bobs), wave (banners)."""
import paths as _P
from hero import *
from beasts import Beast, blob
import bake; sin, cos, pi = math.sin, math.cos, math.pi
def B(name): bake.PS[0] = .38; bake.EDGE_R[0] = .035; return Beast(name, [('root', None, (0, 0, 0)), ('spin', 'root', (0, 0, 0)), ('wave', 'root', (0, 0, 0))])
def done(H):
    for p in H.parts:
        if not any(p.W) or 'pelvis' in p.W[0]: p.on('root')
    return H
def sunmats(): mat('stone', '#cdb98a', 'stone', .08, .5, dark='#9c9460'); mat('brick', '#c8b283', 'brick', .06, .35, dark='#9a8f5c', brick=(.24, .52)); mat('wall', '#c8b283', 'brick', .06, .35, dark='#9a8f5c', brick=(.22, .46), wall=1); mat('pale', '#e3d5ab', 'stone', .10, .5, dark='#b5a878'); mat('bronze', '#c4853a', 'metal', .9, .9); mat('gold', '#e6b04a', 'metal', .95, .8); mat('amber', '#ffb02e', 'gem', .9, .3, .75); mat('lit', '#ffd27a', 'glow', glow=1.); mat('teal', '#1f7f8a', 'cloth', .1, .3, tip='#0f4a58', band=[(.06, .10, '#e6b04a'), (.84, .88, '#e6b04a')]); mat('tealb', '#0f4a58', 'cloth', .1, .2); mat('vine', '#4f7a30', 'moss', 0, .2, dark='#2f5222'); mat('vine2', '#7f9c3c', 'moss', 0, .2, dark='#4f7430'); mat('wood', '#7a5330', 'wood', .12, .5); mat('roof', '#2a8088', 'leather', .35, .5); mat('dark', '#2a2018', 'leather', 0, 0)
def duskmats(): mat('stone', '#4c465a', 'stone', .16, .6, dark='#2e3040'); mat('brick', '#4a4458', 'brick', .14, .45, dark='#2c2c3c', brick=(.30, .50)); mat('wall', '#4a4458', 'brick', .14, .45, dark='#2c2c3c', brick=(.26, .5), wall=1); mat('pale', '#6d6680', 'stone', .16, .6, dark='#454258'); mat('bone', '#cdbfa6', 'stone', .2, .5, dark='#8f7f78'); mat('horn', '#3a3040', 'stone', .3, .8); mat('iron', '#5d5a70', 'metal', .85, .95); mat('viol', '#a25cff', 'glow', glow=1.); mat('cryst', '#9a56f5', 'gem', .95, .4, .8); mat('rag', '#4a2a78', 'cloth', .08, .3, tip='#1a1028', band=[(.12, .16, '#a88ad8')]); mat('ragb', '#1a1028', 'cloth'); mat('thorn', '#2e2430', 'wood', .2, .6); mat('hide', '#5a4452', 'leather', .15, .5, dark='#3a2c3a'); mat('dark', '#0c0a12', 'stone', 0, 0)
def ngon(n, r, rot=0): return [(r*cos(2*pi*i/n+rot), r*sin(2*pi*i/n+rot)) for i in range(n)]
def column(prof, n, m, rot=0., twist=0., sq=1.):
    """an n-sided shaft following (radius, height)"""
    V = []; F = []
    for i, (r, y) in enumerate(prof): a = rot+twist*y; V += [(r*sin(2*pi*k/n+a), y, r*cos(2*pi*k/n+a)*sq) for k in range(n)]
    for i in range(len(prof)-1): F += [[i*n+k, i*n+(k+1) % n, i*n+n+(k+1) % n, i*n+n+k] for k in range(n)]
    F += [list(range(n))[::-1], [(len(prof)-1)*n+k for k in range(n)]]; return Part(V, F, m).hard()
def arch(w, h, d, m, seg=8): return prism([(-w/2, 0), (w/2, 0)]+[(w/2*cos(a), h-w/2+w/2*sin(a)) for a in np.linspace(0, pi, seg+1)], d, m, .0)
def banner(H, x, y, z, w, L, ry, m, b, tatter=0., sway=1.):
    p = sheet(lambda u, v: V3((.5-u)*w*(1-.12*v), y-L*v-(.10*(1-abs(2*u-1))*(v > .99) if not tatter else tatter*(.5+.5*sin(u*23))*(v > .99)), z+.03*sin(u*9)*v), 7, 9, m, .018, b)
    for q in both(p): q.by(lambda v: {'root': 1-float(smooth(y-v[1], 0, L*.9))*sway, 'wave': float(smooth(y-v[1], 0, L*.9))*sway}); q.rot((0, 1, 0), ry); q.move(x, 0, 0)
    H.add(p); H.add(tube([(-w*.62, 0, 0), (w*.62, 0, 0)], .028, 6, (0, 1, 0), 2, 'bronze' if 'bronze' in MATS else 'iron').move(0, y+.01, z).rot((0, 1, 0), ry).move(x, 0, 0).on('root'))
def vines(H, r, y0, y1, n, seed, m='vine'):
    g = RNG(seed)
    for i in range(n):
        a = g.uniform(0, 2*pi); P = []; h = g.uniform(.5, 1.)*(y1-y0)
        for t in np.linspace(0, 1, 7): a += g.normal(0, .13); q = r(y0+h*t)+.03; P.append((q*sin(a), y0+h*t, q*cos(a)))
        H.add(tube(P, [.035, .030, .012], 5, (0, 1, .1), 10, m).on('root'), dens=.6)
        for j, q in enumerate(P[1:]):
            q = V3(*q); nr = V3(q[0], 0, q[2]); nr = nr/max(np.linalg.norm(nr), 1e-5); sd = np.cross(V3(0, 1, 0), nr)
            for k in range(4):                                       # ivy: broad pointed leaves lying against the wall, tips down and out
                an = g.uniform(-1.25, 1.25); dn = V3(0, -cos(an), 0)+sd*sin(an); sl = np.cross(nr, dn); L = g.uniform(.17, .27)*(1-.35*j/6); o = q+nr*g.uniform(.02, .07)+sd*g.normal(0, .07)+V3(0, g.normal(0, .07), 0); lf = g.uniform(.25, .6); W_ = L*.52
                H.add(sheet(lambda s, v, o=o, dn=dn, sl=sl, L=L, lf=lf, W_=W_, nr=nr: o+dn*L*v+sl*(s-.5)*2*W_*(sin(pi*min(1, .22+.78*v))**.75)*(1 if v < .98 else .05)+nr*(L*lf*v*(1-.4*v)+.018*(1-abs(2*s-1))), 3, 4, m if k else 'vine2', .006).on('root'), dens=.55)
def crystal(r, h, m, n=6, y=0., seed=0): g = RNG(seed); return column([(.02, 0), (r*.62, h*.16), (r, h*.42), (r*.78, h*.74), (.02, h)], n, m, g.random()*3).move(0, y, 0)
def tower_sun():
    H = B('tower_sun'); sunmats(); R = lambda y: .98-.30*smooth(y, .5, 4.1)
    for r, y0, y1 in ((1.42, -.35, .20), (1.24, .20, .42), (1.10, .42, .62)): H.add(column([(r, y0), (r, y1-.05), (r-.05, y1)], 8, 'pale', pi/8))
    H.add(lathe([(.98, .60), (.92, 1.4), (.80, 2.6), (.70, 3.9), (.69, 4.25)], 20, 'brick'))
    for y, r in ((.68, 1.02), (2.35, .875), (4.05, .735)): H.add(lathe([(r-.05, y-.09), (r+.03, y-.07), (r+.05, y), (r+.03, y+.07), (r-.05, y+.09)], 20, 'bronze'))
    for k in range(4): a = 45+90*k; H.add(prism([(0, 0), (.42, 0), (.38, .9), (.20, 2.2), (.05, 3.1), (0, 3.2)], .26, 'stone', .03).rot((0, 1, 0), -90).move(0, .55, .80).rot((0, 1, 0), a)); H.add(box(.34, .16, .40, 'bronze', .03).move(0, .72, 1.10).rot((0, 1, 0), a))
    for k, y in ((0, 1.55), (2, 1.55), (1, 3.05), (3, 3.05), (0, 3.25)): r = R(y)+.02; H.add(arch(.30, .62, .10, 'pale').move(0, y-.05, r-.02).rot((0, 1, 0), 90*k)); H.add(arch(.19, .48, .10, 'lit').move(0, y, r+.012).rot((0, 1, 0), 90*k))
    H.add(lathe([(.69, 4.20), (.80, 4.35), (1.05, 4.62), (1.10, 4.66), (1.10, 4.84), (.96, 4.86), (.94, 4.74), (.0, 4.74)], 16, 'pale'))
    for k in range(8): H.add(box(.36, .34, .17, 'stone', .03).move(0, 4.98, 1.0).rot((0, 1, 0), 22.5+45*k)); H.add(prism([(-.12, 0), (.12, 0), (0, .20)], .10, 'bronze', .01).move(0, 5.14, 1.0).rot((0, 1, 0), 22.5+45*k), dens=.7)
    for k in range(4): a = 90*k; H.add(horn([(0, 4.75, .72), (0, 5.35, 1.02), (0, 6.05, .98), (0, 6.70, .52)], .13, 'gold', 7, 12, flat=.7).rot((0, 1, 0), a)); H.add(ball(.10, 'amber', 8, 5, (1, 1, .6), (0, 5.02, .98)).rot((0, 1, 0), a))
    H.add(lathe([(.42, 4.74), (.36, 5.0), (.22, 5.12), (.30, 5.24), (.0, 5.22)], 10, 'gold')); H.add(crystal(.36, 1.25, 'amber', 6, 5.42).on('spin'), dens=1.3); H.add(tube([(.56*sin(a), 6.02, .56*cos(a)) for a in np.linspace(0, 2*pi, 21)], .030, 6, (0, 1, 0), 28, 'gold', cap=False).rot((1, 0, 0), 16, (0, 6.02, 0)).on('spin'))
    for ry in (0, 180): banner(H, 0, 2.95, .86, .52, 1.45, ry, 'teal', 'tealb'); H.add(lathe([(.0, -.02), (.13, -.02), (.15, 0), (.13, .02), (.0, .03)], 12, 'gold').rot((1, 0, 0), 90).move(0, 2.55, .905).rot((0, 1, 0), ry).on('root'), dens=.8)
    vines(H, R, .5, 3.4, 7, 5); [H.add(rock(.5, .3, .4, 40+i, 'stone', 26, .03).move(1.35*sin(i*2.1), .05, 1.35*cos(i*2.1))) for i in range(5)]; H.meta = dict(muzzle=6.0); return done(H)
def tower_dusk():
    H = B('tower_dusk'); duskmats(); g = RNG(3)
    for i in range(13): a = i*.95; r = g.uniform(.85, 1.35); H.add(rock(g.uniform(.5, .95), g.uniform(.5, 1.1), g.uniform(.5, .85), 60+i, 'stone' if i % 3 else 'pale', 30, .04).rot((0, 1, 0), g.uniform(0, 90)).move(r*sin(a), .12, r*cos(a)))
    H.add(column([(1.02, 0), (.92, .7), (.78, 1.6), (.66, 2.6), (.60, 3.5), (.62, 4.0), (.80, 4.35)], 6, 'brick', 0, .34)); H.add(column([(.80, 4.35), (.98, 4.60), (.92, 4.78), (.55, 4.74)], 6, 'pale', .34*4.35, 0.))
    for k in range(3):
        H.add(tube([((1.10-.13*t)*sin(k*2.094+t*1.05), .1+.86*t, (1.10-.13*t)*cos(k*2.094+t*1.05)) for t in np.linspace(0, 4.9, 12)], [.17, .15, .12, .09, .05], 7, (0, 1, 0), 26, 'thorn', lobes=3, depth=.2, twist=300))
        for t in (1.1, 2.2, 3.2, 4.1): a = k*2.094+t*1.05; r = 1.12-.13*t; H.add(horn([(r*sin(a), .1+.86*t, r*cos(a)), ((r+.20)*sin(a), .22+.86*t, (r+.20)*cos(a)), ((r+.30)*sin(a), .50+.86*t, (r+.30)*cos(a))], .07, 'thorn', 5, 6), dens=.7)
    for i in range(6): a = i*60+30+math.degrees(.34*4.6); H.add(horn([V3(0, 4.55, .80), V3(0, 5.2, 1.22), V3(0, 6.0, 1.12), V3(0, 6.55, .62)] if i % 2 else [V3(0, 4.6, .82), V3(0, 5.0, 1.05), V3(0, 5.45, 1.0)], .16 if i % 2 else .10, 'horn' if i % 2 else 'bone', 7, 12).rot((0, 1, 0), a))
    for i in range(5): y = .9+.72*i; a = i*2.3; r = .93-.10*i; H.add(prism([(-.05, -.28), (.03, -.12), (-.02, .05), (.05, .26), (-.01, .30), (-.08, .04), (-.03, -.12)], .05, 'viol', .0).move(0, y, r*.90).rot((0, 1, 0), math.degrees(a)), dens=.8)
    H.add(crystal(.33, 1.35, 'cryst', 5, 5.02, 2).on('spin'), dens=1.3); [H.add(crystal(.10, .42, 'cryst', 5, 5.3+.24*i, i).move(.55*sin(i*2.1), 0, .55*cos(i*2.1)).on('spin')) for i in range(3)]
    H.add(rock(.34, .36, .30, 90, 'bone', 34, .03).move(0, 3.55, .66)); [H.add(ball(.052, 'viol', 7, 5, (1, .8, .6), (sd*.085, 3.58, .80))) for sd in (1, -1)]; [H.add(horn([(sd*.14, 3.68, .66), (sd*.36, 3.80, .72), (sd*.46, 4.05, .80)], .06, 'bone', 6, 8)) for sd in (1, -1)]
    for ry in (0, 120, 240): banner(H, 0, 3.25, .74, .46, 1.5, ry+10, 'rag', 'ragb', .28)
    for i in range(6): a = i*1.05+.4; H.add(horn([(1.0*sin(a), .2, 1.0*cos(a)), (1.45*sin(a), .7, 1.45*cos(a)), (1.35*sin(a), 1.35, 1.35*cos(a))], .10, 'bone', 6, 8))
    H.meta = dict(muzzle=5.7); return done(H)
def rax_sun():
    H = B('rax_sun'); sunmats(); H.add(box(3.7, .5, 3.1, 'pale', .05).move(0, .0, 0)); H.add(box(3.2, 1.75, 2.6, 'wall', .04).move(0, 1.1, 0)); H.add(box(3.4, .16, 2.8, 'bronze', .03).move(0, 1.98, 0)); H.add(box(3.05, 1.0, 2.45, 'pale', .04).move(0, 2.5, 0))
    for sd in (1, -1):
        H.add(prism([(-1.55, 0), (1.55, 0), (0, 1.75)], .16, 'pale', .02).move(0, 2.98, sd*1.16)); [H.add(box(.16, 1.0, .10, 'wood', .02).move(x, 2.5, sd*1.25)) for x in (-1.4, -.7, 0, .7, 1.4)]; H.add(box(3.1, .14, .12, 'wood', .02).move(0, 3.0, sd*1.25)); [H.add(box(.11, 1.25, .10, 'wood', .02).rot((0, 0, 1), q*41).move(q*-.52, 3.52, sd*1.26)) for q in (1, -1)]
        n = 7
        for k in range(n): t0 = k/n; a = math.atan2(1.75, 1.55); L = 2.55/n; H.add(box(L*1.35, .075, 3.05, 'roof', .02).rot((0, 0, 1), -sd*math.degrees(a)+sd*4).move(sd*(1.72-1.72*(t0+.5/n)), 2.88+1.98*(t0+.5/n), 0), dens=.9)
        for z in (1.25, -1.25): H.add(column([(.42, -.1), (.40, .3), (.34, .5), (.31, 2.3), (.40, 2.5), (.42, 2.75), (.30, 2.8)], 10, 'stone').move(sd*1.68, 0, z)); H.add(lathe([(.46, 2.75), (.30, 3.15), (.08, 3.75), (.0, 3.95)], 10, 'roof').move(sd*1.68, 0, z)); H.add(ball(.075, 'gold', 8, 5, (1, 1.4, 1), (sd*1.68, 3.98, z)))
    H.add(tube([(0, 4.86, -1.65), (0, 4.90, 0), (0, 4.86, 1.65)], .085, 7, (0, 1, 0), 6, 'gold')); [H.add(horn([(0, 4.86, sd*1.6), (0, 5.05, sd*1.85), (0, 5.45, sd*1.80)], .10, 'gold', 7, 8)) for sd in (1, -1)]
    H.add(arch(1.25, 1.65, .22, 'pale').move(0, .25, 1.28)); H.add(arch(.92, 1.42, .22, 'wood').move(0, .25, 1.33)); [H.add(box(.05, .07, .26, 'bronze', .01).move(x, y, 1.33).scale((18 if x == 0 else 1, 1, 1))) for x, y in ((0, .55), (0, 1.15))]; H.add(ball(.40, 'gold', 16, 5, (1, 1, .22), (0, 3.65, 1.30))); [H.add(prism([(-.06, 0), (.06, 0), (0, .24)], .06, 'gold', .01).move(0, .42, 0).rot((0, 0, 1), a).move(0, 3.65, 1.30), dens=.7) for a in range(0, 360, 30)]; H.add(ball(.22, 'amber', 10, 5, (1, 1, .4), (0, 3.65, 1.37)))
    for sd in (1, -1): [H.add(arch(.30, .56, .12, 'lit').rot((0, 1, 0), 90).move(sd*1.62, .95, z)) for z in (-.5, .5)]; banner(H, sd*1.0, 1.9, 1.34, .46, 1.35, 0, 'teal', 'tealb'); H.add(ball(.30, 'gold', 12, 5, (1, 1, .3), (sd*1.0, 2.52, 1.28)), dens=.8)
    H.add(rock(.6, .4, .5, 77, 'stone', 26, .03).move(1.9, .05, .9)); H.meta = {}; return done(H)
def rax_dusk():
    H = B('rax_dusk'); duskmats(); g = RNG(5); H.add(column([(2.15, -.2), (2.05, .25), (1.9, .35)], 9, 'pale')); H.add(column([(1.78, .3), (1.72, 1.2), (1.45, 1.9), (1.2, 2.2)], 9, 'wall'))
    for k in range(9): a = 40*k; H.add(horn([V3(0, .1, 1.95), V3(0, 1.3, 2.05), V3(0, 2.7, 1.62), V3(0, 3.9, .62), V3(0, 4.7, .28)] if k % 3 == 0 else [V3(0, .1, 1.92), V3(0, 1.2, 1.98), V3(0, 2.4, 1.55), V3(0, 3.3, .75)], .20, 'bone' if k % 3 else 'horn', 8, 16).rot((0, 1, 0), a))
    H.add(sheet(lambda u, v: (lambda a, r: V3(r*sin(a), 1.75+2.0*v**.8+.10*cos(a*9)*(1-v), r*cos(a)))(-u*2*pi, 1.72*(1-v)**.75+.12+.06*cos(u*2*pi*9)*(1-v)), 55, 8, 'hide', .05)); [H.add(tube([((1.80-.42*k)*sin(a), 1.95+.52*k, (1.80-.42*k)*cos(a)) for a in np.linspace(0, 2*pi, 19)], .035, 5, (0, 1, 0), 36, 'thorn', cap=False), dens=.6) for k in range(3)]
    H.add(arch(1.30, 1.75, .5, 'horn').move(0, .2, 1.62)); H.add(arch(.95, 1.45, .5, 'dark').move(0, .2, 1.68)); H.add(arch(.80, 1.20, .02, 'viol').move(0, .2, 1.70), dens=.5); [H.add(horn([(x, 1.55, 1.90), (x*1.02, 1.30, 1.98), (x*.98, 1.02, 1.95)], .06, 'bone', 5, 6)) for x in (-.36, -.12, .12, .36)]
    H.add(rock(.78, .72, .62, 91, 'bone', 38, .05).move(0, 2.35, 1.72)); H.add(rock(.46, .34, .36, 92, 'bone', 28, .04).move(0, 1.98, 1.92)); [H.add(ball(.12, 'dark', 9, 6, (1.1, .9, .6), (sd*.18, 2.38, 2.0))) for sd in (1, -1)]; [H.add(ball(.062, 'viol', 7, 5, (1, 1, .8), (sd*.18, 2.38, 2.07))) for sd in (1, -1)]; [H.add(horn([(sd*.34, 2.6, 1.68), (sd*.95, 2.85, 1.75), (sd*1.30, 3.4, 1.95), (sd*1.10, 3.95, 2.05)], .15, 'horn', 8, 14)) for sd in (1, -1)]
    for sd in (1, -1): H.add(lathe([(.10, 0), (.07, .7), (.20, .95), (.24, 1.05), (.20, 1.05), (.0, .95)], 8, 'iron').move(sd*1.15, .1, 2.15)); H.add(crystal(.13, .55, 'cryst', 5, 1.10, 3).move(sd*1.15, 0, 2.15)); banner(H, 0, 1.75, 1.92, .55, 1.3, sd*62, 'rag', 'ragb', .26)
    for i in range(8): a = i*.8+.3; H.add(rock(g.uniform(.3, .6), g.uniform(.3, .7), g.uniform(.3, .5), 100+i, 'stone', 26, .03).move(2.15*sin(a), .08, 2.15*cos(a)))
    H.add(crystal(.20, .9, 'cryst', 5, 4.35, 1).on('spin')); H.meta = {}; return done(H)
def core_sun():
    H = B('core_sun'); sunmats()
    for r, y0, y1 in ((3.25, -.4, .22), (2.75, .22, .46), (2.25, .46, .70)): H.add(column([(r, y0), (r, y1-.06), (r-.06, y1)], 12, 'pale', pi/12)); H.add(lathe([(r-.01, y1-.16), (r+.03, y1-.13), (r+.03, y1-.09), (r-.01, y1-.06)], 24, 'bronze').scale((.985, 1, .985)))
    for k in range(6):
        a = 60*k+30; q = lambda p: p.rot((0, 1, 0), a); H.add(q(column([(.38, .2), (.36, .5), (.27, .62), (.235, 3.0), (.30, 3.12), (.40, 3.3), (.40, 3.5), (.30, 3.52)], 8, 'stone').move(0, 0, 2.55))); H.add(q(lathe([(.29, .60), (.31, .66), (.29, .72)], 12, 'bronze').move(0, 0, 2.55))); H.add(q(lathe([(.26, 2.9), (.29, 2.96), (.26, 3.02)], 12, 'gold').move(0, 0, 2.55)))
        H.add(q(horn([V3(0, 3.45, 2.60), V3(0, 4.5, 2.75), V3(0, 5.6, 2.25), V3(0, 6.5, 1.35)], .20, 'gold', 8, 14, flat=.6))); H.add(q(ball(.15, 'amber', 9, 6, (1, 1, .7), (0, 3.75, 2.80)))); H.add(q(tube([V3(.33, 3.38, 2.50), V3(1.2, 3.30, 2.28), V3(2.05, 3.38, 1.56)], .085, 6, (0, 1, 0), 6, 'pale')))
    H.add(lathe([(1.45, .66), (1.30, .95), (.72, 1.25), (.52, 1.9), (.62, 2.3), (.95, 2.65), (1.0, 2.75), (.0, 2.70)], 16, 'pale')); H.add(lathe([(.74, 1.18), (.80, 1.26), (.70, 1.36)], 16, 'gold')); H.add(lathe([(.98, 2.62), (1.06, 2.70), (.98, 2.80)], 16, 'gold')); [H.add(horn([V3(0, 2.7, .85), V3(0, 3.15, 1.15), V3(0, 3.7, 1.08)], .16, 'gold', 7, 9, flat=.5).rot((0, 1, 0), 45*k)) for k in range(8)]
    H.add(crystal(.85, 2.7, 'amber', 7, 3.25, 5).on('spin'), dens=1.4)
    for r, tl, w in ((1.45, 24, .075), (1.75, -38, .06)): H.add(tube([(r*sin(a), 0, r*cos(a)) for a in np.linspace(0, 2*pi, 33)], w, 6, (0, 1, 0), 44, 'gold', cap=False, flat=1.7).rot((1, 0, 0), tl).move(0, 4.6, 0).on('spin'))
    for k in range(6): banner(H, 0, 3.15, 2.86, .5, 1.9, 60*k+30, 'teal', 'tealb')
    for k in range(3): a = 120*k; H.add(prism([(-.9, 0), (.9, 0), (.9, .16), (.6, .16), (.6, .32), (.3, .32), (.3, .48), (-.3, .48), (-.3, .32), (-.6, .32), (-.6, .16), (-.9, .16)], .3, 'stone', .02).rot((0, 1, 0), 90).move(0, 0, 3.05).rot((0, 1, 0), a), dens=.6)
    vines(H, lambda y: 3.2 if y < .4 else 2.7, .0, .9, 9, 11); H.meta = dict(muzzle=4.6); return done(H)
def core_dusk():
    H = B('core_dusk'); duskmats(); g = RNG(7); H.add(column([(3.25, -.4), (3.1, .25), (2.8, .32)], 7, 'pale')); H.add(column([(2.55, .3), (2.4, .62), (2.2, .68)], 7, 'stone', .4))
    for i in range(16): a = i*.41; r = g.uniform(2.7, 3.35); H.add(rock(g.uniform(.4, 1.), g.uniform(.4, 1.2), g.uniform(.4, .9), 120+i, 'stone', 30, .04).rot((0, 1, 0), i*37).move(r*sin(a), .15, r*cos(a)))
    for k in range(7): a = 360/7*k; big = k % 2 == 0; H.add(horn([V3(0, .2, 2.55), V3(0, 2.2, 3.15), V3(0, 4.6, 2.70), V3(0, 6.6, 1.45), V3(0, 7.6, .55)] if big else [V3(0, .2, 2.5), V3(0, 1.8, 3.0), V3(0, 3.6, 2.6), V3(0, 4.8, 1.7)], .42 if big else .30, 'horn' if big else 'bone', 9, 22).rot((0, 1, 0), a)); [H.add(horn([V3(0, y, z), V3(.1*q, y+.25, z+.35), V3(.12*q, y+.7, z+.42)], .10, 'bone', 6, 7).rot((0, 1, 0), a), dens=.7) for y, z, q in ((1.6, 3.02, 1), (3.0, 3.05, -1), (4.4, 2.75, 1))]
    H.add(lathe([(1.5, .62), (1.15, 1.0), (.62, 1.5), (.50, 2.1), (.74, 2.6), (1.05, 2.9), (.8, 2.95), (.0, 2.75)], 7, 'pale').hard()); [H.add(tube([(1.45*sin(a), .6, 1.45*cos(a)), (.95*sin(a+.6), 1.3, .95*cos(a+.6)), (.70*sin(a+1.3), 2.1, .70*cos(a+1.3)), (1.05*sin(a+1.9), 2.95, 1.05*cos(a+1.9)), (1.5*sin(a+2.2), 3.7, 1.5*cos(a+2.2))], [.20, .17, .14, .11, .02], 7, (0, 1, 0), 22, 'thorn', lobes=3, depth=.2, twist=260)) for a in (0, 1.57, 3.14, 4.71)]
    H.add(crystal(.80, 3.0, 'cryst', 5, 3.1, 4).on('spin'), dens=1.4); [H.add(crystal(.20, .85, 'cryst', 5, 3.4+.42*(i % 3), i).rot((0, 0, 1), 14).move(1.35*sin(i*1.05), 0, 1.35*cos(i*1.05)).on('spin')) for i in range(6)]
    for k in range(7): a = 360/7*(k+.5); banner(H, 0, 3.3, 2.62, .55, 1.9, a, 'rag', 'ragb', .32); H.add(tube([V3(0, 3.45, 2.6).__mul__(1.) if 0 else qrot(aa((0, 1, 0), a-22), V3(0, 3.3, 2.85)), qrot(aa((0, 1, 0), a), V3(0, 3.1, 2.65)), qrot(aa((0, 1, 0), a+22), V3(0, 3.3, 2.85))], .04, 5, (0, 1, 0), 8, 'iron'), dens=.6)
    [H.add(prism([(-.05, -.5), (.05, -.2), (-.03, .1), (.06, .5), (-.05, .15), (-.02, -.2)], .06, 'viol', 0).rot((1, 0, 0), -90).move(0, .335, 2.65).rot((0, 1, 0), 51.4*k+25), dens=.7) for k in range(7)]; H.meta = dict(muzzle=4.6); return done(H)
def fountain_sun():
    H = B('fountain_sun'); sunmats(); H.add(lathe([(2.3, -.2), (2.3, .12), (2.2, .16), (2.05, .16), (2.0, .05), (.0, .05)], 24, 'pale')); H.add(lathe([(2.31, .02), (2.35, .06), (2.31, .10)], 24, 'bronze')); [H.add(box(.10, .04, .7, 'gold', .01).move(0, .06, 1.45).rot((0, 1, 0), 30*k), dens=.7) for k in range(12)]; [H.add(q.rot((0, 1, 0), 90*k+45)) for k in range(4) for q in (column([(.20, .1), (.15, .3), (.12, 1.5), (.20, 1.65), (.20, 1.75)], 8, 'stone').move(0, 0, 2.1), ball(.17, 'amber', 9, 7, (1, 1.25, 1), (0, 1.98, 2.1)))]; H.add(lathe([(.9, .05), (.75, .2), (.3, .35), (.22, .9), (.7, 1.15), (.75, 1.22), (.6, 1.2), (.0, 1.1)], 14, 'pale')); H.add(crystal(.26, .95, 'amber', 6, 1.5).on('spin')); return done(H)
def fountain_dusk():
    H = B('fountain_dusk'); duskmats(); H.add(column([(2.3, -.2), (2.25, .14), (2.05, .14), (1.95, .04), (.05, .04)], 9, 'pale')); [H.add(horn([V3(0, .05, 2.15), V3(0, .9, 2.35), V3(0, 1.7, 2.0), V3(0, 2.2, 1.5)], .15, 'bone' if k % 2 else 'horn', 7, 10).rot((0, 1, 0), 60*k)) for k in range(6)]; [H.add(prism([(-.04, -.5), (.05, -.1), (-.04, .2), (.03, .55), (-.05, .2), (.0, -.1)], .03, 'viol', 0).rot((1, 0, 0), -90).move(0, .055, 1.2).rot((0, 1, 0), 60*k+30), dens=.8) for k in range(6)]; H.add(lathe([(.8, .04), (.6, .3), (.32, .7), (.55, 1.1), (.62, 1.25), (.0, 1.15)], 7, 'stone').hard()); H.add(crystal(.26, 1.05, 'cryst', 5, 1.45, 3).on('spin')); return done(H)
def lamp(team):
    H = B('lamp_'+('sun' if team == 0 else 'dusk')); (sunmats if team == 0 else duskmats)()
    if team == 0: H.add(column([(.30, -.2), (.28, .15), (.16, .28), (.10, .4), (.085, 2.1), (.13, 2.2), (.13, 2.3)], 8, 'stone')); H.add(lathe([(.105, .42), (.125, .48), (.105, .54)], 10, 'bronze')); [H.add(horn([V3(0, 2.25, .06), V3(0, 2.5, .24), V3(0, 2.85, .20), V3(0, 3.02, .04)], .035, 'gold', 6, 8).rot((0, 1, 0), 90*k), dens=.8) for k in range(4)]; H.add(ball(.13, 'lit', 10, 8, (1, 1.3, 1), (0, 2.58, 0)))
    else: H.add(rock(.55, .4, .5, 5, 'stone', 28, .03).move(0, .05, 0)); H.add(tube([(0, 0, 0), (.06, .9, .03), (-.04, 1.8, -.02), (.10, 2.6, .05), (.42, 2.95, .10), (.62, 2.75, .10)], [.12, .10, .085, .06, .035, .012], 7, (0, 0, 1), 18, 'thorn', lobes=3, depth=.2, twist=200)); H.add(tube([(.60, 2.78, .10), (.60, 2.45, .10)], .010, 4, (1, 0, 0), 2, 'iron'), dens=.4); H.add(crystal(.12, .46, 'cryst', 5, 1.98, 2).move(.60, 0, .10)); H.add(lathe([(.03, 2.46), (.14, 2.38), (.15, 2.34), (.03, 2.36)], 7, 'iron').move(.60, 0, .10))
    return done(H)
def rubble(team):
    H = B('rubble_'+('sun' if team == 0 else 'dusk')); (sunmats if team == 0 else duskmats)(); g = RNG(31+team)
    for i in range(26): a = g.uniform(0, 6.28); r = 1.5*g.random()**.6; s = g.uniform(.25, .75)*(1.15-r*.4); H.add((rock(s, s*g.uniform(.5, .9), s*g.uniform(.6, 1.), 200+i, ('stone', 'pale')[i % 2], 28, .03) if i % 4 else box(s*.9, s*.5, s*.6, 'wall', .03)).rot((0, 1, 0), g.uniform(0, 180)).rot((1, 0, 0), g.uniform(-25, 25)).move(r*sin(a), .10+.35*max(0, 1-r), r*cos(a)))
    if team == 0: H.add(horn([(.2, .1, .3), (.8, .5, .5), (1.4, .35, .2)], .12, 'gold', 7, 10)); H.add(crystal(.22, .7, 'amber', 6).rot((0, 0, 1), 70).move(-.3, .45, .4))
    else: H.add(horn([(-.2, .2, .2), (-.9, .9, .4), (-1.0, 1.7, .1)], .17, 'horn', 7, 10)); H.add(crystal(.22, .7, 'cryst', 5).rot((0, 0, 1), 64).move(.4, .45, .3))
    return done(H)
BUILDS = {f.__name__: f for f in (tower_sun, tower_dusk, rax_sun, rax_dusk, core_sun, core_dusk, fountain_sun, fountain_dusk)}; BUILDS.update(lamp_sun=lambda: lamp(0), lamp_dusk=lambda: lamp(1), rubble_sun=lambda: rubble(0), rubble_dusk=lambda: rubble(1))
if __name__ == '__main__':
    import sys, forge_out; from forge_out import *; forge_out.REPAINT = '-p' in sys.argv
    for n in [a for a in sys.argv[1:] if a[0] != '-']:
        H = BUILDS[n](); small = n.startswith(('lamp', 'rubble', 'fountain')); print(n, 'parts', len(H.parts)); o = finish(H, 512 if small else 1024, (2400, 700) if small else (7000, 2600, 700)); hh = o['V'][:, 1].max(); preview(o, [(None, 0, 25, (hh*.5, hh*3.1)), (None, 0, 25, (hh*.72, hh*1.3))], (_P.TMP+f'/{n}.png'), res=(520, 620), lens=52)
