"""Wartable: the field, the one place where it is written down. Whatever builds, paints, plants, walks or draws asks here.
Places are (x, z) in paces (one pace = .7 m): x to the right, z towards the viewer, the middle of the field is 0, 0. Only the sunny half is written down, the dusky half is its exact image through the middle.
    python mapdata.py      writes assets/map.json, the field as the rules and the page read it
What stands in map.json:
    half       100: the field is a square from -half to half; one walks to 96.6
    lanes      three roads, each a list of [x, z] from the sunny heart to the dusky one: the upper side lane, the middle one, the lower side lane
    buildings  kind tower1, tower2, tower3 (front, second, third tower of a lane), tower4 (the two at the heart), rax (arm: sword or bow), core, fountain; lane 0, 1, 2 or -1; team 0 sunny, 1 dusky
    camps      x, z, big, level (small, medium, large, ancient), side, leash (how far its beasts follow), mouth: the middle of its opening
    boss, caves   where Old Fenmaw lives first, and both his caves; their doors look to the middle of the field
    runes      [x, z, river or gold]
    paths      the ways through the woods. hidden: the hidden ways and rooms (kind way or room, side, line)
    trees      x, z, 0, size of the trunk, turn, side: every solid one. rocks: x, z, model, size, turn, side: every solid one
    blocked    2 half rows of 2 half squares: 1 closed (wood, rock, cliff, edge), 0 free. The ground of buildings is free here, the rules close it while they stand
    height     (2 half + 1) x (2 half + 1) heights in paces, row by row from -half, -half
    cover      true: woods end the sight
The woods are planted by woods.py (woods.json), read by planting.py."""
import functools, json, math, os, numpy as np
HALF=100; WALK=HALF-3.4; R2=math.sqrt(2)
P=lambda p:(-p[0],-p[1])+tuple(p[2:])      # through the middle: sunny <-> dusky
M=lambda p:(-p[1],-p[0])+tuple(p[2:])      # across the line between the hearts: top <-> bottom
R=lambda p:(p[1],p[0])+tuple(p[2:])        # across the river
D=lambda a,q,*r:((-a+q)/R2,(a+q)/R2)+r     # a paces from the centre towards the sunny heart, q paces to the lower right of that line
# ---- lanes: x, z, half of the free width
def spline(ctrl,after,step):
    """smooth curve through the points, every `step` paces or so; `after` = the point that follows the last one (its mirror image)"""
    c=[tuple(2*np.array(ctrl[0])-np.array(ctrl[1]))]+list(ctrl)+[after]; out=[]
    for i in range(1,len(c)-2):
        p0,p1,p2,p3=(np.array(q,float) for q in c[i-1:i+3]); n=max(1,round(math.dist(p1[:2],p2[:2])/step))
        for k in range(n):
            t=k/n; out.append(tuple(np.round(.5*((2*p1)+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3),1)))
    return out+[tuple(ctrl[-1])]
