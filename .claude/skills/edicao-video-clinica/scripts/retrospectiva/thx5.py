# "Obrigada, 2026": mesma grade de cortes da referencia "Thanks, 2026" (213 quadros, piscadas pretas de 3), texto fixo no centro
import sys,re
A=sys.argv[:];src=open('fin7.py').read();sys.argv=['x','n']
g={};exec(src[:src.index('L=list(items())')],g);sys.argv=A
import cv2,numpy as np,subprocess
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920;P='P'
# grade da referencia (quadros por cena; 0 = piscada preta de 3 antes da cena), repetida ate caber tudo
C1=[(1,8),(1,4),(0,9),(0,8),(0,9),(0,7),(0,12),(0,13),(1,9),(0,23),(1,6),(0,9),(1,6),(1,5),(0,9),(0,7),(0,9),(0,8),(0,8),(0,8),(1,5),(1,7)]
G=C1*2+[(1,8),(1,4),(0,9),(0,8),(0,9),(0,7),(0,12),(0,13),(1,9),(0,8),(1,23)]
al=[k for k,_,_ in g['S']];cxs={k:c for k,_,c in g['S']}
lg=[k for k in al if isinstance(k,tuple)];tr=[k for k in lg if 9 in[z[0] for z in k]][0];lg.remove(tr)
lg=[lg[0],lg[1],'f',lg[2],lg[3],tr,lg[4],'d','n']   # cenas longas nas vagas longas
sh=[k for k in(47,12,14,2,49,29,8)];md=[k for k in al if k not in lg and k not in sh]
S=[]
for p,n in G:
    k=(lg if n>=12 else sh if n<=5 else md).pop(0)
    S.append((k,(45 if k=='f' else n)+3*p,cxs[k]))
assert not(lg or sh or md),(lg,sh,md)
S.append((50,30,.5))  # por do sol fecha o video, 1 s
# musica da cliente: 1 imagem por batida real (batidas medidas na gravacao, nao andamento fixo)
B_=np.load('../w55/beats.npy')[136:198];B_=B_-B_[0]
NB=lambda k:3 if k=='f' else 2 if k in('n',50) or k==tr else 1
q=0;S2=[]
for k,_,c in S:a=round(B_[q]*30);q+=NB(k);S2.append((k,round(B_[q]*30)-a,c))
assert q==61,q
S=S2
BK={i for i,(p,_) in enumerate(G) if p};N=sum(s[1] for s in S);BT=1
it=[q for k,_,_ in S for q in ([z[0] for z in k] if isinstance(k,tuple) else [k])];assert len(it)==65==len(set(it)),len(it)
def txt():
    m=Image.new('L',(W,H));d=ImageDraw.Draw(m)
    for s,f,y,tr in(('Obrigada, 2026',ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf',68),947,-4.5),('Nos vemos no ano que vem!',ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf',41),1016,-1.2)):
        x=(W-(sum(d.textlength(c,f)+tr for c in s)-tr))/2
        for c in s:d.text((x,y),c,255,f,anchor='ls');x+=d.textlength(c,f)+tr
    a=np.asarray(m).astype(np.float32)/255;b=np.clip(cv2.GaussianBlur(a,(0,0),9)*.75,0,.45);return a[...,None],b[...,None]
TA,TB=txt()
OF={'f':14,'n':14,'k':2,'l':2}
def frame(f):
    for i,s in enumerate(S):
        if f<s[1]:break
        f-=s[1]
    if i+1 in BK and f>=s[1]-3:o=np.zeros((H,W,3),np.float32)
    else:o=g['shot'](s[0],s[2],f+OF.get(s[0],0),s[1],i).astype(np.float32)
    o=o*(1-TB);return (o*(1-TA)+255*TA).astype(np.uint8)
if A[1]=='t':
    R=[];p=0
    for s in S:R.append(cv2.resize(frame(p+s[1]//2),(180,320),interpolation=3));p+=s[1]
    while len(R)%14:R.append(R[0]*0)
    cv2.imwrite('t12.jpg',np.vstack([np.hstack(R[q:q+14]) for q in range(0,len(R),14)]));print(len(S),N,N/30,N/BT)
    p=0;B=[]
    for i,s in enumerate(S):
        if i in BK:B.append(p/30)
        p+=s[1]
    open('bk5.txt','w').write(' '.join(map(str,B)))
else:
    q=int(A[2]);p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -crf 17 -preset fast -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 v{q}.mp4'.split(),stdin=subprocess.PIPE)
    for f in range(q*N//4,(q+1)*N//4):p.stdin.write(frame(f).tobytes())
    p.stdin.close();p.wait()
