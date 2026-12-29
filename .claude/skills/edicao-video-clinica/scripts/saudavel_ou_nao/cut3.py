import cv2,numpy as np,onnxruntime as ort
E=ort.InferenceSession('../v3/img/isnet.onnx');n=E.get_inputs()[0].name
m=cv2.imread('ia/p.png')[842:2030];h,w=m.shape[:2];bg=np.median(m[:40].reshape(-1,3),0);print(m.shape,bg)
P=120;q=cv2.copyMakeBorder(m,P,0,P,P,0,value=bg.tolist());H,W=q.shape[:2]
t=cv2.resize(cv2.cvtColor(q,4),(1024,1024)).astype(np.float32)/255-.5;a=E.run(None,{n:t.transpose(2,0,1)[None]})[0][0,0];a=(a-a.min())/(a.max()-a.min());a=np.clip((cv2.resize(a,(W,H))[P:,P:-P]-.15)/.7,0,1)
A=a[...,None];f=np.clip((m-bg*(1-A))/np.maximum(A,.05),0,255);ys,xs=np.where(a>.1);b=np.dstack([f,a*255]).astype(np.uint8)[ys.min():ys.max()+1,xs.min():xs.max()+1];cv2.imwrite('ic/turma.png',b);print(b.shape)
v=cv2.resize(b,None,fx=.5,fy=.5,interpolation=3).astype(np.float32);k=v[...,3:]/255;cv2.imwrite('ic.jpg',v[...,:3]*k+np.array((110,70,40))*(1-k))
