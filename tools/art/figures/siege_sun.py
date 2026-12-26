"""The sunny side's lane catapult: weathered wood, dull bronze, a drum of rope, a green leather roll that stops the arm. From the sculpt gen/siege_sun/body.glb, which is one single skin: taken apart here along its shapes, straightened, given clean wheels, a clean drum and a clean bowl on the lathe, and an arm that can break.
    python tools/art/figures/siege_sun.py                 everything (about two minutes the first time, seconds for new paint or new motions)
    QUICK=1 ...                                           a rough picture for a first look"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import *
import siege as W                                     # what both catapults share: skeleton, motions, stone

# the sculpt measures .98 from end to end; one of its measures is K metres here. Its ground and the middle between its axles become 0
K, Z0, Y0 = 2.063, .094, -.2600
WR, WX, WZ = .268, .265*K, .265*K                     # radius of the wheels, their middle to the side, to the front and to the back
at = lambda x, y, z: np.array([x*K, (y-Y0)*K+WR, (z-Z0)*K])
DRUM = np.array([0, -.1005, .1010])                   # the axle of the drum, in measures of the sculpt
D = unit(np.array([0, .34, -.42])); UP = np.array([0, -D[2], D[1]]); PIV = np.array([0, -.0902, .0952])          # which way the arm points, what is above it, and a place on its line
AX = .006                                             # the arm stands this much to the left of the middle
C = np.array([.0136, .3653, -.3747]); CN = np.array([.2262, .9663, -.1230])          # the bowl: middle of its rim, and which way it opens. It leans to one side; here it is set level
B1 = .222                                             # how far up the arm the lower band ends: there it breaks
WHEELS = dict(fl=(.265, -.2593, .3599, 1), bl=(.265, -.2619, -.1724, 1))

def cut():
    m = dense('siege_sun/body.glb')
    def wheels(P):          # above 0: not a wheel. A beam goes on into the wheel as far as the disc
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; r = np.minimum(np.hypot(y+.2583, z-.3590), np.hypot(y+.2627, z+.1710)); box = np.maximum(np.minimum(np.minimum(z-.2935, .3990-z), np.minimum(y+.304, -.2095-y)), np.minimum(np.minimum(z+.214, -.106-z), np.minimum(y+.299, -.2095-y))); return np.where(r > .15, 1, .2195+.0105*step(box, -.002, .002)-x)
    def drum(P): x = np.abs(P[:, 0]); r = np.hypot(P[:, 1]+.1010, P[:, 2]-.1040); q = np.hypot(P[:, 1]+.1005, P[:, 2]-.0980); h = np.hypot(P[:, 1]+.0954, P[:, 2]-.0977); return np.maximum(np.minimum(.1015-x, .0935-r), np.maximum(np.minimum(.1335-x, .0778-q), np.minimum(.172-x, .036-h)))
    def beam(P, wide=.0555, mid=AX): q = P-PIV; a, b, x = q@D, q@UP, np.abs(P[:, 0]-mid); return np.where(a > .47, 1, np.minimum(np.minimum(wide-x, .082-np.abs(b)), a))
    def bowl(P): q = P-C; d = np.linalg.norm(q, axis=1); n = unit(PIV+D*.55-C); return np.where((P-PIV)@D < .47, -1, np.where(q@n > .72*d, .1135-d, 1))
    out = {}; f = m.cut(wheels(m.P)); w = m.cut(-wheels(m.P)); s = w.P
    for n, (x, y, z, _) in WHEELS.items(): c, d, r, _ = wheel(w.P[(w.P[:, 0] > 0) & (np.hypot(w.P[:, 1]-y, w.P[:, 2]-z) < .15)], (x, y, z), (1, 0, 0), (.106, .122)); q = w.take(((w.P[:, 0] > 0) & (np.hypot(w.P[:, 1]-y, w.P[:, 2]-z) < .15))[w.F].all(1)); out['w'+n] = q.move(between(d, (1, 0, 0)), -between(d, (1, 0, 0))@c).move(k=WR/r)
    del w; g = f.cut(drum(f.P)); f = f.cut(-drum(f.P)); a = f.cut(beam(f.P)).crumbs(); f = f.cut(-beam(f.P, .068, 0)).crumbs(); b = a.cut(bowl(a.P)).crumbs(); a = a.cut(-bowl(a.P)).crumbs()
    # the bowl level, in the middle and with its axis along x, as on a lathe
    R = between(CN, (1, 0, 0)); out['bowl'] = b.move(R, -R@C, 1).move(k=K); x = np.abs(g.P[:, 0]) > .0965; g.P[x] += np.array([0, DRUM[1]+.0998, DRUM[2]-.0978]); g.P[~x] += np.array([0, DRUM[1]+.1010, DRUM[2]-.1040]); out['drum'] = g.move(None, -DRUM).move(k=K); out['arm'], out['arm2'] = split(a); out['frame'] = mend(f); return out
def split(a):
    """the arm: its foot runs on into the drum, its neck into the bowl; the holes of the cross bar get lids; above the lower band it is two pieces, plugged into each other with splinters"""
    a = a.move(t=(-AX, 0, 0)); c = C-(AX, 0, 0); q = lambda P: (P-PIV)@D; say('rings of the arm'); rings(a)
    a.skirt(-D*.035, 5, lambda p: q(p).mean() < .13); a.skirt(lambda p: unit(c-p)*.013, 6, lambda p: q(p).mean() > .5); a.plug(2, lambda p: np.ptp(p[:, 0]) < .004); lo, hi = a.cut(B1-q(a.P)), a.cut(q(a.P)-B1); mid = lambda p: p.mean(0)
    def splinters(way, long): return lambda p: way*(.006+long*noise((p-mid(p))/.0125, 3 if way@D > 0 else 8)**1.6)[:, None]-(p-mid(p))*(.13+.10*noise((p-mid(p))/.02, 5))[:, None]
    lo.skirt(splinters(D, .045), 4, lambda p: np.ptp(q(p)) < .002 and q(p).mean() > .2); lo.close(4, lambda p: len(p) > 60 and q(p).mean() > .215, -.030, 2); hi.skirt(splinters(-D, .055), 4, lambda p: np.ptp(q(p)) < .002 and q(p).mean() < .3); hi.close(4, lambda p: len(p) > 60 and q(p).mean() < .225, -.026, 2); say('open rings left, arm'); rings(lo); say('open rings left, upper arm'); rings(hi); return to(lo), to(hi)
def mend(f):
    """lids on the beam ends in the wheels and on the hollows of the drum in the posts, and the cross bar whole again where the arm lay on it"""
    say('rings of the frame'); rings(f); r = [x for x in f.rims() if np.ptp(f.P[x, 0]) < .002 and abs(abs(f.P[x, 0].mean())-.068) < .001]; assert len(r) == 2, 'the two ends of the cross bar'; bridge(f, r[0], r[1], 2); f.plug(1, lambda p: np.abs(p[:, 0]).mean() > .21); f.plug(3); say('open rings left, frame'); rings(f); return to(f)
def to(m): m = m.copy(); m.P = np.stack([m.P[:, 0]*K, (m.P[:, 1]-Y0)*K+WR, (m.P[:, 2]-Z0)*K], 1); return m
def rings(m, most=16):
    for r in m.rims()[:most]: p = m.P[r]; say('  ', len(r), 'from', p.min(0).round(3), 'to', p.max(0).round(3))
PROF = [(.0567, 0), (.0582, .0265, 12), (.0540, .0305, 12), (.0325, .0322, 12), (.0310, .0405, 12), (.0262, .0440, 12), (.0262, .0955), (.0358, .0978), (.0362, .1240), (.0325, .1297), (-.0325, .1297)]          # a wheel from the hub to the edge of the tyre that looks towards the cart
PROF = [(h/.1297, r/.1297, *q) for h, r, *q in PROF]
BOWL = [(-.1062, 0), (-.1035, .030, 10), (-.0935, .055), (-.0755, .080), (-.048, .1003), (-.019, .1090), (-.0165, .1125), (-.0045, .1150), (.0005, .1095), (-.004, .1035), (-.030, .0995), (-.0635, .0815), (-.0865, .054), (-.0975, .022, 10), (-.099, 0)]
ROPE = [(.1655, 0), (.1655, .031, 9), (.1294, .032, 9), (.1180, .057), (.1182, .0756), (.0985, .0765), (.0935, .0858)]; ROPE += [(-h, *q) for h, *q in ROPE[::-1]]
def build():
    c = kept('siege_sun_cut', cut, split, mend, to); rig = Rig('siege_sun'); I = np.eye(3); L = between((1, 0, 0), unit(CN*(0, 1, 1))); c0, drum = at(0, C[1], C[2]), at(*DRUM); knee = to(plain([PIV+D*(B1-.012)+UP*.011], [(0, 0, 0)])).P[0]
    W.skeleton(rig, G := dict(WX=WX, WR=WR, WZ=WZ, edge=.0325*K, arm=drum, knee=knee, ball=c0+L@(-.031*K, 0, 0), rim=c0+np.array([0, .004, -.1085*K])))
    w = W.wheel_low(PROF, 24, WR); m = .0305/.1297*WR; side = lambda V, F, N, U, ao: W.inner_side(V, F, N, U, ao, -.02*K, .0440*K, .0262*K, .0265*K); other = lambda d: turn((0, 1, 0), 180)[0]@turn((1, 0, 0), d)[0]          # each of the two sculpted wheels stands on both sides, turned to another place
    far = W.wheel_far(WR, -.0325*K, .036*K, .097*K, .040*K, .030*K, .060*K); rig.part('front wheel', c['wfl'], tris=(336, 190, 60), low=w, far=far, places=[('wfl', I, rig_at(rig, 'wfl')), ('wfr', other(131), rig_at(rig, 'wfr'))], twin=side, paint=paint_wheel, around=0)
    rig.part('rear wheel', c['wbl'], tris=(336, 190, 60), low=w, far=far, places=[('wbl', I, rig_at(rig, 'wbl')), ('wbr', other(-74), rig_at(rig, 'wbr'))], twin=side, paint=paint_wheel, around=0)
    rig.part('frame', c['frame'], 'body', (2600, 1150, 330), paint=paint_frame, around=.55, lids={2: lambda P: np.c_[np.sign(P[:, 0])*(.137*K-np.abs(P[:, 0])), P[:, 1:]], 3: lambda P: P})
    rig.part('drum', c['drum'].move(t=drum), 'arm', (360, 130, 90), dens=1.35, low=(lambda V, F: (V*K+drum, F))(*lathe(ROPE, 18)), far=(lambda V, F: (V*K+drum, F))(*lathe([(.1655, 0), (.1294, .032), (.1182, .0756), (.0935, .0858), (-.0935, .0858), (-.1182, .0756), (-.1294, .032), (-.1655, 0)], 8)), paint=paint_drum, frame=lambda P: P-drum, around=.6)
    rig.part('arm', c['arm'], 'arm', (420, 190, 40), paint=paint_arm, around=.4, lids={2: lambda P: P, 5: lambda P: P}); rig.part('upper arm', c['arm2'], 'arm2', (900, 380, 90), paint=paint_arm, around=.3, lids={6: lambda P: P})
    rig.part('bowl', c['bowl'].move(L, c0), 'arm2', (480, 230, 90), low=(lambda V, F: (V*K@L.T+c0, F))(*lathe(BOWL, 20)), far=(lambda V, F: (V*K@L.T+c0, F))(*lathe([(-.1062, 0), (-.0755, .080), (0, .1145), (-.004, .1035), (-.0635, .0815), (-.099, 0)], 10)), paint=paint_bowl, frame=lambda P: (P-c0)@L, around=.3)
    V, F = W.stone(.068*K); V = V+G['ball']; rig.part('ball', plain(V, F), 'shot', (180, 90, 26), low=(V, F), paint=W.burning(.068*K, ('#1a120c', '#33241a', '#4a3526'), ('#7a3410', '#d97a1e', '#ffbe55')), frame=lambda P: P-G['ball'], around=.7)
    s = lathe([(.262*K, 0), (.262*K, .024*K), (.222*K, .026*K)], 8); V = s[0]+np.array([0, WR, WZ]); rig.part('stub', plain(V, s[1]), 'body', (24, 12, 0), low=(V, s[1]), dens=.7, paint=lambda Z: (Z.cover(1, '#2f251b'), Z.wear(1, 14, (.03, .012, .012))))
    G['ballr'] = .068*K; W.rests(rig, G, ('frame', 'stub'), ('front wheel',), ('upper arm', 'bowl'), 'ball'); W.motions(rig, G); return rig, G
def rig_at(rig, n): return rig.bones[rig.ix(n)][2]
# ---------------------------------------------------------------- paint: dark, middle and light of every material, in large quiet areas as the sculpt has them. Weathered wood, one dull bronze with verdigris in its hollows; the only strong colours are the green roll and the ball
WOOD, SPOKE = ('#231b15', '#5b4c3b', '#938068'), ('#1c1713', '#3e342b', '#6b5d4b')
BRONZE, TYRE, GREEN = ('#241c14', '#574a35', '#8f7f60'), ('#1f1a14', '#463d2c', '#7c6e52'), '#43564c'
ROPE_, ROLL, SPLINT = ('#251d16', '#64563f', '#998b6c'), ('#19201c', '#34433b', '#68766d'), ('#4a3a29', '#8a7355', '#b09a78')
def along(P): q = P-(at(0, *PIV[1:])); return (q@D)/K, (q@UP)/K
metal = W.shines
def bronze(Z, m, cols=BRONZE, seed=1, gain=.40, green=.55, worn=16): return W.metal(Z, m, cols, GREEN, seed, gain, green, worn)
def wood(Z, m, cols=WOOD, seed=3, gain=.46):
    """old grey-brown wood: its grain stays, quieter; broad patches of rain and sun, brown in the joints and at the foot"""
    Z.even(.14, .75, m); Z.calm(.016, .55, m); Z.calm(.06, .65, m); Z.body(m, cols, gain, .10); Z.wear(m, 5, (.34, .34, .34), seed); Z.add(m*(noise(Z.S/.30, seed+9)-.5), 0, 1, -4); W.soil(Z, m, '#33261a', .62); Z.light(m, 14, 13, 10, 4); Z.shine = np.where(np.asarray(m, float) > .5, .03+.12*np.clip(Z.edge, 0, 1)*Z.ao, Z.shine)
def paint_wheel(Z):
    r = np.hypot(Z.S[:, 1], Z.S[:, 2])/K; h = Z.S[:, 0]/K; cap = step(r, .0325, .0312); disc = step(r, .0425, .0440)*step(r, .0968, .0955)*(h > 0); rest = (1-cap)*(1-disc); wood(Z, disc, SPOKE, 4, .5); a = bronze(Z, rest, TYRE, 8)+bronze(Z, cap, BRONZE, 5); Z.add(step(r, .1045, .0965)*(r > .094)*(h > 0), -5); m = 1-disc; metal(Z, m, .62, .32, .10, a)
def paint_frame(Z):
    P, x = Z.P, np.abs(Z.P[:, 0]); y, z = P[:, 1], P[:, 2]; roll = (x < .195) & (np.hypot(y-.887, z-.126) < .125); strap = roll & (((P[:, 0] > -.021) & (P[:, 0] < .034)) | ((z < .052) & (P[:, 0] > -.064) & (P[:, 0] < .054) & (y > .868))); rope = (x < .066) & (y > .3655) & (y < .47); cleat = rope & (np.abs(z) > .515); rope &= ~cleat
    out = Z.N[:, 0]*np.sign(P[:, 0]); plate = (x > .30) & (y > .650) & (y < .782) & (z < -.195) & (z > -.39) & ((x > .352) | (out > .55)); bolt = (x > .29) & ((np.hypot(z-.137, y-.886) < .034) | (np.hypot(z+.283, y-.835) < .034)); plate = Z.soft(plate, .006) > .5; shine = (strap | cleat | plate | bolt)*1.; green = (roll & ~strap)*1.; planks = (~(roll | rope))*(1-shine)
    wood(Z, planks, WOOD, 21); post = planks*step(y, .33, .42); Z.add(planks-post, -4); Z.add(post*step(y, .37, .95), 4); Z.add(planks*(Z.lid == 2)*(noise(P/(.10, .012, .012), 5)-.5), 8); Z.cover(post*step(np.abs(y-.375), .06, .0), '#33261a', .35)
    Z.even(.07, .6, green); Z.calm(.03, .35, green); Z.body(green, ROLL, .5, .06); Z.wear(green, 4, (.10, .10, .10), 31); W.soil(Z, green, '#16201b', .5); Z.light(green, 15, 14, 9, 3); Z.even(.05, .7, rope); Z.body(rope, ROPE_, .5, .1); Z.light(rope, 15, 11, 5, 4); a = bronze(Z, shine, BRONZE, 7); metal(Z, shine, rust=a); Z.shine = np.where(green > .5, .13+.17*np.clip(Z.edge, 0, 1), Z.shine); Z.cover((Z.lid == 1)*1., '#2a1f17', .8); Z.cover((Z.lid == 3)*1., '#2a1f17', .7)
def paint_drum(Z):
    x = np.abs(Z.S[:, 0])/K; r = np.hypot(Z.S[:, 1], Z.S[:, 2])/K; rope = step(x, .0952, .0938); hub = (1-rope)*step(r, .0342, .0328); teal = (1-rope)*step(r, .0478, .0492)*step(r, .0622, .0608); rest = (1-rope)*(1-hub)*(1-teal); Z.even(.05, .8, rope); Z.calm(.035, .12, rope); Z.body(rope, ROPE_, .5, .05); Z.wear(rope, 4, (.05, .16, .16), 12)
    a = np.arctan2(Z.S[:, 2], Z.S[:, 1])/(2*np.pi); u = (Z.S[:, 0]/K+.0945)/.189*7+a; t = np.abs(u % 1-.5)*2; q = np.abs((a*24+(u % 1)*1.1) % 1-.5)*2          # the sculpt's rope is as thin as a finger and melts into bands three steps away: seven turns as thick as a wrist, each with its strands
    Z.add(rope, 7*(1-t*t)-2); Z.add(rope*step(q, .45, .95)*step(t, .95, .6), -9); Z.cover(rope*step(t, .66, .96), '#17110a', .82); wood(Z, rest, SPOKE, 6, .5); Z.calm(.03, .4, teal); Z.body(teal, ('#141f1d', '#2b423e', '#5a766c'), .45, .06); Z.light(rope+teal, 17, 11, 5, 5); a = bronze(Z, hub, BRONZE, 3); metal(Z, hub, rust=a); Z.shine = np.where(rope > .5, .02, np.where(teal > .5, .08, Z.shine))
def paint_arm(Z):
    s, b = along(Z.P); band = ((s > .1725) & (s < .2100)) | ((s > .3775) & (s < .4125)) | (s > .5290); band = (band & (Z.lid != 4))*1.; raw = (Z.lid == 4)*1.; shaft = (1-band)*(1-raw); wood(Z, shaft, WOOD, 33); Z.add(shaft, 2); Z.cover(raw, SPLINT[1]); Z.add(raw*(noise(Z.P/(.012, .05, .05), 4)-.5), 22); a = bronze(Z, band, BRONZE, 9); metal(Z, band, rust=a); Z.shine = np.where(raw > .5, 0, Z.shine)
def paint_bowl(Z):
    h, r = Z.S[:, 0]/K, np.hypot(Z.S[:, 1], Z.S[:, 2])/K; inside = ((r < np.sqrt(np.maximum(.1062**2-h**2, 0))) | (h > -.02) & (r < .1045))*1.; a = bronze(Z, 1-inside, BRONZE, 17)+bronze(Z, inside, TYRE, 18, .3); soot = inside*step(h, -.030, -.100); Z.cover(soot, '#1e1813', .65); metal(Z, np.ones(len(h)), .66, .36, .10, np.clip(a+soot, 0, 1))
if __name__ == '__main__': rig, G = build(); rig.finish(1024, W.meta(rig, G))
