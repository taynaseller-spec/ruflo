import subprocess,numpy as np,cv2
from concurrent.futures import ThreadPoolExecutor as T
def go(a,b):
    f=np.frombuffer(subprocess.run(f'ffmpeg -v error -ss {a/30-.001:.4f} -i src/v0.mov -frames:v {b-a} -vf scale=540:-2 -f rawvideo -pix_fmt bgr24 -',shell=True,capture_output=True).stdout,np.uint8).reshape(-1,960,540,3)
    c=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml');I=[];P=[]
    for i in range(0,len(f),2):
        r=[q for q in c.detectMultiScale(cv2.cvtColor(f[i],6),1.05,5,minSize=(130,130),maxSize=(215,215)) if q[1]<340]
        if r:q=max(r,key=lambda q:q[2]);I.append(i);P.append((2*q[0]+q[2],2*q[1]+q[3],2*q[2]))
    P=np.array(P,float);n=len(f);X=np.array([np.interp(range(n),I,cv2.medianBlur(np.float32(P[:,k:k+1]),5)[:,0]) for k in range(3)]).T.astype(np.float32)
    return cv2.GaussianBlur(cv2.copyMakeBorder(X,60,60,0,0,cv2.BORDER_REPLICATE),(1,121),0,sigmaY=15)[60:-60]
with T(2) as t:A=list(t.map(lambda q:go(*q),[(428,508),(508,638)]))
X=np.vstack(A);np.save('tr.npy',X);print(X[::20].round().tolist())
