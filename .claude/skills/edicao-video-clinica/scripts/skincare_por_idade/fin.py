# "Skincare: quando comecar" (20/30/40). Foto no peito na pergunta, voa para a coluna da idade na resposta. fin.py t quadros.. | r parte ini fim
import cv2,numpy as np,subprocess,sys,functools
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1);exec(open('dados.py').read())
CX=[232,540,848];AM=(174,245,250);G=400;P0=(540,1245);V=118          # AM em BGR (amarelo claro da cliente)
def F(s,w=800,a='Mont.ttf'):
    f=ImageFont.truetype(a,s);f.set_variation_by_axes([w]) if a=='Mont.ttf' else 0;return f
def rr(w,h,r):
    a=Image.new('L',(w*4,h*4));ImageDraw.Draw(a).rounded_rectangle([0,0,w*4-1,h*4-1],r*4,fill=255);return np.float32(a.resize((w,h),1))/255
def som(rgb,a,sg=12,dy=6,op=.35,Q=50):          # cartao com sombra suave (premultiplicado)
    m=cv2.copyMakeBorder(np.dstack([rgb.astype(np.float32)*a[...,None],a*255]),Q,Q,Q,Q,0);b=m[...,3]/255;s=np.roll(cv2.GaussianBlur(b,(0,0),sg),dy,0)*op;m[...,3]=(b+s*(1-b))*255;return m
