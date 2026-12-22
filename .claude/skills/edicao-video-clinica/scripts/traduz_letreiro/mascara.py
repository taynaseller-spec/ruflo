import cv2,numpy as np
R=[np.median(np.stack([cv2.imread(f'src/{i:04d}.png')[885:1120].astype(np.float32) for i in range(a,b,2)]),0) for a,b in((462,508),(545,602))]
h=[]
for r in R:
    g=r[...,1]-r[...,0]; h.append(g-cv2.medianBlur(np.clip(g+128,0,255).astype(np.uint8),21).astype(np.float32)+128)
g=np.minimum(*[r[...,1]-r[...,0] for r in R]); M=((g>22)&(np.abs(R[0]-R[1]).mean(-1)<75))|((h[0]>9)&(h[1]>9))
S=cv2.dilate(M.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
Z=np.zeros((1280,720),np.uint8);Z[885:1120]=S*255;cv2.imwrite('mask.png',Z);print(S.mean())
