# troca o card que desce (com transparencia no comeco) seguindo a base do antigo, quadro a quadro
import cv2,numpy as np,subprocess
from PIL import Image,ImageDraw
B=dict(zip(range(64,79),(33,99,165,231,297,359,417,468,512,548,576,597,611,619,622)));E=1.5
m=cv2.imread('src/p.jpg')[128:];m=cv2.copyMakeBorder(m,74,54,24,24,0,value=(255,)*3);L=862;H=round(L*m.shape[0]/m.shape[1]);print(L,H,'antigo 807x456')
m=cv2.resize(m,(L,H),interpolation=3);P=50;a=Image.new('L',(L*4,H*4));ImageDraw.Draw(a).rounded_rectangle([0,0,L*4-1,H*4-1],32*4,fill=255);a=np.array(a.resize((L,H),1))/255.
A=np.pad(a,P)[...,None];S=(cv2.GaussianBlur(A[...,0],(0,0),14)*.28)[...,None];M=cv2.copyMakeBorder(m,P,P,P,P,cv2.BORDER_REPLICATE).astype(float)
d=subprocess.Popen("ffmpeg -v quiet -i src/a.mp4 -fps_mode passthrough -vf scale=1080:1920:flags=lanczos:in_color_matrix=bt709 -f rawvideo -pix_fmt bgr24 -",shell=True,stdout=-1)
e=subprocess.Popen("ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -vn -i a48.wav -map 0:v -map 1:a -c:a aac -b:a 192k -shortest -c:v libx264 -preset fast -crf 17 -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart ../video-diastema-card-novo.mp4",shell=True,stdin=-1)
i=0;x0=540-L//2-P;ex=(H-456)//2
while 1:
    b=d.stdout.read(1080*1920*3)
    if len(b)<1080*1920*3:break
    k=i-1199
    if k>=64:
        F=np.frombuffer(b,np.uint8).reshape(1920,1080,3).copy();y=round((B.get(k,622)+1)*E)+ex-H-P;u=max(0,-y);R=F[y+u:y+A.shape[0],x0:x0+A.shape[1]]
        R[:]=np.clip(R*(1-S[u:])*(1-A[u:])+M[u:]*A[u:],0,255);b=F.tobytes()
    e.stdin.write(b);i+=1
e.stdin.close();e.wait();print(i)
