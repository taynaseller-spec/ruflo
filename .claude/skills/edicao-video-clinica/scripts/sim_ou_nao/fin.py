import cv2,numpy as np,subprocess,sys,functools
from PIL import Image,ImageDraw,ImageFont
exec(open('dados.py').read());cv2.setNumThreads(1)
def F(s,w=800):
    f=ImageFont.truetype('Mont.ttf',s);f.set_variation_by_axes([w]);return f
def som(rgb,a,op=.4,sg=12,dy=9,P=40):     # devolve BGRA float com sombra suave
    rgb=cv2.copyMakeBorder(rgb.astype(np.float32),P,P,P,P,cv2.BORDER_REPLICATE);a=cv2.copyMakeBorder(a,P,P,P,P,0).astype(np.float32)/255
    s=np.roll(cv2.GaussianBlur(a,(0,0),sg),dy,0)*op;A=a+s*(1-a);return np.dstack([rgb*(a/np.maximum(A,1e-4))[...,None],A*255])
def put(im,q,cx,cy,s=1,rot=0,pv=None):    # pv: ponto de apoio da rotação dentro da peça
    h,w=q.shape[:2];px,py=pv or (w/2,h/2);M=cv2.getRotationMatrix2D((px,py),rot,s);R=int(np.hypot(max(px,w-px),max(py,h-py))*s)+3
    M[:,2]+=(R-px,R-py);r=cv2.warpAffine(q,M,(2*R,2*R),flags=1);x,y=int(round(cx))-R,int(round(cy))-R;x0,y0=max(x,0),max(y,0);x1,y1=min(x+2*R,1080),min(y+2*R,1920)
    if x1<=x0 or y1<=y0:return
    r=r[y0-y:y1-y,x0-x:x1-x];a=r[...,3:]/255;D=im[y0:y1,x0:x1];D[:]=D*(1-a)+r[...,:3]*a
@functools.lru_cache(None)
def leg(t):
    f=F(50);w=int(f.getlength(t))+140;im=Image.new('L',(w,200));ImageDraw.Draw(im).text((w/2,100),t,255,font=f,anchor='mm');a=np.float32(im)/255;b=np.clip(cv2.GaussianBlur(cv2.dilate(a,np.ones((13,13))),(0,0),13)*.75,0,1);A=a+b*(1-a)
    return np.dstack([np.repeat(a[...,None]*255/np.maximum(A,1e-4)[...,None],3,2),A*255]).astype(np.float32)
