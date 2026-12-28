import sys,subprocess,functools,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1);N=846
# nome, entra, resposta (voz), lado (0 compra / 1 lixo), casa
IT=[('isdin',-1,1.38,0,(473,0)),('rosa',1.9,3.22,1,(607,0)),('episol',3.8,4.86,0,(369,0)),('fluido',5.467,6.60,1,(711,0)),('anth',7.267,8.36,0,(265,0)),('vitc',8.833,10.28,1,(815,0)),
('cerave',10.867,11.90,0,(161,0)),('branca',12.567,13.58,1,(919,0)),('vichy',14.067,15.16,0,(473,1)),('gel',15.667,16.88,1,(607,1)),('ollie',17.5,18.44,0,(369,1)),('glow',18.967,20.22,1,(711,1)),('laranja',20.933,22.24,1,(815,1))]
FIM=22.833;YB=(304,452);HP=138;HG=330;PX,PY=540,1432;CY=172;FL=.42
Wd=[(22.86,'e'),(23.02,'já'),(23.48,'me'),(23.68,'segue'),(23.90,'para'),(24.12,'acertar'),(24.48,'no'),(24.63,'protetor'),(24.98,'solar'),(25.24,'e'),(25.50,'já'),(25.68,'compartilha'),(26.03,'com'),(26.15,'aquela'),(26.31,'pessoa'),(26.63,'que'),(26.85,'compra'),(27.06,'pelo'),(27.40,'cheirinho'),(28.0,'')]
def fr(s):f=ImageFont.truetype('Fr.ttf',s);f.set_variation_by_axes([144,900,0,0]);return f
def put(im,P,x,y,s=1,r=0,o=1):
    h,w=P.shape[:2]
    if s<=.02:return
    d=int(np.hypot(h,w)*s/2)+2;x0,y0,x1,y1=max(0,int(x)-d),max(0,int(y)-d),min(1080,int(x)+d),min(1920,int(y)+d)
    M=cv2.getRotationMatrix2D((w/2,h/2),-r,s);M[0,2]+=x-x0-w/2;M[1,2]+=y-y0-h/2
    q=cv2.warpAffine(P,M,(x1-x0,y1-y0),flags=1)*o;R=im[y0:y1,x0:x1];R[:]=R*(1-q[...,3:]/255)+q[...,:3]
def som(rgb,a,p=40,dy=8,sg=10,op=.4):    # rgb BGR, a 0..255 -> premultiplicado com sombra
    rgb=cv2.copyMakeBorder(rgb,p,p,p,p,1).astype(np.float32);a=cv2.copyMakeBorder(a,p,p,p,p,0).astype(np.float32)/255
    s=np.roll(cv2.GaussianBlur(a,(0,0),sg),dy,0)*op;return np.dstack([rgb*a[...,None],(a+s*(1-a))*255]).astype(np.float32)
