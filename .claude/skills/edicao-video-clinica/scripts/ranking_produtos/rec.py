import cv2,numpy as np,onnxruntime as ort
o=ort.SessionOptions();o.intra_op_num_threads=2
E=ort.InferenceSession('../v3/img/isnet.onnx',o);n=E.get_inputs()[0].name;T=[]
for k,f in dict(super='u_super',nutri='nutri',turbo='turbo',mu='mu',dux='dux',integral='integral',bold='bold',wpink='u_wpink',soldiers='u_soldiers',growth='u_growth').items():
    m=cv2.imread('busca/'+f,-1)
    if m.shape[2]==4 and (m[...,3]<10).mean()>.05: o_=m
    else:
        if m.shape[2]==4:
            a=m[...,3:]/255.;m=np.uint8(m[...,:3]*a+255*(1-a))
        if 0: # mesmo pote do wp1 (que tem alfa): metade esquerda espelhada tira o selo
            m=m[:int(1080*.925)]
        m=cv2.copyMakeBorder(m,60,60,60,60,cv2.BORDER_CONSTANT,value=(255,255,255));h,w=m.shape[:2];s=max(h,w);q=np.full((s,s,3),m[3,3],np.uint8);u,v=(s-h)//2,(s-w)//2;q[u:u+h,v:v+w]=m
        x=(cv2.resize(q,(1024,1024),interpolation=3)[:,:,::-1]/255.-.5).astype(np.float32).transpose(2,0,1)[None];p=E.run(None,{n:x})[0][0,0];p=(p-p.min())/(p.max()-p.min());p=np.clip((cv2.resize(p,(s,s),interpolation=2)[u:u+h,v:v+w]-.3)/.5,0,1)
        d=np.uint8(p>.3);c,l,st,_=cv2.connectedComponentsWithStats(d);j=1+st[1:,4].argmax();p=p*cv2.dilate(np.uint8(l==j),np.ones((5,5)))
        cc,_=cv2.findContours(np.uint8(p>.5),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);f=np.zeros(p.shape,np.uint8);cv2.drawContours(f,cc,-1,1,-1);p=np.maximum(p,cv2.erode(f,np.ones((7,7))))   # sem furo por dentro
        o_=np.dstack([m,np.uint8(p*255)])
    ys,xs=np.nonzero(o_[...,3]>90);o_=o_[ys.min():ys.max()+1,xs.min():xs.max()+1];cv2.imwrite(f'ic/{k}.png',o_)
    g=min(480/o_.shape[0],400/o_.shape[1]);r=cv2.resize(o_,None,fx=g,fy=g,interpolation=3);Q=np.full((500,420,3),(90,120,110),np.uint8);a=r[...,3:]/255.;Q[10:10+r.shape[0],10:10+r.shape[1]]=r[...,:3]*a+Q[10:10+r.shape[0],10:10+r.shape[1]]*(1-a);T.append(Q)
cv2.imwrite('ic.jpg',np.vstack([np.hstack(T[:5]),np.hstack(T[5:])]))
