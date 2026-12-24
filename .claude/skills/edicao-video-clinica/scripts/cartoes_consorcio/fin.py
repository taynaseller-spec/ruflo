import sys,json,subprocess,functools,numpy as np,cv2;sys.path.insert(0,'.');import cards
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1);W=json.load(open('words.json'));CX,CYL=540,1400
HIDE=[(25.3,26.9),(34.8,37.6)]          # o cartao ja diz a frase inteira
FO=ImageFont.truetype('fonts/Mont.ttf',50);FO.set_variation_by_axes([800])
@functools.lru_cache(60)
def leg(t):
    w=int(FO.getlength(t))+140;im=Image.new('L',(w,200));ImageDraw.Draw(im).text((w/2,100),t,255,font=FO,anchor='mm');a=np.float32(im)/255
    return a,np.clip(cv2.GaussianBlur(cv2.dilate(a,np.ones((13,13))),(0,0),13)*.7,0,1)
def cap(im,t):
    if any(a<=t<b for a,b in HIDE):return
    for q,w in enumerate(W):
        e=W[q+1]['s'] if q+1<len(W) else w['e']+.4
        if e-w['e']>.5:e=w['e']+.25
        if w['s']<=t<e:
            a,b=leg(w['w'].lower().strip('.,;:!?'));h,l=a.shape;R=im[CYL-100:CYL+100,CX-l//2:CX-l//2+l];R[:]=R*(1-b[...,None])+12*b[...,None];R[:]=R*(1-a[...,None])+255*a[...,None];return
PW=740;PT=40.62                            # perfil desce de cima em 'e me segue'
_p=cv2.imread('perfil.png');_p=cv2.resize(_p,(PW,int(_p.shape[0]*PW/_p.shape[1])),interpolation=cv2.INTER_AREA).astype(np.float32);PH=_p.shape[0]
_m=Image.new('L',((PW+120)*2,(PH+120)*2));ImageDraw.Draw(_m).rounded_rectangle([120,120,(60+PW)*2,(60+PH)*2],64,fill=255);PA=cv2.resize(np.asarray(_m),(PW+120,PH+120),interpolation=cv2.INTER_AREA).astype(np.float32)/255
PS=cv2.GaussianBlur(PA,(0,0),18)*.42;PI=cv2.copyMakeBorder(_p,60,60,60,60,cv2.BORDER_REPLICATE)
def perfil(im,t):
    if t<PT:return
    q=1-(1-min(1,(t-PT)/.36))**3;y=int(round(-PH-80+(450-PH/2-60+PH+80)*q));x=540-PW//2-60;c=max(0,-y)
    if c>=PH+120:return
    Z=im[y+c:y+PH+120,x:x+PW+120];s=PS[c:,:,None];a=PA[c:,:,None];Z[:]=Z*(1-s)+10*s;Z[:]=Z*(1-a)+PI[c:]*a
def quadro(i,f):
    im=cv2.resize(f,(1080,1920),interpolation=cv2.INTER_CUBIC).astype(np.float32);t=i/30+.001;cards.desenha(im,t);perfil(im,t);cap(im,t);return np.clip(im,0,255).astype(np.uint8)
def run(a,b,snk):
    p=subprocess.Popen(f"ffmpeg -v error -threads 1 -ss {max(0,a/30-.001):.4f} -i a.mp4 -frames:v {b-a} -f rawvideo -pix_fmt bgr24 -",shell=True,stdout=-1)
    for i in range(a,b):snk(quadro(i,np.frombuffer(p.stdout.read(1280*720*3),np.uint8).reshape(1280,720,3)))
if sys.argv[1]=='t':
    o=[]
    for i in map(int,sys.argv[3:]):run(i,i+1,lambda m:o.append(cv2.resize(m,None,fx=.35,fy=.35,interpolation=3)))
    cv2.imwrite(sys.argv[2],np.hstack(o))
else:
    c,a,b=map(int,sys.argv[2:5]);e=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset medium -crf 17 -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709 p{c}.mp4",shell=True,stdin=-1)
    run(a,b,lambda m:e.stdin.write(m.tobytes()));e.stdin.close();e.wait()
