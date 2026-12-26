"""Creatures and machines with their own skeletons, and the motion for each."""
import paths as _P
from hero import *
from anims import eul, tidy
sin, cos, pi = math.sin, math.cos, math.pi
def blob(balls, voxel=.035, mat='hide', smooth_it=6):
    """melts ellipsoids into one organic skin. balls: (centre, radii[, (axis, degrees)])"""
    bpy.ops.wm.read_factory_settings(use_empty=True); obs = []
    for b in balls:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1); o = bpy.context.object; me = o.data; V = np.array([v.co[:] for v in me.vertices])*np.array(b[1], float)
        if len(b) > 2: V = qrot(aa(*b[2]), V)
        me.vertices.foreach_set('co', (V+np.array(b[0], float)).astype(np.float32).ravel()); me.update(); obs.append(o)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); o = bpy.context.object; m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel; s = o.modifiers.new('s', 'SMOOTH'); s.iterations = smooth_it; s.factor = .5
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); V = [v.co[:] for v in me.vertices]; F = [list(p.vertices) for p in me.polygons]
    return Part(V, F, mat)
class Beast(Hero):
    def __init__(s, name, bdef): s.name = name; s.bdef = [(n, p, np.array(v, float)) for n, p, v in bdef]; s.P = {n: v for n, _, v in s.bdef}; s.parts = []; s.bones = []; s.chains = []; s.size = 1.; s.cache = {}; s.clips = {}; MATS.clear(); TEX.clear()
    def soft(s, part, bones, pw=3.):
        """weights by closeness to each bone's segment: bones = {name: (a, b, reach)}"""
        W = []
        for v in part.V:
            q = {}
            for n, (a, b, r) in bones.items(): a, b = np.array(a, float), np.array(b, float); d = b-a; t = np.clip(((v-a)@d)/max(d@d, 1e-9), 0, 1); q[n] = 1/(np.linalg.norm(v-a-d*t)/r+.05)**pw
            t = sum(q.values()); q = {k: x/t for k, x in q.items() if x/t > .03}; t = sum(q.values()); W.append({k: x/t for k, x in q.items()})
        part.W = W; return part
    def motion(s, name, T, fn, loop=False, hit=0., speed=0.):
        """fn(phase 0..1, seconds) -> ({bone: (yaw, pitch, roll)}, (x, y, z))"""
        n = max(2, int(round(T*30))+1); ix = {b[0]: i for i, b in enumerate(s.bdef)}; L = np.zeros((n, len(ix), 4)); L[..., 3] = 1; h = np.zeros((n, 3))
        for i in range(n):
            t = i/(n-1); r, o = fn(t, t*T); h[i] = o
            for b, e in r.items(): L[i, ix[b]] = eul(*e)
        s.clips[name] = (tidy(L), h, dict(loop=int(loop), hit=hit, speed=speed))
def key(t, *ks):
    """smooth value through (time, value) keys"""
    T = [k[0] for k in ks]; i = int(np.clip(np.searchsorted(T, t, 'right')-1, 0, len(ks)-2)); a, b = ks[i], ks[i+1]; x = np.clip((t-a[0])/max(b[0]-a[0], 1e-6), 0, 1); x = x*x*(3-2*x); return np.array(a[1], float)*(1-x)+np.array(b[1], float)*x