TOPC=[(-75,75,6.5),(-81,63,6.5),(-86.4,50,6.4),(-88,38,6.3),(-86,23,7.2),(-81,3,7.6),(-83.6,-20,6.8),(-87,-39,8.2),(-83,-59,9),(-72.5,-72.5,9)]
TOPH=spline(TOPC,R(TOPC[-2]),9)
TOP=TOPH+[R(p) for p in TOPH[-2::-1]]
MIDC=[D(106.07,0,6.5),D(92,0,6.5),D(78,1.6,6.3),D(65,-.6,6.4),D(51.5,-2.5,7.8),D(38,0,6.7),D(24.5,2.5,8.2),D(0,0,9.5)]
MIDH=spline(MIDC,P(MIDC[-2]),7)
MID=MIDH+[P(p) for p in MIDH[-2::-1]]
BOT=[M(p) for p in TOP]
LANES={'top':TOP,'mid':MID,'bottom':BOT}
# ---- buildings of the sunny side
HEART=(-75,75); FOUNTAIN=(-88.4,88.4); BASE_C=(-76,76)      # BASE_C: middle of the round plateau of the base
side=[('tower1',(-89.6,-26.2)),('tower2',(-85.5,3)),('tower3',(-91.4,45.5)),('barracks sword',(-89.8,59.5)),('barracks bow',(-77.3,54))]
mid=[('tower1',D(24.5,-2.2)),('tower2',D(51.5,2.2)),('tower3',D(78,-3.2)),('barracks sword',D(87.5,6.6)),('barracks bow',D(87.5,-6.6))]
FRONT_SAFE=(52.2,89.8)                       # the front tower of the safe side lane stands 26 paces before the place where the soldiers meet, that of the hard one (above) 50
BUILD=[(k,'top',*p) for k,p in side]+[(k,'mid',*p) for k,p in mid]+[(k,'bottom',*(FRONT_SAFE if k=='tower1' else M(p))) for k,p in side]+[('heart tower','heart',-75,62.6),('heart tower','heart',-62.6,75),('heart','heart',*HEART),('fountain','heart',*FOUNTAIN)]
RAD={'tower1':1.8,'tower2':1.8,'tower3':1.8,'heart tower':1.8,'barracks sword':2.7,'barracks bow':2.7,'heart':4.1,'fountain':4.0}
# ---- woods of the sunny side: A between top lane and mid (towards the cave), B between mid and bottom lane
HILL=(-51,1); HILL_R=13.0
# ---- what the woods changed in this layout (sunny side, places as they lie on the field; the dusky side is the mirror image)
# camps, old place, new place, paces moved, why:
#  A small (-66.5,-23) (-71.8,-30.3) 9.0: stood on the back door; now beside the upper lane, near enough to be drawn to the road
#  A medium (-57,28) (-62.8,31) 6.5: stood on the way behind the hill
#  A large (-31,-8) (-32.4,2.4) 10.5: stood on the way from the middle lane to the river; its back now leans on the cliff
#  A ancient (-52.5,3) (-55.2,6.6) 4.5: to the edge of the hill, so that the way across the hill passes before it
#  B small (23,66.5) (19.2,59.8) 7.7: stood on the back door; can be drawn to the lower lane
#  B medium by the base (-28,57) (-31.8,70.8) 14.3: stood on the way behind the hill; now beside the lower lane under the wall of the base, can be drawn to the road
#  B medium by the river (8,31) (1.4,23.6) 9.9: stood on the way from the middle lane to the river
#  B large on the hill (-3,52.5) (-5.9,57.6) 5.9: to the edge of the hill
# towers: the front tower of the hard side lane now (-89.6,-26.2), that of the safe one (52.2,89.8): 50 and 26 paces before the place where the soldiers meet. The heart stands at (-75,75) and its two towers at (-75,62.6) and (-62.6,75); the lanes begin at the heart
# base: the round plateau has its middle at (-76,76); its three ramps are 14 paces long and climb evenly (19 degrees)
# cliffs: the whole rise of a hill and of the base lies inside the ring that is closed for feet; ramps are 1.2 paces wider than their way on both sides, and a ramp that ends at the water runs down into it
# ramps of the hills: their inner ends reach 1 to 2 paces further into the hill and the side ramp lies about 1 pace further to the north-east: they were only 5.6 to 5.8 paces free at the rim, now 6.5
# ways: the back door, the way over the hill, the way behind the hill and the way from the middle lane to the river bend round the camps instead of running through them; new by-ways: under the cliff, behind the lane, by the third tower with a door to the lane, under the base, behind the shore trees, second back door, by the base
# not touched: courses of the lanes, second and third towers, barracks, fountains, hills, caves, river, places of the runes
# the camps of wood A as they lie, those of wood B as they would lie in wood A (its mirror image)
CAMPS_A=[('small',-71.8,-30.3),('medium',-62.8,31),('large',-32.4,2.4),('ancient',-55.2,6.6)]
CAMPS_B=[('small',-59.8,-19.2),('medium',-70.8,31.8),('medium',-23.6,-1.4),('large',-57.6,5.9)]
LEASH=[16,11,11,11,25,21,11,11]              # how far the beasts of each camp follow (paces): the first, fifth and sixth can be drawn to the soldiers on the lane
CAMPS=CAMPS_A+[(k,*M((x,z))) for k,x,z in CAMPS_B]
BOSS=(-46,-46); CAVE_IN=8.25; CAVE_OUT=12.0; MOUTH=7.0          # the cave as it was built in the end (17.5 metres wide, helpers' table of sizes): hall 16.5 paces across, rock out to 12, mouth 7 wide
RUNES=[('river',-21,-21),('gold',-66,13),('gold',*M((-66,13)))]
RAMPS_A=[[(-60.8,-4.3,3.6),(-71.4,-13.7,3.7)],[(-43.6,9.3,3.6),(-34.8,19.4,3.7)],[(-44.3,-8.3,3.6),(-34.6,-22,4)]]
# the ways through the woods: x, z, half of the free width. Wood A as it lies, wood B written down as its mirror image; nothing else is a way but these, the clearings of the camps and the hidden ways (woods.py)
WAYS_A={'back door':[(-83.4,-18,4.6),(-75.5,-18.6,4.2),(-68,-20,3.9),(-62.3,-24.6,3.9),(-58.8,-31.5,4.2)],
 'over the hill':[(-83.4,-18,4.6),(-76.4,-17,4),(-71.4,-13.7,3.8),(-61.8,-5.2,3.6),(-49.3,-.9,3.8),(-42.6,10.4,3.6),(-34.8,19.4,3.6),(-27,27,4)],
 'hill to river':[(-49.3,-.9,3.8),(-43.4,-9.6,3.6),(-34.6,-22,4),(-29,-29,4.5)],
 'behind the hill':[(-85.4,20,4.2),(-76,17.4,3.9),(-67,17,3.9),(-60,21,3.9),(-50,25.4,3.9),(-42,27.4,4),(-36,31,4)],
 'under the cliff':[(-66,13,2.6),(-60.5,14,1.9),(-51,16.6,1.9),(-46.2,19.1,1.9),(-43.6,24.4,2.6)],
 'behind the lane':[(-66.5,14,3.4),(-67.8,5,3.2),(-68.8,-1,2.3),(-72.2,-3.8,1.8),(-78,-5.4,2.2)],
 'by the third tower':[(-71,18,3),(-71.4,25,2.7),(-71.6,33,2.7)],
 'door by the third tower':[(-81,26.4,2.3),(-76.2,27.8,2.2),(-71.6,30.4,2.4)],
 'under the base':[(-71.6,33,2.4),(-69,37.8,1.6),(-61.4,40,1.6),(-56,38.8,1.7),(-52.7,35.2,1.7),(-52,31,1.7),(-52,24.6,2.6)],
 'behind the shore trees':[(-63,-25,2.6),(-58.4,-22.6,1.9),(-53,-19.5,2.4),(-47.5,-20,1.9),(-44.4,-21.8,1.9),(-42,-24.6,2.4)],
 'mid lane to river':[(-24.5,20,4),(-24.6,13,4),(-22.9,3,4),(-22.9,-5,4),(-25.5,-14,4),(-24,-20,4)]}
