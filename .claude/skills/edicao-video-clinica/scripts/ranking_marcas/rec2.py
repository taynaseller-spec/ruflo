# foto de fundo branco para usar no cartao branco: so corta rente ao produto
import cv2,numpy as np,sys
for a in sys.argv[1:]:
    k,i,x1=a.split(':');m=cv2.imread('dl/'+i,-1)
    if m.shape[2]==4:q=m[...,3:]/255.;m=np.uint8(m[...,:3]*q+255*(1-q))
    m=m[:,:int(float(x1)*m.shape[1])].astype(np.float32);m=np.clip(m*255/250,0,255);d=m.min(2)<236;d=cv2.morphologyEx(np.uint8(d),cv2.MORPH_OPEN,np.ones((3,3)));ys,xs=np.nonzero(d);m=m[max(0,ys.min()-1):ys.max()+2,max(0,xs.min()-1):xs.max()+2];print(k,m.shape)
    k2=min(1,560/m.shape[0]);m=cv2.resize(m,None,fx=k2,fy=k2,interpolation=3);cv2.imwrite(f'ic/{k}.png',np.dstack([m.clip(0,255),np.full(m.shape[:2],255)]).astype(np.uint8))