S1 = lambda t, p=0.: sin((t+p)*2*pi)
def boar():
    H = Beast('boar', [('body', None, (0, .60, -.30)), ('chest', 'body', (0, .64, .10)), ('head', 'chest', (0, .70, .42)), ('jaw', 'head', (0, .58, .58)), ('tail', 'body', (0, .74, -.66)), ('fl1', 'chest', (.17, .56, .24)), ('fl2', 'fl1', (.17, .30, .22)), ('fr1', 'chest', (-.17, .56, .24)), ('fr2', 'fr1', (-.17, .30, .22)), ('hl1', 'body', (.17, .56, -.40)), ('hl2', 'hl1', (.17, .30, -.48)), ('hr1', 'body', (-.17, .56, -.40)), ('hr2', 'hr1', (-.17, .30, -.48))])
    mat('fur', '#6e553a', 'fur', .12, .1, dark='#4a3a28'); mat('moss', '#6d9440', 'moss', 0, .2, dark='#4b6e30'); mat('snout', '#a3745c', 'leather', .4, .2); mat('tusk', '#efe2c0', 'leather', .6, .4); mat('hoof', '#2c241e', 'leather', .4, .4); mat('eye', '#ffae32', 'glow', glow=1.); mat('mane', '#3c3025', 'fur', .1, .2); mat('dark', '#1a1210', 'leather')
    b = blob([((0, .62, -.34), (.27, .29, .36)), ((0, .66, .06), (.29, .33, .36)), ((0, .80, .10), (.17, .22, .30)), ((0, .68, .38), (.20, .21, .24)), ((0, .62, .60), (.135, .145, .22)), ((0, .585, .76), (.085, .080, .12))]+[((sd*.17, .48, z), (.105, .20, .13)) for sd in (1, -1) for z in (.22, -.40)], .036, 'fur')
    seg = dict(body=((0, .62, -.5), (0, .62, -.15), 1.1), chest=((0, .68, -.02), (0, .68, .22), 1.1), head=((0, .66, .48), (0, .60, .80), .62)); H.add(H.soft(b, {**seg, 'fl1': ((.17, .52, .22), (.17, .32, .22), .42), 'fr1': ((-.17, .52, .22), (-.17, .32, .22), .42), 'hl1': ((.17, .52, -.4), (.17, .32, -.45), .42), 'hr1': ((-.17, .52, -.4), (-.17, .32, -.45), .42)}))
    for n, x, z, z2 in (('fl', .17, .22, .22), ('fr', -.17, .22, .22), ('hl', .17, -.40, -.46), ('hr', -.17, -.40, -.46)): H.add(tube([(x, .46, z), (x*1.03, .30, z2-.02*(z < 0)), (x*1.03, .12, z2+.03), (x*1.03, .06, z2+.03)], [.085, .060, .045, .05], 8, (1, 0, 0), 9, 'fur').by(lambda v, n=n: blend({n+'1': 1.}, {n+'2': 1.}, float(smooth(v[1], .36, .24))))); H.add(lathe([(.052, .0), (.058, .02), (.046, .08), (.04, .085)], 9, 'hoof').move(x*1.03, 0, z2+.035).on(n+'2'))
    g = RNG(3)
    for i in range(22): t = i/21; z = .36-.98*t; y = .66+.29*sin(pi*min(1, .25+.75*(1-t)))*.95+.02; H.add(tube([(g.uniform(-.05, .05), y-.05, z), (g.uniform(-.07, .07), y+.09, z-.06), (g.uniform(-.09, .09), y+.17+.07*g.random()-.08*t, z-.16)], [.045, .032, .002], 5, (0, 0, 1), 6, 'moss' if i % 3 == 0 else 'mane').by(lambda v: blend({'body': 1.}, {'chest': 1.}, float(smooth(v[2], -.18, .06))) if v[2] < .22 else blend({'chest': 1.}, {'head': 1.}, float(smooth(v[2], .22, .40)))), dens=.7)
    H.add(lathe([(.0, .0), (.052, .0), (.070, .012), (.066, .035), (.05, .05)], 10, 'snout').rot((1, 0, 0), -90).rot((1, 0, 0), 180).move(0, .585, .895).on('head')); [H.add(ball(.013, 'dark', 6, 4, (1, 1, .5), (sd*.026, .588, .897)).on('head'), dens=.5) for sd in (1, -1)]; H.add(H.soft(blob([((0, .515, .64), (.085, .045, .16))], .025, 'fur', 3), dict(jaw=((0, .5, .6), (0, .5, .8), 1.))))
    for sd in (1, -1):
        H.add(horn([(sd*.075, .535, .74), (sd*.155, .545, .82), (sd*.175, .66, .85), (sd*.135, .76, .83)], .028, 'tusk', 7, 9).on('head')); H.add(horn([(sd*.085, .55, .66), (sd*.145, .57, .69), (sd*.15, .635, .69)], .018, 'tusk', 6, 6).on('head')); H.add(ball(.021, 'eye', 8, 6, (1, 1, 1), (sd*.115, .715, .60)).on('head'), dens=.7); H.add(ball(.034, 'fur', 8, 5, (.9, .6, 1.2), (sd*.108, .745, .59)).on('head')); H.add(sheet(lambda u, v, sd=sd: V3(sd*(.10+.10*v)+(u-.5)*.07*(1-v)*sd*-.3, .83+.13*v-.02*v*v, .44-.05*v+(u-.5)*.10*(1-v**1.5)), 4, 5, 'fur', .014).on('head'))
    H.add(tube([(0, .74, -.62), (0, .78, -.74), (.02, .68, -.82), (.03, .60, -.80)], [.03, .02, .014, .02], 6, (1, 0, 0), 8, 'mane').on('tail'))
    def leg_cycle(p, amp=1.): s = S1(p); return (0, -34*s*amp, 0), (0, (10+34*max(0, S1(p, .22)))*amp, 0)
    H.motion('idle', 2.4, lambda t, s: (dict(chest=(0, 1.6*S1(t), 0), head=(6*S1(t, .1), 3+3*S1(t, .3), 2*S1(t)), jaw=(0, 3+3*S1(t*3), 0), tail=(22*S1(t*2), 0, 0)), (0, -.008+.008*S1(t), 0)), True)
    def run(t, s): r = {}; [r.update({n+'1': a, n+'2': (0, b[1]*(1 if n[0] == 'h' else -.9), 0)}) for n, p in (('fl', .0), ('fr', .12), ('hl', .52), ('hr', .64)) for a, b in [leg_cycle(t+p)]]; r.update(body=(0, 9*S1(t, .15), 0), chest=(0, -10*S1(t, .25), 0), head=(0, 8*S1(t, .5)-4, 0), tail=(14*S1(t), -24, 0)); return r, (0, .055*abs(S1(t*.5, .1))-.01, 0)
    H.motion('run', .52, run, True, speed=3.5)
    def atk(t, s): p = key(s, (0, 0), (.18, 26), (.30, -30), (.42, -34), (.75, 0)); z = key(s, (0, 0), (.18, -.10), (.30, .22), (.45, .15), (.75, 0)); k = key(s, (0, 0), (.18, -16), (.30, 20), (.75, 0)); return dict(head=(0, p, 6*S1(t)), chest=(0, p*.25, 0), jaw=(0, abs(p)*.4, 0), fl1=(0, k, 0), fr1=(0, k, 0), hl1=(0, k, 0), hr1=(0, k, 0), tail=(0, -30, 0)), (0, -.03*abs(z)*5*.2, z)
    H.motion('atk0', .75, atk, hit=.31); H.motion('death', 1.1, lambda t, s: (dict(body=(0, 0, key(s, (0, 0), (.42, 84), (.55, 78), (.7, 84), (1.1, 84))), head=(key(s, (0, 0), (.6, 14), (1.1, 10)), key(s, (0, 0), (.3, -20), (.7, 12)), 0), **{n+'1': (0, key(s, (0, 0), (.25, 20*d), (.7, -14*d), (1.1, -8*d)), 0) for n, d in (('fl', 1), ('fr', -1), ('hl', -1), ('hr', 1))}, **{n+'2': (0, key(s, (0, 0), (.3, 40), (.8, 18)), 0) for n in ('hl', 'hr')}), (0, key(s, (0, 0), (.42, -.36), (1.1, -.36)), 0))); H.meta = dict(tip=(0, .7, .95), beast=1); H.size = 1.1; return H
