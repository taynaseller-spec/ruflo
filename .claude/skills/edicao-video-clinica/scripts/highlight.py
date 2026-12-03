"""Overlay an animated 'destaque' on a rendered full-screen B-roll segment.
usage: highlight.py in.mp4 landmarks.json out.mp4 kind(jaw|glow) t_start t_draw"""
import sys, json, cv2, numpy as np, subprocess, math
inp,lmf,out,kind=sys.argv[1:5]; T0=float(sys.argv[5]); TD=float(sys.argv[6])
L=json.load(open(lmf)); cap=cv2.VideoCapture(inp); W,H=int(cap.get(3)),int(cap.get(4))
JAW=[361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132]
# temporal smoothing of landmarks (fill gaps, EMA both ways)
last=None; A=[]
for x in L:
    if x is not None: last=np.array(x)
    A.append(last)
nxt=None
for i in range(len(A)-1,-1,-1):
    if A[i] is None: A[i]=nxt
    else: nxt=A[i]
A=np.array(A); S=A.copy()
for i in range(1,len(S)): S[i]=0.55*S[i-1]+0.45*A[i]
for i in range(len(S)-2,-1,-1): S[i]=0.55*S[i+1]+0.45*S[i]
ease=lambda u:1-(1-min(max(u,0),1))**3
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-',
  '-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-an',out],stdin=subprocess.PIPE)
def star(img,c,r,col):
    pts=[]
    for k in range(8):
        a=k*math.pi/4; rr=r if k%2==0 else r*0.18
        pts.append((c[0]+rr*math.cos(a-math.pi/2),c[1]+rr*math.sin(a-math.pi/2)))
    cv2.fillPoly(img,[np.int32(pts)],col,cv2.LINE_AA)
i=0
while True:
    ok,f=cap.read()
    if not ok: break
    t=i/30; P=S[min(i,len(S)-1)]; fo=f.astype(np.float32)
    if kind=='jaw':
        u=ease((t-T0)/TD)
        if u>0:
            pts=np.array([P[j] for j in JAW]); m=len(pts)//2   # chin in the middle: draw outward from the chin
            n=max(1,int(round(u*m)))
            segs=[pts[m-n:m+1],pts[m:m+n+1]]
            lay=np.zeros((H,W),np.float32)
            for sgm in segs: cv2.polylines(lay,[np.int32(sgm*1)],False,1.0,7,cv2.LINE_AA)
            dot=pts[m-n] if n<=m else None
            glow=cv2.GaussianBlur(lay,(0,0),14)*1.6
            puls=1+0.15*math.sin(max(t-T0-TD,0)*6) if u>=1 else 1
            a=np.clip(lay*0.95+glow*0.55*puls,0,1)[...,None]
            col=np.array([200,235,255],np.float32)   # warm white (BGR)
            fo=fo*(1-a)+col*a
            for e in (segs[0][0],segs[1][-1]):   # bright tips while drawing
                if u<1: cv2.circle(fo,tuple(np.int32(e)),9,(255,255,255),-1,cv2.LINE_AA)
    else:  # glow: luminous skin = soft bloom on cheekbones + twinkling sparkles
        for k,(j,dt,r) in enumerate([(50,0.0,46),(280,0.12,46),(151,0.28,34),(205,0.40,26),(425,0.48,30)]):
            u=(t-T0-dt)/0.5
            if u<0: continue
            c=P[j]+([0,-40] if j==151 else [0,0])
            s=math.sin(min(u,1)*math.pi/2)*(0.75+0.25*math.cos((t-T0-dt)*7))
            if j in (50,280):
                bl=np.zeros((H,W),np.float32); cv2.circle(bl,tuple(np.int32(c)),110,1.0,-1,cv2.LINE_AA)
                bl=cv2.GaussianBlur(bl,(0,0),60)*0.28*min(u,1)
                fo=fo+(255-fo)*bl[...,None]
            st_=np.zeros((H,W),np.float32); off=np.array([40,-50]) if j in (50,280) else np.array([0,0])
            star(st_,c+off,r*s,1.0); g=cv2.GaussianBlur(st_,(0,0),8)
            a=np.clip(st_+g*0.9,0,1)[...,None]; fo=fo*(1-a)+255*a
    p.stdin.write(np.clip(fo,0,255).astype(np.uint8).tobytes()); i+=1
p.stdin.close(); p.wait(); print(out,i)
