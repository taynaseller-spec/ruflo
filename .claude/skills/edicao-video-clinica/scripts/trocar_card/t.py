# troca o card do perfil já gravado no vídeo: o novo segue a base do antigo quadro a quadro. uso: t.py entrada saida quadro_inicial altura_antiga base_no_quadro_inicial x_esq x_dir do antigo
import cv2,numpy as np,subprocess,sys
from PIL import Image,ImageDraw
V,O,S,H0,B0=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]);x1,x2=int(sys.argv[6]),int(sys.argv[7]);X=[*range(x1+4,x1+12),*range(x2-12,x2-4)];E=1.5
m=cv2.imread('card.jpg')[148:];H=round((H0+10)*E);L=round(H*m.shape[1]/m.shape[0]);m=cv2.resize(m,(L,H),interpolation=3)
P=50;a=Image.new('L',(L*4,H*4));ImageDraw.Draw(a).rounded_rectangle([0,0,L*4-1,H*4-1],32*4,fill=255);a=np.array(a.resize((L,H),1))/255.
A=np.pad(a,P);SH=cv2.GaussianBlur(A,(0,0),14)*.28;M=cv2.copyMakeBorder(m,P,P,P,P,cv2.BORDER_REPLICATE).astype(float)
c=cv2.VideoCapture(V);p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -i {V} -map 0:v -map 1:a -c:a copy -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709 -movflags +faststart {O}",shell=True,stdin=subprocess.PIPE)
i=0;x0=540-L//2-P;b=B0
while 1:
    k,im=c.read()
    if not k:break
    F=cv2.resize(im,(1080,1920),interpolation=cv2.INTER_LANCZOS4)
    if i>=S:
        g=im.min(2)[:,X].min(1);q=np.where(g[:560]>222)[0]   # colunas só de branco, perto das bordas do card antigo
        if i>S and len(q)>8:b=max(b,int(q[-1]))
        y=round((b+6)*E)-H-P;u=max(0,-y);h=A.shape[0]
        R=F[y+u:y+h,x0:x0+A.shape[1]].astype(float);s=SH[u:,:,None];t=A[u:,:,None];F[y+u:y+h,x0:x0+A.shape[1]]=np.clip(R*(1-s)*(1-t)+M[u:]*t,0,255)
    if S<=i<S+16:print(i,b,end=' ')
    p.stdin.write(F.tobytes());i+=1
p.stdin.close();p.wait();print(O,i,L,H)