def fenmaw():
    H = Beast('fenmaw', [('body', None, (0, .85, -.25)), ('head', 'body', (0, 1.10, .25)), ('jaw', 'head', (0, .86, .20)), ('throat', 'jaw', (0, .72, .62)), ('al1', 'body', (.86, .88, .42)), ('al2', 'al1', (1.16, .52, .66)), ('ar1', 'body', (-.86, .88, .42)), ('ar2', 'ar1', (-1.16, .52, .66)), ('ll1', 'body', (.72, .72, -.55)), ('ll2', 'll1', (1.24, .56, -.10)), ('lr1', 'body', (-.72, .72, -.55)), ('lr2', 'lr1', (-1.24, .56, -.10)), ('hornL', 'head', (.30, 1.60, .10)), ('hornR', 'head', (-.30, 1.60, .10))])
    mat('hide', '#567a44', 'hide', .35, .25, tip='#a4c45a', dark='#34553a'); mat('belly', '#cbbf88', 'hide', .3, .15, tip='#a88f58'); mat('dark', '#2c4430', 'hide', .3, .3); mat('wood', '#7c5b3a', 'wood', .15, .5); mat('moss', '#7aa040', 'moss', 0, .2, dark='#4f7434'); mat('eye', '#e8ff6e', 'glow', glow=1.); mat('slit', '#10160a', 'leather', .9); mat('tooth', '#f0e6c8', 'leather', .5, .4); mat('claw', '#3a3226', 'leather', .5, .5); mat('cap', '#c8502e', 'leather', .5, .3); mat('stem', '#e8dcc0', 'leather', .2, .2); mat('mouth', '#7a2a36', 'hide', .7, .1, tip='#a84a50')
    top = blob([((0, .95, -.30), (1.02, .78, 1.02)), ((0, 1.32, -.42), (.74, .42, .72)), ((0, 1.20, .52), (.84, .40, .66))]+[((sd*.46, 1.52, .52), (.235, .235, .235)) for sd in (1, -1)], .062, 'hide', 7); H.add(H.soft(top, dict(body=((0, .95, -.7), (0, 1.0, -.1), 1.), head=((0, 1.22, .42), (0, 1.22, .95), .75))), dens=.75)
    H.add(H.soft(blob([((0, .82, .54), (.80, .235, .66)), ((0, .66, .30), (.76, .34, .60))], .055, 'belly', 6), dict(jaw=((0, .82, .4), (0, .82, 1.0), .8), body=((0, .62, -.4), (0, .62, .05), .8), throat=((0, .60, .50), (0, .60, .70), .42))), dens=.75); H.add(H.soft(blob([((0, .985, .56), (.70, .075, .56))], .05, 'mouth', 3), dict(jaw=((0, .9, .5), (0, .9, .8), 1.))), dens=.5)
    for i in range(11):
        a = math.radians(-72+14.4*i); p = V3(.80*sin(a), 0, .52+.64*cos(a)); H.add(horn([p+V3(0, 1.055, 0), p*V3(1.02, 1, 1.02)+V3(0, .98, 0), p*V3(1.03, 1, 1.03)+V3(0, .86-.03*(i % 2), 0)], .042, 'tooth', 6, 5).on('head'), dens=.7)
        if i % 2: H.add(horn([p*.97+V3(0, .93, 0), p*.97+V3(0, 1.0, 0), p*.96+V3(0, 1.09, 0)], .036, 'tooth', 6, 5).on('jaw'), dens=.7)
    for sd in (1, -1):
        n = 'l' if sd > 0 else 'r'; H.add(ball(.185, 'eye', 14, 10, (1, 1, 1), (sd*.50, 1.545, .60)).on('head')); H.add(ball(.10, 'slit', 8, 8, (.26, 1.35, .5), (sd*.555, 1.548, .745)).on('head'), dens=.7); H.add(shell(ball(.205, 'hide', 14, 10, (1, 1, 1), (sd*.485, 1.55, .575)), lambda c, nn: c[1] > 1.585 or c[2] < .52, .0, .018, 'dark', 0).on('head'))
        H.add(H.soft(blob([((sd*.90, .84, .42), (.24, .27, .25)), ((sd*1.06, .66, .56), (.17, .26, .18), ((0, 0, 1), sd*38)), ((sd*1.17, .36, .72), (.135, .30, .15), ((1, 0, 0), -16)), ((sd*1.17, .09, .84), (.21, .09, .24))], .046, 'hide', 5), {'a'+n+'1': ((sd*.86, .88, .42), (sd*1.12, .56, .62), 1.), 'a'+n+'2': ((sd*1.17, .46, .68), (sd*1.17, .06, .86), .9), 'body': ((sd*.5, .9, .3), (sd*.7, .9, .4), .42)}), dens=.8); [H.add(horn([(sd*1.17+k*.105, .10, 1.00-abs(k)*.03), (sd*1.17+k*.155, .13, 1.12), (sd*1.17+k*.18, .02, 1.24)], .055, 'claw', 6, 6).on('a'+n+'2'), dens=.7) for k in (-1, 0, 1)]
        H.add(H.soft(blob([((sd*.86, .62, -.46), (.40, .44, .56), ((0, 1, 0), sd*24)), ((sd*1.18, .52, -.16), (.24, .30, .34)), ((sd*1.16, .16, -.02), (.18, .16, .38)), ((sd*1.20, .07, .28), (.26, .07, .28))], .055, 'hide', 6), {'l'+n+'1': ((sd*.8, .66, -.6), (sd*1.12, .55, -.2), 1.), 'l'+n+'2': ((sd*1.2, .3, -.05), (sd*1.2, .06, .3), .85), 'body': ((sd*.4, .8, -.5), (sd*.6, .8, -.5), .5)}), dens=.7)
        hb = 'horn'+('L' if sd > 0 else 'R'); H.add(horn([(sd*.28, 1.52, .10), (sd*.52, 1.82, -.05), (sd*.86, 2.14, -.02), (sd*1.02, 2.52, .16), (sd*.92, 2.86, .30)], .105, 'wood', 9, 18).on(hb)); [H.add(horn(q, r, 'wood', 7, 8).on(hb), dens=.8) for q, r in (([(sd*.50, 1.80, -.04), (sd*.50, 2.10, .16), (sd*.38, 2.36, .30)], .060), ([(sd*.80, 2.08, -.02), (sd*1.10, 2.22, -.16), (sd*1.36, 2.46, -.12)], .058), ([(sd*.99, 2.42, .10), (sd*1.22, 2.62, .14), (sd*1.34, 2.86, .24)], .046), ([(sd*1.0, 2.34, .06), (sd*.78, 2.54, .22), (sd*.70, 2.74, .34)], .040))]; [H.add(blob([((sd*x, y, z), (.13, .07, .12)), ((sd*(x+.06), y-.05, z), (.06, .12, .05))], .035, 'moss', 2).on(hb), dens=.6) for x, y, z in ((.60, 1.92, -.04), (1.10, 2.24, -.14))]
    g = RNG(8)
    for i in range(34): a = g.uniform(0, 2*pi); r = g.uniform(.15, .95); x, z = .92*r*sin(a), -.42+.86*r*cos(a); y = .95+.84*math.sqrt(max(0, 1-(x/1.02)**2-((z+.32)/1.05)**2))*.98; s_ = g.uniform(.045, .115); H.add(ball(s_, 'dark' if i % 3 else 'hide', 8, 5, (1, .7, 1), (x, y-.01, z)).on('body'), dens=.6)
    [H.add(blob([((x, y, z), (.26, .07, .22)), ((x+.12, y-.02, z+.10), (.16, .06, .14))], .04, 'moss', 2).on('body'), dens=.6) for x, y, z in ((.18, 1.735, -.42), (-.34, 1.66, -.62), (-.1, 1.70, -.15))]
    for x, z, h, r in ((.30, -.62, .20, .12), (.42, -.50, .13, .08), (-.22, -.80, .24, .14), (-.40, -.36, .12, .07), (.05, -.70, .15, .09)): y = 1.62-.25*abs(x); H.add(tube([(x, y, z), (x+.01, y+h, z)], [r*.32, r*.24], 7, (0, 0, 1), 4, 'stem').on('body'), dens=.6); H.add(lathe([(.0, .01), (r*.9, -.01), (r, .02), (r*.75, r*.42), (.0, r*.62)], 11, 'cap').move(x+.01, y+h, z).on('body'), dens=.8)
    br = lambda t: S1(t)
    H.motion('idle', 3.0, lambda t, s: (dict(head=(2*S1(t, .2), 1.5+2*br(t), 0), jaw=(0, 3+4*max(0, S1(t, .1)), 0), throat=(0, -10*max(0, S1(t*2)), 0), al1=(0, 0, 2*br(t)), ar1=(0, 0, -2*br(t)), hornL=(0, 1.5*br(t), 0), hornR=(0, 1.5*br(t), 0)), (0, .03*br(t), 0)), True)
    def walk(t, s): h = max(0, S1(t)); return dict(body=(0, -10*h+6*max(0, -S1(t)), 0), head=(0, 8*h-4, 0), jaw=(0, 6*h, 0), ll1=(0, -36*h, 0), lr1=(0, -36*h, 0), ll2=(0, 48*h, 0), lr2=(0, 48*h, 0), al1=(0, 30*h-14*max(0, -S1(t)), 0), ar1=(0, 30*h-14*max(0, -S1(t)), 0), al2=(0, -24*h, 0), ar2=(0, -24*h, 0)), (0, .34*h-.05*max(0, -S1(t)), 0)
    H.motion('run', .95, walk, True, speed=3.2)
    def bite(t, s): p = key(s, (0, 0), (.20, -20), (.32, 12), (.42, 15), (.95, 0)); j = key(s, (0, 3), (.20, 40), (.29, 44), (.335, -4), (.95, 3)); z = key(s, (0, 0), (.20, -.22), (.32, .52), (.48, .40), (.95, 0)); return dict(body=(0, p*.5, 0), head=(0, p, 0), jaw=(0, j, 0), al1=(0, -p, 0), ar1=(0, -p, 0), ll1=(0, p*.8, 0), lr1=(0, p*.8, 0)), (0, .10*sin(min(1, s/.4)*pi), z)
    H.motion('atk0', .95, bite, hit=.33)
    def slam(t, s): p = key(s, (0, 0), (.10, -32), (.17, 14), (.30, 10), (.9, 0)); return dict(body=(0, p, 0), head=(0, -p*.4, 0), jaw=(0, 30*(s < .4), 0), al1=(0, key(s, (0, 0), (.10, -70), (.17, 24), (.9, 0)), 0), ar1=(0, key(s, (0, 0), (.10, -70), (.17, 24), (.9, 0)), 0), ll1=(0, -p*.8, 0), lr1=(0, -p*.8, 0)), (0, key(s, (0, 0), (.10, .34), (.17, -.12), (.4, -.06), (.9, 0)), 0)
    H.motion('slam', .9, slam, hit=.17); H.motion('death', 2.0, lambda t, s: (dict(body=(0, key(s, (0, 0), (.4, -24), (.9, 8), (1.2, 4), (2, 5)), key(s, (0, 0), (.9, 12), (2, 14))), head=(0, key(s, (0, 0), (.5, -26), (1.1, 16), (2, 20)), key(s, (0, 0), (1.2, 10), (2, 12))), jaw=(0, key(s, (0, 0), (.4, 46), (1.2, 20), (2, 26)), 0), al1=(0, 0, key(s, (0, 0), (1, 34), (2, 38))), ar1=(0, 0, key(s, (0, 0), (1, -34), (2, -38)))), (0, key(s, (0, 0), (.4, .18), (.9, -.36), (1.1, -.30), (2, -.34)), 0))); H.meta = dict(tip=(0, 1.1, 1.2), beast=1); H.size = 1.18; return H
