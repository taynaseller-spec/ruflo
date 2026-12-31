# Trilha propria: abertura com cliques de camera/fita, silencio no titulo, violao a 140 BPM (1 corte por batida)
import numpy as np,wave
from scipy.signal import lfilter,butter,sosfilt
R=48000;N=1001;T=N/30;n=int(R*T);M=np.zeros((n+3*R,2));F=np.zeros_like(M);rg=np.random.default_rng(7)
def add(B,x,t,g,p=0):
    i=int(t*R);x=x[:len(B)-i];B[i:i+len(x),0]+=x*g*np.sqrt(.5-p/2)*1.41;B[i:i+len(x),1]+=x*g*np.sqrt(.5+p/2)*1.41
bp=lambda x,lo,hi:sosfilt(butter(2,[lo,hi],'band',fs=R,output='sos'),x)
def pluck(m,d,br=.5,dec=.9965):
    f=440*2**((m-69)/12);P=R/f-.5;k=int(P);fr=P-k;L=int(d*R);x=np.zeros(L);e=rg.uniform(-1,1,k);e=lfilter([br],[1,br-1],e);x[:k]=e-e.mean()
    # atraso fracionario + filtro de media
    a=np.zeros(k+3);a[0]=1;g=dec;a[k]-=g*.5*(1-fr);a[k+1]-=g*.5;a[k+2]-=g*.5*fr
    y=lfilter([1],a,x);y*=np.minimum(1,(L-np.arange(L))/(.03*R));return y/np.abs(y).max()
def click(hi=1.):
    L=int(.09*R);t=np.arange(L)/R;x=bp(rg.normal(size=L),1500*hi,9000);y=x*np.exp(-t*150)
    j=int(.034*R);y[j:]+=.7*x[:L-j]*np.exp(-t[:L-j]*190);y+=.5*np.sin(2*np.pi*190*t)*np.exp(-t*90);return y/np.abs(y).max()
# abertura: um clique por imagem (3 quadros) + chiado de fita
for i in range(22):add(F,click(rg.uniform(.7,1.4)),i*.1,.5+.25*(i%2==0),.5*(-1)**i)
L=int(2.2*R);t=np.arange(L)/R;tp=bp(rg.normal(size=L),500,6000)*(.55+.45*np.sin(2*np.pi*20*t))*np.minimum(1,t*20);add(F,tp/np.abs(tp).max(),0,.42)
add(F,click(.6),2.17,1)
F[int(2.24*R):int(3.75*R)]=0
# subida curta antes da musica
L=int(.35*R);w=bp(rg.normal(size=L),800,8000)*np.linspace(0,1,L)**3;add(F,w/np.abs(w).max(),3.8-.35,.3)
b=60/140;t0=114/30
C=[(38,[50,57,62,66,69]),(45,[52,57,61,64,69]),(47,[54,59,62,66,71]),(43,[50,55,59,62,67])]
pat=[0,2,3,1,4,2,3,1]
tt=lambda d:np.arange(int(d*R))/R
def kick():t=tt(.3);return np.sin(2*np.pi*(46*t+2.6*(1-np.exp(-40*t))))*np.exp(-11*t)
for q in range(69):
    ba,c=C[(q//4)%4];s=t0+q*b
    if q>=67:
        if q==67:
            for j,k in enumerate(C[0][1]):add(M,pluck(k,2.2,.6),s+j*.018,.3,(j-2)*.15)
            add(M,pluck(38,2.2,.35),s,.55);add(M,kick(),s,.6)
        continue
    if q%4==0:
        for j,k in enumerate(c):add(M,pluck(k,1.5,.55),s+j*.012,.22,(j-2)*.15)
    if q%2==0:add(M,pluck(ba if q%4==0 else ba+(7 if ba<44 else -5),.95,.3),s,.5)
    for h in range(2):
        add(M,pluck(c[pat[(q%4)*2+h]]+(12 if q>=20 and h else 0),.7,.7),s+h*b/2,.26 if h==0 else .19,.35*(-1)**h)
    if q>=4:
        add(M,kick(),s,.5 if q%2==0 else .28)
        if q%2:x=bp(rg.normal(size=int(.16*R)),900,7000)*np.exp(-tt(.16)*28);add(M,x/np.abs(x).max(),s,.22)
        x=bp(rg.normal(size=int(.05*R)),7000,15000)*np.exp(-tt(.05)*80);add(M,x/np.abs(x).max(),s+b/2,.10,.2)
    if q>=20 and q%4==0:  # melodia na segunda metade
        for j,(k,o) in enumerate(((78,0),(76,1),(74,1.5),(69,3)) if (q//4)%2 else ((74,0),(76,1),(78,2))):add(M,pluck(k,1.1,.8),s+o*b,.2,.1)
# clique de camera leve em alguns cortes, whoosh nas viradas
for q in(0,3,7,14,18,24,32,40,49,57,67):add(F,click(),t0+q*b,.2,.2*(-1)**q)
for q in(20,44,67):
    L=int(.5*R);w=bp(rg.normal(size=L),500,5000)*np.sin(np.linspace(0,np.pi,L))**2;add(F,w/np.abs(w).max(),t0+q*b-.32,.24)
d=int(b*.75*R);M[d:]+=.14*M[:-d,::-1]
X=M/np.abs(M).max()*.95+F*.62;X=np.tanh(X[:n]*1.25);k=int(.35*R);X[-k:]*=np.linspace(1,0,k)[:,None]
X/=np.abs(X).max()/.85
o=wave.open('m7.wav','wb');o.setnchannels(2);o.setsampwidth(2);o.setframerate(R);o.writeframes((X*32767).astype('<i2').tobytes())
