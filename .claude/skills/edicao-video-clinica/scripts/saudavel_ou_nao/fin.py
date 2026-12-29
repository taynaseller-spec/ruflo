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
    f=F(48);w=int(f.getlength(t))+140;im=Image.new('L',(w,200));ImageDraw.Draw(im).text((w/2,100),t,255,font=f,anchor='mm');a=np.float32(im)/255;b=np.clip(cv2.GaussianBlur(cv2.dilate(a,np.ones((13,13))),(0,0),13)*.75,0,1);A=a+b*(1-a)
    return np.dstack([np.repeat(a[...,None]*255/np.maximum(A,1e-4)[...,None],3,2),A*255]).astype(np.float32)
@functools.lru_cache(4)
def sinal(ok):
    S=3;w,h=372,118;c1,c2=((24,168,60),(12,128,42)) if ok else ((232,44,44),(186,18,26));tx='SAUDÁVEL' if ok else 'NÃO É?'
    a=Image.new('L',(w*S,h*S));ImageDraw.Draw(a).rounded_rectangle([0,0,w*S-1,h*S-1],30*S,fill=255);t=Image.new('L',a.size);ImageDraw.Draw(t).text((w*S/2,h*S/2),tx,255,font=F(54*S),anchor='mm')
    r=lambda q:np.float32(q.resize((w,h),1));g=(np.mgrid[0:h,0:w][0]/h)[...,None];bg=np.array(c1[::-1],np.float32)*(1-g)+np.array(c2[::-1],np.float32)*g;t=r(t)[...,None]/255
    return som(bg*(1-t)+255*t,r(a),op=.38,sg=12,dy=7)
def brilho(im,cx,cy,ok,f):
    if f<.02:return
    g=np.zeros((150,240),np.float32);cv2.rectangle(g,(74,54),(166,96),1,-1);g=cv2.GaussianBlur(g,(0,0),13);g=cv2.resize(g,(960,600))[...,None]*f*.85;x,y=int(cx)-480,int(cy)-300
    x0,y0=max(x,0),max(y,0);x1,y1=min(x+960,1080),min(y+600,1920);g=g[y0-y:y1-y,x0-x:x1-x];D=im[y0:y1,x0:x1];c=np.array((90,235,120) if ok else (90,90,255),np.float32);D[:]=D*(1-g)+c*g
@functools.lru_cache(None)
def item(nm):
    m=cv2.imread(f'ic/{nm}.png',-1);W,H=TAM.get(nm,(236,186));k=2*min(W/m.shape[1],H/m.shape[0]);m=m.astype(np.float32);m[...,:3]*=m[...,3:]/255;m=cv2.resize(m,None,fx=k,fy=k,interpolation=3 if k<1 else 2);A=m[...,3:];m[...,:3]/=np.maximum(A/255,1e-3)
    return som(m[...,:3].clip(0,255),A[...,0].clip(0,255),op=.45,sg=16,dy=12,P=70)
TAM={'bombons':(218,190),'turma':(222,182),'bolao':(214,190),'barra':(216,190)}
@functools.lru_cache(1)
def perfil(L=800):
    m=cv2.imread('src/card.jpg')[126:771];h=int(m.shape[0]*L/m.shape[1]);m=cv2.resize(m,(L,h),interpolation=3);a=Image.new('L',(L*4,h*4));ImageDraw.Draw(a).rounded_rectangle([0,0,L*4-1,h*4-1],38*4,fill=255);return som(m,np.array(a.resize((L,h),1)),op=.45,sg=16,dy=10,P=60)
