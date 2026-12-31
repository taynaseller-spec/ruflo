import numpy as np,wave
R=48000;T=20.0;n=int(R*T);L=np.zeros(n+R);Rr=np.zeros(n+R);rg=np.random.default_rng(3)
def add(x,t,g=1,p=0):
    i=int(t*R);x=x[:n+R-i];L[i:i+len(x)]+=x*g*(1-max(p,0));Rr[i:i+len(x)]+=x*g*(1+min(p,0))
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
D=[]
for b in range(10):
    t0=b*2.0;ba,no=ch[b%4 if b<8 else 3 if b<9 else 2];last=b==9
    for q in ([0,.75,1.5] if not last else [0]):
        for j,k in enumerate(no):add(key(m(k),.7 if q else 1.1 if not last else 2.0),t0+q+j*.004,.13 if not q else .09,(-.3,.2,-.1,.3,0)[j])
    for q in ((0,.75,1.25,1.5) if not last else (0,)):
        t=tt(.4 if not last else 1.6);add((np.sin(2*np.pi*m(ba-12)*t)+.35*np.sin(4*np.pi*m(ba-12)*t))*np.exp(-(4 if not last else 2)*t)*np.minimum(1,t*300),t0+q,.27)
    for q in range(4):
        if last and q>0:break
        add(K,t0+q*.5,.62);D.append(t0+q*.5)
        if q%2 and b>0:add(C,t0+q*.5,.2)
        if b>0:add(O,t0+q*.5+.25,.09,.15)
    if not last:
        for q in range(8):add(H,t0+q*.25,.05 if q%2 else .03,-.2)
    if not last:
        for j,q in enumerate((.25,.5,1.0,1.75)):add(key(m(no[(j*2+b)%5]+12),.5),t0+q,.055,.35*(-1)**j)

# corta em 7,1 s: musica entra depois do primeiro preto; cliques leves nas piscadas
click=noise(.05,2500,11000,130)
n2=600*R//30;M=np.zeros((n2,2));M[4800:]=np.stack([L,Rr],1)[:n2-4800]
X=M.copy();d=int(.375*R);X[d:]+=.16*M[:-d,::-1]
for f in [float(x)*30 for x in open('bk3.txt').read().split()][1:]:
    for q,a in((0,.3),(.04,.2)):
        i=int((f/30+q)*R);X[i:i+len(click)]+=(click*a)[:,None]
X=np.tanh(X*1.1);k=int(.12*R);X[-k:]*=np.linspace(1,0,k)[:,None];X/=np.abs(X).max()/.8
o=wave.open('mt4.wav','wb');o.setnchannels(2);o.setsampwidth(2);o.setframerate(R);o.writeframes((X*32767).astype('<i2').tobytes())
