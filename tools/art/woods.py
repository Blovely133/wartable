"""The woods of the field: every wall of trees is written down here, wall by wall; no tree stands by chance.
      py -3.12 woods.py        writes woods.json (all trees, closed woods as shapes, free ground, mouths, hidden ways) and map.json (the same in the shape the game's rules read)
How it is thought:
 - The ways, camps, hills and lanes come from layout.py. A wall is a line of trunks, 2.1 paces from one to the next: that is shut for everybody and shows a straight edge. Between two walls there are either less than 2.2 paces from trunk to trunk (one wall) or more than 4.3 (one can walk through without sticking); nothing in between.
 - Round every camp stands a U with one mouth, open towards the way that passes by; the two trees at the mouth are golden, so that one finds it from afar. No two camps of a side have the same outline: a corner, a pocket, a boot, a wedge; on the hills and under the base the cliff is one of the walls.
 - Ways are 6.5 paces and more free of everything, hidden ways 2.2 to 4.2.
 - No edge is ruled with a ruler: every long wall swings by about a pace, always away from the free ground, so that no way becomes narrower; the edges of the lanes have noses and bays of 1.5 to 3 paces, round ones, along which one glides.
 - A corner between trunks into which nobody four paces wide could walk is filled (a bush or a stone stands on it): there people who walk backwards would stick.
 - What the walls enclose is closed ground; hollows in it are listed as `fill`: crowns to draw, nothing to walk into. The same goes for `rim`, the rows outside the field.
 - Written down is only the sunny half: wood A between the side lane and the middle lane as it lies, wood B on the other side of the middle lane as its mirror image. The dusky half is the exact image of the sunny one through the middle of the field.
 - The dice (one fixed seed) only choose which model of a family stands where, its height, its turn and a hand's breadth of its place."""
import math, json, os, zlib, numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
import mapdata as L
TREE=1.25                                   # a trunk closes every cell whose middle lies nearer than this
GAP=2.12                                    # from trunk to trunk in a wall
def dense(pts,step=.2):
    """a line of points, walked in steps of a fifth of a pace"""
    p=np.array([q[:2] for q in pts],float); d=np.hypot(*np.diff(p,axis=0).T); keep=np.r_[True,d>1e-6]; p=p[keep]; s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; n=max(2,int(math.ceil(s[-1]/step))+1); t=np.linspace(0,s[-1],n)
    return np.c_[np.interp(t,s,p[:,0]),np.interp(t,s,p[:,1])]
def soften(p,r,loop=False,step=.2):
    """rounds the corners; r: about how far a corner reaches (paces). The ends of an open line stay where they are"""
    if r<=0 or len(p)<4: return p
    s=r/step
    if loop: return np.c_[gaussian_filter1d(p[:-1,0],s,mode='wrap'),gaussian_filter1d(p[:-1,1],s,mode='wrap')]
    n=int(4*s)+2; a=2*p[0]-p[1:n+1][::-1]; b=2*p[-1]-p[-n-1:-1][::-1]; q=np.r_[a,p,b]; q=np.c_[gaussian_filter1d(q[:,0],s),gaussian_filter1d(q[:,1],s)][len(a):len(a)+len(p)]; q[0],q[-1]=p[0],p[-1]; return q
def along(p,loop=False,gap=GAP,shift=0.):
    """trunks at equal steps along a line, the step as near to `gap` as it goes, never wider"""
    q=np.r_[p,p[:1]] if loop else p; s=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; n=max(1,int(math.ceil(s[-1]/gap-.06))); h=s[-1]/n
    t=(np.arange(n)+shift)*h if loop else np.arange(n+1)*h if shift==0 else (np.arange(n)+shift)*h
    return np.c_[np.interp(t,s,q[:,0]),np.interp(t,s,q[:,1])]
def offset(p,d,loop=False):
    """the line beside a line, d paces to the right of the way it goes (x right, z towards the viewer: right = (-tz, tx))"""
    m='wrap' if loop else 'nearest'; q=np.c_[gaussian_filter1d(p[:,0],6,mode=m),gaussian_filter1d(p[:,1],6,mode=m)]; t=(np.roll(q,-1,0)-np.roll(q,1,0)) if loop else np.gradient(q,axis=0); t/=np.maximum(np.hypot(*t.T),1e-9)[:,None]; d=np.broadcast_to(d,len(p)); return np.c_[p[:,0]-t[:,1]*d,p[:,1]+t[:,0]*d]
def piece(line,a,b):
    """the part of a line between the places nearest to a and to b, in the direction from a to b"""
    line=np.asarray(line); i=int(np.argmin(np.hypot(*(line-np.array(a[:2])).T))); j=int(np.argmin(np.hypot(*(line-np.array(b[:2])).T))); return line[i:j+1] if i<=j else line[j:i+1][::-1]
def bumps(at,l):
    """noses (into the lane, negative) and bays (positive) of an edge: (place, how deep, how far it reaches to both sides)"""
    return sum((a*np.cos(np.clip(abs(at-c)/r,0,1)*math.pi/2)**2 for c,a,r in l),np.zeros(len(at)))
class Frame:
    """edges of lanes, ways and water as seen in one wood"""
    def __init__(s,name):
        s.name=name; s.f=(lambda p:(p[0],p[1])+tuple(p[2:])) if name=='A' else L.M; s.inner=[]; s.outer=[]; s.middle=[]
        side=np.array(L.spline(L.TOPC,L.R(L.TOPC[-2]),.5)); s.side=side; mid=np.array([s.f(q) for q in L.spline(L.MIDC,L.P(L.MIDC[-2]),.5)]); s.midl=mid; s.lines={}
    def lane(s,a,b,off=1.05,outer=False):
        """trunks' line beside the side lane, from height a to height b (z)"""
        c=s.side; q=offset(c[:,:2],(c[:,2]+off+bumps(c[:,1],s.outer if outer else s.inner))*(-1 if outer else 1)); q=np.c_[gaussian_filter1d(q[:,0],3,mode='nearest'),gaussian_filter1d(q[:,1],3,mode='nearest')]; i=int(np.argmin(abs(q[:,1]-a))); j=int(np.argmin(abs(q[:,1]-b))); return q[i:j+1] if i<=j else q[j:i+1][::-1]
    def mid(s,a,b,off=1.05,far=False):
        """trunks' line beside the middle lane on this wood's side, from a to b paces before the middle of the field"""
        c=s.midl; q=offset(c[:,:2],(c[:,2]+off+bumps((-c[:,0]+c[:,1])/L.R2,s.middle))*(1 if far else -1)); q=np.c_[gaussian_filter1d(q[:,0],3,mode='nearest'),gaussian_filter1d(q[:,1],3,mode='nearest')]; d=(-q[:,0]+q[:,1])/L.R2; i=int(np.argmin(abs(d-a))); j=int(np.argmin(abs(d-b))); return q[i:j+1] if i<=j else q[j:i+1][::-1]
    def shore(s,a,b,off=1.0):
        """trunks' line beside the water between two places"""
        k=('shore',off)
        if k not in s.lines:
            from skimage.measure import find_contours
            h=.25; X,Z=np.meshgrid(np.arange(-100,30,h),np.arange(-100,30,h)); A,B=(X,Z) if s.name=='A' else (-Z,-X); rv=L.river(A,B)[0]; s.lines[k]=[np.c_[c[:,1]*h-100,c[:,0]*h-100] for c in find_contours(rv,off) if len(c)>200]
        c=min(s.lines[k],key=lambda c:np.hypot(*(c-np.array(a)).T).min()+np.hypot(*(c-np.array(b)).T).min()); q=piece(c,a,b); return q
    def beside(s,pts,a,b,side,off=TREE):
        """trunks' line beside a way (list of x, z, half width); side +1: to the right of its direction, -1: to the left; between the places nearest to a and b"""
        p=np.array(pts,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(p[:,:2],axis=0).T))]; q=dense(p); t=np.linspace(0,d[-1],len(q)); w=np.interp(t,d,p[:,2]); q=soften(q,1.6); return piece(offset(q,side*(w+off)),a,b)