def emo(k):
    im=Image.new('RGBA',(136,128),(0,0,0,0));ImageDraw.Draw(im).text((0,0),k,font=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf',109),embedded_color=True);b=im.getbbox();return im.crop(b)
@functools.lru_cache(1)
def titulo():
    S=2;im=Image.new('RGBA',(1080*S,330*S),(255,255,255,0));d=ImageDraw.Draw(im);f=F(66*S);y1,y2=95*S,185*S
    d.text((540*S,y1),'SECAR A POCHETE:',(255,)*4,font=f,anchor='mm')
    e=[emo(k).resize((72*S,72*S),3) for k in'✅❌'];g=14*S
    T=['SIM',e[0],'OU NÃO',e[1]];W_=[f.getlength(t) if isinstance(t,str) else 72*S for t in T];x=540*S-(sum(W_)+g*4.5)/2
    for i,(t,w) in enumerate(zip(T,W_)):
        if isinstance(t,str):d.text((x,y2),t,(255,)*4,font=f,anchor='lm')
        else:im.alpha_composite(t,(int(x),y2-36*S))
        x+=w+g*(1.7 if i==1 else 1.4)
    q=np.float32(im.resize((1080,330),1));a=q[...,3]/255;b=np.clip(cv2.GaussianBlur(cv2.dilate(a,np.ones((15,15))),(0,0),17)*.72,0,1);A=a+b*(1-a)
    return np.dstack([q[...,2::-1]*(a/np.maximum(A,1e-4))[...,None],A*255]).astype(np.float32)
@functools.lru_cache(2)
def placa(ok):      # plaquinha redonda com cabo: verde com check / vermelha com X
    S=4;D=290;H=600;c1,c2,ca=((46,160,67),(20,112,44),(17,96,38)) if ok else ((226,52,52),(166,20,26),(142,16,22))
    m=Image.new('L',(D*S,H*S));d=ImageDraw.Draw(m);k=Image.new('L',m.size);dk=ImageDraw.Draw(k);x=D*S/2;dk.rounded_rectangle([x-25*S,240*S,x+25*S,(H-4)*S],24*S,fill=255);d.ellipse([4*S,4*S,(D-4)*S,(D-4)*S],fill=255)
    w=Image.new('L',m.size);dw=ImageDraw.Draw(w);dw.ellipse([19*S,19*S,(D-19)*S,(D-19)*S],outline=255,width=8*S)
    P=[[(88,150),(130,192),(206,106)]] if ok else [[(98,98),(192,192)],[(192,98),(98,192)]]
    for p in P:
        p=[(a*S,b*S) for a,b in p];dw.line(p,fill=255,width=27*S,joint='curve')
        for a,b in p:dw.ellipse([a-13.5*S,b-13.5*S,a+13.5*S,b+13.5*S],fill=255)
    r=lambda q:np.float32(q.resize((D,H),1))[...,None]/255
    m,k,w=r(m),r(k),r(w);Y,X=np.mgrid[0:H,0:D].astype(np.float32);g=np.clip((X*.35+Y)/(D*1.25),0,1)[...,None];bg=lambda c:np.array(c[::-1],np.float32)
    cor=bg(c1)*(1-g)+bg(c2)*g;br=np.exp(-(((X-105)/95)**2+((Y-70)/60)**2))[...,None]*.20;cor=cor*(1-br)+255*br
    cab=bg(ca)*(1.18-.36*np.abs(X-D/2-0)[...,None]/25).clip(.7,1.2);sd=np.clip(1-(Y-D+12)/34,0,1)[...,None]*.45*(Y>D-14)[...,None];cab=cab*(1-sd)
    rgb=cab*(1-m)+cor*m;s=np.roll(cv2.GaussianBlur(w[...,0],(0,0),3),3,0)[...,None]*.3*m;rgb=rgb*(1-s);rgb=rgb*(1-w)+255*w
    return som(rgb.clip(0,255),(np.maximum(m,k)[...,0]*255),op=.42,sg=11,dy=8)
TC=78.92      # instante em que aponta para baixo: card do perfil sobe
@functools.lru_cache(1)
def perfil(L=800):
    m=cv2.imread('card.jpg')[148:791];h=int(m.shape[0]*L/m.shape[1]);m=cv2.resize(m,(L,h),interpolation=3);a=Image.new('L',(L*4,h*4));ImageDraw.Draw(a).rounded_rectangle([0,0,L*4-1,h*4-1],38*4,fill=255);return som(m,np.array(a.resize((L,h),1)),op=.45,sg=16,dy=10,P=60)
def mola(u):return 1-np.exp(-6.2*u)*np.cos(9.2*u)
T0=338
def quadro(i,q):
    t=i/30;j=next((k for k,c in enumerate(C) if c[0]-1e-3<=t<c[2]-1e-3),None)
    if j is None:u=(t-CTA)/(N/30-CTA);z=1.0+.09*u
    else:
        a,r,b,ok=C[j]
        z=1+.03*(t-a)/(r-a) if t<r else 1.085+.03*min(1,(t-r)/3)      # pergunta: aproxima leve; resposta: corte mais perto
    s=1.5*z;cx,cy=600,T0;im=cv2.warpAffine(q,np.float32([[s,0,cx-cx*z],[0,s,cy-cy*z]]),(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    im=cv2.addWeighted(im,1.35,cv2.GaussianBlur(im,(0,0),1.6),-.35,0).astype(np.float32)
    if j is not None:
        put(im,titulo(),540,265)
        if t>=r-.12:
            u=(t-r+.12);e=mola(u/.62);x=235 if ok else 845;sg=1 if ok else -1
            if t>b-.2:e=1-((t-b+.2)/.2)**2
            rot=sg*(6+26*(1-min(e,1.2)))+2.2*np.sin(u*5.5)*np.exp(-u*.5);pl=placa(ok);h,w=pl.shape[:2]
            put(im,pl,x,1275+(1-e)*760,1,rot,(w/2,h-45))
    if t>=TC:put(im,perfil(),540,1425+(1-mola((t-TC)/.62))*760)
    k=max((n for n,(a,_) in enumerate(W) if a-.04<=t),default=None)
    if k is not None:
        a=W[k][0];f=W[k+1][0] if k+1<len(W) else N/30;lim=(C[j][2] if j is not None else 99);ini=(C[j][0] if j is not None else CTA)-.05
        if t<min(f,a+1.15) and ini<=a<lim:put(im,leg(W[k][1]),540,1060,float(np.interp(t-a+.04,[0,.08],[.93,1])))
    return im.clip(0,255).astype(np.uint8)
def run(a,b,snk):
    p=subprocess.Popen(f"ffmpeg -v error -threads 1 -ss {max(0,a/30-.001):.4f} -i src/v.mp4 -frames:v {b-a} -f rawvideo -pix_fmt bgr24 -",shell=True,stdout=-1);ant=None
    for i in range(a,b):
        q=np.frombuffer(p.stdout.read(720*1280*3),np.uint8).reshape(1280,720,3)
        if i%120==0 and ant is not None and np.abs(q.astype(int)-ant).mean()<6:     # quadro-chave com manchas de cor
            y=cv2.cvtColor(q,36).astype(np.float32);d=cv2.cvtColor(ant,36).astype(np.float32)[...,1:]-y[...,1:];y[...,1:]+=cv2.GaussianBlur(d,(0,0),3);q=cv2.cvtColor(np.uint8(y.clip(0,255)+.5),38)
        ant=q;snk(quadro(i,q))
if sys.argv[1]=='t':
    o=[]
    for i in map(int,sys.argv[2:]):run(i,i+1,lambda m:o.append(cv2.resize(m,None,fx=.42,fy=.42,interpolation=3)))
    cv2.imwrite('t.jpg',np.hstack(o))
else:
    c,a,b=map(int,sys.argv[2:5]);e=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset medium -crf 18 -threads 1 -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 p{c}.mp4",shell=True,stdin=-1)
    run(a,b,lambda m:e.stdin.write(m.tobytes()));e.stdin.close();e.wait()
