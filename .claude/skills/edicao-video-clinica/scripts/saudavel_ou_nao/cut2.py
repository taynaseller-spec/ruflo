import cv2,numpy as np,onnxruntime as ort
o=ort.SessionOptions();o.intra_op_num_threads=4;E=ort.InferenceSession('../v3/img/isnet.onnx',o);n=E.get_inputs()[0].name
G=cv2.imread('ia/g.png')[:1440]
def al(m):
    h,w=m.shape[:2];S=max(h,w)+80;q=np.full((S,S,3),255,np.uint8);oy,ox=(S-h)//2,(S-w)//2;q[oy:oy+h,ox:ox+w]=m
    t=cv2.resize(cv2.cvtColor(q,4),(1024,1024)).astype(np.float32)/255-.5;a=E.run(None,{n:t.transpose(2,0,1)[None]})[0][0,0];a=(a-a.min())/(a.max()-a.min());return np.clip((cv2.resize(a,(S,S))[oy:oy+h,ox:ox+w]-.1)/.8,0,1)
def sv(nm,m,a):
    A=a[...,None];f=np.clip((m-255.*(1-A))/np.maximum(A,.05),0,255);ys,xs=np.where(a>.1);b=np.dstack([f,a*255]).astype(np.uint8)[ys.min():ys.max()+1,xs.min():xs.max()+1];cv2.imwrite(f'ic/{nm}.png',b);return b
R=[]
m=G[0:688,0:760];a=al(m);k=np.zeros(a.shape,np.uint8);cv2.ellipse(k,(354,446),(320,173),0,0,360,255,-1,cv2.LINE_AA);k=k/255.;R.append(sv('bolo',m,np.maximum(a,k)))
m=G[660:1440,2040:2880];a=al(m);k=np.zeros(a.shape,np.uint8);cv2.fillPoly(k,[np.array([[628,150],[632,135],[660,116],[775,116],[802,138],[804,156],[797,172],[776,374],[762,384],[655,376],[640,250],[633,176]])],255,cv2.LINE_AA)
t=(m.min(2)<248).astype(np.uint8)*(k>0);t=cv2.morphologyEx(t,3,np.ones((9,9)));cc,_=cv2.findContours(t,0,1);k[:]=0;cv2.drawContours(k,[max(cc,key=cv2.contourArea)],-1,255,-1);k=cv2.GaussianBlur(cv2.erode(k,np.ones((3,3))),(0,0),1.2)
s=np.zeros(a.shape,np.uint8);s[25:130,690:760]=np.uint8(np.clip((250-m[25:130,690:760].min(2).astype(float))/40,0,1)*255);k=np.maximum(k,s)/255.;k[:, :600]=0
R.append(sv('combo',m,np.maximum(a,k)))
for nm,i in(('ouro',13),('sonho',17),('baton',9)):
    m=cv2.imread(f'pd/{i}');R.append(sv(nm,m,al(m)))
def load(p):return cv2.imread(f'ic/{p}.png',-1)
# bombons agrupados como na referencia
C=np.zeros((900,1000,4),np.float32)
def put(im,W,cx,cy,rot):
    h=int(im.shape[0]*W/im.shape[1]);r=cv2.resize(im,(W,h),interpolation=3).astype(np.float32);P=200;r=cv2.copyMakeBorder(r,P,P,P,P,0);r[...,:3]*=r[...,3:]/255
    M=cv2.getRotationMatrix2D((r.shape[1]/2,r.shape[0]/2),rot,1);r=cv2.warpAffine(r,M,(r.shape[1],r.shape[0]));x,y=cx-r.shape[1]//2,cy-r.shape[0]//2
    B=np.zeros_like(C);x0,y0=max(x,0),max(y,0);x1,y1=min(x+r.shape[1],1000),min(y+r.shape[0],900);B[y0:y1,x0:x1]=r[y0-y:y1-y,x0-x:x1-x];C[:]=B+C*(1-B[...,3:]/255)
put(load('ouro'),520,290,270,12);put(load('sonho'),520,690,330,-6);put(load('baton'),700,480,585,3)
A=C[...,3:];C[...,:3]=np.where(A>0,C[...,:3]*255/np.maximum(A,1),0);ys,xs=np.where(A[...,0]>25);b=np.uint8(C.clip(0,255))[ys.min():ys.max()+1,xs.min():xs.max()+1];cv2.imwrite('ic/bombons.png',b);R.append(b)
o=[]
for b in R:
    z=min(480/b.shape[0],480/b.shape[1]);v=cv2.resize(b,None,fx=z,fy=z,interpolation=3).astype(np.float32);p=np.full((490,490,3),(110,70,40),np.float32);a=v[...,3:]/255;p[:v.shape[0],:v.shape[1]]=v[...,:3]*a+p[:v.shape[0],:v.shape[1]]*(1-a);o.append(p)
cv2.imwrite('ic.jpg',np.hstack(o))
