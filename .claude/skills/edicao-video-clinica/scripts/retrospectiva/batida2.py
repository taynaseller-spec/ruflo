import numpy as np
d=np.load('o.npz');o=d['o']/d['o'].std();fr=float(d['fr']);T=60/128.6*fr
C=o.copy();P=-np.ones(len(o),int)
for i in range(int(2*T),len(o)):
    j=np.arange(int(i-1.3*T),int(i-.75*T));s=C[j]-60*np.log((i-j)/T)**2;k=s.argmax();C[i]=o[i]+s[k];P[i]=j[k]
i=len(C)-int(T)+C[-int(T):].argmax();b=[]
while i>0:b.append(i);i=P[i]
b=np.array(b[::-1])/fr+512/22050*0;np.save('beats.npy',b)
for a in range(0,246,20):
    q=b[(b>=a)&(b<a+20)];v=np.diff(q);print(a,'bpm',round(60/v.mean(),2),'desvio ms',round(v.std()*1000,1))
