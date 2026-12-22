# letras antigas que sobraram: branco colado em preto na faixa limpa / tremor
import cv2,numpy as np,os
c=cv2.VideoCapture('in.mp4');B=[];i=0
while 1:
    ok,f=c.read()
    if not ok:break
    p=f'faixa/{i:05d}.png'; g=cv2.imread(p) if os.path.exists(p) else f[820:960]
    if i<2734:
        z=g[22:122,70:650]; n=cv2.dilate(np.uint8(z.min(2)>232),np.ones((7,7)))&cv2.dilate(np.uint8(z.max(2)<62),np.ones((7,7))); a=int(n.sum())
        if a>150: B.append((i,a))
    i+=1
print(len(B),B[:60])
