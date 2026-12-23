"""Tiny glTF/GLB reader (data only, no code from the files is ever run)."""
import json,struct,os,base64,numpy as np
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
class G:
    def __init__(s,p):
        b=open(p,'rb').read(); s.dir=os.path.dirname(p); s.bin=None
        if b[:4]==b'glTF':
            o=12
            while o<len(b):
                n,t=struct.unpack('<II',b[o:o+8]); d=b[o+8:o+8+n]; o+=8+n
                if t==0x4E4F534A: s.j=json.loads(d)
                else: s.bin=d
        else: s.j=json.loads(b)
        s.bufs=[]
        for f in s.j.get('buffers',[]):
            u=f.get('uri')
            if u is None: s.bufs.append(s.bin)
            elif u.startswith('data:'): s.bufs.append(base64.b64decode(u.split(',',1)[1]))
            else:
                q=os.path.normpath(os.path.join(s.dir,u.replace('%20',' '))); assert q.startswith(os.path.normpath(s.dir)); s.bufs.append(open(q,'rb').read())
    def acc(s,i):
        a=s.j['accessors'][i]; v=s.j['bufferViews'][a['bufferView']]; T=CT[a['componentType']]; n=NC[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride',0); B=s.bufs[v['buffer']]; w=np.dtype(T).itemsize*n
        if st and st!=w: x=np.stack([np.frombuffer(B,T,n,o+st*k) for k in range(a['count'])])
        else: x=np.frombuffer(B,T,a['count']*n,o).reshape(-1,n)
        x=x.astype(np.float32) if a.get('normalized') or T==np.float32 else x.astype(np.int64)
        if a.get('normalized'): x=x/{np.int8:127,np.uint8:255,np.int16:32767,np.uint16:65535}[T]
        return x
