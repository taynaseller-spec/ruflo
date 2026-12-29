# "Madame x Economica": titulo da categoria, dois cards e o produto de cada uma entrando na fala. fin.py t quadros.. | r parte ini fim
import sys,subprocess,functools,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1);N=739;CT=[0,152,230,316,387,445,528,593,739]
TI=[(0,'Hidratante corporal',880),(5.067,'Anti-idade',560),(10.533,'Antioxidante',660),(14.833,'Hidratante reparador',930)];FIM=19.767
# produto, entra, sai, lado (0 madame / 1 economica)
IT=[('lip',1.02,5.067,0),('cer',3.72,5.067,1),('vic',6.28,10.533,0),('cre',8.92,10.533,1),('ski',11.46,14.833,0),('pri',13.30,14.833,1),('cic',16.66,FIM,0),('der',18.80,FIM,1)]
PF=[(20.30,0),(21.36,1)];AM=22.62      # card do perfil de cada uma; aviaozinho de compartilhar
FA=[(.1,0),(2.54,1),(5.24,0),(7.76,1),(10.74,0),(13.0,1),(15.86,0),(17.7,1),(19.94,0),(21.3,1)]   # de quem ela esta falando
XX=(290,770);YL,YP,YC=1112,1330,1588;YR=1519
PR=dict(lip='233,99',cer='99,99',vic='244,99',cre='149,99',ski='468,99',pri='68,99',cic='78,99',der='65,99')   # Pague Menos, 29/12/2026
HP=318
ALT,XR,YR0=236,545,712;CAB=np.load('cab.npy')
W="""0.05 a;0.40 madame;0.78 passa;1.10 Lipikar;1.54 no;1.72 corpo;2.50 a;2.70 econômica;3.23 vai de;3.80 CeraVe;4.34 intensiva;5.20 a;5.30 madame;5.64 dorme;6.10 com;6.35 retinol;7.00 da;7.23 Vichy;7.72 a;7.91 econômica;8.48 dorme;8.82 com;9.01 Retinal;9.75 da;10.10 Creamy
10.70 a;10.84 vitamina;11.20 C da;11.50 madame;11.96 é da;12.18 SkinCeuticals;12.95 a da;13.35 econômica;13.86 é da;14.27 Principia;14.88 pra;15.05 acalmar;15.42 a;15.60 pele;15.84 a;16.13 madame;16.44 quer;16.76 Cicaplast;17.62 e a;17.98 econômica;18.33 resolve;18.64 com;18.83 Dermovance;19.32 Calm
19.90 a;20.01 madame;20.34 já me;20.71 segue;21.20 e a;21.49 econômica;21.90 também;22.58 e;22.70 ainda;22.99 com as;23.48 amigas"""
Wd=[(float(p.split(' ',1)[0]),p.split(' ',1)[1]) for l in W.split('\n') for p in l.split(';')]+[(24.3,'')]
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
    f=ImageFont.truetype('Mont.ttf',48);f.set_variation_by_axes([800]);w=int(f.getlength(t))+140;im=Image.new('L',(w,200));ImageDraw.Draw(im).text((w/2,100),t,255,font=f,anchor='mm');a=np.float32(im)/255;b=np.clip(cv2.GaussianBlur(cv2.dilate(a,np.ones((13,13))),(0,0),13)*.75,0,1);A=a+b*(1-a);return np.dstack([np.repeat(a[...,None]*255,3,2),A*255]).astype(np.float32)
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

@functools.lru_cache(4)
def titulo(txt):     # padrao do perfil da Cintia: Playfair Display, tarja amarela reta, cantos retos
    S=4;f=ImageFont.truetype('PF.ttf',66*S);w=int(f.getlength(txt)*.96/S)+52;h=92;t=Image.new('L',(int(f.getlength(txt))+8*S,h*S));ImageDraw.Draw(t).text((4*S,h*S*.70),txt,255,font=f,anchor='ls')
    a=cv2.resize(np.array(t),(w-52,h),interpolation=3).astype(np.float32)[...,None]/255;b=np.full((h,w,3),(163,237,245),np.float32);b[:,26:-26]=b[:,26:-26]*(1-a)+14*a;return som(b,np.full((h,w),255,np.uint8),op=.22,sg=8,dy=5)
