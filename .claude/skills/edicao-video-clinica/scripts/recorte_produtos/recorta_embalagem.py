import cv2,numpy as np,onnxruntime as ort
E=ort.InferenceSession('../v3/img/isnet.onnx');n=E.get_inputs()[0].name;T=[]
for k,f,x0,x1,y0,y1 in(('cobre','i_cobre',440,800,290,1190),('vichy','i_vichy',535,970,560,1690),('ptiox','i_ptiox',365,625,135,822),('ag10','i_ag10',290,518,205,805),('isdin','i_isdin2',508,760,280,822),('cerave','i_cerave',240,930,315,985)):
    m=cv2.imread('pk/'+f)[y0:y1,x0:x1];h,w=m.shape[:2];s=max(h,w)+200;c0=m[:6,-6:].reshape(-1,3).mean(0);q=np.full((s,s,3),c0,np.uint8);a,b=(s-h)//2,(s-w)//2;q[a:a+h,b:b+w]=m
    x=(cv2.resize(q,(1024,1024),interpolation=3)[:,:,::-1]/255.-.5).astype(np.float32).transpose(2,0,1)[None];p=E.run(None,{n:x})[0][0,0];p=(p-p.min())/(p.max()-p.min());p=np.clip((cv2.resize(p,(s,s))[a:a+h,b:b+w]-.15)/.75,0,1)
    A=np.maximum(p,1e-3)[...,None];c=np.clip((m-(1-A)*c0)/A,0,255);o=np.dstack([np.uint8(c),np.uint8(p*255)]);ys,xs=np.nonzero(p>.4);o=o[ys.min():ys.max()+1,xs.min():xs.max()+1];cv2.imwrite(f'pr2/{k}.png',o);print(k,o.shape)
    f=420/o.shape[0];f=min(f,300/o.shape[1]);r=cv2.resize(o,None,fx=f,fy=f,interpolation=3);Q=np.full((440,320,3),(110,118,125),np.uint8);al=r[...,3:]/255.;Q[10:10+r.shape[0],10:10+r.shape[1]]=(r[...,:3]*al+Q[10:10+r.shape[0],10:10+r.shape[1]]*(1-al));T.append(Q)
cv2.imwrite('chk/pr2.png',np.hstack(T))
