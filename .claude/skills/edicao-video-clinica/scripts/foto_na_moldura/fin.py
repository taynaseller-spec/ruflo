import cv2,sys,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
FPS=24;A0,A1=94,233;S0=341
def ler(p):
    c=cv2.VideoCapture(p);o=[]
    while 1:
        ok,m=c.read()
        if not ok:return o
        o.append(m)
V=ler('dl/s.mp4');E=ler('end.mp4');N=S0+len(E);Q=np.load('q.npy')
PH=cv2.imread('foto.jpg');PH=PH[:,50:1390]      # foto real, so um corte leve nas laterais
ph,pw=PH.shape[:2]
# foco da cena (a camera muda o foco para o Papai Noel): mede na moldura
reg=lambda f:cv2.cvtColor(f,6)[600:1080,175:215].astype(np.float32)
hf=lambda x:(x-cv2.GaussianBlur(x,(0,0),2)).std()
ref=reg(V[164]);tb=[(s,hf(cv2.GaussianBlur(ref,(0,0),s)) if s else hf(ref)) for s in np.arange(0,4,.1)]
SG=np.array([next((s for s,h in tb if h<=hf(reg(V[i]))),3.9) for i in range(A0,A1)]);SG=np.convolve(np.pad(SG,6,'edge'),np.ones(13)/13,'valid')
def view(i):
    if not A0<=i<A1:return 1.0,0.,0.
    u=(i-A0)/(A1-1-A0);u=u*u*(3-2*u);return 1+.26*u,.5,.53     # aproxima devagar
def mat(i):
    z,cx,cy=view(i);s=1098/768*z
    if z==1.0:return np.float32([[s,0,-9],[0,s,-1]])
    px,py=cx*768,cy*1344;ox=px*s-(px*1098/768-9);oy=py*s-(py*1098/768-1);return np.float32([[s,0,-ox],[0,s,-oy]])
