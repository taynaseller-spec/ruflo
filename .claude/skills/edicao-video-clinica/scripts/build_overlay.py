# Meia tela em video que ja tem espaco acima da cabeca (video da chupeta). Copiar e ajustar a lista P.
import cv2,numpy as np,subprocess as sp,json
W,H,PH=1080,1920,945; SH=105; N=1967
# (inicio, fim, tipo, id, ss, cx, cy, zoom0, zoom1)
P=[(342,398,'v','6849022',2.0,.56,.5,1,1),
(398,435,'p','6134673',0,.52,.5,1,1.04),
(435,490,'v','7704860',3,.42,.5,1,1),
(490,545,'n','',0,0,0,1,1.03),
(545,589,'p','18642136',0,.60,.40,1.3,1.36),
(589,719,'v','7279101',1,.5,.42,1,1),
(829,900,'p','8504230',0,.40,.45,1,1.06),
(900,970,'p','6624183',0,.45,.4,1,1.06),
(1074,1157,'v','7918433',8.8,.6,.5,1,1),
(1157,1240,'v','7279100',2,.5,.42,1,1),
(1344,1396,'v','6392203',2,.5,.38,1,1),
(1396,1522,'v','7509035',7.5,.47,.5,1,1)]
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
gens={}; n=0
while True:
    d=i.stdout.read(W*H*3)
    if len(d)<W*H*3: break
    f=np.frombuffer(d,np.uint8).reshape(H,W,3)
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
