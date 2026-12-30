# cartoes quadrados 600x600: fotos (folha 3x2) e produtos reais (fundo branco)
import cv2,numpy as np
m=cv2.imread('foto.png');k=m.shape[1]/424
for n,c,r in(('botox',0,0),('chapeu',1,0),('bio',2,0),('pescoco',0,1),('preench',1,1)):
    x,y=(8+c*140)*k,(7+r*139)*k;q=m[int(y):int(y+127*k),int(x):int(x+128*k)];cv2.imwrite(f'ic/{n}.png',cv2.resize(q,(600,600),interpolation=3))
def prod(n,q,alt=520,larg=500):
    if q.shape[2]==4:a=q[...,3:]/255.;q=(q[...,:3]*a+255*(1-a)).astype(np.uint8)
    g=q.min(2)<244;ys,xs=np.where(cv2.erode(g.astype(np.uint8),np.ones((3,3)))>0);q=q[ys.min():ys.max()+1,xs.min():xs.max()+1];s=min(alt/q.shape[0],larg/q.shape[1]);q=cv2.resize(q,None,fx=s,fy=s,interpolation=3 if s<1 else 2)
    z=np.full((600,600,3),255,np.uint8);h,w=q.shape[:2];y,x=(600-h)//2,(600-w)//2;z[y:y+h,x:x+w]=q;M=np.zeros((602,602),np.uint8);cv2.floodFill(z,M,(2,2),0,(3,)*3,(3,)*3,4|(255<<8)|cv2.FLOODFILL_MASK_ONLY|cv2.FLOODFILL_FIXED_RANGE);a=cv2.GaussianBlur(M[1:-1,1:-1],(0,0),1.2)[...,None]/255.;z=z*(1-a)+np.array([228,238,243])*a;cv2.imwrite(f'ic/{n}.png',z)
prod('isdin',cv2.imread('../w40/ic/isdin.png',-1));p=cv2.imread('pr/13');prod('retinol',p[:,:int(.49*p.shape[1])]);prod('cetaphil',cv2.imread('pr2/5'));prod('ptiox',cv2.imread('pr/46'))
cv2.imwrite('ic.jpg',np.hstack([cv2.resize(cv2.copyMakeBorder(cv2.imread(f'ic/{n}.png'),8,8,8,8,0,value=(90,60,30)),(280,280),interpolation=3) for n in'botox isdin retinol chapeu cetaphil bio ptiox pescoco preench'.split()]))
# pote facial: mascara ISNet + sombra original multiplicada no creme (sem rebarba)
import onnxruntime as ort
q=cv2.imread('pr2/5');S=ort.InferenceSession('../v3/img/isnet.onnx');i=S.get_inputs()[0];z=cv2.resize(q,(1024,1024))[...,::-1].astype(np.float32)/255-.5
a=S.run(None,{i.name:z.transpose(2,0,1)[None]})[0][0,0];a=(a-a.min())/(a.max()-a.min());a=cv2.resize(a,(q.shape[1],q.shape[0]))
ys,xs=np.where(a>.5);x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max();print(x0,x1,y0,y1);a=np.clip((a-.3)/.5,0,1)[...,None]
C=np.array([228,238,243]);r=q*a+(q*C/255.)*(1-a);s=480/(x1-x0);M=np.float32([[s,0,300-s*(x0+x1)/2],[0,s,300-s*(y0+y1)/2]])
cv2.imwrite('ic/cetaphil.png',cv2.warpAffine(r.astype(np.uint8),M,(600,600),flags=3,borderValue=C.tolist()))
