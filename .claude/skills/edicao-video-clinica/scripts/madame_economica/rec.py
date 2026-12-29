import cv2,numpy as np,onnxruntime as ort,sys
o=ort.SessionOptions();o.intra_op_num_threads=4
E=ort.InferenceSession('../v3/img/isnet.onnx',o);n=E.get_inputs()[0].name;T=[]
J=dict(isdin=('dl/isdin7',(.53,.33,1,1)),episol=('dl/episol8',0),anth=('dl/anth9',0),cerave=('dl/cerave9',0),vichy=('dl/vichy4',0),ollie=('dl/ollie2',(.462,0,1,1)))
J={};sys.argv+=['lip:dlb/14:0,0,.505,1','cer:dlb/16:','vic:dl/3:','cre:dl/27:','ski:dl/31:','pri:dl/62:0,0,.485,1','cic:dlb/40:','der:dl/85:']
for a in sys.argv[1:]:
    k,f,c=a.split(':');J={**J,k:(f,tuple(map(float,c.split(','))) if c else 0)}
if sys.argv[1:]:J={a.split(':')[0]:J[a.split(':')[0]] for a in sys.argv[1:]}
for k,(f,c) in J.items():
    m=cv2.imread(f,-1)
    if m.shape[2]==4:a=m[...,3:]/255.;m=np.uint8(m[...,:3]*a+255*(1-a))
    if c:h,w=m.shape[:2];m=m[int(c[1]*h):int(c[3]*h),int(c[0]*w):int(c[2]*w)]
    bg=np.median(m[:12].reshape(-1,3),0).tolist();m=cv2.copyMakeBorder(m,60,60,60,60,0,value=bg);h,w=m.shape[:2];s=max(h,w);q=np.full((s,s,3),bg,np.uint8);u,v=(s-h)//2,(s-w)//2;q[u:u+h,v:v+w]=m
    x=(cv2.resize(q,(1024,1024),interpolation=3)[:,:,::-1]/255.-.5).astype(np.float32).transpose(2,0,1)[None];p=E.run(None,{n:x})[0][0,0];p=(p-p.min())/(p.max()-p.min());p=np.clip((cv2.resize(p,(s,s),interpolation=2)[u:u+h,v:v+w]-.3)/.5,0,1)
    d=np.uint8(p>.3);_,l,st,_=cv2.connectedComponentsWithStats(d);j=1+st[1:,4].argmax();p=p*cv2.dilate(np.uint8(l==j),np.ones((5,5)))
    cc,_=cv2.findContours(np.uint8(p>.5),0,1);f=np.zeros(p.shape,np.uint8);cv2.drawContours(f,cc,-1,1,-1);p=np.maximum(p,cv2.erode(f,np.ones((5,5))))
    r=np.dstack([m,np.uint8(p*255)]);ys,xs=np.nonzero(p>.35);r=r[ys.min():ys.max()+1,xs.min():xs.max()+1];cv2.imwrite(f'ic/{k}.png',r)
    g=min(560/r.shape[0],300/r.shape[1]);r=cv2.resize(r,None,fx=g,fy=g,interpolation=3);Q=np.full((580,320,3),(90,120,110),np.uint8);a=r[...,3:]/255.;Q[10:10+r.shape[0],10:10+r.shape[1]]=np.uint8(r[...,:3]*a+Q[10:10+r.shape[0],10:10+r.shape[1]]*(1-a));T.append(Q);print(k,r.shape)
cv2.imwrite('ic.jpg',np.hstack(T))
