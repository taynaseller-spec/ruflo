import cv2,numpy as np,json,subprocess,sys,os,functools
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1);W,H,N=1080,1920,1317
ez=lambda t:(lambda t:t*t*(3-2*t))(min(1,max(0,t)));out=lambda t:1-(1-min(1,max(0,t)))**3
# trechos: ini,fim,zoom ini,zoom fim,desce(px),ancora y
T=[0,78,160,255,344,511,621,715,784,912,987,1031,1172,1317]          # cortes de tomada (a marca troca junto com o corte)
SEG=[(a,b,*((1.26,1.36) if k%2==0 else (1.36,1.26)),0,0) for k,(a,b) in enumerate(zip(T,T[1:]))]
F=lambda s,w:(lambda f:(f.set_variation_by_axes([w]),f)[1])(ImageFont.truetype('fonts/Mont.ttf',s))
@functools.lru_cache(200)
def txt(lines,al='c',sig=16,dk=.62):
    f=[(t,F(s,w)) for t,s,w in lines];ws=[g.getlength(t) for t,g in f];w=int(max(ws))+160;h=int(sum(s*1.16 for _,s,_ in lines))+160
    im=Image.new('L',(w,h));d=ImageDraw.Draw(im);y=80
    for (t,g),l,(_,s,_) in zip(f,ws,lines): d.text(((w-l)/2 if al=='c' else 80,y),t,255,font=g);y+=s*1.16
    a=np.float32(im)/255;b=cv2.GaussianBlur(cv2.dilate(a,np.ones((13,13))),(0,0),sig);return a,np.clip(b*dk,0,1)
def put(im,rgb,al,x,y):   # alpha blend com recorte
    h,w=al.shape;x,y=int(round(x)),int(round(y));a,b=max(0,-x),max(0,-y);c,d=min(w,W-x),min(h,H-y)
    if c<=a or d<=b:return
    R=im[y+b:y+d,x+a:x+c];A=al[b:d,a:c,None];R[:]=R*(1-A)+(rgb[b:d,a:c] if hasattr(rgb,'shape') else rgb)*A
def text(im,lines,cx,cy,al='c',k=1,**kw):
    a,b=txt(lines,al,**kw);h,w=a.shape;x=cx-w/2 if al=='c' else cx-80;y=cy-h/2;put(im,np.float32([18,14,16]),b*k,np.floor(x),np.floor(y)) if 0 else put(im,np.zeros((h,w,3),np.float32)+(16,14,18),b*k,x,y);put(im,np.zeros((h,w,3),np.float32)+255,a*k,x,y)
PR={os.path.basename(p)[:-4]:cv2.imread(p,-1).astype(np.float32) for p in __import__('glob').glob('pr/*.png')}
CW,CH,CX0,CY0=912,452,84,1212            # cartao branco
def rr(w,h,r,S=4):
    m=np.zeros((h*S,w*S),np.uint8);r*=S;cv2.rectangle(m,(r,0),(w*S-r-1,h*S),255,-1);cv2.rectangle(m,(0,r),(w*S,h*S-r-1),255,-1)
    for x in(r,w*S-r-1):
        for y in(r,h*S-r-1):cv2.circle(m,(x,y),r,255,-1)
    return cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255
