import numpy as np,wave
from scipy.signal import stft
w=wave.open('a.wav');R=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768.
H=256;f,t,Z=stft(x,R,nperseg=1024,noverlap=1024-H);S=np.log1p(200*np.abs(Z))
o=np.maximum(0,np.diff(S,axis=1)).sum(0);o=np.r_[0,o];o-=np.convolve(o,np.ones(87)/87,'same');o=np.maximum(o,0);fr=R/H
low=np.maximum(0,np.diff(S[(f<130)],axis=1)).sum(0);low=np.r_[0,low]
np.savez('o.npz',o=o,low=low,fr=fr)
ac=lambda y:np.correlate(y-y.mean(),y-y.mean(),'full')[len(y)-1:]
for a in range(0,246,15):
    y=o[int(a*fr):int((a+15)*fr)];r=ac(y)
    b=np.arange(100,170,.1);s=[sum(np.interp(k*60/q*fr,np.arange(len(r)),r) for k in(1,2,4,8)) for q in b]
    s0=x[int(a*R):int((a+15)*R)];l=np.abs(Z[f<130][:,int(a*fr):int((a+15)*fr)]).mean()
    print(a,'bpm',round(b[int(np.argmax(s))],1),'rms',round(float(np.sqrt((s0**2).mean())),3),'grave',round(float(l)*1000,2))