def bush(H, c, r, sd, n=46):
    """a round tree crown out of overlapping leaves, dark core behind them"""
    g = np.random.default_rng(sd); H.add(blob([(tuple(c), (r*.72, r*.58, r*.72))], .03, 'leafd', 1).on('spine_03'), dens=.5)
    for i in range(n):
        a = i*2.39996; u = 1-2*(i+.5)/n; q = np.sqrt(1-u*u); d = V3(q*cos(a), u*.80, q*sin(a)); d = d/np.linalg.norm(d); t = np.cross(d, V3(0, 1, 0)+.01); t = t/np.linalg.norm(t); f = np.cross(t, d); f = f*(-1 if f[1] > 0 else 1); f = f+d*g.uniform(.35, .75); f = f/np.linalg.norm(f); o = c+d*r*g.uniform(.62, .86)*V3(1, .84, 1); L = r*g.uniform(.52, .74); w = L*.44
        H.add(sheet(lambda s, v, o=o, t=t, f=f, d=d, L=L, w=w: o+t*(s-.5)*2*w*np.sin(np.pi*(.12+.80*v))**.8+f*L*(v-.25)-d*.012*(abs(2*s-1)*1.6)-d*.10*L*v*v, 2, 3, 'leaf' if i % 3 else 'leaf2', .004).on('spine_03'), dens=.7)