ROUND=6.5                                   # from the middle of a tower to the next trunk: one can walk round every tower
def round_towers(p,towers,reach=8.):
    """a wall that comes too near to a tower swings out behind it in a flat bow"""
    p=p.copy()
    for t in towers:
        v=p-t; r=np.hypot(*v.T); i=int(r.argmin())
        if .1<r[i]<ROUND: s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; b=np.cos(np.clip(abs(s-s[i])/reach,0,1)*math.pi/2)**2; p=p+(v[i]/r[i])[None]*(ROUND-r[i])*b[:,None]
    return p
def join(*parts): return np.concatenate([np.atleast_2d(np.asarray(p,float))[:,:2] for p in parts])
SWING=1.5; WAVE=8.                         # a wall swings by up to 1.5 paces, one swing every 8
class Wood:
    """one wood, written down as if it lay between the side lane (left) and the middle lane"""
    def __init__(s,name): s.F=Frame(name); s.towers=[np.array(s.F.f((x,z))[:2]) for k,l,x,z,t in L.ALLB if 'tower' in k]; s.walls=[]; s.camps=[]; s.hiddens=[]; s.doors=[]
    def wall(s,id,pts,fam='leafy',loop=False,soft=1.2,prio=1,kind='wall',swing=None):
        """a row of trunks along a line of points (corners rounded); loop: once round a closed wood"""
        s.walls.append(dict(id=id,line=soften(dense(np.r_[pts,pts[:1]] if loop else pts),soft,loop),loop=loop,prio=prio,kind=kind,fam=fam,swing=(SWING if prio==1 and soft>0 else 0.) if swing is None else swing))
    def second(s,id,of,a,b,fam=None,away=1.95):
        """a second row behind a wall, on the gaps of the first, between the places nearest to a and b; away: to the right of its direction, negative: to the left"""
        s.walls.append(dict(id=id,of=of,a=a,b=b,away=away,loop=False,prio=2,kind='second',fam=fam,swing=0.))
    def camp(s,id,size,x,z,tips,rows,fam='leafy'):
        """the walls round a camp: one or more rows of trunks; tips: the two trunks at its mouth. Where it looks follows from them"""
        m=np.mean(tips,0); v=np.subtract(tips[1],tips[0]); n=np.array([-v[1],v[0]])/math.hypot(*v); n=n if n@(m-(x,z))>0 else -n; s.camps.append(dict(id=id,size=size,x=x,z=z,face=math.degrees(math.atan2(n[1],n[0])),tips=[tuple(t) for t in tips],mid=tuple(m)))
        for i,r in enumerate(rows): s.walls.append(dict(id=id if i==0 else f'{id}, row {i+1}',line=soften(dense(r),.6),loop=False,prio=0,kind='camp',fam=fam,swing=0.))
    def great(s,id,x,z): s.walls.append(dict(id=id,line=np.array([[x,z]]),loop=False,prio=0,kind='landmark',fam='great',swing=0.))
    def hidden(s,n,kind,name,line,use): s.hiddens.append(dict(n=n,kind=kind,name=name,line=line,use=use))
    def door(s,row):
        """a gap in a row that divides two ways: kept free; the line runs across the row"""
        m=np.mean(row,0); t=row[-1]-row[0]; t=t/math.hypot(*t); s.doors.append([tuple(m+k*np.array([-t[1],t[0]])) for k in (-2.4,0,2.4)])
    def open(s,p):
        """is this free ground: a lane, a way, a camp, water, or a hidden way?"""
        q=np.array([s.F.f(tuple(v)) for v in p]); o=L.ground(q[:,0],q[:,1])['free'].copy()
        for h in [h['line'] for h in s.hiddens]+s.doors: o|=cKDTree(dense(h,.4)).query(p)[0]<2.0
        return o
    def swinging(s,w):
        """the wall's line, swung away from the free ground beside it; free on both sides: half as much to and fro"""
        p=w['line']; d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; n=d[-1]
        if w['swing']<=0 or n<5: return p
        r=np.mean([s.open(offset(p,e,w['loop'])) for e in (1.7,2.5)],0)>.4; l=np.mean([s.open(offset(p,-e,w['loop'])) for e in (1.7,2.5)],0)>.4; m='wrap' if w['loop'] else 'nearest'
        one=gaussian_filter1d(np.where(l&~r,1.,np.where(r&~l,-1.,0.)),7,mode=m); two=gaussian_filter1d((l&r).astype(float),7,mode=m); f=zlib.crc32(w['id'].encode())%997/997*2*math.pi; lam=n/max(1,round(n/WAVE)) if w['loop'] else WAVE; a=2*math.pi*d/lam+f
        e=w['swing']*(one*(.5-.5*np.cos(a))+.42*two*np.sin(a)); return offset(p,e if w['loop'] else e*np.clip(np.minimum(d,n-d)/2.6,0,1),w['loop'])
    def settle(s):
        """when all is written down: swing the walls, lead them round the towers, set the trunks; second rows follow the first"""
        for w in s.walls:
            if 'of' not in w: w['line']=round_towers(s.swinging(w),s.towers) if w['kind'] not in('camp','landmark') else w['line']; w['t']=along(w['line'],w['loop']) if w['kind']!='landmark' else w['line']
        for w in s.walls:
            if 'of' in w: o=next(q for q in s.walls if q['id']==w['of']); w['line']=offset(piece(o['line'],w['a'],w['b']),w['away']); w['fam']=w['fam'] or o['fam']; w['t']=along(w['line'],shift=.5)
        return s
