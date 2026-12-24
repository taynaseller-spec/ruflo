import sys,json,subprocess,functools,numpy as np,cv2,glob
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1);W=json.load(open('words.json'));N=2985
Lk=lambda w:w['w'].lower().strip('.,;:?!')
NOME=('oswaldo','carius')      # nome da pessoa com inicial maiuscula na legenda
Lg=lambda w:Lk(w).capitalize() if Lk(w) in NOME else Lk(w)
def T(ph,k=0):
    p=ph.split();return [W[i]['s'] for i in range(len(W)) if [Lk(w) for w in W[i:i+len(p)]]==p][k]
CARD=0      # card do perfil no final: so se ela pedir
XN,XI,Y0,DY=158,330,262,143;SW,SH=206,128;BX,BY,BW,BH=700,1368,470,490;CAP=(690,1040)
O=[('super',10,'10º','super whey'),('nutri',9,'9º','nutri whey'),('turbo',8,'8º','black skull'),('mu',7,'7º','mais mu'),('dux',6,'6º','whey da dux'),('integral',5,'5º','integral 100%'),('bold',4,'4º','bold'),('wpink',3,'3º','whey da virginia'),('soldiers',2,'2º','soldiers'),('growth',1,'primeiro lugar','100% whey')]
IT=[dict(n=n,s=s,tp=T(p),i=T(q)+.06-.2)   # T ja vem .06 antes da voz: chega ao lugar junto com a palavra
    for n,s,p,q in O]
