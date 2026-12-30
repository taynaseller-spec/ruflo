import cv2,numpy as np
P=[('a','omelete',367/424,55/424,48/424),('a','iogurte',156/424,152/424,44.5/424),('b','arroz',48/376,48/376,39.5/376),('b','bolonhesa',140/376,48/376,39/376),('b','legumes',233/376,48/376,40/376),('b','carne',234/376,136/376,41/376)]
O=[]
for s,n,x,y,r in P:
    m=cv2.imread(f'ia/{s}.png');W=m.shape[1];x,y,r=x*W,y*W,r*W;g=cv2.GaussianBlur(cv2.cvtColor(m,6),(0,0),2).astype(np.float32);gx,gy=cv2.Sobel(g,5,1,0),cv2.Sobel(g,5,0,1);best=(-1,)
    T=np.linspace(0,2*np.pi,240,endpoint=False);C,S=np.cos(T),np.sin(T);R=abs
    for st,sp in((6,30),(2,6),(1,2)):
        bx,by,br=(x,y,r) if best[0]<0 else best[1:]
        for dx in range(-sp,sp+1,st):
            for dy in range(-sp,sp+1,st):
                for dr in range(-sp,sp+1,st):
                    X=(bx+dx+(br+dr)*C).astype(int);Y=(by+dy+(br+dr)*S).astype(int);ok=(X>=0)&(Y>=0)&(X<W)&(Y<W//2)
                    v=np.minimum(np.abs(gx[Y[ok],X[ok]]*C[ok]+gy[Y[ok],X[ok]]*S[ok]),60).mean()+.02*dr*0
                    if v>best[0]:best=(v,bx+dx,by+dy,br+dr)
    v,x,y,r=best;print(n,[round(float(q),1) for q in best]);r-=2;R_=int(r)+4;q=cv2.copyMakeBorder(m,20,20,20,20,1)[int(y)+20-R_:int(y)+20+R_,int(x)+20-R_:int(x)+20+R_];yy,xx=np.mgrid[:q.shape[0],:q.shape[1]];a=np.clip(r-np.hypot(xx-R_-(x%1),yy-R_-(y%1))+.5,0,1);cv2.imwrite(f'ic/{n}.png',np.dstack([q,a*255]).astype(np.uint8))
for n in['omelete','iogurte','arroz','bolonhesa','legumes','carne','suco','wrap','almondega','shake']:
    b=cv2.imread(f'ic/{n}.png',-1);k=380/max(b.shape[:2]);v=cv2.resize(b,None,fx=k,fy=k,interpolation=3).astype(np.float32);z=np.full((400,400,3),(110,70,40),np.float32);h,w=v.shape[:2];A=v[...,3:]/255;z[5:5+h,5:5+w]=v[...,:3]*A+z[5:5+h,5:5+w]*(1-A);O.append(z)
cv2.imwrite('ic.jpg',np.vstack([np.hstack(O[:5]),np.hstack(O[5:])]))
