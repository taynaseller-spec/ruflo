# mede a cabeca dela em cada take: topo do cabelo, boca e centro do rosto
import cv2,numpy as np
F=np.load('F/v.npy',mmap_mode='r');CT=[0,152,230,316,387,445,528,593,739]
c=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml');S=[];A=[];L=[]
for n,(a,b) in enumerate(zip(CT,CT[1:])):
    R=[]
    for i in range(a+1,b-1,3):
        f=np.array(F[i]);g=cv2.cvtColor(f,6);r=[q for q in c.detectMultiScale(g,1.05,5,minSize=(150,150),maxSize=(260,260)) if 300<q[0]+q[2]/2<440 and 420<q[1]+q[3]/2<560]
        if not r:continue
        x,y,w,h=max(r,key=lambda q:q[2]);cx=x+w/2
        l=cv2.cvtColor(f,cv2.COLOR_BGR2LAB).astype(np.float32);p=l[y+int(.62*h):y+int(1.05*h),x+int(.25*w):x+int(.8*w)];q=p[...,1]-.25*p[...,0];m=q>np.percentile(q,90);ys,xs=np.nonzero(m);my=y+int(.62*h)+np.median(ys);mx=x+int(.25*w)+np.median(xs)
        k=int(mx);col=cv2.GaussianBlur(g,(0,0),2)[:,k-25:k+25].mean(1);t=next((j for j in range(int(y+.1*h),100,-1) if col[j]>120 and col[j-8]>120),0)
        R.append((i,t,my,mx,my-t))
    R=np.array(R);M=np.median(R[:,1:],0);print(n,a,b,len(R),'topo %.0f boca %.0f x %.0f altura %.0f'%tuple(M),'variacao',np.percentile(R[:,4],[15,85]).round(),'topo',np.percentile(R[:,1],[10,90]).round());S.append(M)
    u=(R[:,0]-a)/(b-a);cy=(R[:,1]+R[:,2])/2;P=[]
    for v in(cy,R[:,3]):
        w=np.ones(len(u))
        for _ in range(9):q=np.polyfit(u,v,1,w=w);w=1/np.sqrt(1+abs(v-np.polyval(q,u))/4)
        P+=[np.polyval(q,0),np.polyval(q,1)]
    L.append([M[3],*P]);print('   ',np.round(L[-1]))
    j=int(R[np.argmin(abs(R[:,1:]-M).sum(1)),0]);f=np.array(F[j]);
    for v in M[:2]:cv2.line(f,(150,int(v)),(560,int(v)),(0,255,0),2)
    cv2.line(f,(int(M[2]),250),(int(M[2]),700),(0,255,0),2);A.append(f[200:800,100:620])
cv2.imwrite('z.png',np.vstack([np.hstack(A[:4]),np.hstack(A[4:])]));np.save('cab.npy',L)
