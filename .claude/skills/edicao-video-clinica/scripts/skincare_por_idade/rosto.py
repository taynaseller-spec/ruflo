import cv2,numpy as np
c=cv2.VideoCapture('src/a.mp4');d=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml')
C=[0,62,165,218,392,536,601,651,683,738,886,910,964,1022,1106,1161,1234,1323,1472,1555,1696,1767];i=0;R={}
while 1:
    o,f=c.read()
    if not o:break
    if i%6==0:
        b=d.detectMultiScale(cv2.cvtColor(f,6)[250:750],1.05,6,minSize=(110,110))
        if len(b):x,y,w,h=max(b,key=lambda b:b[2]);R[i]=(x+w/2,y+250+h/2,w)
    i+=1
for a,b in zip(C,C[1:]):
    v=np.array([R[k] for k in R if a<=k<b]);print(a,b,len(v),np.median(v,0).round() if len(v) else '-',v[:,1].min() if len(v) else '')
