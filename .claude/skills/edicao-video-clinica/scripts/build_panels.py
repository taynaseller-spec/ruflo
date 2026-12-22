import cv2,numpy as np,subprocess as sp,os,sys
from concurrent.futures import ThreadPoolExecutor
cv2.setNumThreads(1); W,PH=1080,945; os.makedirs('panel',exist_ok=True)
# f0 f1 origem ss cx cy zoom0 zoom1 (origem '3d:' = sequencia renderizada)
P=[(578,641,'5983662',.35,.5,.5,1.05,1.05),(641,769,'3d:lingua',0,.5,.5,1,1),(915,1097,'3d:fio',0,.5,.5,1,1),
(1161,1302,'3d:jato',0,.5,.5,1,1),(1302,1388,'7788358',1.5,.62,.5,1.1,1.1),
(1525,1593,'4631137',4.5,.56,.59,1.45,1.45),(1593,1671,'14527415',2.0,.72,.5,1.05,1.05),(1671,1761,'6762628',6,.56,1,1.2,1.2),
(2296,2364,'6762646',2,.5,.58,1.1,1.1),(2532,2625,'8160071',5,.57,.45,1,1)]
def fit(im,cx,cy,z):
    h,w=im.shape[:2]; s=max(W/w,PH/h)*z; cw,ch=W/s,PH/s
    x=min(max(cx*w-cw/2,0),w-cw); y=min(max(cy*h-ch/2,0),h-ch)
    return cv2.warpAffine(im,np.float32([[s,0,-x*s],[0,s,-y*s]]),(W,PH),flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC)
def src(p):
    a,b,i,ss,cx,cy,z0,z1=p; n=b-a+8; last=None
    if i[:3]=='3d:':
        for k in range(n):
            f=f'three/q/{i[3:]}_{k:04d}.jpg'
            if os.path.exists(f): last=fit(cv2.imread(f),cx,cy,1)
            elif k<b-a: raise SystemExit('FALTOU '+f)
            yield last
        return
    w,h=map(int,sp.check_output(f'ffprobe -v error -select_streams v -show_entries stream=width,height -of csv=p=0 clips/{i}.mp4',shell=True).decode().strip().split(',')[:2])
    if max(w,h)>2000: r=1920/min(w,h)*.75 if h>w else 2048/w; w,h=[int(v*r)//2*2 for v in(w,h)]
    q=sp.Popen(f'ffmpeg -v quiet -ss {ss} -i clips/{i}.mp4 -an -vf scale={w}:{h} -fps_mode passthrough -frames:v {n} -f rawvideo -pix_fmt bgr24 -',shell=True,stdout=sp.PIPE)
    for k in range(n):
        d=q.stdout.read(w*h*3)
        if len(d)==w*h*3: last=fit(np.frombuffer(d,np.uint8).reshape(h,w,3),cx,cy,z0+(z1-z0)*k/n)
        else: print('FALTOU',i,k)
        yield last
def faz(j):
    p=P[j]; a,b=p[:2]; g=src(p); prev=None
    if j and P[j-1][1]==a: prev=src(P[j-1]); [next(prev) for _ in range(P[j-1][1]-P[j-1][0])]
    o=sp.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{PH+1} -r 30 -i - -vf scale=out_color_matrix=bt709 -c:v libx264 -threads 1 -preset fast -crf 12 -pix_fmt yuv420p -colorspace bt709 panel/{a:04d}.mp4',shell=True,stdin=sp.PIPE)
    for k in range(b-a):
        t=next(g)
        if prev and k<8: u=(k+1)/9; t=cv2.addWeighted(next(prev),1-u,t,u,0)
        o.stdin.write(np.vstack([t,t[-1:]]).tobytes())
    o.stdin.close(); assert o.wait()==0; return a
if __name__=='__main__':
    js=[j for j,p in enumerate(P) if len(sys.argv)<2 or str(p[0]) in sys.argv[1:]]
    with ThreadPoolExecutor(4) as e: print(list(e.map(faz,js)))
