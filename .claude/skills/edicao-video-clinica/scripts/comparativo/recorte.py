import cv2,numpy as np,onnxruntime as ort
so=ort.SessionOptions(); so.intra_op_num_threads=1
E=ort.InferenceSession('../v3/img/isnet.onnx',so); n=E.get_inputs()[0].name
def cut(i,a,b,c,d):
    m=cv2.imread(f'im/{i}.jpg'); H,W=m.shape[:2]; m=m[int(b*H):int(d*H),int(a*W):int(c*W)]
    x=cv2.resize(m,(1024,1024))[:,:,::-1].astype(np.float32); x=(x/x.max()-.5).transpose(2,0,1)[None]
    p=E.run(None,{n:x})[0][0,0]; p=(p-p.min())/(p.max()-p.min()); p=np.clip((cv2.resize(p,m.shape[1::-1])-.08)/.86,0,1)
    a=np.uint8(p>.3); _,l,s,_=cv2.connectedComponentsWithStats(a); k=1+s[1:,4].argmax(); p*=cv2.GaussianBlur(cv2.dilate(np.uint8(l==k),np.ones((9,9)))*1.,(0,0),2); y,x=np.where(l==k)
    return np.dstack([m,np.uint8(p*255)])[max(0,y.min()-6):y.max()+6,max(0,x.min()-6):x.max()+6]
def por(C,o,cx,cy,w,ang=0,som=.28):
    f=w/o.shape[1]; h0,w0=o.shape[:2]; M=cv2.getRotationMatrix2D((w0/2,h0/2),ang,f); M[:,2]+=[cx-w0/2,cy-h0/2]; s=C.shape[1::-1]
    q=o.astype(np.float32)/255; q[:,:,:3]*=q[:,:,3:]; q=cv2.warpAffine(q,M,s,flags=cv2.INTER_AREA)
    sh=cv2.GaussianBlur(np.roll(q[:,:,3],10,0),(0,0),10)*som*np.clip(C[:,:,3]*1,0,1)
    C[:,:,:3]*=(1-sh)[...,None]; C[:]=q+C*(1-q[:,:,3:]); return C
def sal(C,k):
    a=C[:,:,3:]; o=np.dstack([C[:,:,:3]/np.maximum(a,1e-3),a]); y,x=np.where(C[:,:,3]>.05); cv2.imwrite(f'ic/{k}.png',np.uint8(np.clip(o,0,1)*255)[y.min():y.max()+1,x.min():x.max()+1])
Z=lambda:np.zeros((700,800,4),np.float32)
import subprocess,os
if not os.path.exists('im/4113364.jpg'): subprocess.run("curl -s -f -m 40 -A Mozilla/5.0 -o im/4113364.jpg 'https://images.pexels.com/photos/4113364/pexels-photo-4113364.jpeg?auto=compress&cs=tinysrgb&w=2400'",shell=True)
q=[cut('4113364',*b) for b in((.38,.18,.68,.38),(.58,.29,.92,.48),(.66,.46,.98,.65),(.34,.54,.68,.77))]
C=Z(); por(C,q[0],270,210,330,8);por(C,q[1],530,250,330,-6);por(C,q[2],510,460,330,12);por(C,q[3],260,440,350,-5); sal(C,'chocolate')
c=[cut('1405760',.14,.34,.34,.64),cut('1405760',.38,.34,.58,.64),cut('1405760',.26,.0,.46,.33)]
C=Z(); por(C,c[2],400,210,330,0);por(C,c[0],240,430,330,14);por(C,c[1],560,430,330,-14); sal(C,'balas')
b=cut('5959859',0,0,.27,.72); s=cut('5432013',0,.38,.95,.72)
C=Z(); por(C,b,420,220,240,-68); por(C,s,400,430,640,0,.4); sal(C,'batata')
T=[]
for k in('chocolate','balas','batata'):
    o=cv2.imread(f'ic/{k}.png',-1); f=400/max(o.shape[:2]); o=cv2.resize(o,None,fx=f,fy=f,interpolation=3); Q=np.full((420,420,3),(208,216,226),np.uint8); h,w=o.shape[:2]; A=o[:,:,3:]/255; Q[5:5+h,5:5+w]=o[:,:,:3]*A+Q[5:5+h,5:5+w]*(1-A); T.append(Q)
cv2.imwrite('chk/ic3.png',np.hstack(T))
