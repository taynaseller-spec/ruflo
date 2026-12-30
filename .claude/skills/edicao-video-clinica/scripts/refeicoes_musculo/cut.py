import cv2,numpy as np,onnxruntime as ort,sys
f,N=sys.argv[1],sys.argv[2].split(',');op=ort.SessionOptions();op.intra_op_num_threads=4
E=ort.InferenceSession('../v3/img/isnet.onnx',op);n=E.get_inputs()[0].name
m=cv2.imread(f);W=m.shape[1];m=m[:W//2];m=m[:,:];H=m.shape[0];print(m.shape);o=[]
for k,nm in enumerate(N):
    if nm=='-':continue
    c,r=k%4,k//4;q=m[r*H//2:(r+1)*H//2,c*W//4:(c+1)*W//4];h,w=q.shape[:2];bg=np.median(np.r_[q[:12].reshape(-1,3),q[-12:].reshape(-1,3)],0)
    p=cv2.copyMakeBorder(q,40,40,40,40,cv2.BORDER_REPLICATE);t=cv2.resize(cv2.cvtColor(p,4),(1024,1024)).astype(np.float32)/255-.5;a=E.run(None,{n:t.transpose(2,0,1)[None]})[0][0,0];a=(a-a.min())/(a.max()-a.min());a=np.clip((cv2.resize(a,(p.shape[1],p.shape[0]))[40:-40,40:-40]-.15)/.7,0,1)
    A=a[...,None];g=np.clip((q-bg*(1-A))/np.maximum(A,.05),0,255);ys,xs=np.where(a>.15);b=np.dstack([g,a*255]).astype(np.uint8)[ys.min():ys.max()+1,xs.min():xs.max()+1];cv2.imwrite(f'ic/{nm}.png',b)
    s=300/max(b.shape[:2]);v=cv2.resize(b,None,fx=s,fy=s,interpolation=3).astype(np.float32);z=np.full((310,310,3),(110,70,40),np.float32);k_=v[...,3:]/255;z[5:5+v.shape[0],5:5+v.shape[1]]=v[...,:3]*k_+z[5:5+v.shape[0],5:5+v.shape[1]]*(1-k_);o.append(z)
cv2.imwrite('ic.jpg',np.vstack([np.hstack(o[:4]),np.hstack((o[4:]+[o[0]*0]*4)[:4])]))
