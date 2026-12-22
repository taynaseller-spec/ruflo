import sys,subprocess,os,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1);W,H=1080,1920;Y0,Y1=1240,1760;h=Y1-Y0
rng=np.random.default_rng(4)
def linha(s,z,y,wmax):
    f=ImageFont.truetype('fonts/amarante.ttf',z);l=int(f.getlength(s))+40
    im=Image.new('L',(l,z*2),0);ImageDraw.Draw(im).text((l//2,z),s,font=f,fill=255,anchor='mm',stroke_width=1,stroke_fill=255);a=np.array(im)
    a=cv2.resize(a,(min(wmax,l),int(z*2*1.12)),interpolation=cv2.INTER_AREA);M=np.zeros((h,W),np.float32);y-=Y0+a.shape[0]//2;x=(W-a.shape[1])//2;M[y:y+a.shape[0],x:x+a.shape[1]]=a/255.;return M
L=[linha('FELIZ NATAL!',134,1432,860),linha('DA TURMA DOS DENTINHOS!',84,1556,850)]
T=[(431,14),(441,14)]
# glitter dourado
n=cv2.resize(rng.random((h//2,W//2)).astype(np.float32),(W,h),interpolation=cv2.INTER_NEAREST)*.6+rng.random((h,W)).astype(np.float32)*.4
n=(n-n.mean())/n.std();fase=cv2.resize(rng.random((h//3+1,W//3+1)).astype(np.float32),(W,h),interpolation=cv2.INTER_NEAREST)*6.28
pr=cv2.resize(rng.random((16,W//26)).astype(np.float32),(W,h),interpolation=cv2.INTER_CUBIC)*.55+np.linspace(0,.45,W,dtype=np.float32)[None]  # ordem de aparecer
pr=(pr-pr.min())/(pr.max()-pr.min())
base=np.array([92,204,248],np.float32)
def estrela(g,x,y,r,a):
    R=int(r*4);x,y=int(x),int(y)
    if R<2 or x-R<0 or x+R>=W or y-R<0 or y+R>=h:return
    v=np.arange(-R,R+1,dtype=np.float32);X,Y=np.meshgrid(v,v);d=np.hypot(X,Y)
    k=np.exp(-(d/(r*.55))**2)+.35*np.exp(-(d/(r*1.5))**2)+.8*np.exp(-np.abs(X)/(r*.13+.4)-np.abs(Y)/(r*1.0))+.8*np.exp(-np.abs(Y)/(r*.13+.4)-np.abs(X)/(r*1.0))
    k*=np.clip((R-d)/(R*.4),0,1);g[y-R:y+R+1,x-R:x+R+1]+=k*a
P=[]
for m,(t0,d) in zip(L,T):
    ys,xs=np.nonzero(m>.5)
    for _ in range(95):
        j=rng.integers(len(ys));P.append((xs[j]+rng.normal(0,14),ys[j]+rng.normal(0,22),t0+rng.uniform(-2,d+4),rng.uniform(9,24),rng.uniform(2,5.5) if rng.random()<.92 else rng.uniform(10,15),rng.uniform(-.6,.6),rng.uniform(.1,1.2)))
ys,xs=np.nonzero(np.maximum(*L)>.6)
for _ in range(46): j=rng.integers(len(ys));P.append((xs[j],ys[j],rng.uniform(458,596),rng.uniform(12,20),rng.uniform(3,6),0,0))
fl=[(rng.uniform(120,960),rng.choice([1348,1502,1620])-Y0+rng.normal(0,9),rng.uniform(1.2,2.6),rng.random()*6) for _ in range(70)]
def comp(i):
    p=f'cl/{i:04d}.png' if i>=430 else f'src/{i:04d}.png'
    f=cv2.resize(cv2.imread(p),(W,H),interpolation=cv2.INTER_LANCZOS4)
    if i<430:return f
    r=f[Y0:Y1].astype(np.float32);A=np.zeros((h,W),np.float32);q=np.zeros_like(A)
    for m,(t0,d) in zip(L,T):
        u=(i-t0)/d;a=np.clip((u*1.3-pr)/.3,0,1);A=np.maximum(A,m*a);q=np.maximum(q,m*np.clip(1.25-abs(u-1.0)*1.1,0,1)*(u<2))
    s=cv2.GaussianBlur(cv2.dilate(A,np.ones((7,7))),(0,0),11)[...,None];r=r*(1-.42*np.clip(s,0,1))
    s=cv2.GaussianBlur(A,(0,0),2.2);s=np.roll(s,(3,2),(0,1))[...,None];r=r*(1-.45*s)
    v=1+.15*n+.10*np.sin(fase+i*.35);c=base[None,None]*v[...,None]+np.clip(n-1.5,0,2)[...,None]*np.array([80,40,10],np.float32);c+=(255-c)*(np.clip(q,0,1)*.62)[...,None]
    r=r*(1-A[...,None])+np.clip(c,0,255)*A[...,None]
    g=np.zeros_like(A)
    for x,y,t0,d,z,vx,vy in P:
        u=(i-t0)/d
        if 0<u<1:k=np.sin(np.pi*u)**.8;estrela(g,x+vx*(i-t0),y+vy*(i-t0),z*(.55+.45*k),k)
    e=np.clip((i-440)/20,0,1)
    for x,y,z,o in fl: cv2.circle(g,(int(x),int(y)),0,0,1);estrela(g,x,y,z,.55*e*(.6+.4*np.sin(o+i*.15)))
    g=np.clip(g,0,1.4)[...,None];r=r+g*np.array([150,215,250],np.float32)*(1-.0*A[...,None])
    f[Y0:Y1]=np.clip(r,0,255).astype(np.uint8);return f
if __name__=='__main__':
    if sys.argv[1]=='s':
        cv2.imwrite('chk/f.jpg',np.hstack([comp(int(k))[1080:1800] if os.path.exists(f'cl/{int(k):04d}.png') else np.zeros((720,W,3),np.uint8) for k in sys.argv[2:]]))
    else:
        a,b=int(sys.argv[1]),int(sys.argv[2]);ff=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -c:v libx264 -crf 16 -preset fast -threads 1 -pix_fmt yuv420p {sys.argv[3]}'.split(),stdin=subprocess.PIPE)
        for i in range(a,b):ff.stdin.write(comp(i).tobytes())
        ff.stdin.close();ff.wait()
