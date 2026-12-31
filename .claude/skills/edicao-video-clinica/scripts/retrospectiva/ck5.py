import cv2,numpy as np,subprocess
from scipy.signal import stft
F='../video-obrigada-2026-v5.mp4'
c=cv2.VideoCapture(F);p=None;d=[];bl=[]
while 1:
    k,f=c.read()
    if not k:break
    g=cv2.resize(f,(54,96)).astype(float);bl.append(g[:35].mean()<6);d.append(0 if p is None else abs(g-p).mean());p=g
d=np.array(d);cu=[i for i in range(1,len(d)) if d[i]>12 and not bl[i]]
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',F,'-ac','1','-ar','22050','-f','f32le','-'],capture_output=True).stdout,np.float32)
f,t,Z=stft(x,22050,nperseg=1024,noverlap=896);S=np.log1p(200*abs(Z));o=np.r_[0,np.maximum(0,np.diff(S,axis=1)).sum(0)]
def sc(s):return np.mean([o[(t>i/30+s-.02)&(t<i/30+s+.02)].max() for i in cu if .3<i/30+s<28])
print('cortes',len(cu),'piscadas',sum(bl)//3,'intervalo',np.diff(cu).min(),np.diff(cu).max())
q=np.arange(-.24,.24,.02);v=[sc(s) for s in q];print('melhor desvio s',round(q[int(np.argmax(v))],2));print([(round(a,2),round(float(b))) for a,b in zip(q,v)])
