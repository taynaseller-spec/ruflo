import json,subprocess,sys,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor as T
D=json.load(open('pr.json'))
def g(i):subprocess.run(['curl','-sL','-m','20','-A','Mozilla/5.0','-o',f'dl/{i}',D[i][3]]);return i
L=list(map(int,sys.argv[2:]))
with T(8) as t:list(t.map(g,L))
o=[]
for i in L:
    m=cv2.imread(f'dl/{i}',-1);c=np.full((330,300,3),255,np.uint8)
    if m is not None:
        if m.ndim==2:m=cv2.cvtColor(m,8)
        if m.shape[2]==4:a=m[...,3:]/255.;m=np.uint8(m[...,:3]*a+255*(1-a))
        k=290/max(m.shape[:2]);r=cv2.resize(m,None,fx=k,fy=k,interpolation=3);c[25:25+r.shape[0],5:5+r.shape[1]]=r;cv2.putText(c,f'{i} {m.shape[1]}x{m.shape[0]}',(5,20),0,.6,(0,0,255),2)
    o.append(c)
while len(o)%9:o.append(np.full((330,300,3),255,np.uint8))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(o[k:k+9]) for k in range(0,len(o),9)]))
