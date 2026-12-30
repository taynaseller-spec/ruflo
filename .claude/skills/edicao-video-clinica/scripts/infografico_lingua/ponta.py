# ponta vermelha lisa: parte de baixo da lingua limpa (foto 2, mesmo enquadramento) avermelhada em degrade
import cv2,numpy as np
a=cv2.imread('ic/5_orig.png').astype(np.float32);b=cv2.resize(cv2.imread('ic/2.png'),(a.shape[1],a.shape[0])).astype(np.float32);h,w=a.shape[:2]
Y,X=np.mgrid[:h,:w].astype(np.float32);Y/=h;X/=w
g=np.clip((Y-.5)/.12,0,1)[...,None];m=a*(1-g)+b*g
lab=cv2.cvtColor(m.clip(0,255).astype(np.uint8),cv2.COLOR_BGR2LAB).astype(np.float32)
L=((X-.5)/.405)**2+((np.maximum(Y-.42,0))/.525)**2;tong=np.clip((1-L)/.07,0,1)
t=np.clip((Y+.35*(X-.5)**2*2-.60)/.24,0,1);t=t*t*(3-2*t)*tong;t=cv2.GaussianBlur(t,(0,0),6)
lab[...,0]-=20*t;lab[...,1]+=19*t;lab[...,2]+=17*t
cv2.imwrite('ic/5.png',cv2.cvtColor(lab.clip(0,255).astype(np.uint8),cv2.COLOR_LAB2BGR))
cv2.imwrite('p.png',np.hstack([a,cv2.imread('ic/5.png'),b]))
