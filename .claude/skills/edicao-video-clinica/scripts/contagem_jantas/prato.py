# recupera o prato branco que o recorte some: elipse ajustada na borda do prato
import cv2,numpy as np
m=cv2.imread('src/f.png')
for n,x,cx,cy,rx,ry in(('macarrao',0,502,394,477,285),('cuscuz',1000,501,411,478,274)):
    q=m[120:940,x:x+1000];a=np.zeros((3280,4000),np.uint8);cv2.ellipse(a,((cx*4,cy*4),(rx*8,ry*8),0),255,-1);a=cv2.resize(a,(1000,820),interpolation=3)
    cv2.imwrite(f'ic/{n}.png',np.dstack([q,a])[cy-ry-4:cy+ry+4,cx-rx-4:cx+rx+4])
