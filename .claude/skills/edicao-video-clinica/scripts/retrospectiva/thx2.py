# "Obrigada, 2026": mesma grade de cortes da referencia "Thanks, 2026" (213 quadros, piscadas pretas de 3), texto fixo no centro
import sys,re
A=sys.argv[:];src=open('fin7.py').read();sys.argv=['x','n']
g={};exec(src[:src.index('L=list(items())')],g);sys.argv=A
import cv2,numpy as np,subprocess
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920;P='P'
# todas as imagens da retrospectiva, 0,8 s por cena (75 BPM); grupos 2 batidas; clipe do dente 3; final 2
BT=24;N_={'f':3,'d':1,'n':2}
S=[(k,BT*(N_.get(k,2 if isinstance(k,tuple) else 1) if not isinstance(k,int) else 1),cx) for k,_,cx in g['S']]
N=sum(s[1] for s in S);BK={0,7,14,21,28,34,41,48,len(S)-1}
it=[q for k,_,_ in S for q in ([z[0] for z in k] if isinstance(k,tuple) else [k])];assert len(it)==64==len(set(it)),len(it)
def txt():
    m=Image.new('L',(W,H));d=ImageDraw.Draw(m)
    for s,f,y,tr in(('Obrigada, 2026',ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf',68),948,-2.5),('Até o ano que vem!',ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf',42),1016,-1.2)):
        x=(W-(sum(d.textlength(c,f)+tr for c in s)-tr))/2
        for c in s:d.text((x,y),c,255,f,anchor='ls');x+=d.textlength(c,f)+tr
    a=np.asarray(m).astype(np.float32)/255;b=np.clip(cv2.GaussianBlur(a,(0,0),9)*.75,0,.45);return a[...,None],b[...,None]
TA,TB=txt()
def frame(f):
    for i,s in enumerate(S):
        if f<s[1]:break
        f-=s[1]
    if i in BK and f<3:o=np.zeros((H,W,3),np.float32)
    else:o=g['shot'](s[0],s[2],f,s[1],i).astype(np.float32)
    o=o*(1-TB);return (o*(1-TA)+255*TA).astype(np.uint8)
if A[1]=='t':
    R=[];p=0
    for s in S:R.append(cv2.resize(frame(p+s[1]//2),(180,320),interpolation=3));p+=s[1]
    while len(R)%14:R.append(R[0]*0)
    cv2.imwrite('t10.jpg',np.vstack([np.hstack(R[q:q+14]) for q in range(0,len(R),14)]));print(len(S),N,N/30,N/BT)
    p=0;B=[]
    for i,s in enumerate(S):
        if i in BK:B.append(p/30)
        p+=s[1]
    open('bk.txt','w').write(' '.join(map(str,B)))
else:
    q=int(A[2]);p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -crf 17 -preset fast -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 y{q}.mp4'.split(),stdin=subprocess.PIPE)
    for f in range(q*N//4,(q+1)*N//4):p.stdin.write(frame(f).tobytes())
    p.stdin.close();p.wait()