WAYS_B={'back door':[(-83.4,-18,4.6),(-75.5,-19,4.2),(-69.4,-21,3.9),(-65.4,-26,3.8),(-62.6,-33,4)],
 'over the hill':[(-83.4,-18,4.6),(-76.4,-17,4),(-71.4,-13.7,3.8),(-61.8,-5.2,3.6),(-50,-1,3.8),(-42.6,10.4,3.6),(-34.8,19.4,3.6),(-27,27,4)],
 'hill to river':[(-50,-1,3.8),(-43.4,-9.6,3.6),(-34.6,-22,4),(-29,-29,4.5)],
 'behind the hill':[(-85.4,20,4.2),(-76,17.6,3.9),(-67.5,17.8,3.9),(-60,22,3.9),(-51,26.3,3.9),(-43,27.8,4),(-36,30,4)],
 'under the cliff':[(-66,13,2.6),(-60.5,14,2.2),(-51,17,2.2),(-46.2,19.1,1.9),(-43.6,24.4,2.6)],
 'behind the lane':[(-66.5,14,3.4),(-67.4,5,3.2),(-72,4,1.8),(-79,3.8,2.2)],
 'second back door':[(-80,-32.6,2.4),(-73,-32.6,2),(-66,-31.6,2.4)],
 'by the base':[(-60,21.6,3.6),(-59,28,3.6),(-57.6,35,3.6),(-51,41.5,3.6)],
 'mid lane to river':[(-27.5,21,4),(-30.3,12,3.6),(-32.4,4,3.7),(-32.8,-3,3.8),(-30,-12,3.8),(-25.4,-19,4)]}
def both(ps): return [ps,[P(p) for p in ps]]
PATHS=[('A '+n,q) for n,ps in WAYS_A.items() for q in both(ps)]+[('B '+n,q) for n,ps in WAYS_B.items() for q in both([M(p) for p in ps])]
def quad(ps): return [ps,[M(p) for p in ps],[P(p) for p in ps],[R(p) for p in ps]]
RAMPS=[q for ps in RAMPS_A for q in quad(ps)]
HILLS=[HILL,M(HILL),P(HILL),R(HILL)]
CAVES=[BOSS,P(BOSS)]
BASE_R=37.0; BASE_RAMP=14.0
# ---- both sides
ALLB=[(k,l,x,z,0) for k,l,x,z in BUILD]+[(k,{'top':'bottom','bottom':'top'}.get(l,l),-x,-z,1) for k,l,x,z in BUILD]
ALLC=[(k,x,z,0) for k,x,z in CAMPS]+[(k,-x,-z,1) for k,x,z in CAMPS]
ALLR=RUNES+[(k,-x,-z) for k,x,z in RUNES]
def poly(X,Z,pts,w=None):
    """distance to a line of points; with widths also whether inside"""
    d=np.full(np.shape(X),1e9); ins=np.zeros(np.shape(X),bool)
    for a,b in zip(pts[:-1],pts[1:]):
        dx,dz=b[0]-a[0],b[1]-a[1]; t=np.clip(((X-a[0])*dx+(Z-a[1])*dz)/(dx*dx+dz*dz),0,1); q=np.hypot(X-a[0]-t*dx,Z-a[1]-t*dz); d=np.minimum(d,q)
        if len(a)>2: ins|=q<a[2]+(b[2]-a[2])*t
    return d,ins
