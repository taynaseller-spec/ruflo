import cv2,numpy as np,glob
d=cv2.CascadeClassifier(glob.glob('/usr/local/lib/python3*/site-packages/cv2/data/haarcascade_frontalface_default.xml')[0]);c=cv2.VideoCapture('in.mp4');c.set(1,1218);X=[]
for i in range(1218,2115):
    ok,m=c.read()
    if (i-1218)%4==0:
        r=d.detectMultiScale(cv2.cvtColor(m,6)[540:860],1.1,6,minSize=(90,90),maxSize=(150,150))
        if len(r):x,y,w,h=max(r,key=lambda r:r[2]);X.append((i,x+w/2,540+y+h/2))
X=np.array(X);S=[1216,1482,1733,1834,1885,1950,2115];o=[]
for a,b in zip(S,S[1:]):
    q=X[(X[:,0]>=a)&(X[:,0]<b)];t=np.arange(a,b)
    r=[]
    for k in(1,2):
        v=np.interp(t,q[:,0],q[:,k]);v=np.pad(v,60,'edge');g=np.exp(-.5*(np.arange(-60,61)/22)**2);r.append(np.convolve(v,g/g.sum(),'valid'))
    o.append(np.stack(r,1))
o=np.concatenate(o);np.save('face.npy',o);print(len(X),o.shape,o.min(0),o.max(0))
