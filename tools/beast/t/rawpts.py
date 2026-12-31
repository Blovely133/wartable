import json, struct, numpy as np, cv2, sys, os
def load(n, c, red=cv2.IMREAD_REDUCED_COLOR_2):
    b=open(f"{os.environ['WARTABLE_GEN']}/{c['raw']}/body.glb",'rb').read(); l=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+l]); at=28+l; p=j['meshes'][0]['primitives'][0]['attributes']
    def acc(i,k): a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; return np.frombuffer(b,np.float32,a['count']*k,at+v['byteOffset']).reshape(-1,k)
    P,N,U=acc(p['POSITION'],3),acc(p['NORMAL'],3),acc(p['TEXCOORD_0'],2); v=j['bufferViews'][j['images'][0]['bufferView']]; im=cv2.imdecode(np.frombuffer(b,np.uint8,v['byteLength'],at+v['byteOffset']),red)[...,::-1]; h,w=im.shape[:2]
    C=im[np.clip((U[:,1]*h).astype(int),0,h-1),np.clip((U[:,0]*w).astype(int),0,w-1)]; s=c['high']/np.ptp(P[:,1]); P=((P-[0,P[:,1].min(),0])*s+[c.get('shift',(0,0))[0],0,c.get('shift',(0,0))[1]]).astype(np.float32); return P,N,C
def close(P,N,C,at,half,out,px=900,yaw=0,pitch=0,net=.1):
    a,e=np.radians(yaw),np.radians(pitch); f=np.array([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)]); r=np.cross([0,1,0],f); r/=np.linalg.norm(r); u=np.cross(f,r); Q=P-np.array(at); x,y,z=Q@r,Q@u,Q@f; n=N@np.stack([r,u,f],1); m=(abs(x)<half)&(abs(y)<half)&(n[:,2]>-.1); k=np.nonzero(m)[0]; k=k[np.argsort(z[k])]; g=px/(2*half); X=(x[k]*g+px/2).astype(int); Y=(px/2-y[k]*g).astype(int); lam=np.clip(n[k,0]*-.45+n[k,1]*.6+n[k,2]*.66,0,1)*.85+.35; col=np.clip((C[k]/255.)**.8*lam[:,None],0,1); pic=np.full((px,px,3),.42,np.float32); R=int(max(1,g*.0045))
    for dx in range(-R//2,R//2+1):
        for dy in range(-R//2,R//2+1): pic[np.clip(Y+dy,0,px-1),np.clip(X+dx,0,px-1)]=col
    pic=(pic*255).astype(np.uint8).copy(); ax,ay=(np.array(at)@r,np.array(at)@u)
    for q in np.arange(np.ceil((ax-half)/net)*net,ax+half,net): X_=int((q-ax)*g+px/2); cv2.line(pic,(X_,0),(X_,px),(255,200,90),1); cv2.putText(pic,f'{q:.2f}',(X_+2,px-6),0,.4,(255,255,255),1)
    for q in np.arange(np.ceil((ay-half)/net)*net,ay+half,net): Y_=int(px/2-(q-ay)*g); cv2.line(pic,(0,Y_),(px,Y_),(255,200,90),1); cv2.putText(pic,f'{q:.2f}',(2,Y_-2),0,.4,(255,255,255),1)
    if out: cv2.imwrite(out,pic[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,92])
    return pic