def mola(u):return 1-np.exp(-6.2*u)*np.cos(9.2*u) if u>0 else 0
def ease(u):u=min(max(u,0),1);return u*u*(3-2*u)
YS=[418,628,838,1048]
def quadro(i,q):
    t=i/30;j=next((k for k,c in enumerate(S) if c[0]-1e-3<=t<c[1]-1e-3),None);c=next(k for k in range(9) if CUT[k]<=i<CUT[k+1]);fx,fy=ROSTO[c]
    if j is None:z=1+.07*ease((t-CTA)/1.6)
    else:a,b,r,ok=S[j];z=1+.03*(t-a)/(b-a)+.045*ease((t-r+.05)/.22)
    s=1.70*z;tx=min(0,540-s*fx);ty=max(1920-1280*s,min(0,790-s*fy))
    im=cv2.warpAffine(q,np.float32([[s,0,tx],[0,s,ty]]),(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);im=cv2.addWeighted(im,1.35,cv2.GaussianBlur(im,(0,0),1.7),-.35,0).astype(np.float32)
    if j is not None:
        for ok_,x in((1,300),(0,780)):
            e=0
            if ok==ok_ and t>=r-.04:e=min(1,(t-r+.04)/.12)*(1 if t<b-.2 else max(0,(b-t)/.2))
            brilho(im,x,236,ok_,e);put(im,sinal(ok_),x,236,1+.09*e+.05*e*np.sin((t-r)*14)*np.exp(-(t-r)*4))
        put(im,leg('ou'),540,234,.86)
        for k,(nm,ti,ok_) in enumerate(ITENS):
            if t<ti-.10:continue
            u=(t-ti+.10)/.55;e=mola(u);x0=222 if ok_ else 858;x=x0+(1-e)*(-330 if ok_ else 330);k2=.5*(.8+.2*e)
            if k==j and t>=r:k2*=1+.10*np.sin(min(1,(t-r)/.35)*np.pi)
            put(im,item(nm),x,YS[k//2],k2,(1-e)*(-12 if ok_ else 12))
    if t>=TC:put(im,perfil(),540,1450+(1-mola((t-TC)/.62))*760)
    k=max((n for n,(a_,_) in enumerate(W) if a_-.04<=t),default=None)
    if k is not None:
        a_=W[k][0];f=W[k+1][0]-.04 if k+1<len(W) else N/30;ini=(S[j][0] if j is not None else CTA)-.06
        if t<min(f,a_+1.1) and a_>=ini:
            L_=leg(W[k][1]);put(im,L_,540,1192 if j is not None else 1135,min(1,560/(L_.shape[1]-140))*float(np.interp(t-a_+.04,[0,.08],[.93,1])))
    return im.clip(0,255).astype(np.uint8)
def run(a,b,snk):
    p=subprocess.Popen(f"ffmpeg -v error -threads 1 -ss {max(0,a/30-.001):.4f} -i src/v.mp4 -frames:v {b-a} -f rawvideo -pix_fmt bgr24 -",shell=True,stdout=-1);ant=None
    for i in range(a,b):
        q=np.frombuffer(p.stdout.read(720*1280*3),np.uint8).reshape(1280,720,3)
        if False and ant is not None and np.abs(q.astype(int)-ant).mean()<6:     # quadro-chave com manchas de cor
            y=cv2.cvtColor(q,36).astype(np.float32);d=cv2.cvtColor(ant,36).astype(np.float32)[...,1:]-y[...,1:];y[...,1:]+=cv2.GaussianBlur(d,(0,0),3);q=cv2.cvtColor(np.uint8(y.clip(0,255)+.5),38)
        ant=q;snk(quadro(i,q))
if sys.argv[1]=='t':
    o=[]
    for i in map(int,sys.argv[2:]):run(i,i+1,lambda m:o.append(cv2.resize(m,None,fx=.42,fy=.42,interpolation=3)))
    cv2.imwrite('t.jpg',np.hstack(o))
else:
    c,a,b=map(int,sys.argv[2:5]);e=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset medium -crf 18 -threads 1 -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 p{c}.mp4",shell=True,stdin=-1)
    run(a,b,lambda m:e.stdin.write(m.tobytes()));e.stdin.close();e.wait()
