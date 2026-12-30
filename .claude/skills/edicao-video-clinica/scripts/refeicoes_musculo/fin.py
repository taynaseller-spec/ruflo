# "Refeicoes pra crescer musculo": titulo troca a cada refeicao, fotos entram seguindo a mao de cima pra baixo. fin.py t quadros.. | r parte ini fim
import cv2,numpy as np,subprocess,sys,functools
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1);N=442;CUT=[0,64,126,183,245,303,360,442]
# titulo, [(imagem, largura max, altura max, centro y)]
R=[('CAFÉ DA MANHÃ',[('vitamina',280,240,520),('tapioca',300,220,758),('banana',270,220,985),('omelete',280,240,1215)]),
('LANCHE DA MANHÃ',[('shake',300,300,550),('iogurte',290,290,865),('pao',310,290,1175)]),
('ALMOÇO',[('arroz',300,300,550),('bolonhesa',300,300,865),('legumes',300,300,1180)]),
('LANCHE DA TARDE',[('suco',330,350,590),('wrap',330,330,980)]),
('JANTAR',[('almondega',320,320,570),('carne',320,320,960)]),
('CEIA',[('pasta',330,330,590),('banana',330,300,960)])]
XC=258
W="""0.10 café;0.44 da;0.50 manhã;0.82 de;0.88 quem;0.98 tá;1.12 buscando;1.40 músculo;2.18 lanche;2.51 da;2.65 manhã;2.99 de;3.13 quem;3.25 tá;3.37 buscando;3.59 músculo;4.20 almoço;4.74 de;4.86 quem;4.96 tá;5.10 buscando;5.34 músculo
6.13 lanche;6.44 da;6.58 tarde;6.90 de;7.08 quem;7.18 tá;7.30 buscando;7.54 músculo;8.18 jantar;8.70 de;8.85 quem;8.96 tá;9.09 buscando;9.38 músculo;10.22 e a;10.36 ceia;10.80 de;10.90 quem;11.05 tá;11.15 buscando;11.42 músculo
12.08 e pra;12.27 mais;12.42 dicas;12.67 como;12.82 essa;13.12 só;13.22 seguir;13.37 o nutri;13.58 Oswaldo;13.82 Carius"""
W=[(float(q.split(' ',1)[0]),q.split(' ',1)[1]) for l in W.split('\n') for q in l.split(';')]
def F(s,w=800):
    f=ImageFont.truetype('Mont.ttf',s);f.set_variation_by_axes([w]);return f
def blurado(a,d,sg,op):   # texto branco com blur escuro suave atras
    b=np.clip(cv2.GaussianBlur(cv2.dilate(a,np.ones((d,d))),(0,0),sg)*op,0,1);A=a+b*(1-a);return np.dstack([np.repeat(a[...,None]*255,3,2),A*255]).astype(np.float32)   # premultiplicado
@functools.lru_cache(None)
def leg(t):
    f=F(48);w=int(f.getlength(t))+140;im=Image.new('L',(w,200));ImageDraw.Draw(im).text((w/2,100),t,255,font=f,anchor='mm');return blurado(np.float32(im)/255,13,13,.75)
@functools.lru_cache(None)
def titulo(t):
    im=Image.new('L',(1080,330));d=ImageDraw.Draw(im);d.text((540,110),t,255,font=F(80),anchor='mm');d.text((540,196),'PRA CRESCER MÚSCULO',255,font=F(58),anchor='mm');return blurado(np.float32(im)/255,17,18,.8)
@functools.lru_cache(None)
def item(n,w,h):
    m=cv2.imread(f'ic/{n}.png',-1).astype(np.float32);k=1.35*min(w/m.shape[1],h/m.shape[0]);m[...,:3]*=m[...,3:]/255;m=cv2.resize(m,None,fx=k,fy=k,interpolation=3 if k<1 else 2).clip(0,255);P=60
    m=cv2.copyMakeBorder(m,P,P,P,P,0);a=m[...,3]/255;s=np.roll(cv2.GaussianBlur(a,(0,0),15),12,0)*.45;m[...,3]=(a+s*(1-a))*255;return m
