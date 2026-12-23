import cv2,numpy as np,onnxruntime as ort
E=ort.InferenceSession('../v3/img/isnet.onnx');n=E.get_inputs()[0].name;T=[]
# marca, arquivo, recorte em fracao (x0,x1,y0,y1) para tirar a caixa do lado
L=[('boj1','1218638',.50,1,0,1),('boj2','1218651',.638,1,0,1),('boj3','1218636',.585,1,0,1),
('cos1','2806729',0,1,0,1),('cos2','2414043',0,1,0,1),('cos3','1570363',0,1,0,1),
('med1','1223490',0,1,0,1),('med2','1240995',0,1,0,1),('med3','1241000',0,1,0,1),
('anu1','1396993',0,1,0,1),('anu2','4112499',0,1,0,1),('anu3','4297928',0,1,0,1),
('rou1','2377789',0,1,0,1),('rou2','2250904',0,1,0,1),('rou3','2387362',0,1,0,1)]
for k,f,x0,x1,y0,y1 in L:
    m=cv2.imread(f'pf/{f}.i');h,w=m.shape[:2];m=m[int(y0*h):int(y1*h),int(x0*w):int(x1*w)]
    d=(255-m.min(2))>9;d=cv2.morphologyEx(d.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3)))
    if k[:3]=='boj': d[:,:2]=0
    c,l,st,_=cv2.connectedComponentsWithStats(cv2.dilate(d,np.ones((9,9))));j=1+st[1:,4].argmax();a,b,ww,hh=st[j][:4]
    m=m[max(b-4,0):b+hh+4,max(a-4,0):a+ww+4];h,w=m.shape[:2];s=max(h,w)+200;c0=np.array([255,255,255.]);q=np.full((s,s,3),255,np.uint8);u,v=(s-h)//2,(s-w)//2;q[u:u+h,v:v+w]=m
    x=(cv2.resize(q,(1024,1024),interpolation=3)[:,:,::-1]/255.-.5).astype(np.float32).transpose(2,0,1)[None];p=E.run(None,{n:x})[0][0,0];p=(p-p.min())/(p.max()-p.min());p=np.clip((cv2.resize(p,(s,s))[u:u+h,v:v+w]-.2)/.65,0,1)
    A=np.maximum(p,.25)[...,None];c=np.clip((m-(1-A)*c0)/A,0,255);o=np.dstack([np.uint8(c),np.uint8(p*255)]);ys,xs=np.nonzero(p>.4);o=o[ys.min():ys.max()+1,xs.min():xs.max()+1];cv2.imwrite(f'pr/{k}.png',o)
    g=min(480/o.shape[0],300/o.shape[1]);r=cv2.resize(o,None,fx=g,fy=g,interpolation=3);Q=np.full((500,320,3),(178,184,190),np.uint8);al=r[...,3:]/255.;Q[10:10+r.shape[0],10:10+r.shape[1]]=r[...,:3]*al+Q[10:10+r.shape[0],10:10+r.shape[1]]*(1-al);T.append(Q)
cv2.imwrite('pr.jpg',np.vstack([np.hstack(T[:8]),np.hstack(T[8:]+[T[0]*0+180])]))