dg=lambda d,s:((-d+s)/L.R2,(-d-s)/L.R2)            # beside the diagonal of the river: d paces from the middle, s across
def part(line,a,b):
    """the piece of a line from a to b paces after its beginning"""
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(line,axis=0).T))]; return line[(s>=a-.11)&(s<=b+.11)]
# ================= wood A =================
A=Wood('A'); F=A.F; W=L.WAYS_A
F.outer=[(36,.6,4),(19,-.9,5),(-17,-1.8,4),(-39.5,-3.6,5.5),(-55.5,-3.4,5.5)]; F.inner=[(-58.5,-2.4,4.5),(-52,1,4),(-39.8,2.6,4.6),(5.5,1.8,5),(34,1.6,6)]; F.middle=[(13,-2.4,4.5),(58,-1.6,5)]
# the outer side of the side lane; behind the second tower a room at the edge of the field, behind the bend another one
A.wall('A outer edge, base to second tower',join(F.lane(41,11.8,outer=True),[(-93.2,10.2),(-96.2,9.9)]),'fir',kind='lane')
A.second('A outer edge, base to second tower, back','A outer edge, base to second tower',(-94,27),(-94,13.5),away=-1.95)
A.wall('A outer edge, second tower',F.lane(11.5,-7.4,outer=True),'fir',kind='lane')
A.wall('A outer edge, second to front tower',join([(-96.2,-14),(-93.4,-14)],F.lane(-15.2,-66,outer=True),[dg(116.4,-9.6)]),'fir',kind='lane')
A.second('A outer edge, second to front tower, back','A outer edge, second to front tower',(-94,-34.5),(-95,-43),away=-1.95)
A.wall('A pool in the bend',[(-93.1,-79.8),dg(124,-8.6),dg(127.6,-5.6),dg(129,-1.05)],'fir')
A.wall('A behind the pool',[(-94.6,-82.4),(-96.4,-82)],'fir',soft=0)
A.great('A great tree in the pool',*dg(120.6,0))
# between the lane and the bay: the small camp, seven paces behind the lane's edge
A.wall('A corner by the bay',join(F.lane(-49,-58.6),F.shore((-70.3,-58.8),(-68.3,-52)),[(-69.3,-51.5),(-71.4,-51.4),(-73.4,-50.6),(-75.3,-49.2)]),loop=True,kind='block')
A.wall('A behind the front tower',join(F.lane(-34.6,-43.8),[(-74.6,-44.4),(-72.4,-45.8),(-70.2,-46.6)],F.shore((-68.5,-46),(-67.4,-38)),[(-68.5,-36.6)]),kind='block')
A.camp('A small camp','small',-71.8,-30.3,((-76.6,-25),(-65.6,-29)),[join(F.lane(-25,-32),[(-76.6,-33.6),(-74.8,-35),(-72.4,-35.4),(-70,-34.9),(-68,-33.5),(-66.4,-31.4),(-65.6,-29)])])
# between the hill and the bay
A.wall('A shore row',F.shore((-56.2,-26.2),(-48.7,-24.2)),'fir')
A.wall('A under the hill, side ramp',join([(-57.9,-8.9)],F.beside(W['over the hill'],(-59,-9.6),(-66,-15.8),-1),[(-66.4,-16.8)],F.beside(W['back door'],(-65.4,-16.9),(-60.7,-19.9),1,TREE+.45),[(-58.95,-19.9)]),'fir',kind='block')
A.wall('A niche, side ramp end',[(-61.9,-17.9),(-61.6,-16.1),(-61.7,-14.2),(-61.9,-12.6)],'fir',soft=0,prio=2)
A.wall('A under the hill, river ramp',join([(-53.4,-11.4),(-53.6,-15.4),(-54.8,-17.9),(-49,-16.8),(-44.8,-17.4),(-43.2,-17.2)],F.beside(W['hill to river'],(-44.6,-16),(-47.4,-12.2),-1),[(-47.4,-11.8)]),'fir',soft=.8,kind='block')
# behind the second tower, and the camp on the hill: its left flank is the cliff
A.wall('A side ramp, south side',join(F.lane(-9,-9.6),F.beside(W['over the hill'],(-73.6,-8.4),(-63.8,-.8),1)),'fir',kind='ramp')
A.wall('A lane by the second tower',F.lane(.5,11.8),kind='lane')
A.camp('A ancient camp','ancient',-55.2,6.6,((-59.4,1.1),(-49.4,8.8)),[[(-59.4,1.1),(-61,2.4),(-62.1,4),(-61.6,5.8),(-60.6,7.4),(-59.4,8.8),(-58.1,9.9),(-56.6,11.1),(-54.7,11.8),(-52.7,11.9),(-51.1,12.4),(-49.6,12.7),(-48.9,10.8),(-49.4,8.8)]],'bare')
# between the hill and the river: a pocket that bulges to the south, with a slip at its back
A.camp('A large camp','large',-32.4,2.4,((-28.9,-6.5),(-28.7,5.7)),[[(-36,-5.2),(-36.7,-3.6),(-37,-1.9),(-37.1,.2),(-37.1,2.3),(-37,4.4),(-36.4,6.4),(-35.1,8),(-33.2,8.8),(-31.2,8.7),(-29.5,7.6),(-28.7,5.7)],[(-30.9,-7.4),(-28.9,-6.5)]])
A.wall('A river ramp, east side',join(F.beside(W['hill to river'],(-38.8,-6.8),(-31,-18.8),1),F.beside(W['mid lane to river'],(-29.6,-16.8),(-29.6,-14.6),-1)),kind='block')
A.wall('A by the way to the river',[(-29.2,-8.6)],soft=0,kind='block')
A.wall('A corner, river ramp',[(-34.2,-14.2),(-32.3,-13.9),(-30.4,-13.9)],soft=0,prio=2)
A.wall('A corner, large camp',[(-36.7,-7.1)],soft=0,prio=2)
A.wall('A mid ramp, north side',join(F.beside(W['over the hill'],(-38.6,7.6),(-30.2,17.2),-1),[(-29.9,17.2)],F.beside(W['mid lane to river'],(-29.6,14.6),(-28.6,8.1),-1)),kind='block')
A.wall('A island at the crossing',join(F.beside(W['mid lane to river'],(-17.7,8),(-18.2,-7),1),F.shore((-18.8,-8.5),(-12.4,-1.8)),F.mid(9.5,17)),loop=True,kind='block')
# between the hill and the base: the camp in a corner of two straight walls
A.wall('A mid ramp, south side',join([(-47,12.6)],F.beside(W['over the hill'],(-46.3,13.7),(-37.4,23.6),1)),'fir',kind='ramp')
l=F.beside(W['behind the hill'],(-59.2,16.2),(-47.6,21.2),-1,TREE-.75); A.wall('A under the cliff, left',[(x-.1,z+.45) for x,z in part(l,0,4.2)],'fir'); A.wall('A under the cliff, right',part(l,9.3,13.5),'fir'); A.door(part(l,5.6,7.9))
A.camp('A medium camp','medium',-62.8,31,((-65.7,23.4),(-55.2,29)),[[(-65.7,23.4),(-67.1,25.2),(-67.4,27.4),(-67.4,31.6),(-67.1,33.5),(-65.7,34.6),(-63.6,34.9),(-58.3,34.9),(-56.5,34.4),(-55.5,33.2),(-55.2,31.1),(-55.2,29)]])
A.second('A medium camp, back','A medium camp',(-62.4,34.9),(-56.8,34.7),'fir',away=1.8)
A.wall('A before the third tower',[(-79,23.9),(-76.9,23.5),(-74.7,23.4)],soft=0,kind='block')
A.wall('A by the third tower',join(F.lane(39.6,31),[(-78.4,31),(-76.6,31.9),(-75.7,33.6),(-75.5,35.7),(-75,37.7),(-74.6,39.2)]),kind='block')
A.wall('A by the second mid tower',join(F.beside(W['behind the hill'],(-49.2,30.4),(-45.4,30.8),1),F.mid(54,65.3),[(-52.3,39),(-50.6,36.7),(-49.5,34.4)]),loop=True,soft=.8,kind='block')
A.hidden(1,'way','slip to the bay',[(-79.6,-46.4),(-75.6,-46.5),(-72,-48.8),(-66.4,-49.1)],'from the side lane into the bay, with a bend: look into the cave, or out of a chase')
A.hidden(2,'way','behind the shore trees',[(-62,-25),(-57.4,-22.4),(-53,-20),(-47.5,-20),(-44.4,-21.8),(-42,-24.6)],'from the back door to the foot of the river ramp, behind a row of firs')
A.hidden(3,'way','behind the lane',[(-77.4,-5.2),(-72.2,-3.8),(-68.9,-.6),(-67.7,9)],'from the second tower to the gold place: a short cut in both directions')
A.hidden(4,'way','under the cliff',[(-62.6,13.2),(-57,14.4),(-51,16.2),(-46.2,18.9),(-44.6,23.4)],'a second way from the gold place towards the middle lane; the door in its middle lets one change over')
A.hidden(5,'way','behind the medium camp',[(-71.4,21),(-71.6,33),(-69,37.6),(-61.4,40),(-56,38.8),(-52.7,35.2),(-52,28)],'from the gold place round the camp to the second tower of the middle lane, close under the wall of the base')
A.hidden(6,'way','door before the third tower',[(-83,26.2),(-76.2,27.8),(-71.6,30.4)],'from the third tower of the side lane to the camp and to the back way without going round by the gold place')
A.hidden(7,'way','back door of the large camp',[(-33.2,-2.6),(-33.7,-7),(-32.7,-9.8),(-30.2,-10.9),(-26,-10.8)],'a second way out: whoever is caught in the camp gets away to the river')
A.hidden(8,'room','room behind the second tower',[(-87.4,-10.4),(-91.4,-10.4),(-94.7,-6.8),(-94.9,6.6)],'one door, at the edge of the field: wait, go home, or fall into the back of who attacks the tower')
A.hidden(9,'room','room in the bend',[dg(118.9,-6.4),dg(118.9,-11),(-94.6,-73),(-94.8,-64)],'behind the trees of the bend, entered from the pool: wait for a wave of soldiers')
A.hidden(10,'room','niche under the hill',[(-55.8,-22),(-57,-18.4),(-57.6,-12.6)],'opens only on the way behind the shore trees: wait for who comes along there')
A.hidden(11,'room','room by the way to the river',[(-26,-10.8),(-30,-10.8),(-33.6,-9.6)],'beside the large camp and joined to it: wait for who runs to the river rune, or who comes to steal the camp')
# ================= wood B (its mirror image is written down) =================
B=Wood('B'); F=B.F; W=L.WAYS_B
F.outer=[(40,.9,4),(23,-1.8,5.5),(-20.5,-1.8,5.5),(-36.5,-3.6,5.5),(-66,-2.4,4.5)]; F.inner=[(-54,-2.4,4.5),(-39.5,1.5,3.5),(-26.6,-1.8,3.5),(9.5,1.2,3),(34,1.6,6)]; F.middle=[(17,-1.8,4),(56.5,-2,5)]
# the outer side: behind the second tower a passage with two doors
B.wall('B outer edge, base to second tower',join(F.lane(41,15.2,outer=True),[(-93.2,14.1),(-96.2,13.9)]),'fir',kind='lane')
B.second('B outer edge, base to second tower, back','B outer edge, base to second tower',(-94,29),(-94,17),away=-1.95)
B.wall('B outer edge, second tower',F.lane(9,-8.2,outer=True),'fir',kind='lane')
B.wall('B outer edge, second to front tower',join([(-96.2,-14.8),(-93.4,-14.8)],F.lane(-16,-66,outer=True),[dg(117,-9.6),dg(123,-8.9),dg(127.4,-5.6),dg(129,-1.05)]),'fir',kind='lane')
B.second('B outer edge, second to front tower, back','B outer edge, second to front tower',(-94,-31),(-95,-42),away=-1.95)
# between the lane and the bay: three closed woods with a crooked slip and a second back door between them
B.wall('B corner by the bay',join(F.lane(-47.4,-57),F.shore((-70,-57.5),(-68.3,-51.4)),[(-69.2,-51.5),(-70.9,-51.6),(-73,-50.7),(-74.6,-48.2),(-76.2,-47.3)]),loop=True,kind='block')
B.wall('B between the back doors',join(F.lane(-36.4,-42.2),[(-76.4,-42.7),(-74.8,-42.6),(-73.2,-43.5),(-71.7,-44.9),(-70,-46.1)],F.shore((-68.4,-45.2),(-67.2,-37.4)),[(-68.6,-36)]),loop=True,kind='block')
B.wall('B by the back door',join(F.lane(-25,-28.6),[(-75.6,-29.6),(-70.6,-29.4)],F.beside(W['back door'],(-69.6,-28.6),(-71,-25.6),-1),[(-73.6,-24.6)]),loop=True,kind='block')
# the small camp between the hill and the bay: a boot, its toe under the hill; the mouth looks at the back door
B.camp('B small camp','small',-59.8,-19.2,((-61,-24.6),(-63.5,-13)),[[(-61,-24.6),(-58.9,-25.3),(-56.9,-24.7),(-55.4,-23.2),(-54.7,-21.3),(-53.1,-20.3),(-51.1,-20.9)],[(-63.5,-13.1),(-60.2,-13.1),(-55.8,-13.1),(-53.7,-13.4),(-51.6,-13.9),(-50.1,-15.4)]])
B.wall('B shore row',join([(-54.2,-24.1)],F.shore((-53.2,-23.9),(-51.4,-24.4)),[(-50.9,-21.6),(-50.8,-18),(-49.6,-16),(-48.1,-14.8)]),'fir',soft=.8)
B.wall('B side ramp, north side',join([(-57.9,-8.9)],F.beside(W['over the hill'],(-59,-9.6),(-63.6,-13),-1)),'fir',kind='ramp')
B.wall('B river ramp, west side',join([(-47.4,-11.8)],F.beside(W['hill to river'],(-47.4,-12.2),(-40.8,-21.6),-1),F.shore((-41.6,-24),(-46,-24.2))),'fir',soft=.8,kind='ramp')
# behind the second tower, and the camp on the hill: two arms of trees, the cliff at its back
B.wall('B side ramp, south side',join(F.lane(-9,-9.6),F.beside(W['over the hill'],(-73.6,-8.4),(-63.8,-.8),1)),'fir',kind='ramp')
B.wall('B lane by the second tower',join(F.lane(-7,1),[(-70.6,.6),(-66.4,-.6)]),kind='lane')
B.wall('B lane by the gold place',F.lane(7,11.8),kind='lane')
B.camp('B large camp','large',-57.6,5.9,((-61.7,1.4),(-51,4.9)),[[(-61.7,1.4),(-62.5,3.1),(-62,5),(-61.1,6.8),(-59.9,8.4),(-58.6,9.8),(-57,10.9),(-55.3,11.8),(-53.5,12.1),(-51.9,10.7),(-50.9,8.8),(-50.6,6.8),(-51,4.9)]],'bare')
# between the hill and the river: a wedge between the shore and the crossing
B.camp('B medium camp by the river','medium',-23.6,-1.4,((-26.8,-7.8),(-27.2,4.2)),[[(-27.2,4.2),(-25.1,4.5),(-23,4.2),(-21.2,3.2),(-20,1.5),(-19.3,-.5),(-18.6,-2.5),(-17.9,-4.5),(-17.6,-6.6),(-17.6,-8.4)]])
B.wall('B wedge, river side',join([(-26.8,-7.8),(-25.3,-9.6),(-23.6,-11.3)],F.shore((-22.9,-11.7),(-22.2,-11.5))),'fir',kind='block',swing=0)
B.wall('B crossing',join(F.shore((-17.6,-8.4),(-13.4,-2.8)),[(-13.2,-1.6),(-15.8,.2)],F.mid(12.5,21),[(-24.6,9.8),(-26.3,8.1)]),kind='block')
B.wall('B corner, river camp',[(-27.3,6.2)],soft=0,prio=2)
B.wall('B river ramp, east side',join(F.beside(W['hill to river'],(-38.6,-6.4),(-31.4,-18.2),1),F.beside(W['mid lane to river'],(-33,-16),(-37.8,-5),-1),[(-38.4,-4.4)]),kind='block')
B.wall('B mid ramp, north side',join(F.beside(W['over the hill'],(-38.6,7.6),(-33.8,13.2),-1),F.beside(W['mid lane to river'],(-35.4,13),(-37.8,6.6),-1)),kind='block')
# between the hill and the base: a trough that reaches to the foot of the cliff
B.wall('B mid ramp, south side',join([(-47,12.6)],F.beside(W['over the hill'],(-46.3,13.7),(-37.3,23.7),1)),'fir',kind='ramp')
l=F.beside(W['behind the hill'],(-59.2,17.4),(-47.6,21.6),-1,TREE-.5); B.wall('B under the cliff, left',part(l,0,4.2),'fir'); B.wall('B under the cliff, right',part(l,9.3,13.5),'fir'); B.door(part(l,5.6,7.9))
B.camp('B medium camp by the base','medium',-70.8,31.8,((-74.9,24.6),(-63.9,29.9)),[[(-63.9,29.9),(-64.3,32),(-64.9,34),(-65.8,35.9),(-67.1,37.6),(-68.8,39.2)],[(-74.9,24.6),(-75.2,26.7),(-76,28.7),(-77.4,30.2)]])
B.wall('B by the third tower',join([(-76.4,23)],F.lane(23.8,40.4)),kind='lane')
B.wall('B under the base',[(-62.6,31.8),(-62.6,33.9),(-62.1,36),(-61.2,38),(-59.8,39.8),(-58.4,41.4),(-57,43)])
B.wall('B by the second mid tower',join(F.beside(W['behind the hill'],(-53.2,28.6),(-45,31),1),[(-43.6,31)],F.mid(52.5,60),F.beside(W['by the base'],(-51,37.5),(-53.6,31.6),-1)),loop=True,kind='block')
B.hidden(12,'way','crooked slip to the bay',[(-79.6,-44.8),(-75.2,-44.9),(-71.6,-47.9),(-66.6,-48.3)],'from the side lane into the bay, with a bend: turn off from a chase')
B.hidden(13,'way','second back door',[(-79.6,-32.8),(-73,-32.7),(-66,-31.8)],'behind the front tower: come out behind who draws the beasts of the small camp to the lane')
B.hidden(14,'way','door to the gold place',[(-77.4,3.9),(-72.4,3.9),(-67.6,7.4)],'from the second tower straight to the gold rune')
B.hidden(15,'way','under the cliff',[(-62.6,13.4),(-57,14.8),(-51,16.6),(-46.2,19),(-44.6,23.4)],'a second way from the gold place towards the middle lane; the door in its middle lets one change over')
B.hidden(16,'way','passage behind the second tower',[(-87.4,-11.4),(-91.6,-11.4),(-94.6,-7.5),(-94.9,0),(-94.7,7),(-92,11.6),(-88,11.6)],'two doors, at the edge of the field: walk round who dives under the tower')
B.hidden(17,'room','room in the shore wood',[(-49,-26.4),(-48.4,-21),(-46,-17.4)],'opens on the bay: look at the cave, or wait at the foot of the river ramp')
B.hidden(18,'way','slip to the river',[(-23,-4),(-20.6,-8.2),(-18.6,-11.6)],'the second way out of the camp by the river: slip in from the water, or away over it')
WOODS={'A':A.settle(),'B':B.settle()}
# ---- the whole field: the sunny half as written, the dusky half its exact mirror image through the middle
FAMILY={'leafy':dict(height=4.9,crown=3.8,leaves_from=2.2,models={'sunny':['oak1','oak2','oak3','oak4'],'dusky':['twist1','twist2','twist3']}),'fir':dict(height=5.8,crown=2.75,leaves_from=.6,models={'sunny':['fir1','fir2','fir3'],'dusky':['fir1','fir2','fir3']}),'bare':dict(height=4.2,crown=2.35,leaves_from=1.6,models={'sunny':['dead1','dead2'],'dusky':['dead1','dead2']}),
 'birch':dict(height=5.4,crown=3.4,leaves_from=2.2,models={'sunny':['oak2'],'dusky':['twist2']}),'great':dict(height=8.8,crown=6.4,leaves_from=3.6,models={'sunny':['oak3'],'dusky':['twist1']})}
