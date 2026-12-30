# camera lenta por fluxo optico (DIS) em paralelo: lento.py parte ini fim ; saida 300 quadros a partir de 193
import cv2,numpy as np,subprocess,sys
cv2.setNumThreads(1);c,a,b=map(int,sys.argv[1:]);NF=193;K=(NF-1)/299
i0=int(a*K);d=subprocess.Popen(f"ffmpeg -v error -threads 1 -ss {max(0,i0/30-.001):.4f} -i src/b.mov -an -vf scale=1080:1920:in_color_matrix=bt709 -f rawvideo -pix_fmt bgr24 -",shell=True,stdout=-1)
e=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset veryfast -crf 12 -g 12 -threads 1 -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 q{c}.mp4",shell=True,stdin=-1)
D=cv2.DISOpticalFlow_create(1);Y,X=np.mgrid[:1920,:1080].astype(np.float32);B={}
def ler(k):
    while max(B,default=i0-1)<k:
        z=d.stdout.read(1080*1920*3);n=max(B,default=i0-1)+1;B[n]=np.frombuffer(z,np.uint8).reshape(1920,1080,3) if len(z)==1080*1920*3 else B[n-1]
        for q in [q for q in B if q<n-2]:del B[q]
    return B[k]
g=lambda m:cv2.cvtColor(cv2.resize(m,(540,960),interpolation=3),6);U=lambda f:cv2.resize(cv2.GaussianBlur(f,(0,0),2),(1080,1920))*2;u=None
for i in range(a,b):
    p=min(i*K,NF-1);k=min(int(p),NF-2);t=p-k;A,C=ler(k),ler(k+1);A=B[k]
    if t<.02:o=A
    elif t>.98:o=C
    else:
        if u!=k:ga,gc=g(A),g(C);f,h=U(D.calc(ga,gc,None)),U(D.calc(gc,ga,None));u=k
        w=lambda m,v,s:cv2.remap(m,X+v[...,0]*s,Y+v[...,1]*s,1,borderMode=1)
        o=cv2.addWeighted(w(A,h,t),1-t,w(C,f,1-t),t,0)
    e.stdin.write(o.tobytes())
e.stdin.close();e.wait()
