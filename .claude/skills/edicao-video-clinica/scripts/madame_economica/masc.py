import cv2,numpy as np
Y0,Y1=800,1200
c=cv2.VideoCapture('src/v.mp4');F=[]
while 1:
    k,f=c.read()
    if not k:break
    F.append(f)
F=np.array(F);np.save('F/v.npy',F);M=[]
for f in F:
    g=f[Y0:Y1];hi=g.max(2);lo=g.min(2);dk=np.uint8(hi<70);wh=np.uint8(lo>225);K=np.ones((9,9),np.uint8)
    q=cv2.dilate(wh,K)&cv2.dilate(dk,K);z=np.zeros_like(q);z[148:242,70:650]=q[148:242,70:650];z=cv2.morphologyEx(z,cv2.MORPH_CLOSE,np.ones((9,15),np.uint8))
    n,l,s,_=cv2.connectedComponentsWithStats(z);m=np.zeros_like(z)
    for j in range(1,n):
        if s[j][4]>200 and s[j][3]>=18:m[l==j]=1
    M.append(m)
M=np.array(M);S=np.add.accumulate(np.pad(M.astype(np.int32),((1,0),(0,0),(0,0))));N=len(M);o=[]
for i in range(N):      # letra e fixa: so vale o que aparece tambem nos quadros vizinhos
    a,b=max(0,i-4),min(N,i+5);m=np.uint8((S[b]-S[a])>=4)
    m|=M[i]&cv2.dilate(m,np.ones((15,15),np.uint8));o.append(cv2.dilate(m,cv2.getStructuringElement(2,(11,11))))
o=np.array(o);np.save('F/m.npy',o);print(N,[int(x.sum()) for x in o[::40]])
cv2.imwrite('mk.png',np.vstack([np.hstack([np.uint8(F[i][Y0:Y1]*.5+np.dstack([o[i]*0,o[i]*0,o[i]*127])) for i in r]) for r in ((14,30,100),(165,230,250),(316,325,420),(450,528,560),(600,660,700))]))
