import numpy as np,subprocess,wave,re
r=48000;x=np.frombuffer(subprocess.run('ffmpeg -v error -i src/v.mov -vn -ac 2 -ar 48000 -f s16le -',shell=True,capture_output=True).stdout,np.int16).reshape(-1,2)/32768
src=open('fin.py').read();IT=eval(src[src.index('IT=[')+3:src.index('FIM=')]);FL=.42;n=len(x)
def nv(a,b):
    s=x[int(a*r):int(b*r)].mean(1);h=960;e=np.array([np.sqrt((s[i:i+h]**2).mean()) for i in range(0,len(s)-h,h)]);return 20*np.log10(np.sqrt((np.sort(e)[-max(5,len(e)//4):]**2).mean())+1e-9)
g=np.zeros(n);alvo=nv(22.9,28)
for i,(k,e,a,l,_) in enumerate(IT):
    e=max(e,0);f=IT[i+1][1] if i<12 else 22.833
    q,p=alvo-1-nv(e,a-.12),alvo-nv(a-.05,f);q,p=np.clip(q,-3,11),np.clip(p,-4,9);print(k,round(q,1),round(p,1));g[int(e*r):int((a-.1)*r)]=q;g[int((a-.1)*r):int(f*r)]=p
K=np.hanning(int(.06*r));K/=K.sum();g=np.convolve(np.pad(g,(len(K),len(K)),'edge'),K,'same')[len(K):-len(K)]
y=x*10**(g/20)[:,None]
def add(s,t,v):
    i=int(t*r);m=min(len(s),n-i);y[i:i+m]+=s[:m,None]*v
T=lambda d:np.arange(int(d*r))/r;rng=np.random.default_rng(1)
t=T(.09);P=np.sin(2*np.pi*(420*t+2600*t*t))*np.exp(-t/.022)*np.minimum(t/.002,1)       # entra: "pop"
t=T(.7);D=sum(np.sin(2*np.pi*f*t)*np.exp(-t/d)*a for f,d,a in((1318.5,.16,.6),(1975.5,.12,.4),(2637,.07,.2)))*np.minimum(t/.003,1)   # compra: sininho
t=T(.22);L=np.sin(2*np.pi*(150*t-170*t*t))*np.exp(-t/.05)+np.convolve(rng.normal(size=len(t)),np.ones(18)/18,'same')*np.exp(-t/.02)*.9   # lixo: baque
for k,e,a,l,_ in IT:
    if e>=0:add(P,e+.03,.10)
    add(L if l else D,a+FL-.02,.26 if l else .11)
wave_=(np.clip(y/max(1,abs(y).max()/.98),-1,1)*32767).astype(np.int16)
w=wave.open('m.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(r);w.writeframes(wave_.tobytes())