N=2*L.HALF; AX=np.arange(N)-L.HALF+.5; X,Z=np.meshgrid(AX,AX)
def lines_of():
    """the lines of all hidden ways and doors on the whole field"""
    o=[]
    for n,wd in WOODS.items():
        for h in [h['line'] for h in wd.hiddens]+wd.doors: l=dense(h,.25); l=l if n=='A' else np.c_[-l[:,1],-l[:,0]]; o+=[l,-l]
    return o
def ground():
    """what is shut without any tree: rock, cliffs, the edge of the field, and every square beside the ways that is steeper than a step"""
    G=L.ground(X,Z); g=np.arange(N+1.)-L.HALF; HX,HZ=np.meshgrid(g,g); H=L.height(HX,HZ); c=np.stack([H[:-1,:-1],H[1:,:-1],H[:-1,1:],H[1:,1:]]); steep=c.max(0)-c.min(0)
    way=G['lane']|G['path']|G['ramp']; h=cKDTree(np.concatenate(lines_of())).query(np.c_[X.ravel(),Z.ravel()])[0].reshape(N,N); way|=h<1.1
    cliff=G['rock']|G['baserim']|((G['hd']<L.HILL_R)&~G['hilltop']&~G['ramp'])|(np.maximum(abs(X),abs(Z))>L.WALK); return cliff|((steep>.8)&~way&~G['river']),G,H,steep,way,h
