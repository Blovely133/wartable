"""light: a close look at the raw points with a net of 5 or 10 cm, from three sides. bash $K py near NAME out.jpg x y z half [net]"""
import sys, os
H=os.getcwd().replace('\\','/'); WT_=os.environ['W']; HERE=os.path.dirname(os.path.abspath(__file__))          # your folder, the game, this folder (kit.sh says the second)
os.makedirs(H+'/art/tmp/flesh/out',exist_ok=True)
sys.path.insert(0,HERE); sys.path.insert(0,WT_+'/tools/art'); os.environ['WARTABLE_ART']=H+'/art/tmp/flesh'; os.environ['WARTABLE_TMP']=H+'/art/tmp/flesh/tmp'; A=sys.argv[1:]; sys.argv=['x']
import numpy as np, cv2, live as L, rawpts as R
n=A[0]; at=tuple(map(float,A[2:5])); half=float(A[5]); net=float(A[6]) if len(A)>6 else .1; P,N,C=R.load(n,L.T[n]); m=(abs(P-np.array(at))<half*1.6).all(1); P,N,C=P[m],N[m],C[m]; print(m.sum(),'points')
a=[R.close(P,N,C,at,half,None,760,y,e,net) for y,e in ((0,0),(90,0),(0,89.9))]; cv2.imwrite(A[1],np.hstack(a)[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,92])
