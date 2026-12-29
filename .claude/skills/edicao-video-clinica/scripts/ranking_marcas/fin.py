# "Especialista ranqueia": titulo amarelo fixo, coluna 1 a 5 na direita, cartao branco da marca que voa para o lugar. fin.py t quadros.. | r parte ini fim
import sys,subprocess,functools,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1);W,H,N=1080,1920,534
CT=[0,60,117,180,236,309,534];RO=[(592,699,282),(594,720,281),(560,711,281),(559,713,286),(568,694,286),(463,671,320)]   # rosto por take: x, y, tamanho
LG,XR,YR=380,422,742;TR=np.load('tr.npy')       # todos os takes com o rosto deste tamanho e neste lugar
TIT=('Especialista ranqueia','(marcas de skincare)')
# marca, nome falado, lugar falado, lugar, produtos (arquivo, altura no cartao)
B=[('La Roche-Posay',.0,1.26,2,(('lrp1',262),('lip',322),('cic',280),('lrp2',290),('lrp4',240),('lrp3',262))),
('CeraVe',2.14,3.12,4,(('cer1',180),('cer2',322),('cer5',322),('cer3',322),('cer7',280),('cer4',262),('cer6',240))),
('Cetaphil',4.0,5.44,3,(('cet1',310),('cet4',322),('cet3',186),('cet2',280),('cet5',270),('cet7',262),('cet6',130))),
('Neutrogena',6.10,7.26,5,(('neu5',322),('neu6',310),('neu8',300),('neu1',250),('neu2',250),('neu7',240),('neu4',124))),
('Eucerin',8.06,9.44,1,(('euc1',322),('euc7',322),('euc2',312),('euc8',262),('euc3',250),('euc6',262),('euc4',220),('euc5',136)))]
VO=.42                     # duracao do voo
XN,XM,Y0,DY=640,828,488,136;MW,MH=284,124
W_="""1.26 segundo;1.50 lugar;3.12 quarto;3.58 lugar;5.44 terceiro;5.70 lugar;7.26 quinto;7.50 lugar;9.44 primeiríssimo;9.92 lugar;10.44 e já;10.70 me;10.96 segue;11.36 para;11.84 mais;12.06 rankings;12.44 sinceros;13.18 e;13.96 já;14.18 compartilha;14.62 com;14.76 aquela;14.94 pessoa;15.40 que;15.68 fica;15.90 perdidinha;16.62 na;16.86 farmácia"""
WD=[(float(p.split(' ',1)[0]),p.split(' ',1)[1]) for p in W_.split(';')];FI=[1.95,3.88,6.0,7.85,10.3,13.0,17.5]
eo=lambda u:1-(1-min(1,max(0,u)))**3;ss=lambda u:(lambda u:u*u*(3-2*u))(min(1,max(0,u)))
def F(s,w=800):f=ImageFont.truetype('Mont.ttf',s);f.set_variation_by_axes([w]);return f
def rr(w,h,r):S=4;m=Image.new('L',(w*S,h*S));ImageDraw.Draw(m).rounded_rectangle([0,0,w*S-1,h*S-1],r*S,fill=255);return np.float32(m.resize((w,h),Image.LANCZOS))/255
def put(im,P,cx,cy,k=1,o=1):   # P = (cor premultiplicada, alfa), centro
    c,a=P
    h,w=a.shape;x=cx-w*k/2;y=cy-h*k/2;X,Y=int(np.floor(x)),int(np.floor(y));ow,oh=int(np.ceil(w*k))+2,int(np.ceil(h*k))+2
    if k<.6:
        q=max(k*1.3,.05);c=cv2.resize(c,None,fx=q,fy=q,interpolation=3);a=cv2.resize(a,(c.shape[1],c.shape[0]),interpolation=3);kx,ky=w*k/a.shape[1],h*k/a.shape[0]
    else:kx=ky=k
    M=np.float32([[kx,0,x-X+(kx-1)/2],[0,ky,y-Y+(ky-1)/2]]);r=cv2.warpAffine(np.dstack([c,a]),M,(ow,oh),flags=cv2.INTER_LINEAR)
    x0,y0=max(0,X),max(0,Y);x1,y1=min(W,X+ow),min(H,Y+oh)
    if x1<=x0 or y1<=y0:return
    r=r[y0-Y:y1-Y,x0-X:x1-X]*o;R=im[y0:y1,x0:x1];R[:]=R*(1-r[...,3:])+r[...,:3]
