"""Refaz o video da chupeta com enquadramento mais proximo, a partir da gravacao limpa.
Uso (dentro da pasta v5, que tem main.mp4/clips/px): fechado.py t saida.jpg <quadros novos> | r saida.mp4 <ini> <fim>"""
import sys,os
D=os.path.dirname(os.path.abspath(__file__))+'/'
# Meia tela em video que ja tem espaco acima da cabeca (video da chupeta). Copiar e ajustar as listas P e Z.
import cv2,numpy as np,subprocess as sp,json
W,H,PH=1080,1920,945; SH=105; N=1967
# (inicio, fim, tipo, id, ss, cx, cy, zoom0, zoom1)
P=[(342,435,'v','u4',2.95,.5,.565,1,1),
(435,490,'v','7704860',3,.42,.5,1,1),
(490,545,'n','',0,0,0,1,1.03),
(545,589,'v','u5',10.9,.5,.44,1,1),
(589,719,'v','7279101',1,.5,.42,1,1),
(829,900,'v','u2',3.4,.5,.42,1,1),
(900,970,'v','u1',0,.55,.47,1,1),
(970,1040,'v','u3',4.3,.5,.49,1,1),
(1040,1074,'v','u3',9.08,.5,.49,1,1),
(1074,1157,'v','7918433',8.8,.6,.5,1,1),
(1157,1240,'v','7279100',2,.5,.42,1,1),
(1344,1396,'v','6392203',2,.5,.38,1,1),
(1396,1460,'v','u5',2.2,.5,.52,1,1),
(1460,1522,'v','7509035',9.5,.47,.5,1,1)]
def fit(im,cx,cy,z):
    h,w=im.shape[:2]; s=max(W/w,PH/h)*z; cw,ch=W/s,PH/s
    x=min(max(cx*w-cw/2,0),w-cw); y=min(max(cy*h-ch/2,0),h-ch)
    return cv2.warpAffine(im,np.float32([[s,0,-x*s],[0,s,-y*s]]),(W,PH),flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC)
def src(p,extra=8):
    a,b,t,i,ss,cx,cy,z0,z1=p; n=b-a+extra
    if t=='v':
        w,h=map(int,sp.check_output(f'ffprobe -v error -select_streams v -show_entries stream=width,height -of csv=p=0 clips/{i}.mp4',shell=True).decode().strip().split(',')[:2])
        if w>2000: h=h*1080*2//w//2*2 if h>w else h*2048//w//2*2; w=1080 if h>w else 2048
        q=sp.Popen(f'ffmpeg -v error -ss {ss} -i clips/{i}.mp4 -an -vf scale={w}:{h} -vsync 0 -f rawvideo -pix_fmt bgr24 -',shell=True,stdout=sp.PIPE); last=None
        for k in range(n):
            d=q.stdout.read(w*h*3)
            if len(d)==w*h*3: last=fit(np.frombuffer(d,np.uint8).reshape(h,w,3),cx,cy,1)
            else: print('FALTOU',i,k)
            yield last
        q.kill()
    elif t=='p':
        im=cv2.imread(f'ph/{i}.jpg')
        s=max(W/im.shape[1],PH/im.shape[0])*1.4*z1
        if s<1: im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
        for k in range(n): yield fit(im,cx,cy,z0+(z1-z0)*k/n)
    else:
        im=cv2.imread('px/news.png')[700:700+int(1290*PH/W)]; R=json.load(open('px/news.json'))
        rs=[(r,8+j*9) for j,r in enumerate(R['Reduce Sudden Infant Deaths'])]+[(R['Researchers in California'][0],28)]
        for k in range(n):
            m=im.copy()
            for (x,y,w,h),t0 in rs:
                f=min(max((k-t0)/9,0),1)
                if f>0:
                    x0,y0,x1,y1=[int(v) for v in(x*3-6,y*3-700,x*3+(w*3+6)*f,(y+h)*3-700)]
                    m[y0:y1,x0:x1]=(m[y0:y1,x0:x1]*np.array([.35,.9,1.])).astype(np.uint8)
            yield fit(m,.5,.5,1+(z1-1)*k/n)
