import numpy as np,wave
R=48000;T=36.0;n=int(R*T);L=np.zeros(n+R);Rr=np.zeros(n+R);rg=np.random.default_rng(3)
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

for i in range(15):
    add(H,i*4/30,.05+.004*i,.3*(-1)**i);add(key(m(ch[0][1][i%5]+12*(i//5>1)),.4),i*4/30,.07+.004*i,.3*(-1)**i)
for q in(0,.533,1.067,1.6):add(K,q,.5)
add(K,2.0,.6)
for j,k in enumerate(ch[3][1]):add(key(m(k),2.0),2.0+j*.02,.11,(-.3,.2,-.1,.3,0)[j])
s=noise(1.3,1500,9000,0);s=s*np.linspace(0,1,len(s))**3;add(s,2.7,.13)
for b in range(16):
    t0=4+b*2.0;ba,no=ch[2 if b==15 else 3 if b==14 else b%4];last=b==15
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
X=np.stack([L,Rr],1)[:n]
w=X.copy();d=int(.375*R)
w[d:]+=.16*X[:-d,::-1];
f=np.ones(n);f[-int(.5*R):]=np.linspace(1,0,int(.5*R));w*=f[:,None];w=np.tanh(w*1.1)
w/=np.abs(w).max()/.8
o=wave.open('m2.wav','wb');o.setnchannels(2);o.setsampwidth(2);o.setframerate(R);o.writeframes((w*32767).astype('<i2').tobytes())