def foto(im,i):
    M=np.vstack([mat(i),[0,0,1]]);q=Q[i-A0];H=cv2.getPerspectiveTransform(np.float32([[0,0],[1,0],[1,1],[0,1]]),q)
    r=np.float32([[[.042,.062],[.958,.062],[.958,.936],[.042,.936]]]);d=cv2.perspectiveTransform(cv2.perspectiveTransform(r,H),M)[0].astype(np.float32)
    P=cv2.getPerspectiveTransform(np.float32([[0,0],[pw,0],[pw,ph],[0,ph]]),d)
    a=cv2.warpPerspective(np.ones((ph,pw),np.float32),P,(1080,1920),flags=cv2.INTER_LINEAR)
    f=cv2.warpPerspective(cv2.GaussianBlur(PH,(0,0),.7),P,(1080,1920),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    # luz da sala: um pouco mais escuro e quente, com queda suave para baixo, como no papel do porta-retrato
    yy=np.linspace(0,1,1920,dtype=np.float32)[:,None,None]
    f=f*np.float32([.70,.765,.82])*(1.06-.14*yy)+3
    s=SG[i-A0]*1098/768*view(i)[0]*.8+.5
    f=cv2.GaussianBlur(f,(0,0),s);inn=cv2.GaussianBlur(a,(0,0),4);f*=(.80+.20*np.clip((inn-.5)*2.6,0,1))[...,None]    # sombra do passe-partout
    f+=np.random.default_rng(i).normal(0,1.6,(1920,1080,1)).astype(np.float32)
    a=cv2.GaussianBlur(a,(0,0),max(.7,s))[...,None];return im*(1-a)+f*a
wm=np.float32(Image.open('wm.png'))/255
FO=ImageFont.truetype('fonts/package/files/great-vibes-latin-400-normal.woff',192);W0=FO.getlength('Feliz Natal');X=540-W0/2;Y=1500
def lay(t,x):
    m=Image.new('L',(1080,1920));ImageDraw.Draw(m).text((x,Y),t,255,font=FO,anchor='ls');return np.float32(m)/255
T1,T2=lay('Feliz',X),lay('Natal',X+FO.getlength('Feliz '));g=np.exp(-((np.arange(1920)-1450)/190.)**2)[:,None,None]*.6
# texto amarelo-dourado que se escreve da esquerda p/ direita soltando brilhos
rg=np.random.default_rng(11);xx=np.arange(1080,dtype=np.float32)[None];yy=np.arange(1920,dtype=np.float32)[:,None]
WD=[(T1,13.03,.62),(T2,13.84,.62)]
BB=[(np.where(a.max(0)>.1)[0][[0,-1]]) for a,_,_ in WD]
GR=rg.random((1920,1080)).astype(np.float32);PHS=rg.random((1920,1080)).astype(np.float32)*6.28
GR=cv2.GaussianBlur(GR,(0,0),.8);GR=(GR-GR.mean())/GR.std()
COR=np.float32([[[40,190,255]]])*np.clip(1.12-.28*np.abs((yy-1430)/90.),.72,1.12)[...,None]
PT=[]          # nasce, x, y, vx, vy, vida, tamanho, estrela
for (a,t0,d),(x0,x1) in zip(WD,BB):
    Yp,Xp=np.where(a>.6)
    for k in rg.choice(len(Xp),260):
        PT.append((t0+d*(Xp[k]-x0)/(x1-x0)+rg.uniform(-.03,.06),Xp[k]+rg.normal(0,7),Yp[k]+rg.normal(0,9),rg.normal(8,34),rg.normal(-12,38),rg.uniform(.45,1.25),rg.uniform(1.8,4.2),rg.random()<.22))
    for k in rg.choice(len(Xp),34):   # cintilam sobre as letras ate o fim
        PT.append((t0+d+rg.uniform(0,2.0),Xp[k],Yp[k],0,0,rg.uniform(.35,.7),rg.uniform(2.8,4.8),True))
def estrela(L,x,y,r,k):
    R=int(r*9)+3;X0,Y0=int(x)-R,int(y)-R
    if X0<0 or Y0<0 or X0+2*R+1>1080 or Y0+2*R+1>1920:return
    v,u=np.mgrid[-R:R+1,-R:R+1].astype(np.float32);u-=x-int(x);v-=y-int(y)
    L[Y0:Y0+2*R+1,X0:X0+2*R+1]+=k*(np.exp(-(u*u+v*v)/(r*r*1.2))+.8*np.exp(-np.abs(u)/(r*2.2)-(v/(r*.33))**2)+.8*np.exp(-np.abs(v)/(r*2.2)-(u/(r*.33))**2))
def txt(im,t):
    u=lambda a,d=.28:(lambda v:v*v*(3-2*v))(min(max((t-a)/d,0),1))
    if t<12.9:return im
    im=im*(1-g*u(12.9,.5));L=np.zeros((1920,1080),np.float32)
    for (a,t0,d),(x0,x1) in zip(WD,BB):
        if t<=t0:continue
        fr=x0-30+(x1-x0+60)*min((t-t0)/d,1);m=np.clip((fr-xx)/26,0,1);b=a*m
        s=np.clip(cv2.GaussianBlur(cv2.dilate(b,np.ones((5,5))),(0,0),12),0,1)[...,None];im=im*(1-.62*s)
        gl=np.clip(1+.17*GR+.55*np.clip(GR-1.2,0,2)*(.5+.5*np.sin(t*9+PHS)),.62,2.1)[...,None]
        c=np.clip(COR*gl+np.clip(gl-1.45,0,1)*150,0,255)
        im=im*(1-b[...,None])+c*b[...,None]
        L+=.35*cv2.GaussianBlur(b,(0,0),14)
        if t<t0+d:L+=a*np.exp(-((xx-fr+13)/20)**2)*.9
    for n,x,y,vx,vy,vd,r,e in PT:
        q=(t-n)/vd
        if 0<=q<1:
            dt=t-n;k=np.sin(np.pi*min(q*1.0+.12,1))*(.75+.25*np.sin(dt*30+x));X_=x+vx*dt;Y_=y+vy*dt+22*dt*dt
            if e:estrela(L,X_,Y_,r,k)
            elif 8<X_<1072:
                R=8;a0,b0=int(X_),int(Y_);v,w=np.mgrid[-R:R+1,-R:R+1].astype(np.float32);p=L[b0-R:b0+R+1,a0-R:a0+R+1];p+=k*np.exp(-((w-X_+a0)**2+(v-Y_+b0)**2)/(r*r*.9))
    L=L[...,None];return im+L*np.float32([95,205,255])+np.clip(L-.7,0,1)*np.float32([150,50,0])
def quadro(i):
    m=V[i] if i<S0 else E[i-S0];im=cv2.warpAffine(m,mat(i),(1080,1920),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    im+=(im-cv2.GaussianBlur(im,(0,0),1.5))*.3
    if A0<=i<A1:im=foto(im,i)
    im=txt(im,i/FPS);a=wm[...,3:];im=im*(1-a)+wm[...,2::-1]*255*a;return np.uint8(np.clip(im,0,255))
if __name__=='__main__':
    if sys.argv[1]=='t':cv2.imwrite('t.jpg',np.hstack([cv2.resize(quadro(int(i)),(540,960),interpolation=3) for i in sys.argv[2:]]));print(N,W0,SG[::20])
    else:
        n,a,b=int(sys.argv[2]),int(sys.argv[3]),min(int(sys.argv[4]),N)
        p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 24 -i - -c:v libx264 -preset medium -crf 16 -threads 1 -pix_fmt yuv420p -vf scale=out_color_matrix=bt709 -colorspace bt709 -color_primaries bt709 -color_trc bt709 p{n}.mp4',shell=True,stdin=-1)
        for i in range(a,b):p.stdin.write(quadro(i).tobytes())
        p.stdin.close();p.wait()