@functools.lru_cache(9)
def tarja(txt,w,h,c0,c1,size,sk,emo=None,tx=255):   # tarja inclinada com degrade, texto serifado italico
    S=3;W,H=w*S,h*S;m=Image.new('L',(W,H));k=sk*S
    b=Image.new('L',(W-2*0,H));ImageDraw.Draw(b).rounded_rectangle([k,0,W-1-k,H-1],16*S,fill=255)
    m=b.transform((W,H),Image.AFFINE,(1,2*k/H,-k,0,1,0),Image.BICUBIC)
    g=np.linspace(0,1,H)[:,None,None];c=np.array(c0[::-1])*(1-g)+np.array(c1[::-1])*g;rgb=np.repeat(c,W,1).astype(np.float32)
    t=Image.new('L',(W,H));f=fr(size*S);tw=f.getlength(txt);ew=(h*.92*S if emo else 0);gp=10*S if emo else 0;x=(W-tw-ew-gp)/2
    ImageDraw.Draw(t).text((x,H/2+f.getbbox('x',anchor='ls')[1]*-.62),txt,255,font=f,anchor='ls')
    a=np.float32(t)/255;s=np.roll(cv2.GaussianBlur(a,(0,0),3*S),(3*S,1*S),(0,1))*.35
    rgb=rgb*(1-s[...,None]*(tx>99));rgb=rgb*(1-a[...,None])+tx*a[...,None]
    if emo:
        e=Image.open(f'npm/fluent-emoji-3d/package/assets/{emo}.webp').convert('RGBA').resize((int(ew),int(ew)),3);e=np.float32(e);x0,y0=int(x+tw+gp),int((H-ew)/2);R=rgb[y0:y0+int(ew),x0:x0+int(ew)];al=e[...,3:]/255;o=cv2.GaussianBlur(cv2.dilate(e[...,3],cv2.getStructuringElement(2,(19,19))),(0,0),2)[...,None]/255;R[:]=R*(1-o)+255*o;R[:]=R*(1-al)+e[...,2::-1]*al
    return som(cv2.resize(rgb,(w,h),interpolation=3).clip(0,255),cv2.resize(np.array(m),(w,h),interpolation=3))
@functools.lru_cache(40)
def prod(n,H):
    q=cv2.imread(f'ic/{n}.png',-1)
    if 0:
        h,w=q.shape[:2];y0,y1=int(.40*h),int(.51*h);b=q[...,:3];r=np.linspace(0,1,y1-y0)[:,None,None];b[y0:y1]=b[y0-3:y0-2]*(1-r)+b[y1+2:y1+3]*r
        im=Image.fromarray(b[...,::-1].copy());d=ImageDraw.Draw(im);f=ImageFont.truetype('Mont.ttf',int(w*.155));f.set_variation_by_axes([800]);d.text((w*.49,h*.43),'VITAMINA',(214,96,0),font=f,anchor='mm');f=ImageFont.truetype('Mont.ttf',int(w*.42));f.set_variation_by_axes([800]);d.text((w*.49,h*.55),'C',(214,96,0),font=f,anchor='mm');q[...,:3]=np.array(im)[...,::-1]
    q=q.astype(np.float32);a=q[...,3:]/255;q[...,:3]*=a;s=H/q.shape[0];q=cv2.resize(q,None,fx=s,fy=s,interpolation=3 if s<1 else 2).clip(0,255);a=q[...,3]
    return som((q[...,:3]*255/np.maximum(a[...,None],1)).clip(0,255),a,op=.45)
@functools.lru_cache(60)
def leg(t):
    f=ImageFont.truetype('Mont.ttf',50);f.set_variation_by_axes([800]);w=int(f.getlength(t))+140;im=Image.new('L',(w,200));ImageDraw.Draw(im).text((w/2,100),t,255,font=f,anchor='mm');a=np.float32(im)/255;b=np.clip(cv2.GaussianBlur(cv2.dilate(a,np.ones((13,13))),(0,0),13)*.75,0,1);A=a+b*(1-a);return np.dstack([np.repeat(a[...,None]*255,3,2),A*255]).astype(np.float32)
@functools.lru_cache(1)
def linha():
    m=Image.new('L',(40*4,410*4));d=ImageDraw.Draw(m)
    for y in range(4,390,46):d.rounded_rectangle([15*4,y*4,25*4,(y+30)*4],20,fill=255)
    a=cv2.resize(np.array(m),(40,410),interpolation=3);return som(np.full((410,40,3),255,np.uint8),a,op=.35,sg=5,dy=3)
eo=lambda u:1-(1-min(max(u,0),1))**3
def pop(u):return float(np.interp(u,[0,.45,.7,1],[.2,1.1,.97,1]))
def pulso(t,L,z):    # card da um pulinho quando recebe o produto
    for x in L:
        if 0<=t-x<.26:return 1+z*np.sin(np.pi*(t-x)/.26)
    return 1