@functools.lru_cache(9)
def preco(v):
    S=4;f=ImageFont.truetype('Mont.ttf',36*S);f.set_variation_by_axes([800]);g=ImageFont.truetype('Mont.ttf',24*S);g.set_variation_by_axes([700]);a=g.getlength('R$')+7*S;b=f.getlength(v);w=int((a+b)/S)+40;h=54
    im=Image.new('RGB',(w*S,h*S),(255,255,255));d=ImageDraw.Draw(im);y=h*S*.735;d.text((20*S,y),'R$',(90,90,95),font=g,anchor='ls');d.text((20*S+a,y),v,(18,18,22),font=f,anchor='ls')
    m=Image.new('L',(w*S,h*S));ImageDraw.Draw(m).rounded_rectangle([0,0,w*S-1,h*S-1],12*S,fill=255);return som(cv2.resize(np.array(im)[...,::-1],(w,h),interpolation=3),cv2.resize(np.array(m),(w,h),interpolation=3),op=.45,sg=8,dy=5)
@functools.lru_cache(4)
def rot(txt,w,c):    # card de cada uma: cor solida, Montserrat
    S=4;h=82;m=Image.new('L',(w*S,h*S));ImageDraw.Draw(m).rounded_rectangle([0,0,w*S-1,h*S-1],14*S,fill=255);im=Image.new('RGB',(w*S,h*S),c);f=ImageFont.truetype('Mont.ttf',44*S);f.set_variation_by_axes([800]);ImageDraw.Draw(im).text((w*S/2,h*S/2),txt,(255,255,255),font=f,anchor='mm')
    return som(cv2.resize(np.array(im)[...,::-1],(w,h),interpolation=3),cv2.resize(np.array(m),(w,h),interpolation=3),op=.4)
@functools.lru_cache(2)
def perfil():        # foto e @ tirados do print dela; sem numeros inventados
    S=3;w,h=370,330;im=Image.new('RGB',(w*S,h*S),(255,255,255));d=ImageDraw.Draw(im);D=138*S;x=(w*S-D)//2;y=22*S
    av=Image.open('av.png').convert('RGB').resize((D,D),Image.LANCZOS);mk=Image.new('L',(D,D));ImageDraw.Draw(mk).ellipse([0,0,D-1,D-1],fill=255)
    d.ellipse([x-6*S,y-6*S,x+D+6*S,y+D+6*S],fill=(225,227,231));d.ellipse([x-3*S,y-3*S,x+D+3*S,y+D+3*S],fill=(255,255,255));im.paste(av,(x,y),mk)
    f=ImageFont.truetype('Mont.ttf',30*S);f.set_variation_by_axes([700]);f=ImageFont.truetype('Mont.ttf',28*S);f.set_variation_by_axes([700]);L=f.getlength('dracintiacolombino');x0=(w*S-L-34*S)/2;d.text((x0,200*S),'dracintiacolombino',(15,18,22),font=f,anchor='lm')
    cx,cy,R=x0+L+21*S,201*S,13*S;d.polygon([(cx+R*(1 if k%2==0 else .84)*np.cos(k*np.pi/12),cy+R*(1 if k%2==0 else .84)*np.sin(k*np.pi/12)) for k in range(24)],fill=(0,149,246));d.line([(cx-5*S,cy),(cx-1.5*S,cy+4*S),(cx+5.5*S,cy-4*S)],fill=(255,255,255),width=int(2.6*S),joint='curve')
    d.rounded_rectangle([38*S,238*S,(w-38)*S,300*S],14*S,fill=(236,238,241));f=ImageFont.truetype('Mont.ttf',28*S);f.set_variation_by_axes([700]);d.text((w*S/2,269*S),'Seguindo',(15,18,22),font=f,anchor='mm')
    m=Image.new('L',(w*S,h*S));ImageDraw.Draw(m).rounded_rectangle([0,0,w*S-1,h*S-1],30*S,fill=255);return som(cv2.resize(np.array(im)[...,::-1],(w,h),interpolation=3),cv2.resize(np.array(m),(w,h),interpolation=3),op=.4)