@functools.lru_cache(20)
def card(nome,P):                          # cartao com margem de 60: imagem e alfa
    w,h=CW+120,CH+160;im=np.full((h,w,3),(250,251,252),np.float32);a=np.zeros((h,w),np.float32);a[100:100+CH,60:60+CW]=rr(CW,CH,54)
    sh=cv2.GaussianBlur(a,(0,0),18)*.34
    for k,cx,by,hh in P:
        p=PR[k];sc=hh/p.shape[0];q=p.copy();q[...,:3]*=q[...,3:]/255
        r=cv2.resize(q,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA);al=r[...,3]/255;c=r[...,:3]/np.maximum(al,1e-3)[...,None]
        e=cv2.copyMakeBorder(al,40,40,40,40,cv2.BORDER_CONSTANT);b=cv2.GaussianBlur(e,(0,0),9)*.22
        X,Y=60+cx-al.shape[1]/2,100+by-al.shape[0];pt(im,np.zeros(b.shape+(3,),np.float32)+(70,66,70),b,X-40,Y-34);pt(im,np.clip(c,0,255),al,X,Y)
    f=F(44,700);tw=int(f.getlength(nome))+64;pill=np.zeros((h,w),np.float32);x0=(w-tw)//2;pill[62:62+76,x0:x0+tw]=rr(tw,76,22)
    t=Image.new('L',(w,h));ImageDraw.Draw(t).text((w/2,99),nome,255,font=f,anchor='mm');t=np.float32(t)/255
    ps=cv2.GaussianBlur(pill,(0,0),7)*.16*(1-pill);im=im*(1-ps[...,None]);im=im*(1-pill[...,None])+255*pill[...,None];im=im*(1-t[...,None])+np.float32([34,28,30])*t[...,None]
    return im,np.maximum(a,pill),sh,np.clip(a-pill,0,1)
def pt(im,rgb,al,x,y):
    x,y=int(round(x)),int(round(y));h,w=al.shape;a,b=max(0,-x),max(0,-y);c,d=min(w,im.shape[1]-x),min(h,im.shape[0]-y)
    R=im[y+b:y+d,x+a:x+c];A=al[b:d,a:c,None];R[:]=R*(1-A)+rgb[b:d,a:c]*A