CH=[[a+FL for _,_,a,l,_ in IT if l==s] for s in (0,1)]
def quadro(i,f):
    t=i/30+.001;f=f[:,::-1]                  # espelha: "compra" aponta para a esquerda, "lixo" para a direita
    if t>=FIM:
        z=1.10+.07*(t-FIM)/2.42 if t<25.24 else 1.30-.05*(t-25.24)/2.8
        M=np.float32([[z,0,540-540*z],[0,z,760-690*z]]);M[1,2]=min(M[1,2],0);im=cv2.warpAffine(f,M,(1080,1920),flags=2,borderMode=1).astype(np.float32)
        for (a,w),(b,_) in zip(Wd,Wd[1:]):
            if a<=t<b and w:put(im,leg(w),540,1240)
        return im.clip(0,255).astype(np.uint8)
    im=f.astype(np.float32)
    put(im,tarja('Escolha o certo',560,98,(253,250,205),(250,245,174),64,10,None,22),540,1121,.7,-2)
    put(im,tarja('Saiba o que evitar',760,112,(250,245,174),(246,238,150),78,12,None,22),540,1192,.7,-2)
    put(im,linha(),540,324)
    put(im,tarja('Compra',410,108,(58,214,52),(16,170,28),66,0,'1f4b8'),315,CY,pulso(t,CH[0],.07))
    put(im,tarja('Lixo',410,108,(246,44,44),(206,8,14),66,0,'1f5d1-fe0f'),765,CY,pulso(t,CH[1],.07))
    for n,e,a,l,(x,r) in IT:
        if t<e:continue
        u=(t-a)/FL
        if u>=1:put(im,prod(n,HP),x,YB[r],1);continue
        if u<=0:put(im,prod(n,HG),PX,PY,pop((t-e)/.2) if e>=0 else 1)
        else:
            v=u*u*(3-2*u);cx=970 if l else 110;c=((1-v)**3,3*v*(1-v)**2,3*v*v*(1-v),v**3)     # sobe pela lateral, sem passar no rosto
            put(im,prod(n,HG),c[0]*PX+(c[1]+c[2])*cx+c[3]*x,c[0]*PY+c[1]*1230+c[2]*620+c[3]*YB[r],1+(HP/HG-1)*min(1,v*1.35),(12 if l else -12)*np.sin(np.pi*v))
    return im.clip(0,255).astype(np.uint8)
def run(a,b,snk):
    p=subprocess.Popen(f"ffmpeg -v error -threads 1 -ss {max(0,a/30-.001):.4f} -i src/v.mov -frames:v {b-a} -f rawvideo -pix_fmt bgr24 -",shell=True,stdout=-1)
    ant=None
    for i in range(a,b):
        q=np.frombuffer(p.stdout.read(1080*1920*3),np.uint8).reshape(1920,1080,3)
        if i%120==0 and ant is not None:      # quadro-chave do original vem com manchas de cor: puxa a cor do quadro anterior
            y=cv2.cvtColor(q,cv2.COLOR_BGR2YCrCb).astype(np.float32);d=cv2.cvtColor(ant,cv2.COLOR_BGR2YCrCb).astype(np.float32)[...,1:]-y[...,1:]
            y[...,1:]+=cv2.GaussianBlur(d,(0,0),4);q=cv2.cvtColor(np.uint8(y.clip(0,255)+.5),cv2.COLOR_YCrCb2BGR)
        ant=q;snk(quadro(i,q))
if sys.argv[1]=='t':
    o=[]
    for i in map(int,sys.argv[2:]):run(i,i+1,lambda m:o.append(cv2.resize(m,None,fx=.42,fy=.42,interpolation=3)))
    cv2.imwrite('t.jpg',np.hstack(o))
else:
    c,a,b=map(int,sys.argv[2:5]);b=min(b,N);e=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset medium -crf 17 -threads 1 -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 p{c}.mp4",shell=True,stdin=-1)
    run(a,b,lambda m:e.stdin.write(m.tobytes()));e.stdin.close();e.wait()
