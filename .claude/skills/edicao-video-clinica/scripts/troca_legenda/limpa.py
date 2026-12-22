# apaga legenda gravada: python3 -I limpa.py ini fim  -> faixa/%05d.png (faixa Y0..Y1)
import cv2,numpy as np,sys,os
cv2.setNumThreads(1); Y0,Y1=820,960; X0,X1=70,650; R=40
a,b=int(sys.argv[1]),int(sys.argv[2]); c=cv2.VideoCapture('in.mp4'); N=int(c.get(7)); s=max(0,a-R); c.set(1,s); B=[];i=s; fr={}
while i<min(N,b+R):
    ok,f=c.read()
    if not ok: break
    fr[i]=f[Y0:Y1].copy(); i+=1
def mask(f):
    g=f.max(2); lo=f.min(2); H,W=g.shape; m=np.zeros((H,W),np.uint8)
    z=slice(22,122); dk=np.uint8(g<62); wh=np.uint8(lo>232)
    # contorno preto encostado em branco
    near=cv2.dilate(wh,np.ones((9,9),np.uint8))&cv2.dilate(dk,np.ones((9,9),np.uint8)); q=np.zeros_like(m); q[z,X0:X1]=near[z,X0:X1]
    q=cv2.morphologyEx(q,cv2.MORPH_CLOSE,np.ones((9,15),np.uint8)); n,l,st,_=cv2.connectedComponentsWithStats(q)
    for k in range(1,n):
        x,y,w,h,ar=st[k]
        if ar>250 and h>=22 and abs(x+w/2-360)<270: m[l==k]=1
    if m.any():      # tudo que esta entre as letras na caixa da palavra (letras + acentos)
        ys,xs=np.where(m); 
        if abs((xs.min()+xs.max())/2-360)<30 or 1:
            bx=np.zeros_like(m); bx[max(0,ys.min()-10):ys.max()+8,max(0,xs.min()-6):xs.max()+7]=1; e=(cv2.dilate(dk|wh,np.ones((5,5),np.uint8)))&bx; m|=e
        m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8)); m=cv2.dilate(m,cv2.getStructuringElement(2,(9,9)))
    return m
M={k:mask(f) for k,f in fr.items()}; F={k:cv2.inpaint(f,M[k],5,cv2.INPAINT_TELEA) if M[k].any() else f for k,f in fr.items()}
cut={k for k in fr if k-1 in fr and np.abs(cv2.resize(F[k],(72,14)).astype(int)-cv2.resize(F[k-1],(72,14))).mean()>14}
dis=cv2.DISOpticalFlow_create(1); H,W=Y1-Y0,720; gx,gy=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32)); os.makedirs('faixa',exist_ok=True); st=[0,0]
for i in range(a,min(b,N)):
    if not M[i].any(): continue
    out=F[i].astype(np.float32); falta=M[i].copy(); st[0]+=int(falta.sum()); g=cv2.cvtColor(F[i],6); ring=(cv2.dilate(M[i],np.ones((25,25),np.uint8))>0)&(M[i]==0); viv={1:1,-1:1}; ten=0
    for d in range(1,R):
        for sg in(-1,1):
            j=i+sg*d
            if j not in fr: viv[sg]=0
            if viv[sg] and (( j+1 in cut) if sg<0 else (j in cut)): viv[sg]=0
            if not viv[sg] or not falta.any(): continue
            if (falta&(1-M[j])).sum()<.12*M[i].sum() and (falta&(1-M[j])).sum()<falta.sum(): continue
            ten+=1
            if ten>8: continue
            fl=dis.calc(g,cv2.cvtColor(F[j],6),None); fl=cv2.GaussianBlur(fl,(0,0),6); w=cv2.remap(fr[j],gx+fl[...,0],gy+fl[...,1],1,borderMode=1).astype(np.float32); wm=cv2.remap(M[j],gx+fl[...,0],gy+fl[...,1],0,borderValue=1)
            rr=ring&(wm==0)
            if rr.sum()<200: continue
            df=out[rr]-w[rr]; bias=np.median(df,0)
            if np.abs(df-bias).mean()>9: continue
            ok=(falta>0)&(wm==0); out[ok]=w[ok]+bias; falta[ok]=0
    st[1]+=int(falta.sum()); al=cv2.GaussianBlur(np.float32(cv2.erode(M[i],np.ones((3,3),np.uint8))),(0,0),1.3)[...,None]; al=np.maximum(al,cv2.erode(M[i],np.ones((3,3),np.uint8))[...,None]); o=fr[i]*(1-al)+out*al; cv2.imwrite(f'faixa/{i:05d}.png',np.uint8(np.clip(o,0,255)))
print(a,b,'mascarado',st[0],'sem fundo vizinho %.1f%%'%(100*st[1]/max(1,st[0])))