def smooth(a,b,v): t=np.clip((v-a)/(b-a),0,1); return t*t*(3-2*t)
BAY=22.5
def river_half(t):
    t=np.abs(t); return 6.6+1.4*smooth(20,40,t)+1.5*smooth(98,120,t)
def river(X,Z):
    """how far outside the water a place lies (negative inside), and its place along and across the river"""
    t=(X+Z)/R2; s=(X-Z)/R2; c=(1.2*np.sin(t*.13)+.6*np.sin(t*.31))*(1-smooth(30,44,np.abs(t)))
    a=np.abs(s-c)-river_half(t); b=np.minimum.reduce([np.hypot(X-q[0],Z-q[1]) for q in CAVES])-BAY; k=7.0; h=np.clip(k-np.abs(a-b),0,None)/k
    return np.minimum(a,b)-h*h*k/4,t,s
def ground(X,Z):
    """what lies at each place"""
    G={}
    G['lane']=np.zeros(np.shape(X),bool); G['ld']=np.full(np.shape(X),1e9)
    for l in LANES.values(): d,i=poly(X,Z,l); G['lane']|=i; G['ld']=np.minimum(G['ld'],d)
    rv,t,s=river(X,Z); G['river']=rv<0; G['rv']=rv
    G['path']=np.zeros(np.shape(X),bool)
    for n,q in PATHS: G['path']|=poly(X,Z,q)[1]
    G['ramp']=np.zeros(np.shape(X),bool)
    for q in RAMPS: G['ramp']|=poly(X,Z,q)[1]
    hd=np.minimum.reduce([np.hypot(X-h[0],Z-h[1]) for h in HILLS]); G['hill']=hd<HILL_R; G['hilltop']=hd<HILL_R-1.6; G['hd']=hd
    bd=np.minimum(np.hypot(X-BASE_C[0],Z-BASE_C[1]),np.hypot(X+BASE_C[0],Z+BASE_C[1])); G['base']=bd<BASE_R; G['bd']=bd; G['baserim']=(bd<BASE_R)&(bd>BASE_R-1.6)&~G['lane']
    G['baseramp']=(bd>=BASE_R)&(bd<BASE_R+BASE_RAMP)&G['lane']
    cd=np.minimum.reduce([np.hypot(X-c[0],Z-c[1]) for c in CAVES]); G['cd']=cd
    G['rock']=np.zeros(np.shape(X),bool); G['cave']=np.zeros(np.shape(X),bool)
    for c in CAVES:
        d=np.hypot(X-c[0],Z-c[1]); u=np.array([-c[0],-c[1]])/math.hypot(*c); f=(X-c[0])*u[0]+(Z-c[1])*u[1]; g=np.abs((X-c[0])*u[1]-(Z-c[1])*u[0]); door=(f>0)&(g<MOUTH/2)
        G['rock']|=(d<CAVE_OUT)&(d>=CAVE_IN)&~door; G['cave']|=(d<CAVE_IN)|((d<CAVE_OUT)&door)
    G['camp']=np.zeros(np.shape(X),bool)
    for k,x,z,_ in ALLC: G['camp']|=np.hypot(X-x,Z-z)<{'small':5.6,'medium':6,'large':6.4,'ancient':7}[k]
    G['runeplace']=np.zeros(np.shape(X),bool)
    for k,x,z in ALLR: G['runeplace']|=np.hypot(X-x,Z-z)<4.4
    G['house']=np.zeros(np.shape(X),bool)
    for k,l,x,z,_ in ALLB: G['house']|=np.hypot(X-x,Z-z)<RAD[k]+.3
    G['tower room']=np.zeros(np.shape(X),bool)
    for k,l,x,z,_ in ALLB: G['tower room']|=np.hypot(X-x,Z-z)<RAD[k]+2.2
    free=G['lane']|G['river']|G['path']|G['camp']|G['runeplace']|G['base']|G['tower room']|G['cave']
    hillzone=hd<HILL_R; free=np.where(hillzone,G['hilltop']|G['ramp'],free)       # cliffs round the hill
    free=free&~G['baserim']&~G['rock']&~G['house']&(np.maximum(np.abs(X),np.abs(Z))<=WALK)
    G['free']=free; return G
