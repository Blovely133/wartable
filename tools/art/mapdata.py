"""Wartable map layout. One source of truth for Blender, the ground painter and Godot.
Board coordinates: x right, z toward the player, -60..60. Point symmetric."""
import json, math, random, numpy as np
R2=math.sqrt(2)
def refl(p): return (-p[0],-p[1])
def swap(p): return (-p[1],-p[0])          # mirror across the base-to-base diagonal
TOP=[(-46,40),(-47.5,32),(-48,14),(-48,-8),(-47.5,-28),(-44.5,-38),(-38,-44.5),(-28,-47.5),(-8,-48),(14,-48),(32,-47.5),(40,-46),(47,-47)]
MID=[(-41,41),(-34,34),(-24,23),(-12,13),(0,0),(12,-13),(24,-23),(34,-34),(41,-41),(47,-47)]
BOT=[swap(p) for p in TOP[:-1]]+[(47,-47)]
BOT=[(-40,46)]+[swap(p) for p in TOP[1:-2]]+[(46,-40),(47,-47)]
LANES=[TOP,MID,BOT]
def sun_buildings():
    top=[("tower1",(-52,-12)),("tower2",(-52,14)),("rax",(-51.5,31.5))]
    mid=[("tower1",(-14.5,8.5)),("tower2",(-26.5,19.5)),("rax",(-37.5,30.5))]
    out=[]
    for k,p in top: out.append((k,0,p))
    for k,p in mid: out.append((k,1,p))
    for k,p in top: out.append((k,2,swap(p)))
    out+= [("tower3",-1,(-47.5,40.5)),("tower3",-1,(-40.5,47.5)),("core",-1,(-47.5,47.5)),("fountain",-1,(-55,55))]
    return out
SUN=sun_buildings()
BUILD=[dict(kind=k,lane=l,team=0,x=p[0],z=p[1]) for k,l,p in SUN]
def dusk(k,l,p):
    q=refl(p); return dict(kind=k,lane={0:2,2:0}.get(l,l),team=1,x=q[0],z=q[1])
BUILD+=[dusk(*b) for b in SUN]
C=[((-33,3),0),((-31,-15),1),((-3,33),0),((15,31),1)]
CAMPS=[dict(x=c[0],z=c[1],big=b,side=0) for c,b in C]+[dict(x=-c[0],z=-c[1],big=b,side=1) for c,b in C]
BOSS=(-27,-27)
RUNES=[(-14,-14),(14,14)]
P=[[(-47,4),(-33,3),(-22,9),(-16,14)],[(-33,3),(-31,-15),(-24,-21)],[(-31,-15),(-47,-20)],[(-33,3),(-36,18),(-40,34)],[(-22,9),(-17,-4),(-9,-9)]]
PATHS=P+[[swap(q) for q in l] for l in P]
PATHS+= [[refl(q) for q in l] for l in PATHS]
def segd(px,pz,a,b):
    dx,dz=b[0]-a[0],b[1]-a[1]; L=dx*dx+dz*dz
    t=np.clip(((px-a[0])*dx+(pz-a[1])*dz)/L,0,1)
    return np.hypot(px-a[0]-t*dx,pz-a[1]-t*dz)
def polyd(px,pz,pl):
    d=1e9
    for a,b in zip(pl[:-1],pl[1:]): d=np.minimum(d,segd(px,pz,a,b))
    return d
def lane_d(x,z): return np.minimum(np.minimum(polyd(x,z,TOP),polyd(x,z,MID)),polyd(x,z,BOT))
def path_d(x,z):
    d=1e9
    for p in PATHS: d=np.minimum(d,polyd(x,z,p))
    return d
def river_s(x,z):
    t=(x+z)/R2; s=(x-z)/R2
    return s-(1.3*np.sin(t*.13)+.7*np.sin(t*.31))
def sst(a,b,v):
    t=np.clip((v-a)/(b-a),0,1); return t*t*(3-2*t)
def base_d(x,z): return np.minimum(np.hypot(x+50,z-50),np.hypot(x-50,z+50))
def height(x,z):
    x=np.asarray(x,float); z=np.asarray(z,float)
    n=lambda a,b: np.sin(a*.21+1.3)*np.cos(b*.17-.4)+.5*np.sin(a*.43+b*.31)
    h=.14*(n(x,z)+n(-x,-z))
    ld=lane_d(x,z)
    h*=sst(2.5,8,ld)
    r=np.abs(river_s(x,z))
    pit=np.hypot(x-BOSS[0],z-BOSS[1])
    ford=1-sst(3,7,ld)
    h=h*(sst(4,9,r))-(.95-.42*ford)*(1-sst(3.0,6.2,r))
    h=np.where(pit<8.5,h*(sst(5,8.5,pit))-.35*(1-sst(5,8.5,pit)),h)
    h=h+1.7*(1-sst(19.5,25,base_d(x,z)))
    e=np.maximum(np.abs(x),np.abs(z))
    h=h+sst(56.0,59.5,e)*1.1*(1-(1-sst(2.0,5.0,r)))
    return h
