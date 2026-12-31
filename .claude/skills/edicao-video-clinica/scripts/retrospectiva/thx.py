# "Obrigada, 2026": mesma grade de cortes da referencia "Thanks, 2026" (213 quadros, piscadas pretas de 3), texto fixo no centro
import sys,re
A=sys.argv[:];src=open('fin7.py').read();sys.argv=['x','n']
g={};exec(src[:src.index('L=list(items())')],g);sys.argv=A
import cv2,numpy as np,subprocess
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920;P='P'
# (imagem, quadros, centro x, primeiro quadro do clipe)
S=[(P,3),('k',8,.5,2),(P,3),(47,4,.5,0),('l',9,.5,2),('e',8,.5,4),(8,9,.5,0),(49,7,.5,0),(13,12,.55,0),('d',13,.5,2),(P,3),('a',9,.5,4),('f',23,.5,18),
(P,3),(12,6,.5,0),('i',9,.5,4),(P,3),(14,6,.5,0),(P,3),('g',5,.5,4),(11,9,.54,0),(28,7,.5,0),('c',9,.5,4),('m',8,.5,4),(31,8,.5,0),(29,8,.38,0),(P,3),(2,5,.42,0),(P,3),('n',7,.5,14)]
assert sum(s[1] for s in S)==213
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
    if s[0]==P:o=np.zeros((H,W,3),np.float32)
    elif isinstance(s[0],str):o=g['fill'](cv2.imread(f'cl/{s[0]}_{s[3]+f+1:02d}.jpg'),H,.5,.5,1).astype(np.float32)
    else:o=g['shot'](s[0],s[2],f,s[1],i).astype(np.float32)
    o=o*(1-TB);return (o*(1-TA)+255*TA).astype(np.uint8)
if A[1]=='t':
    R=[];p=0
    for s in S:R.append(cv2.resize(frame(p+s[1]//2),(216,384),interpolation=3));p+=s[1]
    cv2.imwrite('t9.jpg',np.vstack([np.hstack(R[q:q+10]) for q in(0,10,20)]))
else:
    p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -crf 16 -preset medium -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 thx.mp4'.split(),stdin=subprocess.PIPE)
    for f in range(213):p.stdin.write(frame(f).tobytes())
    p.stdin.close();p.wait()