@functools.lru_cache(2)
def aviao():
    S=4;w=104;im=Image.new('RGB',(w*S,w*S),(110,20,35));d=ImageDraw.Draw(im);p=lambda *q:[(a*S,b*S) for a,b in q]
    d.line(p((80,26),(22,46),(45,57),(56,81),(80,26)),fill=(255,255,255),width=6*S,joint='curve');d.line(p((45,57),(80,26)),fill=(255,255,255),width=6*S)
    m=Image.new('L',(w*S,w*S));ImageDraw.Draw(m).ellipse([0,0,w*S-1,w*S-1],fill=255);return som(cv2.resize(np.array(im)[...,::-1],(w,w),interpolation=3),cv2.resize(np.array(m),(w,w),interpolation=3),op=.4)
def sobe(im,P,x,y,u):      # entra de baixo com um leve pulo
    if u>=1:return put(im,P,x,y)
    v=eo(u);put(im,P,x,y+70*(1-v),float(np.interp(u,[0,.55,.8,1],[.55,1.07,.985,1])),0,min(1,u*3))
def quadro(i,f):
    t=i/30+.001;k=max(j for j in range(8) if CT[j]<=i);u=(i-CT[k])/(CT[k+1]-CT[k]);H,y0,y1,x0,x1=CAB[k]   # todos os takes com a cabeca do mesmo tamanho e no mesmo lugar (ro.py mede)
    z=ALT/H;y=y0+(y1-y0)*u;x=x0+(x1-x0)*u;tx=min(0,max(1080-720*z,XR-z*x));ty=min(0,max(1920-1280*z,YR0-z*y))
    im=cv2.warpAffine(f,np.float32([[z,0,tx],[0,z,ty]]),(1080,1920),flags=cv2.INTER_CUBIC,borderMode=1).astype(np.float32)
    if t<FIM:
        a,x,w=max(q for q in TI if q[0]<=t);v=eo((t-a)/.22) if a else 1;put(im,titulo(x),540,330,.88+.12*v,0,.25+.75*v)
    fa=max(q for q in FA if q[0]<=t) if t>=.1 else (0,-1)
    for l,(x,w,c) in enumerate((('MADAME',360,(110,20,35)),('ECONÔMICA',400,(54,88,58)))):
        put(im,rot(x,w,c),XX[l],YL,1+(.07*np.sin(np.pi*(t-fa[0])/.3) if fa[1]==l and 0<=t-fa[0]<.3 else 0))
    for n,a,b,l in IT:
        if a<=t<b:sobe(im,prod(n,HP),XX[l],YP,(t-a)/.3)
        if a+.12<=t<b:sobe(im,preco(PR[n]),XX[l],YR,(t-a-.12)/.26)
    for a,l in PF:
        if t>=a:sobe(im,perfil(),XX[l],YP+15,(t-a)/.3)
    if t>=AM:put(im,aviao(),XX[1]+148,YP-112,pop((t-AM)/.26))
    for (a,w),(b,_) in zip(Wd,Wd[1:]):
        if a-.03<=t<b-.03 and w and not any(c/30<=t and a<c/30-.12 for c in CT[1:-1] if c/30<=t):put(im,leg(w),540,YC)
    return im.clip(0,255).astype(np.uint8)
F=np.load('F/v.npy',mmap_mode='r')
def fonte(i):
    f=F[i].copy();q=cv2.imread(f'cl/{i:04d}.png');f[800:1200]=q;return f
def run(a,b,snk):
    for i in range(a,b):
        q=fonte(i)
        if i%120==0 and i and i not in CT:      # quadro-chave com mancha de cor: puxa a cor do anterior
            y=cv2.cvtColor(q,cv2.COLOR_BGR2YCrCb).astype(np.float32);d=cv2.cvtColor(fonte(i-1),cv2.COLOR_BGR2YCrCb).astype(np.float32)[...,1:]-y[...,1:];y[...,1:]+=cv2.GaussianBlur(d,(0,0),3);q=cv2.cvtColor(np.uint8(y.clip(0,255)+.5),cv2.COLOR_YCrCb2BGR)
        snk(quadro(i,q))
if sys.argv[1]=='t':
    o=[]
    for i in map(int,sys.argv[2:]):run(i,i+1,lambda m:o.append(cv2.resize(m,None,fx=.42,fy=.42,interpolation=3)))
    cv2.imwrite('t.jpg',np.hstack(o))
else:
    c,a,b=map(int,sys.argv[2:5]);b=min(b,N);e=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset medium -crf 17 -threads 1 -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 p{c}.mp4",shell=True,stdin=-1)
    run(a,b,lambda m:e.stdin.write(m.tobytes()));e.stdin.close();e.wait()