SHUT,GR,HEIGHT,STEEP,WAY,HID=ground()
def reach(shut):
    from scipy.ndimage import label
    l,_=label(~shut); s=np.bincount(l.ravel()); s[0]=0; return l==s.argmax()
def smoothed(shut):
    """shuts what nobody can reach and every notch in which nobody could stand"""
    while True:
        walk=reach(shut); s=~walk; near=sum(np.pad(s,1,constant_values=True)[1+a:N+1+a,1+b:N+1+b].astype(int) for a,b in ((1,0),(-1,0),(0,1),(0,-1))); notch=walk&(near>=3)
        if not notch.any(): return s
        shut=s|notch
def tight(walk,body=4.,S=4):
    """free squares into which nobody `body` paces wide comes; the ways themselves, hidden ones too, stay as they are"""
    from scipy.ndimage import distance_transform_edt as edt
    d=edt(np.kron(walk,np.ones((S,S),bool)))/S; ok=d>=body/2-.1; c=(edt(~ok)/S<=body/2-.05).reshape(N,S,N,S).mean((1,3))>.5; return walk&~c&~WAY&~(HID<2.3)&~GR['house']&~GR['tower room']&~GR['base']
def cells(T):
    """200 x 200 cells of one pace: 0 free, 1 closed by wood, 2 cliff, rock or edge; and the squares of it that were corners to stick in"""
    d=cKDTree(T).query(np.c_[X.ravel(),Z.ravel()])[0].reshape(N,N); big=[w['line'][0] for w in WOODS['A'].walls if w['fam']=='great']; s=smoothed(SHUT|(d<TREE)|np.any([np.hypot(X-k*x,Z-k*z)<1.8 for x,z in big for k in (1,-1)],0)); plug=np.zeros((N,N),bool)     # a great tree has a foot of 1.8 paces
    for _ in range(4):
        t=tight(~s); t|=t[::-1,::-1]
        if not t.any(): break
        n=smoothed(s|t); plug|=n&~s; s=n
    return np.where(s,np.where(SHUT,2,1),0).astype(np.int8),d,plug