def comp(rgb,a,sh):            # figura + sombra em uma camada so (premultiplicada)
    return (rgb*a[...,None]+np.float32([18,14,16])*(sh*(1-a))[...,None]).astype(np.float32),(a+sh*(1-a)).astype(np.float32)
@functools.lru_cache(60)
def txt(t,s,c=(255,255,255),sig=13,dk=.8):
    f=F(s);w=int(f.getlength(t))+160;h=s+160;im=Image.new('L',(w,h));ImageDraw.Draw(im).text((w/2,h/2),t,255,font=f,anchor='mm');a=np.float32(im)/255
    return comp(np.zeros((h,w,3),np.float32)+np.float32(c),a,np.clip(cv2.GaussianBlur(cv2.dilate(a,np.ones((13,13))),(0,0),sig)*dk,0,1))
@functools.lru_cache(1)
def titulo():
    S=4;f=ImageFont.truetype('PF.ttf',72*S);bh=100;w=1000;h=2*bh+90;a=np.zeros((h,w),np.float32);m=np.zeros((h,w),np.float32)
    for n,t in enumerate(TIT):
        L=int(f.getlength(t));T=Image.new('L',(L+8*S,bh*S));ImageDraw.Draw(T).text((4*S,bh*S*.69),t,255,font=f,anchor='ls');tw=int(L*.96/S);T=cv2.resize(np.array(T),(tw,bh),interpolation=3)/255.;y=40+n*(bh+10);bw=tw+56
        a[y:y+bh,(w-bw)//2:(w-bw)//2+bw]=1;m[y:y+bh,(w-tw)//2:(w-tw)//2+tw]=T
    m=m[...,None];return comp(np.float32([163,237,245])*(1-m)+14*m,a,cv2.GaussianBlur(a,(0,0),9)*.2)
CW,CH=900,410
def fila(w,h,P,base,q=1,mar=30,gap=13):         # produtos em fila, centrados
    im=np.full((h,w,3),255,np.float32);R=[]
    for k,hh in P:
        p=cv2.imread(f'ic/{k}.png',-1).astype(np.float32);p[...,:3]*=p[...,3:]/255;R.append((p,hh*q))
    ws=[p.shape[1]*hh/p.shape[0] for p,hh in R];g=gap*q;z=min(1,(w-2*mar*q-g*(len(R)-1))/sum(ws));x=(w-sum(ws)*z-g*(len(R)-1))/2
    if z==1 and len(R)>1:g=min(g*2.4,(w-2*mar*q-sum(ws))/(len(R)-1));x=(w-sum(ws)-g*(len(R)-1))/2
    base-=(322*q-max(hh for _,hh in R)*z)*.42       # produtos menores: sobe para centralizar
    for (p,hh),v in zip(R,ws):
        e=hh*z/p.shape[0];r=cv2.resize(p,(max(1,round(p.shape[1]*e)),max(1,round(p.shape[0]*e))),interpolation=cv2.INTER_AREA);X,Y=int(round(x)),int(round(base-r.shape[0]));al=r[...,3:]/255;U=im[Y:Y+r.shape[0],X:X+r.shape[1]];U[:]=U*(1-al)+r[...,:3];x+=v*z+g
    return im
@functools.lru_cache(8)
def cartao(n):
    nm,_,_,_,P=B[n];w,h=CW+120,CH+170;a=np.zeros((h,w),np.float32);a[100:100+CH,60:60+CW]=rr(CW,CH,50);im=np.full((h,w,3),255,np.float32);im[100:100+CH,60:60+CW]=fila(CW,CH,P,CH-34)
    f=F(44,700);tw=int(f.getlength(nm))+68;x0=(w-tw)//2;pl=np.zeros((h,w),np.float32);pl[60:138,x0:x0+tw]=rr(tw,78,22);t=Image.new('L',(w,h));ImageDraw.Draw(t).text((w/2,99),nm,255,font=f,anchor='mm');t=np.float32(t)[...,None]/255
    im*=(1-(cv2.GaussianBlur(pl,(0,0),7)*.2*(1-pl))[...,None]);im=im*(1-t)+np.float32([34,28,30])*t;A=np.maximum(a,pl);return comp(im,A,cv2.GaussianBlur(A,(0,0),18)*.34)
@functools.lru_cache(8)
def mini(n):                    # 3x, para voar sem perder nitidez
    S=3;w,h=(MW+40)*S,(MH+40)*S;a=np.zeros((h,w),np.float32);a[20*S:(20+MH)*S,20*S:(20+MW)*S]=rr(MW*S,MH*S,16*S);im=np.full((h,w,3),255,np.float32);P=B[n][4];k=(MH-20)*S/322
    im[20*S:(20+MH)*S,20*S:(20+MW)*S]=fila(MW*S,MH*S,P,(MH-10)*S,k,mar=18,gap=6);return comp(im,a,cv2.GaussianBlur(a,(0,0),7*S)*.4)
def quadro(i,f):
    t=i/30+.001;k=max(j for j in range(6) if CT[j]<=i);x,y,l=RO[k];x,y=TR[min(i-309,len(TR)-1)] if k==5 else (x,y);z=max(1.,LG/l);tx=min(0,max(W-W*z,XR-z*x));ty=min(0,max(H-H*z,YR-z*y))
    im=cv2.warpAffine(f,np.float32([[z,0,tx],[0,z,ty]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=1).astype(np.float32)
    J=[0.88,1.3,1.11,.88,.95,1];u=i/2.2;kj=float(np.interp(u,range(6),J));fila_n=[]
    put(im,titulo(),540,285,min(kj,1.06))
    for p in range(1,6):
        b=next(j for j in range(5) if B[j][3]==p);c=B[b][2]+VO;at=B[b][2]-.02<=t<(B[b+1][1] if b<4 else 10.3);pu=1+.22*np.sin(np.pi*min(1,max(0,(t-c+.12)/.28)))
        put(im,txt(str(p),62,(150,240,252) if at else (255,255,255),10,.85),XN,Y0+(p-1)*DY,kj*pu)
        if t>=c:put(im,mini(b),XM,Y0+(p-1)*DY,(1+.07*np.sin(np.pi*min(1,(t-c)/.22)))/3)
    cur=[a for a,_ in WD if a-.03<=t]
    if cur and any(a-.03<=t<e for a,e in zip([1.26,3.12,5.44,7.26,9.44,10.44,13.18],FI)):
        put(im,txt([w for a,w in WD if a-.03<=t][-1],48),540,1128)
    for n,(nm,a,b,p,_) in enumerate(B):
        c=b+VO;K=.85;yc=1412
        if a-.12<=t<b:u=eo((t-a+.12)/.32) if n else eo((t+.2)/.32);put(im,cartao(n),540-1060*(1-u),yc-35*K,K)
        elif b<=t<c:           # encolhe e voa para o numero
            u=ss((t-b)/VO);X=540+(XM-540)*eo(u*1.5);Y=yc+(Y0+(p-1)*DY-yc)*u;s=K*(MW/CW/K)**u;g=ss((u-.25)/.4)
            if g<1:put(im,cartao(n),X,Y-35*s,s,1)
            if g>0:put(im,mini(n),X,Y,s*CW/(MW*3),g)
    return im.clip(0,255).astype(np.uint8)
def run(a,b,snk):
    p=subprocess.Popen(f"ffmpeg -v error -threads 1 -ss {max(0,a/30-.001):.4f} -i src/v.mov -frames:v {b-a} -f rawvideo -pix_fmt bgr24 -",shell=True,stdout=-1)
    for i in range(a,b):snk(quadro(i,np.frombuffer(p.stdout.read(W*H*3),np.uint8).reshape(H,W,3)))
if sys.argv[1]=='t':
    o=[]
    for i in map(int,sys.argv[2:]):run(i,i+1,lambda m:o.append(cv2.resize(m,None,fx=.42,fy=.42,interpolation=3)))
    cv2.imwrite('t.jpg',np.vstack([np.hstack(o[k:k+6]) for k in range(0,len(o)//6*6,6)]))
else:
    n,a,b=map(int,sys.argv[2:5]);b=min(b,N);e=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset medium -crf 16 -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709 p{n}.mp4",shell=True,stdin=-1)
    run(a,b,lambda m:e.stdin.write(m.tobytes()));e.stdin.close();e.wait()