def height(X,Z,G=None):
    G=G or ground(X,Z); h=np.zeros(np.shape(X))
    h=-1.5*(1-smooth(-3.0,1.5,G['rv'])); h=h*(1-.25*(1-smooth(5,9,G['ld'])))      # fords where a lane crosses: -1.12, clear water up to the ankles stands there (it lies at -.8). Less than a hand of it would be nothing but foam
    hill=3*(1-smooth(HILL_R-1.6,HILL_R-.1,G['hd']))
    dip=np.zeros(np.shape(X))
    for q in RAMPS: 
        a,b=q[0],q[-1]; dx,dz=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dz); f=((X-a[0])*dx+(Z-a[1])*dz)/L; w=poly(X,Z,q)[0]; on=(w<a[2]+1.2)&(f>-1)&(f<L+1); dip=np.where(on,smooth(.3,1.,f/L),dip); hill=np.where(on,np.maximum(hill*(f<0),3*(1-np.clip(f/L,0,1))),hill)
    h=np.where(hill>0,h*dip+hill,h)
    base=3.4*(1-smooth(BASE_R-1.6,BASE_R-.1,G['bd'])); wide=np.logical_or.reduce([poly(X,Z,[(p[0],p[1],p[2]+1.2) for p in l])[1] for l in list(LANES.values())+[q for n,q in PATHS if n=='B by the base']]); t=np.clip((G['bd']-BASE_R)/BASE_RAMP,0,1); base=np.where(wide,3.4*(1-.65*t-.35*smooth(0,1,t)),base); fo=np.minimum(np.hypot(X-FOUNTAIN[0],Z-FOUNTAIN[1]),np.hypot(X+FOUNTAIN[0],Z+FOUNTAIN[1])); base=base+1.6*(1-smooth(8,14,fo))
    return h+base
# ---- short questions the painters ask
def lane_d(x,z): return np.minimum.reduce([poly(np.asarray(x,float),np.asarray(z,float),l)[0] for l in LANES.values()])
def path_d(x,z): return np.minimum.reduce([poly(np.asarray(x,float),np.asarray(z,float),q)[0] for n,q in PATHS])
def base_d(x,z): return np.minimum(np.hypot(np.asarray(x)-BASE_C[0],np.asarray(z)-BASE_C[1]),np.hypot(np.asarray(x)+BASE_C[0],np.asarray(z)+BASE_C[1]))
KIND={'tower1':'tower1','tower2':'tower2','tower3':'tower3','heart tower':'tower4','barracks sword':'rax','barracks bow':'rax','heart':'core','fountain':'fountain'}; LANE={'top':0,'mid':1,'bottom':2,'heart':-1}
BUILDINGS=[dict(kind=KIND[k],lane=LANE[l],team=t,x=round(x,2),z=round(z,2),**({'arm':k.split()[1]} if k.startswith('barracks') else {})) for k,l,x,z,t in ALLB]
RIM=115; WATER=-.8; CAVE=-.6                     # how far the painted world reaches beyond the field, where the water stands (WATER in js/field.js, in paces), and the floor of the caves
def fbm(x,z,f,seed,oct=4):
    """soft noise from 0 to 1. f: waves a pace, two times 256 waves later it comes again"""
    import cv2
    g=np.random.default_rng(seed); o=0; a=1; t=0; x=np.asarray(x); z=np.asarray(z)
    if x.ndim==1 and x.size>30000: return np.concatenate([fbm(x[i:i+30000],z[i:i+30000],f,seed,oct) for i in range(0,x.size,30000)])          # cv2 takes no longer rows
    for k in range(oct): m=np.pad(g.random((256,256)).astype(np.float32),2,mode='wrap'); o=o+a*cv2.remap(m,np.float32((x+200)*f*2**k%256)+2,np.float32((z+200)*f*2**k%256)+2,cv2.INTER_CUBIC); t+=a; a*=.5
    return np.clip(o/t,0,1).reshape(x.shape)
def wave(x,z,f,seed,oct=3):
    """noise round 0, mostly within -1 and 1, the same at a place and at its image through the middle"""
    return (fbm(x,z,f,seed,oct)+fbm(-np.asarray(x),-np.asarray(z),f,seed,oct)-1)*3.4
