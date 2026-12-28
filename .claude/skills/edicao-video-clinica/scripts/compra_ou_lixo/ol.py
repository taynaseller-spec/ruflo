# recorte do Ollie por contorno (branco no branco: o recorte automático come a borda)
import cv2,numpy as np
m=cv2.imread('dl/ollie1');K=8;H,W=m.shape[:2]
def poly(P):
    M=np.zeros(((960-100)*K,(610-270)*K),np.uint8);cv2.fillPoly(M,[np.int32((np.array(P)-(270,100))*K)],255);return M
def arc(cx,cy,rx,ry,a,b):return [(cx+rx*np.cos(t),cy+ry*np.sin(t)) for t in np.radians(np.linspace(a,b,24))]
cap=arc(349,130,9.5,10,180,270)+[(441,118.6)]+arc(533,130,9.5,10,270,360)+[(542.5,374),(339.5,374)]
col=[(338,364),(544,364),(549,375),(549,386),(333,386),(333,375)]
body=arc(302,387,9,10,180,270)+[(333,374.5),(441,372),(549,375.5)]+arc(579.5,390,9.5,9,270,360)+[(441+148*np.sign(np.cos(t))*abs(np.cos(t))**(2/3.4),905+43.5*np.sin(t)**(2/3.4)) for t in np.linspace(0,np.pi,90)]
b2=[(293,390),(589,390),(589,905),(293,905)]
M=np.maximum.reduce([poly(p) for p in (cap,col,body,b2)])
A=cv2.resize(cv2.GaussianBlur(M,(0,0),3),(340,860),interpolation=cv2.INTER_AREA)
c=m[100:960,270:610].astype(np.float32)
for x0,x1,y0,y1 in((524,543,118,366),(566,590,376,960)):       # leve volume na lateral direita
    X=np.arange(270,610);g=1-.13*np.clip((X-x0)/(x1-x0),0,1)**1.8;g[X>x1]=.87;c[y0-100:y1-100]*=g[None,:,None]
r=np.dstack([np.uint8(c),A]);ys,xs=np.nonzero(A>20);r=r[ys.min():ys.max()+1,xs.min():xs.max()+1];cv2.imwrite('ic/ollie.png',r)
a=r[...,3:]/255.;o=[np.uint8(r[...,:3]*a+np.array(k)*(1-a)) for k in((60,60,150),(190,195,195),(110,160,110))];cv2.imwrite('ol.png',cv2.resize(np.hstack(o),None,fx=1.6,fy=1.6,interpolation=3));print(r.shape)
