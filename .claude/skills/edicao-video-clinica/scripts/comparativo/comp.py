import cv2,numpy as np,json,sys,math,subprocess,os
cv2.setNumThreads(1); W,H=1080,1920; rng=np.random.default_rng(3)
def hexa(h): return np.array([int(h[i:i+2],16) for i in(5,3,1)],np.float32)
def seda(w,h,a,b,s):
    y,x=np.mgrid[0:h,0:w].astype(np.float32)/540; u=x*.9+y*.42+s; v=u+.28*np.sin(y*1.5+s)+.12*np.sin(x*2.3-y*1.1)
    f=.5+.30*np.sin(v*3.1)+.13*np.sin(v*7.3+1.2*np.sin(y*1.1))+.07*np.sin(v*12.1+y); f=np.clip(f,0,1); f=f*f*(3-2*f); f=cv2.GaussianBlur(f,(0,0),6); return hexa(a)+(hexa(b)-hexa(a))*f[...,None]
def arco(im,cx,topo,larg,base,c1,c2,ouro):
    S=2; m=np.zeros((H*S//2,W*S),np.uint8); r=larg//2
    cv2.circle(m,(cx*S,(topo+r)*S),r*S,255,-1,16); cv2.rectangle(m,((cx-r)*S,(topo+r)*S),((cx+r)*S,base*S),255,-1); m=cv2.resize(m,(W,H//2),interpolation=3).astype(np.float32)/255; m=np.vstack([m,np.zeros_like(m)])
    y=np.clip((np.arange(H)-topo)/(base-topo),0,1)[:,None,None]; cor=hexa(c1)+(hexa(c2)-hexa(c1))*y; x=(np.arange(W)-cx)/r; cor=cor*(1+.05*np.clip(1-np.abs(x+.3),0,1))[None,:,None]
    inn=cv2.GaussianBlur(1-m,(0,0),22); inn=np.roll(inn,(14,16),(0,1)); cor=cor*(1-.30*np.clip(inn,0,1))[...,None]
    im=im*(1-m[...,None])+cor*m[...,None]; e=cv2.dilate(m,np.ones((5,5)))-m; return im*(1-e[...,None]*.85)+hexa(ouro)*e[...,None]*.85
def fundo():
    im=np.zeros((H,W,3),np.float32); im[:,:540]=seda(540,H,'#b99f8f','#dcc8ba',.3); im[:,540:]=seda(540,H,'#e6dccd','#faf5ec',1.7)
    # area dos alimentos mais lisa para leitura
    k=np.clip((np.arange(H)-760)/160,0,1)[:,None,None]*.55; im[:,:540]=im[:,:540]*(1-k)+hexa('#dfcdc0')*k; im[:,540:]=im[:,540:]*(1-k)+hexa('#f8f2e9')*k
    im=arco(im,270,64,452,792,'#a98b7c','#c5aa9b','#cfa968'); im=arco(im,810,64,452,792,'#a9b0a0','#c9cdbf','#cfa968')
    x=np.arange(W)-539.5; g=np.exp(-(x/1.3)**2)*np.minimum(1,np.minimum(np.arange(H)/220,(H-np.arange(H))/220))[:,None]; im=im*(1-g[...,None])+hexa('#c79f5a')*g[...,None]
    y,x=np.mgrid[0:H,0:W]
    for cx in(270,810): d=((x-cx)/150)**2+((y-726)/17)**2; im*=(1-.38*np.exp(-d*.9))[...,None]
    return im+rng.normal(0,1.1,(H,W,1)).astype(np.float32)
def rgba(p): o=cv2.imread(p,-1).astype(np.float32)/255; o[:,:,:3]*=o[:,:,3:]; return o
def cor(o,s=1.12,b=1.04):
    a=o[:,:,3:]; c=o[:,:,:3]/np.maximum(a,1e-3); g=c.mean(2,keepdims=True); return np.dstack([np.clip((g+(c-g)*s)*b,0,1)*a,a])
def pre():
    B=fundo()/255; Q=[]
    for k,n,x,y,s,_ in json.load(open('it.json')):
        o=rgba(f'ic/{k}.png'); esc={'abobora':(.92,1.18),'queijo':(1.0,1.1),'agua':(1,1.0),'gelo':(1.35,.97)}.get(k,(1.12,1.04)); o=cor(o,*esc)
        if k=='agua': o[:,:,0]=np.minimum(o[:,:,3],o[:,:,0]*1.05); o[:,:,2]*=.93
        h,w=o.shape[:2]; z={'peixe':1.35,'ovo':1.12,'queijo':1.12,'balas':.92}.get(k,1); caixa=(s*1.36*z,s*z); f=min(caixa[0]/w,caixa[1]/h); o=cv2.resize(o,None,fx=f,fy=f,interpolation=cv2.INTER_AREA); h,w=o.shape[:2]
        by=y+(155 if x<540 else 121)
        Q.append((o,x-w/2,by-h)); Y,X=np.mgrid[0:H,0:W]; d=((X-x)/(w*.36))**2+((Y-by+2)/(7+h*.03))**2; B*=(1-.30*np.exp(-d))[...,None]
    t=rgba('txt.png'); return np.clip(B,0,1).astype(np.float32),Q,t
def cola(C,o,x,y):
    ix,iy=math.floor(x),math.floor(y); fx,fy=x-ix,y-iy; h,w=o.shape[:2]
    if fx or fy: o=cv2.warpAffine(o,np.float32([[1,0,fx],[0,1,fy]]),(w+1,h+1)); h+=1;w+=1
    R=C[iy:iy+h,ix:ix+w]; o=o[:R.shape[0],:R.shape[1]]; R[:]=o[:,:,:3]+R*(1-o[:,:,3:])
def brilho(L,x,y,r,a):
    s=int(r*1.3)+2; Y,X=np.mgrid[-s:s+1,-s:s+1].astype(np.float32); X+=round(x)-x; Y+=round(y)-y
    g=np.exp(-np.abs(X)/(r*.30))*np.exp(-(Y/(r*.035+.6))**2)+np.exp(-np.abs(Y)/(r*.30))*np.exp(-(X/(r*.035+.6))**2)+.9*np.exp(-(X*X+Y*Y)/(r*.12+.8)**2)+.22*np.exp(-(X*X+Y*Y)/(r*.42)**2)
    x0,y0=round(x)-s,round(y)-s; a0,b0=max(0,x0),max(0,y0); g=g[b0-y0:,a0-x0:]; R=L[b0:y0+2*s+1,a0:x0+2*s+1]; R+=(g*a)[:R.shape[0],:R.shape[1]]
rs=np.random.default_rng(8); PT=[(x,y,rs.uniform(16,30),rs.uniform(0,10)) for x,y in [(672,250),(748,214),(905,262),(700,330),(860,330),(930,430),(690,430),(800,300),(715,560),(890,585)]]
ES=[(rs.uniform(0,2*np.pi),rs.uniform(.55,1.25),rs.uniform(9,26),rs.uniform(0,.35)) for _ in range(34)]
def quadro(i,P):
    B,Q,tx=P; t=i/30; C=B.copy()
    for c,x in(('mal',19),('bem',559)):
        o=cv2.imread(f'{dict(mal="q",bem="q2")[c]}/{c}_{i:04d}.png',-1).astype(np.float32)/255; o[:,:,:3]*=o[:,:,3:]; cola(C,cv2.resize(o,(502,800),interpolation=cv2.INTER_AREA),x,0)
    for k,(o,x,y) in enumerate(Q): cola(C,o,x,y-3+3*math.sin(2*math.pi*(t/5+k*.37)))
    cola(C,tx,0,0); L=np.zeros((H,W),np.float32)
    for x,y,r,f in PT:
        u=(t-f)%2.5; 
        if u<.9: brilho(L,x,y,r*1.2,math.sin(math.pi*u/.9)**2*.95)
    for a,v,r,d in ES:
        u=(t-6.1-d)/1.5
        if 0<u<1: k=1-(1-u)**2.4; brilho(L,810+math.cos(a)*(95+130*v*k)*.92,400+math.sin(a)*(150+190*v*k)*.92,r,math.sin(math.pi*u)**1.2)
    g=np.clip(L,0,1)[...,None]; C=C*(1-g)+np.float32([.90,.975,1])*g; return np.uint8(np.clip(C,0,1)*255+.5)
if __name__=='__main__':
    P=pre()
    if sys.argv[1]=='s':
        for i in map(int,sys.argv[2:]): cv2.imwrite(f'chk/f{i}.png',quadro(i,P))
    else:
        a,b=int(sys.argv[1]),int(sys.argv[2]); p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -c:v libx264 -crf 12 -preset veryfast -threads 1 -pix_fmt yuv420p p{a:03d}.mp4'.split(),stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(quadro(i,P).tobytes())
        p.stdin.close(); p.wait()