def plant(seed=7):
    """every trunk of the sunny half (place, wall, role, kind, height, turn), then its mirror image"""
    die=lambda wall,i,what=0:np.random.default_rng([seed,zlib.crc32(wall.encode()),i,what])     # each trunk has its own die: a change at one wall leaves all others as they are
    out=[]; bush=[]
    for n,wd in WOODS.items():
        f=(lambda p:(p[0],p[1])) if n=='A' else (lambda p:(-p[1],-p[0])); taken=[]; hid=cKDTree(np.concatenate([dense(h['line'],.25) for h in wd.hiddens]))
        for w in sorted(wd.walls,key=lambda w:w['prio']):
            t=w['t']; m=len(t); own=[]
            for i,p in enumerate(t):
                if taken and min(math.dist(p,q) for q in taken)<(1.65 if w['kind']=='second' else 1.5): own.append(None); continue
                own.append(p); taken.append(tuple(p)); end=not w['loop'] and i in(0,m-1); fam=w['fam']
                if fam=='leafy' and i%2 and hid.query(p)[0]<5.5: fam='fir'                       # where trees must hide somebody every second one is a fir with boughs to the ground
                out.append(dict(p=p,i=i,wood=n,wall=w['id'],kind=w['kind'],fam=fam,end=end,back=w['kind']=='second',shade=wd.walls.index(w)%4))
            for i in range(m if w['loop'] else m-1):
                a,b=own[i],own[(i+1)%m]
                if a is not None and b is not None: q=f(tuple((np.array(a)+b)/2)); bush.append([round(q[0],2),round(q[1],2),round(float(die(w['id'],i,1).uniform(.8,1.05)),2),int(w['kind']=='second')])
        for c in wd.camps:                                              # the gate: the two trees at the mouth are golden and taller
            for q in c['tips']: t=min((t for t in out if t['wood']==n),key=lambda t:math.dist(t['p'],q)); assert math.dist(t['p'],q)<1.1,(c['id'],q,t['p']); t['gate']=c['id']; t['fam']='birch'
    T=[]
    for t in out:
        rng=die(t['wall'],t['i']); p=np.array(t['p'])+rng.uniform(-.06,.06,2); x,z=(p[0],p[1]) if t['wood']=='A' else (-p[1],-p[0]); F=FAMILY[t['fam']]; h=F['height']*rng.uniform(.93,1.07)*(1.2 if 'gate' in t else 1.1 if t['end'] else 1.)
        T.append([round(float(x),2),round(float(z),2),TREE if t['fam']!='great' else 1.8,t['fam'],round(float(h),2),round(float(rng.uniform(0,6.283)),2),t['wall'],'gate' if 'gate' in t else 'landmark' if t['fam']=='great' else 'second row' if t['back'] else 'end' if t['end'] else 'row',4 if 'gate' in t else t['shade'] if rng.random()<.8 else (t['shade']+1)%4])
    P=np.array([t[:2] for t in T]); k=cKDTree(P); drop=set()
    for a,b in sorted(k.query_pairs(1.5)):
        if a not in drop: drop.add(a if T[b][7]=='gate' else b)
    T=[t for i,t in enumerate(T) if i not in drop]; mirror=[[-t[0],-t[1]]+t[2:5]+[round((t[5]+math.pi)%(2*math.pi),2)]+t[6:] for t in T]; return T+mirror,bush+[[-b[0],-b[1]]+b[2:] for b in bush]
def jams(T,K):
    """gaps between two trunks in which one could stick: 2.25 to 4.05 paces from trunk to trunk with free ground between them. There must be none"""
    P=np.array([t[:2] for t in T]); near=cKDTree(P); out=[]
    for i,j in near.query_pairs(4.05):
        d=math.dist(P[i],P[j])
        if d<2.25 or near.query((P[i]+P[j])/2)[0]<=d/2-.05: continue
        q=P[i]+(P[j]-P[i])*np.linspace(0,1,41)[:,None]
        if (K[(q[:,1]+L.HALF).astype(int),(q[:,0]+L.HALF).astype(int)]==0).any(): out.append((T[i][6],T[j][6],round(d,2),((P[i]+P[j])/2).round(1).tolist()))
    return out
def hedges(B,K,T):
    """bushes in the gaps: 2 m high where one could look through a single row from one way to another and in every second row; hip high at the foot of all other walls"""
    P=cKDTree(np.array([t[:2] for t in T])); free=lambda x,z:K[min(max(int(z+L.HALF),0),N-1),min(max(int(x+L.HALF),0),N-1)]==0; out=[]
    for x,z,h,second in B:
        a,b=(P.data[i] for i in P.query((x,z),2)[1]); u=(b-a)/max(math.dist(a,b),1e-6); both=all(any(free(x-u[1]*s*d,z+u[0]*s*d) for d in(1.7,2.2,2.7)) for s in(1,-1)); out.append([x,z,round(1.9+.6*(h-.8),2) if both or second else h])
    return out
def fill(K,T):
    """crowns that close the hollows of the woods: to be drawn, not to be walked into. Each stands where the wood is emptiest, until no place is farther than 1.9 paces from a trunk"""
    S=2; k=np.kron(K==1,np.ones((S,S),bool)); g=(np.arange(N*S)+.5)/S-L.HALF; gx,gz=np.meshgrid(g,g); P=np.array([t[:2] for t in T]); m=k&(gz-gx>0); q=np.c_[gx[m],gz[m]]; i=cKDTree(P); d,j=i.query(q); from_free=cKDTree(np.c_[X[K==0],Z[K==0]]).query(q)[0]; d[from_free<1.5]=0; out=[]
    while len(q) and d.max()>1.9: a=int(d.argmax()); p=q[a]; t=T[j[a]]; f={'birch':'leafy','great':'fir'}.get(t[3],t[3]); out.append([round(float(p[0]),2),round(float(p[1]),2),f,round(FAMILY[f]['height']*1.05,2)]); d=np.minimum(d,np.minimum(np.hypot(*(q-p).T),np.hypot(*(q+p).T)))
    return out+[[-a,-b,f,h] for a,b,f,h in out]
def rim(T):
    """two rows of firs outside the field, behind the outer walls: one looks into a wood there, not through a single row into nothing"""
    P=cKDTree(np.array([t[:2] for t in T])); out=[]
    for r,(e,off) in enumerate(((97.9,0.),(100.2,1.05))):
        for z in np.arange(-74+off,45,2.1):
            for p in ((-e-.35*math.sin(z*.55+r),z),(-z,e+.35*math.sin(z*.55+r))):
                if P.query(p)[0]>1.8: out.append([round(float(p[0]),2),round(float(p[1]),2),'fir',round(5.8*(1.04+.08*math.sin(z*1.7+r)),2)])
    return out+[[-a,-b,f,h] for a,b,f,h in out]
