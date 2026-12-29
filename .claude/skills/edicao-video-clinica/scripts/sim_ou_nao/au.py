import numpy as np,subprocess,wave
exec(open('dados.py').read());r=48000
x=np.frombuffer(subprocess.run('ffmpeg -v error -i src/v.mp4 -vn -ac 2 -ar 48000 -f s16le -',shell=True,capture_output=True).stdout,np.int16).reshape(-1,2)/32768;n=int(N/30*r);x=np.pad(x,((0,max(0,n-len(x))),(0,0)))[:n]
def nv(a,b):
    s=x[int(a*r):int(b*r)].mean(1);e=np.array([np.sqrt((s[i:i+960]**2).mean()) for i in range(0,len(s)-960,960)]);return 20*np.log10(np.sqrt((np.sort(e)[-max(5,len(e)//4):]**2).mean())+1e-9)
alvo=-17;g=np.zeros(n);S=[p for q,a,f,s in C for p in((q,a-.1),(a-.1,f))]+[(CTA,78.68),(78.68,N/30)]
for a,b in S:
    v=np.clip(alvo-nv(a,b),-4,8);g[int(a*r):int(b*r)]=v;print(round(a,1),round(v,1),end=' | ')
K=np.hanning(int(.05*r));K/=K.sum();g=np.convolve(np.pad(g,(len(K),len(K)),'edge'),K,'same')[len(K):-len(K)];y=x*10**(g/20)[:,None]
def add(s,t,v):
    i=int(t*r);m=min(len(s),n-i);y[i:i+m]+=s[:m,None]*v
T=lambda d:np.arange(int(d*r))/r;rng=np.random.default_rng(1)
t=T(.7);D=sum(np.sin(2*np.pi*f*t)*np.exp(-t/d)*a for f,d,a in((1318.5,.16,.6),(1975.5,.12,.4),(2637,.07,.2)))*np.minimum(t/.003,1)
t=T(.34);B=sum(np.sin(2*np.pi*f*np.maximum(t-o,0))*np.exp(-np.maximum(t-o,0)/.06)*(t>=o)*np.minimum(np.maximum(t-o,0)/.003,1) for f,o in((330,0),(247,.12)))
t=T(.2);Z=rng.normal(size=len(t));Z=np.convolve(Z,np.ones(9)/9,'same')-np.convolve(Z,np.ones(60)/60,'same');Z*=np.sin(np.pi*t/.2)**2
for q,a,f,s in C:add(Z,a-.14,.16);add(D if s else B,a+.02,.07 if s else .13)
t=T(.09);P=np.sin(2*np.pi*(420*t+2600*t*t))*np.exp(-t/.022)*np.minimum(t/.002,1);add(Z,78.72,.18);add(P,78.9,.09)
def sv(nome,y):
    w=wave.open(nome,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(r);w.writeframes((np.clip(y/max(1,abs(y).max()/.98),-1,1)*32767).astype(np.int16).tobytes())
sv('m0.wav',y);a,b=2050*r//30,2204*r//30;k=r//100;f=np.linspace(1,0,k)[:,None];u,v=y[:a].copy(),y[b:].copy();u[-k:]*=f;v[:k]*=f[::-1];sv('m1.wav',np.vstack([u,v]))
