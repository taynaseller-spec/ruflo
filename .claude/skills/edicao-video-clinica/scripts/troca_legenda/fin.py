# legenda padrao + card: python3 -I fin.py ini fim saida.mp4 | s f1 f2..
import cv2,numpy as np,json,sys,os,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter
cv2.setNumThreads(1); W=json.load(open('words.json'));A=json.load(open('al_pt.json')); FT=ImageFont.truetype('fonts/Montserrat-ExtraBold.ttf',48)
CY=1330; CAP=[]
for k,(w,a) in enumerate(zip(W,A)):
    t=w['w'].strip('.,?!'); t=t if t in('Brasil',) else t.lower(); s=a[0]-.03; n=A[k+1][0]-.03 if k+1<len(W) else 99
    CAP.append((s,min(n,a[1]+.3),t))
_c={}
def txt(t):
    if t not in _c:
        w=int(FT.getlength(t))+60; im=Image.new('L',(w,110),0); ImageDraw.Draw(im).text((w//2,55),t,font=FT,fill=255,anchor='mm'); _c[t]=np.array(im,np.float32)[...,None]/255
    return _c[t]
def soft(fr,w,h,CY):
    px,py=95,62; x0,x1=540-w//2-px,540+w//2+px; y0,y1=CY-h//2-py,CY+h//2+py; r=fr[y0:y1,x0:x1]; m=np.zeros(r.shape[:2],np.float32); cv2.rectangle(m,(px-17,py-9),(m.shape[1]-px+17,m.shape[0]-py+9),1,-1); m=cv2.GaussianBlur(m,(0,0),20)[...,None]
    b=cv2.GaussianBlur(r,(0,0),16).astype(np.float32)*.68; r[:]=(r*(1-m)+b*m).astype(np.uint8)
CW,CH=846,497; q0=Image.open('perfil.jpg').convert('RGB').resize((CW,475),Image.LANCZOS); q=Image.new('RGB',(CW,CH),(255,255,255)); q.paste(q0,(0,0)); m=Image.new('L',(CW*3,CH*3),0); ImageDraw.Draw(m).rounded_rectangle((0,0,CW*3-1,CH*3-1),102,fill=255); m=m.resize((CW,CH),Image.LANCZOS)
P=70; cm=np.zeros((CH+2*P,CW+2*P),np.float32); cm[P:-P,P:-P]=np.array(m,np.float32)/255; sh=cv2.GaussianBlur(np.roll(cm,10,0),(0,0),18)*.35; ci=np.zeros(cm.shape+(3,),np.float32); ci[P:-P,P:-P]=np.array(q)[...,::-1]
TOP={2740:936,2741:872,2742:806,2743:748,2744:695,2745:649,2746:612,2747:582,2748:560,2749:544}; TOP.update(json.load(open('top.json'),object_hook=lambda d:{int(k):v for k,v in d.items()}) if os.path.exists('top.json') else {})
def card(fr,i):
    if i<min(TOP): return
    y=round(TOP.get(i,531)*1.5)-30-P; x=540-CW//2-P; h=min(cm.shape[0],1920-y)
    if h<=0: return
    r=fr[y:y+h,x:x+cm.shape[1]]; f=r.astype(np.float32)*(1-sh[:h,:,None]); a=cm[:h,:,None]; r[:]=np.clip(f*(1-a)+ci[:h]*a,0,255).astype(np.uint8)
def comp(f,i):
    p=f'faixa/{i:05d}.png'
    if os.path.exists(p): f=f.copy(); f[820:960]=cv2.imread(p)
    fr=cv2.resize(f,(1080,1920),interpolation=cv2.INTER_CUBIC); card(fr,i); t=i/30
    cy=CY
    if i==2741: return fr            # card passando atras da palavra
    if i>=2742: cy=max(CY,round(TOP.get(i,531)*1.5)-30+CH+75-(12 if i>2749 else 0))
    for s,e,w in CAP:
        if s<=t<e:
            a=txt(w); soft(fr,a.shape[1]-60,52,cy); x=540-a.shape[1]//2; r=fr[cy-55:cy+55,x:x+a.shape[1]]; r[:]=(r*(1-a)+255*a).astype(np.uint8)
    return fr
c=cv2.VideoCapture('in.mp4')
if sys.argv[1]=='s':
    for i in map(int,sys.argv[2:]): c.set(1,i); cv2.imwrite(f'chk/s{i}.png',comp(c.read()[1],i))
else:
    a,b=int(sys.argv[1]),int(sys.argv[2]); c.set(1,a); ff=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -c:v libx264 -crf 17 -preset fast -threads 1 -pix_fmt yuv420p {sys.argv[3]}'.split(),stdin=subprocess.PIPE)
    for i in range(a,b):
        ok,f=c.read()
        if not ok: break
        ff.stdin.write(comp(f,i).tobytes())
    ff.stdin.close(); ff.wait()
