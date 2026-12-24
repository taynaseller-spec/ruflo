import cv2,numpy as np
c=cv2.VideoCapture('dl/s.mp4');V=[]
while 1:
    ok,m=c.read()
    if not ok:break
    V.append(m)
REF=164;P0=np.float32([[218.1,646],[546.9,646.6],[551.3,1033.5],[206.3,1032.9]])
g=[cv2.cvtColor(v,6) for v in V[94:233]];r=g[REF-94]
M=np.zeros(r.shape,np.uint8);M[588:1090,140:616]=255;cv2.fillPoly(M,[np.int32(P0+[[0,4],[0,4],[0,-4],[0,-4]])],0)
p=cv2.goodFeaturesToTrack(r,600,.01,5,mask=M);H=[]
for f in g:
    n,s,_=cv2.calcOpticalFlowPyrLK(r,f,p,None,winSize=(25,25),maxLevel=4);b,s2,_=cv2.calcOpticalFlowPyrLK(f,r,n,None,winSize=(25,25),maxLevel=4)
    k=(s[:,0]==1)&(np.abs(b-p).max((1,2))<.6);A,inl=cv2.estimateAffine2D(p[k],n[k],ransacReprojThreshold=.8);H.append((A,int(inl.sum()),len(k)))
Q=np.float32([cv2.transform(P0[None],A)[0] for A,_,_ in H]);print(min(h[1] for h in H),H[0][2],Q[0]-Q[70],Q[-1]-Q[70],'salto',np.abs(np.diff(Q,axis=0)).max())
S=Q.copy();w=np.exp(-.5*(np.arange(-8,9)/2.5)**2);w/=w.sum()
for a in range(4):
    for b in range(2):S[:,a,b]=np.convolve(np.pad(Q[:,a,b],8,'edge'),w,'valid')
np.save('q.npy',S);print(np.abs(S-Q).max())
o=[]
for i in(94,130,164,200,232):
    m=V[i].copy();cv2.polylines(m,[np.int32(S[i-94]*8)],True,(0,0,255),1,16,3);o.append(m[600:1080,170:590])
cv2.imwrite('q.png',np.hstack(o))