for a,b in zip(IT,IT[1:]):a['g']=b['tp']-.05
IT[-1]['g']=T('é o meu preferido');TC=T('só seguir')-.35
F=lambda s:(lambda f:(f.set_variation_by_axes([800]),f)[1])(ImageFont.truetype('fonts/Mont.ttf',s))
POP=[0,.88,1.3,1.11,.88,.95,1]
@functools.lru_cache(200)
def glow(ls,size,cs):       # brilho preto desfocado atras (padrao do ranking)
    f=F(size);lh=int(size*1.28);w=int(max(f.getlength(x) for x in ls))+120;h=lh*len(ls)+120;s=Image.new('L',(w,h));im=Image.new('L',(w,h));c=np.zeros((h,w,3),np.float32)
    for i,x in enumerate(ls):
        p=(w//2,60+lh*i+lh//2);ImageDraw.Draw(s).text(p,x,font=f,fill=255,anchor='mm',stroke_width=8,stroke_fill=255);ImageDraw.Draw(im).text(p,x,font=f,fill=255,anchor='mm');c[60+lh*i:60+lh*(i+1)]=cs[i][::-1]
    b=np.clip(cv2.GaussianBlur(np.float32(s)/255,(0,0),11)*1.2,0,1);a=np.float32(im)/255;A=a+b*(1-a);return np.dstack([c*a[...,None],A*255]).astype(np.float32)
def put(im,P,x,y,s=1,r=0):   # P premultiplicado, centro em x,y
    h,w=P.shape[:2]
    if s<=.02:return
    d=int(np.hypot(h,w)*s/2)+2;x0,y0,x1,y1=max(0,int(x)-d),max(0,int(y)-d),min(1080,int(x)+d),min(1920,int(y)+d)
    if x1<=x0 or y1<=y0:return
    M=cv2.getRotationMatrix2D((w/2,h/2),-r,s);M[0,2]+=x-x0-w/2;M[1,2]+=y-y0-h/2
    q=cv2.warpAffine(P,M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR);R=im[y0:y1,x0:x1];R[:]=R*(1-q[...,3:]/255)+q[...,:3]
def sombra(rgb,a,p=50,dy=12,sg=14,op=.5):
    rgb=cv2.copyMakeBorder(rgb,p,p,p,p,cv2.BORDER_REPLICATE).astype(np.float32);a=cv2.copyMakeBorder(a,p,p,p,p,cv2.BORDER_CONSTANT).astype(np.float32)/255
    s=np.roll(cv2.GaussianBlur(a,(0,0),sg),dy,0)*op;return np.dstack([rgb*a[...,None],(a+s*(1-a))*255]).astype(np.float32)
@functools.lru_cache(40)
def prod(n,peq):
    q=cv2.imread(f'ic/{n}.png',-1);h,w=q.shape[:2]
    k=np.clip(w/h,116/SW,SH/SW)*h/w;q=cv2.resize(q,None,fx=(1+(k-1)*(1 if peq else 0)),fy=1,interpolation=cv2.INTER_AREA);h,w=q.shape[:2]   # lista: todos com o mesmo comprimento e quase a mesma altura
    s=min(BW/w,BH/h)
    s2=SW/h
    if peq:s=s2
    q=q.astype(np.float32);q[...,:3]*=q[...,3:]/255;q=cv2.resize(q,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC);q=np.clip(q,0,255);a=q[...,3];return sombra(np.where(a[...,None]>1,q[...,:3]*255/np.maximum(a[...,None],1),0).clip(0,255),a,*((24,4,6,.5) if peq else ())),s2/min(BW/w,BH/h)
@functools.lru_cache(1)
def card():
    q=np.median([cv2.imread(f) for f in sorted(glob.glob('cf*.png'))[-12:]],0).astype(np.uint8)[893:1103,139:582];q=cv2.resize(q,None,fx=500/q.shape[1],fy=500/q.shape[1],interpolation=cv2.INTER_CUBIC)
    q=cv2.copyMakeBorder(q,14,14,0,0,cv2.BORDER_CONSTANT,value=(255,255,255));h,w=q.shape[:2];m=Image.new('L',(w*2,h*2));ImageDraw.Draw(m).rounded_rectangle([0,0,w*2-1,h*2-1],52,fill=255);return sombra(q,cv2.resize(np.uint8(m),(w,h),interpolation=cv2.INTER_AREA))
@functools.lru_cache(60)
def leg(t):
    f=F(50);w=int(f.getlength(t))+140;im=Image.new('L',(w,200));ImageDraw.Draw(im).text((w/2,100),t,255,font=f,anchor='mm');a=np.float32(im)/255;b=np.clip(cv2.GaussianBlur(cv2.dilate(a,np.ones((13,13))),(0,0),13)*.75,0,1);A=a+b*(1-a);return np.dstack([np.repeat((255*a+12*b*(1-a))[...,None],3,2),A*255]).astype(np.float32)
o3=lambda u:1-(1-min(max(u,0),1))**3
B,L=(255,255,255),(255,122,0)
def quadro(i,f):
    im=cv2.resize(f,(1080,1920),interpolation=cv2.INTER_CUBIC).astype(np.float32);t=i/30+.001;sc=float(np.interp(i/2.2,range(len(POP)),POP))      # titulo e numeros pulam juntos, como nas proteinas, 2,2x mais demorado
    put(im,glow(('TOP 10 WHEY','QUE SÃO WHEY','DE VERDADE'),56,(B,L,B)),700,302,sc)
    for e in IT:
        k=e['s'];u=t-e['tp'];z=1+.32*np.sin(np.pi*min(u/.36,1)) if 0<=u<.36 else 1
        put(im,glow((str(k),),66,(L if e['tp']<=t<e['g']+.3 else B,)),XN,Y0+(k-1)*DY,sc*z)
    for e in IT:
        if t<e['i']:continue
        yb=Y0+(e['s']-1)*DY;u=(t-e['g'])/.4
        if u>=1:put(im,prod(e['n'],1)[0],XI,yb,1,90);continue
        P,s2=prod(e['n'],0)
        if u<=0:put(im,P,BX+(1-o3((t-e['i'])/.2))*760,BY)
        else:
            u=u*u*(3-2*u);put(im,P,BX+(XI-BX)*u,BY+(yb-BY)*u,1+(s2-1)*u,90*u)
    if CARD and t>=TC:put(im,card(),722+(1-o3((t-TC)/.32))*760,1385)
    for q,w in enumerate(W):
        e=W[q+1]['s'] if q+1<len(W) else w['e']+.4
        if e-w['e']>.5:e=w['e']+.25
        if w['s']<=t<e:put(im,leg(Lg(w)+('?' if '?' in w['w'] else '')),*CAP)
    return np.clip(im,0,255).astype(np.uint8)
def run(a,b,snk):
    p=subprocess.Popen(f"ffmpeg -v error -threads 1 -ss {max(0,a/30-.001):.4f} -i main.mov -frames:v {b-a} -f rawvideo -pix_fmt bgr24 -",shell=True,stdout=-1)
    for i in range(a,b):snk(quadro(i,np.frombuffer(p.stdout.read(1280*720*3),np.uint8).reshape(1280,720,3)))
if __name__=='__main__':
    if sys.argv[1]=='t':
        o=[]
        for i in map(int,sys.argv[3:]):run(i,i+1,lambda m:o.append(cv2.resize(m,None,fx=.38,fy=.38,interpolation=3)))
        cv2.imwrite(sys.argv[2],np.hstack(o))
    elif sys.argv[1]=='p':print([(e['n'],round(e['tp'],2),round(e['i'],2),round(e['g'],2)) for e in IT],TC)
    else:
        c,a,b=map(int,sys.argv[2:5]);e=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset medium -crf 18 -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709 p{c:02d}.mp4",shell=True,stdin=-1)
        run(a,b,lambda m:e.stdin.write(m.tobytes()));e.stdin.close();e.wait()
