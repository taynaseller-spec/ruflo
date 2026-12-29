# leva o fundo refeito dos quadros-chave para os outros: prop.py parte total -> cl/%04d.png
import sys,cv2,numpy as np
cv2.setNumThreads(1);F=np.load('F/v.npy',mmap_mode='r');M=np.load('F/m.npy',mmap_mode='r');K=np.load('F/k.npy');CT=[0,152,230,316,387,445,528,593,739]
D=cv2.DISOpticalFlow_create(1);gx,gy=np.meshgrid(np.arange(720,dtype=np.float32),np.arange(400,dtype=np.float32));p,q=map(int,sys.argv[1:3]);n=len(F);cache={}
def key(k):
    if k not in cache:cache[k]=cv2.imread(f'K/{k:04d}.png')
    return cache[k]
for i in range(n*p//q,n*(p+1)//q):
    f=F[i,800:1200];z=M[i]
    if not z.any() or i in K:cv2.imwrite(f'cl/{i:04d}.png',key(i) if i in K else f);continue
    a=max(c for c in CT if c<=i);b=min(c for c in CT if c>i);ks=[k for k in K if a<=k<b];k0=max(k for k in ks if k<i);k1=min(k for k in ks if k>i)
    g0=cv2.inpaint(np.ascontiguousarray(f),z,5,cv2.INPAINT_TELEA);O=np.zeros(f.shape,np.float32)
    for k,w in((k0,(k1-i)/(k1-k0)),(k1,(i-k0)/(k1-k0))):
        kk=key(k);kt=cv2.inpaint(np.ascontiguousarray(F[k,800:1200]),M[k],5,cv2.INPAINT_TELEA)
        fl=D.calc(cv2.cvtColor(g0,6),cv2.cvtColor(kt,6),None);v=(1-z).astype(np.float32);s=cv2.GaussianBlur(v,(0,0),14)+1e-3;fl=np.dstack([cv2.GaussianBlur(fl[...,c]*v,(0,0),14)/s for c in(0,1)])   # movimento so do que nao e letra
        r=cv2.remap(kk,gx+fl[...,0],gy+fl[...,1],1,borderMode=1).astype(np.float32);d=(f-r)*v[...,None];r+=np.dstack([cv2.GaussianBlur(d[...,c],(0,0),14)/s for c in range(3)]);O+=w*r   # acerta a cor com a borda
    al=np.maximum(cv2.GaussianBlur(z.astype(np.float32),(0,0),1.5),z)[...,None];cv2.imwrite(f'cl/{i:04d}.png',np.uint8(np.clip(f*(1-al)+O*al,0,255)))