def brute():
    H = Hero('brute', False, (.75, .75)); J = H.J; rk = lambda c, P, N, src, sp, g: (np.clip(np.float32([.50, .52, .46])*(.55+.9*lum(c)[:, None])*(1-.45*smooth(noise(P, 7, 3, 2), .5, .62)[:, None])+np.float32([.30, .42, .16])*.45*smooth(noise(P, 7, 3, 2), .5, .62)[:, None], 0, 1), sp*.4, g)
    tex('skin', TB+'T_Superhero_Male_Ligh.png', skin_dye(.2, 1., extra=rk), None, .2, .2); tex('eye', TB+'T_Eye_Brown.png', skin_dye(extra=lambda c, P, N, src, sp, g: (np.repeat(np.float32([[.80, 1., .42]]), len(c), 0), sp, g*0+1.)), None, 0, 1.)
    mat('stone', '#7d8274', 'stone', .1, .5, dark='#5c7044'); mat('stone2', '#5a5f54', 'stone', .1, .5, dark='#48603a'); mat('moss', '#56702f', 'moss', 0, .2, dark='#334d22'); mat('bark', '#6d5136', 'wood', .1, .4); mat('leaf', '#6f8f38', 'moss', 0, .2, dark='#456428'); mat('leaf2', '#8a9a3a', 'moss', 0, .2, dark='#56702c'); mat('leafd', '#2c4220', 'moss', 0, .2, dark='#1c2c16'); mat('cap', '#d8a03a', 'leather', .5, .3); mat('stem', '#e8dcc0', 'leather', .2, .2); mat('cloth', '#5a4a2c', 'cloth', .05, .3, tip='#3a3420', dark='#5c7034')
    b = H.body(); b.mat = 'skin'; b.dens = .8; H.parts.append(b); E = H.eyes(); E.mat = 'eye'; H.parts.append(E); hd = J['Head']
    H.add(rock(.22, .11, .20, 3, 'stone', 30, .012).move(0, 1.765, -.005).on('Head')); H.add(rock(.18, .045, .09, 5, 'stone2', 22, .008).move(0, 1.700, .078).on('Head')); H.add(rock(.15, .085, .10, 7, 'stone', 26, .010).move(0, 1.545, .072).on('Head')); [H.add(horn([(sd*.045, 1.555, .110), (sd*.055, 1.60, .135), (sd*.052, 1.645, .130)], .016, 'stem', 6, 5).on('Head')) for sd in (1, -1)]
    for w, h, d, o, bn, sd_ in ((.46, .30, .24, (0, 1.40, -.15), 'spine_03', 11), (.34, .24, .20, (.12, 1.52, -.16), 'spine_03', 12), (.30, .22, .18, (-.14, 1.54, -.15), 'spine_03', 13), (.36, .22, .16, (0, 1.17, -.13), 'spine_02', 14), (.40, .20, .10, (0, 1.36, .115), 'spine_03', 15)): H.add(rock(w, h, d, sd_, 'stone' if sd_ % 2 else 'stone2', 32, .014).move(o).on(bn))
    [H.add(blob([((x, y, z), (.13, .045, .11)), ((x+.07, y-.02, z-.05), (.08, .05, .08))], .03, 'moss', 2).on('spine_03'), dens=.6) for x, y, z in ((.12, 1.655, -.17), (-.13, 1.665, -.16), (0, 1.56, -.24), (.02, 1.46, -.28))]
    for x, y, z, h in ((.15, 1.66, -.18, .30), (-.18, 1.66, -.19, .22)):
        H.add(tube([(x, y, z), (x*1.1, y+h*.5, z-.02), (x*1.25, y+h, z-.03)], [.020, .014, .008], 6, (0, 0, 1), 6, 'bark').on('spine_03')); bush(H, V3(x*1.25, y+h+.04, z-.03), .105, int(100*h))
    for x, z, h, r in ((.0, -.20, .10, .055), (.05, -.23, .06, .035), (-.05, -.24, .07, .04)): H.add(tube([(x, 1.60, z), (x, 1.62+h, z)], r*.3, 6, (0, 0, 1), 3, 'stem').on('spine_03'), dens=.6); H.add(lathe([(.0, .0), (r, .0), (r*.8, r*.45), (0, r*.65)], 10, 'cap').move(x, 1.61+h, z).on('spine_03'), dens=.7)
    for sd in (1, -1):
        s_ = 'l' if sd > 0 else 'r'; u, l, hdj = J['upperarm_'+s_], J['lowerarm_'+s_], J['hand_'+s_]; mix = lambda v, s_=s_: blend({'clavicle_'+s_: 1.}, {'upperarm_'+s_: 1.}, .6); H.add(rock(.22, .16, .22, 21+sd, 'stone', 30, .013).rot((0, 0, 1), -sd*12).move(u[0]+sd*.035, u[1]+.065, u[2]).by(mix)); H.add(blob([((u[0]+sd*.03, u[1]+.145, u[2]), (.09, .035, .09))], .03, 'moss', 2).by(mix), dens=.6); H.add(rock(.20, .13, .15, 25+sd, 'stone2', 30, .012).move((l+hdj)/2+V3(0, .03, 0)).on('lowerarm_'+s_)); H.add(rock(.10, .07, .13, 29+sd, 'stone', 26, .010).move(hdj+V3(sd*.10, .028, .015)).on('hand_'+s_)); H.add(rock(.14, .24, .13, 33+sd, 'stone', 28, .012).move(J['calf_'+s_]+V3(0, -.17, .045)).on('calf_'+s_)); H.add(rock(.15, .10, .12, 37+sd, 'stone2', 24, .01).move(J['calf_'+s_]+V3(0, .01, .06)).on('calf_'+s_))
    W = ring_rig(H, 'loin', [0, 180], 1.0, .60, .150, .19, 1); [H.add(sheet(lambda u, v, a=a: V3((u-.5)*(1 if a else -1)*(.26+.04*v), 1.0-.38*v-.05*(1-abs(2*u-1))*v, (-.135-.05*v if a else .135+.05*v)), 6, 6, 'cloth', .012).by(W)) for a in (0, 1)]; H.add(tube([V3(.165*sin(a), 1.0, .145*cos(a)-.02) for a in np.linspace(0, 2*pi, 15)], .024, 7, (0, 1, 0), 26, 'bark', lobes=3, depth=.25, cap=False, twist=300).on('pelvis'))
    H.prop = {'Head': (1.02, 1.), 'neck_01': (1.3, .5), 'spine_03': (1.34, 1.16), 'spine_02': (1.28, 1.), 'spine_01': (1.22, 1.), 'pelvis': (1.2, 1.1), 'clavicle': (1.3, 1.45), 'upperarm': (1.62, 1.12), 'lowerarm': (1.85, 1.16), 'hand': (1.95, 1.), 'thigh': (1.35, .74), 'calf': (1.45, .74), 'foot': (1.5, 1.2), 'ball': (1.5, 1.)}; H.size = 1.42; H.meta = dict(weapon='axe', tip=(-.80, 1.42, .0), fists=1); return H
