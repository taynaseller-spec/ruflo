# trilha propria, leve (piano suave + pad), 20.8 s; toque discreto em cada item
import numpy as np,wave
r=48000;D=20.8;n=int(D*r);y=np.zeros((n,2));rng=np.random.default_rng(3)
f=lambda m:440*2**((m-69)/12)
def add(s,t,v,p=0.):
    i=int(t*r);m=min(len(s),n-i)
    if m>0:y[i:i+m,0]+=s[:m]*v*(1-p);y[i:i+m,1]+=s[:m]*v*(1+p)
def piano(m,d=2.6):
    t=np.arange(int(d*r))/r;h=f(m);return sum(np.sin(2*np.pi*h*k*t*(1+.0002*k*k))*np.exp(-t*(1.1+.9*k))/k**1.7 for k in range(1,7))*np.minimum(t/.006,1)*np.minimum((d-t)/.2,1)
def pad(m,d):
    t=np.arange(int(d*r))/r;h=f(m);e=np.minimum(t/.9,1)*np.minimum((d-t)/.9,1);return sum(np.sin(2*np.pi*h*c*t+p) for c,p in((1,0),(1.003,1),(.997,2),(2,.5)))*e/4
B=60/92;bar=4*B                                                    # la maior: A F#m D E
CH=[(57,61,64,69),(54,57,61,66),(50,57,62,66),(52,56,59,64)]*2
for k,c in enumerate(CH):
    t=k*bar
    if t>=D:break
    for m in c:add(pad(m,bar+.9),t,.05,.3*np.sign(m-60))
    add(piano(c[0]-12,3.2),t,.16)
    for j,q in enumerate((0,2,3,1,2,3,2,1)):add(piano(c[q]+12),t+j*B/2+rng.normal(0,.004)+.004,.085+.02*(j%4==0),.25*np.sin(j))
R=np.exp(-np.arange(int(1.6*r))/r/.38)[:,None]*rng.normal(size=(int(1.6*r),2));L=1<<21
w=np.stack([np.fft.irfft(np.fft.rfft(y[:,c],L)*np.fft.rfft(R[:,c],L),L)[:n] for c in(0,1)],1);y+=w/np.abs(w).max()*np.abs(y).max()*.35
t=np.arange(int(.12*r))/r;P=np.sin(2*np.pi*(520*t+1500*t*t))*np.exp(-t/.03)*np.minimum(t/.003,1)
for k in range(10):add(P,.8+k*.95,.05)
e=np.minimum(np.arange(n)/r/.05,1)*np.minimum((n-np.arange(n))/r/1.4,1);y*=e[:,None]
o=wave.open('m.wav','wb');o.setnchannels(2);o.setsampwidth(2);o.setframerate(r);o.writeframes((y/np.abs(y).max()*.8*32767).astype(np.int16).tobytes())
