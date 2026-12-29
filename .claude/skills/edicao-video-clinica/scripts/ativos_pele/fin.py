# "qual ativo para cada problema": 4 produtos no topo, foto do problema com tarja amarela embaixo, produto certo fica verde na resposta. fin.py t quadros.. | r parte ini fim
import sys,subprocess,functools,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1);W,H,N=1080,1920,638
CT=[0,94,127,156,229,264,297,363,428];RO=[(553,657,295),(530,672,295),(478,650,300),(530,648,293),(440,682,292),(468,651,298),(480,655,295),(480,678,295)];TR=np.load('tr.npy')
LG,XR,YR=312,540,724                      # rosto no quiz
LC,YC=392,742                             # rosto na chamada final (mais perto)
PR=[('ord',340),('euc',350),('anu',318),('cer',340)];PX=[190,424,662,884];PB=500    # produto, altura; centro x; base
# foto, recorte (x0,y0,x1,y1 em fracao), texto, entra, [(produto, hora em que fica verde)]
Q=[('wb/20',(.12,0,1,1),'Bolinhas no braço',0,[(0,1.68),(1,2.70)]),('wb/43',(.1,0,.9,1),'Pelo encravado',94/30,[(0,4.42)]),('w2/18',(.08,.05,.72,.85),'Pé rachado e escurecido',156/30,[(1,7.26)]),
('wb/69',(.03,0,.93,1),'Marcas de espinha',229/30,[(2,9.02)]),('nose.jpg',(0,.37,1,.97),'Cravos',297/30,[(3,10.92)]),('w2/86',(0,.38,1,1),'Vermelhidão',363/30,[(2,13.22)])]
FQ=428/30;CX,CY,CWd,CHt=540,1470,640,370   # fim do quiz; cartao da foto
W_="""1.68 ácido;1.92 glicólico;2.62 e;2.78 ureia;4.46 ácido;4.60 glicólico;7.30 ureia;9.06 ácido;9.28 azelaico;10.96 ácido;11.26 salicílico;13.26 ácido;13.58 azelaico;14.42 e;14.60 onde;14.74 eu;14.92 aprendo;15.18 mais;15.36 sobre;15.64 isso?;16.18 aqui;16.36 no;16.52 meu;16.68 perfil;17.08 já;17.24 me;17.46 segue;17.70 e;18.06 compartilha;18.76 com;18.92 quem;19.10 vive;19.32 comprando;19.80 o;20.10 ativo;20.48 errado"""
WD=[(float(p.split(' ',1)[0]),p.split(' ',1)[1]) for p in W_.split(';')];BL=[(1.68,3.13),(4.46,5.2),(7.3,7.63),(9.06,9.9),(10.96,12.1),(13.26,14.27),(14.42,16.06),(16.18,17.02),(17.08,21.15)]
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

def pol(p):p=p.astype(np.float32);return p[...,:3],p[...,3]/255
@functools.lru_cache(8)
def prod(n,g):                  # g=1: verde com brilho em volta
    k,h=PR[n];c,a=pol(cv2.imread(f'ic/{k}.png',-1));s=2*h/a.shape[0];c=cv2.resize(c*a[...,None],None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC);a=cv2.resize(a,(c.shape[1],c.shape[0]),interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_LINEAR)
    m=120;c=cv2.copyMakeBorder(c,m,m,m,m,0);a=cv2.copyMakeBorder(a,m,m,m,m,0).clip(0,1)
    if g:
        l=c@np.float32([.114,.587,.299]);l=l/255;G=np.dstack([l*118,l*242,l*128]);c=c*.22+G*.78
        o=np.clip(cv2.GaussianBlur(cv2.dilate(a,np.ones((11,11))),(0,0),2),0,1);gl=np.clip(cv2.GaussianBlur(cv2.dilate(a,np.ones((25,25))),(0,0),22)*.8,0,1);b=np.maximum(o,gl*.75)
        c=c+np.float32([110,235,120])*(b*(1-a))[...,None];return c.astype(np.float32),(a+b*(1-a)).astype(np.float32)
    sh=np.clip(cv2.GaussianBlur(np.roll(a,12,0),(0,0),16)*.38,0,1);return (c+np.float32([18,14,16])*(sh*(1-a))[...,None]).astype(np.float32),(a+sh*(1-a)).astype(np.float32)
