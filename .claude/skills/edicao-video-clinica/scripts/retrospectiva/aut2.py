import numpy as np,wave
R=48000;T=51.2;n=int(R*T);L=np.zeros(n+R);Rr=np.zeros(n+R);rg=np.random.default_rng(3)
def add(x,t,g=1,p=0):
    i=int(t*1.6*R);x=x[:n+R-i];L[i:i+len(x)]+=x*g*(1-max(p,0));Rr[i:i+len(x)]+=x*g*(1+min(p,0))
tt=lambda d:np.arange(int(d*R))/R
def kick():
    t=tt(.32);return np.sin(2*np.pi*(48*t+ (110/38)*(1-np.exp(-38*t))))*np.exp(-9*t)*np.minimum(1,t*900)
def noise(d,lo,hi,dec):
    x=rg.normal(size=int(d*R));F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/R);F[(f<lo)|(f>hi)]=0;x=np.fft.irfft(F,len(x));t=tt(d);return x/np.abs(x).max()*np.exp(-dec*t)
def key(f,d):
    t=tt(d);return sum(a*np.sin(2*np.pi*f*h*t)*np.exp(-(2.2+h*1.6)*t) for h,a in((1,1),(2,.45),(3,.18),(4,.08)))*np.minimum(1,t*250)*np.minimum(1,(d-t)*30)
m=lambda k:440*2**((k-69)/12)
ch=[(45,[57,64,67,71,72]),(41,[57,60,64,67,69]),(48,[55,60,64,67,71]),(43,[55,59,62,64,69])]
duck=np.ones(n+R)
K=kick();C=noise(.18,900,7000,26);H=noise(.05,7000,16000,90);O=noise(.14,6500,15000,28)
# 16 compassos a 75 BPM (tempos escritos a 120 e esticados 1,6x em add); acorde final com a ultima cena
for b in range(16):
    t0=b*2.0;ba,no=ch[b%4];z=b==15
    for q in ([0,.75,1.5] if not z else [0,.75]):
        for j,k in enumerate(no):add(key(m(k),1.5 if q else 2.0),t0+q+j*.004,.13 if not q else .09,(-.3,.2,-.1,.3,0)[j])
    for q in ((0,.75,1.25,1.5) if not z else (0,.75)):
        t=tt(.6);add((np.sin(2*np.pi*m(ba-12)*t)+.35*np.sin(4*np.pi*m(ba-12)*t))*np.exp(-3*t)*np.minimum(1,t*300)*np.minimum(1,(.6-t)*30),t0+q,.27)
    for q in range(2 if z else 4):
        add(K,t0+q*.5,.5)
        if q%2 and b>1:add(C,t0+q*.5,.17)
        if b>1:add(O,t0+q*.5+.25,.07,.15)
    for q in range(4 if z else 8):add(H,t0+q*.25,.05 if q%2 else .03,-.2)
    if not z:
        for j,q in enumerate((.25,.5,1.0,1.75) if b<8 else (.25,.5,.75,1.0,1.375,1.75)):add(key(m(no[(j*2+b)%5]+12),1.1),t0+q,.06,.35*(-1)**j)
for j,k in enumerate(ch[2][1]):add(key(m(k),1.6),31+j*.006,.15,(-.3,.2,-.1,.3,0)[j])
t=tt(1.6);add(np.sin(2*np.pi*m(36)*t)*np.exp(-2*t)*np.minimum(1,t*300)*np.minimum(1,(1.6-t)*20),31,.27);add(K,31,.5)
click=noise(.05,2500,11000,130)
for f in map(float,open('bk.txt').read().split()):
    add(click,f/1.6,.22);add(click,(f+.045)/1.6,.15)
X=np.stack([L,Rr],1)[:n]
w=X.copy();d=int(.6*R)
w[d:]+=.16*X[:-d,::-1];
f=np.ones(n);f[-int(.5*R):]=np.linspace(1,0,int(.5*R));w*=f[:,None];w=np.tanh(w*1.1)
w/=np.abs(w).max()/.8
o=wave.open('mt2.wav','wb');o.setnchannels(2);o.setsampwidth(2);o.setframerate(R);o.writeframes((w*32767).astype('<i2').tobytes())