FINE=4; SIDE=2*RIM*FINE+1                         # the painters' maps: so many points a pace, from -RIM to RIM, and so many in a row
def axis(): return np.arange(SIDE,dtype=np.float32)/FINE-RIM
def trace(lines,reach=16.):
    """lines: lists of (x, z, half width) or (x, z). For every place of the painters' maps: how far the nearest line is (at most reach), how wide that is there, how far along it, and on which side of it (-1 or 1)"""
    g=axis(); d=np.full((SIDE,SIDE),reach,np.float32); w=np.zeros_like(d); u=np.zeros_like(d); s=np.ones_like(d); at=lambda v,up:min(SIDE,max(0,int(math.floor((v+RIM)*FINE))+up))
    for l in lines:
        m=0.
        for a,b in zip(l[:-1],l[1:]):
            dx,dz=b[0]-a[0],b[1]-a[1]; k=dx*dx+dz*dz
            if k<1e-9: continue
            q=(slice(at(min(a[1],b[1])-reach,0),at(max(a[1],b[1])+reach,2)),slice(at(min(a[0],b[0])-reach,0),at(max(a[0],b[0])+reach,2))); X=g[None,q[1]]-a[0]; Z=g[q[0],None]-a[1]; t=np.clip((X*dx+Z*dz)/k,0,1); r=np.hypot(X-t*dx,Z-t*dz); i=r<d[q]; d[q][i]=r[i]; u[q][i]=(m+math.sqrt(k)*t)[i]; s[q][i]=np.where(X*dz-Z*dx>0,1,-1)[i]; m+=math.sqrt(k)
            if len(a)>2: w[q][i]=(a[2]+(b[2]-a[2])*t)[i]
    return d,w,u,s
@functools.lru_cache(1)
def fields():
    """what the painters and planters ask, each as a map of SIDE x SIDE points.  ld, lw, lu, ls: the nearest lane (distance, half its free width, how far along, side).  pd, pw, pu, ps: the same for the ways through the woods, hd2, hw2: for the hidden ones.
    cd, cr: the nearest camp and the radius of its floor, md: distance to the line that runs from its middle through its mouth to the way.  rv: outside the water (negative inside), rt: along the river, rs: across.  hd, bd, kd: middle of the nearest hill, base, cave.  gd: of the nearest rune place, rd: of the nearest river rune.
    wd: how deep in closed ground, fd: how far on free ground from closed, cl: how far from a cliff, ramp: 0 to 1 on a ramp.  low: the bones of the height"""
    from planting import D as W
    from scipy.ndimage import distance_transform_edt as edt
    g=axis(); X,Z=np.meshgrid(g,g); F=dict(x=X,z=Z); S=smooth; near=lambda pts:np.minimum.reduce([np.hypot(X-p[0],Z-p[1]) for p in pts])
    F['ld'],F['lw'],F['lu'],F['ls']=trace(LANES.values(),18.); F['pd'],F['pw'],F['pu'],F['ps']=trace([q for n,q in PATHS],14.); F['hd2'],F['hw2'],_,_=trace([[(*p,h['width']/2) for p in h['line']] for h in W['hidden']],8.)
    F['cd']=near([(c[1],c[2]) for c in ALLC]); R={'small':5.6,'medium':6,'large':6.4,'ancient':7}; i=np.argmin([np.hypot(X-c[1],Z-c[2]) for c in ALLC],0); F['cr']=np.float32([R[c[0]] for c in ALLC])[i]; F['md'],F['mw'],_,_=trace([[(*m['camp'],m['free']/2),(*m['middle'],m['free']/2-1),(*m['way_at'],2.6)] for m in W['mouths']],10.)
    F['rv'],F['rt'],F['rs']=river(X,Z); F['hd']=near(HILLS); F['bd']=near([BASE_C,P(BASE_C)]); F['kd']=near(CAVES); F['gd']=near([(r[1],r[2]) for r in ALLR]); F['rd']=near([(r[1],r[2]) for r in ALLR if r[0]=='river'])
    c=np.array([[int(q) for q in r] for r in W['closed']],np.uint8); n=len(c); i=np.floor(g+n/2+1e-6).astype(int); on=(i>=0)&(i<n); j=np.clip(i,0,n-1); w=np.where(on[:,None]&on[None],c[np.ix_(j,j)],2); F['wd'],F['fd'],F['cl']=[np.float32(edt(q)/FINE) for q in (w>0,w==0,w!=2)]
    # the bones of the height: height() of the layout, here on the fine map
    h=-1.5*(1-S(-3.,1.5,F['rv'])); h=h*(1-.25*(1-S(5,9,F['ld']))); hill=3*(1-S(HILL_R-1.6,HILL_R-.1,F['hd'])); dip=np.zeros_like(X); ramp=np.zeros_like(X)
    for q in RAMPS:
        a,b=q[0],q[-1]; dx,dz=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dz); f=((X-a[0])*dx+(Z-a[1])*dz)/L; v=np.abs((X-a[0])*dz-(Z-a[1])*dx)/L; t=np.clip(f/L,0,1); r=np.hypot(v,np.maximum(np.maximum(-f,f-L),0)); on=(r<a[2]+1.2)&(f>-1)&(f<L+1); dip=np.where(on,S(.3,1.,f/L),dip); hill=np.where(on,np.maximum(hill*(f<0),3*(1-t)),hill); ramp=np.maximum(ramp,(1-S(a[2]+.6,a[2]+1.4,r))*(f>-2)*(f<L+2))
    h=np.where(hill>0,h*dip+hill,h); up=3.4*(1-S(BASE_R-1.6,BASE_R-.1,F['bd'])); gate=np.logical_or.reduce([d<w+1.2 for d,w,_,_ in (trace([l],10.) for l in list(LANES.values())+[q for n,q in PATHS if n=='B by the base'])]); t=np.clip((F['bd']-BASE_R)/BASE_RAMP,0,1); up=np.where(gate,3.4*(1-.65*t-.35*S(0,1,t)),up); up=up+1.6*(1-S(8,14,near([FOUNTAIN,P(FOUNTAIN)])))
    F['ramp']=np.maximum(ramp,gate*S(BASE_R-3,BASE_R,F['bd'])*(1-S(BASE_R+BASE_RAMP,BASE_R+BASE_RAMP+2,F['bd']))); F['low']=h+up; return {k:np.float32(v) for k,v in F.items()}
