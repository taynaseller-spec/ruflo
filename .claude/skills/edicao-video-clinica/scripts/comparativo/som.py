import numpy as np
from scipy.signal import butter,sosfilt,sosfiltfilt
from scipy.io import wavfile
R=48000;N=R*10;t=np.arange(N)/R;r=np.random.default_rng(5);O=np.zeros((N,2))
bp=lambda x,a,b:sosfiltfilt(butter(2,[a,b],'band',fs=R,output='sos'),x)
def add(x,t0,g,p=0):
    i=(int(t0*R)+np.arange(len(x)))%N; O[i,0]+=x*g*np.sqrt((1-p)/2); O[i,1]+=x*g*np.sqrt((1+p)/2)
def hit(n,fs,d,br): u=np.arange(int(n*R))/R; return sum(np.sin(2*np.pi*f*u+r.random()*6)*np.exp(-u/dd) for f,dd in zip(fs,d))+br*bp(r.standard_normal(len(u)),900,5000)*np.exp(-u/.012)
# britadeira: rajadas, 14 batidas/s
for a,b in((0.05,1.7),(2.3,4.0),(4.7,5.9),(8.0,9.7)):
    for k in np.arange(a,b,1/14): e=min(1,(k-a)/.1+.3,(b-k)/.15+.2); add(hit(.09,[85*r.uniform(.96,1.04),190,640],[.028,.02,.008],1.6),k,.20*e,-.45)
for k in range(8): add(hit(.35,[1850,2960,4300,240],[.05,.035,.02,.04],1.3),.975+1.25*k,.13,-.15)
for k in range(10): add(hit(.3,[1500,2500,3900,200],[.045,.03,.02,.04],1.2),.43+k,.08,-.65)
# agua continua com emenda perfeita (ruido circular)
def circ(a,b): F=np.fft.rfft(r.standard_normal(N)); f=np.fft.rfftfreq(N,1/R); F*=np.exp(-((np.log(f+1)-np.log(np.sqrt(a*b)))/(np.log(b/a)/2))**2); x=np.fft.irfft(F,N); return x/x.std()
j=circ(1200,7000)*.030+circ(350,1200)*.013; m=1+.18*np.sin(2*np.pi*t/2.5); 
O[:,0]+=j*m*.55; O[:,1]+=(j*.7+circ(1500,8000)*.02)*m
for k in range(150): f=r.uniform(500,1900);u=np.arange(int(.05*R))/R; add(np.sin(2*np.pi*(f*u+f*3*u*u))*np.exp(-u/.012),r.uniform(0,10),r.uniform(.006,.022),r.uniform(.1,.9))
# escova
for k in range(10): u=np.arange(int(.7*R))/R; add(bp(r.standard_normal(len(u)),2500,6500)*np.sin(np.pi*u/.7)**2,k+.15,.05,.5)
# brilho
for i,(n,d) in enumerate(zip([1568,2093,2637,3136,4186,5274],[0,.08,.16,.24,.34,.46])):
    u=np.arange(int(2.2*R))/R; x=(np.sin(2*np.pi*n*u)+.35*np.sin(2*np.pi*n*2.01*u)*np.exp(-u/.2))*np.exp(-u/.55)*np.minimum(1,u/.004); add(x,6.1+d,.075,.2+.1*(i%3))
for k in range(26): f=r.uniform(4200,9000);u=np.arange(int(.4*R))/R; add(np.sin(2*np.pi*f*u)*np.exp(-u/.09),6.2+r.uniform(0,1.5),r.uniform(.006,.02),r.uniform(-.1,.8))
O=np.tanh(O*1.7)/1.7; wavfile.write('som.wav',R,np.float32(O/np.abs(O).max()*.8))