def rot(P,d):
    if abs(d)<.05:return P
    c,a=P;h,w=a.shape;r=cv2.warpAffine(np.dstack([c,a]),cv2.getRotationMatrix2D((w/2,h*.8),d,1),(w,h),flags=cv2.INTER_LINEAR);return r[...,:3],r[...,3]
@functools.lru_cache(8)
def foto(n):                    # 2x
    f,(x0,y0,x1,y1),tx,_,_=Q[n];m=cv2.imread(f);h,w=m.shape[:2];m=m[int(y0*h):int(y1*h),int(x0*w):int(x1*w)];m=np.uint8(255*(m/255.)**.72) if 'nose' in f else m;S=2;cw,ch=CWd*S,CHt*S;h,w=m.shape[:2];k=max(cw/w,ch/h);m=cv2.resize(m,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC);y=(m.shape[0]-ch)//2;x=(m.shape[1]-cw)//2;m=m[y:y+ch,x:x+cw].astype(np.float32)
    b=5*S;pw,ph=cw+2*b+520,ch+2*b+260;im=np.full((ph,pw,3),255,np.float32);a=np.zeros((ph,pw),np.float32);a[80:80+ch+2*b,260:260+cw+2*b]=rr(cw+2*b,ch+2*b,34*S);i=rr(cw,ch,30*S)[...,None];R=im[80+b:80+b+ch,260+b:260+b+cw];R[:]=R*(1-i)+m*i
    ft=ImageFont.truetype('PF.ttf',(50 if len(tx)<20 else 44)*S);tw=int(ft.getlength(tx))+52*S;th=72*S;ty=80-8;tx0=(pw-tw)//2;t=Image.new('L',(pw,ph));ImageDraw.Draw(t).text((pw/2,ty+th*.69),tx,255,font=ft,anchor='ms');t=np.float32(t)[...,None]/255
    q=np.zeros((ph,pw),np.float32);q[ty:ty+th,tx0:tx0+tw]=1;im*=(1-(cv2.GaussianBlur(q,(0,0),14)*.3*(1-q))[...,None]);im=np.where(q[...,None]>0,np.float32([163,237,245]),im);im=im*(1-t)+14*t;a=np.maximum(a,q);return comp(im,a,cv2.GaussianBlur(a,(0,0),24)*.4)
def quadro(i,f):
    t=i/30+.001;quiz=i<428
    if quiz:x,y,l=RO[max(j for j in range(8) if CT[j]<=i)];lg,yr=LG,YR
    else:x,y,l=TR[min(i-428,len(TR)-1)];lg,yr=(LC,YC) if i<508 else (LC*1.0+26*ss((i-508)/110),YC)
    z=lg/l;tx=XR-z*x;ty=yr-z*y;tx=min(max(W-W*z,tx),75);ty=min(max(H-H*z,ty),150)
    im=cv2.warpAffine(f,np.float32([[z,0,tx],[0,z,ty]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101).astype(np.float32)
    if quiz:
        n=max(j for j in range(6) if Q[j][3]<=t);nx=Q[n+1][3] if n<5 else FQ;on={p:a for p,a in Q[n][4] if t>=a-.02};any_=min(on.values()) if on else 9e9
        for p in [q for q in range(4) if q not in on]+list(on):
            hh=PR[p][1];ap=1+.0*t if i>9 else (.86+.14*eo((i-p*1.2+3)/7));cy=PB-hh/2
            if p in on:
                u=t-on[p];k=1+.09*eo(u/.16)+.07*np.sin(np.pi*min(1,u/.3));d=5*np.sin(u*2*np.pi/.42)*np.exp(-u/.22);g=eo(u/.12)
                if g<1:put(im,rot(prod(p,0),d),PX[p],cy-hh*(k-1)/2-6,k/2)
                put(im,rot(prod(p,1),d),PX[p],cy-hh*(k-1)/2-6,k/2,g)
            else:put(im,prod(p,0),PX[p],cy,ap/2,1-.18*ss((t-any_)/.18) if on else 1)
        a=t-Q[n][3]+(.10 if n==0 else .02);u=min(1,a/.46)-1;e=1+2.0*u**3+1.0*u*u     # desliza de baixo para cima, passa um pouco e assenta
        put(im,foto(n),CX,CY+30+760*(1-e),(1+.010*a)/2,1)
    for a,b in BL:
        if a-.03<=t<b:put(im,txt([w for c,w in WD if c-.03<=t][-1],48),540,1010 if quiz else 1096)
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