@functools.lru_cache(None)
def pil(tx,w,h,f,am,serif=0):
    im=Image.new('RGB',(w*3,h*3),AM[::-1] if am else (255,255,255));ImageDraw.Draw(im).text((w*1.5,h*1.5),tx,(18,18,18),font=F(f*3,700 if not serif else 600,'PF.ttf' if serif else 'Mont.ttf'),anchor='mm');return som(np.array(im.resize((w,h),1))[...,::-1],rr(w,h,h//2 if not serif else 18))
@functools.lru_cache(None)
def foto(n):
    m=cv2.resize(cv2.imread(f'ic/{n}.png'),(G,G),interpolation=3);z=np.full((G+16,G+16,3),255,np.uint8);z[8:-8,8:-8]=m;return som(z,rr(G+16,G+16,40),16,10,.4,60)
@functools.lru_cache(None)
def leg(t):
    f=F(48);w=int(f.getlength(t))+140;im=Image.new('L',(w,200));ImageDraw.Draw(im).text((w/2,100),t,255,font=f,anchor='mm');a=np.float32(im)/255
    b=np.clip(cv2.GaussianBlur(cv2.dilate(a,np.ones((13,13))),(0,0),13)*.75,0,1);A=a+b*(1-a);return np.dstack([np.repeat(a[...,None]*255,3,2),A*255]).astype(np.float32)
def put(im,P,x,y,s=1,o=1):
    if s<.6:P=cv2.resize(P,None,fx=.5,fy=.5,interpolation=3);s*=2
    if s<.6:P=cv2.resize(P,None,fx=.5,fy=.5,interpolation=3);s*=2
    h,w=P.shape[:2];X,Y=int(np.ceil(w*s/2))+2,int(np.ceil(h*s/2))+2;x0,y0,x1,y1=max(0,int(x)-X),max(0,int(y)-Y),min(1080,int(x)+X),min(1920,int(y)+Y)
    if x1<=x0 or y1<=y0:return
    q=cv2.warpAffine(P,np.float32([[s,0,x-x0-w*s/2],[0,s,y-y0-h*s/2]]),(x1-x0,y1-y0),flags=1)*o;D=im[y0:y1,x0:x1];D[:]=D*(1-q[...,3:]/255)+q[...,:3]
def ease(u):u=min(max(u,0),1);return u*u*(3-2*u)
def vaga(c,v):return (CX[c]+(-63,63,0)[v],(366,366,492)[v])
def quadro(i,q):
    t=i/30;c=max(k for k in range(len(CUT)-1) if CUT[k]<=i);u=(i-CUT[c])/(CUT[c+1]-CUT[c]);fx,fy,fw=[1.5*z for z in ROS[c]]
    fim=t>=TF;Y=738 if not fim else 700;s=max(1.0,(296 if not fim else 330)/fw,0 if fim else Y/fy)
    s*=1+.035*(u if c%2 else 1-u)                        # zoom lento, alternando
    tx=min(0,max(1080-1080*s,540-s*fx));ty=min(0,max(1920-1920*s,Y-s*fy))
    im=cv2.warpAffine(q,np.float32([[s*1.5,0,tx],[0,s*1.5,ty]]),(1080,1920),flags=cv2.INTER_CUBIC,borderMode=1);im=np.clip(im.astype(np.float32)*1.25-cv2.GaussianBlur(im,(0,0),1.6)*.25,0,255)
    if not fim:
        put(im,pil('Skincare: quando começar?',760,82,50,1,1),540,190)
        for k in range(3):
            am=any(cc==k and b+.42<=t<b+1.7 for _,cc,_,_,b in IT);put(im,pil(('AOS 20','AOS 30','AOS 40')[k],236,54,30,am),CX[k],271)
        ar=[]
        for n,cc,v,a,b in IT:
            x1,y1=vaga(cc,v)
            if t>=b+.5:put(im,foto(n),x1,y1,V/(G+16))
            elif t>=a-.05:ar.append((n,cc,x1,y1,a,b))
        for n,cc,x1,y1,a,b in ar:
            e=ease((t-a+.05+1/30)/.24);w=ease((t-b)/.5);l=930 if cc==2 else 150     # sobe pela lateral, sem passar no rosto
            r=lambda p,m,z,m0=None:(1-w)**3*p+3*(1-w)**2*w*(m if m0 is None else m0)+3*(1-w)*w*w*m+w**3*z
            put(im,foto(n),r(P0[0],l,x1),r(P0[1]+(1-e)*50,P0[1]*.5+y1*.5,y1,P0[1]+20),(.92+.08*e)*(1-min(1,w*1.35))+min(1,w*1.35)*V/(G+16),e)
    k=max((n for n,(a,_) in enumerate(W) if a-.04<=t),default=None)
    if k is not None:
        a,w=W[k];f=W[k+1][0]-.04 if k+1<len(W) else N/30
        if t<min(f,a+1.0) and not(fim and a<TF):put(im,leg(w),540,990 if not fim else 1010,float(np.interp(t-a+.04,[0,.08],[.93,1])))
    return im.clip(0,255).astype(np.uint8)
def run(a,b,snk):
    p=subprocess.Popen(f"ffmpeg -v error -threads 1 -ss {max(0,a/30-.001):.4f} -i src/a.mp4 -frames:v {b-a} -vf scale=in_color_matrix=bt709 -f rawvideo -pix_fmt bgr24 -",shell=True,stdout=-1)
    for i in range(a,b):
        d=p.stdout.read(720*1280*3)
        if len(d)==720*1280*3:q=np.frombuffer(d,np.uint8).reshape(1280,720,3)
        snk(quadro(i,q))
if sys.argv[1]=='t':
    o=[]
    for i in map(int,sys.argv[2:]):run(i,i+1,lambda m:o.append(cv2.resize(m,None,fx=.34,fy=.34,interpolation=3)))
    cv2.imwrite('t.jpg',np.vstack([np.hstack(o[:len(o)//2]),np.hstack(o[len(o)//2:])]) if len(o)>7 else np.hstack(o))
else:
    c,a,b=map(int,sys.argv[2:5]);e=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset medium -crf 18 -threads 1 -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 p{c}.mp4",shell=True,stdin=-1)
    run(a,b,lambda m:e.stdin.write(m.tobytes()));e.stdin.close();e.wait()
