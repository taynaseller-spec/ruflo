import numpy as np,subprocess,wave
r=48000;x=np.frombuffer(subprocess.run('ffmpeg -v error -i src/v.mov -vn -ac 2 -ar 48000 -f s16le -',shell=True,capture_output=True).stdout,np.int16).reshape(-1,2)/32768
s=open('fin.py').read();ns={};exec(s[s.index('B=[('):s.index('XN,XM')],ns);B,VO=ns['B'],ns['VO'];n=len(x);y=x.copy()
def add(s,t,v):
    i=int(t*r);m=min(len(s),n-i);y[i:i+m]+=s[:m,None]*v
T=lambda d:np.arange(int(d*r))/r;rng=np.random.default_rng(1)
t=T(.09);P=np.sin(2*np.pi*(420*t+2600*t*t))*np.exp(-t/.022)*np.minimum(t/.002,1)
t=T(.26);S=rng.normal(size=len(t));S=np.convolve(S,np.ones(9)/9,'same')-np.convolve(S,np.ones(60)/60,'same');S*=np.sin(np.pi*t/.26)**2
t=T(.7);D=sum(np.sin(2*np.pi*f*t)*np.exp(-t/d)*a for f,d,a in((1318.5,.16,.6),(1975.5,.12,.4)))*np.minimum(t/.003,1)
for k,(_,a,b,*_) in enumerate(B):
    if k:add(S,a-.12,.09)
    add(S,b,.09);add(P,b+VO-.02,.10)
add(D,B[-1][2]+VO,.06)
w=wave.open('m.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(r);w.writeframes((np.clip(y/max(1,abs(y).max()/.98),-1,1)*32767).astype(np.int16).tobytes())
