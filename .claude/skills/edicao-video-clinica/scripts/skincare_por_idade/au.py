import numpy as np,subprocess,wave
exec(open('dados.py').read());r=48000
x=np.frombuffer(subprocess.run('ffmpeg -v error -i src/a.mp4 -vn -ac 2 -ar 48000 -f s16le -',shell=True,capture_output=True).stdout,np.int16).reshape(-1,2)/32768;n=int(N/30*r);x=np.pad(x,((0,max(0,n-len(x))),(0,0)))[:n]
def nv(a,b):
    s=x[int(a*r):int(b*r)].mean(1);e=np.array([np.sqrt((s[i:i+960]**2).mean()) for i in range(0,len(s)-960,960)]);return 20*np.log10(np.sqrt((np.sort(e)[-max(5,len(e)//4):]**2).mean())+1e-9)
S=[];p=0
for k,(_,_,_,a,b) in enumerate(IT):
    f=IT[k+1][3]-.05 if k+1<len(IT) else N/30;S+=[(max(0,a-.05),b-.06),(b-.06,f)]
g=np.zeros(n)
for a,b in S:
    l=nv(a,b);v=np.clip(-15-l,-5,9);g[int(a*r):int(b*r)]=v;print(round(a,1),round(l,1),round(v,1),end=' | ')
K=np.hanning(int(.05*r));K/=K.sum();g=np.convolve(np.pad(g,(len(K),len(K)),'edge'),K,'same')[len(K):-len(K)];y=x*10**(g/20)[:,None]
def add(s,t,v):
    i=max(0,int(t*r));m=min(len(s),n-i);y[i:i+m]+=s[:m,None]*v
T=lambda d:np.arange(int(d*r))/r;rng=np.random.default_rng(1)
t=T(.3);Z=rng.normal(size=len(t));Z=np.convolve(Z,np.ones(9)/9,'same')-np.convolve(Z,np.ones(60)/60,'same');Z*=np.sin(np.pi*t/.3)**2
t=T(.5);D=sum(np.sin(2*np.pi*f*t)*np.exp(-t/d)*a for f,d,a in((1318.5,.14,.6),(1975.5,.1,.4)))*np.minimum(t/.003,1)
for _,_,_,a,b in IT:add(Z,b+.05,.09);add(D,b+.48,.035)     # sopro do voo + toque leve ao pousar
w=wave.open('m0.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(r);w.writeframes((np.clip(y/max(1,abs(y).max()/.98),-1,1)*32767).astype(np.int16).tobytes())