@functools.lru_cache(1)
def fine():
    """the finished ground on the painters' map, in paces.
    Ways stay calm, one feels every bump with the eyes: the ground rolls a little, roads are worn hollow, and at the foot of the woods it rises and gets uneven where nobody walks"""
    import cv2
    F=fields(); X,Z,rv,ld,bd,hd,kd,wd,fd=(F[k] for k in ('x','z','rv','ld','bd','hd','kd','wd','fd')); S=smooth; blur=lambda m,s:cv2.GaussianBlur(np.float32(m),(0,0),s*FINE); e=np.maximum(np.abs(X),np.abs(Z)); H=F['low']; bank=S(.8,2.2,wd)*S(HILL_R+.6,HILL_R+2.4,hd)*S(BASE_R+.6,BASE_R+2.4,bd); H=H+(blur(H,1.25)-H)*bank          # beside a ramp the ground slopes down between the trees. Hills and bases keep their steep walls
    out=S(97.2,99.5,e); dry=S(.5,5,rv); level=S(BASE_R-3,BASE_R+4,bd); wood=S(.8,2.4,F['cl'])*(1-out)          # wood: closed, but no cliff
    H=H+(.20*wave(X,Z,1/26,41)+.06*wave(X,Z,1/9,42))*dry*level                                             # the ground rolls
    H=H-(.11*(1-S(1.5,5,ld))+.08*(1-S(.6,2.4,F['pd'])))*dry*level*(1-out)                                  # roads and ways are worn hollow
    H=H+wood*dry*(.10*(1-S(0,1.4,fd))+.40*S(0,2.2,wd)+S(1.2,4.2,wd)*np.maximum(0,.55+.75*wave(X,Z,1/7,43)))  # a bank at the foot of the trees, humps in the middle of the woods
    bed=(1-S(-3.2,-.6,rv))*S(5,9,ld)*S(CAVE_OUT+1,CAVE_OUT+4,kd); H=H+bed*.20*wave(X,Z,1/5.5,44)              # shallows and deeper places in the river
    r=np.minimum(np.hypot(X-85.26,Z-85.26),np.hypot(X+85.26,Z+85.26)); H=np.maximum(H,-.42-1.15*S(1.3,3.8,r)-9*(r>4.2))          # the great tree in each corner pool stands on an island of its roots
    H=np.maximum(H,-1.08-9*S(2.6,4.4,F['rd']))                                                             # river runes appear over a flat stone, a hand deep under the water
    door=np.where(X+Z<0,1,-1)*(X+Z-np.where(X+Z<0,-92,92))/R2; f=np.where(door>0,door,0); H=H+(np.maximum(H,CAVE)-H)*(1-S(CAVE_OUT+.6,CAVE_OUT+2.8,kd))*(1-S(CAVE_OUT-2.5,CAVE_OUT+2.,f)*(1-S(MOUTH/2+.5,MOUTH/2+2.5,np.sqrt(np.maximum(kd**2-f**2,0)))))          # the floor of the cave lies dry, and its mouth slopes into the water
    return np.float32(H+(blur(H,.3)-H)*S(.3,.9,wd)+outside(X,Z,e,bd))          # steps are softened only on closed ground: at its edge the free ground decides, there people walk