def build():
    rnd=random.Random(11)
    trees=[]; 
    def ok(x,z,r):
        if max(abs(x),abs(z))>58.6: return False
        if lane_d(x,z)<4.9: return False
        if abs(river_s(x,z))<6.4: return False
        if base_d(x,z)<24.5: return False
        if path_d(x,z)<2.7: return False
        if math.hypot(x-BOSS[0],z-BOSS[1])<8.6: return False
        for c in CAMPS:
            if math.hypot(x-c['x'],z-c['z'])<5.2: return False
        for c in RUNES:
            if math.hypot(x-c[0],z-c[1])<3.5: return False
        for b in BUILD:
            if math.hypot(x-b['x'],z-b['z'])<4.0: return False
        return True
    cand=0
    while cand<9000:
        cand+=1
        x=rnd.uniform(-59,59); z=rnd.uniform(-59,59)
        if z-x<1: continue
        if not ok(x,z,0): continue
        if any((x-t[0])**2+(z-t[1])**2<2.55**2 for t in trees): continue
        k=rnd.choices([0,1,2],[5,3,2])[0]
        trees.append((round(x,2),round(z,2),k,round(rnd.uniform(.82,1.2),2),round(rnd.uniform(0,6.28),2),0))
    # guarantee the mirrored half never collides at the river
    trees+= [(-a,-b,k,s,r,1) for a,b,k,s,r,_ in trees]
    rocks=[]
    tries=0
    while len(rocks)<46 and tries<20000:
        tries+=1
        x=rnd.uniform(-58,58); z=rnd.uniform(-58,58)
        if z-x<0: continue
        r=abs(river_s(x,z))
        near=(5.6<r<7.6 and lane_d(x,z)>4.6) or (3.4<lane_d(x,z)<4.5 and r>7 and base_d(x,z)>26)
        if not near: continue
        if any((x-t[0])**2+(z-t[1])**2<16 for t in rocks): continue
        if any(math.hypot(x-c[0],z-c[1])<4 for c in RUNES) or math.hypot(x-BOSS[0],z-BOSS[1])<7 : continue
        if any(math.hypot(x-b['x'],z-b['z'])<4.5 for b in BUILD): continue
        if path_d(x,z)<2.2: continue
        rocks.append((round(x,2),round(z,2),rnd.randrange(2),round(rnd.uniform(.6,1.25),2),round(rnd.uniform(0,6.28),2),0))
    rocks+=[(-a,-b,k,s,r,1) for a,b,k,s,r,_ in rocks]
    N=120
    g=np.zeros((N,N),np.uint8)
    cx=np.arange(N)-59.5
    X,Z=np.meshgrid(cx,cx)
    g[np.maximum(np.abs(X),np.abs(Z))>57]=1
    for t in trees: g[np.hypot(X-t[0],Z-t[1])<1.25]=1
    for t in rocks: g[np.hypot(X-t[0],Z-t[1])<1.0*t[3]]=1
    rad=dict(tower1=1.5,tower2=1.5,tower3=1.5,rax=2.4,core=3.4,fountain=0)
    for b in BUILD: g[np.hypot(X-b['x'],Z-b['z'])<rad[b['kind']]]=1
    hx=np.linspace(-60,60,121); HX,HZ=np.meshgrid(hx,hx)
    H=height(HX,HZ)
    return dict(lanes=LANES,buildings=BUILD,camps=CAMPS,boss=BOSS,runes=RUNES,paths=PATHS,
        trees=trees,rocks=rocks,blocked=[''.join(map(str,r)) for r in g.tolist()],
        height=[round(float(v),3) for v in H.ravel()])
if __name__=='__main__':
    import os
    d=build(); here=os.path.dirname(os.path.abspath(__file__))
    json.dump(d,open(os.path.join(here,'..','map.json'),'w'),separators=(',',':'))
    print('trees',len(d['trees']),'rocks',len(d['rocks']))
    from scipy.ndimage import label
    g=np.array([[int(c) for c in r] for r in d['blocked']])
    l,n=label(g==0); print('open regions',n,[int((l==i+1).sum()) for i in range(n)][:8])
    for r in g[::3]: print(''.join('#' if v else '.' for v in r[::2]))
