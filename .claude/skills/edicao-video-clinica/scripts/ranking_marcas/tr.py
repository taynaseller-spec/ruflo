# acompanha o rosto no take final (ela anda mais) com suavizacao forte
import subprocess,numpy as np,cv2
a,b=309,534;f=np.frombuffer(subprocess.run(f'ffmpeg -v error -ss {a/30-.001:.4f} -i src/v.mov -vf scale=540:-2 -f rawvideo -pix_fmt bgr24 -',shell=True,capture_output=True).stdout,np.uint8).reshape(-1,960,540,3)
c=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml');I=[];P=[]
for i in range(0,len(f),2):
    r=[q for q in c.detectMultiScale(cv2.cvtColor(f[i],6),1.05,5,minSize=(120,120),maxSize=(200,200)) if 240<q[1]+q[3]/2<440 and 160<q[0]+q[2]/2<330]
    if r:q=max(r,key=lambda q:q[2]);I.append(i);P.append((2*q[0]+q[2],2*q[1]+q[3]))
P=np.array(P,float);n=len(f);X=np.array([np.interp(range(n),I,cv2.medianBlur(np.float32(P[:,k:k+1]),5)[:,0]) for k in(0,1)]).T.astype(np.float32)
X=cv2.GaussianBlur(cv2.copyMakeBorder(X,60,60,0,0,cv2.BORDER_REPLICATE),(1,121),0,sigmaY=17)[60:-60];np.save('tr.npy',X);print(len(I),n,X[::20].round().tolist())
