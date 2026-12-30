# "6 jantas": contagem 5..1 na esquerda; o numero falado estoura grande e voa pro lugar, o prato sobe e voa pro numero. fin.py t quadros.. | r parte ini fim
import cv2,numpy as np,subprocess,sys,functools
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1);N=2043;OR=(255,132,20)
CUT=[0,104,179,270,328,404,442,514,582,635,737,829,903,975,1050,1111,1198,1252,1338,1431,1543,1567,1653,1775,1842,1923,1970,N]
FX=[317,332,278,428,443,424,432,436,432,444,432,442,449,430,425,425,425,428,426,438,434,434,386,400,400,411,339]
FY=[550,553,566,536,538,552,546,554,544,554,536,552,544,553,552,540,542,544,547,548,536,536,606,615,626,552,557]
# numero, prato, fala do numero, fala do prato, voo
B=[(5,'macarrao',9.20,9.70,13.30),(4,'cuscuz',17.42,17.96,21.04),(3,'sardinha',27.82,28.34,31.46),(2,'batata',37.26,37.76,41.66),(1,'hamburguer',44.90,45.68,52.40),(6,'cloche',61.46,62.26,64.14)]
YL={1:480,2:665,3:850,4:1035,5:1220,6:1405};XN=150;XF=302;XG,YG=655,1385;VO=.38;TC=66.55
W=[q.split(' ',1) for q in open('leg.txt').read().replace('\n',';').split(';') if q.strip()];W=[(float(a),b) for a,b in W]
def F(s,w=800):
    f=ImageFont.truetype('Mont.ttf',s);f.set_variation_by_axes([w]);return f
def blurado(a,d,sg,op,cor=None):
    b=np.clip(cv2.GaussianBlur(cv2.dilate(a,np.ones((d,d))),(0,0),sg)*op,0,1);A=a+b*(1-a);c=np.float32((255,255,255) if cor is None else cor[::-1]);return np.dstack([a[...,None]*c,A*255]).astype(np.float32)
@functools.lru_cache(None)
def txt(t,s=48,cor=None,d=13,sg=13,op=.75):
    f=F(s);w=int(f.getlength(t))+160;h=int(s*1.6)+140;im=Image.new('L',(w,h));ImageDraw.Draw(im).text((w/2,h/2),t,255,font=f,anchor='mm');return blurado(np.float32(im)/255,d,sg,op,cor)
@functools.lru_cache(None)
def foto(n):
    m=cv2.imread(f'ic/{n}.png',-1).astype(np.float32);k=min(500/m.shape[1],400/m.shape[0]);m[...,:3]*=m[...,3:]/255;m=cv2.resize(m,None,fx=k,fy=k,interpolation=3).clip(0,255)
    if n=='cloche':
        q=txt('?',150,OR,9,10,.45);h,w=q.shape[:2];y=int(m.shape[0]*.56-h/2);x=(m.shape[1]-w)//2;P=80;m=cv2.copyMakeBorder(m,P,P,P,P,0);y+=P;x+=P;D=m[y:y+h,x:x+w];al=q[...,3:]/255;D[:]=D*(1-al)+q;m=m[P-20:-P+20,P-20:-P+20]
    P=60;m=cv2.copyMakeBorder(m,P,P,P,P,0);a=m[...,3]/255;s=np.roll(cv2.GaussianBlur(a,(0,0),15),12,0)*.45;m[...,3]=(a+s*(1-a))*255;return m
@functools.lru_cache(None)
def pq(n):   # versao pequena, reduzida com media (sem serrilhado)
    m=foto(n);k=208/max(m.shape[1]-120,(m.shape[0]-120)*1.12);return cv2.resize(m,None,fx=k,fy=k,interpolation=3)
@functools.lru_cache(None)
def perfil(L=560):
    m=cv2.imread('src/card.jpg');q=m.shape[1]/1320;m=cv2.copyMakeBorder(m[int(112*q):],0,int(26*q),0,0,cv2.BORDER_CONSTANT,value=(255,255,255));h=int(m.shape[0]*L/m.shape[1]);m=cv2.resize(m,(L,h),interpolation=3).astype(np.float32)
    a=Image.new('L',(L*4,h*4));ImageDraw.Draw(a).rounded_rectangle([0,0,L*4-1,h*4-1],32*4,fill=255);a=np.float32(a.resize((L,h),1))/255;P=60
    m=cv2.copyMakeBorder(np.dstack([m*a[...,None],a*255]),P,P,P,P,0);a=m[...,3]/255;s=np.roll(cv2.GaussianBlur(a,(0,0),16),10,0)*.45;m[...,3]=(a+s*(1-a))*255;return m
def put(im,P,x,y,s=1,o=1,ang=0):
    if s<=.01 or o<=0:return
    h,w=P.shape[:2];R=int(np.hypot(w,h)*s/2)+3 if ang else 0;X=R or int(np.ceil(w*s/2))+2;Y=R or int(np.ceil(h*s/2))+2;x0,y0,x1,y1=max(0,int(x)-X),max(0,int(y)-Y),min(1080,int(x)+X),min(1920,int(y)+Y)
    if x1<=x0 or y1<=y0:return
    c,z=np.cos(ang)*s,np.sin(ang)*s
    q=cv2.warpAffine(P,np.float32([[c,-z,x-x0-c*w/2+z*h/2],[z,c,y-y0-z*w/2-c*h/2]]),(x1-x0,y1-y0),flags=1)*o;D=im[y0:y1,x0:x1];D[:]=D*(1-q[...,3:]/255)+q[...,:3]
