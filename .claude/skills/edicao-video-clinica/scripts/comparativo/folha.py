# recorta uma folha 3x3 (fundo branco): python3 -I folha.py folha.png nome1 nome2 ... ('-' pula)
import cv2,numpy as np,onnxruntime as ort,sys
E=ort.InferenceSession('../v3/img/isnet.onnx'); n=E.get_inputs()[0].name
S=cv2.imread(sys.argv[1])[:2048,:2048]; T=[]
nb=cv2.morphologyEx(np.uint8(S.min(2)<225),cv2.MORPH_OPEN,np.ones((3,3)))
_,l,st,ce=cv2.connectedComponentsWithStats(cv2.dilate(nb,np.ones((23,23),np.uint8)))
for i,k in enumerate(sys.argv[2:]):
    if k=='-': continue
    cy,cx=(i//3+.5)*2048/3,(i%3+.5)*2048/3; ids=[j for j in range(1,len(st)) if abs(ce[j][0]-cx)<342 and abs(ce[j][1]-cy)<342 and st[j,4]>1500]
    x0=max(0,min(st[j,0] for j in ids)-12);y0=max(0,min(st[j,1] for j in ids)-12);x1=max(st[j,0]+st[j,2] for j in ids)+12;y1=max(st[j,1]+st[j,3] for j in ids)+12
    own=np.uint8(np.isin(l[y0:y1,x0:x1],ids)); own=cv2.drawContours(own*0,cv2.findContours(own,0,2)[0],-1,1,-1)>0; m=S[y0:y1,x0:x1].copy(); m[~own]=255; h,w=m.shape[:2]; s=max(h,w)+80; q=np.full((s,s,3),255,np.uint8); a,b=(s-h)//2,(s-w)//2; q[a:a+h,b:b+w]=m
    x=(cv2.resize(q,(1024,1024))[:,:,::-1]/255.-.5).astype(np.float32).transpose(2,0,1)[None]; p=E.run(None,{n:x})[0][0,0]; p=(p-p.min())/(p.max()-p.min()); p=cv2.resize(p,(s,s))[a:a+h,b:b+w]; p=np.clip((p-.08)/.84,0,1)
    sat=np.float32((m.max(2).astype(int)-m.min(2))>55); sat=cv2.morphologyEx(sat,cv2.MORPH_OPEN,np.ones((5,5))); sat=cv2.morphologyEx(sat,cv2.MORPH_CLOSE,np.ones((9,9))); p=np.maximum(p,cv2.GaussianBlur(sat,(0,0),1.1)*(k not in('agua','gelo','alcool','refri')))
    # tira o branco do fundo na borda
    A=np.maximum(p,1e-3)[...,None]; c=np.clip((m/255.-(1-A))/A,0,1); c=np.where(A>.35,c,cv2.blur(np.float32(c),(5,5)))
    if k in('agua','gelo'):   # transparente: opacidade pela distancia do branco
        d=np.clip((255-m.min(2).astype(np.float32))/110,0,1); al=np.clip(np.maximum(d*1.15,.50*(p>.6)),0,1)*np.maximum(p,(d>.12)*own); A=np.maximum(al,1e-3)[...,None]; c=np.clip((m/255.-(1-A))/A,0,1); p=al
    o=np.dstack([np.uint8(c*255),np.uint8(p*255)]); cv2.imwrite(f'ic2/{k}.png',o)
    for bg in((214,226,236),(168,184,205)):
        f=400/max(h,w); r=cv2.resize(o,None,fx=f,fy=f,interpolation=3); al=r[:,:,3:]/255; Q=np.full((410,410,3),bg,np.uint8); hh,ww=r.shape[:2]; Q[5:5+hh,5:5+ww]=r[:,:,:3]*al+Q[5:5+hh,5:5+ww]*(1-al); T.append(Q)
T+=[T[0]*0]*(-len(T)%6); cv2.imwrite('chk/folha.jpg',np.vstack([np.hstack(T[i:i+6]) for i in range(0,len(T),6)]))