@functools.lru_cache(20)
def nota(v):                               # estrela amarela + numero branco com contorno
    S=3;w,h=560,240;m=np.zeros((h*S,w*S),np.uint8);n=nt(v);f=F(150*S,800);tw=f.getlength(n)/S;x0=(w-(176+26+tw))/2;R=92
    P=[((x0+88+(R if e%2==0 else R*.46)*np.sin(e*np.pi/5))*S,(h/2+4-(R if e%2==0 else R*.46)*np.cos(e*np.pi/5))*S) for e in range(10)]
    cv2.fillPoly(m,[np.int32(P)],255,cv2.LINE_AA);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(19,19)))
    t=Image.new('L',(w*S,h*S));ImageDraw.Draw(t).text(((x0+202)*S,h*S/2),n,255,font=f,anchor='lm');t=np.array(t);o=cv2.dilate(t,cv2.getStructuringElement(2,(16*S+1,16*S+1)))
    m,t,o=[cv2.resize(q,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255 for q in(m,t,o)]
    a=np.maximum(m,o);c=np.zeros((h,w,3),np.float32)+(38,200,250);c=c*(1-o[...,None])+np.float32([24,20,22])*o[...,None];c=c*(1-t[...,None])+255*t[...,None];return c,a
def scl(c,a,k):
    h,w=a.shape;M=np.float32([[k,0,w/2*(1-k)],[0,k,h/2*(1-k)]]);r=cv2.warpAffine(np.dstack([c*a[...,None],a]),M,(w,h));return r[...,:3]/np.maximum(r[...,3:],1e-3),r[...,3]
yy=np.arange(H,dtype=np.float32);xx=np.arange(W,dtype=np.float32)
def warp(f,z,D,off,ax=560):   # desce o quadro esticando so o teto, depois zoom
    Y=yy*1.;X=xx*1.;T=D+240.   # topo do cabelo (470) sempre em y=118
    S=np.where(Y>T,Y-D,Y*(T-D)/T) if D>0 else Y
    if D>0:  # suaviza a emenda
        S=np.interp(Y,yy,cv2.GaussianBlur(np.where(yy>T,yy-D,yy*(T-D)/T)[:,None].astype(np.float32),(1,0+121),22)[:,0]);S=np.where(Y>T+70,Y-D,S)
    k=f.shape[1]/W;return cv2.remap(f,np.float32(np.repeat(((X+.5)*k-.5)[None],H,0)),np.float32(np.repeat(((S+.5)*k-.5)[:,None],W,1)),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
words=json.load(open('in_w.json'));HIDE=[(0,1.38),(7.55,8.7),(9.2,9.95),(16.0,18.0),(22.8,24.6),(29.55,31.65),(38.4,39.27)]   # some quando o nome ou a nota estao na tela
# marca: ini, fim, nome, nota, quando ela diz a nota (s), produtos (id, centro x, base y, altura) dentro do cartao
B=[(0,255,'Beauty of Joseon',4.5,7.62,(('boj4',92,422,318),('boj5',214,422,318),('boj1',330,422,296),('boj3',434,422,300),('boj2',545,422,218),('boj6',745,422,196))),
(255,511,'COSRX',4.5,16.05,(('cos1',140,422,322),('cos3',300,422,300),('cos2',515,422,158),('cos4',760,422,158))),
(511,715,'Medicube',1.5,22.85,(('med1',98,422,312),('med4',230,422,290),('med3',357,422,252),('med2',514,422,162),('med5',664,422,246),('med6',800,422,120))),
(715,912,'Anua',2.0,29.6,(('anu1',110,422,322),('anu4',262,422,310),('anu6',420,422,310),('anu2',595,422,268),('anu3',770,422,268))),
(912,1172,'Round Lab',3.0,38.4,(('rou4',110,422,322),('rou1',270,422,296),('rou5',428,422,284),('rou3',578,422,240),('rou2',765,422,164)))]
IN={0:0,255:276,511:512,715:718,912:915}
FIM=(('boj1',115,250),('cos2',290,122),('med1',468,250),('anu2',640,226),('rou1',800,244))
def cap(im,i,y):
    t=i/30+.001
    if any(a<=t<b for a,b in HIDE):return
    for q,w in enumerate(words):
        e=words[q+1]['s'] if q+1<len(words) else w['e']+.5
        if e-w['e']>.55:e=w['e']+.25
        if w['s']<=t<e: text(im,((w['w'].lower().strip('.,;:!?'),48,800),),540,y,sig=13,dk=.82);return
nt=lambda v:f'{v:.1f}'.replace('.',',')
K=.88;TY=1262;OX,OY=(W-CW*K)/2-60*K,TY-100*K       # cartao em cima, 80%
@functools.lru_cache(20)
def cardk(nome,P):
    q=lambda m:cv2.resize(m,None,fx=K,fy=K,interpolation=cv2.INTER_AREA)
    c,a,sh,b=card(nome,P);return q(c*a[...,None])/np.maximum(q(a),1e-3)[...,None],q(a),q(sh),q(b)
@functools.lru_cache(1)
def titulo():                              # duas tarjas amarelo-claro, canto reto, serifa estreita (padrao do perfil dela)
    f=ImageFont.truetype('fonts/SourceSerif600.woff',92*3);Q=.81;L=('Nota pro','skincare coreano');bh=104;gap=13;P=24;w=1000;h=2*bh+gap+80
    a=np.zeros((h,w),np.float32);m=np.zeros((h,w),np.float32)
    for n,t in enumerate(L):
        l,_,r_,_=f.getbbox(t);im=Image.new('L',(r_-l+60,bh*3));ImageDraw.Draw(im).text((30-l,bh*3*.715),t,255,font=f,anchor='ls')
        t2=cv2.resize(np.array(im),(int(im.size[0]*Q/3),bh),interpolation=cv2.INTER_AREA).astype(np.float32)/255;tw=t2.shape[1];bw=tw+2*P-16;y=40+n*(bh+gap)
        x=(w-bw)//2;a[y:y+bh,x:x+bw]=1;x=(w-tw)//2;m[y:y+bh,x:x+tw]=t2
    m=m[...,None];return np.float32([174,245,250])*(1-m)+np.float32([12,10,10])*m,a,cv2.GaussianBlur(a,(0,0),10)*.12
def frame(i,f,a=None,fg=None):
    s=next(s for s in SEG if s[0]<=i<s[1]);u=(i-s[0])/(s[1]-s[0]);z=s[2]+(s[3]-s[2])*(.5*u+.5*ez(u))
    im=warp(f,1.,0,0).astype(np.float32)
    if i>=1172:return im          # 'e ja me segue': tela limpa
    c,a,sh=titulo();x=(W-a.shape[1])/2;put(im,np.zeros(c.shape,np.float32)+(20,16,18),sh*(1-a),x,142+3);put(im,c,a,x,142)
    for i0,i1,nm,v,tn,P in B:
        k0=IN[i0]
        if not k0<=i<i1+7:continue
        e=(out((i-k0+(6 if i0==0 else 1))/13)-1)*1060;e+=ez((i-i1+1)/8)*1060 if i>=i1-1 and i1<1172 else 0   # entra pela esquerda, sai pela direita
        if i1==1172 and i>=i1:continue
        c,a,sh,body=cardk(nm,P);X=OX+e;Y=OY;put(im,np.zeros(c.shape,np.float32)+(20,16,18),sh*(1-a),X,Y+8);g=ez((i/30-tn)/.2)
        if g>0:c=c*(1-.58*g*body[...,None])+252*.58*g*body[...,None]                                        # produtos clareiam para a nota ficar limpa
        put(im,c,a,X,Y)
        if g>0:
            q=(i/30-tn)/.3;k=.6+.4*out(q)+.08*np.sin(np.pi*min(1,max(0,q)));nc,na=scl(*nota(v),k*.92);put(im,nc,na*g,540-280+e,TY+CH*K/2-112)
    if i>=1172:
        c,a,sh,_=cardk('minhas notas',tuple((k,x,330,h) for k,x,h in FIM));e=(out((i-1171)/13)-1)*1060;X=OX+e;Y=OY;put(im,np.zeros(c.shape,np.float32)+(20,16,18),sh*(1-a),X,Y+8);put(im,c,a,X,Y)
        for (_,_,_,v,_,_),(k,x,h) in zip(B,FIM):
            m=Image.new('L',(140,70));ImageDraw.Draw(m).text((70,35),nt(v),255,font=F(42,800),anchor='mm');m=np.float32(m)/255;put(im,np.zeros((70,140,3),np.float32)+(34,28,30),m,OX+(60+x)*K-70+e,TY+385*K-35)
    cap(im,i,1090);return im
def run(a0,b0,snk):
    p=subprocess.Popen(f"ffmpeg -v error -threads 1 -ss {max(0,a0/30-.001):.4f} -i in.mp4 -frames:v {b0-a0} -f rawvideo -pix_fmt bgr24 -",shell=True,stdout=-1)
    for i in range(a0,b0):
        f=np.frombuffer(p.stdout.read(1280*720*3),np.uint8).reshape(1280,720,3);a=fg=None
        if 0:a=cv2.imread(f'mt/a{i:04d}.png',0).astype(np.float32);fg=cv2.imread(f'mt/f{i:04d}.jpg').astype(np.float32)
        snk(i,np.clip(frame(i,f,a,fg),0,255).astype(np.uint8))
if sys.argv[1]=='t':
    o=[]
    for i in map(int,sys.argv[3:]):run(i,i+1,lambda i,m:o.append(cv2.resize(m,None,fx=.35,fy=.35,interpolation=3)))
    cv2.imwrite(sys.argv[2],np.hstack(o))
else:
    c,a0,b0=map(int,sys.argv[2:5]);e=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset medium -crf 16 -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709 pC{c}.mp4",shell=True,stdin=-1)
    run(a0,b0,lambda i,m:e.stdin.write(m.tobytes()));e.stdin.close();e.wait()
