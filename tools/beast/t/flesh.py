"""light: the raw points hung on the bones of the table by plain distance, to look at poses before anything is calculated. bash $K py flesh NAME out.jpg [clips ...] ; cols=8 px=300. In the blows a blue post stands where the hero stands, as high as his eyes: does the blow get there?"""
import sys, os, pickle, time, numpy as np, cv2
H=os.getcwd().replace('\\','/'); WT_=os.environ['W']; HERE=os.path.dirname(os.path.abspath(__file__))          # your folder, the game, this folder (kit.sh says the second)
os.makedirs(H+'/art/tmp/flesh/out',exist_ok=True)
os.environ['WARTABLE_ART']=H+'/art/tmp/flesh'; os.environ['WARTABLE_TMP']=H+'/art/tmp/flesh/tmp'; sys.path.insert(0,HERE); sys.path.insert(0,WT_+'/tools/art')
a=sys.argv[1:]; O=dict(x.split('=') for x in a if '=' in x); a=[x for x in a if '=' not in x]; name,out,clips=a[0],a[1],a[2:]; sys.argv=['x']; t0=time.time()
import live as L, rawpts as RP
f=f'{H}/art/tmp/flesh/out/{name}.pkl'; pk=f'{H}/art/tmp/flesh/{name}_flesh.npz'
if not os.path.exists(pk) or O.get('new'):
    P,N,C=RP.load(name,L.T[name],cv2.IMREAD_REDUCED_COLOR_4); r=np.random.default_rng(1); k=np.unique(np.round(P/float(O.get('grain',.013))).astype(np.int64)@np.array([1,4001,4001*4001]),return_index=True)[1]; P,N,C=P[k],N[k],C[k]; R=L.Rig(name); D=np.full((len(P),R.n),9.,np.float32)
    for i in range(R.n):
        for a_,z_ in R.lines[i]: d=z_-a_; t=np.clip(((P-a_)@d)/(d@d+1e-9),0,1)[:,None]; D[:,i]=np.minimum(D[:,i],np.linalg.norm(P-(a_+t*d),axis=1)/R.wide[i])
    l=D.argmin(1); c=L.T[name]
    if 'own' in c: l=np.asarray(c['own'](L.Q(p=P,l=l.copy(),R=R,i={b:i for i,b in enumerate(R.names)})))
    m=D.min(1,keepdims=True); W=np.exp(-(D-m)/.16); 
    if 'own' in c: cap=l==R.names.index('cap') if 'cap' in R.names else np.zeros(len(P),bool); W[:,17]=0; W[cap]=0; W[cap,17]=1
    o=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,o,1); w/=w.sum(1,keepdims=True); np.savez(pk,P=P,N=N,C=C,o=o,w=w); print(len(P),'points')
z=np.load(pk); R=L.Rig(name); I=np.arange(3); rec=dict(name=name,names=R.names,par=R.par,J=R.J.astype(np.float32),V=z['P'],N=z['N'],bi=z['o'].astype(np.uint8),bw=z['w'],lods=[I,I,I]); os.makedirs(H+'/art/tmp/flesh/out',exist_ok=True); pickle.dump(rec,open(f,'wb'))
import runpy, io, contextlib, two_legs; two_legs.Beast.quiet=True
with contextlib.redirect_stdout(io.StringIO()): b=runpy.run_path(next(f for f in (f'{H}/moves/{name}.py',f'{WT_}/tools/art/moves/{name}.py') if os.path.exists(f)))['b']
C=(z['C']/255.).astype(np.float32); hi=float(rec['V'].max(0)[1]); cols=int(O.get('cols',8)); PX=int(O.get('px',300)); at_=[float(x) for x in O['at'].split(',')] if 'at' in O else None; ims,names=[],[]
def splat(P,N,yaw,pitch,W=PX,H_=int(PX*1.1),wide=hi*1.30,mid=.10*hi,post=None):
    a,e=np.radians(yaw),np.radians(pitch); f=np.array([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)]); r=np.array([np.cos(a),0,-np.sin(a)]); u=np.cross(f,r); Q=P-[0,hi*.47,mid]; x,y,zz=Q@r,Q@u,Q@f; n=N@np.stack([r,u,f],1); k=np.nonzero(n[:,2]>-.05)[0]; k=k[np.argsort(zz[k])]; g=W/wide; X=(x[k]*g+W/2).astype(int); Y=(H_/2-y[k]*g).astype(int); lam=np.clip(n[k,0]*-.45+n[k,1]*.6+n[k,2]*.66,0,1)*.85+.35; col=np.clip(C[k]**.8*lam[:,None],0,1); pic=np.full((H_,W,3),.42,np.float32); gy=int(H_/2+hi*.47*g*np.cos(e)); pic[np.clip(gy,0,H_-1)]=.2
    if post: a_,b_=((int(((o-[0,hi*.47,mid])@r)*g+W/2),int(H_/2-((o-[0,hi*.47,mid])@u)*g)) for o in (np.array([0,0,post]),np.array([0,1.67,post]))); cv2.line(pic,a_,b_,(.20,.42,.62),max(2,int(.05*g)))
    G=max(1,int(np.ceil(g*.0165)))
    for dx in range(G):
        for dy in range(G): pic[np.clip(Y+dy,0,H_-1),np.clip(X+dx,0,W-1)]=col
    return (pic*255).astype(np.uint8).copy()
for k in clips or list(b.clips):
    (Lq,h),loop,hit,speed=b.clips[k]; m=len(Lq)-1; at=np.unique(np.round(np.linspace(0,m*(1-1/cols if loop else 1),cols)).astype(int)) if at_ is None else np.array([min(m,round(t*30)) for t in at_])
    if hit and at_ is None: at[np.argmin(abs(at-hit*30))]=round(hit*30)
    if 'atk' in k and at_ is None: at=np.unique([min(m,round(t*30)) for t in np.interp(np.linspace(0,7,cols),range(8),(0,.14,.27,.37,.44,.56,.76,1.1))])
    z=h[:,2]; post=(1.79 if hi<2.3 else 2.34) if 'atk' in k else None; lo,up=min(z.min(),0)-(.45*hi if 'death' in k else 0),max(z.max(),0,post+.35-.65*hi if post else 0); view=dict(wide=hi*1.30+up-lo,mid=.10*hi+(lo+up)/2,post=post)
    for yaw,pitch in ((35,8),(90,2)) if 'yaw' not in O else ((float(O['yaw']),6),):
        for i in range(cols):
            q=at[min(i,len(at)-1)]; P,N=b.skin(Lq[q],h[q]); p=splat(P,N,yaw,pitch,**view)
            if hit and q==round(hit*30): cv2.rectangle(p,(1,1),(p.shape[1]-2,p.shape[0]-2),(230,60,50),2)
            ims.append(p); names.append(f'{k} {q/30:.2f} s')
L.sheet(ims,names,cols,out); print(round(time.time()-t0,1),'s')
