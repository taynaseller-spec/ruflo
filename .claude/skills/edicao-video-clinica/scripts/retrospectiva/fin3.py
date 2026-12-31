# Retrospectiva "recap": abertura P&B rapida, titulo no preto, cenas em tela cheia na batida (120 BPM)
import cv2,numpy as np,sys,subprocess
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920
# dupla: ((foto, altura, cx, cy), (foto, altura, cx, cy))
P=lambda a,ha,xa,ya,b,xb,yb:((a,ha,xa,ya),(b,H-ha,xb,yb))
S=[(34,1,.5),(11,1,.54),('m',1,.5),(P(18,960,.5,.5,33,.5,.5),1,0),(44,1,.5),('k',1,.5),(28,1,.5),(40,1,.6),('i',1,.5),(27,1,.6),('a',1,.5),(P(9,720,.5,.5,36,.4,.6),1,0),
(16,1,.5),(3,1,.5),(37,1,.62),('c',1,.5),(31,1,.5),('f',1,.5),(8,1,.5),('l',1,.5),(32,1,.55),('g',1,.5),(12,1,.5),('p',1,.5),(2,1,.42),('d',1,.5),(7,1,.55),('h',1,.5),
(15,1,.5),(17,1,.5),(10,1,.72),(39,1,.5),(26,1,.4),(13,1,.55),(45,1,.5),('n',2,.5)]
I=[('e',.5),(41,.5),(5,.45),(19,.5),(6,.56),(23,.8),('o',.5),(1,.5),(42,.5),(30,.5),(20,.45),(35,.5),(25,.62),('b',.5),(43,.7),(14,.5),(38,.5),(21,.5),(29,.38),(4,.5),(24,.5),(22,.5)]
def load(k):
    if k=='b': return cv2.imread('cl/b_12.jpg')
    im=cv2.imread(f'ft/{k:02d}.jpg')
    if k==8: im=im[494:1860,145:914]
    if k==21: im=im[:1278]
    if k==22: im=im[14:]
    if k in(19,30): im=im[130:-180,230:-230]
    return im
def fill(im,hh,cx,cy,z):
    h,w=im.shape[:2];s=max(W/w,hh/h)*z
    x=np.clip(cx*w*s-W/2,0,w*s-W);y=np.clip(cy*h*s-hh/2,0,h*s-hh);q=s
    if s<.7:im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA);q=1
    return cv2.warpAffine(im,np.float32([[q,0,-x],[0,q,-y]]),(W,hh),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
C={}
def ph(k):
    if k not in C:
        if len(C)>3:C.clear()
        C[k]=load(k)
    return C[k]
def shot(k,cx,j,n,i):
    z=1+.045*((j/max(n-1,1)) if i%2 else 1-j/max(n-1,1))
    if isinstance(k,tuple): return np.vstack([fill(ph(a),h,x,y,z) for a,h,x,y in k])
    if k=='b': return fill(ph(k),H,cx,.5,z)
    if isinstance(k,str): return fill(cv2.imread(f'cl/{k}_{min(j,59 if k=="n" else 23)+1:02d}.jpg'),H,.5,.5,1)
    return fill(ph(k),H,cx,.5,z)
def title():
    m=Image.new('L',(W,H));d=ImageDraw.Draw(m);f=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf',104)
    for s,y in(('Retrospectiva',945),('2026',1050)):
        w=sum(d.textlength(c,f)-2 for c in s)+2;x=(W-w)/2
        for c in s:d.text((x,y),c,255,f,anchor='ls');x+=d.textlength(c,f)-2
    return cv2.cvtColor(np.asarray(m),cv2.COLOR_GRAY2BGR).astype(np.float32)
TT=title();BT=30*60/140;T=[];p=0
for k,n,cx in S:T.append((round(114+p*BT),round(114+(p+n)*BT)));p+=n
N=T[-1][1]
def frame(f):
    if f<66:
        k,cx=I[f//3];o=shot(k,cx,f%3+6,24,f//3);g=cv2.cvtColor(o,cv2.COLOR_BGR2GRAY).astype(np.float32)
        g=np.clip((g-128)*1.12+122,0,255).astype(np.uint8);return cv2.cvtColor(g,cv2.COLOR_GRAY2BGR)
    if f<114:return (TT*np.clip((f-72)/16,0,1)).astype(np.uint8)
    i=next(j for j,(a,b) in enumerate(T) if a<=f<b);a,b=T[i];return shot(S[i][0],S[i][2],f-a,b-a,i)
def items():
    for k,_,_ in S:
        if isinstance(k,tuple): yield from (q[0] for q in k)
        else: yield k
L=[q[0] for q in I]+list(items());assert len(L)==60==len(set(L)),(len(L),set(range(1,46))-set(L))
if sys.argv[1]=='t':
    R=[cv2.resize(frame((a+b)//2),(216,384),interpolation=cv2.INTER_AREA) for a,b in T]+[cv2.resize(frame(x),(216,384)) for x in range(1,66,3)]
    while len(R)%12:R.append(R[0]*0)
    cv2.imwrite('t3.jpg',np.vstack([np.hstack(R[q:q+12]) for q in range(0,len(R),12)]));print(N,N/30)
else:
    q=int(sys.argv[2]);P_=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -crf 16 -preset medium -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 m{q}.mp4'.split(),stdin=subprocess.PIPE)
    for f in range(q*N//4,(q+1)*N//4):P_.stdin.write(frame(f).tobytes())
    P_.stdin.close();P_.wait()