def width(K,line,side=3.4,R=8):
    """how wide a body can go along this line from its beginning to its end; closed squares count as squares"""
    from scipy.ndimage import distance_transform_edt as edt, label
    l=dense(line,.2); a=np.maximum(np.floor(l.min(0)-6+L.HALF).astype(int),0); b=np.minimum(np.ceil(l.max(0)+6+L.HALF).astype(int),N); s=np.kron(K[a[1]:b[1],a[0]:b[0]]==0,np.ones((R,R),bool)); d=edt(np.pad(s,1))[1:-1,1:-1]/R; gx=(np.arange(s.shape[1])+.5)/R+a[0]-L.HALF; gz=(np.arange(s.shape[0])+.5)/R+a[1]-L.HALF; q=np.ones(s.shape,bool); q[np.clip(((l[:,1]-gz[0])*R).round().astype(int),0,s.shape[0]-1),np.clip(((l[:,0]-gx[0])*R).round().astype(int),0,s.shape[1]-1)]=False; near=edt(q)/R<=side
    def top(p): m=(np.hypot(gx[None]-p[0],gz[:,None]-p[1])<1.8); return np.unravel_index(int(np.where(m,d,-1).argmax()),d.shape)
    s0,e0=top(l[3]),top(l[-4]); lo,hi=0.,8.
    for _ in range(12):
        r=(lo+hi)/2; c,_n=label((d>=r)&near)
        if c[s0] and c[s0]==c[e0]: lo=r
        else: hi=r
    if os.environ.get('FAST'): c=[(2*float(np.where(np.hypot(gx[None]-p[0],gz[:,None]-p[1])<1.5,d,0).max()),tuple(p.round(1))) for p in l[8:-8:4]]; print('   narrowest near',min(c)[1] if c else '',end=' ')
    return round(2*lo,2)