def ease(u):u=min(max(u,0),1);return u*u*(3-2*u)
def out(u):   # chega com um pulinho
    u=min(max(u,0),1);return 1+2.2*(u-1)**3+1.2*(u-1)**2
TIT=[('6 JANTAS QUE TODO MUNDO',None,268),('JURA QUE ENGORDA',OR,334)]
def quadro(i,q):
    t=i/30;c=max(k for k in range(len(CUT)-1) if CUT[k]<=i)
    z=1.5*max(1.05,(1920-800)/(1920-FY[c]*1.5)) if c<25 else 1.5*1.03
    if c<3:z=1.5*1.1
    tx=min(75 if c>24 else 0,max(1080-720*z,(715 if c>24 else 660)-z*FX[c]));ty=min(0,max(1920-1280*z,(800 if c<25 else 830)-z*FY[c]))
    im=cv2.warpAffine(q,np.float32([[z,0,tx],[0,z,ty]]),(1080,1920),flags=cv2.INTER_CUBIC,borderMode=4).astype(np.float32);im+=.35*(im-cv2.GaussianBlur(im,(0,0),1.6))
    for s,cor,y in TIT:put(im,txt(s,54,cor,15,15,.85),540,y)
    hide=False
    for n,p,a,b,v in B:
        a-=.05;b-=.06;L=a+.30;tl=L+.24                     # estoura, segura, voa
        y=YL[n];at=tl<=t<v+VO+.15
        if n<6 or t>=tl:
            s=1+.5*np.exp(-((t-(.18+.11*(5-n)))/.075)**2) if n<6 and t<1.2 else 1      # ondinha no "6 jantas"
            if t>=tl:s=1+.55*np.exp(-(t-tl)/.09)*np.cos((t-tl)*16)
            quente=at or (n<6 and t<1.2 and abs(t-(.18+.11*(5-n)))<.09)
            if tl<=t<tl+.42:   # anel de brilho quando chega
                u=(t-tl)/.42;r=int(40+58*u);x0,y0=XN-110,y-110;D=im[y0:y0+220,x0:x0+220];g=np.zeros((220,220),np.float32);cv2.circle(g,(110,110),r,1,max(1,int(9*(1-u))),cv2.LINE_AA);g=np.clip(cv2.GaussianBlur(g,(0,0),1)+.8*cv2.GaussianBlur(g,(0,0),9),0,1)[...,None]*(1-u);D[:]=D*(1-g)+np.float32(OR[::-1])*g
            if n==6 or not a<=t<tl:put(im,txt(str(n),92,OR if quente else None,17,14,.8),XN,y,s)
        if a<=t<tl:
            hide=True;u=ease((t-L)/.24);s=out((t-a)/.17)*(1-u)+u*92/330
            put(im,txt(str(n),330,OR,25,26,.8),XG+(XN-XG)*u,YG-20+(y-YG+20)*u-90*np.sin(np.pi*u),s)
        if b<=t<v:
            u=out((t-b)/.28);put(im,foto(p),XG,1385+(1-u)*620,1+.03*min(1,(t-b)/3))
        elif v<=t<v+VO:
            u=ease((t-v)/VO);k=pq(p).shape[0]/foto(p).shape[0];put(im,foto(p),XG+(XF-XG)*u,YG+(y-YG)*u-60*np.sin(np.pi*u),1.03*(1-u)+k*u,1,-.16*np.sin(np.pi*u))
        elif t>=v+VO:put(im,pq(p),XF,y,1+.13*np.exp(-(t-v-VO)/.08)*np.cos((t-v-VO)*18))
    if t>=TC:put(im,perfil(),690,1400+(1-ease((t-TC)/.33))*760)
    k=max((n for n,(a,_) in enumerate(W) if a-.04<=t),default=None)
    if k is not None and not hide:
        a,w=W[k];f=W[k+1][0]-.04 if k+1<len(W) else N/30
        if t<min(f,a+.9) and not any(b[2]-.05<=t and a<b[2]+.1 and t<b[3] for b in B):put(im,txt(w),XG,1110,float(np.interp(t-a+.04,[0,.08],[.93,1])))
    return im.clip(0,255).astype(np.uint8)
def run(a,b,snk):
    p=subprocess.Popen(f"ffmpeg -v error -threads 1 -ss {max(0,a/30-.001):.4f} -i src/a.mp4 -frames:v {b-a} -vf scale=in_color_matrix=bt709 -f rawvideo -pix_fmt bgr24 -",shell=True,stdout=-1)
    for i in range(a,b):
        d=p.stdout.read(720*1280*3)
        if len(d)==720*1280*3:q=np.frombuffer(d,np.uint8).reshape(1280,720,3)
        snk(quadro(i,q))
if sys.argv[1]=='t':
    s=float(sys.argv[2]);o=[]
    for i in map(int,sys.argv[3:]):run(i,i+1,lambda m:o.append(cv2.resize(m,None,fx=s,fy=s,interpolation=3)))
    cv2.imwrite('t.jpg',np.vstack([np.hstack(o[k:k+8]) for k in range(0,len(o),8)]) if len(o)%8==0 else np.hstack(o))
elif sys.argv[1]=='r':
    c,a,b=map(int,sys.argv[2:5]);e=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset medium -crf 18 -threads 1 -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 p{c}.mp4",shell=True,stdin=-1)
    run(a,b,lambda m:e.stdin.write(m.tobytes()));e.stdin.close();e.wait()