def land():
    """(2 RIM + 1) x (2 RIM + 1) heights in paces, one pace apart, row by row. The rules get the middle of it, the picture all of it"""
    return fine()[::FINE,::FINE]
def outside(X,Z,e,bd):
    """what lies beyond the walls, and is not the same on both sides: towards the sun the land stays low, or its shade would lie on home and lanes; away from the sun it rises to cliffs. Behind both homes it falls into a misty valley, so home is the place with the wide view"""
    S=smooth; low=S(-.10,.42,(Z-X)/R2/100); hill=S(98,111,e)*(low*(2.6+2.4*fbm(X,Z,1/11,51))+(1-low)*(6.5+7*fbm(X,Z,1/13,52)))+S(97.6,100,e)*(1-low)*1.6*fbm(X,Z,1/4,53)
    home=1-S(BASE_R-2,BASE_R+7,bd); valley=-15*S(99.2,113,e); q=np.abs(X-Z)/R2
    end=(X*Z>0)*(1-S(9,17,q)); wall=end*(S(97.4,100.5,e)*(8.5+3*fbm(X,Z,1/6,54))); cut=(1-S(2.2,4.6,q))*end; wall=wall*(1-cut)+cut*np.where(X<0,7.2*S(98.6,99.8,e),0)          # both ends of the river: a wall of rock with a gap. At the upper end water falls out of it, at the lower end the river leaves through it
    return hill*(1-home)*(1-end)+valley*home+wall
def stone(rows):
    """closes the squares under the great stone that js/places.js draws: the gates and pillars of the caves and the waking stones, as tools/art/places.py packed them last. Without its file nothing happens. Gives the rows and the list of the waking stones.
    The stones look for their places on this very map: so the map keeps them in `stones`, and whoever packs them again takes them from there"""
    f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','assets','fp','places.json')
    if not os.path.exists(f): return rows,[]
    J=json.load(open(f)); B=np.array([[c!='0' for c in r] for r in rows]); X,Z=np.meshgrid(np.arange(2*HALF)-HALF+.5,np.arange(2*HALF)-HALF+.5)
    for x,z,r,what,high in J.get('solid',[]):
        if what in ('cave','stone') and high>=1: B|=np.hypot(X-x,Z-z)<r
    B|=B[::-1,::-1]; return [''.join('01'[int(c)] for c in r) for r in B],J.get('stones',[])
def build():
    """the field as the game reads it"""
    from planting import D, rules
    k=RIM-HALF; H=land()[k:-k,k:-k].astype(float); H=(H+H[::-1,::-1])/2; d=rules(); d['blocked'],stones=stone(d['blocked']); r=lambda p:[round(float(v),2)+0. for v in p]
    for c in d['camps']: c['mouth']=r(next(m['middle'] for m in D['mouths'] if m['camp']==[c['x'],c['z']]))
    return dict(half=HALF,lanes=[[r(p[:2]) for p in LANES[k]] for k in ('top','mid','bottom')],buildings=BUILDINGS,camps=d['camps'],boss=list(BOSS),caves=[r(c) for c in CAVES],fountain=list(FOUNTAIN),
        runes=[[x,z,k] for k,x,z in sorted(ALLR,key=lambda q:q[0]!='river')],paths=[[r(p[:2]) for p in q] for n,q in PATHS],hidden=[dict(kind=h['kind'],side=int(h['side']=='dusky'),line=[r(p) for p in h['line']]) for h in D['hidden']],
        trees=d['trees'],rocks=[],hedges=[[round(float(b[0]),2),round(float(b[1]),2),round(float(b[2]),2)] for q in ('bushes','plugs') for b in D[q] if b[2]>=1.5],stones=stones,blocked=d['blocked'],height=[round(float(v),3)+0. for v in H.ravel()],cover=True)
if __name__=='__main__':
    here=os.path.dirname(os.path.abspath(__file__)); d=build(); f=os.path.join(here,'..','..','assets','map.json'); json.dump(d,open(f,'w'),separators=(',',':'))
    print({k:len(v) if hasattr(v,'__len__') else v for k,v in d.items()}, 'free squares', sum(q.count('0') for q in d['blocked']), os.path.getsize(f)//1024, 'KB')