def outlines(K,T):
    """each closed wood as one shape: its outline (and holes), its trunks, and the part of its inside that no trunk stands near"""
    import cv2; S=8; n=2*L.HALF*S; m=np.zeros((n,n),np.uint8); q=lambda x,z:(int(round((x+L.HALF)*S)),int(round((z+L.HALF)*S)))
    for t in T: cv2.circle(m,q(t[0],t[1]),int(round(t[2]*S)),1,-1)
    disc=m.copy(); d=cv2.distanceTransform(1-m,cv2.DIST_L2,5)/S; big=cv2.resize((K==1).astype(np.uint8),(n,n),interpolation=cv2.INTER_NEAREST); inner=(big>0)&(cv2.erode(big,np.ones((S+1,S+1),np.uint8))>0); m=((m>0)|inner).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))
    k,lab=cv2.connectedComponents(m,connectivity=4); W=lambda c:[[round(float(p[0][0])/S-L.HALF,2),round(float(p[0][1])/S-L.HALF,2)] for p in cv2.approxPolyDP(c,1.2,True)]; own={}
    for i,t in enumerate(T): a,b=q(t[0],t[1]); own.setdefault(int(lab[min(b,n-1),min(a,n-1)]),[]).append(i)
    out=[]
    for l in range(1,k):
        if l not in own: continue
        one=(lab==l).astype(np.uint8); C,H=cv2.findContours(one,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); o=[(W(c),cv2.contourArea(c)) for c,h in zip(C,H[0]) if h[3]<0]; ho=[W(c) for c,h in zip(C,H[0]) if h[3]>=0 and cv2.contourArea(c)>S*S]; hollow=((one>0)&(d>.35)&(disc==0)).astype(np.uint8); hollow=cv2.morphologyEx(hollow,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); D,_=cv2.findContours(hollow,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); ins=[W(c) for c in D if cv2.contourArea(c)>2*S*S]; o.sort(key=lambda v:-v[1]); names=sorted({T[i][6] for i in own[l]}); out.append(dict(id=len(out),walls=names,side='sunny' if own[l][0]<len(T)//2 else 'dusky',area=round(float(one.sum())/S/S,1),outline=o[0][0],holes=ho,inside=ins,trees=own[l]))
    return out
def write_map(T,K,fn='map.json'):
    """the field in the shape the game's rules read"""
    free=K==0
    for k,lane,x,z,_ in L.ALLB: free=free|(np.hypot(X-x,Z-z)<L.RAD[k]+.6)          # the game closes buildings itself and frees them when they fall
    ln={'top':0,'mid':1,'bottom':2,'heart':-1}; kn={'tower1':'tower1','tower2':'tower2','tower3':'tower3','heart tower':'tower4','barracks sword':'rax','barracks bow':'rax','heart':'core','fountain':'fountain'}
    m=dict(lanes=[[[p[0],p[1]] for p in L.LANES[k]] for k in ('top','mid','bottom')],buildings=[dict(kind=kn[k],lane=ln[l],team=t,x=x,z=z) for k,l,x,z,t in L.ALLB],camps=[dict(x=x,z=z,big=int(k!='small'),level=k,side=t,leash=L.LEASH[i%len(L.CAMPS)]) for i,(k,x,z,t) in enumerate(L.ALLC)],boss=list(L.BOSS),runes=[[x,z] for k,x,z in sorted(L.ALLR,key=lambda r:r[0]!='river')],
     trees=[[t[0],t[1],0,1.0,0,int(i>=len(T)//2)] for i,t in enumerate(T)],blocked=[''.join('0' if c else '1' for c in r) for r in free],height=[round(float(v),3) for v in HEIGHT.ravel()],fountain=list(L.FOUNTAIN),half=L.HALF,rocks=[],paths=[[[round(sg*x,1)+0.,round(sg*z,1)+0.] for x,z in ((p[0],p[1]) if n=='A' else (-p[1],-p[0]) for p in q)] for sg in(1,-1) for n,W_ in(('A',L.WAYS_A),('B',L.WAYS_B)) for q in W_.values()]); json.dump(m,open(fn,'w')); return m
def worth(K,line,room):
    """what a hidden way saves: the walk from its beginning to its end with it, and how much longer it is when it is shut in the middle; for a room: its ground behind the door (paces2) and the walk from the door to the farthest corner"""
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import dijkstra
    from scipy.ndimage import label
    n=len(K); free=K==0; at=lambda p:(int(math.floor(p[1]+L.HALF)),int(math.floor(p[0]+L.HALF))); J,I=np.mgrid[0:n,0:n]; mid=lambda p:np.hypot(I+.5-L.HALF-p[0],J+.5-L.HALF-p[1])
    def start(p,fr): d=np.where(fr,mid(p),1e9); return np.unravel_index(int(d.argmin()),d.shape)
    def walk(fr,a):
        lo=np.maximum(np.array(a)-70,0); hi=np.minimum(np.array(a)+70,n); f=fr[lo[0]:hi[0],lo[1]:hi[1]]; h,w=f.shape; id=np.arange(h*w).reshape(h,w); R,C,V=[],[],[]
        for dj,di,v in ((0,1,1.),(1,0,1.),(1,1,2**.5),(1,-1,2**.5)):
            s=np.s_[:h-dj,max(0,-di):w-max(0,di)]; t=np.s_[dj:,max(0,di):w-max(0,-di)]; ok=f[s]&f[t]
            if dj and di: ok&=f[np.s_[dj:,max(0,-di):w-max(0,di)]]&f[np.s_[:h-dj,max(0,di):w-max(0,-di)]]
            R.append(id[s][ok]); C.append(id[t][ok]); V.append(np.full(ok.sum(),v))
        g=csr_matrix((np.concatenate(V),(np.concatenate(R),np.concatenate(C))),shape=(h*w,h*w)); d=dijkstra(g,directed=False,indices=id[a[0]-lo[0],a[1]-lo[1]]).reshape(h,w); out=np.full((n,n),np.inf); out[lo[0]:hi[0],lo[1]:hi[1]]=d; return out
    l=dense(line)
    if room:                                                            # shut the door and see what falls away
        best=(0,None)
        for q in l[::3]:
            fr=free&(mid(q)>2.7); lab,_=label(fr); s=np.bincount(lab.ravel()); s[0]=0; m=fr&(lab!=s.argmax())&(mid(l[-1])<30); best=max(best,(int(m.sum()),tuple(q)),key=lambda v:v[0])
        if best[0]<10: return dict(ground=int((free&(cKDTree(l[len(l)//2:]).query(np.c_[I.ravel()+.5-L.HALF,J.ravel()+.5-L.HALF])[0].reshape(n,n)<3)).sum()),depth=None)
        a=start(line[0],free); d=walk(free,a); fr=free&(mid(best[1])>2.7); lab,_=label(fr); s=np.bincount(lab.ravel()); s[0]=0; m=fr&(lab!=s.argmax())&(mid(l[-1])<30); return dict(ground=best[0],depth=round(float(d[m].max()),1))
    a,b=start(line[0],free),start(line[-1],free); d=walk(free,a)[b]; long=0
    for q in ([p for p in l if min(math.dist(p,l[0]),math.dist(p,l[-1]))>3.6][::4] or [l[len(l)//2]]): long=max(long,walk(free&(mid(q)>2.6),a)[b])
    return dict(walk=round(float(d),1),saves=round(float(long-d),1) if long<1e6 else None)
def near_way(p,ways):
    """the way that passes nearest to a camp, in front of its mouth"""
    b=(1e9,)
    for n,q in ways.items():
        l=dense(q); d=np.hypot(*(l-np.array(p)).T); i=int(d.argmin()); b=min(b,(float(d[i]),n,(round(float(l[i][0]),2),round(float(l[i][1]),2))))
    return b
MAIN=('back door','over the hill','behind the hill','by the base','mid lane to river')
def build():
    """trees, squares, bushes: everything but the writing"""
    T,B_=plant(); P=np.array([t[:2] for t in T]); K,d,plug=cells(P); assert (K==K[::-1,::-1]).all(),'the halves differ'; B_=hedges(B_,K,T)
    from scipy.ndimage import distance_transform_edt as edt
    far=cKDTree(np.r_[P,[b[:2] for b in B_],np.c_[X[plug],Z[plug]]]).query(np.c_[X.ravel(),Z.ravel()])[0].reshape(N,N).round(6); bare=(K==1)&(edt(K>0)<1.5)&(far>1.5); return T,B_,K,plug|bare|bare[::-1,::-1]           # no closed square at free ground looks empty
def table(K,T):
    """the mouths of the camps and the hidden ways of the sunny half as they came out"""
    mouths=[]; hidden=[]; P=np.array([t[:2] for t in T])
    for side,sg in (('sunny',1),('dusky',-1)):
        for n,wd in WOODS.items():
            f=(lambda p:(round(sg*p[0],2)+0.,round(sg*p[1],2)+0.)) if n=='A' else (lambda p:(round(-sg*p[1],2)+0.,round(-sg*p[0],2)+0.))
            for c in wd.camps:
                a,b=(P[int(np.hypot(*(P-np.array(f(q))).T).argmin())] for q in c['tips']); m=(a+b)/2; o=f((c['x'],c['z'])); u=np.array([math.cos(math.radians(c['face'])),math.sin(math.radians(c['face']))]); e=f((c['x']+u[0],c['z']+u[1])); wy=near_way(np.array(c['mid'])+2*u,{k:v for k,v in (L.WAYS_A if n=='A' else L.WAYS_B).items() if k in MAIN})
                mouths.append(dict(name=side+' '+c['id'],size=c['size'],side=side,wood=n,camp=o,face=round(math.degrees(math.atan2(e[1]-o[1],e[0]-o[0])),1),middle=[round(float(v),2) for v in m],tips=[a.tolist(),b.tolist()],trunk_to_trunk=round(float(math.dist(a,b)),2),free=round(float(math.dist(a,b))-2*TREE,2),depth=round(float(math.dist(m,o)),2),way=wy[1],way_at=f(wy[2]),to_way=round(math.dist((c['x'],c['z']),wy[2]),1),leash=L.LEASH[[tuple(q[1:]) for q in L.CAMPS].index(next(tuple(q[1:]) for q in L.CAMPS if math.dist(q[1:],(sg*o[0],sg*o[1]))<.3))]))
            for h in wd.hiddens:
                line=[f(p) for p in h['line']]; hidden.append(dict(n=h['n'],kind=h['kind'],name=h['name'],side=side,wood=n,line=line,use=h['use'],width=width(K,line),**((worth(K,line,h['kind']=='room') if not os.environ.get('FAST') else {}) if side=='sunny' else {k:v for k,v in next(q for q in hidden if q['n']==h['n']).items() if k in('walk','saves','ground','depth')})))
    return mouths,hidden
if __name__=='__main__':
    T,B_,K,plug=build(); J=jams(T,K); print('one could stick between',J); assert not J or os.environ.get('FAST'); write_map(T,K); mouths,hidden=table(K,T); F_=fill(K,T); R_=rim(T); j,i=np.where(plug)
    ways={s+' '+n+' '+k:[[round(v,2)+0. for v in (g(p)+tuple(p[2:]))] for p in q] for s,sg in (('sunny',1),('dusky',-1)) for n,W_ in (('A',L.WAYS_A),('B',L.WAYS_B)) for g in ((lambda p,sg=sg,n=n:(sg*p[0],sg*p[1]) if n=='A' else (-sg*p[1],-sg*p[0])),) for k,q in W_.items()}
    O=outlines(K,T); meta=dict(about='Every solid tree of the field, the closed woods as shapes, the free ground, the mouths of the camps, the hidden ways. Written by woods.py; the dusky half is the exact mirror image of the sunny one: tree i + n/2 is the image of tree i.',units='paces (1 pace = 0.7 m) for places and radii, metres for heights; x to the right, z towards the viewer; angles in degrees, 0 = to the right, 90 = towards the viewer; turns in radians',half=L.HALF,walk=L.WALK,gap=GAP,
     trees='x, z, radius that is closed for feet, family, height in metres, turn, wall, role (row, second row, gate = the golden tree at a camp\'s mouth, end = end of a wall, landmark), colour (0 to 3: one for each wall with a few neighbours in the next shade; 4 = golden)',bushes='x, z, height in metres: not solid, one in every gap of a row; 2 m where a single row stands between two ways and in second rows, else 0.8 to 1.05 m',plugs='x, z, height: a bush or a stone, one on each closed square that was a corner to stick in; the square is closed in `closed`',fill='x, z, family, height: crowns inside closed woods, to draw, not solid (their ground is closed already)',rim='the same outside the field',closed='rows from z = -99.5 to 99.5, in each the cells from x = -99.5 to 99.5: 0 free, 1 wood, 2 cliff, rock or edge',woods='each closed wood as one shape: outline, holes, inside = ground of the wood on which no trunk stands, trees = numbers of its trunks',hidden='width = how wide a body gets through, measured on the closed squares; saves = how much longer the walk is without it')
    json.dump(dict(meta=meta,families=FAMILY,trees=T,bushes=B_,plugs=[[float(X[b,a]),float(Z[b,a]),1.1] for a,b in zip(i,j)],fill=F_,rim=R_,closed=[''.join(str(int(c)) for c in r) for r in K],woods=O,mouths=mouths,hidden=hidden,ways=ways,way_widths={k:width(K,q) for k,q in ways.items() if k.startswith('sunny')}),open('woods.json','w'),separators=(',',':'))
    [print(h['n'],h['name'],{k:h[k] for k in('width','walk','saves','ground','depth') if k in h}) for h in hidden if h['side']=='sunny']; [print(m['name'],m['free'],'face',m['face'],'to way',m['to_way'],'mouth before the beasts',m['depth']) for m in mouths[:8]]; print('trees',len(T),'bushes',len(B_),'plugs',int(plug.sum()),'fill',len(F_),'rim',len(R_),'free cells',int((K==0).sum()),'closed woods',len(O))