@functools.lru_cache(None)
def perfil(L=800):   # card do perfil (print enviado, sem a barra de cima)
    m=cv2.imread('src/card.jpg');q=m.shape[1]/1320;m=cv2.copyMakeBorder(m[int(112*q):],0,int(26*q),0,0,cv2.BORDER_CONSTANT,value=(255,255,255));h=int(m.shape[0]*L/m.shape[1]);m=cv2.resize(m,(L,h),interpolation=3).astype(np.float32)
    a=Image.new('L',(L*4,h*4));ImageDraw.Draw(a).rounded_rectangle([0,0,L*4-1,h*4-1],38*4,fill=255);a=np.float32(a.resize((L,h),1))/255;P=60
    m=cv2.copyMakeBorder(np.dstack([m*a[...,None],a*255]),P,P,P,P,0);a=m[...,3]/255;s=np.roll(cv2.GaussianBlur(a,(0,0),16),10,0)*.45;m[...,3]=(a+s*(1-a))*255;return m
TC=12.78   # card ja no lugar quando ele fala "seguir" (13.22)
def put(im,P,x,y,s=1,o=1):
    h,w=P.shape[:2];X,Y=int(np.ceil(w*s/2))+2,int(np.ceil(h*s/2))+2;x0,y0,x1,y1=max(0,int(x)-X),max(0,int(y)-Y),min(1080,int(x)+X),min(1920,int(y)+Y)
    if x1<=x0 or y1<=y0:return
    q=cv2.warpAffine(P,np.float32([[s,0,x-x0-w*s/2],[0,s,y-y0-h*s/2]]),(x1-x0,y1-y0),flags=1)*o;D=im[y0:y1,x0:x1];D[:]=D*(1-q[...,3:]/255)+q[...,:3]
def ease(u):u=min(max(u,0),1);return u*u*(3-2*u)
def quadro(i,q):
    t=i/30;c=max(k for k in range(7) if CUT[k]<=i);u=(i-CUT[c])/(CUT[c+1]-CUT[c]);z=1.075-.07*u      # so zoom out
    x0,y0=760,700;tx=min(0,max(1080-1080*z,x0-z*x0));ty=min(0,max(1920-1920*z,y0-z*y0))
    im=cv2.warpAffine(q,np.float32([[z,0,tx],[0,z,ty]]),(1080,1920),flags=cv2.INTER_CUBIC,borderMode=1).astype(np.float32)
    if c<6:
        for n,w,h,y in R[c][1]:put(im,item(n,w,h),XC,y,1/1.35)     # fotos fixas desde o corte
        put(im,titulo(R[c][0]),540,250)     # o braco passa ATRAS das fotos (sem recorte)
    if t>=TC:put(im,perfil(),540,1460+(1-ease((t-TC)/.36))*760)
    k=max((n for n,(a,_) in enumerate(W) if a-.04<=t),default=None)
    if k is not None:
        a,w=W[k];f=W[k+1][0]-.04 if k+1<len(W) else N/30
        if t<min(f,a+.95) and a>=CUT[c]/30-.1:put(im,leg(w),735,1015,float(np.interp(t-a+.04,[0,.08],[.93,1])))
    return im.clip(0,255).astype(np.uint8)
def run(a,b,snk):
    p=subprocess.Popen(f"ffmpeg -v error -threads 1 -ss {max(0,a/30-.001):.4f} -i src/v.mov -frames:v {b-a} -vf scale=in_color_matrix=bt709 -f rawvideo -pix_fmt bgr24 -",shell=True,stdout=-1)
    for i in range(a,b):
        d=p.stdout.read(1080*1920*3)
        if len(d)==1080*1920*3:q=np.frombuffer(d,np.uint8).reshape(1920,1080,3)
        snk(quadro(i,q))
if sys.argv[1]=='t':
    o=[]
    for i in map(int,sys.argv[2:]):run(i,i+1,lambda m:o.append(cv2.resize(m,None,fx=.34,fy=.34,interpolation=3)))
    cv2.imwrite('t.jpg',np.hstack(o))
else:
    c,a,b=map(int,sys.argv[2:5]);e=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset medium -crf 18 -threads 1 -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 p{c}.mp4",shell=True,stdin=-1)
    run(a,b,lambda m:e.stdin.write(m.tobytes()));e.stdin.close();e.wait()
