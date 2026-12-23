import cv2,numpy as np,json,subprocess,sys,os,functools
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1);W,H,N=1080,1920,1317
ez=lambda t:(lambda t:t*t*(3-2*t))(min(1,max(0,t)));out=lambda t:1-(1-min(1,max(0,t)))**3
# trechos: ini,fim,zoom ini,zoom fim,desce(px),ancora y
T=[0,78,160,255,344,511,621,715,784,912,987,1031,1172,1317]          # cortes de tomada (a marca troca junto com o corte)
SEG=[(a,b,*((1.04,1.15) if k%2==0 else (1.15,1.04)),72,545) for k,(a,b) in enumerate(zip(T,T[1:]))]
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
PR={k+str(n):cv2.imread(f'pr/{k}{n}.png',-1).astype(np.float32) for k in('boj','cos','med','anu','rou') for n in(1,2,3)}
def prod(im,k,cx,by,hh,i,i0,i1):
    sc=hh/PR[k].shape[0]
    t=1. if i0<=0 else out((i-i0+1)/12)
    if i<i0 or i>=i1 or t<=0:return
    p=PR[k];s=sc*(.86+.14*t);h,w=p.shape[:2];M=np.float32([[s,0,60],[0,s,60]]);sz=(int(w*sc)+120,int(h*sc)+120)
    dy=26*(1-t)+4*np.sin((i-i0)/22);M[0,2]+=w*(sc-s)/2;M[1,2]+=h*(sc-s)+dy%1
    q=p.copy();q[...,:3]*=q[...,3:]/255;r=cv2.warpAffine(cv2.GaussianBlur(q,(0,0),.35/sc),M,sz,flags=1);al=r[...,3]/255;c=r[...,:3]/np.maximum(al,1e-3)[...,None]
    sh=cv2.GaussianBlur(al,(0,0),15)*.42*t;X,Y=cx-w*sc/2-60,by-h*sc-60+np.floor(dy);put(im,np.zeros(c.shape,np.float32)+(24,20,24),sh,X,Y+12);put(im,np.clip(c,0,255),al*t,X,Y)
yy=np.arange(H,dtype=np.float32);xx=np.arange(W,dtype=np.float32)
def warp(f,z,D,ay,ax=560):   # desce o quadro esticando so o teto, depois zoom
    Y=ay+(yy-ay)/z;X=ax+(xx-ax)/z;T=D+240.
    S=np.where(Y>T,Y-D,Y*(T-D)/T) if D>0 else Y
    if D>0:  # suaviza a emenda
        S=np.interp(Y,yy,cv2.GaussianBlur(np.where(yy>T,yy-D,yy*(T-D)/T)[:,None].astype(np.float32),(1,0+121),22)[:,0]);S=np.where(Y>T+70,Y-D,S)
    k=f.shape[1]/W;return cv2.remap(f,np.float32(np.repeat(((X+.5)*k-.5)[None],H,0)),np.float32(np.repeat(((S+.5)*k-.5)[:,None],W,1)),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
words=json.load(open('in_w.json'));HIDE=[(0,1.38),(7.3,8.7),(9.2,9.95),(16.15,18.0),(22.5,24.6),(29.5,31.65),(38.5,39.2)]   # some quando o nome ou a nota estao na tela
# marca: ini, fim, nome, nota, quando ela diz "nota" (s), produtos (id, centro x, altura)
B=[(0,255,('Beauty','of Joseon'),4.5,7.55,(('boj1',178,222),('boj2',292,186),('boj3',398,214))),
(255,511,('COSRX',),4.5,16.0,(('cos1',160,226),('cos2',285,112),('cos3',410,204))),
(511,715,('Medicube',),1.5,22.8,(('med1',160,222),('med2',285,118),('med3',408,196))),
(715,912,('Anua',),2.0,29.5,(('anu1',168,226),('anu2',285,186),('anu3',402,186))),
(912,1172,('Round Lab',),3.0,38.35,(('rou1',160,222),('rou2',285,112),('rou3',408,200)))]
IN={0:0,255:278,511:514,715:720,912:916}                               # entra quando ela fala o nome
def stars(im,x,y,v,t,r=19,gap=48):                                      # 5 estrelas brancas: apagadas ate a nota, depois preenchem
    S=4;w,h=int(gap*5+20),60;m=np.zeros((h*S,w*S),np.uint8)
    for q in range(5):
        P=[((10+gap*q+gap/2+(r if e%2==0 else r*.45)*np.sin(e*np.pi/5))*S,(h/2-(r if e%2==0 else r*.45)*np.cos(e*np.pi/5))*S) for e in range(10)];cv2.fillPoly(m,[np.int32(P)],255,cv2.LINE_AA)
    a=cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255;x0=x-10;f=(np.arange(w)<10+gap*v)[None]*1.
    put(im,np.zeros((h,w,3),np.float32)+(16,14,18),cv2.GaussianBlur(a,(0,0),6)*.45,x0,y-h//2+2);put(im,np.zeros((h,w,3),np.float32)+255,a*(.38+.62*f),x0,y-h//2)
def cap(im,i,y):
    t=i/30+.001
    if any(a<=t<b for a,b in HIDE):return
    for q,w in enumerate(words):
        e=words[q+1]['s'] if q+1<len(words) else w['e']+.5
        if e-w['e']>.55:e=w['e']+.25
        if w['s']<=t<e: text(im,((w['w'].lower().strip('.,;:!?'),48,800),),540,y,sig=13,dk=.6);return
yv=np.clip(1-yy/760,0,1)[:,None,None]
nt=lambda v:f'{v:.1f}'.replace('.',',')
def frame(i,f,a=None,fg=None):
    s=next(s for s in SEG if s[0]<=i<s[1]);u=(i-s[0])/(s[1]-s[0]);z=s[2]+(s[3]-s[2])*(.5*u+.5*ez(u))
    im=warp(f,z,s[4],s[5]).astype(np.float32);im*=1-.42*yv
    text(im,(('skincare coreano, nota de 0 a 5',34,560),),540,196,sig=14,dk=.4)
    for i0,i1,nm,v,tn,P in B:
        k0=IN[i0]
        if not k0<=i<i1:continue
        for q,(k,x,h) in enumerate(P):prod(im,k,x,478,h,i,k0+(3*q if i0 else 0),i1)
        t=1. if i0==0 else out((i-k0-3)/10)
        if t<=0:continue
        dx=16*(1-t);two=len(nm)>1;text(im,tuple((l,56 if two else 66,800) for l in nm),530+dx,320 if two else 340,'l',t,dk=.5)
        g=ez((i/30-tn)/.35);stars(im,526+dx,432,v*g,t)
        if g>0:text(im,((nt(v),54,800),),800,430+10*(1-g),'l',min(1,g*1.6),dk=.45)
    if i>=1172:
        for q,((_,_,nm,v,_,_),(k,h)) in enumerate(zip(B,(('boj1',178),('cos2',100),('med1',178),('anu2',160),('rou1',178)))):
            i0=1178+5*q;x=190+175*q;prod(im,k,x,405,h,i,i0,1400);t=out((i-i0-4)/10)
            if i>i0+4:text(im,((nt(v),46,800),),x,456,k=t,dk=.5)
    cap(im,i,1330);return im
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
    c,a0,b0=map(int,sys.argv[2:5]);e=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset medium -crf 16 -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709 pt{c}.mp4",shell=True,stdin=-1)
    run(a0,b0,lambda i,m:e.stdin.write(m.tobytes()));e.stdin.close();e.wait()