BEASTS = dict(boar=boar, fenmaw=fenmaw, brute=brute)          # the catapults: figures/siege_sun.py and siege_dusk.py
if __name__ == '__main__':
    import sys, forge_out; from forge_out import *; forge_out.REPAINT = '-p' in sys.argv
    for n in [a for a in sys.argv[1:] if a[0] != '-']:
        H = BEASTS[n](); big = n in ('fenmaw',); o = finish(H, 2048 if big else 1024, (9000, 3600, 1300) if big else (5200, 2200, 800)); k = .55 if n in ('boar',) else 1.
        if o['clips']: idl = o['clips']['idle'][:2]; at = o['clips']['atk0'][:2]
        def beast_pose(o, L, hip, extra=None):
            nb_ = len(o['names']); J = o['J'].astype(float); D = np.zeros((nb_, 4)); P = np.zeros((nb_, 3))
            for i in range(nb_): p = o['par'][i]; D[i] = L[i] if p < 0 else qmul(D[p], L[i]); P[i] = J[i]+hip if p < 0 else P[p]+qrot(D[p], J[i]-J[p])
            V = np.zeros_like(o['V'], float)
            for c in range(4): b = o['bi'][:, c]; V += (qrot(D[b], o['V']-J[b])+P[b])*o['bw'][:, c][:, None]
            return V, D, P
        if o['clips']: forge_out.pose_mesh = beast_pose
        h = {'boar': (.55, 2.6), 'fenmaw': (1.2, 6.4), 'brute': (1.0, 4.4)}.get(n, (.7, 3.6)); preview(o, [((idl if o['clips'] else 'Zombie_Idle_Loop'), 0, 35, h), ((at if o['clips'] else 'Zombie_Scratch'), .22, -40, h), ((at if o['clips'] else 'Zombie_Scratch'), .36, 80, h), ((idl if o['clips'] else 'Zombie_Idle_Loop'), 0, 160, h)], (_P.TMP+f'/{n}.png'), res=(560, 560))