g=np.clip((np.arange(PH)-780)/(PH-1-780),0,1); g=1-g*g*(3-2*g); M=g[:,None,None].astype(np.float32)
i=sp.Popen(f'ffmpeg -v error -i main.mp4 -vf scale={W}:{H}:flags=lanczos,unsharp=5:5:0.4 -vsync 0 -f rawvideo -pix_fmt bgr24 -',shell=True,stdout=sp.PIPE)
o=sp.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -i main.mp4 -map 0:v -map 1:a -vf format=yuv420p -c:v libx264 -preset faster -crf 17 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a copy -movflags +faststart out.mp4',shell=True,stdin=sp.PIPE)

g=np.clip((np.arange(PH)-780)/(PH-1-780),0,1); g=1-g*g*(3-2*g); M=g[:,None,None].astype(np.float32)

from PIL import Image,ImageDraw,ImageFont,ImageFilter
import re
NEW=1950; m=lambda i:i if i<1705 else i+14 if i<1923 else i+16      # quadro novo -> quadro da gravacao (cortes da usuaria)
Z=[(206,342,1.32,1.46),(719,829,1.46,1.32),(1240,1344,1.32,1.46),(1522,1618,1.46,1.32),(1618,1740,1.32,1.46),(1740,1833,1.33,1.23),(1833,1967,1.23,1.33)]
CARD0=1777; FX,FY=.47*W,1090                                        # card entra; centro do rosto na gravacao
FONT='fonts/Montserrat-ExtraBold.ttf' if os.path.exists('fonts') else '../v7/fonts/Montserrat-ExtraBold.ttf'
def aff(f,z,ax,ay,tx,ty): return cv2.warpAffine(f,np.float32([[z,0,tx-ax*z],[0,z,ty-ay*z]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def solo(f,n):
    for a,b,z0,z1 in Z:
        if a<=n<b:
            u=(n-a)/(b-a-1); u=.75*u+.25*u*u*(3-2*u); return aff(f,z0+(z1-z0)*u,FX,FY,.5*W,960 if a>=1740 else 830)
    raise SystemExit(n)
WD=json.load(open(D+'w0.json')); CAP=[]
for k,w in enumerate(WD):
    nx=WD[k+1]['s'] if k+1<len(WD) else w['e']+.4; CAP.append((w['s'],min(nx,w['e']+.35),re.sub(r'[.,!?;:]','',w['w']).lower()))
_c={}
def spr(t,size):
    if (t,size) not in _c:
        f=ImageFont.truetype(FONT,size); L=t.split('\n'); lh=int(size*1.14); w=int(max(f.getlength(x) for x in L))+20; im=Image.new('L',(w,lh*len(L)+20),0)
        for j,x in enumerate(L): ImageDraw.Draw(im).text((w//2,10+lh*j+lh//2),x,font=f,fill=255,anchor='mm')
        _c[t,size]=np.array(im).astype(np.float32)/255
    return _c[t,size]
def put(fr,t,size,cy,dark=.62,pad=(30,14)):
    a=spr(t,size); h,w=a.shape; px,py=110,90; x0,y0=540-w//2-px,cy-h//2-py; x0=max(x0,0); r=fr[y0:y0+h+2*py,x0:x0+w+2*px].astype(np.float32); ox=540-w//2-x0
    k=np.zeros(r.shape[:2],np.float32); cv2.rectangle(k,(ox-pad[0]+10,py-pad[1]+10),(ox+w+pad[0]-10,py+h+pad[1]-10),1,-1); k=cv2.GaussianBlur(k,(0,0),20)[...,None]
    b=cv2.GaussianBlur(r,(0,0),16)*dark; r=r*(1-k)+b*k; sh=np.zeros(r.shape[:2],np.float32); sh[py+3:py+3+h,ox:ox+w]=a; r*=1-.55*cv2.GaussianBlur(sh,(0,0),4)[...,None]
    q=np.zeros_like(sh); q[py:py+h,ox:ox+w]=a; r=r*(1-q[...,None])+255*q[...,None]; fr[y0:y0+h+2*py,x0:x0+w+2*px]=r.astype(np.uint8)
CW=680; _k=cv2.imread(D+'card.jpg'); CD=cv2.resize(_k,(CW,round(_k.shape[0]*CW/_k.shape[1])),interpolation=cv2.INTER_AREA)
def card(fr,i):
    u=min(max((i-CARD0+1)/10,0),1); u=1-(1-u)**3
    if u<=0: return
    h=CD.shape[0]; y=round(185-(1-u)*(185+h)); x=540-CW//2; s=np.zeros((H,W),np.float32); cv2.rectangle(s,(x,y+8),(x+CW,y+h+8),1,-1); s=cv2.GaussianBlur(s[:700],(0,0),18)[...,None]
    fr[:700]=(fr[:700]*(1-.35*s)).astype(np.uint8); a=max(y,0); fr[a:y+h,x:x+CW]=CD[a-y:]
gens={}
def frame(f,i,gen=True):
    n=m(i); t=i/30; j=next((j for j,p in enumerate(P) if p[0]<=n<p[1]),None)
    if n<206: f=aff(f,1.13,.47*W,944,.485*W,944); cy=1530
    elif j is None: f=solo(f,n); cy=1440 if n>=1740 else 1330
    else:
        p=P[j]; f=aff(f,1.14,.47*W,839,.485*W,839+SH); cy=1530
        if j not in gens:
            gens[j]=src(p)
            if not gen:
                for _ in range(n-p[0]): next(gens[j])
        q=next(gens[j]).astype(np.float32)
        if gen and j and P[j-1][1]==p[0] and n-p[0]<8 and j-1 in gens: u=(n-p[0]+1)/9; q=next(gens[j-1]).astype(np.float32)*(1-u)+q*u
        f[:PH]=(q*M+f[:PH]*(1-M)).astype(np.uint8)
    f=f.copy()
    if n<206: put(f,'ATÉ QUANDO\nA CHUPETA?',82,850,.5)
    if i>=CARD0: card(f,i)
    for a,b,s in CAP:
        if a<=t<b: put(f,s,54,cy)
    return f
def rd(ns):
    a,b=min(ns),max(ns); q=sp.Popen(['ffmpeg','-v','error','-i','main.mp4','-vf',f"select='between(n,{a},{b})',scale={W}:{H}:flags=lanczos,unsharp=5:5:0.7",'-vsync','0','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=sp.PIPE); S=set(ns)
    for n in range(a,b+1):
        d=q.stdout.read(W*H*3)
        if n in S: yield np.frombuffer(d,np.uint8).reshape(H,W,3)
    q.kill()
cv2.setNumThreads(1)
if sys.argv[1]=='t':
    I=[int(x) for x in sys.argv[3:]]; cv2.imwrite(sys.argv[2],np.hstack([cv2.resize(frame(f,i,False),(360,640),interpolation=cv2.INTER_AREA) for f,i in zip(rd([m(i) for i in I]),I)]))
else:
    a,b=int(sys.argv[3]),int(sys.argv[4])
    o=sp.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -threads 1 -preset faster -crf 18 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -video_track_timescale 15360 {sys.argv[2]}',shell=True,stdin=sp.PIPE); k=0
    for f,i in zip(rd([m(i) for i in range(a,b)]),range(a,b)): o.stdin.write(frame(f,i).tobytes()); k+=1
    o.stdin.close(); o.wait(); print(a,b,k)
