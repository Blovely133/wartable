"""light: the joints of the table over a raw body, points instead of rays. bash $K py sticks NAME out.jpg [px]"""
import sys, json, struct, time, numpy as np, cv2, os
t0=time.time(); H=os.getcwd().replace('\\','/'); WT_=os.environ['W']
sys.path.insert(0,WT_+'/tools/art'); os.environ['WARTABLE_ART']=H+'/art'; os.environ['WARTABLE_TMP']=H+'/art/tmp'; n,out=sys.argv[1:3]; px=int(sys.argv[3]) if len(sys.argv)>3 else 700; sys.argv=['x']
import live as L
c=L.T[n]; b=open(f"{os.environ['WARTABLE_GEN']}/{c['raw']}/body.glb",'rb').read(); l=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+l]); at=28+l; p=j['meshes'][0]['primitives'][0]['attributes']
def acc(i,k): a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; return np.frombuffer(b,np.float32,a['count']*k,at+v['byteOffset']).reshape(-1,k)
P,N,U=acc(p['POSITION'],3),acc(p['NORMAL'],3),acc(p['TEXCOORD_0'],2); v=j['bufferViews'][j['images'][0]['bufferView']]; im=cv2.imdecode(np.frombuffer(b,np.uint8,v['byteLength'],at+v['byteOffset']),cv2.IMREAD_REDUCED_COLOR_4)[...,::-1]; h,w=im.shape[:2]
C=im[np.clip((U[:,1]*h).astype(int),0,h-1),np.clip((U[:,0]*w).astype(int),0,w-1)].astype(np.float32)/255; s=c['high']/np.ptp(P[:,1]); P=((P-[0,P[:,1].min(),0])*s+[c.get('shift',(0,0))[0],0,c.get('shift',(0,0))[1]]).astype(np.float32)
R=L.Rig(n); ims=[]
for nm,vw in L.sides(P):
    _,_,(r,u,f)=L.view(vw,2,2); g=px/vw[4]; Q=P-np.array(vw[3]); x,y,z=Q@r,Q@u,Q@f; nn=N@np.stack([r,u,f],1); k=np.nonzero(nn[:,2]>-.1)[0]; k=k[np.argsort(z[k])]; X=(x*g+px/2).astype(int); Y=(px/2-y*g).astype(int); lam=np.clip(nn[:,0]*-.45+nn[:,1]*.6+nn[:,2]*.66,0,1)*.85+.35; col=np.clip(C**.8*lam[:,None],0,1); pic=np.full((px,px,3),.42,np.float32)
    for dx,dy in ((0,0),(1,0),(0,1),(1,1)): pic[np.clip(Y[k]+dy,0,px-1),np.clip(X[k]+dx,0,px-1)]=col[k]
    ims.append(L.stick(L.net((pic*255).astype(np.uint8),vw),vw,R))
L.sheet(ims,[a for a,_ in L.sides(P)],3,out)
