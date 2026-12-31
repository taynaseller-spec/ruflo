# troca o card que sobe: segue o topo do antigo quadro a quadro. t3.py n [t quadros..]
import cv2,numpy as np,subprocess,sys
from PIL import Image,ImageDraw
cv2.setNumThreads(1);n=int(sys.argv[1]);E=1.5
# x, largura, altura do antigo; primeiro quadro; topo por quadro
C={1:(103,516,299,3036,[1233,1169,1102,1037,976,919,869,827,792,766,747,734,726,724]),
2:(139,444,265,2259,[1223,1157,1092,1031,975,925,882,848,821,801,789,782,779]),
3:(127,468,274,1878,[1214,1149,1083,1017,953,892,836,787,745,712,687,668,656,649,647]),
4:(107,507,290,1772,[800,753,743,732,729,727,726])}
x,w,h,S,Y=C[n];g=5 if n<4 else 3;L,H=round((w+2*g)*E),round((h+2*g)*E);AL=[.3,.72,.88] if n==4 else []
m=cv2.imread('src/card.jpg')[148:];q=L*.985/m.shape[1];m=cv2.resize(m,None,fx=q,fy=q,interpolation=3);t=H-m.shape[0];l=L-m.shape[1];print(n,L,H,'sobra',t)
m=cv2.copyMakeBorder(m,t//2,t-t//2,l//2,l-l//2,0,value=(255,)*3);P=50;R=34 if n==4 else 22
a=Image.new('L',(L*4,H*4));ImageDraw.Draw(a).rounded_rectangle([0,0,L*4-1,H*4-1],R*4-(40 if n==4 else 0),fill=255);a=np.float32(a.resize((L,H),1))/255
A=np.pad(a,P);SH=cv2.GaussianBlur(A,(0,0),14)*.28
if n==4:SH[:P+4]=0
A=A[...,None];SH=SH[...,None];M=cv2.copyMakeBorder(m,P,P,P,P,cv2.BORDER_REPLICATE).astype(np.float32)
T=[int(v) for v in sys.argv[3:]];s0=min(T+[S-1]) if T else 0
if n==4 and T:s0=S-1
d=subprocess.Popen(f"ffmpeg -v quiet -i src/v{n}.mp4 -vf select='gte(n\\,{s0})',scale=1080:1920:flags=lanczos:in_color_matrix=bt709 -fps_mode passthrough -f rawvideo -pix_fmt bgr24 -",shell=True,stdout=-1)
if not T:e=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -vn -i src/v{n}.mp4 -map 0:v -map 1:a -c:a copy -c:v libx264 -preset veryfast -crf 16 -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart ../ralph-{n}-card-novo.mp4",shell=True,stdin=-1)
i=s0;o=[];x0=round((x-g)*E)-P;cl=None
while 1:
    b=d.stdout.read(1080*1920*3)
    if len(b)<1080*1920*3:break
    F=np.frombuffer(b,np.uint8).reshape(1920,1080,3)
    if n==4 and i==S-1:cl=F.copy()
    if i>=S:
        F=F.copy();k=i-S;y=round((Y[min(k,len(Y)-1)]-g)*E)-P;al=AL[k] if k<len(AL) else 1
        if n==4 and k<4:   # card antigo entra transparente: fundo limpo do quadro anterior
            z=np.zeros((1920,1080),np.float32);z[1083:1640,140:945]=1;z=cv2.GaussianBlur(z,(0,0),5)[...,None];z[:1080]=0;F=(F*(1-z)+cl*z).astype(np.uint8)
        v=min(1920,y+A.shape[0])-y;D=F[y:y+v,x0:x0+A.shape[1]];D[:]=np.clip(D*(1-SH[:v]*al)*(1-A[:v]*al)+M[:v]*A[:v]*al,0,255)
    if T:
        if i in T:o.append(cv2.resize(F[1000:],None,fx=.36,fy=.36,interpolation=3))
        if i>max(T):break
    else:e.stdin.write(F.tobytes())
    i+=1
if T:cv2.imwrite(f't{n}.png',np.hstack(o))
else:e.stdin.close();e.wait();print(n,i)
