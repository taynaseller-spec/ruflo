import cv2,numpy as np
if 0:b=cv2.imread('ic/omelete.png',-1);h,w=b.shape[:2];k=380/max(h,w);O=(195-5)/k,(211.5-5)/k,186.5/k,167.5/k
if 0:yy,xx=np.mgrid[:h,:w];d=(np.hypot((xx-O[0])/O[2],(yy-O[1])/O[3])-1)*O[3];b[...,3]=np.clip(-d-1,0,1)*255;ys,xs=np.where(b[...,3]>0);cv2.imwrite('ic/omelete.png',b[ys.min():ys.max()+1,xs.min():xs.max()+1])
m=cv2.imread('ia/b.png')[0:720,2160:2880];s=cv2.imread('ic/suco.png',-1)
import onnxruntime as ort
E=ort.InferenceSession('../v3/img/isnet.onnx');n=E.get_inputs()[0].name;t=cv2.resize(cv2.cvtColor(m,4),(1024,1024)).astype(np.float32)/255-.5;a=E.run(None,{n:t.transpose(2,0,1)[None]})[0][0,0];a=(a-a.min())/(a.max()-a.min());a=np.clip((cv2.resize(a,(720,720))-.15)/.7,0,1)
g=cv2.cvtColor(m,6);u=(g<98).astype(np.uint8);u[:,:300]=0;u=cv2.morphologyEx(u,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(13,13)));q,l,st,_=cv2.connectedComponentsWithStats(u);u=np.isin(l,[i for i in range(1,q) if st[i,4]>1500]).astype(np.float32);u=cv2.GaussianBlur(cv2.erode(u,np.ones((3,3))),(0,0),1.2)
a=np.maximum(a*(np.arange(720)[None]<430),0);a=np.maximum(a,u);ys,xs=np.where(a>.2);b=np.dstack([m,a*255]).astype(np.uint8)[ys.min():ys.max()+1,xs.min():xs.max()+1];cv2.imwrite('ic/suco.png',b)
O=[]
for n in['omelete','suco']:
    b=cv2.imread(f'ic/{n}.png',-1);k=580/max(b.shape[:2]);v=cv2.resize(b,None,fx=k,fy=k,interpolation=3).astype(np.float32);z=np.full((600,600,3),(200,205,210),np.float32);h,w=v.shape[:2];A=v[...,3:]/255;z[5:5+h,5:5+w]=v[...,:3]*A+z[5:5+h,5:5+w]*(1-A);O.append(z)
cv2.imwrite('ic.jpg',np.hstack(O))
