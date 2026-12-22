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
# zoom so onde ela esta sozinha: (inicio, fim, z0, z1), trocando sempre em corte de tomada
Z=[(206,342,1,1.16),(719,829,1.16,1),(1240,1344,1,1.16),(1522,1618,1.16,1),(1618,1740,1,1.16),(1740,1833,1.16,1),(1833,1967,1,1.16)]
AX,AY=.46*W,.53*H
def zoom(f,n):
    for a,b,z0,z1 in Z:
        if a<=n<b:
            u=(n-a)/(b-a-1); u=.75*u+.25*u*u*(3-2*u); z=z0+(z1-z0)*u
            return cv2.warpAffine(f,np.float32([[z,0,AX*(1-z)],[0,z,AY*(1-z)]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    return f
gens={}; n=0
while True:
    d=i.stdout.read(W*H*3)
    if len(d)<W*H*3: break
    f=np.frombuffer(d,np.uint8).reshape(H,W,3); f=zoom(f,n)
    for j,p in enumerate(P):
        if p[0]<=n<p[1]:
            if j not in gens: gens[j]=src(p)
            t=next(gens[j]).astype(np.float32)
            if j and P[j-1][1]==p[0] and n-p[0]<8 and j-1 in gens:
                u=(n-p[0]+1)/9; t=next(gens[j-1]).astype(np.float32)*(1-u)+t*u
            f=np.vstack([np.repeat(f[:1],SH,0),f[:H-SH]])
            f[:PH]=(t*M+f[:PH]*(1-M)).astype(np.uint8)
    o.stdin.write(f.tobytes()); n+=1
o.stdin.close(); o.wait(); print('frames',n)
